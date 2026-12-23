"""Turns a row of data_gb plus the `layout` block of its Blockbench model into an MTS vehicle definition.

Positions always come from the model, so a seat, wheel or door cannot sit where the model has none.
Handling is derived from period figures: axle ratio from the top speed, inertia from the kerb weight.
"""
import json, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path[:0] = [str(ROOT / "vehicles/defs_su"), str(ROOT / "vehicles")]
import riders                                                                            # noqa: E402
from common_su import door_strip, _box_of, _overlap                                        # noqa: E402  shared geometry helpers
from parts_gb import SEATS, CRATES, BARRELS, IMPLEMENTS                                    # noqa: E402

PACK = "hna_gb"
MODELS = ROOT / "build/gb_vehicles/models"
SPECS = ROOT / "vehicles/specs_gb"

# ---- gameplay tuning, all in one place -------------------------------------------------------------------------
SPEED = (5.0, .40)              # in-game km/h = a + b * historical km/h; MTS itself scales road speed by .35
CARGO_LIGHT = {"gb_bedford_mw", "gb_morris_cs8", "gb_morris_c4", "gb_fordson_wot2", "gb_cmp_chevrolet_c8", "gb_cmp_chevrolet_c15",
               "gb_cmp_ford_f15", "gb_dodge_wc51", "gb_trailer_10cwt"}
# class: climb blocks/tick, steering kept at speed, braking, drag, sway about roll and pitch, health
HANDLING = {
    "car": (.070, .28, 1.00, 1.8, 1.0, 1.0, 90),
    "jeep": (.080, .22, 1.05, 2.2, .8, .9, 100),
    "van": (.070, .20, 1.00, 2.2, 1.1, 1.0, 95),
    "light_truck": (.080, .14, 1.30, 2.4, .9, .9, 130),
    "truck": (.080, .08, 1.90, 2.6, .9, .8, 160),
    "heavy": (.085, .04, 3.00, 2.8, .8, .7, 210),
    "bus": (.065, .02, 2.60, 2.6, 1.35, .9, 170),
    "motorcycle": (.090, .40, .55, 1.4, .15, .3, 45),
    "outfit": (.085, .30, .60, 1.8, .3, .4, 55),
    "wheeled_tractor": (.090, .50, 1.40, 2.6, .25, .3, 170),
    "crawler": (.100, .60, 2.40, 3.0, .10, .15, 240),
    "trailer": (.080, 0, .80, 0, .6, .5, 100),
}
# horn, extra panel switches
HORN = {"cars": "horn_car", "utility": "horn_car", "trucks": "horn_truck", "dominion": "horn_truck", "buses": "horn_bus",
        "bikes": "horn_moto", "farm": "horn_tractor", "emergency": "horn_truck", "trailers": None}
SMALL_HORN = {"gb_austin_seven", "gb_ford_y", "gb_morris_z_van", "gb_austin_8", "gb_morris_8", "gb_re_wdre"}
SIREN = {"gb_wolseley_1885_police": "bell_police", "gb_austin_k4_fire": "bell_fire", "gb_dennis_light4": "bell_fire",
         "gb_austin_10_ambulance": "bell_ambulance"}


def r(v, n=4):
    return [round(float(a), n) for a in v]


def handling_class(L, d):
    k = L["kind"]
    if k == "motorcycle":
        return "outfit" if len(L["wheels"]) > 2 else k
    if k in ("trailer", "wheeled_tractor", "crawler", "bus"):
        return k
    if k == "truck":
        return "light_truck" if d["kg"] < 2700 else "heavy" if d["kg"] > 5600 else "truck"
    return "jeep" if "awd" in d["flags"] else "van" if d["role"] in ("supply", "post", "ambulance") else "car"


def anim(kind, var, axis, center=None, **kw):
    a = {"animationType": kind, "variable": var, "axis": r(axis)}
    if center is not None:
        a["centerPoint"] = r(center)
    a.update(kw)
    return a


def vis(var, lo=1.0, hi=1.0):
    return {"animationType": "visibility", "variable": var, "clampMin": lo, "clampMax": hi}


def driven(L, d, w):
    x, _, z = w["pos"]
    if L["kind"] == "motorcycle":
        return z < 0 and abs(x) < .1
    if L["kind"] == "crawler" or "awd" in d["flags"]:
        return True
    return (z > 0 if L.get("rear_steer") else z < .05) and not w["steer"]


