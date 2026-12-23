"""Farm tractors, a crawler, a road roller, a dumper, a fork lift and the mounted field implements. Dimensions in metres."""
import math
import numpy as np
from geo import Model, lerp
from kit import *
from cars_gb import seatpos
import wheels_gb

ORG, GRN, GREY, RED = "#c8551f", "#3f5a38", "#8d9292", "#97231b"
W = {
    "gb_fordson_n": dict(wb=1.60, tf=1.12, tr=1.16, kind="n", paint=ORG, wf="gb_wheel_steel_front", wr="gb_wheel_steel_rear", hood=1.20, wing="flat"),
    "gb_fordson_n_war": dict(wb=1.60, tf=1.12, tr=1.20, kind="n", paint=GRN, wf="gb_wheel_tractor_front", wr="gb_wheel_tractor_rear", hood=1.20, wing="flat"),
    "gb_fordson_e27n": dict(wb=1.956, tf=1.24, tr=1.32, kind="e27", paint="#28407a", paint2=ORG, wf="gb_wheel_tractor_front", wr="gb_wheel_tractor_rear", hood=1.42, wing="shell", pto=True),
    "gb_ferguson_te20": dict(wb=1.778, tf=1.22, tr=1.30, kind="te20", paint=GREY, wf="gb_wheel_te20_front", wr="gb_wheel_te20_rear", hood=1.20, wing="shell"),
    "gb_david_brown_vak1": dict(wb=1.80, tf=1.24, tr=1.34, kind="db", paint=RED, wf="gb_wheel_db_front", wr="gb_wheel_db_rear", hood=1.28, wing="shell"),
    "gb_david_brown_cropmaster": dict(wb=1.81, tf=1.26, tr=1.30, kind="db", crop=True, paint=RED, wf="gb_wheel_db_front", wr="gb_wheel_db_rear", hood=1.34, wing="shell"),
    "gb_david_brown_vig1": dict(wb=1.80, tf=1.26, tr=1.34, kind="db", tug=True, paint="#50597a", wf="gb_wheel_db_front", wr="gb_wheel_db_rear", hood=1.28, wing="shell"),
    "gb_field_marshall_1": dict(wb=1.80, tf=1.26, tr=1.30, kind="fm", paint="#2f5a3a", wf="gb_wheel_fm_front", wr="gb_wheel_fm_rear", hood=1.42, wing="shell"),
    "gb_field_marshall_2": dict(wb=1.80, tf=1.30, tr=1.34, kind="fm", mk2=True, paint="#2f5a3a", wf="gb_wheel_fm_front", wr="gb_wheel_fm_rear", hood=1.42, wing="shell"),
    "gb_fowler_vf": dict(kind="crawler", paint="#d08a2a"),
    "gb_aveling_roller": dict(kind="roller", paint="#3c6b45", paint2="#8f2018"),
    "gb_muirhill_dumper": dict(kind="dumper", paint="#c79a26"),
    "gb_climax_forklift": dict(kind="fork", paint="#c79a26", paint2="#26282a"),
    "gb_implement_plough": dict(kind="plough", paint="#28407a"),
    "gb_implement_drill": dict(kind="drill", paint="#b0501e"),
    "gb_implement_mower": dict(kind="mower", paint="#97231b"),
}


def build(id_):
    c = W[id_]
    k = c["kind"]
    imp = k in ("plough", "drill", "mower")
    m = Model(id_, c["paint"], c.get("paint2"), dirt=.4, mats=dict(seat="#3a332a", trim="#3a332a"), **(dict(kind="parts") if imp else {}))
    if not imp:
        m.layout.update(seats=[], crates=[], barrels=[], spin=[])
    {"crawler": crawler, "roller": roller, "dumper": dumper, "fork": forklift, "plough": plough, "drill": drill, "mower": mower}.get(k, wheeled)(m, id_, c)
    return m.save()


def pan_seat(m, y, z, x=0., post=None, mat="paint"):
    """Pressed steel tractor seat on a sprung bar."""
    P = lambda u, v: (x + (2 * v - 1) * .215 * (1 - .25 * max(0, u - .55) ** 2 * 4), y + .10 * abs(2 * v - 1) ** 3 + (.17 * max(0, (u - .62) / .38) ** 1.6) - .015 * math.sin(math.pi * u), z + .19 - .40 * u)
    m.sheet("seat_pan", mat, P, np.linspace(0, 1, 9), np.linspace(0, 1, 9), .010, ref=(x, y - 3, z))
    if post:
        m.beam("seat_spring", "steel", (x, post[0], post[1]), (x, y - .035, z + .06), .06, .014)
        m.box("seat_boss", "black", x - .05, x + .05, y - .045, y - .004, z - .04, z + .10)


def fender(m, s, x0, x1, z, y, r, a0, a1, mat="paint", side=True, n=12):
    A = np.radians(np.linspace(a0, a1, n))
    m.sheet("wing_top", mat, lambda u, v: (s * lerp(x0, x1, v), y + (r - .03 * v ** 3) * math.sin(u), z + (r - .03 * v ** 3) * math.cos(u)), A, (0, .5, .8, 1), .010, ref=(s * x0, y, z))
    if side:                                                    # inner guard plate
        m.sheet("wing_side", mat, lambda u, v: (s * x0, y + r * .999 * math.sin(u) * lerp(.45, 1, v), z + r * .999 * math.cos(u) * lerp(.45, 1, v)), A, (0, 1), .010, ref=(s * 9, y, z))


def lamps(m, x, y, z, r=.075, stalk=None, mat="paint"):
    for s in (1, -1):
        headlamp(m, s, (s * x, y, z), r, body=mat, stand=(s * (stalk or x), y - .16, z - .03), rim="chrome")


def body_boxes(m, hw, z0, z1, y0, y1, n=3):
    return [[0, round((y0 + y1) / 2, 3), round(lerp(z0 + hw, z1 - hw, k / (n - 1)), 3), round(2 * hw, 3), round(y1 - y0, 3)] for k in range(n)]


