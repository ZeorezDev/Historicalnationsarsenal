"""Click-reach audit for all Soviet MTS vehicles (vehicles/defs_su/su_*.py).

Verifies that every seat, door strip, cargo crate, and fluid barrel on every Soviet vehicle can be right-clicked
by a standing player within MTS's 3.5 m multipart raycast (or reached by seat-switching from an outer seat).
Exits 1 if any interactive target is blocked or out of reach.
"""
import importlib.util, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFS = ROOT / "vehicles" / "defs_su"
sys.path.insert(0, str(DEFS))
EYE = 1.62
REACH = 3.5


def boxes(veh):
    import common_su
    common_su.finalize(veh)
    allb = [c for g in veh["mts"].get("collisionGroups", []) for c in g["collisions"] if not c.get("action")]
    veh["_front"] = max((c["pos"][2] + c["width"] / 2 for c in allb), default=2.0)
    veh["_half"] = max((abs(c["pos"][0]) + c["width"] / 2 for c in allb), default=1.0)
    veh["_back"] = min((c["pos"][2] - c["width"] / 2 for c in allb), default=-2.0)
    out = []
    for g in veh["mts"].get("collisionGroups", []):
        if "click" not in g.get("collisionTypes", []):
            continue
        for c in g["collisions"]:
            kind = ("door:" + c["action"]["variable"]) if c.get("action") else "body"
            out.append((kind, c["pos"], c["width"] / 2, c["height"] / 2))
    return out + common_su.interact_boxes(veh["mts"])


def hit(o, d, c, rw, rh):
    t0, t1 = 0.0, REACH
    for a, r in ((0, rw), (1, rh), (2, rw)):
        lo, hi = c[a] - r, c[a] + r
        if abs(d[a]) < 1e-9:
            if not lo <= o[a] <= hi:
                return None
            continue
        ta, tb = (lo - o[a]) / d[a], (hi - o[a]) / d[a]
        if ta > tb:
            ta, tb = tb, ta
        t0, t1 = max(t0, ta), min(t1, tb)
        if t0 > t1:
            return None
    return t0


def first_hit(bx, o, target):
    d = [target[i] - o[i] for i in range(3)]
    n = sum(v * v for v in d) ** 0.5
    if n < 1e-9:
        return None
    d = [v / n for v in d]
    best = None
    for kind, c, rw, rh in bx:
        t = hit(o, d, c, rw, rh)
        if t is not None and (best is None or t < best[0]):
            best = (t, kind)
    return best


def aims(c, rw, rh):
    x, y, z = c
    pts = [[x, y, z], [x, y + 0.8 * rh, z]]
    for dx in (-0.6, 0.6):
        for dz in (-0.6, 0.6):
            pts.append([x + dx * rw, y + 0.8 * rh, z + dz * rw])
    return pts


def eyes(veh, x, y, z, rear=False):
    half = veh["_half"]
    if rear:
        pts = [[0, EYE, veh["_back"] - 0.7] if z < 0 else [0, EYE, veh["_front"] + 0.7]]
        pts += [[half + 0.6, EYE, z], [-(half + 0.6), EYE, z]]
        return pts
    s = 1 if x >= 0 else -1
    pts = [[s * (half + 0.6), EYE, z]]
    if abs(x) < 0.08:
        pts.append([-(half + 0.6), EYE, z])
    return pts


def audit(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    veh = m.VEHICLE
    bx = veh["_boxes"] = boxes(veh)
    problems = []
    seen = set()
    for kind, c, rw, rh in bx:
        if kind == "body" or (kind.startswith("door") and kind in seen):
            continue
        group = [b for b in bx if b[0] == kind] if kind.startswith("door") else [(kind, c, rw, rh)]
        seen.add(kind)
        rear = kind.startswith("crate") and abs(c[0]) < 0.35
        ok = False
        tried = None
        for _, gc, grw, grh in group:
            for o in eyes(veh, *gc, rear=rear):
                for t in aims(gc, grw, grh):
                    r = first_hit(bx, o, t)
                    if r and r[1] == kind:
                        ok = True
                        break
                    tried = (o, r[1] if r else "nothing (out of reach)")
                if ok:
                    break
            if ok:
                break
        if not ok:
            problems.append(f"  {kind:14s} at {[round(v, 2) for v in c]} from {[round(v, 2) for v in tried[0]]}: hits {tried[1]}")
    reachable = {b[0] for b in bx if b[0].startswith("seat")} - {p.split()[0] for p in problems}
    still = []
    for line in problems:
        kind = line.split()[0]
        if not kind.startswith("seat"):
            still.append(line)
            continue
        tgt = next(b for b in bx if b[0] == kind)
        ok = False
        for b in bx:
            if b[0] in reachable:
                eye = [b[1][0], b[1][1] + 0.65, b[1][2]]
                if any((r := first_hit([x for x in bx if x[0] != b[0]], eye, t)) and r[1] == kind
                       for t in aims(tgt[1], tgt[2], tgt[3])):
                    ok = True
                    break
        if not ok:
            still.append(line)
    switched = len(problems) - len(still)
    notes = [f"  {switched} seat(s) reached from inside by changing seats"] if switched else []
    return veh["id"], still, notes


def main():
    paths = [DEFS / f"{a}.py" for a in sys.argv[1:]] if len(sys.argv) > 1 else sorted(DEFS.glob("su_*.py"))
    bad = 0
    for p in paths:
        vid, probs, notes = audit(p)
        print(f"{vid}: {'OK' if not probs else str(len(probs)) + ' unreachable'}")
        for line in probs + notes:
            print(line)
        bad += len(probs)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
