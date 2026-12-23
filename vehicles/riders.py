"""Fits seated riders into the bodywork. A rider at full size is about a block wide and as high above the seat."""

_MESH = {}


def mesh(obj):
    """The solid triangles of a model: no glass, steering gear or lamps."""
    if obj not in _MESH:
        v, tris, use = [], [], False
        for line in obj.read_text(encoding="utf-8").splitlines():
            t = line.split()
            if not t:
                continue
            if t[0] == "v":
                v.append([float(c) for c in t[1:4]])
            elif t[0] in "og":
                use = "window" not in t[1] and "steering" not in t[1] and "light" not in t[1]
            elif t[0] == "f" and use:
                f = [v[int(c.split("/")[0]) - 1] for c in t[1:]]
                tris += [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
        _MESH[obj] = tris
    return _MESH[obj]


def side_at(obj, x, y, z, k):
    """Distance from the centre line to the bodywork beside a rider's shoulder and elbow, None where there is no side."""
    side, found = (1 if x > 0 else -1), []
    for dy, dz in ((.62, 0), (.62, .1), (.45, .12), (.45, 0), (.3, .22)):
        py, pz, best = y + dy * k, z + dz * k, 0
        for a, b, c in mesh(obj):
            d = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2])
            if abs(d) < 1e-9:
                continue
            u = ((py - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (pz - a[2])) / d
            w = ((b[1] - a[1]) * (pz - a[2]) - (py - a[1]) * (b[2] - a[2])) / d
            if u >= 0 and w >= 0 and u + w <= 1:
                best = max(best, side * (a[0] + u * (b[0] - a[0]) + w * (c[0] - a[0])))
        if best > abs(x) * .8:
            found.append(best)
    return min(found) if found else None


def roof_at(obj, x, y, z, clear=.62):
    """Lowest roof or canvas above a rider's head, None under the open sky."""
    low = None
    for px, pz in ((x, z), (x - .2, z - .2), (x + .2, z - .2), (x - .2, z + .2), (x + .2, z + .2)):
        for a, b, c in mesh(obj):
            d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
            if abs(d) < 1e-9:
                continue
            u = ((px - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (pz - a[2])) / d
            w = ((b[0] - a[0]) * (pz - a[2]) - (px - a[0]) * (b[2] - a[2])) / d
            if u >= 0 and w >= 0 and u + w <= 1:
                h = a[1] + u * (b[1] - a[1]) + w * (c[1] - a[1])
                if h > y + (clear if (px, pz) == (x, z) else .62) and (low is None or h < low):
                    low = h
    return low


def underside_at(obj, x, y, z, k):
    """Height of the underside of the body below a rider's coat and feet, None where nothing is there."""
    found = [low for dx in (-.15, 0, .15) for dz in (0, .3 * k, .5 * k)
             if (low := floor_at(obj, x + dx, y, z + dz, lowest=True)) is not None]
    return max(found) if found else None


def floor_at(obj, x, y, z, lowest=False):
    """Highest load floor well below a seat, None where there is none. Lowest gives the underside instead."""
    top = None
    for a, b, c in mesh(obj):
        d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(d) < 1e-9:
            continue
        u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d
        w = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d
        if u >= 0 and w >= 0 and u + w <= 1:
            h = a[1] + u * (b[1] - a[1]) + w * (c[1] - a[1])
            if y - .7 < h < y - .1 and (top is None or (h < top if lowest else h > top)):
                top = h
    return top


def fit_old(d, obj, name):
    """Seats the riders of the German and Soviet vehicles inside the bodywork, by the rules of the British fleet.

    Positions come from the generated definition, so a vehicle whose seats already carry a scale is left alone.
    """
    S = [p for p in d.get("parts", []) if any("seat" in t for t in p["types"])]
    if not S or any("playerScale" in p for p in S):
        return
    steer = S[0]["pos"][2]
    bike = any("ground" in t and p["pos"][0] == 0 for p in d["parts"] for t in p["types"])
    kind = "bike" if bike else "single" if len(S) == 1 else "bus" if len(S) >= 15 and name != "su_btr152" else "car" if S[0]["pos"][1] < 1 and "btr" not in name else "truck"
    place = {}
    for i, p in enumerate(S):
        x, y, z = p["pos"]
        side, k, turn = (1 if x > 0 else -1), 1.0, None
        if kind == "bike":
            if abs(x) > .3:
                k = .62
            elif i:
                z -= .12
        elif "ambulance" in name or name == "su_gaz_55":
            if x == 0:                                             # the medic faces the bulkhead
                z, k = z - .25, .75
        if kind not in ("bike", "single") and abs(x) >= .15:
            near = [abs(v[0]) for t in mesh(obj) for v in t if y + .2 < v[1] < y + .75 and abs(v[2] - z) < .8]
            half = side_at(obj, x, y, z, k) or min(max(near, default=abs(x) + .5), .70 if kind == "car" else 9)
            row = [abs(q["pos"][0]) for q in S if q is not p and q["pos"][0] * x > 0 and abs(q["pos"][2] - z) < .25]
            room = half - .07
            if kind == "truck" and abs(x) > .5 and i and z < steer - .3:
                turn = -90 * side
                k = min(.85, half / 1.05)                          # long coats must not hang through the floor
                x = side * min(abs(x), half - .06 - .31 * k)
                floor = floor_at(obj, side * (abs(x) - .3), y, z)
                y = max(y + .1, floor + .5 * k if floor and floor < y - .13 else 0)      # nearer is the cushion
                tail = min(v[2] for t in mesh(obj) for v in t if y < v[1] < y + .5 and abs(v[0]) < half)
                z = max(z, tail + .5 * k + .06)
            elif kind == "bus" and row and i:                      # two abreast on each side of the aisle
                inner = min(row + [abs(x)]) - .12
                k = min(1, (room - inner) / 1.01)
                x = side * (inner if abs(x) < max(row) else room - .55 * k)
            else:
                k = min(1, room / .83)
                want = min(abs(x), room - (.59 if kind == "bus" else .5) * k)
                if i == 0:                                         # the driver stays behind the wheel
                    want = max(want, abs(x) - .08)
                    k = min(k, 2 * (room - want))
                x = side * want
        place[i] = [x, y, z, max(.5, k), turn]
    for a in place.values():
        low = underside_at(obj, *a[:4]) if kind in ("car", "truck") and not a[4] else None
        if low is not None and .47 * a[3] > a[1] - low:            # coats end above the underside of the car
            a[1] += min(.1, (.47 * a[3] - a[1] + low) / 2)
            a[3] = max(.55, min(a[3], (a[1] - low) / (.5 if name == "de_vw_type82" else .47)))
    if "btr" in name:                                              # the benches end at the rear wall
        rear = {"su_btr40": -2.29, "su_btr152": -3.16}[name] + .04
        rows = sorted({p["pos"][2] for p in S[2:]}, reverse=True)
        k = min(.85, (rows[0] - rear) / (.53 * (len(rows) - 1) + .5))
        step = (rows[0] - rear - .5 * k) / (len(rows) - 1)
        for i, a in place.items():
            if i > 1:
                a[2:4] = rows[0] - step * rows.index(S[i]["pos"][2]), min(k, a[3])
        for i, a in place.items():                                 # one height and distance along the whole bench
            if i > 1:
                a[0], a[1] = (1 if a[0] > 0 else -1) * abs(place[2][0]), place[2][1]
    if name.startswith("de_") and kind in ("car", "bus"):          # feet stay behind the open front bulkhead
        for i in (0, 1):
            place[i][2] -= .14
    for i, a in place.items():
        roof = None if kind == "bike" else roof_at(obj, *a[:3], clear=.5)
        if roof:
            a[3] = max(.5, min(a[3], (roof - a[1]) / 1.04))
    for i, a in place.items():
        for j, b in place.items():
            if j > i:
                gap = sum((p - q) ** 2 for p, q in zip(a[:3], b[:3])) ** .5
                for s in (a, b):
                    s[3] = max(.5, min(s[3], gap / (.46 if kind == "bus" else .52)))
    for i, p in enumerate(S):
        x, y, z, k, turn = place[i]
        if "btr" in name and i == 0:                               # hidden instead, see client/CrewVisuals
            continue
        if name in ("su_gaz_64", "su_gaz_67"):                     # open sides: the coats show below the sill
            y, k = y + .05, min(k, .66)
        if "btr" in name and i < 2:                                # the gunner is recognised by his place
            (x, y, z), k, turn = p["pos"], min(k, .66), None
        p["pos"] = [round(x, 4), round(y, 4), round(z, 4)]
        p["playerScale"] = [round(k, 3)] * 3
        if turn:
            p["rot"] = [0, turn, 0]