def wheeled(m, id_, c):
    k = c["kind"]
    f, r = wheels_gb.W[c["wf"]], wheels_gb.W[c["wr"]]
    R1, R2, wb = f["d"] / 2, r["d"] / 2, c["wb"]
    zf, zb = wb / 2, -wb / 2
    tf, tr = c["tf"], c["tr"]
    yh = c["hood"]
    P2 = "paint2" if c.get("paint2") else "paint"
    yax = R2 + .02
    # ---- unit-construction transmission: rear axle housing, gearbox, engine, front support
    m.cbox("rear_axle_case", "paint", -.17, .17, yax - .22, yax + .22, zb - .25, zb + .26, .05)
    for s in (1, -1):
        m.lathe("axle_trumpet", "paint", [(.17, .14), (.13, .24), (.085, tr / 2 - r["w"] * .52), (.10, tr / 2 - r["w"] * .50), (.10, tr / 2 - r["w"] * .3)], (0, R2, zb), (s, 0, 0), 12)
        m.lathe("brake_drum", "paint", [(.16, .30), (.17, .31), (.17, .38), (.15, .39)], (0, R2, zb), (s, 0, 0), 14)
    y0 = yax - .19
    ze0, ze1 = zb + .88, zf - (.02 if k != "fm" else -.12)
    m.cbox("gearbox_case", "paint", -.155, .155, y0 + .02, yax + .18, zb + .24, ze0 + .02, .05)
    ye = yh - .27 if k in ("n", "e27") else yh - .22
    if k != "fm":
        m.cbox("engine_block", "cast" if k == "te20" else "paint", -.145, .145, y0 + .10, ye - .10, ze0, ze1 - .10, .03)
        m.cbox("cylinder_head", "cast", -.12, .12, ye - .105, ye - .015, ze0 + .05, ze1 - .15, .02)
        m.cbox("sump", "paint" if k != "te20" else "alu", -.14, .14, y0 - .04, y0 + .12, ze0 + .015, ze1 - .09, .04)
        for q in range(4):
            z = lerp(ze0 + .12, ze1 - .22, q / 3)
            m.lathe("spark_plug", "white", [(.010, 0), (.012, .015), (.006, .045)], (.05, ye - .020, z), (.4, 1, 0), 7)
            m.tube("plug_lead", "black", [(.068, ye + .022, z), (.15, ye - .06, z), (.165, ye - .20, (ze0 + ze1) / 2)], .005, 4)
        m.lathe("magneto", "black", [(.055, -.06), (.055, .05), (.03, .08)], (.175, ye - .22, (ze0 + ze1) / 2), (0, 0, 1), 10)
        m.box("magneto_bracket", "paint", .13, .20, ye - .30, ye - .262, (ze0 + ze1) / 2 - .06, (ze0 + ze1) / 2 + .06)
        m.tube("inlet_manifold", "cast", [(-.14, ye - .14, ze0 + .12), (-.20, ye - .15, ze0 + .15), (-.20, ye - .15, ze1 - .26), (-.14, ye - .14, ze1 - .23)], .030, 8)
        m.lathe("carburettor", "alu", [(.03, 0), (.04, .02), (.04, .09), (.025, .12)], (-.20, ye - .165, (ze0 + ze1) / 2 - .02), (0, -1, 0), 10)
        m.lathe("oil_filter", "black", [(.045, 0), (.05, .02), (.05, .13), (.03, .15)], (-.185, y0 + .14, ze1 - .30), (0, 1, 0), 12)
        m.box("oil_filter_base", "paint", -.21, -.13, y0 + .12, y0 + .155, ze1 - .35, ze1 - .25)
    # front axle and support
    m.cbox("front_support", "paint" if k != "te20" else "cast", -.13, .13, R1 + .05, y0 + .20, ze1 - .11, zf + .10, .03)
    m.lathe("axle_pivot", "steel", [(.035, -.16), (.035, .15)], (0, R1 + .075, zf), (0, 0, 1), 10)
    a_ = tf / 2 - f["w"] * .55
    if k == "te20":
        for s in (1, -1):
            m.beam("front_axle", "paint", (0, R1 + .085, zf), (s * (a_ - .05), R1 + .05, zf - .03), .06, .075)
            m.tube("radius_rod", "paint", [(s * (a_ - .08), R1 + .02, zf - .03), (s * .15, y0 + .06, ze0 + .02)], .018, 7)
    else:
        m.tube("front_axle", "paint", [(-a_ + .04, R1 + .05, zf), (-.20, R1 + .09, zf), (.20, R1 + .09, zf), (a_ - .04, R1 + .05, zf)], .040, 8)
        if k in ("n", "e27"):
            for s in (1, -1):
                m.tube("radius_rod", "paint", [(s * (a_ - .12), R1 + .06, zf - .02), (s * .10, y0 + .02, ze0 + .10)], .016, 7)
    for s in (1, -1):
        m.lathe("king_pin", "steel", [(.030, -.09), (.030, .11), (.018, .125)], (s * (a_ - .03), R1 + .03, zf - (.03 if k == "te20" else 0)), (0, 1, 0), 9)
        m.lathe("stub_axle", "steel", [(.024, 0), (.022, .16)], (s * (a_ - .03), R1, zf), (s, 0, 0), 8)
        m.beam("steering_arm", "steel", (s * (a_ - .03), R1 + .11, zf - .01), (s * (a_ - .06), R1 + .12, zf - .18), .03, .016)
    m.tube("track_rod", "steel", [(-a_ + .06, R1 + .12, zf - .17), (a_ - .06, R1 + .12, zf - .17)], .012, 6)
    m.tube("drag_link", "steel", [(-a_ + .10, R1 + .12, zf - .17), (-.21, yax + .06, zb + .62)], .013, 6)
    m.lathe("drop_arm_boss", "steel", [(.03, 0), (.03, .07)], (-.150, yax + .06, zb + .62), (-1, 0, 0), 8)
    # ---- hood by make
    zr = zf + .16
    zs = zb + .62
    yb = ye - .02
    if k in ("n", "e27"):
        hw = .235 if k == "n" else .25
        m.cbox("radiator_side", P2 if k == "e27" else "paint", -hw, hw, y0 + .20, y0 + .27, zf + .015, zr, .02)
        for s in (1, -1):
            m.cbox("radiator_side", "paint", s * (hw - .045), s * hw, y0 + .26, yh - .10, zf + .02, zr - .004, .012)
        m.cbox("header_tank", "paint", -hw, hw, yh - .12, yh + .015, zf + .012, zr + .004, .035)
        m.box("radiator_core", "mesh", -hw + .04, hw - .04, y0 + .265, yh - .115, zf + .05, zr - .035)
        m.decal(("text", "FORDSON", c["paint"], "#f0e8d0" if k == "e27" else "#e6b08a"), (0, yh - .053, zr + .008), .30, .06, "z+", .006)
        m.lathe("radiator_cap", "paint", [(.04, 0), (.04, .025), (.028, .035)], (0, yh + .012, zf + .09), (0, 1, 0), 10)
        for q in range(7):
            m.box("radiator_guard_bar", "paint", -hw + .05 + q * (2 * hw - .11) / 6, -hw + .06 + q * (2 * hw - .11) / 6, y0 + .262, yh - .112, zr - .036, zr - .024)
        bx = bonnet(m, [(zs, hw * .86, yh - .22, yh - .01, 3.2), (zf + .02, hw * .97, yh - .22, yh, 3.2)], hinge=False, name="fuel_tank")
        m.lathe("fuel_cap", "black", [(.035, 0), (.035, .02), (.02, .03)], (0, yh - .012, zs + .24), (0, 1, 0), 10)
        m.box("tank_bracket", "black", -.10, .10, ye - .06, yh - .21, zs + .14, zs + .20)
        m.box("fan_shroud", "paint", -.16, .16, ye - .30, yh - .14, zf - .04, zf + .055)
        m.lathe("air_washer", "paint", [(.095, 0), (.095, .30), (.06, .33)], (.255, yax + .18, ze0 + .06), (0, 1, 0), 14)
        m.box("air_washer_bracket", "paint", .13, .20, yax + .20, yax + .26, ze0 + .01, ze0 + .11)
        m.tube("air_pipe", "paint", [(.255, yax + .50, ze0 + .06), (.255, ye - .01, ze0 + .06), (.10, ye - .01, ze0 + .06), (-.10, ye - .005, ze0 + .09), (-.19, ye - .13, ze0 + .15)], .026, 8)
        if k == "n":
            m.tube("exhaust_pipe", "rust", [(-.20, ye - .15, ze0 + .3), (-.27, ye - .18, ze0 + .3), (-.28, y0 + .16, ze0 + .2), (-.28, y0 + .10, zb + .4), (-.28, y0 + .08, zb + .30)], .028, 8)
            m.box("exhaust_bracket", "paint", -.27, -.15, y0 + .115, y0 + .14, zb + .5, zb + .54)
            m.layout["exhaust"] = [-.28, round(y0 + .08, 3), round(zb + .28, 3)]
        else:
            m.tube("exhaust_pipe", "rust", [(-.20, ye - .15, ze0 + .4), (-.31, ye - .14, ze0 + .4), (-.31, yh + .1, ze0 + .4), (-.31, 2.06, ze0 + .4)], .026, 8)
            m.lathe("exhaust_silencer", "rust", [(.026, -.02), (.055, 0), (.055, .30), (.026, .32)], (-.31, yh + .02, ze0 + .4), (0, 1, 0), 12)
            m.layout["exhaust"], m.layout["exhaust_up"] = [-.31, 2.08, round(ze0 + .4, 3)], True
            lamps(m, .31, yh - .20, zf + .06, .070, stalk=.245)
            for s in (1, -1):
                m.box("lamp_arm", "paint", s * .22, s * .33, yh - .375, yh - .345, zf + .02, zf + .055)
        dashz = zs - .01
    elif k == "te20":
        hw = .245
        st = [(zs + .02, hw * .92, yh - .20, yh + .02, 4.), (zf - .05, hw, yh - .26, yh + .01, 3.4), (zf + .13, hw * .94, y0 + .20, yh - .02, 3.4), (zf + .21, hw * .72, y0 + .24, yh - .13, 3.)]
        bonnet(m, st, hinge=False, cap=(True, False))
        P = lambda u, v, d=0.: (u * .168, lerp(y0 + .26, yh - .165, v), zf + .205 + d)
        m.sheet("grille_frame", "paint", lambda u, v: P(u, v), (-1.12, -1, 0, 1, 1.12), (-.06, 0, 1, 1.06), .03, [(-1, 1, 0, 1)], ref=(0, .8, 0))
        m.sheet("radiator_core", "mesh", lambda u, v: P(u, v, -.03), (-1.05, 0, 1.05), (-.03, 1.03), .03, ref=(0, .8, 0))
        for q in np.linspace(-.9, .9, 11):
            m.tube("grille_bar", "paint", [P(q, -.03, -.002), P(q, 1.03, -.002)], .006, 5)
        m.box("grille_centre", "paint", -.012, .012, y0 + .24, yh - .15, zf + .19, zf + .215)
        m.decal(("text", "FERGUSON", "#23324a", "#e2e2dc"), (0, yh - .085, zf + .225), .19, .05, "z+", .02)
        m.box("badge_backing", "paint", -.10, .10, yh - .115, yh - .055, zf + .15, zf + .212)
        m.lathe("fuel_cap", "black", [(.035, 0), (.035, .02), (.02, .03)], (0, yh + .012, zs + .30), (0, 1, 0), 10)
        m.box("tank_support", "black", -.09, .09, ye - .04, yh - .10, zs + .18, ze1 - .15)
        m.tube("exhaust_pipe", "rust", [(-.20, ye - .15, ze0 + .3), (-.25, y0 + .10, ze0 + .24), (-.25, y0 + .02, ze0 - .1), (-.25, y0 - .0, zb - .02)], .024, 8)
        m.lathe("exhaust_silencer", "rust", [(.024, -.2), (.05, -.17), (.05, .17), (.024, .2)], (-.25, y0 + .02, ze0 - .16), (0, 0, 1), 12)
        m.box("exhaust_bracket", "paint", -.25, -.14, y0 + .03, y0 + .055, zb + .5, zb + .54)
        m.layout["exhaust"] = [-.25, round(y0, 3), round(zb - .05, 3)]
        for s in (1, -1):
            for q in (0, 1):
                m.tube("hood_stay", "paint", [(s * .13, y0 + .24 + q * .0, zf + .09 - q * .5), (s * .215, yh - .20, zf + .09 - q * .5)], .009, 5)
        lamps(m, .33, yh - .06, zf + .02, .066, stalk=.29)
        for s in (1, -1):
            m.box("lamp_arm", "paint", s * .225, s * .31, yh - .235, yh - .205, zf - .025, zf + .01)
        dashz = zs + .01
    elif k == "db":
        hw = .275
        crop = c.get("crop")
        yy = yh
        st = [(zs + .02, .33, yax + .10, yy + .03, 4.), (zs + .30, hw, y0 + .30, yy + .005, 3.8), (zf + .05, hw * .96, y0 + .24, yy - .02, 3.4), (zf + .24, hw * .78, y0 + .30, yy - .09, 3.)]
        bx = bonnet(m, st, hinge=True, cap=(True, False))
        louvres(m, bx, yax + .34, yax + .52, zs + .36, zf - .06, 9)
        P = lambda u, v, d=0.: (u * .20, lerp(y0 + .33, yy - .13, v), zf + .245 - .02 * v - .03 * u * u + d)
        us = (-1.1, -1, -.5, 0, .5, 1, 1.1)
        m.sheet("grille_frame", "paint", P, us, (-.05, 0, 1, 1.07), .035, [(-1, 1, 0, 1)], ref=(0, .8, 0))
        m.sheet("radiator_core", "mesh", lambda u, v: P(u, v, -.03), (-1.05, -.5, 0, .5, 1.05), (-.03, 1.03), .03, ref=(0, .8, 0))
        for q in np.linspace(-.88, .88, 9):
            m.tube("grille_bar", "alu" if crop else "paint", [P(q, -.02, .0), P(q, 1.02, .0)], .008, 5)
        m.decal(("text", "DAVID BROWN", c["paint"], "#f0d9a0"), (0, yy - .075, zf + .222), .22, .042, "z+", .03)
        m.box("badge_backing", "paint", -.12, .12, yy - .108, yy - .05, zf + .14, zf + .205)
        # wide scuttle sheltering driver and passenger
        sw = .46
        m.sheet("scuttle_cowl", "paint", lambda u, v: (sw * (2 * v - 1), lerp(yax + .06, yh + .10 - .10 * abs(2 * v - 1) ** 3, u), zs + .07 - .10 * abs(2 * v - 1) ** 2.5 + .05 * (1 - u)), np.linspace(0, 1, 5), np.linspace(0, 1, 13), .014, ref=(0, .9, zs - 3))
        m.box("scuttle_foot", "paint", -sw + .02, sw - .02, yax + .03, yax + .062, zs - .03, zs + .10)
        if c.get("tug") or crop:
            m.tube("exhaust_pipe", "rust", [(-.20, ye - .15, ze0 + .3), (-.24, y0 + .22, ze0 + .24), (-.25, y0 + .06, ze0 - .1), (-.25, y0 + .02, zb - .02)], .024, 8)
            m.box("exhaust_bracket", "paint", -.25, -.14, y0 + .05, y0 + .075, zb + .5, zb + .54)
            m.layout["exhaust"] = [-.25, round(y0, 3), round(zb - .05, 3)]
        else:
            m.tube("exhaust_pipe", "rust", [(-.18, yh - .02, zf - .28), (-.18, yh + .50, zf - .28)], .026, 8)
            m.lathe("exhaust_silencer", "rust", [(.026, -.02), (.05, 0), (.05, .26), (.026, .28)], (-.18, yh + .09, zf - .28), (0, 1, 0), 12)
            m.layout["exhaust"], m.layout["exhaust_up"] = [-.18, round(yh + .52, 3), round(zf - .28, 3)], True
        lamps(m, .36, yh - .17, zf + .02, .072, stalk=.32)
        for s in (1, -1):
            m.box("lamp_arm", "paint", s * .235, s * .345, yh - .345, yh - .315, zf - .025, zf + .01)
        dashz = zs - .05
        if c.get("tug"):                                        # RAF tug: winch, ballast front bumper, full mudwings
            m.cbox("front_bumper", "paint", -.62, .62, R1 + .10, R1 + .30, zf + .42, zf + .50, .015)
            for s in (1, -1):
                m.beam("bumper_iron", "paint", (s * .11, y0 + .17, zf - .02), (s * .22, R1 + .20, zf + .43), .06, .08)
                fender(m, s, .43, .72, zf, R1, R1 + .08, 25, 165, side=False)
                for a in (45, 145):
                    t = math.radians(a)
                    m.tube("front_wing_stay", "paint", [(s * .34, R1 + .30, zf + .02), (s * .47, R1 + (R1 + .07) * math.sin(t), zf + (R1 + .07) * math.cos(t))], .012, 6)
                m.tube("front_wing_stay", "paint", [(s * .12, y0 + .14, zf), (s * .36, R1 + .31, zf + .02)], .016, 6)
            m.decal(("raf",), (0, yh - .36, zs - .0), .01, .01, "z-", .001) if False else None
    else:                                                        # Field Marshall single-cylinder two-stroke diesel
        hw = .27
        m.cbox("cylinder_block", "paint", -.20, .20, y0 + .02, yh - .30, ze0 - .02, zf + .10, .05)
        m.cbox("cylinder_head", "paint", -.15, .15, y0 + .16, y0 + .46, zf + .09, zf + .20, .03)
        m.lathe("cartridge_starter", "steel", [(.030, 0), (.034, .02), (.034, .10), (.020, .12)], (.08, y0 + .36, zf + .19), (0, 0, 1), 10)
        bx = bonnet(m, [(zs + .02, hw * .95, yh - .34, yh, 5.), (zf + .10, hw, yh - .34, yh - .005, 5.)], hinge=False)
        m.cbox("radiator_shell", "paint", -hw - .015, hw + .015, yh - .42, yh + .015, zf + .09, zf + .26, .035)
        m.box("radiator_core", "mesh", -hw + .035, hw - .035, yh - .385, yh - .075, zf + .24, zf + .2615)
        for q in np.linspace(-.92, .92, 9):
            m.box("radiator_slat", "alu", q * (hw - .04) - .006, q * (hw - .04) + .006, yh - .396, yh - .064, zf + .256, zf + .275)
        m.decal(("text", "MARSHALL", c["paint"], "#e8c65a"), (0, yh - .035, zf + .264), .30, .046, "z+", .006)
        m.lathe("radiator_cap", "chrome", [(.035, 0), (.035, .025), (.02, .035)], (0, yh + .013, zf + .18), (0, 1, 0), 10)
        m.box("radiator_foot", "paint", -.17, .17, yh - .43, yh - .28, zf + .02, zf + .12)
        zw = lerp(ze0, zf, .30)
        m.lathe("crankshaft", "steel", [(.05, -.36), (.05, .36)], (0, y0 + .26, zw), (1, 0, 0), 10)
        m.group("$flywheel", (.36, y0 + .26, zw))
        m.ring("flywheel_rim", "paint", [(.24, -.045), (.29, -.05), (.29, .05), (.24, .045)], (.34, y0 + .26, zw), (1, 0, 0), 28)
        m.lathe("flywheel_web", "paint", [(.245, -.012), (.245, .012)], (.34, y0 + .26, zw), (1, 0, 0), 28)
        m.lathe("flywheel_boss", "steel", [(.07, 0), (.07, .05), (.04, .06)], (.345, y0 + .26, zw), (1, 0, 0), 12)
        for q in range(5):
            t = 2 * math.pi * q / 5
            m.beam("flywheel_rib", "paint", (.356, y0 + .26 + .06 * math.cos(t), zw + .06 * math.sin(t)), (.356, y0 + .26 + .24 * math.cos(t), zw + .24 * math.sin(t)), .03, .016)
        m.group("$pulley", (-.34, y0 + .26, zw))
        m.lathe("clutch_pulley", "steel", [(.19, -.05), (.20, 0), (.19, .11)], (-.30, y0 + .26, zw), (-1, 0, 0), 24)
        m.lathe("pulley_boss", "paint", [(.08, .10), (.08, .14), (.05, .15)], (-.30, y0 + .26, zw), (-1, 0, 0), 12)
        for q in range(3):
            t = 2 * math.pi * q / 3
            m.box("pulley_bolt", "black", -.42, -.40, y0 + .26 + .14 * math.cos(t) - .015, y0 + .26 + .14 * math.cos(t) + .015, zw + .14 * math.sin(t) - .015, zw + .14 * math.sin(t) + .015)
        m.into()
        m.layout["spin"] += [dict(obj="$flywheel", center=[.36, round(y0 + .26, 4), round(zw, 4)], axis=[1, 0, 0]), dict(obj="$pulley", center=[-.34, round(y0 + .26, 4), round(zw, 4)], axis=[1, 0, 0])]
        ex = (.13, zf - .20)
        m.tube("exhaust_pipe", "rust", [(ex[0], yh - .02, ex[1]), (ex[0], 2.02, ex[1])], .035, 9)
        m.lathe("exhaust_silencer", "rust", [(.036, -.02), (.085, .02), (.085, .40), (.036, .46)], (ex[0], yh + .05, ex[1]), (0, 1, 0), 14)
        m.lathe("air_cleaner", "paint", [(.06, 0), (.06, .16), (.09, .17), (.09, .22), (.04, .25)], (-.13, yh - .01, zf - .42), (0, 1, 0), 14)
        m.layout["exhaust"], m.layout["exhaust_up"] = [ex[0], 2.04, round(ex[1], 3)], True
        lamps(m, .36, yh - .12, zf + .12, .078, stalk=.33)
        for s in (1, -1):
            m.box("lamp_arm", "paint", s * .25, s * .355, yh - .295, yh - .265, zf + .075, zf + .11)
        for s in (1, -1):
            for z in (ze0 + .1, zf - .05):
                m.box("bonnet_stay", "paint", s * .19, s * .235, yh - .36, yh - .29, z - .02, z + .02)
        dashz = zs + .01
    # ---- controls
    if k != "db":
        m.cbox("dash_box", "paint" if k != "te20" else "paint", -.17, .17, yh - .24, yh + .005, dashz - .03, dashz + .04, .02)
    m.decal(("dial", "row"), (0, yh - .10 + (.03 if k == "db" else 0), dashz - (.035 if k != "db" else -.095)), .22, .075, "z-", .006 if k != "db" else .008)
    sy = yax + (.42 if k != "db" else .40)
    sz = zb - (.02 if k != "te20" else .0)
    tl = 58 if k in ("te20", "fm") else 50
    xs = -.0 if k != "db" else -.20
    swy, swz = yh + .10, dashz - .17
    steering_wheel(m, xs, swy, swz, tl, .20, .30, 3 if k != "te20" else 4)
    m.tube("steering_column", "steel", [(xs, swy - .02 * 1, swz + .02), (xs, yh - .12, dashz + .02)], .018, 7)
    m.cbox("steering_box", "paint", xs - .06, xs + .06, yh - .30 if k != "db" else yh - .20, yh - .10 if k != "db" else yh - .04, dashz - .025, dashz + (.08 if k != "db" else .19), .02)
    m.box("steering_box_stay", "paint", xs - .05 if k != "db" else -.10, xs + .05 if k != "db" else .10, yax + .10, yh - .26 if k != "db" else yax + .16, dashz + .0, dashz + .06)
    for s in (1, -1):
        m.box("foot_plate", "steel", s * .14, s * .44, yax - .06, yax - .045, zb + .40, zb + .86)
        m.beam("foot_plate_bracket", "paint", (s * .13, yax - .08, zb + .62), (s * .42, yax - .066, zb + .62), .05, .02)
        m.beam("pedal_arm", "steel", (s * .15, yax + .02, zb + .52), (s * .25, yax + .13, zb + .72), .018, .025)
        m.box("pedal_pad", "rubber", s * .20, s * .30, yax + .10, yax + .115, zb + .68, zb + .77)
    m.tube("gear_lever", "steel", [(0, yax + .16, zb + .44), (.02, yax + .36, zb + .46), (.03, yax + .46, zb + .40)], .010, 6)
    m.lathe("gear_knob", "black", [(.012, -.02), (.024, 0), (.012, .02)], (.03, yax + .47, zb + .397), (0, 1, 0), 8)
    # wings
    x0, x1 = tr / 2 - r["w"] / 2 - .035, tr / 2 + r["w"] / 2 + .02
    if c["wing"] == "flat":                                     # Model N: rear plates that also carry the tool boxes
        for s in (1, -1):
            fender(m, s, x0, x1 - .04, zb, R2, R2 + .07, 72, 200)
            for a in (85, 140, 185):
                t = math.radians(a)
                m.tube("wing_stay", "black", [(s * .16, yax + .05, zb + .12 * math.cos(t)), (s * (x0 + .01), R2 + (R2 + .05) * math.sin(t), zb + (R2 + .05) * math.cos(t))], .012, 6)
            m.cbox("tool_box", "paint", s * (x0 - .13), s * (x0 + .002), R2 + .18, R2 + .34, zb - .20, zb + .14, .012)
    else:
        for s in (1, -1):
            fender(m, s, x0, x1, zb, R2, R2 + .075, 28 if k == "db" else 45, 170)
            for a in (60, 115, 165):
                t = math.radians(a)
                m.tube("wing_stay", "paint", [(s * .16, yax + .06, zb + .15 * math.cos(t)), (s * (x0 + .008), R2 + (R2 * .62) * math.sin(t), zb + (R2 * .62) * math.cos(t))], .014, 6)
    if k == "db":                                               # two-man bench between the wings
        m.cbox("bench_cushion", "seat", -.42, .42, sy - .09, sy, sz - .20, sz + .22, .03)
        m.box("bench_base", "paint", -.40, .40, yax + .205, sy - .085, sz - .18, sz + .19)
        m.prism("bench_back", "seat", [(sz - .15, sy - .02), (sz - .24, sy - .02), (sz - .30, sy + .34), (sz - .24, sy + .35)], "x", -.42, .42)
        m.sheet("bench_shell", "paint", lambda u, v: (.44 * (2 * v - 1), lerp(yax + .16, sy + .36, u), sz - .245 - .065 * u), (0, 1), (0, 1), .012, ref=(0, sy, sz + 3))
        seatpos(m, -.20, sy + .01, sz, True, x1, 3)
        seatpos(m, .20, sy + .01, sz, False, x1, 3)
    else:
        pan_seat(m, sy, sz, 0, (yax + .20, zb + .20 if k != "te20" else zb + .24), "paint" if k != "fm" else "black")
        m.box("seat_spring_foot", "paint", -.05, .05, yax + .17, yax + .23, zb + .15, zb + .27)
        seatpos(m, 0, sy + .03, sz, True, x1, 3)
    # rear: drawbar, power take-off, linkage
    ztail = zb - .25
    yd = .44
    m.beam("drawbar", "steel", (0, yd, zb + .02), (0, yd, ztail - .20), .08, .03)
    for s in (1, -1):
        m.beam("drawbar_hanger", "paint", (s * .10, yax - .20, ztail + .06), (s * .04, yd + .0, ztail - .02), .05, .025)
    tow_hitch(m, yd + .02, ztail - .21, ring=False)
    m.lathe("pto_shaft", "steel", [(.05, 0), (.05, .05), (.022, .055), (.022, .13)], (0, yax - .02, ztail), (0, 0, -1), 10)
    m.box("pto_guard", "black", -.07, .07, yax + .045, yax + .058, ztail - .13, ztail + .02)
    if k in ("te20", "e27") or c.get("crop"):
        for s in (1, -1):
            m.beam("lift_arm", "steel", (s * .19, yax + .24, zb - .13), (s * .27, yax + .20, ztail - .22), .03, .045)
            m.tube("lift_rod", "steel", [(s * .27, yax + .20, ztail - .20), (s * .30, yd + .05, ztail - .22)], .012, 6)
            m.beam("lower_link", "steel", (s * .20, yax - .17, ztail + .10), (s * .33, yd + .04, ztail - .40), .02, .045)
            m.box("link_bracket", "paint", s * .15, s * .22, yax - .21, yax - .13, ztail + .05, ztail + .16)
        m.cbox("lift_cover", "paint", -.15, .15, yax + .19, yax + .30, zb - .22, zb + .14, .03)
        m.lathe("lift_shaft", "steel", [(.028, -.21), (.028, .21)], (0, yax + .24, zb - .13), (1, 0, 0), 8)
    if c.get("tug"):
        m.lathe("winch_drum", "steel", [(.15, -.16), (.15, -.14), (.07, -.13), (.07, .13), (.15, .14), (.15, .16)], (0, yax + .34, ztail - .06), (1, 0, 0), 16)
        m.lathe("winch_rope", "rope", [(.11, -.13), (.11, .13)], (0, yax + .34, ztail - .06), (1, 0, 0), 14)
        for s in (1, -1):
            m.box("winch_cheek", "paint", s * .16, s * .19, yax + .10, yax + .42, ztail - .16, ztail + .06)
    m.box("lamp_board", "black", x0 - .02, x0 + .12, R2 + .20, R2 + .34, zb - R2 - .115, zb - R2 - .095) if False else None
    t = math.radians(158)
    for s in (1, -1):
        yy, zz = R2 + (R2 + .07) * math.sin(t), zb + (R2 + .07) * math.cos(t)
        tail_lamp(m, s, (s * (x0 + .10), yy + .03, zz - .03), .030)
        m.box("tail_lamp_bracket", "black", s * (x0 + .07), s * (x0 + .13), yy + .015, yy + .045, zz - .02, zz + .06)
    plate(m, registration(id_), (-(x0 + .20) + .02, R2 + .15, zb - .20), "z-", .01, .01) if False else None
    m.layout["implement"] = [0, round(yd + .04, 3), round(ztail - .34, 3)]
    m.layout["fan"] = None
    m.layout.update(kind="wheeled_tractor", wheel=c["wr"], wheels=[dict(pos=[round(s * tf / 2, 4), round(R1, 4), round(zf, 4)], steer=True, mirror=s < 0, part=c["wf"]) for s in (1, -1)] + [dict(pos=[round(s * tr / 2, 4), round(R2, 4), round(zb, 4)], steer=False, mirror=s < 0, part=c["wr"]) for s in (1, -1)],
                    engine=[0, round(y0 + .3, 3), round((ze0 + ze1) / 2, 3)], body=body_boxes(m, .34, zb - .40, zf + .24, y0, yh))
    m.layout["crates"].append(dict(pos=[round(-(x0 - .06), 3), round(R2 + .2, 3), round(zb - .02, 3)], part="toolbox"))


