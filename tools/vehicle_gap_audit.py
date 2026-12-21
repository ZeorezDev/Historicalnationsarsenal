"""See-through gap audit for vehicle model specs (vehicles/specs/<id>.json, metres, MTS axes).

Casts horizontal rays from outside each side of the body towards the centre line on a 2 cm grid. A ray that meets
no cube while cubes close it in above and below, and in front and behind, is a hole in the bodywork (a missing
panel or a slit between panels). Open parts of a body (open tourer above the waistline, an open cargo bed, a
motorcycle) are not holes and are excluded with OPEN_ZONES. Rotated cubes are tested exactly (ray in box space).

Usage: python -I tools/vehicle_gap_audit.py [ids...]      exits 1 when a hole is found
"""
import json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPECS = ROOT / "vehicles" / "specs"
STEP = 0.02
MIN_CELLS = 3                 # smaller specks are rounding noise
BRACKET = 0.90                # a hole must be closed in within this distance above/below and in front/behind

# Regions that are meant to be open: (y_min, y_max, z_min, z_max) in metres. None = whole vehicle skipped.
OPEN_ZONES = {
    "de_bmw_r75": None, "de_lanz_bulldog": None, "de_cargo_trailer": None,
    # open tourers: no side glass above the waist, behind the windscreen
    "de_horch_901": [(1.29, 9.0, -9.0, 0.74)],
    "de_mb_770": [(1.23, 9.0, -9.0, 0.69)],
    # Kuebelwagen: open sides above the doors, behind the windscreen (canvas top only)
    "de_vw_type82": [(0.965, 9.0, -9.0, 0.61)],
}
SKIP_PREFIX = ("de_wheel",)
# Cabin furniture seen through a hole is not bodywork: rays must stop on the skin.
INTERIOR = re.compile(r"bench|seat|dash|instrument|steering|gear_lever|column|divider|engine_block|stretcher|"
                      r"floor_pan|prop_shaft|frame_rail|axle|diff|exhaust|pedal|wheel_arch_in|passenger|"
                      r"luggage|grab_handle|stanchion|interior")


