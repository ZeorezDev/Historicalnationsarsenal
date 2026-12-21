"""Shared helpers for vehicle model specs consumed by tools/bb_vehicle.py (Blockbench MCP).

Coordinates are metres on MTS axes: +Z front, +Y up, +X = vehicle left. Origin on the ground between the axles.
Every cube is tagged with a layer ("mass" or "detail") through its part name; passes are split automatically
(main masses first, then details) in chunks of at most 60 cubes, as the Blockbench MCP workflow requires.
"""
import json, math, pathlib, re


class Spec:
    def __init__(self, id_, subject, materials, motifs=(), pack="hna_de", type_="vehicles", kind="mechanism"):
        self.id, self.subject, self.materials, self.motifs = id_, subject, materials, list(motifs)
        self.pack, self.type, self.kind = pack, type_, kind
        self.cubes, self.groups, self.cyl = [], [{"name": "body", "origin": [0, 0, 0]}], []
        self.layer = "mass"
        self.layers = {}
        self.dz = 0.0   # shift applied to every following z coordinate (reuse a front end on a longer chassis)

    # ------------------------------------------------------------------ structure
    def group(self, name, origin, rotation=None, parent=None):
        g = {"name": name, "origin": [origin[0], origin[1], origin[2] + self.dz]}
        if rotation:
            g["rotation"] = list(rotation)
        if parent:
            g["parent"] = parent
        self.groups.append(g)
        return name

    def details(self):
        """Everything added after this call belongs to the detail passes."""
        self.layer = "detail"

    def _tag(self, name):
        name = re.sub(r"_(step_\d+|edge)(?=_|$)", "", name)
        part = re.sub(r"_(l|r|fl|fr|rl|rr|front|rear|left|right|\d+)$", "", name)
        part = re.sub(r"_(l|r|\d+)$", "", part)
        self.layers.setdefault(part, self.layer)

    # ------------------------------------------------------------------ primitives
    def box(self, name, x0, x1, y0, y1, z0, z1, parent="body", rot=None, origin=None, mirror=False, _shifted=False):
        if not _shifted:
            z0, z1 = z0 + self.dz, z1 + self.dz
            if origin:
                origin = [origin[0], origin[1], origin[2] + self.dz]
        c = {"name": name, "from": [min(x0, x1), min(y0, y1), min(z0, z1)],
             "to": [max(x0, x1), max(y0, y1), max(z0, z1)], "parent": parent, "_layer": self.layer}
        if rot:
            c["rotation"] = list(rot)
            c["origin"] = list(origin) if origin else [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]
        self.cubes.append(c)
        self._tag(name)
        if mirror:
            assert name.endswith("_l"), name
            m = dict(c, name=name[:-2] + "_r", **{"from": [-c["to"][0], c["from"][1], c["from"][2]],
                                                   "to": [-c["from"][0], c["to"][1], c["to"][2]]})
            if parent.endswith("_l"):
                m["parent"] = parent[:-2] + "_r"
            elif re.search(r"_(fl|rl)$", parent):
                m["parent"] = parent[:-1] + "r"
            if rot:
                m["rotation"] = [rot[0], -rot[1], -rot[2]]
                m["origin"] = [-c["origin"][0], c["origin"][1], c["origin"][2]]
            self.cubes.append(m)
        return c

    def slope(self, name, x0, x1, za, ya, zb, yb, t=0.04, parent="body", mirror=False):
        """Flat panel from (za, ya) to (zb, yb) in side view (thickness t), one cube rotated about X."""
        L = math.hypot(zb - za, yb - ya)
        ang = math.degrees(math.atan2(ya - yb, zb - za))
        cz, cy = (za + zb) / 2, (ya + yb) / 2
        return self.box(name, x0, x1, cy - t / 2, cy + t / 2, cz - L / 2, cz + L / 2, parent,
                        [round(ang, 2), 0, 0], [(x0 + x1) / 2, cy, cz], mirror)

    def slope_fill(self, name, x0, x1, za, ya, zb, yb, ybase, steps=8, parent="body", mirror=False):
        """Solid side panel under a sloped line (za, ya)-(zb, yb) down to ybase, in side view (x0..x1 thick):
        steps boxes whose tops stay under the line, plus one strip along the line that covers the step corners.
        Leaves no see-through triangles and never pokes above the line (fastback and cab sides)."""
        n = max(1, steps)
        dz, dy = (zb - za) / n, (yb - ya) / n
        ang0 = math.atan2(abs(yb - ya), abs(zb - za))
        t0 = abs(dy) * 1.6 + 0.02
        reach = t0 / max(math.cos(ang0), 0.2)                    # vertical depth the strip covers under the line
        for i in range(n):
            z_lo, z_hi = za + dz * i, za + dz * (i + 1)
            ytop = min(ya + dy * i, ya + dy * (i + 1))
            if ybase >= max(ya + dy * i, ya + dy * (i + 1)) - reach + 0.01:
                continue                                          # entirely inside the strip: would be hidden
            if ytop > ybase + 0.005:
                self.box(f"{name}_step_{i}" if not mirror else f"{name}_step_{i}_l", x0, x1, ybase, ytop,
                         min(z_lo, z_hi), max(z_lo, z_hi), parent, mirror=mirror)
        ang = math.atan2(abs(yb - ya), abs(zb - za))
        t = abs(dy) * 1.6 + 0.02                                  # strip deep enough to cover one step corner
        shift = (t / 2) / max(math.cos(ang), 0.2)                 # lower the centre line so the top face is the line
        # The strip's end faces are square to the line, so its top corners sit (t/2)tan(ang) inside each end:
        # lengthen it at the high end (top corner reaches the end) and shorten it at the low end (no overhang).
        L = math.hypot(zb - za, yb - ya)
        e = (t / 2) * math.tan(ang) / L
        hi_first = ya >= yb
        ez, ey = (zb - za) * e, (yb - ya) * e
        if hi_first:
            za, ya, zb, yb = za - ez, ya - ey, zb - ez, yb - ey
        else:
            za, ya, zb, yb = za + ez, ya + ey, zb + ez, yb + ey
        uz = uy = 0.0
        self.slope(f"{name}_edge" if not mirror else f"{name}_edge_l", x0, x1, za + uz, ya - shift + uy,
                   zb - uz, yb - shift - uy, t=t, parent=parent, mirror=mirror)

    def slope_x(self, name, xa, ya, xb, yb, z0, z1, t=0.04, parent="body", mirror=False):
        """Panel from (xa, ya) to (xb, yb) in front view (thickness t), one cube rotated about Z (roof edges)."""
        L = math.hypot(xb - xa, yb - ya)
        ang = math.degrees(math.atan2(yb - ya, xb - xa))
        cx, cy = (xa + xb) / 2, (ya + yb) / 2
        return self.box(name, cx - L / 2, cx + L / 2, cy - t / 2, cy + t / 2, z0, z1, parent,
                        [0, 0, round(ang, 2)], [cx, cy, (z0 + z1) / 2], mirror)

    def cylinder(self, name, center, radius, length, axis, sides=12, parent="body", inner=None, mirror=False):
        center = [center[0], center[1], center[2] + self.dz]
        c = {"name": name, "center": list(center), "radius": radius, "length": length, "axis": axis, "sides": sides,
             "parent": parent}
        if inner:
            c["inner_radius"] = inner
        self.cyl.append(c)
        self.layers.setdefault(re.sub(r"_(l|r|\d+)$", "", name), "detail")
        if mirror:
            assert name.endswith("_l"), name
            m = dict(c, name=name[:-2] + "_r", center=[-center[0], center[1], center[2]])
            if parent.endswith("_l"):
                m["parent"] = parent[:-2] + "_r"
            self.cyl.append(m)

    def ribs(self, name, x0, x1, y0, y1, z0, z1, n, axis="y", parent="body", mirror=False):
        """n evenly spaced thin strips filling the box along the given axis (planks, louvres, grille bars)."""
        for i in range(n):
            if axis == "y":
                h = (y1 - y0) / n
                self.box(f"{name}_{i}", x0, x1, y0 + i * h + h * 0.15, y0 + (i + 1) * h - h * 0.15, z0, z1, parent,
                         mirror=False)
            elif axis == "z":
                h = (z1 - z0) / n
                self.box(f"{name}_{i}", x0, x1, y0, y1, z0 + i * h + h * 0.2, z0 + (i + 1) * h - h * 0.2, parent)
            else:
                h = (x1 - x0) / n
                self.box(f"{name}_{i}", x0 + i * h + h * 0.2, x0 + (i + 1) * h - h * 0.2, y0, y1, z0, z1, parent)
        if mirror:
            for c in [c for c in self.cubes if re.match(rf"{name}_\d+$", c["name"])]:
                m = dict(c, name=c["name"] + "_r", **{"from": [-c["to"][0], c["from"][1], c["from"][2]],
                                                      "to": [-c["from"][0], c["to"][1], c["to"][2]]})
                self.cubes.append(m)
        self.layers[name] = self.layer

    # ------------------------------------------------------------------ output
    def write(self, paint_rules):
        # Blockbench's checker pairs sides only for "left"/"right" words or "_l_"/"_r_": rename "x_l" -> "x_left"
        for c in self.cubes + self.cyl:
            c["name"] = re.sub(r"_l$", "_left", re.sub(r"_r$", "_right", c["name"]))
            c["name"] = re.sub(r"_l_(\d+)$", r"_left_\1", re.sub(r"_r_(\d+)$", r"_right_\1", c["name"]))
            c["name"] = re.sub(r"_(\d+)_r$", r"_\1_right", c["name"])
        masses = [c for c in self.cubes if c["_layer"] == "mass"]
        detail = [c for c in self.cubes if c["_layer"] == "detail"]
        passes = []
        for seg in (masses, detail):
            for k in range(0, len(seg), 55):
                passes.append([{kk: vv for kk, vv in c.items() if kk != "_layer"} for c in seg[k:k + 55]])
        def part_of(n):
            n = re.sub(r"_(step_\d+|edge)(?=_|$)", "", n)            # slope_fill pieces belong to their panel
            n = re.sub(r"_(l|r|fl|fr|rl|rr|front|rear|left|right|\d+)$", "", n)
            return re.sub(r"_\d+(?=_|$)", "", n)                     # indexed segments are one part
        layers = {}
        for c in self.cubes:
            layers.setdefault(part_of(c["name"]), c["_layer"])
        for c in self.cyl:
            layers.setdefault(part_of(c["name"]), "detail")
        spec = {"id": self.id, "pack": self.pack, "type": self.type, "subject": self.subject, "kind": self.kind,
                "detail": "hero", "materials": self.materials, "motifs": self.motifs, "layers": layers,
                "groups": self.groups, "passes": passes, "cylinders": self.cyl, "paint": {"materials": paint_rules}}
        out = pathlib.Path(__file__).with_name(f"{self.id}.json")
        out.write_text(json.dumps(spec, indent=1), encoding="utf-8")
        print(out, "cubes:", len(self.cubes), "cylinders:", len(self.cyl), "passes:", [len(p) for p in passes])