def crawler(m, id_, c):
    """Fowler VF: Field Marshall engine and gearbox on Vickers-pattern tracks."""
    step, nw, ns = .17, 6, 9
    rt = nw * step / math.pi                                    # pitch radius of the track loop
    D = ns * step
    g, tw = .62, .36
    th = .03
    yc = rt + th + .006
    zr, zi = -D / 2, D / 2
    m.layout["spinners"] = []
    for s, sd in ((1, "l"), (-1, "r")):
        x0, x1 = s * g - tw / 2, s * g + tw / 2
        # continuous belt of plates
        pts = [(zr, yc + rt)] + [(zi + rt * math.sin(a), yc + rt * math.cos(a)) for a in np.linspace(0, math.pi, 15)] + [(zr - rt * math.sin(a), yc - rt * math.cos(a)) for a in np.linspace(0, math.pi, 15)]
        inn = [(zi + (rt - .025) * math.sin(a), yc + (rt - .025) * math.cos(a)) for a in np.linspace(0, math.pi, 15)] + [(zr - (rt - .025) * math.sin(a), yc - (rt - .025) * math.cos(a)) for a in np.linspace(0, math.pi, 15)]
        out = pts[1:]
        n = len(out)
        m.sheet("track_belt", "steel", lambda u, v: (lerp(x0, x1, v), out[int(round(u)) % n][1], out[int(round(u)) % n][0]), range(n + 1), (0, 1), .024, ref=(s * g, yc, 0))

        def cleat(z, y, a):                                     # shoe with a grouser, a = outward normal angle from +y towards +z
            nrm = np.array([0, math.cos(a), math.sin(a)]); tng = np.array([0, -math.sin(a), math.cos(a)])
            p = np.array([s * g, y, z])
            m.beam("track_shoe", "steel", p - (tw / 2 + .008, 0, 0) + nrm * .006, p + (tw / 2 + .008, 0, 0) + nrm * .006, step * .86, .016, tuple(nrm))
            m.beam("track_grouser", "steel", p - (tw / 2 + .008, 0, 0) + nrm * .020 - tng * .05, p + (tw / 2 + .008, 0, 0) + nrm * .020 - tng * .05, .014, .024, tuple(nrm))
        m.group(f"$track_{sd}", (s * g, yc + rt, 0))
        for i in range(ns):
            cleat(zr + i * step, yc + rt, 0)
        m.group(f"$lower_{sd}", (s * g, 0, 0))
        for i in range(ns):
            cleat(zi - i * step, yc - rt, math.pi)
        m.group(f"$wrapf_{sd}", (s * g, yc, zi))
        for i in range(nw):
            a = math.pi * i / nw
            cleat(zi + rt * math.sin(a), yc + rt * math.cos(a), a)
        m.group(f"$wrapr_{sd}", (s * g, yc, zr))
        for i in range(nw):
            a = math.pi + math.pi * i / nw
            cleat(zr + rt * math.sin(a), yc + rt * math.cos(a), a)
        # running gear
        def spinner(nm, z, y, r):
            m.group(nm, (s * g, y, z))
            m.layout["spinners"].append(dict(obj=nm, center=[round(s * g, 4), round(y, 4), round(z, 4)], side=sd, radius=round(r, 4)))
        spinner(f"$wheel_{sd}0", zr, yc, rt)                    # sprocket at the rear
        m.lathe("sprocket", "cast", [(rt - .06, -.025), (rt - .06, .025)], (s * g, yc, zr), (1, 0, 0), 24)
        for q in range(12):
            a = 2 * math.pi * q / 12
            m.beam("sprocket_tooth", "cast", (s * g, yc + (rt - .075) * math.cos(a), zr + (rt - .075) * math.sin(a)), (s * g, yc + (rt - .027) * math.cos(a), zr + (rt - .027) * math.sin(a)), .035, .045, (1, 0, 0))
        m.lathe("sprocket_hub", "paint", [(.10, -.10), (.13, -.06), (.13, .06), (.09, .12)], (s * g, yc, zr), (s, 0, 0), 14)
        for q in range(6):
            a = 2 * math.pi * q / 6
            m.box("sprocket_bolt", "steel", s * (g + .02), s * (g + .038), yc + .18 * math.cos(a) - .012, yc + .18 * math.cos(a) + .012, zr + .18 * math.sin(a) - .012, zr + .18 * math.sin(a) + .012)
        spinner(f"$wheel_{sd}1", zi, yc, rt)                    # front idler
        m.ring("idler_rim", "cast", [(rt - .085, -.05), (rt - .025, -.055), (rt - .025, .055), (rt - .085, .05)], (s * g, yc, zi), (1, 0, 0), 24)
        for q in range(6):
            a = 2 * math.pi * q / 6 + .2
            m.beam("idler_spoke", "cast", (s * g, yc + .06 * math.cos(a), zi + .06 * math.sin(a)), (s * g, yc + (rt - .07) * math.cos(a), zi + (rt - .07) * math.sin(a)), .05, .06, (1, 0, 0))
        m.lathe("idler_hub", "paint", [(.07, -.09), (.09, -.06), (.09, .06), (.06, .10)], (s * g, yc, zi), (s, 0, 0), 14)
        for q in range(5):
            z = lerp(zr + .30, zi - .30, q / 4)
            spinner(f"$wheel_{sd}{q + 2}", z, yc - rt + .025 + .095, .095)
            m.lathe("track_roller", "cast", [(.105, -.10), (.105, -.085), (.093, -.08), (.093, .08), (.105, .085), (.105, .10)], (s * g, yc - rt + .025 + .097, z), (1, 0, 0), 14)
        spinner(f"$wheel_{sd}7", 0, yc + rt - .025 - .06, .06)
        m.lathe("return_roller", "cast", [(.060, -.08), (.060, .08)], (s * g, yc + rt - .025 - .061, 0), (1, 0, 0), 12)
        m.into()
        yr = yc - rt + .122
        for e in (-1, 1):
            m.box("track_frame", "paint", s * g + e * .125 - .012, s * g + e * .125 + .012, yr - .02, yr + .15, zr + .17, zi + .04)
        m.box("track_frame_top", "paint", s * g - .115, s * g + .115, yr + .13, yr + .15, zr + .18, zi - .30)
        for q in range(5):
            z = lerp(zr + .30, zi - .30, q / 4)
            m.lathe("roller_pin", "steel", [(.022, -.145), (.022, .145)], (s * g, yr - .003, z), (1, 0, 0), 8)
        m.beam("idler_yoke", "paint", (s * g + .125, yr + .08, zi - .12), (s * g + .125, yc, zi + .02), .024, .07)
        m.beam("idler_yoke", "paint", (s * g - .125, yr + .08, zi - .12), (s * g - .125, yc, zi + .02), .024, .07)
        m.lathe("idler_axle", "steel", [(.025, -.15), (.025, .15)], (s * g, yc, zi), (1, 0, 0), 8)
        m.box("return_roller_post", "paint", s * g - .14, s * g - .115, yr + .13, yc + rt - .06, -.03, .03)
        m.box("return_roller_post", "paint", s * g + .115, s * g + .14, yr + .13, yc + rt - .06, -.03, .03)
        m.lathe("return_roller_pin", "steel", [(.015, -.13), (.015, .13)], (s * g, yc + rt - .086, 0), (1, 0, 0), 8)
        m.lathe("final_drive", "paint", [(.21, 0), (.21, .10), (.15, .13)], (s * .27, yc + .05, zr), (s, 0, 0), 18)
        m.lathe("final_drive_shaft", "steel", [(.06, 0), (.06, .30)], (s * .33, yc, zr), (s, 0, 0), 10)
        for z in (-.35, .45):
            m.box("frame_cross", "paint", s * .15, s * (g - .11), yr + .04, yr + .12, z - .05, z + .05)
        # mudguard over the track
        m.box("track_guard", "paint", x0 - .03 if s < 0 else x0 - .02, x1 + .02 if s < 0 else x1 + .03, yc + rt + .06, yc + rt + .075, zr - .10, .30)
        for z in (zr + .05, .20):
            m.beam("track_guard_stay", "paint", (s * .16, yc + .22, z), (s * (g - .1), yc + rt + .055, z), .04, .018)
    # main hull: Marshall single-cylinder unit
    yh = 1.50
    y0 = .36
    m.cbox("transmission_case", "paint", -.27, .27, y0, .98, zr - .28, -.02, .05)
    m.cbox("cylinder_block", "paint", -.21, .21, y0 + .02, 1.18, -.04, .86, .05)
    m.cbox("cylinder_head", "paint", -.16, .16, y0 + .18, y0 + .50, .85, .96, .03)
    m.lathe("cartridge_starter", "steel", [(.030, 0), (.034, .02), (.034, .10), (.020, .12)], (.08, y0 + .40, .95), (0, 0, 1), 10)
    bonnet(m, [(-.12, .27, 1.13, yh, 5.), (.86, .28, 1.13, yh - .005, 5.)], hinge=False)
    m.cbox("radiator_shell", "paint", -.31, .31, 1.02, yh + .015, .84, 1.02, .035)
    m.box("radiator_core", "mesh", -.25, .25, 1.06, yh - .08, 1.00, 1.024)
    for q in np.linspace(-.92, .92, 9):
        m.box("radiator_slat", "alu", q * .245 - .006, q * .245 + .006, 1.058, yh - .078, 1.0255, 1.035)
    m.decal(("text", "FOWLER", c["paint"], "#2a2018"), (0, yh - .036, 1.024), .28, .05, "z+", .006)
    m.lathe("radiator_cap", "chrome", [(.035, 0), (.035, .025), (.02, .035)], (0, yh + .013, .93), (0, 1, 0), 10)
    zw = .22
    yw = .78
    m.lathe("crankshaft", "steel", [(.05, -.34), (.05, .33)], (0, yw, zw), (1, 0, 0), 10)
    m.group("$flywheel", (.34, yw, zw))
    m.ring("flywheel_rim", "paint", [(.22, -.045), (.27, -.05), (.27, .05), (.22, .045)], (.32, yw, zw), (1, 0, 0), 28)
    m.lathe("flywheel_web", "paint", [(.225, -.012), (.225, .012)], (.32, yw, zw), (1, 0, 0), 28)
    for q in range(5):
        t = 2 * math.pi * q / 5
        m.beam("flywheel_rib", "paint", (.336, yw + .05 * math.cos(t), zw + .05 * math.sin(t)), (.336, yw + .22 * math.cos(t), zw + .22 * math.sin(t)), .03, .016)
    m.group("$pulley", (-.32, yw, zw))
    m.lathe("clutch_pulley", "steel", [(.17, -.05), (.18, 0), (.17, .08)], (-.29, yw, zw), (-1, 0, 0), 24)
    m.into()
    m.layout["spin"] += [dict(obj="$flywheel", center=[.34, yw, zw], axis=[1, 0, 0]), dict(obj="$pulley", center=[-.32, yw, zw], axis=[1, 0, 0])]
    m.tube("exhaust_pipe", "rust", [(.12, yh - .02, .55), (.12, 2.15, .55)], .035, 9)
    m.lathe("exhaust_silencer", "rust", [(.036, -.02), (.085, .02), (.085, .40), (.036, .46)], (.12, yh + .05, .55), (0, 1, 0), 14)
    m.lathe("air_cleaner", "paint", [(.06, 0), (.06, .16), (.09, .17), (.09, .22), (.04, .25)], (-.13, yh - .01, .34), (0, 1, 0), 14)
    for s in (1, -1):
        for z in (.05, .72):
            m.box("bonnet_stay", "paint", s * .195, s * .24, 1.10, 1.18, z - .02, z + .02)
    lamps(m, .39, yh - .13, .92, .078, stalk=.35)
    for s in (1, -1):
        m.box("lamp_arm", "paint", s * .29, s * .37, yh - .305, yh - .275, .875, .91)
    m.beam("front_guard", "paint", (-.30, .52, 1.10), (.30, .52, 1.10), .10, .14)
    for s in (1, -1):
        m.beam("front_guard_arm", "paint", (s * .18, .50, .80), (s * .20, .52, 1.08), .05, .10)
    # driver's platform
    m.box("platform", "steel", -.40, .40, .975, .992, zr - .30, -.05)
    m.cbox("dash_box", "paint", -.24, .24, 1.16, yh + .02, -.165, -.09, .02)
    m.box("dash_foot", "paint", -.22, .22, .985, 1.17, -.155, -.10)
    m.decal(("dial", "row"), (0, yh - .09, -.172), .28, .09, "z-", .008)
    for s, sd in ((1, "l"), (-1, "r")):
        m.group(f"$lever_{sd}", (s * .13, .99, -.30))
        m.tube("steering_lever", "steel", [(s * .13, .985, -.30), (s * .13, 1.32, -.30), (s * .13, 1.50, -.36)], .013, 7)
        m.lathe("steering_lever_grip", "rubber", [(.018, 0), (.02, .06), (.016, .12)], (s * .13, 1.46, -.347), (0, .95, -.3), 8)
        m.into()
        m.box("lever_quadrant", "black", s * .10, s * .16, .988, 1.03, -.34, -.26)
        m.box("foot_brake", "rubber", s * .20, s * .30, 1.06, 1.075, -.27, -.18)
        m.beam("foot_brake_arm", "steel", (s * .25, .985, -.16), (s * .25, 1.06, -.22), .02, .02)
    m.tube("gear_lever", "steel", [(-.30, .985, -.42), (-.30, 1.30, -.44), (-.28, 1.38, -.48)], .011, 6)
    m.lathe("gear_knob", "black", [(.012, -.02), (.024, 0), (.012, .02)], (-.28, 1.39, -.485), (0, 1, 0), 8)
    zs = zr - .02
    m.cbox("seat_cushion", "seat", -.26, .26, 1.27, 1.36, zs - .20, zs + .22, .03)
    m.box("seat_box", "paint", -.24, .24, .99, 1.275, zs - .18, zs + .19)
    m.cbox("seat_back", "seat", -.26, .26, 1.34, 1.74, zs - .28, zs - .20, .03)
    m.box("seat_back_plate", "paint", -.27, .27, .99, 1.72, zs - .295, zs - .275)
    m.cbox("fuel_tank", "paint", -.40, .40, .99, 1.24, zs - .285, zs - .19, .02) if False else None
    for s in (1, -1):
        m.box("arm_rest", "paint", s * .30, s * .42, 1.20, 1.23, zs - .22, zs + .20)
        for z in (zs - .18, zs + .16):
            m.box("arm_rest_post", "paint", s * .34, s * .37, .99, 1.205, z - .015, z + .015)
    seatpos(m, 0, 1.37, zs + .02, True, .85, 3)
    for s in (1, -1):
        tail_lamp(m, s, (s * .34, .90, zr - .315), .03)
        m.box("tail_lamp_bracket", "black", s * .25, s * .37, .86, .985, zr - .31, zr - .27)
    yd = .46
    m.beam("drawbar", "steel", (0, yd, zr - .12), (0, yd, zr - .48), .09, .035)
    tow_hitch(m, yd + .02, zr - .49)
    contacts = [dict(pos=[s * g, .44, round(z, 3)], steer=False, mirror=s < 0) for s in (1, -1) for z in (-.68, 0, .68)]
    m.layout.update(kind="crawler", wheel="gb_track_contact", wheels=contacts, track_step=step, track_radius=round(rt, 4), track_half=g, wrap_deg=round(math.degrees(step / rt), 4),
                    levers=[["$lever_l", [.13, .99, -.30]], ["$lever_r", [-.13, .99, -.30]]], exhaust=[.12, 2.17, .55], exhaust_up=True,
                    engine=[0, .8, .3], body=[[0, .85, -.62, 1.5, .9], [0, .90, 0, 1.5, 1.0], [0, .92, .52, 1.4, 1.1]], implement=[0, .5, round(zr - .62, 3)])
    m.layout["crates"].append(dict(pos=[-.62, .95, -.70], part="toolbox"))


