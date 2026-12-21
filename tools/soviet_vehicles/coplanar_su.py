"""Find faces of axis-aligned cubes in a Soviet vehicle spec that share a plane and overlap (z-fighting).

Usage: python -I tools/soviet_vehicles/coplanar_su.py vehicles/specs_su/<id>.json [...]
Two faces flicker when they lie in the same plane, point the same way and overlap in area. Faces pointing opposite
ways that touch (one cube sitting on another) are hidden and are not reported. Rotated cubes are skipped.
"""
import json, sys
from collections import defaultdict

EPS = 1e-4


def faces(c):
    f, t = c["from"], c["to"]
    for ax in range(3):
        o = [a for a in range(3) if a != ax]
        rect = (f[o[0]], t[o[0]], f[o[1]], t[o[1]])
        yield ax, -1, round(f[ax], 4), rect
        yield ax, 1, round(t[ax], 4), rect


def overlap(a, b):
    w = min(a[1], b[1]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[2], b[2])
    return w * h if w > EPS and h > EPS else 0.0


def check(path):
    spec = json.load(open(path, encoding="utf-8"))
    cubes = [c for p in spec["passes"] for c in p if not c.get("rotation")]
    planes = defaultdict(list)
    for c in cubes:
        grp = "glass" if c["parent"].startswith(("window", "$window")) else c["parent"]
        for ax, sgn, pos, rect in faces(c):
            planes[(ax, sgn, pos)].append((c["name"], grp, rect))
    hits = []
    for key, fs in planes.items():
        for i in range(len(fs)):
            for j in range(i + 1, len(fs)):
                a, b = fs[i], fs[j]
                ar = overlap(a[2], b[2])
                if ar > 1e-4:
                    hits.append((a[0], b[0], "xyz"[key[0]], ar))
    return hits


if __name__ == "__main__":
    for p in sys.argv[1:]:
        h = check(p)
        print(f"{p}: {len(h)} coplanar pairs")
        for a, b, ax, ar in h[:60]:
            print(f"   {a} / {b}  ({ax}, {ar:.4f} m2)")
