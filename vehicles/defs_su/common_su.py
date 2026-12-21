"""Shared helpers for the Soviet vehicle definitions (MTS axes: +Z front, +Y up, +X vehicle left; metres)."""
import json, math, pathlib, re

PACK = "hna_su"
SPECS = pathlib.Path(__file__).resolve().parent.parent / "specs_su"


def wheels(slot_x, y, axles, wheel, min_h, max_h, steer_axles=(0,), dual_rear=None):
    """Ground-wheel slots. axles: list of z positions, front first. Right-hand wheels are mirrored as MTS expects."""
    out = []
    for i, z in enumerate(axles):
        sx = slot_x[i] if isinstance(slot_x, (list, tuple)) else slot_x
        xs = [sx, -sx]
        if dual_rear and i > 0:
            xs = [dual_rear[0], -dual_rear[0], dual_rear[1], -dual_rear[1]]
        for x in xs:
            s = {"pos": [round(x, 4), round(y, 4), round(z, 4)], "types": ["ground_wheel"],
                 "defaultPart": f"{PACK}:{wheel}", "minValue": min_h, "maxValue": max_h}
            if x < 0:
                s["rot"] = [0, 180, 0]
                s["isMirrored"] = True
            if i in steer_axles:
                s["turnsWithSteer"] = True
            out.append(s)
    return out


def single_wheels(positions, wheel, min_h, max_h):
    """Explicit wheel slots [(x, y, z, steer, mirror), ...] for motorcycles and tricycle/narrow-front tractors."""
    out = []
    for x, y, z, steer, mirror in positions:
        s = {"pos": [round(x, 4), round(y, 4), round(z, 4)], "types": ["ground_wheel"],
             "defaultPart": f"{PACK}:{wheel}", "minValue": min_h, "maxValue": max_h}
        if mirror:
            s["rot"] = [0, 180, 0]
            s["isMirrored"] = True
        if steer:
            s["turnsWithSteer"] = True
        out.append(s)
    return out


SEAT_SIZES = {"su_seat_builtin": (0.75, 0.75), "su_seat_compact": (0.36, 0.5)}
CRATE_SIZES = {
    "su_storage_boot": (0.6, 0.4),
    "su_storage_utility": (0.8, 0.55),
    "su_storage_truck": (1.2, 0.8),
    "su_storage_medical": (0.9, 0.65),
    "su_storage_workshop": (1.0, 0.75),
    "su_storage_agri": (0.75, 0.5),
    "su_barrel_fuel": (1.2, 0.9),
    "su_barrel_water": (1.0, 0.75),
}


def seat(pos, controller=False, dismount=None, compact=False):
    part = "su_seat_compact" if compact else "su_seat_builtin"
    s = {"pos": [round(v, 4) for v in pos], "types": ["seat"], "defaultPart": f"{PACK}:{part}", "isPermanent": True}
    if controller:
        s["isController"] = True
    dp = dismount or [pos[0] + (1.15 if pos[0] >= 0 else -1.15), max(0.1, pos[1] - 0.3), pos[2]]
    s["dismountPos"] = [round(v, 4) for v in dp]
    return s


def crate(pos, part="su_storage_truck"):
    return {"pos": [round(v, 4) for v in pos], "types": ["interactable_crate"], "defaultPart": f"{PACK}:{part}",
            "isPermanent": True, "minValue": 0, "maxValue": 64}


def barrel(pos, part="su_barrel_fuel"):
    return {"pos": [round(v, 4) for v in pos], "types": ["interactable_barrel"], "defaultPart": f"{PACK}:{part}",
            "isPermanent": True, "minValue": 0, "maxValue": 256}


def engine(pos, part, permanent=False):
    return {"pos": [round(v, 4) for v in pos], "types": ["engine_car"], "defaultPart": f"{PACK}:{part}",
            "minValue": 0.01, "maxValue": 5.0, "isPermanent": permanent}


def door(obj, hinge, sign, var=None, angle=70):
    return {"objectName": obj, "animations": [{"animationType": "rotation", "variable": var or obj[1:],
                                               "centerPoint": [round(v, 4) for v in hinge],
                                               "axis": [0, angle * sign, 0], "duration": 12,
                                               "forwardsEasing": "easeoutquad", "reverseEasing": "easeinquad"}]}


def door_box(var, pos, w=0.3, h=0.6):
    return {"collisionTypes": ["click"],
            "collisions": [{"pos": [round(v, 4) for v in pos], "width": w, "height": h,
                            "action": {"action": "toggle", "variable": var}}]}


def body(boxes, armor=0.0):
    g = {"collisionTypes": ["block", "entity", "attack", "click"],
         "collisions": [{"pos": [round(x, 4), round(y, 4), round(z, 4)], "width": round(w, 4), "height": round(h, 4)}
                        for x, y, z, w, h in boxes]}
    if armor:
        g["armorThickness"] = armor
    return g


def steering(center, axis):
    return {"objectName": "$steering_wheel",
            "animations": [{"animationType": "rotation", "variable": "rudder",
                            "centerPoint": [round(v, 4) for v in center],
                            "axis": [round(v, 4) for v in axis]}]}