def roller(m, id_, c):
    """Aveling-Barford three-roll diesel road roller, eight to ten ton pattern."""
    f, r = wheels_gb.W["gb_wheel_roll_front"], wheels_gb.W["gb_wheel_roll_rear"]
    R1, R2 = f["d"] / 2, r["d"] / 2
    zf, zb = 1.36, -1.10
    tr = 1.36
    yfr = .86
    for s in (1, -1):
        m.box("side_frame", "paint", s * .36, s * .42, yfr - .16, yfr + .16, zb - .58, .62)
        m.lathe("axle_box", "cast", [(.12, 0), (.12, .06)], (s * .36, R2, zb), (s, 0, 0), 14)
        m.lathe("final_drive_gear", "steel", [(.34, 0), (.34, .03)], (s * .435, R2, zb), (s, 0, 0), 28)
        m.lathe("gear_hub", "steel", [(.09, -.01), (.09, .04)], (s * .435, R2, zb), (s, 0, 0), 12)
    m.lathe("rear_axle", "steel", [(.07, -tr / 2 - .05), (.07, tr / 2 + .05)], (0, R2, zb), (1, 0, 0), 12)
    for z in (zb - .50, zb + .30, .40):
        m.box("frame_cross", "paint", -.365, .365, yfr - .12, yfr + .12, z - .04, z + .04)
    # swan neck and steering head
    neck = [(.60, yfr - .16), (.60, yfr + .16), (.74, 1.30), (.98, 1.42), (1.52, 1.42), (1.52, 1.16), (1.14, 1.16), (.98, 1.04), (.92, yfr - .16)]
    m.prism("swan_neck", "paint", [(z, y) for z, y in neck], "x", -.21, .21)
    m.box("neck_flange", "paint", -.415, .415, yfr - .158, yfr + .158, .56, .64)
    m.lathe("steering_head", "cast", [(.15, 0), (.15, .05), (.10, .08), (.06, .16)], (0, 1.42, zf), (0, 1, 0), 16)
    m.group("$front_fork", (0, 1.16, zf))
    m.lathe("fork_pivot", "cast", [(.13, 1.09), (.13, 1.165)], (0, 0, zf), (0, 1, 0), 16)
    m.box("fork_bridge", "paint2", -.70, .70, 1.085, 1.145 - .02, zf - .13, zf + .13)
    for s in (1, -1):
        m.box("fork_cheek", "paint2", s * .64, s * .70, R1 - .10, 1.10, zf - .09, zf + .09)
        m.lathe("fork_bearing", "cast", [(.10, 0), (.10, .05), (.06, .07)], (s * .69, R1, zf), (s, 0, 0), 12)
    m.lathe("front_axle", "steel", [(.045, -.70), (.045, .70)], (0, R1, zf), (1, 0, 0), 10)
    for z, e in ((zf + R1 + .02, 1), (zf - R1 - .02, -1)):
        m.beam("scraper", "steel", (-.62, R1, z), (.62, R1, z), .02, .09)
        for s in (1, -1):
            m.beam("scraper_arm", "paint2", (s * .66, R1 + .05, zf + e * .06), (s * .61, R1, z), .025, .045)
    m.into()
    # engine under a louvred bonnet
    bx = bonnet(m, [(-.42, .39, yfr + .14, 1.62, 4.5), (.66, .39, yfr + .14, 1.60, 4.5)], hinge=True)
    louvres(m, bx, 1.12, 1.40, -.30, .50, 10)
    m.cbox("radiator_shell", "paint2", -.41, .41, yfr + .12, 1.65, .64, .76, .035)
    m.box("radiator_core", "mesh", -.34, .34, 1.45, 1.56, .752, .766)
    m.decal(("text", "AVELING-BARFORD", c["paint2"], "#eadfae"), (0, 1.605, .764), .56, .05, "z+", .006)
    m.lathe("radiator_cap", "brass", [(.045, 0), (.045, .03), (.02, .045)], (0, 1.645, .70), (0, 1, 0), 10)
    m.tube("exhaust_pipe", "rust", [(-.22, 1.58, .10), (-.22, 2.92, .10)], .035, 9)
    m.lathe("exhaust_silencer", "rust", [(.036, -.02), (.075, .02), (.075, .45), (.036, .50)], (-.22, 1.68, .10), (0, 1, 0), 14)
    lamps(m, .47, 1.40, .72, .085, stalk=.44)
    for s in (1, -1):
        m.box("lamp_arm", "paint", s * .39, s * .46, 1.225, 1.255, .675, .71)
    # platform, controls, canopy
    ypl = yfr + .16
    m.box("platform", "steel", -.42, .42, ypl, ypl + .018, zb - .62, -.40)
    for s in (1, -1):
        A = np.radians(np.linspace(15, 172, 12))
        m.sheet("roll_guard", "paint", lambda u, v: (s * lerp(.44, .94, v), R2 + (R2 + .08) * math.sin(u), zb + (R2 + .08) * math.cos(u)), A, (0, 1), .012, ref=(s * .7, R2, zb))
        m.sheet("roll_guard_side", "paint", lambda u, v: (s * .432, lerp(R2 + .30, R2 + (R2 + .08) * math.sin(u), v), zb + (R2 + .08) * math.cos(u)), np.radians(np.linspace(28, 152, 9)), (0, 1), .010, ref=(s * 5, 1, zb))
        for a in (60, 120):
            t = math.radians(a)
            m.beam("roll_guard_stay", "paint", (s * .43, R2 + (R2 + .05) * math.sin(t), zb + (R2 + .05) * math.cos(t)), (s * .93, R2 + (R2 + .064) * math.sin(t), zb + (R2 + .064) * math.cos(t)), .04, .018)
    m.box("dash_panel", "paint", -.36, .36, ypl + .01, 1.72, -.50, -.42)
    m.decal(("dial", "row"), (0, 1.62, -.504), .30, .09, "z-", .006)
    steering_wheel(m, -.12, 1.76, -.68, 50, .23, .24, 4)
    m.tube("steering_column", "steel", [(-.12, 1.74, -.66), (-.12, 1.58, -.47)], .02, 7)
    m.beam("steering_shaft", "steel", (.0, 1.70, -.44), (0, 1.54, zf - .02), .035, .035)
    m.box("steering_shaft_bearing", "cast", -.05, .05, 1.42, 1.58, zf - .12, zf - .02) if False else None
    for q in range(3):
        m.tube("control_lever", "steel", [(.10 + .09 * q, ypl + .01, -.56), (.10 + .09 * q, ypl + .55, -.60)], .011, 6)
        m.lathe("control_knob", "red" if q == 1 else "black", [(.012, -.02), (.024, 0), (.012, .02)], (.10 + .09 * q, ypl + .56, -.60), (0, 1, 0), 8)
    sy = ypl + .52
    m.cbox("seat_cushion", "seat", -.34, .34, sy - .09, sy, zb - .32, zb + .10, .03)
    m.box("seat_box", "paint", -.32, .32, ypl + .015, sy - .085, zb - .30, zb + .06)
    m.cbox("seat_back", "seat", -.34, .34, sy + .04, sy + .42, zb - .42, zb - .34, .025)
    for s in (1, -1):
        m.beam("seat_back_iron", "paint", (s * .26, sy - .30, zb - .30), (s * .26, sy + .30, zb - .42), .04, .02)
    seatpos(m, -.12, sy + .01, zb - .10, True, 1.0, 2.95)
    m.cbox("water_tank", "paint", -.40, .40, ypl + .015, ypl + .60, zb - .82, zb - .46, .03)
    m.box("water_tank_shelf", "paint", -.40, .40, ypl - .03, ypl + .018, zb - .80, zb - .56)
    m.lathe("water_filler", "brass", [(.05, 0), (.05, .03), (.03, .04)], (.2, ypl + .595, zb - .64), (0, 1, 0), 10)
    zc0, zc1 = zb - .90, .92
    Hc = 2.78
    m.sheet("canopy_roof", "paint", lambda u, v: ((2 * v - 1) * .98, Hc + .10 * (1 - (2 * v - 1) ** 2), lerp(zc0, zc1, u)), (0, .33, .67, 1), np.linspace(0, 1, 9), .022, ref=(0, 0, 0))
    for s in (1, -1):
        m.beam("canopy_rail", "paint", (s * .955, Hc - .02, zc0 + .02), (s * .955, Hc - .02, zc1 - .02), .03, .05)
        for z, y in ((zb - .46, ypl + .3), (.55, 1.2)):
            xx = .40
            m.tube("canopy_post", "paint", [(s * xx, y, z), (s * (xx + .02), Hc - .35, z), (s * .945, Hc - .02, z)], .02, 7)
    for z in (zb - .46, .55):
        m.tube("canopy_cross", "paint", [(-.95, Hc - .015, z), (0, Hc + .07, z), (.95, Hc - .015, z)], .016, 6)
    for s in (1, -1):
        tail_lamp(m, s, (s * .32, ypl + .10, zb - .835), .035)
        m.box("tail_lamp_bracket", "black", s * .29, s * .35, ypl + .06, ypl + .14, zb - .825, zb - .81)
    tow_hitch(m, yfr - .05, zb - .61)
    m.box("rear_beam", "paint", -.42, .42, yfr - .15, yfr + .15, zb - .60, zb - .55)
    plate(m, registration(id_), (0, ypl + .30, zb - .836), "z-", .44, .10)
    m.layout["barrels"].append(dict(pos=[0, round(ypl + .2, 3), round(zb - .64, 3)], part="water"))
    m.layout["crates"].append(dict(pos=[0, round(ypl + .2, 3), round(zb - .1, 3)], part="toolbox"))
    m.layout.update(kind="wheeled_tractor", wheel="gb_wheel_roll_rear", exhaust=[-.22, 2.94, .10], exhaust_up=True, engine=[0, 1.2, .1],
                    fork=[0, 1.16, zf], steer_axis=[0, 1, 0], roller=True,
                    wheels=[dict(pos=[s * .305, R1, zf], steer=True, mirror=s < 0, part="gb_wheel_roll_front") for s in (1, -1)] + [dict(pos=[s * tr / 2, R2, zb], steer=False, mirror=s < 0, part="gb_wheel_roll_rear") for s in (1, -1)],
                    body=[[0, 1.2, z, 1.0, 1.3] for z in (-1.1, -.2, .6)] + [[0, 1.0, 1.4, .9, 1.1]])