def rot_matrix(r):
    """Blockbench Euler (degrees), three.js order ZYX: M = Rz * Ry * Rx."""
    ax, ay, az = (math.radians(v) for v in r)
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    mul = lambda a, b: [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(mul(rz, ry), rx)


class Box:
    def __init__(self, c):
        self.name = c["name"]
        self.lo, self.hi = c["from"], c["to"]
        self.m = None
        if c.get("rotation") and any(abs(v) > 1e-6 for v in c["rotation"]):
            self.m = rot_matrix(c["rotation"])
            self.o = c["origin"]
            corners = [[(self.lo, self.hi)[(k >> i) & 1][i] for i in range(3)] for k in range(8)]
            w = [self._to_world(p) for p in corners]
            self.wlo = [min(p[i] for p in w) for i in range(3)]
            self.whi = [max(p[i] for p in w) for i in range(3)]
        else:
            self.wlo, self.whi = self.lo, self.hi

    def _to_world(self, p):
        d = [p[i] - self.o[i] for i in range(3)]
        return [sum(self.m[i][k] * d[k] for k in range(3)) + self.o[i] for i in range(3)]

    def _to_local(self, p):
        d = [p[i] - self.o[i] for i in range(3)]          # inverse rotation = transpose
        return [sum(self.m[k][i] * d[k] for k in range(3)) + self.o[i] for i in range(3)]

    def hit(self, o, d, tmax):
        if self.m is None:
            lo, hi = self.lo, self.hi
        else:
            o2 = self._to_local(o)
            e = self._to_local([o[i] + d[i] for i in range(3)])
            o, d, lo, hi = o2, [e[i] - o2[i] for i in range(3)], self.lo, self.hi
        t0, t1 = 0.0, tmax
        for a in range(3):
            if abs(d[a]) < 1e-12:
                if not lo[a] <= o[a] <= hi[a]:
                    return False
                continue
            ta, tb = (lo[a] - o[a]) / d[a], (hi[a] - o[a]) / d[a]
            if ta > tb:
                ta, tb = tb, ta
            t0, t1 = max(t0, ta), min(t1, tb)
            if t0 > t1:
                return False
        return True


def wheel_boxes(vid):
    """The ground wheels are separate MTS parts: add them (as their bounding boxes) from the vehicle definition."""
    import importlib.util
    defs = ROOT / "vehicles" / "defs"
    sys.path.insert(0, str(defs))
    mods, sizes = {}, {}
    for f in defs.glob("de_*.py"):
        spec = importlib.util.spec_from_file_location(f.stem, f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        mods[m.VEHICLE["id"]] = m
        for k, w in getattr(m, "WHEELS", {}).items():
            sizes[k] = (w["ground"]["width"], w["ground"]["height"])
    base = max((k for k in mods if vid == k or vid.startswith(k + "_")), key=len, default=None)
    out = []
    if base:
        for p in mods[base].VEHICLE["mts"]["parts"]:
            if "ground_wheel" in p["types"]:
                w, h = sizes[p["defaultPart"].split(":")[1]]
                c = p["pos"]
                out.append(Box({"name": "wheel", "from": [c[0] - w / 2, c[1] - h / 2, c[2] - h / 2],
                                "to": [c[0] + w / 2, c[1] + h / 2, c[2] + h / 2]}))
    return out


def load(vid):
    s = json.loads((SPECS / f"{vid}.json").read_text(encoding="utf-8"))
    boxes = [Box(c) for p in s["passes"] for c in p if not INTERIOR.search(c["name"])]
    for c in s.get("cylinders", []):
        r, h, ctr = c["radius"], c["length"] / 2, c["center"]
        ext = [r, r, r]
        ext["xyz".index(c["axis"])] = h
        boxes.append(Box({"name": c["name"], "from": [ctr[i] - ext[i] for i in range(3)],
                          "to": [ctr[i] + ext[i] for i in range(3)]}))
    return boxes + wheel_boxes(vid)


def column_hits(boxes, side, ys, zs):
    """grid[iy][iz] = True when the ray from outside on that side meets a cube before the centre line."""
    xmax = max(b.whi[0] for b in boxes) + 0.5
    half = max(max(abs(b.wlo[0]), abs(b.whi[0])) for b in boxes)
    grid = []
    for y in ys:
        row = []
        for z in zs:
            o = [side * xmax, y, z]
            d = [-side * 1.0, 0, 0]
            cand = [b for b in boxes if b.wlo[1] <= y <= b.whi[1] and b.wlo[2] <= z <= b.whi[2]
                    and (b.whi[0] >= 0 if side > 0 else b.wlo[0] <= 0)]
            hits = [b for b in cand if b.hit(o, d, xmax)]
            # 2 = a side-skin cube (reaches the outer half of the body width), 1 = something nearer the middle
            row.append(2 if any(max(abs(b.wlo[0]), abs(b.whi[0])) >= half * 0.5 for b in hits) else (1 if hits else 0))
        grid.append(row)
    return grid


def regions(holes, ny, nz):
    seen, out = set(), []
    for iy in range(ny):
        for iz in range(nz):
            if holes[iy][iz] and (iy, iz) not in seen:
                stack, cells = [(iy, iz)], []
                seen.add((iy, iz))
                while stack:
                    a, b = stack.pop()
                    cells.append((a, b))
                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        n = (a + da, b + db)
                        if 0 <= n[0] < ny and 0 <= n[1] < nz and holes[n[0]][n[1]] and n not in seen:
                            seen.add(n)
                            stack.append(n)
                out.append(cells)
    return out


def audit(vid):
    zones = OPEN_ZONES.get(vid, ())
    if zones is None:
        return []
    boxes = load(vid)
    sills = [b.whi[1] for b in boxes if re.match(r"(sill|running_board|rb_|cab_step|foot_step)", b.name)]
    y0 = (max(sills) if sills else 0.45) - 0.03        # from the sill line up: below it wheels and underside
    y1 = max(b.whi[1] for b in boxes)
    z0 = min(b.wlo[2] for b in boxes)
    z1 = max(b.whi[2] for b in boxes)
    ys = [y0 + STEP * (i + 0.5) for i in range(int((y1 - y0) / STEP))]
    zs = [z0 + STEP * (i + 0.5) for i in range(int((z1 - z0) / STEP))]
    k = int(BRACKET / STEP)
    found = []
    for side, label in ((1, "left"), (-1, "right")):
        g = column_hits(boxes, side, ys, zs)
        ny, nz = len(ys), len(zs)
        holes = [[False] * nz for _ in range(ny)]
        for iy in range(ny):
            for iz in range(nz):
                if g[iy][iz]:
                    continue
                if any(zy0 <= ys[iy] <= zy1 and zz0 <= zs[iz] <= zz1 for zy0, zy1, zz0, zz1 in zones):
                    continue
                up = any(g[j][iz] == 2 for j in range(iy + 1, min(ny, iy + k + 1)))
                dn = any(g[j][iz] for j in range(max(0, iy - k), iy))
                fw = any(g[iy][j] == 2 for j in range(iz + 1, min(nz, iz + k + 1)))
                bk = any(g[iy][j] == 2 for j in range(max(0, iz - k), iz))
                holes[iy][iz] = up and dn and fw and bk
        for cells in regions(holes, ny, nz):
            if len(cells) < MIN_CELLS:
                continue
            yy = [ys[a] for a, _ in cells]
            zz = [zs[b] for _, b in cells]
            found.append(f"  {label}: hole {len(cells) * STEP * STEP * 1e4:.0f} cm2  y {min(yy) - STEP / 2:.2f}..{max(yy) + STEP / 2:.2f}"
                         f"  z {min(zz) - STEP / 2:.2f}..{max(zz) + STEP / 2:.2f}")
    return found


def main():
    ids = sys.argv[1:] or sorted(p.stem for p in SPECS.glob("de_*.json") if not p.stem.startswith(SKIP_PREFIX))
    bad = 0
    for vid in ids:
        f = audit(vid)
        print(f"{vid}: {'OK' if not f else str(len(f)) + ' hole(s)'}")
        for line in f:
            print(line)
        bad += len(f)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
