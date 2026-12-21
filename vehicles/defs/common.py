"""Shared helpers for the German vehicle definitions (MTS axes: +Z front, +Y up, +X vehicle left; metres)."""
import json, math, pathlib, re

PACK = "hna_de"


def wheels(slot_x, y, axles, wheel, min_h, max_h, steer_axles=(0,), dual_rear=None):
    """Ground-wheel slots. axles: list of z positions, front first. Right-hand wheels are mirrored like MTS expects."""
    out = []
    for i, z in enumerate(axles):
        sx = slot_x[i] if isinstance(slot_x, (list, tuple)) else slot_x
        xs = [sx, -sx]
        if dual_rear and i > 0:
            xs = [dual_rear[0], -dual_rear[0], dual_rear[1], -dual_rear[1]]
        for x in xs:
            s = {"pos": [x, y, z], "types": ["ground_wheel"], "defaultPart": f"{PACK}:{wheel}",
                 "minValue": min_h, "maxValue": max_h}
            if x < 0:
                s["rot"] = [0, 180, 0]
                s["isMirrored"] = True
            if i in steer_axles:
                s["turnsWithSteer"] = True
            out.append(s)
    return out


SEAT_SIZES = {"de_seat_builtin": (0.75, 0.75), "de_seat_compact": (0.36, 0.5)}   # click box (APart default 0.75)


def seat(pos, controller=False, dismount=None, standing=False, compact=False):
    part = "de_seat_compact" if compact else "de_seat_builtin"
    s = {"pos": pos, "types": ["seat"], "defaultPart": f"{PACK}:{part}", "isPermanent": True}
    if controller:
        s["isController"] = True
    s["dismountPos"] = dismount or [pos[0] + (1.1 if pos[0] >= 0 else -1.1), max(0.1, pos[1] - 0.3), pos[2]]
    return s


def crate(pos, part="de_storage_truck"):
    """Built-in storage: an MTS crate part clicked through its own box (see gen_pack.CRATES)."""
    return {"pos": pos, "types": ["interactable_crate"], "defaultPart": f"{PACK}:{part}", "isPermanent": True,
            "minValue": 0, "maxValue": 64}   # MTS compares a crate's inventoryUnits against these


def engine(pos, part):
    return {"pos": pos, "types": ["engine_car"], "defaultPart": f"{PACK}:{part}", "minValue": 0.01, "maxValue": 4.0,
            "isPermanent": False}


def door(obj, hinge, sign, var=None, angle=70):
    """A side door swinging about a vertical hinge. sign +1 opens towards +X rotation."""
    return {"objectName": obj, "animations": [{"animationType": "rotation", "variable": var or obj[1:],
                                               "centerPoint": hinge, "axis": [0, angle * sign, 0], "duration": 12,
                                               "forwardsEasing": "easeoutquad", "reverseEasing": "easeinquad"}]}


def door_box(var, pos, w=0.3, h=0.6):
    return {"collisionTypes": ["click"],
            "collisions": [{"pos": pos, "width": w, "height": h, "action": {"action": "toggle", "variable": var}}]}


def body(boxes, armor=0.0):
    """Body collision: list of (x, y, z, width, height) boxes."""
    g = {"collisionTypes": ["block", "entity", "attack", "click"],
         "collisions": [{"pos": [x, y, z], "width": w, "height": h} for x, y, z, w, h in boxes]}
    if armor:
        g["armorThickness"] = armor
    return g


def steering(center, axis):
    return {"objectName": "$steering_wheel",
            "animations": [{"animationType": "rotation", "variable": "rudder", "centerPoint": center, "axis": axis}]}


def headlights(pairs, y, z, beam=14.0):
    return [{"objectName": f"&headlight_{s}", "color": "#fff1c8", "emissive": True, "isElectric": True,
             "brightnessAnimations": [{"animationType": "translation", "variable": "headlight", "axis": [0, 1, 0]}],
             "blendableComponents": [{"pos": [x, y, z], "axis": [0, 0, 1], "beamDiameter": 3.0, "beamLength": beam}]}
            for s, x in pairs]


