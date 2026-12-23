"""Motorcycles: service and civilian solos and the Norton Big Four sidecar outfit. Dimensions in metres."""
import math
import numpy as np
from geo import Model, lerp, spline
from kit import *
from cars_gb import seatpos

OD = "#4b5230"
W = {
    # wb wheelbase, eng sv|ohv|twin|two, fork girder|tele, paint tank paint
    "gb_bsa_m20": dict(wb=1.372, L=2.18, H=.99, eng="sv", fork="girder", paint=OD, mil=True, name="BSA", bore=.082, bars="wide", pan=True, rack=True, reg="C 4316402"),
    "gb_norton_16h": dict(wb=1.372, L=2.16, H=.97, eng="sv", fork="girder", paint="#6a6a3c", mil=True, name="NORTON", bore=.079, bars="wide", pan=True, rack=True, slim=True),
    "gb_norton_big4": dict(wb=1.372, L=2.18, H=1.00, eng="sv", fork="girder", paint=OD, mil=True, name="NORTON", bore=.082, bars="wide", sidecar=True, rack=True),
    "gb_matchless_g3": dict(wb=1.334, L=2.10, H=.98, eng="ohv", fork="girder", paint=OD, mil=True, name="MATCHLESS", bore=.069, bars="wide", pan=True, rack=True),
    "gb_matchless_g3l": dict(wb=1.340, L=2.12, H=1.00, eng="ohv", fork="tele", paint=OD, mil=True, name="MATCHLESS", bore=.069, bars="wide", pan=True, rack=True),
    "gb_triumph_3hw": dict(wb=1.334, L=2.11, H=.98, eng="ohv", fork="girder", paint=OD, mil=True, name="TRIUMPH", bore=.070, bars="wide", pan=True, rack=True, box=True),
    "gb_re_wdco": dict(wb=1.372, L=2.12, H=1.02, eng="ohv", fork="girder", paint=OD, mil=True, name="ENFIELD", bore=.070, bars="wide", pan=True, rack=True, box=True),
    "gb_re_wdre": dict(wb=1.194, L=1.90, H=.92, eng="two", fork="band", paint=OD, mil=True, name="ENFIELD", bore=.054, bars="wide", small=True),
    "gb_triumph_speed_twin": dict(wb=1.397, L=2.13, H=1.02, eng="twin", fork="girder", paint="#6e1620", name="TRIUMPH", bore=.063, bars="sport", chrome=True, gold="#d9b64a", pill=True),
    "gb_bsa_a7": dict(wb=1.384, L=2.13, H=1.02, eng="twin", fork="tele", paint="#15161a", name="BSA", bore=.062, bars="sport", chrome=True, gold="#d8d8d4", pill=True),
    "gb_bsa_m21_aa": dict(wb=1.372, L=2.18, H=1.02, eng="sv", fork="girder", paint="#d7a921", name="BSA", bore=.082, bars="wide", sidecar="box", chrome=True, gold="#15161a", sign=("ROAD SERVICE", "#d7a921", "#15161a")),
}