def headlights(pairs, y, z, beam=15.0, diameter=3.0):
    return [{"objectName": f"&headlight_{s}", "color": "#fff1c8", "emissive": True, "isElectric": True,
             "brightnessAnimations": [{"animationType": "translation", "variable": "headlight", "axis": [0, 1, 0]}],
             "blendableComponents": [{"pos": [round(x, 4), round(y, 4), round(z, 4)], "axis": [0, 0, 1],
                                      "beamDiameter": diameter, "beamLength": beam}]}
            for s, x in pairs]


def taillights(sides=("l", "r")):
    return [{"objectName": f"&taillight_{s}", "color": "#b82018", "emissive": True, "isElectric": True,
             "brightnessAnimations": [{"animationType": "translation", "variable": "running_light", "axis": [0, 1, 0]}]}
            for s in sides]


def brakelights(sides=("l", "r")):
    return [{"objectName": f"&brakelight_{s}", "color": "#ff2a1a", "emissive": True, "isElectric": True,
             "brightnessAnimations": [{"animationType": "translation", "variable": "brake", "axis": [0, 1, 0],
                                       "clampMin": 0.0, "clampMax": 1.0}]}
            for s in sides]


def exhaust_smoke(pos, velocity=(0.0, -0.05, -0.25), diesel=False, scale=0.22):
    """Native MTS exhaust particle emitter tied to engine_running_1 and throttle."""
    col = "#242422" if diesel else "#7d8084"
    to_col = "#4a4a48" if diesel else "#b8bcc0"
    return [{
        "type": "smoke",
        "pos": [round(v, 4) for v in pos],
        "initialVelocity": [round(v, 4) for v in velocity],
        "scale": scale,
        "toScale": round(scale * (2.6 if diesel else 2.0), 3),
        "transparency": 0.52 if diesel else 0.30,
        "toTransparency": 0.01,
        "duration": 26 if diesel else 18,
        "quantity": 2 if diesel else 1,
        "color": col,
        "toColor": to_col,
        "activeAnimations": [
            {"animationType": "visibility", "variable": "engine_running_1", "clampMin": 1.0, "clampMax": 1.0}
        ],
        "spawningAnimations": [
            {"animationType": "visibility", "variable": "throttle", "clampMin": 0.0, "clampMax": 1.0}
        ],
    }]


def vehicle_sounds(engine_family="gas", horn="horn_car", siren=None):
    """Native MTS 3D OpenAL sound definitions for startup, running RPM loop, shutdown, horn, and optional siren."""
    start_snd = f"{PACK}:engine_{engine_family}_start"
    run_snd = f"{PACK}:engine_{engine_family}_run"
    stop_snd = f"{PACK}:engine_{engine_family}_stop"
    snds = [
        {
            "name": start_snd,
            "activeAnimations": [
                {"animationType": "visibility", "variable": "engine_starter_1", "clampMin": 1.0, "clampMax": 1.0}
            ],
            "volumeAnimations": [
                {"animationType": "translation", "variable": "engine_starter_1", "axis": [0, 0.85, 0]}
            ],
        },
        {
            "name": run_snd,
            "looping": True,
            "activeAnimations": [
                {"animationType": "visibility", "variable": "engine_running_1", "clampMin": 1.0, "clampMax": 1.0}
            ],
            "volumeAnimations": [
                {"animationType": "translation", "variable": "engine_rpm_percent_1", "axis": [0, 0.45, 0], "offset": 0.55}
            ],
            "pitchAnimations": [
                {"animationType": "translation", "variable": "engine_rpm_percent_1", "axis": [0, 0.65, 0], "offset": 0.72}
            ],
        },
        {
            "name": stop_snd,
            "activeAnimations": [
                {"animationType": "visibility", "variable": "engine_running_1", "clampMin": 0.0, "clampMax": 0.0,
                 "reverseDelay": 1}
            ],
        },
        {
            "name": f"{PACK}:{horn}",
            "looping": True,
            "activeAnimations": [
                {"animationType": "visibility", "variable": "horn", "clampMin": 1.0, "clampMax": 1.0}
            ],
            "volumeAnimations": [
                {"animationType": "translation", "variable": "horn", "axis": [0, 1.0, 0]}
            ],
        },
    ]
    if siren:
        snds.append({
            "name": f"{PACK}:{siren}",
            "looping": True,
            "activeAnimations": [
                {"animationType": "visibility", "variable": "siren", "clampMin": 1.0, "clampMax": 1.0}
            ],
            "volumeAnimations": [
                {"animationType": "translation", "variable": "siren", "axis": [0, 1.0, 0]}
            ],
        })
    return snds


def ref(title, institution, url, note=None):
    r = {"title": title, "institution": institution, "url": url}
    if note:
        r["note"] = note
    return r


def hitch(pos, name="Tow hitch"):
    return {"groupName": name, "isHitch": True, "canInitiateConnections": True,
            "connections": [{"type": "tow", "pos": [round(v, 4) for v in pos], "distance": 2.0}]}


