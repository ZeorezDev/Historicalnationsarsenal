"""Shared garment builders for Blockbench MCP clothing specs (see tools/bb_build.py).

All coordinates are Blockbench's own: the model faces -Z and its right side is +X.
Vanilla humanoid boxes: head x-4..4 y24..32 z-4..4; body x-4..4 y12..24 z-2..2;
right arm x4..8 y12..24; left arm x-8..-4; right leg x-0.1..3.9 y0..12; left leg x-3.9..0.1.
"""

HEAD = [{"name": "head", "origin": [0, 24, 0]}]
TORSO = [{"name": "body", "origin": [0, 24, 0]}, {"name": "right_arm", "origin": [5, 22, 0]},
         {"name": "left_arm", "origin": [-5, 22, 0]}]
LEGS = [{"name": "body", "origin": [0, 24, 0]}, {"name": "right_leg", "origin": [1.9, 12, 0]},
        {"name": "left_leg", "origin": [-1.9, 12, 0]}]
FEET = LEGS[1:]
SIDES = (("right", (-0.1, 3.9), 1), ("left", (-3.9, 0.1), -1))


def C(name, f, t, parent, **k):
    return dict(name=name, **{"from": list(f), "to": list(t)}, parent=parent, **k)


def mx(v):
    """Mirror an x interval/point list for the left side."""
    return [-v[0]] + list(v[1:])


def pair(name, f, t, parent_r, parent_l=None, **k):
    """A right-side cube (+X) and its mirrored left twin."""
    parent_l = parent_l or parent_r.replace("right", "left")
    fl = [-t[0], f[1], f[2]]
    tl = [-f[0], t[1], t[2]]
    kl = dict(k)
    if "rotation" in k:
        r = k["rotation"]
        kl["rotation"] = [r[0], -r[1], -r[2]]
    if "origin" in k:
        kl["origin"] = [-k["origin"][0], k["origin"][1], k["origin"][2]]
    return [C(f"{name}_right", f, t, parent_r, **k), C(f"{name}_left", fl, tl, parent_l, **kl)]


def each_leg(fn):
    out = []
    for side, (x0, x1), s in SIDES:
        out += fn(side, x0, x1, s, f"{side}_leg")
    return out


def outer(x0, x1, s, a, b):
    """x interval on the outer side of a leg: a..b units beyond its outer face."""
    return (x1 + a, x1 + b) if s > 0 else (x0 - b, x0 - a)


# ---- torso -----------------------------------------------------------------------------------------
def tunic_body(hem_bottom=10.6, sleeve_inflate=0.35, torso_inflate=0.3, cuff=True):
    cubes = [C("torso", [-4, 12.5, -2], [4, 24, 2], "body", inflate=torso_inflate),
             C("hem", [-4, hem_bottom, -2], [4, 12.5, 2], "body", inflate=torso_inflate + 0.12)]
    cubes += pair("sleeve", [4, 13.2, -2], [8, 24, 2], "right_arm", inflate=sleeve_inflate)
    if cuff:
        cubes += pair("cuff", [4, 12.0, -2], [8, 13.4, 2], "right_arm", inflate=sleeve_inflate + 0.12)
    return cubes


def patch_pockets(prefix="pocket", pleat=True, z=-2.35):
    out = []
    for kind, y0, y1 in (("breast", 18.6, 21.4), ("hip", 13.8, 17.2)):
        x0, x1 = (0.9, 3.5)
        out += pair(f"{prefix}_{kind}", [x0, y0, z - 0.25], [x1, y1, z], "body")
        out += pair(f"{prefix}_flap_{kind}", [x0 - 0.1, y1 - 0.9, z - 0.45], [x1 + 0.1, y1 + 0.1, z - 0.2], "body")
        if pleat:
            out += pair(f"{prefix}_pleat_{kind}", [2.0, y0 + 0.2, z - 0.4], [2.4, y1 - 1.0, z - 0.2], "body")
    return out