def build(id_):
    c = W[id_]
    mil, small, chrome = c.get("mil"), c.get("small"), c.get("chrome")
    m = Model(id_, c["paint"], "#1a1b1d" if not mil else None, dirt=.4 if mil else .15, mats=dict(seat="#3b2a1e", trim="#3b2a1e"))
    CH = "chrome" if chrome else "paint"
    whl = "gb_wheel_moto19" if not small else "gb_wheel_moto_flea"
    R = .33 if not small else .30
    wb = c["wb"]
    zf, zb = wb / 2, -wb / 2
    m.layout.update(seats=[], crates=[], barrels=[])
    F = "paint2" if not mil else "paint"
    # ---- frame (steering head behind the front wheel)
    hd = np.array([0, .78 if not small else .72, zf - .215]); hb = hd + (0, -.17, .055)
    hd2 = hd + (0, .045, -.014)
    bbz = zb + (.50 if not small else .42)
    yk = .19 if not small else .20
    seaty = .74 if not small else .68
    sx = zb + .30
    st = np.array([0, .62 if not small else .57, sx + .06])
    r = .017 if not small else .013
    m.lathe("steering_head", F, [(.030, -.095), (.030, .115)], (hd + hb) / 2, tuple((hd - hb) / np.linalg.norm(hd - hb)), 10)
    m.tube("top_tube", F, [hd - (0, .035, .01), (0, .70 if not small else .64, 0.02), st], r, 8)
    m.tube("down_tube", F, [hb + (0, .02, 0), (0, .46, zf - .30), (0, yk + .03, zf - .36)], r * 1.1, 8)
    m.tube("seat_tube", F, [st + (0, .06, -.012), (0, yk + .02, bbz)], r, 8)
    for s in (1, -1):
        m.tube("cradle_tube", F, [(0, yk + .04, zf - .36), (s * .07, yk, zf - .42), (s * .085, yk, bbz + .02), (s * .10, yk + .05, bbz - .12), (s * .092, R, zb)], r * .8, 7)
        m.tube("seat_stay", F, [st + (0, .02, 0), (s * .075, .56, sx - .02), (s * .092, R + .02, zb)], r * .75, 7)
        m.box("rear_axle_lug", F, s * .085, s * .105, R - .035, R + .035, zb - .04, zb + .04)
    m.lathe("rear_spindle", "steel", [(.010, -.13), (.010, .13)], (0, R, zb), (1, 0, 0), 8)
    # ---- engine
    ez = (bbz + zf - .36) / 2 + .03
    cy0 = yk + .165
    casew = .085 if not small else .06
    m.cbox("crankcase", "alu", -casew, casew, yk + .015, yk + .19, ez - .125, ez + .115, .035)
    m.lathe("timing_cover", "alu", [(.082, 0), (.082, .025), (.06, .038)], (-casew, yk + .105, ez), (-1, 0, 0), 14)
    m.cbox("primary_chaincase", F if chrome else "paint", casew, casew + .055, yk + .03, yk + .185, bbz - .07, ez + .09, .03)
    gz = bbz + .035
    m.cbox("gearbox", "alu", -.075, .075, yk + .015, yk + .20, gz - .085, gz + .085, .03)
    m.box("engine_plate", F, -.045, .045, yk - .005, yk + .13, gz + .07, ez - .10)
    m.box("engine_plate", F, -.040, .040, yk - .003, yk + .13, ez + .10, zf - .345)
    b = c["bore"]
    nf = 9 if not small else 6
    hy = .185 if c["eng"] in ("sv",) else .175 if c["eng"] != "two" else .13
    xs = (0,) if c["eng"] != "twin" else (-.055, .055)
    lean = .0
    m.box("cylinder_barrel", "cast", -b * (1 if len(xs) == 1 else 1.5), b * (1 if len(xs) == 1 else 1.5), cy0, cy0 + hy, ez - b, ez + b) if len(xs) > 1 else m.lathe("cylinder_barrel", "cast", [(b * .82, 0), (b * .82, hy)], (0, cy0, ez), (0, 1, 0), 14)
    for k in range(nf):
        y = cy0 + .03 + k * (hy - .035) / nf
        if len(xs) > 1:
            m.box("cooling_fin", "cast", -b * 1.95, b * 1.95, y, y + .007, ez - b * 1.35, ez + b * 1.35)
        else:
            m.lathe("cooling_fin", "cast", [(b * 1.32, 0), (b * 1.32, .007)], (0, y, ez), (0, 1, 0), 16)
    yh = cy0 + hy
    if c["eng"] == "sv":
        for k in range(4):
            m.box("head_fin", "alu", -b * 1.25, b * 1.25, yh + .004 + k * .013, yh + .011 + k * .013, ez - b * 1.3, ez + b * 1.3)
        m.cbox("cylinder_head", "alu", -b, b, yh - .002, yh + .05, ez - b, ez + b, .01)
        m.box("valve_chest", "alu", -b * 1.25, -b * .7, cy0 - .005, cy0 + .10, ez - .05, ez + .05)
        yh2 = yh + .055
        port = (-.045, yh - .035, ez + b * .85)
        carb = (.02, yh - .03, ez - b - .055)
    elif c["eng"] == "two":
        for k in range(4):
            m.lathe("head_fin", "alu", [(b * 1.3, 0), (b * 1.3, .007)], (0, yh + .004 + k * .013, ez), (0, 1, 0), 16)
        m.lathe("cylinder_head", "alu", [(b * .85, -.002), (b * .85, .055)], (0, yh, ez), (0, 1, 0), 14)
        yh2 = yh + .058
        port = (0, yh - .07, ez + b * .8)
        carb = (0, yh - .06, ez - b - .05)
    else:
        w = b * (1.05 if len(xs) == 1 else 1.9)
        for k in range(5):
            m.box("head_fin", "cast", -w * 1.08, w * 1.08, yh + .003 + k * .014, yh + .010 + k * .014, ez - b * 1.35, ez + b * 1.3)
        m.cbox("cylinder_head", "cast", -w * .85, w * .85, yh - .002, yh + .075, ez - b, ez + b, .01)
        if len(xs) == 1:
            m.cbox("rocker_box", "alu", -b * .8, b * .8, yh + .070, yh + .115, ez - b * 1.0, ez + b * .95, .015)
            for d in (-.022, .022):
                m.tube("pushrod_tube", "chrome", [(-b * 1.08, cy0 - .04, ez + d * .5), (-b * .72, yh + .09, ez + d)], .010, 6)
        else:
            for d in (-1, 1):
                m.cbox("rocker_box", "alu", -b * 1.4, b * 1.4, yh + .070, yh + .108, ez + d * b * .62 - .030, ez + d * b * .62 + .030, .012)
                m.tube("pushrod_tube", "chrome", [(0, cy0 - .02, ez + d * b * 1.25), (0, yh + .08, ez + d * b * .8)], .011, 6)
        yh2 = yh + .112
        port = (-.03 if len(xs) == 1 else .055, yh + .035, ez + b * .95)
        carb = (0, yh + .03, ez - b - .06)
    m.lathe("spark_plug", "white", [(.010, 0), (.012, .012), (.007, .04)], (.03, yh2 - .02, ez + (.0 if c["eng"] != "ohv" else b * .9)), (.5, 1, 0), 8)
    m.tube("plug_lead", "black", [(.045, yh2 + .015, ez + (0 if c["eng"] != "ohv" else b * .9)), (.055, yh2 + .01, ez - .06), (.05, yk + .22, bbz + .10)], .005, 5)
    m.lathe("carburettor", "alu", [(.022, -.045), (.026, -.02), (.026, .03), (.020, .06)], carb, (0, 0, 1), 10)
    m.lathe("mixing_chamber", "alu", [(.021, -.03), (.021, .07), (.014, .078)], (carb[0], carb[1], carb[2]), (0, 1, 0), 10)
    m.lathe("air_cleaner", "black", [(.036, 0), (.036, .035), (.02, .04)], (carb[0], carb[1], carb[2] - .040), (0, 0, -1), 12)
    m.cbox("magdyno", "black", -.045, .045, yk + .185, yk + .255, ez - .20, ez - .115, .012) if not small else m.lathe("flywheel_magneto", "alu", [(.07, 0), (.07, .035), (.05, .045)], (-casew, yk + .10, ez), (-1, 0, 0), 14)
    m.tube("oil_pipe", "steel", [(-.05, yk + .06, ez - .10), (-.07, yk + .20, bbz + .04), (-.075, .47, sx + .11)], .005, 5)
    # exhaust along the right-hand side
    pipes = [port] if len(xs) == 1 else [(-.055, port[1], port[2]), (.055, port[1], port[2])]
    for px, py, pz in pipes:
        s = -1 if px <= 0 else 1
        m.tube("exhaust_pipe", "chrome" if chrome else "rust", [(px, py, pz - .02), (px + s * .02, py + .0, pz + .06), (s * .11, py - .14, pz + .10), (s * .135, yk + .06, pz + .02), (s * .14, yk + .035, bbz + .02), (s * .14, yk + .05, bbz - .10)], .019 if not small else .014, 8)
        m.lathe("silencer", "chrome" if chrome else "rust", [(.02, 0), (.038, .05), (.040, .36), (.030, .43), (.016, .47)] if not small else [(.015, 0), (.034, .04), (.034, .26), (.012, .30)], (s * .14, yk + .048, bbz - .08), (0, .10, -1), 12)
        m.tube("silencer_stay", F, [(s * .135, yk + .11, bbz - .30), (s * .10, R - .01, zb + .06)] if not small else [(s * .135, yk + .10, bbz - .22), (s * .10, R - .01, zb + .06)], .008, 5)
    m.layout["exhaust"] = [-.14, round(yk + .10, 3), round(bbz - .56, 3)]
    # ---- fuel and oil tanks, saddle
    ty = .665 if not small else .605
    tz1, tz0 = hd[2] - .045, sx + .13
    tw = .115 if not small else .085
    N = 14
    rg = lambda w, h, y, z: [(w * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), y + h * math.copysign(abs(math.sin(t)) ** .75, math.sin(t)), z) for t in np.linspace(0, 2 * math.pi, N + 1)[:-1]]
    rings = [rg(tw * .45, .055, ty + .085, tz1), rg(tw * .85, .080, ty + .085, tz1 - .035), rg(tw * 1.08, .092, ty + .085, lerp(tz1, tz0, .35)), rg(tw, .080, ty + .072, lerp(tz1, tz0, .65)), rg(tw * .62, .055, ty + .050, tz0 + .03), rg(tw * .35, .035, ty + .042, tz0)]
    m.loft("fuel_tank", "paint", rings)
    m.lathe("fuel_filler", "chrome" if chrome else "paint", [(.026, -.01), (.026, .012), (.030, .013), (.030, .025)], (.0, ty + .165, lerp(tz1, tz0, .38)), (0, 1, 0), 12)
    for s in (1, -1):
        m.cbox("knee_grip", "rubber", s * (tw * .90), s * (tw * 1.10), ty + .035, ty + .125, lerp(tz1, tz0, .78), lerp(tz1, tz0, .50), .008)
        m.decal(("text", c["name"], c["paint"], c.get("gold", "#d8d2bd")), (s * (tw * 1.08 + .004), ty + .095, lerp(tz1, tz0, .29)), .15, .045, "x+" if s > 0 else "x-", .006)
    m.cbox("oil_tank", "paint", -.125, -.045, .44 if not small else .40, .62 if not small else .54, sx + .02, sx + .14, .02) if c["eng"] != "two" else None
    m.lathe("oil_filler", "brass", [(.014, 0), (.014, .018)], (-.085, .615 if not small else .535, sx + .08), (0, 1, 0), 8) if c["eng"] != "two" else None
    m.cbox("battery", "black", .045, .125, .42 if not small else .38, .56 if not small else .49, sx + .02, sx + .14, .01)
    m.box("battery_strap", "steel", .043, .128, .46 if not small else .42, .48 if not small else .44, sx + .015, sx + .145)
    m.box("tank_bracket", F, -.06, .06, .47 if not small else .42, .49 if not small else .44, sx + .05, sx + .10)
    P = lambda u, v: ((v - .5) * 2 * lerp(.045, .135, min(1, (1 - u) * 1.55)) * (1 - .25 * max(0, .25 - (1 - u) * 0 - u) * 2), seaty + .012 * (1 - abs(2 * v - 1) ** 2) - .020 * math.sin(math.pi * u) - .035 * abs(2 * v - 1) ** 3 + .015 * (1 - u), lerp(sx - .10, sx + .20, u))
    m.sheet("saddle", "seat", P, np.linspace(0, 1, 8), np.linspace(0, 1, 9), .028, ref=(0, 0, sx))
    for s in (1, -1):
        y0 = .60 if not small else .56
        m.lathe("saddle_spring", "chrome" if chrome else "black", [(.022, y0 - seaty + .05), (.026, y0 - seaty + .07), (.021, -.055), (.026, -.045), (.021, -.03), (.024, -.012)], (s * .075, seaty, sx - .055), (0, 1, 0), 10)
        m.beam("saddle_spring_lug", F, (s * .075, y0 + .045, sx - .055), (s * .050, y0 - .005, sx - .005), .02, .016)
    m.tube("saddle_nose", F, [(0, seaty - .012, sx + .175), (0, .67 if not small else .62, sx + .16)], .012, 6)
    # ---- mudguards, carrier
    gr = R + .045
    gw = .070 if not small else .052

    def guard(nm, z, a0, a1, d=0., grp=None):
        A = np.radians(np.linspace(a0, a1, 13))
        m.sheet(nm, "paint" if not c.get("pill") else "paint", lambda u, v: (gw * (2 * v - 1), R + (gr - .030 * abs(2 * v - 1) ** 2.5) * math.sin(u), z + (gr - .030 * abs(2 * v - 1) ** 2.5) * math.cos(u)), A, np.linspace(0, 1, 7), .006, ref=(0, R, z))
    guard("rear_mudguard", zb, 28, 205)
    for a in (150, 192):
        t = math.radians(a)
        for s in (1, -1):
            m.tube("mudguard_stay", F, [(s * .098, R, zb), (s * gw, R + (gr - .02) * math.sin(t), zb + (gr - .02) * math.cos(t))], .006, 5)
    m.box("mudguard_bridge", F, -.075, .075, R + gr - .012, R + gr + .03, zb + .02, zb + .06) if False else None
    m.tube("mudguard_bridge", F, [(-.080, .575 if not small else .53, sx - .045), (0, R + gr * math.sin(math.radians(68)) + .004, zb + gr * math.cos(math.radians(68))), (.080, .575 if not small else .53, sx - .045)], .008, 5)
    if c.get("rack") or c.get("sidecar"):
        yr = R + gr + .035
        for x in (-.10, -.035, .035, .10):
            m.box("carrier_slat", F, x - .012, x + .012, yr, yr + .008, zb - .24, zb + .10)
        for z in (zb - .23, zb - .07, zb + .09):
            m.box("carrier_cross", F, -.115, .115, yr - .008, yr + .0005, z - .010, z + .010)
        for s in (1, -1):
            m.tube("carrier_stay", F, [(s * .105, yr - .004, zb - .20), (s * .097, R + .02, zb - .01)], .007, 5)
            m.tube("carrier_stay", F, [(s * .105, yr - .004, zb + .08), (s * .085, .52, sx - .06)], .007, 5)
    if c.get("pill"):
        m.cbox("pillion_pad", "seat", -.095, .095, R + gr + .005, R + gr + .055, zb - .16, zb + .13, .02)
    if c.get("pan"):
        for s in (1, -1):
            if c.get("box"):
                m.cbox("pannier", "paint", s * .125, s * .255, .40, .68, zb - .22, zb + .10, .015)
            else:
                m.cbox("pannier", "canvas", s * .125, s * .245, .40, .68, zb - .22, zb + .10, .03)
                m.box("pannier_flap", "canvas", s * .232, s * .256, .56, .685, zb - .225, zb + .105)
            for z in (zb - .13, zb + .01):
                m.box("pannier_strap", "leather" if not c.get("box") else "steel", s * .235, s * .262, .47, .66, z - .010, z + .010)
            m.tube("pannier_frame", F, [(s * .098, R + .02, zb), (s * .118, .46, zb - .10), (s * .118, .66, zb - .10), (s * .10, R + gr + .03, zb - .08)], .008, 5)
            m.box("pannier_bracket", F, s * .110, s * .132, .52, .55, zb - .14, zb - .05)
    # ---- transmission, footrests, stand
    m.box("chain_guard", F, .098, .125, R + .030, R + .075, zb + .02, bbz + .04)
    for y in (R + .052, R - .052):
        m.beam("rear_chain", "steel", (.108, y, zb), (.108, y if y > R else yk + .055, bbz + .02), .010, .012)
    m.tube("chain_guard_stay", F, [(.110, R + .035, bbz - .05), (.088, yk + .09, bbz - .05)], .007, 5)
    for s in (1, -1):
        m.tube("footrest", "steel", [(s * .07, yk + .015, gz + .01), (s * .15, yk + .015, gz + .01)], .010, 6)
        m.lathe("footrest_rubber", "rubber", [(.019, 0), (.019, .10)], (s * .15, yk + .015, gz + .01), (s, 0, 0), 8)
    m.tube("gear_pedal", "chrome" if chrome else "steel", [(-.07, yk + .10, gz + .02), (-.115, yk + .10, gz + .02), (-.13, yk + .07, gz + .13), (-.17, yk + .07, gz + .135)], .008, 6)
    m.tube("brake_pedal", "steel", [(.08, yk + .0, gz - .03), (.145, yk + .03, gz + .03), (.155, yk + .045, gz + .15), (.19, yk + .045, gz + .155)], .008, 6)
    m.tube("kick_starter", "chrome" if chrome else "steel", [(-.07, yk + .10, gz - .04), (-.12, yk + .10, gz - .045), (-.13, yk + .30, gz - .13), (-.21, yk + .30, gz - .135)], .010, 6)
    m.tube("rear_stand", F, [(.105, R - .05, zb - .01), (.11, R - .06, zb - .26), (-.11, R - .06, zb - .26), (-.105, R - .05, zb - .01)], .010, 6)
    m.box("tool_box", "paint", -.128, -.098, .40, .50, zb + .06, zb + .19)
    m.box("tool_box_lug", F, -.10, -.075, .45, .475, zb + .10, zb + .15)
    # ---- front fork, turning with the bars
    ax = (hd - hb) / np.linalg.norm(hd - hb)
    m.group("$front_fork", hd)
    crown = hb - ax * .02
    top = hd2 + ax * .03
    sp = .085 if not small else .062
    hub = np.array([0, R, zf])
    fwd = np.array([0, -ax[2], ax[1]])
    if c["fork"] == "tele":
        for s in (1, -1):
            a, b_ = top + fwd * .055 + (s * sp, 0, 0), crown + fwd * .055 + (s * sp, 0, 0)
            low = np.array([s * sp, R + .02, zf - .02])
            m.tube("fork_leg", "paint", [a, b_], .024, 9)
            m.tube("fork_stanchion", "chrome", [b_, lerp(b_, low, .4)], .017, 9)
            m.tube("fork_slider", "paint", [lerp(b_, low, .30), low + (0, -.03, .006)], .026, 9)
        for p in (top, crown):
            m.beam("fork_yoke", "paint", p + fwd * .03 - (sp + .02, 0, 0), p + fwd * .03 + (sp + .02, 0, 0), .09, .022, tuple(ax))
    else:
        for s in (1, -1):
            f0 = top + fwd * .075 + (s * sp * .55, -.01, 0)
            f1 = crown + fwd * .065 + (s * sp * .95, -.02, 0)
            m.tube("girder_front", "paint", [f0, f1, hub + (s * sp, .0, .012)], .012 if not small else .009, 7)
            r1 = crown + fwd * .020 + (s * sp * .95, -.05, 0)
            m.tube("girder_rear", "paint", [f0 + (0, -.02, 0) - fwd * .02, r1, hub + (s * sp, .0, -.012)], .010 if not small else .008, 7)
            m.box("fork_end", "paint", s * (sp - .010), s * (sp + .010), R - .03, R + .03, zf - .03, zf + .03)
            for p, q in ((top, .0), (crown, -.0)):
                m.beam("fork_link", "steel", p + (s * sp * .62, -.008, 0) - fwd * .01, p + (s * sp * .62, -.008, 0) + fwd * .085, .016, .030, tuple(ax))
        for p in (top, crown):
            m.lathe("link_spindle", "steel", [(.010, -sp * .9), (.010, sp * .9)], tuple(p + (0, -.008, 0)), (1, 0, 0), 8)
            m.lathe("link_spindle", "steel", [(.010, -sp * .9), (.010, sp * .9)], tuple(p + (0, -.008, 0) + fwd * .075), (1, 0, 0), 8)
        c0, c1 = crown + fwd * .070 + (0, .0, 0), top + fwd * .062 - (0, .0, 0)
        if c["fork"] == "girder":
            L_ = np.linalg.norm(c1 - c0)
            m.lathe("fork_spring", "black" if not chrome else "chrome", [(v, t) for k in range(7) for v, t in ((.026, L_ * (k + .05) / 7), (.033, L_ * (k + .5) / 7))] + [(.026, L_)], tuple(c0), tuple((c1 - c0) / L_), 12)
        else:
            for s in (1, -1):
                m.tube("rubber_band_spring", "rubber", [c0 + (s * .035, 0, 0), c1 + (s * .035, 0, 0)], .014, 6)
    m.lathe("steering_stem", "steel", [(.015, 0), (.015, float(np.linalg.norm(top - crown)))], tuple(crown), tuple(ax), 8)
    m.lathe("front_spindle", "steel", [(.009, -sp - .025), (.009, sp + .025)], tuple(hub), (1, 0, 0), 8)
    m.lathe("front_brake_plate", "alu", [(.085 if not small else .055, 0), (.085 if not small else .055, .012), (.05, .018)], (.036, R, zf), (1, 0, 0), 16)
    A = np.radians(np.linspace(-12, 172, 13))
    m.sheet("front_mudguard", "paint", lambda u, v: (gw * .92 * (2 * v - 1), R + (gr - .030 * abs(2 * v - 1) ** 2.5) * math.sin(u), zf - (gr - .030 * abs(2 * v - 1) ** 2.5) * math.cos(u) * -1), np.radians(np.linspace(20, 196, 13)), np.linspace(0, 1, 7), .006, ref=(0, R, zf))
    for a in (62, 150, 185):
        t = math.radians(a)
        for s in (1, -1):
            m.tube("front_guard_stay", F, [(s * sp, R + .01, zf), (s * gw * .92, R + (gr - .022) * math.sin(t), zf + (gr - .022) * math.cos(t))], .0055, 5)
    if mil or not chrome:
        pass
    # bars and controls
    bw = .37 if c["bars"] == "wide" else .335
    by = top[1] + (.10 if c["bars"] == "wide" else .06)
    bz = top[2] - .02
    m.tube("handlebar", "chrome" if chrome else "black", [(-bw, by - .015, bz - .16), (-bw * .6, by, bz - .07), (-.09, top[1] + .025, bz + .01), (.09, top[1] + .025, bz + .01), (bw * .6, by, bz - .07), (bw, by - .015, bz - .16)], .0115, 8)
    m.box("bar_clamp", "paint", -.05, .05, top[1] - .01, top[1] + .042, bz - .012, bz + .032)
    for s in (1, -1):
        d = np.array([s * bw * .4, -.015, -.09]); d /= np.linalg.norm(d)
        e = np.array([s * bw, by - .015, bz - .16])
        m.lathe("hand_grip", "rubber", [(.018, -.115), (.018, .0), (.020, .003), (.016, .008)], tuple(e), tuple(d), 10)
        m.tube("control_lever", "chrome" if chrome else "steel", [tuple(e - d * .14), tuple(e - d * .135 + np.array([0, -.005, .045])), tuple(e - d * .01 + np.array([0, -.010, .055]))], .006, 5)
        m.tube("control_cable", "black", [tuple(e - d * .14), tuple(np.array([s * .10, top[1] + .02, bz + .10])), tuple(np.array([s * .04, hd[1] - .06, hd[2] + .06]))], .0045, 5)
    if mil or c.get("pill"):
        e = np.array([-bw * .62, by, bz - .07])
        mirror(m, -1, tuple(e + (0, .008, .0)), .05, .11, .042, "black" if mil else "chrome")
    lp = crown + fwd * .15 + (0, .115, .0)
    rl = .078 if not small else .062
    headlamp(m, 0, tuple(lp + (0, 0, .035)), rl, body="paint" if mil else "chrome" if chrome else "paint2", rim="paint" if mil else "chrome", hood=bool(mil))
    # keep the lamp on the fork group
    for p in m.parts[-6:]:
        if p["group"] == "body" and p["name"] in ("headlamp_shell", "headlamp_rim", "blackout_mask", "blackout_slot"):
            p["group"] = "$front_fork"
    m.group("$front_fork")
    for s in (1, -1):
        m.beam("lamp_bracket", F, tuple(lp + (s * rl * .9, 0, -.02)), tuple(lerp(top, crown, .35) + fwd * .070 + (s * sp * .72, 0, 0)), .014, .010)
    m.lathe("speedometer", "black", [(.036, -.05), (.040, .0), (.036, .006)], tuple(top + fwd * .085 + (0, .035, 0)), (0, .85, -.5), 14)
    q = top + fwd * .085 + (0, .035, 0)
    m.lathe("speedometer_dial", "white", [(.032, .004), (.032, .0085)], tuple(q), (0, .85, -.5), 14)
    m.beam("speedometer_bracket", F, tuple(q - (0, .03, 0)), tuple(top + fwd * .03), .02, .01)
    if not mil:
        plate(m, registration(id_), tuple(np.array([0, R + gr + .052, zf - .0])), "z+", .20, .05) if False else None
    m.into()
    # ---- rear lamp and plate
    t = math.radians(172)
    yp, zp = R + .30, zb - gr * .86 - .035
    m.box("number_board", "black", -.10, .10, yp - .085, yp + .070, zp - .006, zp + .006)
    m.box("number_board_bracket", F, -.02, .02, yp - .05, yp + .05, zp + .004, zp + .075)
    plate(m, c.get("reg") or registration(id_, mil), (0, yp - .025, zp - .018), "z-", .175, .070)
    m.group("&taillight_c")
    m.lathe("tail_lamp_glass", "red", [(.024, .012), (.020, .030)], (0, yp + .045, zp - .012), (0, 0, -1), 10)
    m.into()
    m.lathe("tail_lamp_body", "black", [(.028, -.012), (.028, .014)], (0, yp + .045, zp - .012), (0, 0, -1), 10)

    m.layout["steer_axis"] = [0, round(float(ax[1]), 4), round(float(ax[2]), 4)]
    m.layout["fork"] = [round(float(v), 4) for v in hd]
    wheels = [dict(pos=[0, R, round(zf, 4)], steer=True, mirror=False), dict(pos=[0, R, round(zb, 4)], steer=False, mirror=False)]
    B = [[0, .55, round(z, 3), .5, .7] for z in (zf - .1, 0, zb + .1)]
    seatpos(m, 0, seaty + .02, sx + .03, True, .35, 3)
    m.layout["crates"].append(dict(pos=[0, round(R + gr + .08, 3), round(zb - .06, 3)], part="pannier"))
    if c.get("pill"):
        seatpos(m, 0, R + gr + .06, zb - .0, False, .35, 3)
    if c.get("sidecar"):
        sidecar(m, c, wheels, B, dict(R=R, zf=zf, zb=zb, F=F, yk=yk, whl=whl, gr=gr, gw=gw, hd=hd))
    m.layout.update(kind="motorcycle", wheel=whl, wheels=wheels, engine=[0, round(yk + .15, 3), round(ez, 3)], body=B, compact=True)
    return m.save()


