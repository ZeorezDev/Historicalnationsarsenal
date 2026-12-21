"""Shared helpers for Soviet vehicle model specs built through Blockbench MCP (tools/soviet_vehicles/bb_runner.mjs).

Coordinates are metres on MTS axes: +Z front, +Y up, +X = vehicle left. Origin on the ground midway between main axles.
All glass/window elements are automatically routed to top-level `window` (or `$window_door_*` for swinging doors) so
MTS 23.0.0 renders genuine double-sided transparent windows while keeping doors & windows synchronized.
"""
import json, math, pathlib, re


class Spec:
    def __init__(self, id_, subject, materials, motifs=(), pack="hna_su", type_="vehicles", kind="mechanism",
                 cabin_cam=None):
        self.id, self.subject, self.materials, self.motifs = id_, subject, materials, list(motifs)
        self.pack, self.type, self.kind = pack, type_, kind
        self.cabin_cam = cabin_cam  # optional [pos_mts, target_mts] for interior cabin inspection screenshot
        self.cubes = []
        self.groups = [{"name": "body", "origin": [0, 0, 0]}]
        if type_ == "vehicles":
            self.groups.append({"name": "window", "origin": [0, 0, 0]})
        self._group_map = {g["name"]: g for g in self.groups}
        self.cyl = []
        self.script = None
        self.layer = "mass"
        self.layers = {}
        self.dz = 0.0
        self.jitter = False  # grow each cube by a distinct sub-millimetre amount so touching faces never share a plane
        self.layout = {}  # positions the MTS definition needs (wheels, seats, crates); written into the spec

    def group(self, name, origin, rotation=None, parent=None):
        g = {"name": name, "origin": [round(origin[0], 4), round(origin[1], 4), round(origin[2] + self.dz, 4)]}
        if rotation:
            g["rotation"] = list(rotation)
        if parent:
            g["parent"] = parent
        self.groups.append(g)
        self._group_map[name] = g
        return name

    def _window_parent(self, parent):
        if self.type != "vehicles":
            return parent
        if parent == "body" or parent == "window":
            return "window"
        if parent.startswith("$door_"):
            wname = "$window_" + parent[1:]
            if wname not in self._group_map:
                base = self._group_map[parent]
                wg = {"name": wname, "origin": list(base["origin"])}
                if "rotation" in base:
                    wg["rotation"] = list(base["rotation"])
                self.groups.append(wg)
                self._group_map[wname] = wg
            return wname
        return parent

    def details(self):
        self.layer = "detail"

    def _tag(self, name):
        name = re.sub(r"_(step_\d+|edge)(?=_|$)", "", name)
        part = re.sub(r"_(l|r|fl|fr|rl|rr|front|rear|left|right|\d+)$", "", name)
        part = re.sub(r"_(l|r|\d+)$", "", part)
        self.layers.setdefault(part, self.layer)

    def box(self, name, x0, x1, y0, y1, z0, z1, parent="body", rot=None, origin=None, mirror=False, _shifted=False,
            glass=False):
        if glass:
            parent = self._window_parent(parent)
        if not _shifted:
            z0, z1 = z0 + self.dz, z1 + self.dz
            if origin:
                origin = [origin[0], origin[1], origin[2] + self.dz]
        c = {"name": name, "from": [round(min(x0, x1), 4), round(min(y0, y1), 4), round(min(z0, z1), 4)],
             "to": [round(max(x0, x1), 4), round(max(y0, y1), 4), round(max(z0, z1), 4)],
             "parent": parent, "_layer": self.layer}
        if rot:
            c["rotation"] = [round(v, 3) for v in rot]
            orig = list(origin) if origin else [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]
            c["origin"] = [round(v, 4) for v in orig]
        self.cubes.append(c)
        self._tag(name)
        if mirror:
            assert name.endswith("_l"), f"mirror cube name must end with _l: {name}"
            mparent = parent
            if parent.endswith("_l"):
                mparent = parent[:-2] + "_r"
            elif re.search(r"_(fl|rl)$", parent):
                mparent = parent[:-1] + "r"
            if mparent.startswith("$window_door_") and mparent not in self._group_map:
                dparent = "$" + mparent[len("$window_"):]
                self._window_parent(dparent)
            m = dict(c, name=name[:-2] + "_r", parent=mparent,
                     **{"from": [round(-c["to"][0], 4), c["from"][1], c["from"][2]],
                        "to": [round(-c["from"][0], 4), c["to"][1], c["to"][2]]})
            if rot:
                m["rotation"] = [c["rotation"][0], -c["rotation"][1], -c["rotation"][2]]
                m["origin"] = [round(-c["origin"][0], 4), c["origin"][1], c["origin"][2]]
            self.cubes.append(m)
        return c

    def glass(self, name, x0, x1, y0, y1, z0, z1, parent="body", rot=None, origin=None, mirror=False):
        return self.box(name, x0, x1, y0, y1, z0, z1, parent=parent, rot=rot, origin=origin, mirror=mirror, glass=True)

    def slope(self, name, x0, x1, za, ya, zb, yb, t=0.04, parent="body", mirror=False, glass=False):
        L = math.hypot(zb - za, yb - ya)
        ang = math.degrees(math.atan2(ya - yb, zb - za))
        cz, cy = (za + zb) / 2, (ya + yb) / 2
        return self.box(name, x0, x1, cy - t / 2, cy + t / 2, cz - L / 2, cz + L / 2, parent,
                        [round(ang, 2), 0, 0], [(x0 + x1) / 2, cy, cz], mirror, glass=glass)

    def slope_fill(self, name, x0, x1, za, ya, zb, yb, ybase, steps=8, parent="body", mirror=False, glass=False):
        n = max(1, steps)
        dz, dy = (zb - za) / n, (yb - ya) / n
        ang0 = math.atan2(abs(yb - ya), abs(zb - za))
        t0 = abs(dy) * 1.6 + 0.02
        reach = t0 / max(math.cos(ang0), 0.2)
        for i in range(n):
            z_lo, z_hi = za + dz * i, za + dz * (i + 1)
            ytop = min(ya + dy * i, ya + dy * (i + 1))
            if ybase >= max(ya + dy * i, ya + dy * (i + 1)) - reach + 0.01:
                continue
            if ytop > ybase + 0.005:
                self.box(f"{name}_step_{i}" if not mirror else f"{name}_step_{i}_l", x0, x1, ybase, ytop,
                         min(z_lo, z_hi), max(z_lo, z_hi), parent, mirror=mirror, glass=glass)
        ang = math.atan2(abs(yb - ya), abs(zb - za))
        t = abs(dy) * 1.6 + 0.02
        shift = (t / 2) / max(math.cos(ang), 0.2)
        L = math.hypot(zb - za, yb - ya)
        e = (t / 2) * math.tan(ang) / L if L > 1e-6 else 0.0
        hi_first = ya >= yb
        ez, ey = (zb - za) * e, (yb - ya) * e
        if hi_first:
            za2, ya2, zb2, yb2 = za - ez, ya - ey, zb - ez, yb - ey
        else:
            za2, ya2, zb2, yb2 = za + ez, ya + ey, zb + ez, yb + ey
        self.slope(f"{name}_edge" if not mirror else f"{name}_edge_l", x0, x1, za2, ya2 - shift,
                   zb2, yb2 - shift, t=t, parent=parent, mirror=mirror, glass=glass)

    def slope_x(self, name, xa, ya, xb, yb, z0, z1, t=0.04, parent="body", mirror=False, glass=False):
        L = math.hypot(xb - xa, yb - ya)
        ang = math.degrees(math.atan2(yb - ya, xb - xa))
        cx, cy = (xa + xb) / 2, (ya + yb) / 2
        return self.box(name, cx - L / 2, cx + L / 2, cy - t / 2, cy + t / 2, z0, z1, parent,
                        [0, 0, round(ang, 2)], [cx, cy, (z0 + z1) / 2], mirror, glass=glass)

    def cylinder(self, name, center, radius, length, axis, sides=14, parent="body", inner=None, mirror=False):
        center = [round(center[0], 4), round(center[1], 4), round(center[2] + self.dz, 4)]
        c = {"name": name, "center": list(center), "radius": round(radius, 4), "length": round(length, 4),
             "axis": axis, "sides": sides, "parent": parent}
        if inner:
            c["inner_radius"] = round(inner, 4)
        self.cyl.append(c)
        self.layers.setdefault(re.sub(r"_(l|r|\d+)$", "", name), "detail")
        if mirror:
            assert name.endswith("_l"), name
            mparent = parent[:-2] + "_r" if parent.endswith("_l") else parent
            m = dict(c, name=name[:-2] + "_r", center=[-center[0], center[1], center[2]], parent=mparent)
            self.cyl.append(m)

    def ribs(self, name, x0, x1, y0, y1, z0, z1, n, axis="y", parent="body", mirror=False):
        created = []
        for i in range(n):
            if axis == "y":
                h = (y1 - y0) / n
                created.append(self.box(f"{name}_{i}", x0, x1, y0 + i * h + h * 0.15, y0 + (i + 1) * h - h * 0.15, z0, z1, parent))
            elif axis == "z":
                h = (z1 - z0) / n
                created.append(self.box(f"{name}_{i}", x0, x1, y0, y1, z0 + i * h + h * 0.2, z0 + (i + 1) * h - h * 0.2, parent))
            else:
                h = (x1 - x0) / n
                created.append(self.box(f"{name}_{i}", x0 + i * h + h * 0.2, x0 + (i + 1) * h - h * 0.2, y0, y1, z0, z1, parent))
        if mirror:
            for c in created:
                m = dict(c, name=c["name"] + "_r", **{"from": [round(-c["to"][0], 4), c["from"][1], c["from"][2]],
                                                      "to": [round(-c["from"][0], 4), c["to"][1], c["to"][2]]})
                self.cubes.append(m)
        self.layers[name] = self.layer

    def write(self, paint_rules, marks=None, out_dir=None):
        for c in self.cubes + self.cyl:
            c["name"] = re.sub(r"_l$", "_left", re.sub(r"_r$", "_right", c["name"]))
            c["name"] = re.sub(r"_l_(\d+)$", r"_left_\1", re.sub(r"_r_(\d+)$", r"_right_\1", c["name"]))
            c["name"] = re.sub(r"_(\d+)_r$", r"_\1_right", c["name"])
        if self.jitter:
            # Blockbench treats faces closer than 0.02 px (1.25 mm) as one plane, so the steps are 1.5 mm; detail
            # cubes are left to fix_z_fighting so small fittings keep their size.
            for i, c in enumerate(c for c in self.cubes if c["_layer"] == "mass"):
                g = 0.0015 * (1 + (i * 5) % 6)
                c["from"] = [round(v - g, 4) for v in c["from"]]
                c["to"] = [round(v + g, 4) for v in c["to"]]
        masses = [c for c in self.cubes if c["_layer"] == "mass"]
        detail = [c for c in self.cubes if c["_layer"] == "detail"]
        passes = []
        for seg in (masses, detail):
            for k in range(0, len(seg), 55):
                passes.append([{kk: vv for kk, vv in c.items() if kk != "_layer"} for c in seg[k:k + 55]])

        def part_of(n):
            n = re.sub(r"_(step_\d+|edge)(?=_|$)", "", n)
            n = re.sub(r"_(l|r|fl|fr|rl|rr|front|rear|left|right|\d+)$", "", n)
            return re.sub(r"_\d+(?=_|$)", "", n)

        layers = {}
        for c in self.cubes:
            layers.setdefault(part_of(c["name"]), c["_layer"])
        for c in self.cyl:
            layers.setdefault(part_of(c["name"]), "detail")
        spec = {
            "id": self.id, "pack": self.pack, "type": self.type, "subject": self.subject, "kind": self.kind,
            "detail": "hero", "materials": self.materials, "motifs": self.motifs, "layers": layers,
            "groups": self.groups, "passes": passes, "cylinders": self.cyl,
            "paint": {"materials": paint_rules},
        }
        if marks:
            spec["marks"] = marks
        if self.cabin_cam:
            spec["cabin_cam"] = self.cabin_cam
        if self.script:
            spec["script"] = self.script
        if self.layout:
            spec["layout"] = self.layout
        target_dir = pathlib.Path(out_dir) if out_dir else pathlib.Path(__file__).parent
        out = target_dir / f"{self.id}.json"
        out.write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{self.id}: {len(self.cubes)} cubes, {len(self.cyl)} cylinders, {len(self.groups)} groups")
        return out