def dumper(m, id_, c):
    """Muir-Hill three-yard dumper: Fordson engine and axle, skip over the driving wheels, rear-wheel steering."""
    R1, R2 = .625, .365                                         # front drivers, rear steerers
    zf, zb = .95, -.98
    t1, t2 = 1.52, 1.18
    X, yfr = .30, .70
    chassis(m, zb - .42, zf + .10, yfr - .06, X, .16, .07, 4)
    m.lathe("front_axle", "paint", [(.09, -t1 / 2 + .14), (.10, -.22), (.17, -.14), (.17, .14), (.10, .22), (.09, t1 / 2 - .14)], (0, R1, zf), (1, 0, 0), 14)
    for s in (1, -1):
        m.box("axle_seat", "paint", s * (X - .05), s * (X + .05), R1 - .02, yfr - .02, zf - .09, zf + .09)
        m.lathe("king_pin", "steel", [(.03, -.10), (.03, .12)], (s * .44, R2 + .03, zb), (0, 1, 0), 9)
        m.lathe("stub_axle", "steel", [(.024, 0), (.022, .16)], (s * .44, R2, zb), (s, 0, 0), 8)
        m.beam("steering_arm", "steel", (s * .44, R2 + .11, zb), (s * .41, R2 + .12, zb + .17), .03, .016)
    m.tube("rear_axle", "paint", [(-.42, R2 + .03, zb), (-.22, R2 + .10, zb), (.22, R2 + .10, zb), (.42, R2 + .03, zb)], .042, 8)
    m.box("rear_axle_pivot", "paint", -.12, .12, R2 + .08, yfr - .02, zb - .08, zb + .08)
    m.box("pivot_cross", "black", -X, X, yfr - .12, yfr - .02, zb - .10, zb + .10)
    m.tube("track_rod", "steel", [(-.41, R2 + .12, zb + .16), (.41, R2 + .12, zb + .16)], .012, 6)
    # engine at the tail under a bonnet, radiator facing backwards
    m.cbox("engine_block", "cast", -.17, .17, yfr - .10, 1.12, zb - .30, zb + .38, .03)
    bx = bonnet(m, [(zb - .34, .27, yfr + .06, 1.26, 4.), (zb + .42, .29, yfr + .06, 1.28, 4.)], hinge=False)
    louvres(m, bx, .92, 1.10, zb - .24, zb + .30, 7)
    m.cbox("radiator_shell", "paint", -.30, .30, yfr + .02, 1.30, zb - .46, zb - .33, .03)
    m.box("radiator_core", "mesh", -.24, .24, yfr + .08, 1.20, zb - .468, zb - .452)
    m.lathe("radiator_cap", "black", [(.04, 0), (.04, .03), (.02, .04)], (0, 1.295, zb - .395), (0, 1, 0), 10)
    m.tube("exhaust_pipe", "rust", [(.16, 1.24, zb + .02), (.16, 1.92, zb + .02)], .026, 8)
    m.lathe("exhaust_silencer", "rust", [(.027, -.02), (.05, .01), (.05, .28), (.027, .31)], (.16, 1.36, zb + .02), (0, 1, 0), 12)
    m.box("gearbox", "cast", -.15, .15, yfr - .16, yfr + .06, zb + .36, zb + 1.05)
    m.tube("propeller_shaft", "steel", [(0, yfr - .05, zb + 1.0), (0, R1 + .02, zf - .15)], .035, 8)
    # platform and seat ahead of the engine
    ypl = yfr + .055
    z1 = zb + 1.18
    m.box("platform", "steel", -.62, .62, ypl - .03, ypl, zb + .44, z1)
    for s in (1, -1):
        m.beam("platform_bracket", "paint", (s * X, yfr - .07, zb + .80), (s * .58, ypl - .028, zb + .80), .06, .03)
        m.box("step", "steel", s * .56, s * .74, .40, .425, zb + .62, zb + .96)
        for z in (zb + .66, zb + .92):
            m.beam("step_iron", "paint", (s * .60, ypl - .02, z), (s * .60, .41, z), .02, .04)
    sy = ypl + .46
    m.cbox("seat_cushion", "seat", -.24, .24, sy - .08, sy, zb + .47, zb + .86, .03)
    m.box("seat_box", "paint", -.22, .22, ypl - .004, sy - .075, zb + .48, zb + .83)
    m.cbox("seat_back", "seat", -.24, .24, sy + .02, sy + .38, zb + .425, zb + .49, .02)
    seatpos(m, 0, sy + .01, zb + .68, True, .8, 3)
    m.cbox("control_pedestal", "paint", -.20, .20, ypl - .004, ypl + .74, z1 - .10, z1 - .01, .015)
    m.decal(("dial", "row"), (0, ypl + .62, z1 - .104), .22, .075, "z-", .006)
    steering_wheel(m, 0, ypl + .86, z1 - .25, 48, .20, .24, 4)
    m.tube("steering_column", "steel", [(0, ypl + .85, z1 - .24), (0, ypl + .70, z1 - .06)], .018, 7)
    for s in (1, -1):
        m.beam("pedal_arm", "steel", (s * .27, ypl - .01, z1 - .06), (s * .27, ypl + .10, z1 - .14), .018, .02)
        m.box("pedal_pad", "rubber", s * .27 - .045, s * .27 + .045, ypl + .09, ypl + .105, z1 - .19, z1 - .10)
    m.tube("gear_lever", "steel", [(-.34, ypl - .01, zb + .92), (-.34, ypl + .55, zb + .90)], .011, 6)
    m.lathe("gear_knob", "black", [(.012, -.02), (.024, 0), (.012, .02)], (-.34, ypl + .56, zb + .90), (0, 1, 0), 8)
    # skip, hinged at the front edge of the frame
    hz, hy = zf + .20, 1.02
    for s in (1, -1):
        m.beam("skip_support", "paint", (s * X, yfr - .02, zf + .06), (s * X, hy, hz - .02), .07, .10)
        m.box("skip_rest", "paint", s * (X - .05), s * (X + .05), yfr - .02, 1.115, .34, .42)
    m.lathe("skip_hinge_pin", "steel", [(.03, -.42), (.03, .42)], (0, hy, hz), (1, 0, 0), 10)
    m.group("$skip", (0, hy, hz))
    hw = .92
    prof = [(.12, 1.62), (.30, 1.12), (1.02, 1.12), (1.62, 1.52)]     # side outline (z, y) back to front lip
    for a, b in zip(prof, prof[1:]):
        m.sheet("skip_floor", "paint", lambda u, v: (hw * (2 * u - 1) * .985, lerp(a[1], b[1], v), lerp(a[0], b[0], v)), (0, 1), (0, 1), .022, ref=(0, 2.2, .8))
    for s in (1, -1):
        m.prism("skip_side", "paint", prof + [(1.30, 1.70), (.10, 1.70)], "x", s * (hw - .022), s * hw)
        m.beam("skip_rim", "paint", (s * hw, 1.69, .10), (s * hw, 1.69, 1.30), .05, .05)
        for z in (.45, .95):
            m.box("skip_rib", "paint", s * hw - .004, s * hw + s * .035, 1.13, 1.69, z - .022, z + .022)
        m.box("skip_bearer", "paint", s * (X - .045), s * (X + .045), 1.035 + .0, 1.112, .22, hz + .10)
        m.box("skip_hinge_lug", "paint", s * (X + .06), s * (X + .10), hy - .045, 1.112, hz - .05, hz + .05)
    m.beam("skip_rim", "paint", (-hw, 1.69, .10), (hw, 1.69, .10), .05, .05)
    m.sheet("skip_back", "paint", lambda u, v: (hw * (2 * u - 1) * .985, lerp(1.60, 1.69, v), lerp(.122, .102, v)), (0, 1), (0, 1), .020, ref=(0, 1.7, 3))
    m.into()
    m.decal(("text", "MUIR-HILL", c["paint"], "#1c1c1c"), (0, 1.245, zb - .464), .30, .05, "z-", .006)
    lamps(m, .50, 1.02, zf - .72, .07, stalk=.50) if False else None
    for s in (1, -1):
        headlamp(m, s, (s * (X + .13), .88, zf + .36), .07, body="paint", rim="chrome")
        m.beam("lamp_arm", "paint", (s * X, .83, zf + .15), (s * (X + .13), .83, zf + .31), .03, .03)
        tail_lamp(m, s, (s * .24, yfr - .02, zb - .47), .032)
        m.box("tail_lamp_bracket", "black", s * .20, s * .33, yfr - .06, yfr + .02, zb - .46, zb - .40)
    tow_hitch(m, yfr - .16, zb - .46)
    m.box("rear_beam", "paint", -.34, .34, yfr - .20, yfr - .04, zb - .455, zb - .41)
    m.layout["crates"].append(dict(pos=[0, 1.16, .75], part="skip"))
    m.layout["tip"] = dict(obj="$skip", center=[0, hy, hz], deg=55)
    m.layout.update(kind="wheeled_tractor", wheel="gb_wheel_tractor_rear", exhaust=[.16, 1.94, zb + .02], exhaust_up=True, engine=[0, .95, zb], rear_steer=True,
                    wheels=[dict(pos=[s * t1 / 2, R1, zf], steer=False, mirror=s < 0, part="gb_wheel_tractor_rear") for s in (1, -1)] + [dict(pos=[s * t2 / 2, R2, zb], steer=True, mirror=s < 0, part="gb_wheel_tractor_front") for s in (1, -1)],
                    body=[[0, .95, zb, .7, .8], [0, .75, -.1, 1.0, .5], [0, 1.25, .85, 1.7, .9]])


