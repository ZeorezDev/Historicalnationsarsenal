"""Drawbar trailers: agricultural, commercial, military and municipal. Dimensions in metres."""
import math
import numpy as np
from geo import Model, lerp
from kit import *
import trucks_gb as T
from trucks_gb import wheel_static, mudguard
from cars_gb import tilt
import wheels_gb

W = {
    "gb_trailer_farm": dict(L=3.3, Wd=1.95, H=1.75, axles=1, body="farm", wheel="gb_wheel_farm_trailer", paint="#8f2018", bar=1.35, yb=.92),
    "gb_trailer_harvest": dict(L=4.2, Wd=2.05, H=2.3, axles=2, body="harvest", wheel="gb_wheel_farm_trailer", paint="#c8551f", bar=1.3, yb=.96),
    "gb_trailer_10cwt": dict(L=1.95, Wd=1.70, H=1.55, axles=1, body="light", wheel="gb_wheel_trailer", paint="#46502f", bar=1.05, yb=.70, mil=True),
    "gb_trailer_water": dict(L=2.0, Wd=1.75, H=1.75, axles=1, body="water", wheel="gb_wheel_trailer", paint="#46502f", bar=1.05, yb=.70, mil=True),
    "gb_trailer_drawbar": dict(L=4.6, Wd=2.25, H=2.0, axles=2, body="drop", wheel="gb_wheel_truck20_civ", paint="#27497a", bar=1.45, yb=1.12, big=1),
    "gb_trailer_box": dict(L=4.6, Wd=2.25, H=3.05, axles=2, body="box", wheel="gb_wheel_truck20_civ", paint="#6a1f24", paint2="#d9c896", bar=1.45, yb=1.12, big=1, sign=("CARTER PATERSON", "#6a1f24", "#e8d79a")),
    "gb_trailer_tank": dict(L=4.6, Wd=2.25, H=2.75, axles=2, body="tank", wheel="gb_wheel_truck20_civ", paint="#a3231f", bar=1.45, yb=1.06, big=1, sign=("PETROL", "#a3231f", "#f2ead2")),
    "gb_trailer_low_loader": dict(L=6.6, Wd=2.30, H=1.25, axles=2, body="low", wheel="gb_wheel_wd20", paint="#46502f", bar=1.5, yb=.62, big=1, mil=True),
    "gb_trailer_fire_pump": dict(L=1.75, Wd=1.45, H=1.35, axles=1, body="pump", wheel="gb_wheel_trailer", paint="#8c8f92", bar=1.0, yb=.62),
}