def sidecar(m, c, wheels, B, g):
    """Nearside (left, +X) sidecar with its own frame, wheel and mudguard."""
    R, zf, zb, F, yk, gr, gw = (g[k] for k in ("R", "zf", "zb", "F", "yk", "gr", "gw"))
    x0, x1, xw = .26, .84, 1.02
    zw = zb + .20
    y = .30
    m.tube("sidecar_frame", F, [(x0, y, zf - .12), (x0, y, zb - .10), (x1, y, zb - .10), (x1, y, zf - .20), (x0, y, zf - .12)], .017, 7)
    for z in (zf - .42, zw):
        m.tube("sidecar_cross", F, [(x0, y, z), (x1 + (.02 if z == zw else 0), y, z)], .015, 7)
    m.tube("sidecar_axle", "steel", [(x1 - .02, y, zw), (x1 + .06, R, zw), (xw + .07, R, zw)], .016, 7)
    for p, q in (((x0, y, zf - .38), (.05, yk + .02, zf - .38)), ((x0, y, zb - .02), (.10, R - .0, zb + .03)), ((x0, y, zf - .30), (.018, .52, zf - .285)), ((x0, y, zb + .32), (.065, .565, zb + .285))):
        m.tube("sidecar_connection", F, [p, q], .013, 7)
    # mudguard
    A = np.radians(np.linspace(8, 185, 13))
    m.sheet("sidecar_mudguard", "paint", lambda u, v: (xw + gw * 1.15 * (2 * v - 1), R + (gr - .03 * abs(2 * v - 1) ** 2.5) * math.sin(u), zw + (gr - .03 * abs(2 * v - 1) ** 2.5) * math.cos(u)), A, np.linspace(0, 1, 7), .006, ref=(xw, R, zw))
    for a in (35, 90, 150):
        t = math.radians(a)
        m.tube("sidecar_guard_stay", F, [(x1, y, zw + (.3 if a < 60 else 0 if a == 90 else -.3)), (xw - gw * 1.1, R + (gr - .02) * math.sin(t), zw + (gr - .02) * math.cos(t))], .008, 5)
    m.lathe("side_lamp", "paint", [(.018, -.04), (.028, -.01), (.029, .015)], (xw, R + gr + .035, zw + .06), (0, 0, 1), 10)
    m.lathe("side_lamp_lens", "lens", [(.025, .013), (.015, .024)], (xw, R + gr + .035, zw + .06), (0, 0, 1), 10)
    m.box("side_lamp_foot", F, xw - .01, xw + .01, R + gr - .015, R + gr + .02, zw + .035, zw + .055)
    xa, xb = x0 + .03, x1 - .03
    if c["sidecar"] == "box":                                   # patrol tool box with two lids
        m.cbox("sidecar_box", "paint", xa, xb, y + .02, y + .52, zb - .02, zf - .10, .02)
        m.cbox("sidecar_box_lid", "paint", xa - .012, xb + .012, y + .515, y + .575, zb - .035, zf - .085, .015)
        for z in (zb + .25, zf - .40):
            m.box("sidecar_lid_catch", "chrome", xb + .008, xb + .022, y + .46, y + .56, z - .02, z + .02)
            m.box("sidecar_hinge", "steel", xa - .018, xa - .008, y + .49, y + .55, z - .03, z + .03)
        m.decal(("text",) + c["sign"], (xb + .004, y + .28, (zf + zb) / 2 - .06), .85, .22, "x+", .006)
        m.decal(("text",) + c["sign"], ((xa + xb) / 2, y + .28, zb - .024), .42, .11, "z-", .006)
        for s in (xa + .08, xb - .08):
            for z in (zb + .05, zf - .2):
                m.box("sidecar_mount", F, s - .03, s + .03, y - .01, y + .03, z - .03, z + .03)
        m.layout["crates"].append(dict(pos=[round((xa + xb) / 2, 3), round(y + .2, 3), round((zf + zb) / 2, 3)], part="utility"))
    else:
        cx, w = (xa + xb) / 2, (xb - xa) / 2
        st = [(zf + .14, .10, y + .20, y + .36), (zf + .02, .17, y + .10, y + .42), (zf - .22, w * .92, y + .02, y + .48), (zf - .50, w, y + .01, y + .50)]
        Pn = lambda u, v: None
        ts = np.linspace(0, 1, 13)
        sec = lambda hw, a, b: [(cx + hw * math.copysign(abs(math.cos(math.pi * t)) ** .5, math.cos(math.pi * t)), a + (b - a) * abs(math.sin(math.pi * t)) ** .5) for t in ts]
        m.sheet("sidecar_nose", "paint", lambda u, v: _sec(st, u, v, cx), np.linspace(0, 1, 9), ts, .012, ref=(cx, y + .2, zf - .4), inner="trim")
        m.prism("sidecar_nose_cap", "paint", _capsec(st[0], cx), "z", zf + .13, zf + .145)
        zc0, zc1 = zf - .50, zb - .06
        for s, x in ((1, xb), (-1, xa)):
            m.sheet("sidecar_side", "paint", lambda u, v, s=s: (cx + s * w, lerp(y + .01, lerp(y + .50, y + .42, math.sin(math.pi * min(1, u * 1.3))) if u < .77 else y + .52, v), lerp(zc0, zc1, u)), np.linspace(0, 1, 9), (0, 1), .012, ref=(cx, y + .2, (zc0 + zc1) / 2), inner="trim")
        m.box("sidecar_floor", "paint", xa + .003, xb - .003, y + .005, y + .025, zc1 + .002, zf - .24)
        m.sheet("sidecar_belly", "paint", lambda u, v: (cx + (2 * v - 1) * lerp(.10, w * .95, min(1, u * 1.3)), lerp(y + .205, y + .015, min(1, u * 1.5)), lerp(zf + .135, zf - .30, u)), np.linspace(0, 1, 6), (0, 1), .012, ref=(cx, y + 3, zf - .1))
        m.box("sidecar_back", "paint", xa + .002, xb - .002, y + .006, y + .74, zc1 - .002, zc1 + .014)
        m.cbox("sidecar_cushion", "seat", xa + .03, xb - .03, y + .10, y + .20, zc1 + .06, zc1 + .48, .03)
        m.box("sidecar_seat_base", "trim", xa + .05, xb - .05, y + .024, y + .11, zc1 + .08, zc1 + .46)
        m.cbox("sidecar_backrest", "seat", xa + .03, xb - .03, y + .18, y + .70, zc1 + .012, zc1 + .10, .03)
        m.tube("sidecar_grab_rail", "black", [(xa + .06, y + .47, zc0 - .01), (xa + .06, y + .54, zc0 - .03), (xb - .06, y + .54, zc0 - .03), (xb - .06, y + .47, zc0 - .01)], .010, 6)
        wheel_spare(m, (cx, y + .42, zc1 - .055), R)
        m.box("spare_boss", "black", cx - .05, cx + .05, y + .37, y + .47, zc1 - .055, zc1 + .0)
        m.box("sidecar_mount", F, xa + .05, xa + .12, y - .01, y + .02, zc1 + .10, zc1 + .16)
        m.box("sidecar_mount", F, xb - .12, xb - .05, y - .01, y + .02, zc1 + .10, zc1 + .16)
        m.box("sidecar_mount", F, xa + .05, xb - .05, y - .01, y + .02, zf - .44, zf - .40)
        seatpos(m, cx, y + .21, zc1 + .26, False, 1.2, 3)
    wheels.append(dict(pos=[xw, R, round(zw, 4)], steer=False, mirror=True))
    B += [[round((xa + xb) / 2, 3), .60, round(z, 3), .62, .6] for z in (zf - .3, zb + .25)]