def forklift(m, id_, c):
    """Coventry Climax ET199 petrol fork lift truck, 4,000 lb."""
    R1, R2 = .28, .22
    zf, zb = .62, -.62
    t1, t2 = .82, .74
    m.cbox("truck_frame", "paint", -.31, .31, .20, .48, zb - .30, zf + .10, .03)
    m.lathe("drive_axle", "paint", [(.07, -.34), (.12, -.10), (.12, .10), (.07, .34)], (0, R1, zf), (1, 0, 0), 12)
    m.lathe("steer_axle", "paint", [(.04, -.30), (.04, .30)], (0, R2 + .03, zb), (1, 0, 0), 10)
    for s in (1, -1):
        m.lathe("king_pin", "steel", [(.025, -.07), (.025, .09)], (s * .285, R2 + .02, zb), (0, 1, 0), 8)
        m.lathe("stub_axle", "steel", [(.02, 0), (.02, .10)], (s * .285, R2, zb), (s, 0, 0), 8)
    # counterweight and engine cover with rounded tail
    path = lambda q: [(math.copysign(.48, 1), 0)]
    st = [(zb - .50, .36, .30, 1.02, 3.2), (zb - .40, .45, .29, 1.08, 4.), (zb - .16, .49, .46, 1.10, 5.), (zb + .52, .49, .46, 1.10, 5.)]
    bx = bonnet(m, st, hinge=False, name="engine_cover")
    louvres(m, bx, .70, .92, zb - .02, zb + .46, 7)
    m.cbox("counterweight", "paint2", -.42, .42, .24, .60, zb - .56, zb - .26, .05)
    m.decal(("text", "CLIMAX", "#26282a", "#e8c65a"), (0, .44, zb - .564), .40, .10, "z-", .006)
    for s in (1, -1):
        m.sheet("side_skirt", "paint", lambda u, v: (s * .486, lerp(.30, .47, v), lerp(zb + .30, zf - .36, u)), (0, 1), (0, 1), .014, ref=(0, .4, 0))
        m.box("skirt_bracket", "paint", s * .30, s * .485, .33, .37, -.08, -.02)
        A = np.radians(np.linspace(12, 168, 9))
        m.sheet("drive_wheel_guard", "paint", lambda u, v: (s * lerp(.31, .52, v), R1 + (R1 + .05) * math.sin(u), zf + (R1 + .05) * math.cos(u)), A, (0, 1), .012, ref=(s * .4, R1, zf))
        m.box("drive_wheel_guard_foot", "paint", s * .305, s * .35, .30, R1 + .24, zf - .05, zf + .05)
        m.sheet("steer_wheel_guard", "paint", lambda u, v: (s * lerp(.30, .485, v), R2 + (R2 + .045) * math.sin(u), zb + (R2 + .045) * math.cos(u)), A, (0, 1), .012, ref=(s * .4, R2, zb))
    m.box("foot_well", "steel", -.48, .48, .475, .492, zb + .50, zf - .22)
    m.cbox("front_cowl", "paint", -.40, .40, .48, 1.06, zf - .26, zf - .12, .04)
    m.decal(("dial", "row"), (0, .97, zf - .264), .22, .075, "z-", .006)
    sy = 1.19
    m.cbox("seat_cushion", "seat", -.24, .24, sy - .10, sy, zb - .02, zb + .42, .03)
    m.cbox("seat_back", "seat", -.24, .24, sy - .02, sy + .36, zb - .12, zb - .04, .03)
    m.beam("seat_back_iron", "black", (0, sy - .10, zb - .02), (0, sy + .22, zb - .125), .10, .02)
    seatpos(m, 0, sy + .01, zb + .22, True, .5, 3)
    steering_wheel(m, 0, 1.22, zf - .38, 55, .18, .22, 3)
    m.tube("steering_column", "steel", [(0, 1.21, zf - .37), (0, 1.02, zf - .20)], .02, 7)
    for q in range(3):
        m.tube("hydraulic_lever", "steel", [(-.20 - .06 * q, 1.04, zf - .20), (-.20 - .06 * q, 1.24, zf - .25)], .008, 5)
        m.lathe("hydraulic_knob", "red" if q == 0 else "black", [(.010, -.015), (.018, 0), (.010, .015)], (-.20 - .06 * q, 1.25, zf - .253), (0, 1, 0), 8)
    for s in (1, -1):
        m.beam("pedal_arm", "steel", (s * .16, .485, zf - .28), (s * .16, .57, zf - .33), .018, .02)
        m.box("pedal_pad", "rubber", s * .16 - .04, s * .16 + .04, .565, .58, zf - .38, zf - .30)
    m.tube("exhaust_pipe", "rust", [(-.25, .34, zb + .10), (-.25, .26, zb - .10), (-.25, .24, zb - .60)], .020, 8)
    # mast: fixed outer channels, moving inner frame and carriage
    zm = zf + .17
    Hm = 2.12
    for s in (1, -1):
        m.box("mast_outer", "paint2", s * .30, s * .37, .10, Hm, zm - .05, zm + .05)
        m.beam("mast_foot", "paint", (s * .27, .32, zf + .02), (s * .33, .32, zm - .045), .06, .12)
        m.tube("tilt_ram", "steel", [(s * .335, .86, zf - .16), (s * .335, .94, zm - .04)], .028, 9)
        m.box("tilt_ram_eye", "paint2", s * .305, s * .365, .90, .98, zm - .085, zm - .045)
    for y in (.16, Hm - .05):
        m.box("mast_cross", "paint2", -.305, .305, y - .045, y + .045, zm - .05, zm - .015)
    m.lathe("lift_ram", "steel", [(.045, .14), (.045, 1.30)], (0, 0, zm - .06 + .04), (0, 1, 0), 12)
    m.group("$mast_inner", (0, 0, zm))
    for s in (1, -1):
        m.box("mast_inner", "steel", s * .245, s * .298, .15, Hm - .01, zm - .035, zm + .042)
    m.box("mast_inner_head", "steel", -.297, .297, Hm - .09, Hm - .012, zm - .010, zm + .040)
    m.lathe("lift_piston", "chrome", [(.028, 1.10), (.028, Hm - .085)], (0, 0, zm - .02 + .015), (0, 1, 0), 10)
    for s in (1, -1):
        m.lathe("chain_wheel", "steel", [(.055, -.02), (.055, .02)], (s * .12, Hm - .13, zm + .012), (1, 0, 0), 12)
        m.box("chain_wheel_hanger", "steel", s * .12 - .035, s * .12 + .035, Hm - .13, Hm - .085, zm - .005, zm + .03)
    m.group("$carriage", (0, 0, zm))
    zc = zm + .055
    for y in (.16, .50):
        m.box("carriage_bar", "paint", -.36, .36, y - .04, y + .04, zc, zc + .035)
    for s in (1, -1):
        m.box("carriage_plate", "paint", s * .16, s * .235, .11, .56, zm + .02, zc + .002)
        m.box("carriage_guide", "paint", s * .22, s * .2435, .14, .52, zm - .03, zm + .03)
        m.box("fork_heel", "steel", s * .22 - .05, s * .22 + .05, .06, .58, zc + .034, zc + .072)
        m.prism("fork_blade", "steel", [(zc + .036, .05), (zc + .036, .092), (zc + 1.02, .072), (zc + 1.02, .052)], "x", s * .22 - .05, s * .22 + .05)
        m.box("lift_chain", "steel", s * .12 - .014, s * .12 + .014, .45, Hm - .13, zm + .058, zm + .068)
        m.box("load_guard_post", "paint", s * .30, s * .335, .50, 1.05, zc + .004, zc + .031)
    for y in (.80, 1.03):
        m.box("load_guard_bar", "paint", -.335, .335, y - .018, y + .018, zc + .006, zc + .029)
    m.into()
    for s in (1, -1):
        headlamp(m, s, (s * .30, 1.12, zf - .10), .055, body="paint", stand=(s * .30, 1.04, zf - .15), rim="chrome")
        tail_lamp(m, s, (s * .30, .80, zb - .515), .028)
        m.box("tail_lamp_bracket", "black", s * .27, s * .33, .77, .83, zb - .508, zb - .40)
    m.layout["lift"] = dict(inner="$mast_inner", carriage="$carriage", h1=1.10, h2=2.20)
    m.layout["crates"].append(dict(pos=[0, .10, round(zc + .52, 3)], part="pallet", lift=True))
    m.layout.update(kind="wheeled_tractor", wheel="gb_wheel_fork_front", exhaust=[-.25, .24, round(zb - .62, 3)], engine=[0, .7, zb + .1], rear_steer=True, hitch=[0, .42, round(zb - .60, 3)],
                    wheels=[dict(pos=[s * t1 / 2, R1, zf], steer=False, mirror=s < 0, part="gb_wheel_fork_front") for s in (1, -1)] + [dict(pos=[s * t2 / 2, R2, zb], steer=True, mirror=s < 0, part="gb_wheel_fork_rear") for s in (1, -1)],
                    body=[[0, .75, -.6, .9, .8], [0, .75, .1, .9, .7], [0, 1.15, .72, .7, 1.8]])


