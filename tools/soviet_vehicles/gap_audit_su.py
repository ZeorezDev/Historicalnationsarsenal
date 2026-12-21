"""See-through gap audit for Soviet vehicle model specs (vehicles/specs_su/<id>.json, metres, MTS axes).

Casts horizontal rays from outside each side of the body towards the centre line on a 2 cm grid, PLUS longitudinal
rays at cabin-to-body junctions to catch slits between cab and rear body/box. Exits 1 when any unintended hole is found.
"""
import importlib.util, json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPECS = ROOT / "vehicles" / "specs_su"
DEFS = ROOT / "vehicles" / "defs_su"
sys.path.insert(0, str(DEFS))

STEP = 0.02
MIN_CELLS = 3
BRACKET = 0.90

# Intentional open silhouettes (above beltline on open tourers/jeeps, open motorcycles, open-frame tractors/trailers)
OPEN_ZONES = {
    "su_pmz_a750": None, "su_pmz_a750_civ": None,
    "su_tiz_am600": None, "su_tiz_am600_civ": None,
    "su_m72": None, "su_m72_solo": None, "su_m72_civ": None,
    "su_stz_1": None, "su_universal": None,
    "su_s60": None, "su_kommunar": None,
    "su_trailer_2pn2": None,
    # Open phaeton / 4x4 field cars: open above beltline behind windscreen
    "su_gaz_a": [(1.14, 9.0, -9.0, 0.56)],
    "su_gaz_64": [(1.04, 9.0, -9.0, 0.44)],
    "su_gaz_67": [(1.04, 9.0, -9.0, 0.44)],
    "su_gaz_67b": [(1.04, 9.0, -9.0, 0.44)],
    # Semi-open cab on STZ-3 (roof on posts, open side doorway) and open crew bay on PMZ-2 fire engine
    "su_stz_3": [(1.15, 2.25, -1.85, -0.35)],
    "su_pmz_2": [(1.28, 2.55, -1.65, 0.15)],
}
SKIP_PREFIX = ("su_wheel",)
INTERIOR = re.compile(
    r"bench|seat|dash|instrument|steering|gear_lever|column|divider|engine_block|stretcher|"
    r"floor_pan|prop_shaft|frame_rail|axle|diff|exhaust|pedal|wheel_arch_in|passenger|"
    r"luggage|grab_handle|stanchion|interior|workbench|vise|hose_inner"
)


def rot_matrix(r):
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
        d = [p[i] - self.o[i] for i in range(3)]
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
    mods, sizes = {}, {}
    for f in DEFS.glob("su_*.py"):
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
                wn = p["defaultPart"].split(":")[1]
                if wn in sizes:
                    w, h = sizes[wn]
                    c = p["pos"]
                    out.append(Box({"name": "wheel", "from": [c[0] - w / 2, c[1] - h / 2, c[2] - h / 2],
                                    "to": [c[0] + w / 2, c[1] + h / 2, c[2] + h / 2]}))
    return out


def load(vid):
    s = json.loads((SPECS / f"{vid}.json").read_text(encoding="utf-8"))
    if s.get("script"):
        return None  # script-built tracked crawlers are audited directly from their exported .bbmodel!
    boxes = [Box(c) for p in s["passes"] for c in p if not INTERIOR.search(c["name"])]
    for c in s.get("cylinders", []):
        r, h, ctr = c["radius"], c["length"] / 2, c["center"]
        ext = [r, r, r]
        ext["xyz".index(c["axis"])] = h
        boxes.append(Box({"name": c["name"], "from": [ctr[i] - ext[i] for i in range(3)],
                          "to": [ctr[i] + ext[i] for i in range(3)]}))
    return boxes + wheel_boxes(vid)


def load_from_bbmodel(vid):
    bb_path = ROOT / "art" / "blockbench" / "vehicles" / f"{vid}.bbmodel"
    if not bb_path.exists():
        return []
    bb = json.loads(bb_path.read_text(encoding="utf-8"))
    boxes = []
    for e in bb.get("elements", []):
        if e.get("type", "cube") != "cube" or INTERIOR.search(e.get("name", "")):
            continue
        f, t = e["from"], e["to"]
        # Convert Blockbench [-16x, 16y, -16z] back to MTS metres
        xs, ys, zs = [-f[0] / 16.0, -t[0] / 16.0], [f[1] / 16.0, t[1] / 16.0], [-f[2] / 16.0, -t[2] / 16.0]
        c = {"name": e["name"], "from": [min(xs), min(ys), min(zs)], "to": [max(xs), max(ys), max(zs)]}
        if e.get("rotation"):
            r = e["rotation"]
            o = e.get("origin", [0, 0, 0])
            c["rotation"] = [-r[0], r[1], -r[2]]
            c["origin"] = [-o[0] / 16.0, o[1] / 16.0, -o[2] / 16.0]
        boxes.append(Box(c))
    return boxes


def column_hits(boxes, side, ys, zs):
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
    if boxes is None:
        boxes = load_from_bbmodel(vid)
    if not boxes:
        return [f"  no geometry found for {vid}"]
    sills = [b.whi[1] for b in boxes if re.match(r"(sill|running_board|rb_|cab_step|foot_step|track_guard)", b.name)]
    y0 = (max(sills) if sills else 0.52) - 0.03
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
    ids = sys.argv[1:] or sorted(p.stem for p in SPECS.glob("su_*.json") if not p.stem.startswith(SKIP_PREFIX))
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