def hookup(pos, name="Drawbar"):
    return {"groupName": name, "isHookup": True, "canInitiateConnections": True,
            "connections": [{"type": "tow", "pos": [round(v, 4) for v in pos], "distance": 2.0}]}


DOOR_STRIP = 0.16
DOOR_LOWER = 0.60


def _door_panel(spec_cubes, obj):
    cs = [c for c in spec_cubes if c.get("parent") == obj and not re.search(r"glass|frame|window", c["name"])]
    if not cs:
        raise SystemExit(f"door {obj}: no panel cubes in the model spec")
    lo = [min(c["from"][i] for c in cs) for i in range(3)]
    hi = [max(c["to"][i] for c in cs) for i in range(3)]
    return lo, hi


def door_strip(var, obj, lo, hi, blockers=()):
    w = DOOR_STRIP
    ext = [hi[i] - lo[i] for i in range(3)]
    side = ext[0] < ext[2]
    a = 2 if side else 0
    t = 0 if side else 2
    n = max(1, math.ceil(ext[a] / w))
    step = ext[a] / n
    y0, y1 = lo[1], lo[1] + (hi[1] - lo[1]) * DOOR_LOWER
    out = hi[t] if hi[t] > 0 else lo[t]
    reach = abs(out) + 0.02
    for c, bw, bh in blockers:
        if (abs(c[1] - (y0 + y1) / 2) < bh + (y1 - y0) / 2 and lo[a] - bw < c[a] < hi[a] + bw
                and c[t] * out > 0):
            reach = max(reach, abs(c[t]) + bw + 0.03)
    fixed = math.copysign(reach - w / 2, out)
    h = y1 - y0
    boxes = []
    for k in range(n):
        along = lo[a] + step * (k + 0.5)
        pos = [fixed, y0 + h / 2, along] if side else [along, y0 + h / 2, fixed]
        boxes.append({"pos": [round(v, 4) for v in pos], "width": w, "height": round(h, 4),
                      "action": {"action": "toggle", "variable": var}})
    return {"collisionTypes": ["click"], "applyAfter": obj, "collisions": boxes}


def _box_of(c):
    return c["pos"], c["width"] / 2, c["height"] / 2


def _overlap(a, b):
    (pa, wa, ha), (pb, wb, hb) = a, b
    return abs(pa[0] - pb[0]) < wa + wb and abs(pa[1] - pb[1]) < ha + hb and abs(pa[2] - pb[2]) < wa + wb


def interact_boxes(mts):
    out = []
    for i, p in enumerate(mts["parts"]):
        t = p["types"][0]
        if t == "seat":
            w, h = SEAT_SIZES[p["defaultPart"].split(":")[1]]
            out.append((f"seat{i}", p["pos"], w / 2, h / 2))
        elif t in ("interactable_crate", "interactable_barrel"):
            w, h = CRATE_SIZES.get(p["defaultPart"].split(":")[1], (1.0, 0.7))
            out.append((f"crate{i}", p["pos"], w / 2, h / 2))
    return out


def finalize(vehicle):
    """Idempotent click layout & door-window animation sync."""
    mts = vehicle["mts"]
    spec_path = SPECS / f"{vehicle['id']}.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    cubes = [c for p in spec.get("passes", []) for c in p]
    spec_groups = {g["name"] for g in spec.get("groups", [])}

    # Sync any $window_door_* groups so transparent door glass swings identically with its door
    anim_list = mts.setdefault("rendering", {}).setdefault("animatedObjects", [])
    existing_objs = {a["objectName"] for a in anim_list}
    for a in list(anim_list):
        obj = a["objectName"]
        if obj.startswith("$door"):
            wobj = "$window_" + obj[1:]
            if wobj in spec_groups and wobj not in existing_objs:
                anim_list.append({"objectName": wobj, "applyAfter": obj, "animations": []})
                existing_objs.add(wobj)

    groups = [g for g in mts.get("collisionGroups", []) if not any(c.get("action") for c in g["collisions"])]
    doors = []
    blockers = [(p, w, h) for k, p, w, h in interact_boxes(mts) if k.startswith("seat")]
    for a in anim_list:
        obj = a["objectName"]
        if obj.startswith("$door") and cubes:
            lo, hi = _door_panel(cubes, obj)
            doors.append(door_strip(a["animations"][0]["variable"], obj, lo, hi, blockers))
    keep_out = [(p, w, h) for _, p, w, h in interact_boxes(mts)]
    keep_out += [_box_of(c) for g in doors for c in g["collisions"]]
    out = []
    for g in groups:
        if "click" not in g["collisionTypes"]:
            out.append(g)
            continue
        hit = [c for c in g["collisions"] if any(_overlap(_box_of(c), k) for k in keep_out)]
        free = [c for c in g["collisions"] if c not in hit]
        base = {k: v for k, v in g.items() if k != "collisions"}
        if free:
            out.append(dict(base, collisions=free))
        if hit:
            out.append(dict(base, collisionTypes=[t for t in g["collisionTypes"] if t != "click"], collisions=hit))
    mts["collisionGroups"] = out + doors
    return vehicle