# ---- mounted implements: origin at the lower link ends, everything trails towards -Z, soil level at y = -GND
GND = .48


def headstock(m, w=.33):
    for s in (1, -1):
        m.beam("headstock_leg", "paint", (s * w, 0, 0), (s * .05, .46, -.06), .05, .025)
        m.lathe("link_pin", "steel", [(.014, -.06), (.014, .06)], (s * w, 0, 0), (1, 0, 0), 8)
    m.beam("cross_shaft", "steel", (-w - .03, 0, 0), (w + .03, 0, 0), .035, .035)
    m.box("headstock_top", "paint", -.075, .075, .42, .50, -.085, -.035)
    m.tube("top_link", "steel", [(0, .46, -.02), (0, .44, .34)], .014, 7)


def plough(m, id_, c):
    headstock(m)
    m.beam("plough_beam", "paint", (-.20, 0, -.02), (.34, .02, -1.35), .05, .08)
    m.beam("plough_beam", "paint", (.20, 0, -.02), (.26, .02, -.95), .05, .08)
    m.beam("plough_brace", "paint", (0, .46, -.06), (.28, .04, -1.10), .03, .03)
    for q, (x, z) in enumerate(((-.10, -.38), (.17, -.92))):
        m.beam("plough_leg", "paint", (x, .02, z + .05), (x, -GND + .16, z - .02), .04, .10)
        P = lambda u, v: (x + .02 - .30 * u ** 1.3 * (.35 + .65 * v), -GND - .06 + .34 * v + .02 * u, z + .20 - .55 * u + .10 * math.sin(math.pi * v) * (1 - .4 * u) - .06 * v)
        m.sheet("mouldboard", "steel", P, np.linspace(0, 1, 8), np.linspace(0, 1, 6), .012, ref=(x + 3, .3, z))
        m.prism("plough_share", "steel", [(x + .05, z + .30), (x + .04, z + .06), (x - .20, z - .16), (x - .16, z - .02)], "y", -GND - .075, -GND - .055)
        m.box("landside", "steel", x + .01, x + .03, -GND - .06, -GND + .16, z - .32, z + .20)
        zc = z + .40
        m.lathe("coulter", "steel", [(.002, -.012), (.17, -.003), (.17, .003), (.002, .012)], (x + .04, -GND + .12, zc - .02), (1, 0, 0), 20)
        for e in (-1, 1):
            m.box("coulter_fork", "paint", x + .04 + e * .025 - .006, x + .04 + e * .025 + .006, -GND + .10, .0, zc - .04, zc)
        m.box("coulter_head", "paint", x - .05, x + .075, -.03, .05, zc - .05, zc + .01)
    m.lathe("depth_wheel", "steel", [(.17, -.03), (.17, .03)], (.42, -GND + .17, -1.10), (1, 0, 0), 20)
    m.tube("depth_wheel_arm", "paint", [(.30, .02, -1.08), (.37, -.02, -1.10), (.385, -GND + .17, -1.10), (.45, -GND + .17, -1.10)], .014, 6)