def build(id_):
    c = W[id_]
    m = Model(id_, c["paint"], c.get("paint2"), dirt=.45 if c.get("mil") or c["body"] in ("farm", "harvest") else .3, mats=dict(trim="#5a5136"))
    m.layout.update(seats=[], crates=[], barrels=[])
    L, Wd, H, hw = c["L"], c["Wd"], c["H"], c["Wd"] / 2
    wd = wheels_gb.W[c["wheel"]]
    R, w = wd["d"] / 2, wd["w"]
    z1, z0 = L / 2, -L / 2
    big = c.get("big")
    yf = c["yb"]
    X = .432 if Wd > 1.9 else .36
    low = c["body"] == "low"
    under = 2 * R + .06 < yf - .09                               # wheels fit below the bed
    two = c["axles"] == 2
    zs = ([L * .30, -L * .28] if not low else [L * .5 - .52, -L * .5 + .95]) if two else [-.06]
    trk = (Wd - w - .08) if under or low else (Wd + w + .10 if c["body"] not in ("light", "water", "pump") else Wd - w - .02)
    if not under and not low:
        hwb = trk / 2 - w / 2 - .05
    else:
        hwb = hw
    if c["body"] in ("farm", "harvest", "drop", "box", "tank"):
        hwb = hw
        trk = Wd - w - .10
    yfr = yf - .19 if c["body"] != "low" else .60
    # ---- running gear
    if not low:
        for s in (1, -1):
            m.box("frame_rail", "paint", s * (X - .035), s * (X + .035), yfr - .13, yfr, z0 + .04, z1 - .04)
        for z in np.linspace(z0 + .08, z1 - .08, 4 if L < 3.5 else 5):
            m.box("frame_cross", "paint", -X + .034, X - .034, yfr - .115, yfr - .015, z - .035, z + .035)
    for i, z in enumerate(zs):
        live = "axle_beam"
        ya = R
        front = two and i == 0
        if front and not low:
            m.group("$front_bogie", (0, yfr, z))
        m.box(live, "black", -trk / 2 + w * .45, trk / 2 - w * .45, ya - .045, ya + .045, z - .045, z + .045)
        for s in (1, -1):
            m.lathe("stub_axle", "steel", [(.032, 0), (.028, .12)], (s * (trk / 2 - w * .55), ya, z), (s, 0, 0), 8)
            if low:
                m.box("axle_hanger", "paint", s * .50, s * .60, ya + .04, yfr + .02, z - .08, z + .08)
                continue
            top = yfr - .128 if not front else yfr - .20
            leaf(m, s * X, ya + .055, z, .40, max(.03, top - ya - .10), 5, .06)
            m.box("axle_seat", "black", s * X - .045, s * X + .045, ya + .04, ya + .09, z - .055, z + .055)
            for e in (-1, 1):
                m.box("spring_hanger", "black", s * X - .03, s * X + .03, top - .10, top + .012, z + e * .40 - .03, z + e * .40 + .03)
        if front and not low:                                    # turntable
            for s in (1, -1):
                m.box("bogie_rail", "paint", s * (X - .035), s * (X + .035), yfr - .205, yfr - .165, z - .46, z + .46)
            for e in (-.42, 0, .42):
                m.box("bogie_cross", "paint", -X + .034, X - .034, yfr - .203, yfr - .167, z + e - .03, z + e + .03)
            m.ring("turntable_lower", "steel", [(.36, yfr * 0 - .166), (.42, -.166), (.42, -.150), (.36, -.150)], (0, yfr, z), (0, 1, 0), 28)
            for s in (1, -1):                                    # drawbar turns with the bogie
                m.beam("drawbar", "paint", (s * (X - .02), yfr - .185, z + .44), (s * .03, .62, z1 + c["bar"] - .10), .06, .07)
            m.tube("drawbar_eye", "steel", [(0, .62, z1 + c["bar"] - .14), (.05, .62, z1 + c["bar"] - .05), (0, .62, z1 + c["bar"]), (-.05, .62, z1 + c["bar"] - .05), (0, .62, z1 + c["bar"] - .14)], .018, 7)
            m.box("drawbar_cross", "paint", -.20, .20, .655, .70, z1 + c["bar"] * .5 - .03, z1 + c["bar"] * .5 + .03)
            m.into()
            m.ring("turntable_upper", "steel", [(.36, -.150), (.42, -.150), (.42, -.128), (.36, -.128)], (0, yfr, z), (0, 1, 0), 28)
            m.layout["bogie"] = dict(obj="$front_bogie", center=[0, round(yfr, 3), round(z, 3)])
    ybar = .62
    zeye = z1 + c["bar"]
    if not two:
        for s in (1, -1):
            m.beam("drawbar", "paint", (s * (X - .01), yfr - .065, z1 - .10), (s * .03, ybar, zeye - .10), .06, .075)
        m.box("drawbar_cross", "paint", -X * .52, X * .52, lerp(yfr - .065, ybar, .5) - .02, lerp(yfr - .065, ybar, .5) + .02, lerp(z1 - .1, zeye - .1, .5) - .03, lerp(z1 - .1, zeye - .1, .5) + .03)
        m.tube("drawbar_eye", "steel", [(0, ybar, zeye - .14), (.05, ybar, zeye - .05), (0, ybar, zeye), (-.05, ybar, zeye - .05), (0, ybar, zeye - .14)], .018, 7)
        m.group("$jack", (0, ybar, zeye - .32))
        m.tube("prop_stand", "steel", [(0, ybar + .12, zeye - .32), (0, .05, zeye - .32)], .022, 8)
        m.lathe("prop_foot", "steel", [(.09, .0), (.09, .02), (.03, .055)], (0, .01, zeye - .32), (0, 1, 0), 12)
        m.tube("prop_handle", "steel", [(-.09, ybar + .12, zeye - .32), (.09, ybar + .12, zeye - .32)], .009, 5)
        m.into()
        m.box("prop_clamp", "black", -.075, .075, ybar - .045, ybar + .05, zeye - .37, zeye - .27)
    # ---- bodies
    b = c["body"]
    if b in ("drop", "box", "tank"):
        k = dict(c); k["H"] = H
        if b == "drop":
            T.bed(m, k, z1, z0, yf, hw, yfr, .48)
            m.layout["crates"] += [dict(pos=[0, round(yf + .4, 3), z], part="truck") for z in (.95, -.95)]
        elif b == "box":
            T.body_van(m, k, z1, z0, yf, hw, yfr)
            m.layout["crates"] = [dict(pos=[0, round(yf + .42, 3), z], part="truck") for z in (.95, -.95)]
        else:
            k["big"] = True
            T.body_tanker(m, k, z1, z0, yf, hw, yfr)
        for z in zs:
            for s in (1, -1):
                pass
    elif b == "farm":                                            # two-wheel tipping cart with plank sides and harvest ladders
        T.bed(m, c, z1, z0, yf, hw, yfr, .50, "wood")
        for z, e in ((z1 - .02, 1), (z0 + .02, -1)):
            for x in (-.72, -.24, .24, .72):
                m.beam("harvest_ladder", "wood", (x, yf + .44, z + e * .02), (x, H, z + e * .22), .045, .035)
            for y in (.45, .75, .97):
                q = lerp(yf + .44, H, y)
                m.beam("harvest_ladder_rail", "wood", (-.86, q, z + e * (.02 + .2 * y)), (.86, q, z + e * (.02 + .2 * y)), .05, .03)
        m.layout["crates"].append(dict(pos=[0, round(yf + .4, 3), 0], part="farm"))
    elif b == "harvest":                                         # four-wheel hay wagon
        T.bed(m, c, z1, z0, yf, hw, yfr, .22, "wood")
        for z, e in ((z1 - .02, 1), (z0 + .02, -1)):
            for x in (-.85, -.42, 0, .42, .85):
                m.beam("hay_rave", "wood", (x, yf + .02, z + e * .035), (x, H, z + e * .10), .05, .04)
            for y in np.linspace(yf + .42, H - .06, 5):
                m.beam("hay_rave_rail", "wood", (-.96, y, z + e * (.035 + .065 * (y - yf) / (H - yf))), (.96, y, z + e * (.035 + .065 * (y - yf) / (H - yf))), .05, .03)
        m.layout["crates"] += [dict(pos=[0, round(yf + .4, 3), z], part="farm") for z in (.95, -.95)]
    elif b == "low":                                             # machinery carrier: deck between the bogies, ramps at the tail
        zi = z1 - 1.15
        yd = c["yb"] + .02
        for s in (1, -1):
            m.box("deck_girder", "paint", s * .72, s * .84, yd - .20, yd - .045, zs[1] + .62, zi + .06)
            m.prism("goose_neck", "paint", [(zi - .02, yd - .20), (zi - .02, yd - .046), (zi + .10, 1.12), (z1, 1.12), (z1, .96), (zi + .24, .96), (zi + .20, yd - .20)], "x", s * .50, s * .60)
            m.box("goose_neck_tie", "paint", s * .49, s * .80, yd - .19, yd - .06, zi - .05, zi + .05)
            m.box("rear_rail", "paint", s * .49, s * .61, yfr - .02, 1.02, z0 + .02, zs[1] + .64)
            m.box("rear_rail_tie", "paint", s * .50, s * .84, yd - .19, yd - .05, zs[1] + .55, zs[1] + .66)
            m.box("tail_beam", "paint", s * .10, s * 1.10, .92, 1.03, z0, z0 + .07)
            m.box("ramp_plate", "steel", s * .44, s * .92, 1.02, 1.045, z0 + .02, z0 + 1.85) if False else None
        for z in np.linspace(zs[1] + .70, zi - .06, 6):
            m.box("deck_bearer", "paint", -hw + .03, hw - .03, yd - .125, yd - .04, z - .04, z + .04)
        nb = 9
        for q in range(nb):
            a = lerp(-hw + .02, hw - .02, q / nb); e = lerp(-hw + .02, hw - .02, (q + 1) / nb)
            m.box("deck_plank", "wood", a + .004, e - .004, yd - .0385, yd, zs[1] + .64, zi - .02)
            m.prism("ramp_plank", "wood", [(zs[1] + .645, yd - .02), (zs[1] + .645, yd + .02), (zs[1] + .42, 1.075), (z0 + .01, 1.075), (z0 + .01, 1.035), (zs[1] + .40, 1.035)], "x", a + .004, e - .004)
        m.box("front_deck", "steel", -.70, .70, 1.115, 1.135, zi + .12, z1 - .02)
        m.ring("turntable", "steel", [(.34, .90), (.42, .90), (.42, .965), (.34, .965)], (0, 0, zs[0]), (0, 1, 0), 26)
        m.box("turntable_frame", "paint", -.60, .60, .87, .905, zs[0] - .30, zs[0] + .30)
        for s in (1, -1):
            m.box("bogie_post", "paint", s * .50, s * .60, R + .04, .872, zs[0] - .09, zs[0] + .09)
            m.beam("drawbar", "paint", (s * .42, .84, zs[0] + .25), (s * .03, ybar, zeye - .10), .07, .08)
            for z, a, e in ((zs[1], 28, 152),):
                m.beam("wheel_guard", "paint", (s * (trk / 2 - .14), 1.03, z - .50), (s * (trk / 2 - .14), 1.03, z + .40), .30, .01) if False else None
            for z in (zi - .5, zs[1] + 1.1):
                m.ring("lashing_ring", "steel", [(.045, -.008), (.061, -.008), (.061, .008), (.045, .008)], (s * (hw - .010), yd - .11, z), (1, 0, 0), 12)
        m.box("drawbar_brace", "paint", -.24, .24, .70, .745, lerp(zs[0] + .25, zeye - .1, .55) - .03, lerp(zs[0] + .25, zeye - .1, .55) + .03)
        m.tube("drawbar_eye", "steel", [(0, ybar, zeye - .14), (.05, ybar, zeye - .05), (0, ybar, zeye), (-.05, ybar, zeye - .05), (0, ybar, zeye - .14)], .018, 7)
        m.lathe("winch_drum", "steel", [(.12, -.22), (.12, -.20), (.06, -.19), (.06, .19), (.12, .20), (.12, .22)], (0, 1.26, z1 - .30), (1, 0, 0), 16)
        m.lathe("winch_rope", "rope", [(.095, -.19), (.095, .19)], (0, 1.26, z1 - .30), (1, 0, 0), 14)
        for s in (1, -1):
            m.box("winch_cheek", "paint", s * .22, s * .25, 1.13, 1.40, z1 - .42, z1 - .18)
        m.layout["crates"].append(dict(pos=[0, round(yd + .3, 3), round((zs[1] + zi) / 2 + .3, 3)], part="truck"))
        m.layout["carry"] = [0, round(yd, 3), round((zs[1] + .6 + zi) / 2, 3)]
    else:
        ho = trk / 2 - w / 2 - .055                              # body stands between the wheels
        zc = zs[0]
        for s in (1, -1):
            mudguard(m, s, trk / 2, zc, R, R + .07, w + .05, 12, 168)
            m.box("mudguard_bracket", "paint", s * (X - .03 if b != "light" else ho - .02), s * (trk / 2 - w * .35), R + R + .03, R + R + .062, zc - .05, zc + .05)
            if b != "light":
                m.box("mudguard_post", "paint", s * (X - .03), s * (X + .03), yfr - .002, R + R + .035, zc - .045, zc + .045)
        if b == "light":
            y1 = H - .72 + .25
            m.box("body_floor", "wood", -ho + .02, ho - .02, yf - .03, yf, z0 + .02, z1 - .02)
            for x in (-X, X):
                m.box("body_sill", "paint", x - .03, x + .03, yfr - .002, yf - .028, z0 + .03, z1 - .03)
            for s in (1, -1):
                m.box("body_side", "paint", s * (ho - .022), s * ho, yf - .05, y1, z0, z1)
                m.box("body_capping", "paint", s * (ho - .035), s * (ho + .015), y1 - .02, y1 + .015, z0 - .005, z1 + .005)
                for z in (z0 + .12, 0, z1 - .12):
                    m.box("body_rib", "paint", s * (ho - .003), s * (ho + .018), yf - .04, y1 - .02, z - .025, z + .025)
            for z, e in ((z1, -1), (z0, 1)):
                m.box("body_end", "paint", -ho + .021, ho - .021, yf - .05, y1, min(z, z + e * .022), max(z, z + e * .022))
            tilt(m, ho + .02, y1 - .10, H, z0 - .012, z1 + .012, 3, front=True)
            m.layout["crates"].append(dict(pos=[0, round(yf + .25, 3), 0], part="utility"))
        elif b == "water":
            a, bb = ho - .02, .40
            yc = yf + bb + .02
            N = 20
            ring = lambda k, z: [(a * k * math.copysign(abs(math.cos(t)) ** .85, math.cos(t)), yc + bb * k * math.copysign(abs(math.sin(t)) ** .85, math.sin(t)), z) for t in np.linspace(0, 2 * math.pi, N + 1)[:-1]]
            m.loft("water_tank", "paint", [ring(.80, z0 + .16), ring(.97, z0 + .19), ring(1, z0 + .24), ring(1, z1 - .24), ring(.97, z1 - .19), ring(.80, z1 - .16)])
            for z in (-.42, .42):
                m.tube("tank_strap", "black", [(x * 1.005, yc + (y - yc) * 1.005, q) for x, y, q in ring(1, z)], .012, 4, closed=True)
                for s in (1, -1):
                    m.prism("tank_cradle", "paint", [(s * (X - .05), yfr - .01), (s * (X + .04), yfr - .01), (s * a * .80, yc - bb * .60), (s * a * .45, yc - bb * .86), (s * (X - .05) * .8, yc - bb * .93)], "z", z - .035, z + .035)
            m.lathe("water_manhole", "paint", [(.20, -.04), (.20, .06), (.16, .08)], (0, yc + bb, 0), (0, 1, 0), 16)
            m.box("manhole_clamp", "steel", -.23, .23, yc + bb + .075, yc + bb + .10, -.02, .02)
            m.box("pump_locker", "paint", -.42, .42, yfr - .01, yf + .34, z0 + .02, z0 + .175)
            for s in (1, -1):
                m.lathe("water_tap", "brass", [(.025, 0), (.025, .06), (.014, .07), (.014, .12)], (s * .22, yf + .05, z0 + .022), (0, 0, -1), 8)
                m.box("tap_handle", "brass", s * .22 - .035, s * .22 + .035, yf + .075, yf + .09, z0 - .05, z0 - .03)
                m.box("tap_stem", "brass", s * .22 - .008, s * .22 + .008, yf + .06, yf + .08, z0 - .046, z0 - .034)
                m.decal(("text", "WATER", c["paint"], "#e4e0cf"), (s * (a + .008), yc + .06, 0), .62, .17, "x+" if s > 0 else "x-", .014)
                m.tube("suction_hose", "rubber", [(s * a * .86, yc - bb * .42 - .02, -.55), (s * a * .93, yc - bb * .5 - .03, 0), (s * a * .86, yc - bb * .42 - .02, .55)], .035, 8)
            m.layout["barrels"].append(dict(pos=[0, round(yc - .1, 3), 0], part="water"))
        else:                                                    # Coventry Climax type trailer pump
            m.box("pump_deck", "steel", -ho + .02, ho - .02, yfr - .002, yfr + .02, z0 + .02, z1 - .02)
            yd = yfr + .02
            m.cbox("pump_engine", "cast", -.17, .17, yd + .05, yd + .46, -.16, .42, .03)
            for z in (-.05, .32):
                m.box("engine_mount", "paint", -.24, .24, yd - .002, yd + .06, z - .03, z + .03)
            m.cbox("engine_cowl", "paint", -.21, .21, yd + .44, yd + .60, -.20, .50, .04)
            m.cbox("radiator_shell", "paint", -.23, .23, yd + .04, yd + .64, .49, .60, .03)
            m.box("radiator_core", "mesh", -.18, .18, yd + .10, yd + .56, .594, .608)
            m.lathe("radiator_cap", "brass", [(.03, 0), (.03, .025), (.015, .035)], (0, yd + .635, .545), (0, 1, 0), 10)
            m.lathe("pump_volute", "brass", [(.10, 0), (.20, .03), (.20, .14), (.12, .18), (.075, .20), (.075, .28)], (0, yd + .26, -.18), (0, 0, -1), 18)
            m.box("pump_foot", "paint", -.12, .12, yd - .002, yd + .10, -.34, -.22)
            for s in (1, -1):
                m.tube("delivery_branch", "brass", [(s * .10, yd + .40, -.27), (s * .22, yd + .46, -.30), (s * .30, yd + .46, -.42)], .032, 9)
                m.lathe("delivery_coupling", "brass", [(.045, 0), (.045, .04), (.035, .06)], (s * .30, yd + .46, -.41), (s * .5, 0, -1), 10)
                m.box("hose_box", "paint", s * (.29), s * (ho - .01), yd - .002, yd + .28, -.62, .50) if False else m.cbox("hose_box", "paint", s * .28, s * (ho - .02), yd - .002, yd + .27, -.10, .62, .012)
                m.box("hose_box_catch", "steel", s * .272, s * .284, yd + .16, yd + .22, .10, .16)
                m.tube("suction_hose", "rubber", [(s * .40, yd + .305, -.12), (s * .40, yd + .305, .64)], .042, 9)
            m.lathe("hose_reel", "red", [(.15, -.13), (.15, -.115), (.05, -.11), (.05, .11), (.15, .115), (.15, .13)], (0, yd + .17, z0 + .26), (1, 0, 0), 16)
            m.lathe("hose_reel_roll", "canvas", [(.125, -.11), (.125, .11)], (0, yd + .17, z0 + .26), (1, 0, 0), 16)
            for s in (1, -1):
                m.box("hose_reel_bracket", "paint", s * .13, s * .155, yd - .002, yd + .20, z0 + .20, z0 + .32)
            m.tube("exhaust_pipe", "rust", [(.17, yd + .36, .2), (.25, yd + .36, .2), (.25, yd + .74, .16), (.25, yd + .80, .05)], .02, 7)
            m.decal(("text", "N F S", c["paint"], "#8c1c18"), (.0, yd + .52, -.206), .26, .08, "z-", .008)
            m.layout["barrels"].append(dict(pos=[0, round(yd + .2, 3), .1], part="water"))
            m.layout["crates"].append(dict(pos=[.0, round(yd + .1, 3), -.45], part="utility"))
    # ---- lamps and plate
    ztl = z0 - (0 if b not in ("water", "pump") else -.02)
    yl = yfr - .10 if not low else .97
    xl = X + .20 if not low else .85
    if not low:
        m.box("rear_cross_beam", "paint", -X - .32 if big else -X - .20, X + .32 if big else X + .20, yfr - .125, yfr - .02, ztl + .005, ztl + .045)
    for s in (1, -1):
        m.box("tail_lamp_bracket", "black", s * (xl - .05), s * (xl + .05), yl - .06, yl + .06, ztl - .016, ztl + .010)
        tail_lamp(m, s, (s * xl, yl, ztl - .026), .034)
    plate(m, registration(id_, c.get("mil")), (0, yl, ztl - .014), "z-", .44, .10)
    if b != "pump":
        for s in (1, -1):
            m.lathe("reflector", "red", [(.03, 0), (.03, .012)], (s * (xl - .13), yl, ztl + .006), (0, 0, -1), 10)
    yb1 = {"low": 1.1, "farm": yf + .5, "harvest": yf + .4, "drop": yf + .5}.get(b, H)
    m.layout.update(kind="trailer", wheel=c["wheel"], hookup=[0, ybar, round(zeye - .02, 3)],
                    wheels=[dict(pos=[round(s * trk / 2, 4), round(R, 4), round(z, 4)], steer=False, mirror=s < 0) for z in zs for s in (1, -1)],
                    body=[[0, round((yfr + yb1) / 2, 3), round(z, 3), round(min(Wd, 2.2), 3), round(max(.4, yb1 - yfr + .1), 3)] for z in np.linspace(z0 + .6, z1 - .6, 2 if L < 3 else 3)])
    if big and not low:
        tow_hitch(m, yfr - .07, ztl - .03)
    return m.save()