def door_bounds(id_, obj):
    m = json.loads((MODELS / f"{id_}.json").read_text(encoding="utf-8"))
    pts = [p for e in m["elements"] if e["g"] == obj and e["m"] not in ("glass", "chrome", "steel") for p in (e.get("v") or e["c"])]
    if not pts:
        raise SystemExit(f"{id_}: {obj} has no panel")
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def sounds(L, d, id_, doors, switches):
    out = []

    def loop(name, var, dist, lo=.03, pitch=None, vol=(1, 0)):
        s = {"name": f"{PACK}:{name}", "looping": True, "maxDistance": dist, "activeAnimations": [vis(var, lo, 9999)],
             "volumeAnimations": [{"animationType": "translation", "variable": var, "axis": [0, vol[0], 0], "offset": vol[1]}]}
        if pitch:
            s["pitchAnimations"] = [{"animationType": "translation", "variable": pitch[0], "axis": [0, pitch[1], 0], "offset": pitch[2]}]
        out.append(s)

    def shot(name, act, dist, vol=1.0):
        out.append({"name": f"{PACK}:{name}", "maxDistance": dist, "activeAnimations": act,
                    "volumeAnimations": [{"animationType": "translation", "variable": "tick", "axis": [0, 0, 0.0001], "offset": vol,
                                          "clampMin": vol, "clampMax": vol}]})
    kind = L["kind"]
    if kind == "crawler":
        loop("tracks", "hna_road", 40, pitch=("hna_road", .8, .55))
    elif "gb_wheel_steel_rear" in str(L["wheels"]) or L.get("roller"):
        loop("tracks", "hna_road", 32, pitch=("hna_road", .5, .45), vol=(.6, 0))
    else:
        loop("tyre_road", "hna_road", 24, pitch=("hna_road", .7, .6), vol=(.75, 0))
        loop("tyre_rough", "hna_rough", 28, pitch=("hna_rough", .6, .6), vol=(.85, 0))
        loop("skid", "hna_skid", 40, lo=.1)
    loop("wet", "hna_wet", 28)
    shot("spring", [vis("hna_bump", .5, 9999)], 20, .7)
    horn = "horn_small" if id_ in SMALL_HORN else "horn_grand" if d["role"] == "state" or id_ == "gb_bentley_mk6" else HORN[d["tab"]]
    if horn and "wheels" in L and kind != "trailer":
        loop(horn, "horn", 96, lo=1.0)
    if id_ in SIREN:
        loop(SIREN[id_], "siren", 112, lo=1.0)
    for v in doors:
        shot("door_open", [vis(v)], 16)
        shot("door_close", [vis(v, 0, 0)], 16)
    if "tip" in switches or "lift" in switches:
        for v in ("tip", "lift", "lift_high"):
            if v in switches:
                shot("hydraulic", [vis(v)], 28)
                shot("hydraulic", [vis(v, 0, 0)], 28)
    if "implement_down" in switches:
        shot("hydraulic", [vis("implement_down")], 24, .7)
        shot("hydraulic", [vis("implement_down", 0, 0)], 24, .7)
        loop("implement", "hna_implement", 32)
    if "pump" in switches:
        loop("pump", "pump", 48, lo=1.0)
    return out


def smoke(L, d, eng):
    if "exhaust" not in L or not eng:
        return []
    up, dz, fam = L.get("exhaust_up"), eng["diesel"], eng["family"]
    vel = [0, .16, 0] if up else [0, .01, -.10]
    single = fam in ("marshall", "crawler")

    def puff(cycle, extra, scale, alpha, color, life, quantity=1):
        return {"type": "smoke", "pos": r(L["exhaust"]), "initialVelocity": vel, "spreadRandomness": [.02, .02, .02], "scale": scale,
                "toScale": round(scale * 3, 2), "transparency": alpha, "toTransparency": .01, "duration": life, "quantity": quantity,
                "color": color, "toColor": "#9a9a98", "activeAnimations": [vis("engine_running_1")] + extra + [vis(cycle)]}
    if L["kind"] == "motorcycle":
        return [puff("5_1_0_cycle", [vis("throttle", .3, 1)], .10, .22, "#a8acb0" if fam != "stroke2" else "#7f8fa8", 14),
                puff("9_1_0_cycle", [vis("throttle", 0, .3)], .08, .14, "#b0b4b8", 12)]
    k = 1.5 if single else 1.0
    idle = "8_2_0_cycle" if single else "7_1_0_cycle"
    load = "3_2_0_cycle" if single else "2_1_0_cycle"
    return [puff(idle, [vis("throttle", 0, .3)], .16 * k, .34 if dz else .18, "#5a5a58" if dz else "#a4a8ac", 22),
            puff(load, [vis("throttle", .3, 1)], (.24 if dz else .18) * k, .55 if dz else .24, "#262624" if dz else "#8c9094", 28)]