def drill(m, id_, c):
    headstock(m)
    m.box("drill_frame", "paint", -.98, .98, -.10, -.04, -.40, -.34)
    m.box("drill_frame", "paint", -.98, .98, -.10, -.04, -.78, -.72)
    for x in (-.9, -.30, .30, .9):
        m.box("drill_frame_rail", "paint", x - .025, x + .025, -.105, -.045, -.77, -.05 if abs(x) < .5 else -.35)
    m.box("headstock_sill", "paint", -.36, .36, -.07, .02, -.09, -.01)
    m.prism("seed_box", "paint", [(-.80, .42), (-.30, .42), (-.42, .02), (-.66, .02)], "x", -.95, .95)
    m.box("seed_box_lid", "paint", -.97, .97, .415, .435, -.82, -.28)
    m.box("seed_box_foot", "paint", -.90, .90, -.05, .03, -.63, -.45)
    m.lathe("feed_shaft", "steel", [(.018, -1.04), (.018, 1.04)], (0, -.01, -.70), (1, 0, 0), 8)
    for q in range(11):
        x = lerp(-.85, .85, q / 10)
        m.tube("seed_tube", "rubber", [(x, .031, -.53), (x, -.16, -.58), (x, -GND + .10, -.70)], .018, 6)
        m.beam("disc_arm", "paint", (x, -.08, -.37), (x, -GND + .12, -.68), .02, .03)
        m.lathe("disc_coulter", "steel", [(.002, -.010), (.15, -.003), (.15, .003), (.002, .010)], (x + .018, -GND + .11, -.70), (1, 0, .12), 16)
    for s in (1, -1):
        m.ring("drill_wheel_rim", "steel", [(.44, -.04), (.455, -.04), (.455, .04), (.44, .04)], (s * 1.05, -GND + .455, -.60), (1, 0, 0), 28)
        for q in range(8):
            t = 2 * math.pi * q / 8
            yy, zz = -GND + .455, -.60
            m.beam("drill_wheel_spoke", "paint", (s * 1.05, yy + .03 * math.cos(t), zz + .03 * math.sin(t)), (s * 1.05, yy + .445 * math.cos(t), zz + .445 * math.sin(t)), .03, .01, (1, 0, 0))
        m.lathe("drill_wheel_hub", "steel", [(.05, -.10), (.05, .05)], (s * 1.05, -GND + .455, -.60), (s, 0, 0), 10)
        m.box("drill_wheel_bracket", "paint", s * .93, s * .975, -.10, .02, -.65, -.55)
    m.box("foot_board", "wood", -.90, .90, -.20, -.175, -1.02, -.84)
    for x in (-.7, .7):
        m.beam("foot_board_arm", "paint", (x, -.07, -.74), (x, -.165, -.96), .04, .02)


def mower(m, id_, c):
    """Side-mounted finger-bar mower with a reel-less gathering board; cuts ripe crops."""
    headstock(m)
    m.cbox("mower_gearbox", "paint", -.14, .14, -.12, .14, -.26, -.05, .03)
    m.box("mower_sill", "paint", -.35, .35, -.05, .03, -.10, -.01)
    m.lathe("pto_coupling", "steel", [(.03, 0), (.03, .30), (.045, .31), (.045, .36)], (0, .02, -.06), (0, 0, 1), 10)
    yb = -GND + .10
    m.beam("mower_arm", "paint", (0, -.04, -.20), (.0, yb + .02, -.66), .10, .06)
    m.box("cutter_beam", "paint", -1.02, 1.02, yb - .01, yb + .03, -.74, -.62)
    for q in range(26):
        x = lerp(-.98, .98, q / 25)
        m.prism("finger", "steel", [(x - .022, -.625), (x + .022, -.625), (x + .004, -.48), (x - .004, -.48)], "y", yb - .006, yb + .018)
    m.group("$knife", (0, yb, -.6))
    m.box("knife_back", "steel", -.99, .99, yb + .0315, yb + .040, -.655, -.625)
    for q in range(26):
        x = lerp(-.97, .97, q / 25)
        m.prism("knife_section", "steel", [(x - .036, -.627), (x + .036, -.627), (x, -.54)], "y", yb + .0325, yb + .0375)
    m.into()
    for s in (1, -1):
        m.prism("mower_shoe", "paint", [(-.44, yb + .02), (-.50, -GND + .01), (-.86, -GND + .01), (-.86, -GND + .035), (-.74, yb + .06), (-.50, yb + .06)], "x", s * 1.0, s * 1.03)
    m.sheet("swath_board", "wood", lambda u, v: (lerp(-.98, .98, u), lerp(yb + .02, yb + .26, v), -.74 - .18 * v), (0, 1), (0, 1), .02, ref=(0, yb, 3))
    m.lathe("crank_disc", "steel", [(.10, 0), (.10, .025)], (.0, -.02, -.262), (0, 0, -1), 16)
    m.tube("pitman_rod", "wood", [(.05, .02, -.275), (.10, yb + .045, -.60), (.10, yb + .045, -.64)], .014, 6)