def _sec(st, u, v, cx):
    z = np.array([q[0] for q in st]); k = u * (len(st) - 1); i = min(len(st) - 2, int(k)); f = k - i
    zz, hw, a, b = (lerp(st[i][j], st[i + 1][j], f) for j in range(4))
    t = math.pi * v
    return cx + hw * math.copysign(abs(math.cos(t)) ** .5, math.cos(t)), a + (b - a) * abs(math.sin(t)) ** .5, zz


def _capsec(s, cx):
    _, hw, a, b = s
    p = [(cx + hw * math.copysign(abs(math.cos(t)) ** .5, math.cos(t)), a + (b - a) * abs(math.sin(t)) ** .5) for t in np.linspace(0, math.pi, 13)]
    return p


def wheel_spare(m, c, R):
    m.ring("spare_tyre", "rubber", [(R - .075, -.035), (R - .02, -.042), (R, 0), (R - .02, .042), (R - .075, .035)], c, (0, 0, 1), 24)
    m.ring("spare_rim", "black", [(R - .085, -.030), (R - .07, -.034), (R - .07, .034), (R - .085, .030)], c, (0, 0, 1), 24)
    m.lathe("spare_hub", "steel", [(.035, -.05), (.035, .05)], c, (0, 0, 1), 10)
    for k in range(16):
        t = 2 * math.pi * k / 16
        d = .3 * (1 if k % 2 else -1)
        m.beam("spare_spoke", "steel", (c[0] + .032 * math.cos(t + d), c[1] + .032 * math.sin(t + d), c[2] + (.03 if k % 4 < 2 else -.03)), (c[0] + (R - .08) * math.cos(t), c[1] + (R - .08) * math.sin(t), c[2]), .005, .005)