def taillights(sides=("l", "r")):
    return [{"objectName": f"&taillight_{s}", "color": "#c8241c", "emissive": True, "isElectric": True,
             "brightnessAnimations": [{"animationType": "translation", "variable": "running_light", "axis": [0, 1, 0]}]}
            for s in sides]


def ref(title, institution, url, note=None):
    r = {"title": title, "institution": institution, "url": url}
    if note:
        r["note"] = note
    return r


def hitch(pos, name="Tow hitch"):
    """Towing point (MTS connection group). 'tow' is the common connection type packs share for trailers."""
    return {"groupName": name, "isHitch": True, "canInitiateConnections": True,
            "connections": [{"type": "tow", "pos": pos, "distance": 2.0}]}


def hookup(pos, name="Drawbar"):
    return {"groupName": name, "isHookup": True, "canInitiateConnections": True,
            "connections": [{"type": "tow", "pos": pos, "distance": 2.0}]}


# ---------------------------------------------------------------- click layout
# MTS hands a right-click to the CLOSEST box with the "click" collision type on the player's line of sight
# (EntityManager.getMultipartEntityIntersect). Seats, crates and doors therefore must not sit behind clickable
# body boxes, and a door's click area must not cover the seat behind it. finalize() applies both rules.
SPECS = pathlib.Path(__file__).resolve().parent.parent / "specs"
DOOR_STRIP = 0.16           # door click boxes: cubes this wide laid along the door panel


def _door_panel(spec_cubes, obj):
    cs = [c for c in spec_cubes if c.get("parent") == obj and not re.search(r"glass|frame|window", c["name"])]
    if not cs:
        raise SystemExit(f"door {obj}: no panel cubes in the model spec")
    lo = [min(c["from"][i] for c in cs) for i in range(3)]
    hi = [max(c["to"][i] for c in cs) for i in range(3)]
    return lo, hi


DOOR_LOWER = 0.6            # door click area: the lower 60 % of the panel (above it a click reaches the seat)


def door_strip(var, obj, lo, hi, blockers=()):
    """Click boxes laid over the lower part of a door panel's outer face. They follow the door (applyAfter), so an
    open door leaves the doorway clear and is closed again by clicking the door itself. blockers: seat/crate boxes
    (centre, half width, half height); the strip is pushed outwards past any that stick out through the door, so
    the closest box on a click aimed low at the door is always the door."""
    w = DOOR_STRIP
    ext = [hi[i] - lo[i] for i in range(3)]
    side = ext[0] < ext[2]                   # side door: thin in x; rear door: thin in z
    a = 2 if side else 0                     # axis the strip runs along
    t = 0 if side else 2                     # axis across the door (outwards)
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
    return (abs(pa[0] - pb[0]) < wa + wb and abs(pa[1] - pb[1]) < ha + hb and abs(pa[2] - pb[2]) < wa + wb)


def interact_boxes(mts):
    """(kind, centre, half width, half height) of every seat and crate box."""
    out = []
    for i, p in enumerate(mts["parts"]):
        t = p["types"][0]
        if t == "seat":
            w, h = SEAT_SIZES[p["defaultPart"].split(":")[1]]
            out.append((f"seat{i}", p["pos"], w / 2, h / 2))
        elif t == "interactable_crate":
            w, h = (0.6, 0.4) if p["defaultPart"].endswith("boot") else (1.2, 0.8)
            out.append((f"crate{i}", p["pos"], w / 2, h / 2))
    return out


def finalize(vehicle):
    """Rebuild the click layout of a vehicle definition (idempotent): door strips from the model's door panels,
    and body boxes that overlap a seat, crate or door are split off into a group without the click type."""
    mts = vehicle["mts"]
    spec = json.loads((SPECS / f"{vehicle['id']}.json").read_text(encoding="utf-8"))
    cubes = [c for p in spec["passes"] for c in p]
    groups = [g for g in mts.get("collisionGroups", [])
              if not any(c.get("action") for c in g["collisions"])]
    doors = []
    blockers = [(p, w, h) for k, p, w, h in interact_boxes(mts) if k.startswith("seat")]
    for a in mts.get("rendering", {}).get("animatedObjects", []):
        obj = a["objectName"]
        if obj.startswith("$door"):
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
