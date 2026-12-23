"""Shared 0.13.0 ride improvements for the finished German and Soviet packs.

The British pack has these built in. This pass adds them to the generated definitions of the older packs and can be
run any number of times: body sway on the springs, exhaust that keeps smoking while the engine runs, a panel switch
for sirens that had none, and a front towing eye so recovery vehicles of every nation can take a casualty in tow.
Tanks and armoured cars keep their own suspension system; they only get the clearance over steps and the cooling.
Run: python vehicles/ride.py   (gen_pack.py and gen_pack_su.py call it after writing their pack)
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import riders  # noqa: E402

CRAWLERS = {"su_kommunar", "su_stz_3", "su_s_60", "su_s_65", "su_dt_54"}
# exhaust outlets of the German models (their specs name them exhaust_tip / silencer / exhaust_cap)
GERMAN_EXHAUST = {
    "de_bmw_r75": (.2, .3, -1.09), "de_horch_901": (-.39, .35, -2.3), "de_lanz_bulldog": (-.16, 2.06, 1.2),
    "de_mb_170v": (-.33, .17, -1.93), "de_mb_770": (-.45, .27, -3.1), "de_opel_blitz": (-.57, .55, -2.9),
    "de_opel_blitz_ambulance": (-.57, .55, -2.9), "de_opel_blitz_bus": (-.57, .55, -3.74),
    "de_opel_olympia": (-.3, .15, -2.05), "de_vw_type11": (.28, .42, -2.17), "de_vw_type82": (.28, .3, -1.8),
}
DIESEL = {"de_lanz_bulldog", "su_s_65", "su_dt_54", "su_yag_10", "su_zis_155"}
EYE = "Front towing eye"
OPEN_ARMOUR = {"su_btr40", "su_btr152"}                  # the crews of the others are hidden, see client/CrewVisuals


def vis(var, lo=1.0, hi=1.0):
    return {"animationType": "visibility", "variable": var, "clampMin": lo, "clampMax": hi}


def smoke(pos, dark, up):
    speed = [0, .16, 0] if up else [0, .01, -.1]
    out = []
    for lo, hi, every, size, alpha, life in ((0, .3, 7, .16, .18, 22), (.3, 1, 2, .2, .28, 28)):
        out.append({"type": "smoke", "pos": list(pos), "initialVelocity": speed, "spreadRandomness": [.02, .02, .02],
                    "scale": size, "toScale": size * 3, "transparency": alpha * (1.7 if dark else 1), "toTransparency": .01,
                    "duration": life, "quantity": 1, "color": "#4a4a48" if dark else "#9a9ea2", "toColor": "#8a8a88",
                    "activeAnimations": [vis("engine_running_1"), vis("throttle", lo, hi), vis(f"{every}_1_0_cycle")]})
    return out


def sway(kg, tractor):
    if tractor:
        return .35, .4
    return (.8, .9) if kg > 2300 else (1.0, 1.0)


STEP = 1.05     # a full block; anything lower is for the wheels to climb, not for the body to run into


def raise_body(d, sag=0):
    """Lets the wheels meet steps first: the part of the body that stops at blocks begins above one block's height.

    sag is how far the model stands into the ground because its wheels are smaller than their mounting height.

    People, projectiles and clicks still meet the whole body. Without this a low car stands still in front of a slab.
    """
    out, walls, step = [], [], STEP + sag
    for g in d.get("collisionGroups", []):
        if "block" not in g["collisionTypes"] or all(c["pos"][1] - c["height"] / 2 >= step - .001 for c in g["collisions"]):
            out.append(g)
            continue
        g["collisionTypes"] = [t for t in g["collisionTypes"] if t != "block"]
        out.append(g)
        for c in g["collisions"]:
            if d["motorized"]["emptyMass"] < 560 and not d["motorized"].get("isTrailer") and abs(c["pos"][0]) > .5:
                continue        # a sidecar leans with its machine; as a wall it wedges the outfit on every ledge
            top = max(c["pos"][1] + c["height"] / 2, step + .2)
            low = max(c["pos"][1] - c["height"] / 2, step)
            walls.append({"pos": [c["pos"][0], round((top + low) / 2, 4), c["pos"][2]], "width": c["width"], "height": round(top - low, 4)})
    if d["motorized"]["emptyMass"] < 560 and not d["motorized"].get("isTrailer"):
        # a motorcycle stands at 45 degrees on a ledge: boxes over its wheels would hang there, one over the middle stays clear
        raised = walls + [c for g in out if g["collisionTypes"] == ["block"] for c in g["collisions"]]
        out = [g for g in out if g["collisionTypes"] != ["block"]]
        mid = min(raised, key=lambda c: (abs(c["pos"][2]), abs(c["pos"][0])))
        walls = [{"pos": [0, mid["pos"][1], 0], "width": .9, "height": mid["height"]}]
    if walls:
        out.append({"collisionTypes": ["block"], "collisions": walls})
    d["collisionGroups"] = out


COOLING = 6.0   # a slow machine at full revs settles near 105 degrees; MTS's own 1.0 explodes it after a minute's work


def crash(d):
    """Damage from hitting a wall grows with speed (real speed = value * 0.35 m/s) and stops short of an explosion.

    The MTS default blows a vehicle up, with everyone aboard, as soon as its body touches enough hard blocks.
    """
    d["motorized"].update(crashSpeedMin=22, crashSpeedMax=70, crashSpeedDestroyed=1000)


def climb(ground):
    """A wheel is lifted only by climbHeight + radius, so a small one needs more of it to get over one full block."""
    if ground.get("climbHeight"):
        ground["climbHeight"] = max(ground["climbHeight"], round(1.12 - ground["height"] / 2, 3))


def tyre_haze(part):
    """A thin grey haze where a tyre slides. MTS gives wheels without particles of their own a thick white burnout cloud."""
    r = part.setdefault("rendering", {})
    r["particles"] = [{"type": "smoke", "pos": [0, -part["ground"]["height"] / 2 + .05, 0], "initialVelocity": [0, .02, 0], "spreadRandomness": [.05, .01, .05],
                       "scale": .12, "toScale": .5, "transparency": .16, "toTransparency": .01, "duration": 16, "quantity": 1,
                       "color": "#b4b2ac", "toColor": "#a8a6a0", "activeAnimations": [vis("ground_slipping"), vis("2_1_0_cycle")]}]


def wheels_climb(base):
    n = 0
    for f in sorted((base / "jsondefs/parts").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        g = d.get("ground")
        if not g or "tank" in f.stem:
            continue
        old = json.dumps(d)
        climb(g)
        tyre_haze(d)
        if json.dumps(d) != old:
            f.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            n += 1
    return n


SLOW = ("tractor", "lanz")      # field machines crawl at full revs with hardly any wind through the radiator


def cool(base):
    n = 0
    for f in sorted((base / "jsondefs/parts").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        want = COOLING * (2 if any(k in f.stem for k in SLOW) else 1)
        if d.get("engine") and d["engine"].get("coolingCoefficient") != want:
            d["engine"]["coolingCoefficient"] = want
            f.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            n += 1
    return n


def improve(path, objects):
    d = json.loads(path.read_text(encoding="utf-8"))
    before = json.dumps(d, sort_keys=True)
    name = path.stem
    r = d["rendering"]
    wheels = [p for p in d.get("parts", []) if any("ground" in t for t in p["types"])]
    trailer = d["motorized"].get("isTrailer", False)
    bike = len(wheels) <= 3 and any(p["pos"][0] == 0 for p in wheels)
    tank = "body" not in objects

    # exhaust: a particle only starts when its condition turns true, so the condition must repeat
    if name in GERMAN_EXHAUST:
        r["particles"] = smoke(GERMAN_EXHAUST[name], name in DIESEL, GERMAN_EXHAUST[name][1] > 1.2)
    elif not tank and not trailer:
        spots = []
        for p in r.get("particles", []):
            if p["type"] == "smoke" and p["pos"] not in spots:
                spots.append(p["pos"])
        if spots:
            r["particles"] = [q for s in spots for q in smoke(s, name in DIESEL, s[1] > 1.2)]
    else:
        for p in r.get("particles", []):
            if p["type"] == "smoke" and not any("_cycle" in a["variable"] for a in p["activeAnimations"]):
                p["activeAnimations"].append(vis("3_1_0_cycle"))
                p.pop("spawningAnimations", None)

    if any(a["variable"] == "siren" for s in r.get("sounds", []) for a in s.get("activeAnimations", [])):
        r["customVariables"] = sorted(set(r.get("customVariables", [])) | {"siren"})

    if name == "su_zis_5_pmz2":     # its pump is worked by the server's fire service
        r["customVariables"] = sorted(set(r.get("customVariables", [])) | {"pump"})

    if not tank and not bike and not trailer and name not in CRAWLERS:
        tractor = "tractor" in name or name in ("de_lanz_bulldog", "su_stz_1", "su_universal")
        p, q = sway(d["motorized"]["emptyMass"], tractor)
        body = {"objectName": "body", "animations": [
            {"animationType": "translation", "variable": "hna_heave", "axis": [0, 1, 0]},
            {"animationType": "rotation", "variable": "hna_pitch", "axis": [p, 0, 0], "centerPoint": [0, .45, 0]},
            {"animationType": "rotation", "variable": "hna_roll", "axis": [0, 0, q], "centerPoint": [0, .45, 0]}]}
        old = {o["objectName"]: o for o in r.get("animatedObjects", []) if o["objectName"] != "body"}
        animated = [body]
        for g in objects:
            if g == "body":
                continue
            o = old.pop(g, {"objectName": g, "animations": []})
            o.setdefault("applyAfter", "body")
            animated.append(o)
        r["animatedObjects"] = animated + list(old.values())
        if not any(c["groupName"] == EYE for c in d.get("connectionGroups") or []):
            front = max(p["pos"][2] for p in wheels) + .55
            for g in d.get("collisionGroups", []):
                for c in g["collisions"]:
                    front = max(front, c["pos"][2] + c["width"] / 2)
            d["connectionGroups"] = (d.get("connectionGroups") or []) + [
                {"groupName": EYE, "isHookup": True, "connections": [{"type": "hna_recovery", "pos": [0, .55, round(front + .05, 4)], "distance": 4.0}]}]
    parts = path.parent.parent / "parts"
    lows = []
    for q in d.get("parts", []):
        f = parts / (q.get("defaultPart", ":").split(":")[1] + ".json")
        g = json.loads(f.read_text(encoding="utf-8")).get("ground") if f.is_file() else None
        if g:
            lows.append(q["pos"][1] - g["height"] / 2)
    raise_body(d, max(0, min(lows, default=0)))
    if not tank:
        crash(d)
    if not tank or name in OPEN_ARMOUR:
        riders.fit_old(d, path.parents[2] / f"objmodels/vehicles/{name}.obj", name)
    if json.dumps(d, sort_keys=True) == before:
        return False
    path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def apply(pack):
    base = ROOT / pack / "assets" / pack
    n = 0
    files = sorted((base / "jsondefs/vehicles").glob("*.json"))
    for f in files:
        obj = base / f"objmodels/vehicles/{f.stem}.obj"
        with obj.open(encoding="utf-8") as h:
            names = [l.split()[1] for l in h if l.startswith("o ")]
        n += improve(f, list(dict.fromkeys(names)))
    print(f"ride: {pack} {n} of {len(files)} definitions and {cool(base)} engines, {wheels_climb(base)} wheels updated")


if __name__ == "__main__":
    apply("hna_de")
    apply("hna_su")
