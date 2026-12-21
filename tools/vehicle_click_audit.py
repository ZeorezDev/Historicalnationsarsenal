"""Click-reach audit for the German MTS vehicles.

MTS sends a right-click to the CLOSEST box with the "click" collision type along the player's line of sight
(EntityManager.getMultipartEntityIntersect, reach 3.5 m). A seat or door box that sits behind a clickable body box
therefore never receives the click. This script stands a player beside each vehicle, aims at every seat, door box
and crate from the nearest side (and from behind for crates), and reports what the ray actually hits first.

Usage: python -I tools/vehicle_click_audit.py            exits 1 when something is unreachable
"""
import importlib.util, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFS = ROOT / "vehicles" / "defs"
sys.path.insert(0, str(DEFS))
EYE = 1.62
REACH = 3.5


def boxes(veh):
    import common
    common.finalize(veh)
    veh["_front"] = max((c["pos"][2] + c["width"] / 2 for g in veh["mts"].get("collisionGroups", [])
                         for c in g["collisions"] if not c.get("action")), default=2.0)
    allb = [c for g in veh["mts"].get("collisionGroups", []) for c in g["collisions"] if not c.get("action")]
    veh["_half"] = max((abs(c["pos"][0]) + c["width"] / 2 for c in allb), default=1.0)
    veh["_back"] = min((c["pos"][2] - c["width"] / 2 for c in allb), default=-2.0)
    out = []
    for g in veh["mts"].get("collisionGroups", []):
        if "click" not in g.get("collisionTypes", []):
            continue
        for c in g["collisions"]:
            kind = ("door:" + c["action"]["variable"]) if c.get("action") else "body"
            out.append((kind, c["pos"], c["width"] / 2, c["height"] / 2))
    return out + common.interact_boxes(veh["mts"])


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
    d = [v / n for v in d]
    best = None
    for kind, c, rw, rh in bx:
        t = hit(o, d, c, rw, rh)
        if t is not None and (best is None or t < best[0]):
            best = (t, kind)
    return best


def aims(c, rw, rh):
    """Points on a target box a player can aim at: centre, top, and the top corners."""
    x, y, z = c
    pts = [[x, y, z], [x, y + 0.8 * rh, z]]
    for dx in (-0.6, 0.6):
        for dz in (-0.6, 0.6):
            pts.append([x + dx * rw, y + 0.8 * rh, z + dz * rw])
    return pts


def eyes(veh, x, y, z, rear=False):
    """Standing spots a player would use: beside the target (at 0.6 m outside the widest body box) or behind it."""
    half = veh["_half"]
    if rear:                                # crates on the centre line: from behind, or from the front for
        return [[0, EYE, veh["_back"] - 0.7] if z < 0 else [0, EYE, veh["_front"] + 0.7]]   # front boots
    s = 1 if x >= 0 else -1
    pts = [[s * (half + 0.6), EYE, z]]
    if abs(x) < 0.05:                       # centre seat (motorcycle, tractor): either side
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
        rear = kind.startswith("crate") and abs(c[0]) < 0.3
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
    # MTS moves a seated player to another seat they click (PartSeat.interact), so a seat that cannot be reached
    # from outside is fine when a rider of a reachable seat can click it.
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
    problems = still
    notes = [f"  {switched} seat(s) reached from inside by changing seats"] if switched else []
    notes += [] if any(b[0] == "body" for b in bx) else ["  note: no clickable body box; keys and tools reach the "
                                                         "vehicle through its seats (ItemItem uses part.vehicleOn)"]
    return veh["id"], problems, notes


def main():
    bad = 0
    for p in sorted(DEFS.glob("de_*.py")):
        vid, probs, notes = audit(p)
        print(f"{vid}: {'OK' if not probs else str(len(probs)) + ' unreachable'}")
        for line in probs + notes:
            print(line)
        bad += len(probs)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
