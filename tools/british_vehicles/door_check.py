"""Checks that every hinged door of the three vehicle packs swings away from the bodywork, and that forks and drawn
road wheels turn to the right with right rudder, like the wheels MTS turns itself. Steering wheels must face the driver
and turn in their own plane.

python -I tools/british_vehicles/door_check.py          exit code 1 when a door swings inwards or leaves its hinge
The door's own vertices are turned with the angle of its definition. MTS turns counter-clockwise seen from above.
"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]


def objects(path):
    out, v, cur = {}, [], None
    for l in path.read_text(encoding="utf-8").splitlines():
        t = l.split()
        if not t:
            continue
        if t[0] == "v":
            v.append([float(c) for c in t[1:4]])
        elif t[0] in "og":
            cur = out.setdefault(t[1], set())
        elif t[0] == "f" and cur is not None:
            cur.update(int(c.split("/")[0]) - 1 for c in t[1:])
    return {k: [v[i] for i in s] for k, s in out.items()}


def main():
    n, steer, rims, bad = 0, 0, 0, []
    for pack in ("hna_gb", "hna_de", "hna_su"):
        base, m = ROOT / f"vehicles/{pack}/assets/{pack}", 0
        for f in sorted((base / "jsondefs/vehicles").glob("*.json")):
            d, obj = json.loads(f.read_text(encoding="utf-8")), None
            for o in d.get("rendering", {}).get("animatedObjects", []):
                for a in o.get("animations", []):
                    # a road wheel or fork turns about an upright axis, a steering wheel about its column
                    if a.get("variable") == "rudder" and (o["objectName"].startswith("$wheel_") or abs(a["axis"][1]) > 1.5 * abs(a["axis"][2])):
                        steer += 1
                        if a["axis"][1] > 0:
                            bad.append(f"{f.stem} {o['objectName']} turns against the steering")
                    elif a.get("variable") == "rudder" and "steering_wheel" in o["objectName"] and a["animationType"] == "rotation":
                        rims += 1
                        obj = obj or objects(base / f"objmodels/vehicles/{f.stem}.obj")
                        size = math.hypot(*a["axis"])
                        along = [sum((p[i] - a["centerPoint"][i]) * a["axis"][i] / size for i in range(3)) for p in obj[o["objectName"]]]
                        if a["axis"][1] > .01 or a["axis"][2] < 0 or max(map(abs, along)) > .10:
                            bad.append(f"{f.stem} steering wheel is tilted away from the driver or leaves its plane")
                if "door" not in o["objectName"] or "window" in o["objectName"]:
                    continue
                for a in o.get("animations", []):
                    if a["animationType"] != "rotation" or not a["axis"][1]:
                        continue
                    obj = obj or objects(base / f"objmodels/vehicles/{f.stem}.obj")
                    P = obj[o["objectName"]]
                    cx, _, cz = a["centerPoint"]
                    t = math.radians(a["axis"][1])
                    mx, mz = (sum((max(p[i] for p in P), min(p[i] for p in P))) / 2 for i in (0, 2))
                    dx, dz = mx - cx, mz - cz
                    nx, nz = cx + dx * math.cos(t) + dz * math.sin(t), cz - dx * math.sin(t) + dz * math.cos(t)
                    side = abs(dz) > abs(dx)            # a door in the side of the body, otherwise one in the tail
                    out = (nx - mx) * (1 if mx > 0 else -1) if side else (nz - mz) * (1 if mz > 0 else -1)
                    reach = min(math.hypot(p[0] - cx, p[2] - cz) for p in P)
                    n += 1; m += 1
                    if out < .1 or reach > .12:
                        bad.append(f"{f.stem} {o['objectName']} {'side' if side else 'tail'} moves {out:+.2f} m outwards, hinge gap {reach:.2f}")
        print(pack, m, "doors")
    print("\n".join(bad))
    print(n, "doors,", steer, "forks and steered wheels,", rims, "steering wheels,", len(bad), "wrong")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