def side_at(id_, x, y, z, k):
    return riders.side_at(ROOT / f"vehicles/{PACK}/assets/{PACK}/objmodels/vehicles/{id_}.obj", x, y, z, k)


def roof_at(id_, x, y, z):
    return riders.roof_at(ROOT / f"vehicles/{PACK}/assets/{PACK}/objmodels/vehicles/{id_}.obj", x, y, z)


def fit_crew(L, kind, id_):
    """All riders of a vehicle: inside the sides, under the roof and clear of each other."""
    out = [fit_rider(L, kind, s, id_) for s in L["seats"]]
    for s in out:
        roof = roof_at(id_, *s["pos"])
        if roof:
            s["scale"] = round(max(.54, min(s.get("scale", 1), (roof - s["pos"][1]) / 1.04)), 3)
    for i, a in enumerate(out):
        for b in out[i + 1:]:
            gap = sum((p - q) ** 2 for p, q in zip(a["pos"], b["pos"])) ** .5
            for s in (a, b):
                s["scale"] = round(max(.54, min(s.get("scale", 1), gap / .52)), 3)
    return out


def fit_rider(L, kind, s, id_):
    """Keeps shoulders and elbows (half a block each side at full size) inside the bodywork.

    Bench riders in the back of a lorry sit with their backs to the side, everyone else faces forward and moves inboard;
    only where two do not fit side by side is the rider drawn smaller. The driver stays behind the wheel.
    """
    s = dict(s)
    x, y, z = s["pos"]
    if kind == "motorcycle":
        if abs(x) > .3:
            s["scale"] = min(s.get("scale", 1), .78)
        elif not s["controller"]:
            s["pos"] = [x, y, round(z - .12, 4)]                  # pillion rider sits back on the carrier
        return s
    if abs(x) < .15 or kind not in ("car", "truck", "bus"):
        return s
    near = [b for b in L["body"] if abs(b[2] - z) < 1.6] or L["body"]
    half = max(abs(b[0]) + b[3] / 2 for b in near)
    half = min(half, side_at(id_, x, y, z, s.get("scale", 1)) or half)
    k, side = s.get("scale", 1), 1 if x > 0 else -1
    wheel = next(q["pos"][2] for q in L["seats"] if q["controller"])
    if kind in ("truck", "car") and abs(x) > .5 and z < wheel - .45 and half > .66:
        s["turn"], k = -90 * side, min(k, 1 if kind == "truck" else .74)
        s["pos"] = [round(side * min(abs(x), half - .06 - .31 * k, 9 if kind == "truck" else .30), 4), y if kind == "truck" else round(y + .11, 4), z]
        return s
    room = half - .07
    k = max(.54, min(k, room / .83))
    want = min(abs(x), room - (.59 if kind == "bus" else .5) * k)    # a passenger who looks round swings an elbow outwards
    if s["controller"]:
        want = max(want, abs(x) - .08)
        k = max(.54, min(k, 2 * (room - want)))
    s["pos"], s["scale"] = [round(side * want, 4), y, z], round(k, 3)
    return s


