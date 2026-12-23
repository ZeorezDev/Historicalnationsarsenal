"""Reads a fleet trial and lists every measurement that is outside what a sound vehicle should give."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "vehicles/defs_gb"))
from data_gb import load
D = load()
rows = json.load(open(ROOT / f"build/gb_vehicles/trials/{sys.argv[1]}.json", encoding="utf-8"))
quiet = "--table" not in sys.argv
bad = 0
for o in rows:
    s = o["spec"]; g = o.get; p = []
    if g("error"): p.append("ERROR " + o["error"])
    service = "!" in s
    if not service:
        if abs(g("settleY", 9)) > .12: p.append(f"settles {g('settleY')} m")
        if g("grounded") != g("wheels"): p.append(f"{g('grounded')} of {g('wheels')} wheels on the ground")
        if abs(g("settlePitch", 9)) > 2.5 or abs(g("settleRoll", 9)) > 1.5: p.append(f"stands at pitch {g('settlePitch')} roll {g('settleRoll')}")
        if g("boarded") != g("seats") or g("seatedEnd") != g("seats"): p.append(f"seats {g('seats')} boarded {g('boarded')} still seated {g('seatedEnd')}")
        if g("started") is not None:
            if g("speed", 0) < 1.0: p.append(f"speed {g('speed')}")
            if g("distance", 0) < 40: p.append(f"distance {g('distance')}")
            if g("climbed", 0) < 1.2 and "+" not in s and "*" not in s: p.append(f"climbed only {g('climbed')}")
            if g("exitSpeed", 0) < .5: p.append(f"stopped at the obstacle (exit speed {g('exitSpeed')})")
            if abs(g("lateral", 9)) > 1: p.append(f"drifts {g('lateral')} m")
            if g("reverse", 0) > -1: p.append(f"reverse {g('reverse')}")
            if not (g("steerPlus", 0) < -3 and g("steerMinus", 0) > 3): p.append(f"steer {g('steerPlus')} / {g('steerMinus')}")
            if g("hottest", 0) > 112: p.append(f"engine {g('hottest'):.0f} C")
            if g("npcNote") or g("npcLeft", 0) > 6: p.append(f"NPC {g('npcNote')} left {g('npcLeft')}")
        if g("couplingGap", 0) and g("couplingGap") > .6: p.append(f"coupling gap {g('couplingGap')}")
        if g("coupled") is False: p.append("not coupled")
    if p: bad += 1; print(s, "->", "; ".join(p))
    if not quiet: print("   ", {k: v for k, v in o.items() if k != "spec"})
print(f"{len(rows)} lanes, {bad} with remarks")
for o in rows:
    if "!" in o["spec"] or "*" in o["spec"]: print(o)