def belt(y=11.9, inflate=0.5, buckle=True):
    out = [C("belt", [-4, y, -2], [4, y + 1.2, 2], "body", inflate=inflate)]
    if buckle:
        out.append(C("belt_buckle", [-0.9, y - 0.2, -2.9], [0.9, y + 1.4, -1.9], "body"))
    return out


def shoulder_straps(z_half=0.9):
    return pair("shoulder_strap", [4.6, 23.65, -z_half], [7.4, 24.65, z_half], "right_arm")


def button_column(x, ys, z=-2.5, name="button", size=1.0):
    out = []
    for i, y in enumerate(ys):
        out.append(C(f"{name}_{i + 1}", [x - size / 2, y, z - 0.25], [x + size / 2, y + size, z], "body"))
    return out


# ---- legs ------------------------------------------------------------------------------------------
def trousers_base(bottom=4.6, inflate=0.25, waist=True):
    out = [C("waistband", [-4, 11.2, -2], [4, 12.6, 2], "body", inflate=0.28)] if waist else []
    out += each_leg(lambda side, x0, x1, s, b: [C(f"leg_{side}", [x0, bottom, -2], [x1, 12, 2], b, inflate=inflate)])
    return out


def side_seams(bottom, top=12, colour_name="seam"):
    return each_leg(lambda side, x0, x1, s, b: [
        C(f"{colour_name}_{side}", [outer(x0, x1, s, 0.18, 0.3)[0], bottom, -0.2],
          [outer(x0, x1, s, 0.18, 0.3)[1], top, 0.2], b)])


# ---- feet ------------------------------------------------------------------------------------------
def boots(shaft_top, shaft_inflate=0.5, toe=True, sole_colour_name="sole", extra=None):
    def fn(side, x0, x1, s, b):
        out = [C(f"shaft_{side}", [x0, 1.2, -2], [x1, shaft_top, 2], b, inflate=shaft_inflate),
               C(f"foot_{side}", [x0, 0, -2], [x1, 1.3, 2], b, inflate=shaft_inflate + 0.05),
               C(f"{sole_colour_name}_{side}", [x0 - 0.55, -0.25, -3.35], [x1 + 0.55, 0.15, 2.6], b),
               C(f"heel_{side}", [x0 - 0.5, -0.3, 1.0], [x1 + 0.5, 0.3, 2.6], b)]
        if toe:
            out.append(C(f"toe_cap_{side}", [x0 + 0.3, 0.05, -3.25], [x1 - 0.3, 1.1, -2.4], b))
        if extra:
            out += extra(side, x0, x1, s, b)
        return out
    return each_leg(fn)


# ---- head ------------------------------------------------------------------------------------------
def soft_cap(crown_top, peak_len, peak_rot, inflate=0.35):
    return [C("crown", [-4.0, 30.0, -4.0], [4.0, crown_top, 4.0], "head", inflate=inflate),
            C("crown_top", [-3.8, crown_top, -3.9], [3.8, crown_top + 0.5, 3.9], "head", inflate=0.2),
            C("peak", [-3.6, 29.7, -4.2 - peak_len], [3.6, 30.2, -4.2], "head",
              rotation=[peak_rot, 0, 0], origin=[0, 30, -4.2])]


def paint(seed, materials, ao=0.45, bevel=1.0, vary=0.015):
    return {"finish": "pixel", "ao": ao, "bevel": bevel, "vary": vary, "seed": seed, "materials": materials}


def cloth(colour, shade, density=0.08):
    return {"match": ".*", "material": "matte", "color": colour,
            "pattern": [{"type": "speckle", "color": shade, "density": density}]}


def m(match, colour, material="matte"):
    return {"match": match, "material": material, "color": colour}


def spec(id, subject, bones, cubes, passes, fill, paint_, thicken, texture=(64, 64)):
    return {"id": id, "subject": subject, "texture": list(texture), "fill": fill, "bones": bones,
            "cubes": cubes, "passes": passes, "thicken": thicken, "paint": paint_}