def make(id_, d, engines, wheels):
    spec = json.loads((SPECS / f"{id_}.json").read_text(encoding="utf-8"))
    L, groups = spec["layout"], [g if isinstance(g, str) else g["name"] for g in spec["groups"]]
    kind, cls = L["kind"], handling_class(L, d)
    climb, steer_f, brake, drag, sway_r, sway_p, health = HANDLING[cls]
    eng = engines.get("gb_engine_" + d["engine"])
    parts, driven_ix = [], []

    # wheels: MTS turns steered wheels itself; only a raked motorcycle fork and a trailer's front bogie need their own motion
    for w in L["wheels"]:
        wid = w.get("part") or L["wheel"]
        h = wheels[wid]["ground"]["height"]
        s = {"pos": r(w["pos"]), "types": ["ground_wheel"], "defaultPart": f"{PACK}:{wid}", "minValue": round(h * .9, 3), "maxValue": round(h * 1.1, 3)}
        if w.get("mirror"):
            s["rot"], s["isMirrored"] = [0, 180, 0], True
        if w.get("steer"):
            s["turnsWithSteer"] = True
            if "fork" in L:
                s["animations"] = [anim("rotation", "rudder", [-a for a in L["steer_axis"]], L["fork"])]
        if "bogie" in L and w["pos"][2] > 0:
            s["animations"] = [anim("rotation", "hna_bogie", (0, 1, 0), L["bogie"]["center"])]
        parts.append(s)
        if eng and driven(L, d, w):
            driven_ix.append(len(parts))
    if eng:
        if not driven_ix:
            raise SystemExit(f"{id_}: engine has no driven wheels")
        fc = eng["engine"]["fuelConsumption"]
        parts.append({"pos": r(L["engine"]), "types": ["engine_car"], "defaultPart": f"{PACK}:gb_engine_{d['engine']}",
                      "minValue": round(max(.05, fc * .6), 2), "maxValue": round(fc * 1.7, 2), "linkedParts": driven_ix})
    seats = []
    L["seats"] = fit_crew(L, kind, id_)
    for s in L["seats"]:
        compact = bool(s.get("compact") or L.get("compact") or kind == "bus" and not s["controller"])
        q = {"pos": r(s["pos"]), "types": ["seat"], "defaultPart": f"{PACK}:" + ("gb_seat_compact" if compact else "gb_seat"),
             "isPermanent": True, "dismountPos": r(s["dismount"])}
        if s["controller"]:
            q["isController"] = True
        if s.get("turn"):
            q["rot"] = [0, s["turn"], 0]
        if s.get("scale", 1) < .999:
            q["playerScale"] = [s["scale"]] * 3
        parts.append(q)
        seats.append((s["pos"], *(x / 2 for x in SEATS["gb_seat_compact" if compact else "gb_seat"][0])))
    holds, box_ix = [], None
    for c in L["crates"]:
        p = c["part"]
        if id_ in CARGO_LIGHT and p in ("truck", "utility"):
            p = "light"
        if "tip" in L and p == "truck":
            p = "tipper"
        q = {"pos": r(c["pos"]), "types": ["interactable_crate"], "defaultPart": f"{PACK}:gb_storage_{p}", "isPermanent": True, "minValue": 0, "maxValue": 64}
        if c.get("lift"):
            q["animations"] = [anim("translation", "lift", (0, L["lift"]["h1"], 0), duration=50), anim("translation", "lift_high", (0, L["lift"]["h2"] - L["lift"]["h1"], 0), duration=50)]
        parts.append(q)
        if p == "toolbox":
            box_ix = len(parts)
        _, w, h, *_ = CRATES["gb_storage_" + p]
        holds.append((c["pos"], w / 2, h / 2))
    for c in L["barrels"]:
        parts.append({"pos": r(c["pos"]), "types": ["interactable_barrel"], "defaultPart": f"{PACK}:gb_barrel_{c['part']}", "isPermanent": True, "minValue": 0, "maxValue": 256})
        _, w, h, *_ = BARRELS["gb_barrel_" + c["part"]]
        holds.append((c["pos"], w / 2, h / 2))

    switches = []
    if "implement" in L:
        switches.append("implement_down")
        x, y, z = L["implement"]
        q = {"pos": r((x, y + .38, z)), "types": ["effector_gb_implement"], "activeAnimations": [vis("implement_down")],
             "animations": [anim("translation", "implement_down", (0, -.38, 0), duration=22, reverseEasing="easeinoutquad")]}
        if box_ix:
            q["linkedParts"] = [box_ix]
        parts.append(q)
    if "tip" in L:
        switches.append("tip")
    if "lift" in L:
        switches += ["lift", "lift_high"]
    if L.get("roller"):
        switches.append("roll")
    if d["role"] == "fire":
        switches.append("pump")
    if id_ in SIREN:
        switches.append("siren")

    # moving parts of the model
    objs = {}
    deg = r((0, 0, 0))
    objs["body"] = [anim("translation", "hna_heave", (0, 1, 0)), anim("rotation", "hna_pitch", (sway_p, 0, 0), (0, .45, 0)),
                    anim("rotation", "hna_roll", (0, 0, sway_r), (0, .45, 0))]
    unsprung = set()
    if "$steering_wheel" in groups:
        t = math.radians(L["steering"]["tilt"])
        objs["$steering_wheel"] = [anim("rotation", "rudder", (0, -6 * math.sin(t), 6 * math.cos(t)), L["steering"]["center"])]
    if "$front_fork" in groups:
        objs["$front_fork"] = [anim("rotation", "rudder", [-a for a in L["steer_axis"]], L["fork"])]
        unsprung.add("$front_fork")
    doors = {}
    for dr in L.get("doors", []):
        v = dr["obj"][1:]
        doors[v] = dr
        objs[dr["obj"]] = [anim("rotation", v, (0, -68 * dr["sign"], 0), dr["hinge"], duration=12, forwardsEasing="easeoutquad", reverseEasing="easeinquad")]
    for sp in L.get("spin", []):
        objs[sp["obj"]] = [anim("rotation", "engine_rotation_1", sp["axis"], sp["center"])]
    if "tip" in L:
        objs[L["tip"]["obj"]] = [anim("rotation", "tip", (L["tip"]["deg"], 0, 0), L["tip"]["center"], duration=60, forwardsEasing="easeinoutquad", reverseEasing="easeinoutquad")]
    if "lift" in L:
        up = L["lift"]["h2"] - L["lift"]["h1"]
        objs[L["lift"]["inner"]] = [anim("translation", "lift_high", (0, up, 0), duration=50)]
        objs[L["lift"]["carriage"]] = [anim("translation", "lift", (0, L["lift"]["h1"], 0), duration=50), anim("translation", "lift_high", (0, up, 0), duration=50)]
    if "bogie" in L:
        objs[L["bogie"]["obj"]] = [anim("rotation", "hna_bogie", (0, 1, 0), L["bogie"]["center"])]
        unsprung.add(L["bogie"]["obj"])
    if "$jack" in groups:
        objs["$jack"] = [vis("hna_towed", 0, 0)]
        unsprung.add("$jack")
    if kind == "crawler":
        for sp in L["spinners"]:
            objs[sp["obj"]] = [anim("rotation", "hna_spin" + sp["side"], (L["track_radius"] / sp["radius"], 0, 0), sp["center"])]
        for s in "lr":
            x = L["track_half"] * (1 if s == "l" else -1)
            objs["$track_" + s] = [anim("translation", "hna_phase" + s, (0, 0, L["track_step"]))]
            objs["$lower_" + s] = [anim("translation", "hna_phase" + s, (0, 0, -L["track_step"]))]
            front = next(q["center"] for q in L["spinners"] if q["side"] == s and q["center"][2] > .7)
            rear = next(q["center"] for q in L["spinners"] if q["side"] == s and q["center"][2] < -.7)
            objs["$wrapf_" + s] = [anim("rotation", "hna_phase" + s, (L["wrap_deg"], 0, 0), front)]
            objs["$wrapr_" + s] = [anim("rotation", "hna_phase" + s, (L["wrap_deg"], 0, 0), rear)]
        unsprung |= {g for g in objs if g != "body"}
        for obj, piv in L["levers"]:
            sg = 1 if obj.endswith("l") else -1
            objs[obj] = [anim("rotation", "rudder", (-.6 * sg, 0, 0), piv, clampMin=-30 if sg > 0 else 0, clampMax=0 if sg > 0 else 30)]
    animated = []
    for g in ["body"] + [g for g in groups if g != "body"]:
        e = {"objectName": g, "animations": objs.get(g, [])}
        if g.startswith("$window_"):
            e["applyAfter"] = "$" + g[len("$window_"):]
        elif g != "body" and g not in unsprung:
            e["applyAfter"] = "$front_fork" if kind == "motorcycle" and g.startswith("&headlight") and "$front_fork" in groups else "body"
        if e["animations"] or "applyAfter" in e:
            animated.append(e)
    unknown = [g for g in groups if g.startswith("$") and not g.startswith("$window_") and g not in objs]
    if unknown:
        raise SystemExit(f"{id_}: no motion for {unknown}")

    def light(name, color, var, **kw):
        return {"objectName": name, "color": color, "emissive": True, "isElectric": True,
                "brightnessAnimations": [{"animationType": "translation", "variable": var, "axis": [0, 1, 0], **kw}]}
    lights = []
    for side, x, y, z in L.get("headlights", []):
        q = light(f"&headlight_{side}", "#ffeebb", "headlight")
        q["blendableComponents"] = [{"pos": r((x, y, z)), "axis": [0, 0, 1], "beamDiameter": 3.0, "beamLength": 12.0 if kind in ("motorcycle", "wheeled_tractor") else 15.0}]
        lights.append(q)
    for g in groups:
        if g.startswith("&taillight"):
            lights.append(light(g, "#b82018", "running_light"))
        elif g.startswith("&brakelight"):
            lights.append(light(g, "#ff2a1a", "brake", clampMin=0.0, clampMax=1.0))

    mot = {"emptyMass": d["kg"], "climbSpeed": climb, "brakingFactor": brake, "hasRunningLights": True}
    if kind == "trailer":
        mot["isTrailer"] = True
    else:
        dw = next(w for w in L["wheels"] if driven(L, d, w))
        h = wheels[dw.get("part") or L["wheel"]]["ground"]["height"]
        v = (SPEED[0] + SPEED[1] * d["kmh"]) / 3.6 / .35
        mot.update(axleRatio=round(eng["rpm"] / 60 * math.pi * h / (eng["top_gear"] * v), 2), fuelCapacity=d["fuel"] * 1000, defaultFuelQty=0,
                   hasHeadlights=True, steeringForceFactor=steer_f, dragCoefficient=drag, isRearWheelDrive=True)
        if "awd" in d["flags"] or kind == "crawler" or L.get("rear_steer"):
            mot["isFrontWheelDrive"] = True
        if L.get("rear_steer") and "awd" not in d["flags"]:
            mot["isRearWheelDrive"] = False
        if kind == "crawler":
            mot["hasPermanentSkidSteer"] = True
        if "open" in d["flags"] or kind == "motorcycle":
            mot["hasOpenTop"] = True
        if kind == "motorcycle" and len(L["wheels"]) == 2:
            mot["maxTiltAngle"] = 24

    # clickable doors win over the body, seats and holds win over the body
    strips = [door_strip(v, dr["obj"], *door_bounds(id_, dr["obj"]), blockers=seats) for v, dr in doors.items()]
    keep = seats + holds + [_box_of(c) for g in strips for c in g["collisions"]]
    boxes = [{"pos": r(b[:3]), "width": round(b[3], 4), "height": round(b[4], 4)} for b in L["body"]]
    hit = [c for c in boxes if any(_overlap(_box_of(c), k) for k in keep)]
    free = [c for c in boxes if c not in hit]
    cg = []
    if free:
        cg.append({"collisionTypes": ["block", "entity", "attack", "click"], "collisions": free})
    if hit:
        cg.append({"collisionTypes": ["block", "entity", "attack"], "collisions": hit})
    if d["role"] == "fire" and kind == "trailer":
        cg.append({"collisionTypes": ["click"], "collisions": [{"pos": [0, .8, .62], "width": .4, "height": .5, "action": {"action": "toggle", "variable": "pump"}}]})

    zf = max(b[2] + b[3] / 2 for b in L["body"])
    conn = []
    if "hitch" in L and kind != "motorcycle":
        conn.append({"groupName": "Tow hitch", "isHitch": True, "canInitiateConnections": True, "connections": [{"type": "tow", "pos": r(L["hitch"]), "distance": 2.5}]})
    if "hookup" in L:
        conn.insert(0, {"groupName": "Drawbar", "isHookup": True, "canInitiateConnections": True, "connections": [{"type": "tow", "pos": r(L["hookup"]), "distance": 2.5}]})
    if d["role"] == "recovery":
        conn.append({"groupName": "Recovery tow", "isHitch": True, "canInitiateConnections": True,
                     "connections": [{"type": "hna_recovery", "pos": r((0, .55, L["hitch"][2] - .15)), "distance": 4.0}]})
    if "carry" in L:
        x, y, z = L["carry"]
        conn.append({"groupName": "Load vehicle", "isHitch": True, "canInitiateConnections": True,
                     "connections": [{"type": "hna_recovery", "pos": r((x, y + .55, z + 2.35)), "mounted": True, "distance": 9.0}]})
    if kind not in ("trailer", "motorcycle"):
        conn.append({"groupName": "Front towing eye", "isHookup": True, "connections": [{"type": "hna_recovery", "pos": r((0, .55, zf + .05)), "distance": 4.0}]})

    rendering = {"animatedObjects": animated, "lightObjects": lights, "sounds": sounds(L, d, id_, doors, switches), "particles": smoke(L, d, eng)}
    if switches:
        rendering["customVariables"] = switches
    if not rendering["particles"]:
        del rendering["particles"]
    mts = {"motorized": mot, "parts": parts, "collisionGroups": cg + strips, "rendering": rendering}
    if conn:
        mts["connectionGroups"] = conn
    return dict(mts=mts, size=L["size"], seats=len(seats), health=health, switches=switches, kind=kind, cls=cls, spec=spec)
