"""Light four-wheel-drive vehicles: Land Rover Series I and the lend-lease Willys MB and Dodge WC."""
import math
import numpy as np
from geo import Model, lerp
from kit import *
from cars_gb import tilt, seatpos, wheelhouse, GREEN
from trucks_gb import wheel_static, boxbody
import wheels_gb

W = {
    "gb_land_rover_s1": dict(wb=2.032, L=3.35, Wd=1.55, H=1.87, wheel="gb_wheel_landrover", paint="#5f7f63", drive=-1, nose=.42, bon=1.02, belt=1.06, wind=.42, grille="mesh", bed=.62, tilt=False),
    "gb_land_rover_s1_tilt": dict(wb=2.032, L=3.38, Wd=1.55, H=1.90, wheel="gb_wheel_landrover", paint="#5f7f63", drive=-1, nose=.42, bon=1.02, belt=1.06, wind=.42, grille="mesh", bed=.62, tilt=True),
    "gb_willys_mb": dict(wb=2.032, L=3.33, Wd=1.57, H=1.77, wheel="gb_wheel_ndt16", paint="#565a34", drive=1, nose=.40, bon=.98, belt=.99, wind=.46, grille="slots", bed=0, mil=True),
    "gb_dodge_wc51": dict(wb=2.489, L=4.24, Wd=2.00, H=2.07, wheel="gb_wheel_truck16", paint="#565a34", drive=1, nose=.56, bon=1.14, belt=1.26, wind=.52, grille="bars", bed=1.0, mil=True, tilt=True, big=True),
    "gb_dodge_wc54": dict(wb=3.073, L=4.92, Wd=1.93, H=2.28, wheel="gb_wheel_truck16", paint="#565a34", drive=1, nose=.56, bon=1.14, belt=1.32, wind=.62, grille="bars", bed=1.0, mil=True, amb=True, big=True),
}


def build(id_):
    c = W[id_]
    mil, big = c.get("mil"), c.get("big")
    m = Model(id_, c["paint"], None, dirt=.45 if mil else .35, mats=dict(trim="#5a5136", seat="#5d5636" if mil else "#3a3a30"))
    wd = wheels_gb.W[c["wheel"]]
    R, L, Wd, H, wb = wd["d"] / 2, c["L"], c["Wd"], c["H"], c["wb"]
    hw = Wd / 2
    zf, zb = wb / 2, -wb / 2
    zfront = zf + c["nose"]
    z0 = zfront - L + .06
    trk = Wd - wd["w"] - (.10 if not big else .16)
    dr = c["drive"]
    X = .33 if not big else .38
    yfr = R + (.16 if not big else .20)
    fl = yfr + .05
    belt = c["belt"]
    zr = zfront - .08
    zw = zr - c["bon"]                                       # screen foot
    sill = yfr - .05
    chassis(m, z0 + .03, zfront - .02, yfr - .07, X, .12, .055, 5)
    m.layout.update(seats=[], crates=[], barrels=[])
    for z in (zf, zb):
        axle(m, z, R, trk - .08, live=True, r=.036)
    for s in (1, -1):
        for z in (zf, zb):
            leaf(m, s * X, R + .06, z, .44, max(.03, yfr - .19 - R), 5, .055)
            m.box("axle_seat", "black", s * X - .04, s * X + .04, R + .01, R + .08, z - .05, z + .05)
        m.beam("steering_arm", "steel", (s * (trk / 2 - .12), R - .03, zf - .14), (s * (trk / 2 - .09), R, zf), .025, .025)
    m.tube("track_rod", "steel", [(-trk / 2 + .12, R - .03, zf - .14), (trk / 2 - .12, R - .03, zf - .14)], .014, 6)
    ze = zr - .62
    top = belt - .16
    m.cbox("engine_block", "cast", -.15, .15, yfr - .12, top - .10, ze - .34, ze + .34, .03)
    m.cbox("sump", "cast", -.13, .13, yfr - .24, yfr - .10, ze - .28, ze + .28, .03)
    m.cbox("gearbox", "cast", -.13, .13, yfr - .18, fl - .03, ze - .84, ze - .32, .03)
    m.cbox("transfer_box", "cast", -.10, .26, yfr - .24, yfr - .05, ze - 1.08, ze - .80, .03)
    m.box("gearbox_cross_member", "black", -X, X, yfr - .15, yfr - .09, ze - .98, ze - .90)
    m.tube("propeller_shaft", "steel", [(.10, yfr - .16, ze - 1.05), (0, R + .02, zb + .12)], .028, 8)
    m.tube("front_shaft", "steel", [(.18, yfr - .17, ze - .82), (.04, R + .02, zf - .12)], .026, 8)
    exhaust(m, -dr * .30 if not big else -dr * .55, yfr - .16, ze - .1, z0 + .45, .024, True, tail=(-dr * (hw - .14), yfr - .15, z0 + .25))

    # ---- bonnet, grille, wings
    bh = .43 if not big else .47
    lr = c["grille"] == "mesh"
    ybt = belt - (.05 if not lr else .04)
    st = [(zr - .09, bh * (.86 if not lr else .96), yfr - .02, ybt - (.05 if not big else .13), 7.), (zw + .02, bh * 1.05 + (.05 if big else 0), yfr - .02, belt - .012, 8.)]
    bx = bonnet(m, st, hinge="paint", k=17)
    y0, y1 = yfr + .02, ybt - (.10 if not big else .19)
    G = lambda u, v, d=0.: (u, lerp(y0, y1, v), zr + d)
    if c["grille"] == "slots":                                  # nine-slot pressed grille
        gw = .60
        hs = []
        for k in range(9):
            u = (k - 4) * .088
            hs.append((u - .024, u + .024, .16, .92))
        P = lambda u, v, d=0.: (u, lerp(y0 - .06, y1 + .06, v), zr - .03 * v + d)
        m.sheet("grille", "paint", P, sorted({-gw, gw, -.45, .45}), (0, .5, 1), .020, hs, ref=(0, .8, zr - 5))
        m.sheet("radiator_core", "mesh", lambda u, v: P(u, v, -.045), (-.42, 0, .42), (.10, .95), .04, ref=(0, .8, zr - 5))
        m.sheet("grille_flange", "paint", lambda u, v: (u, y1 + .055, zr - .03 - v * .10), (-gw, gw), (0, 1), .016, ref=(0, 0, zr))
        lx, ly, lz = .515, min(lerp(y0, y1, .66), 2 * R + .09 + .01 - .125), zr - .005
    elif c["grille"] == "bars":
        gw = .42
        P = lambda u, v, d=0.: (u * gw, lerp(y0, y1, v), zr - .02 * v + d)
        m.sheet("radiator_core", "mesh", lambda u, v: P(u, v, -.04), (-1, 0, 1), (0, 1), .04, ref=(0, 1, zr - 5))
        m.sheet("radiator_shell", "paint", lambda u, v: P(u, v, .01), (-1.12, -1, 0, 1, 1.12), (-.08, 0, 1, 1.16), .13, [(-1, 1, 0, 1)], ref=(0, 1, zr - 5))
        for u in np.linspace(-.93, .93, 15):
            m.tube("grille_bar", "paint", [P(u, -.02, .014), P(u, 1.02, .014)], .009, 5)
        for v in (.33, .66):
            m.tube("grille_cross", "paint", [P(-1.02, v, .006), P(1.02, v, .006)], .008, 4)
        lx, ly, lz = .60, None, None
    else:                                                       # Series I: lamps behind a galvanised mesh panel between the wings
        gw = .46
        P = lambda u, v, d=0.: (u * gw, lerp(y0 - .02, y1 + .055, v), zr - .10 + d)
        m.sheet("grille_panel", "paint", P, (-1, 0, 1), (0, 1), .02, [(-.62, .62, .12, .90)], ref=(0, 1, zr - 5))
        m.sheet("radiator_core", "mesh", lambda u, v: P(u, v, -.045), (-.7, 0, .7), (.06, .95), .04, ref=(0, 1, zr - 5))
        for u in np.linspace(-.98, .98, 17):
            m.tube("grille_wire", "alu", [P(u, 0., .10), P(u, .98, .10)], .005, 4)
        for v in np.linspace(.01, .97, 8):
            m.tube("grille_wire", "alu", [P(-1, v, .106), P(1, v, .106)], .005, 4)
        for u in (-1, 1):
            m.beam("grille_stay", "alu", P(u, .5, -.0), P(u, .5, .10), .02, .012)
        lx, ly, lz = .355, lerp(y0, y1, .60), zr - .085
    RR = R + .09
    xo = hw - .01
    yw = R + RR + .01
    for s in (1, -1):
        if lr:                                                   # box-section wing with flat front and sides
            yt = ybt - .06
            Ra = R + .085
            zz0, zz1 = zw + .10, zr + .02
            arch = lambda z: max(yfr - .06, R + math.sqrt(max(0, Ra * Ra - (z - zf) ** 2))) if abs(z - zf) < Ra else yfr - .06
            us = sorted({0, 1, *[(zz1 - (zf + (Ra - .0001) * math.cos(k))) / (zz1 - zz0) for k in np.linspace(0, math.pi, 11) if zz0 < zf + Ra * math.cos(k) < zz1]})
            m.sheet("wing_side", "paint", lambda u, v: (s * xo, lerp(arch(lerp(zz1, zz0, u)), yt - .05, v), lerp(zz1, zz0, u)), us, (0, .5, 1), .016, ref=(0, .8, zf))
            m.sheet("wing_top", "paint", lambda u, v: (s * lerp(.46, xo - .05, v), yt, lerp(zz1, zz0, u)), (0, 1), (0, 1), .016, ref=(0, 0, zf))
            m.sheet("wing_edge", "paint", lambda u, v: (s * (xo - .05 + .05 * math.sin(v * math.pi / 2)), yt - .05 + .05 * math.cos(v * math.pi / 2), lerp(zz1, zz0, u)), (0, 1), (0, .33, .67, 1), .016, ref=(s * .4, .3, zf))
            m.sheet("wing_front", "paint", lambda u, v: (s * lerp(.46, xo - .008, u), lerp(yfr - .06, yt - .004, v), zz1), (0, .75, 1), (0, 1), .016, ref=(0, .8, zf))
            m.sheet("wing_inner", "paint", lambda u, v: (s * .465, lerp(yfr - .06, yt, v), lerp(zz1, zz0, u)), (0, 1), (0, 1), .014, ref=(s * 5, .8, zf))
            m.sheet("wing_rear", "paint", lambda u, v: (s * lerp(.46, xo - .006, u), lerp(yfr - .06, yt - .004, v), zz0 + .016), (0, 1), (0, 1), .016, ref=(0, .8, zf))
            m.lathe("side_lamp", "chrome", [(.034, -.01), (.036, .02)], (s * (xo - .12), yt - .16, zz1), (0, 0, 1), 10)
            m.lathe("side_lamp_lens", "lens", [(.030, .018), (.02, .032)], (s * (xo - .12), yt - .16, zz1), (0, 0, 1), 10)
        else:
            ff = zfront - .0
            pth = [(min(ff, zf + RR + .02), yw - .10 if not big else yw - .16), (zf + RR * .78, yw - .004), (zf + RR * .4, yw), (zf - RR * .5, yw), (zf - RR * .95, yw - .16), (zf - RR - .16, sill + .06)]
            xin = lambda u: bh - .02
            wing(m, "front_wing", s, pth, xin, xo, "paint", lip=[(0, .03), (.5, .05), (1, .01)], crown=.004, n=15)
            m.sheet("engine_valance", "black", lambda u, v: (s * (bh - .03), lerp(yfr - .10, yfr + .04, v), lerp(zr - .06, zw + .05, u)), (0, 1), (0, 1), .012, ref=(0, .6, zf))
        if ly is None:
            ly_, lz_ = yw + .15, zf + RR * .55
            headlamp(m, s, (s * lx, ly_, lz_ + .06), .09, body="paint", stand=(s * lx, yw - .02, lz_ - .02), rim="paint", hood=s < 0 and mil)
            m.tube("lamp_guard", "paint", [(s * (lx - .11), yw - .01, lz_ + .12), (s * (lx - .11), ly_ + .11, lz_ + .14), (s * (lx + .11), ly_ + .11, lz_ + .14), (s * (lx + .11), yw - .01, lz_ + .12)], .010, 5)
        else:
            headlamp(m, s, (s * lx, ly, lz), .085, body="paint", depth=.06, rim="paint" if mil else "chrome", hood=False)
        if not lr:
            xs = bh * .8 if not big else xo - .10
            y_ = yw + .06 if big else y0 + .02
            if big:
                m.lathe("side_lamp", "paint", [(.030, -.04), (.032, .02)], (s * xs, y_, zf + .02), (0, 0, 1), 10)
                m.lathe("side_lamp_lens", "lens", [(.026, .018), (.018, .03)], (s * xs, y_, zf + .02), (0, 0, 1), 10)
                m.beam("side_lamp_stalk", "black", (s * xs, yw - .01, zf), (s * xs, y_, zf), .015, .015)
            else:
                m.lathe("side_lamp", "paint", [(.024, -.02), (.026, .012)], (s * .515, y0 + .02, zr + .002), (0, 0, 1), 10)
                m.lathe("side_lamp_lens", "lens", [(.022, .010), (.015, .02)], (s * .515, y0 + .02, zr + .002), (0, 0, 1), 10)
        for z in (zr - .25,):
            m.tube("bonnet_catch", "steel", [(s * (bx(ybt - .22, z) - .002), ybt - .24, z), (s * (bx(ybt - .22, z) + .02), ybt - .19, z), (s * (bx(ybt - .15, z) + .0), ybt - .13, z)], .007, 5)
    zbp = zfront + .02
    m.box("front_bumper", "paint" if not lr else "alu", -hw + .05, hw - .05, yfr - .15, yfr - .02, zbp - .03, zbp + .01)
    for s in (1, -1):
        m.box("bumper_iron", "black", s * (X - .025), s * (X + .025), yfr - .12, yfr - .03, zfront - .12, zbp - .025)
        if mil:
            m.tube("tow_hook", "steel", [(s * X, yfr - .02, zbp - .01), (s * X, yfr + .04, zbp), (s * X, yfr + .03, zbp + .05), (s * X, yfr - .01, zbp + .05)], .013, 6)
    if mil:
        zs_ = (zr + zw) / 2 + .05
        m.decal(("star",), (0, bx.top(zs_) + .005, zs_), .40, .40, "y+", .010)
        for p in m.parts[-2:]:                                  # lie along the slope of the bonnet
            if p["mat"].startswith("decal") or "sign" in p["name"]:
                p["V"][:, 1] += np.array([bx.top(z) for z in p["V"][:, 2]]) - bx.top(zs_)
                p["cube"] = None

    # ---- tub
    amb = c.get("amb")
    zfl0 = z0 + .02
    zd1, zd0 = zw - .10, zw - .74                                # door opening
    wx = hw - .012
    step = belt - (.30 if not big else .34)
    Ra = R + .10
    archb = lambda z: max(sill, R + math.sqrt(max(0, Ra * Ra - (z - zb) ** 2))) if abs(z - zb) < Ra else sill
    ztub = zfl0 if not amb else zd0 - .30
    m.box("floor_pan", "floor" if not lr else "alu", -hw + .035, hw - .035, fl - .02, fl, max(ztub, zb + Ra * .9) if big else zb + Ra * .9, zw + .06)
    for s in (1, -1):
        for z in (zw - .1, zb + Ra + .06):
            m.box("tub_mount", "black", s * (X - .04), s * (X + .12), yfr - .012, fl - .018, z - .04, z + .04)
    for s in (1, -1):
        if lr or amb:                                           # separate doors
            key = "f" + ("l" if s > 0 else "r")
            nm = f"$door_{key}"
            m.sheet("cowl_side", "paint", lambda u, v: (s * wx, lerp(sill, belt, v), lerp(zw + .12, zd1, u)), (0, 1), (0, 1), .02, ref=(0, .8, zw))
            m.group(nm, (s * wx, sill, zd1))
            yt = belt if not amb else H - .16
            hl = [(.10, .90, (belt + .02 - sill) / (yt - sill), 1 - .06 / (yt - sill))] if amb else []
            m.sheet("door_panel", "paint", lambda u, v: (s * wx, lerp(sill + .01, yt - .005, v), lerp(zd1 - .006, zd0 + .006, u)), (0, 1), (0, 1), .024, hl, ref=(0, .8, zw - .4), inner="trim" if amb else None)
            if amb:
                m.group(f"$window_door_{key}")
                m.box("door_glass", "glass", s * (wx - .016), s * (wx - .010), belt + .005, yt - .045, zd0 + .05, zd1 - .05)
                m.group(nm)
            m.tube("door_handle", "steel", [(s * (wx - .002), belt - .10, zd0 + .08), (s * (wx + .03), belt - .10, zd0 + .08), (s * (wx + .03), belt - .10, zd0 + .18)], .008, 5)
            for y in (sill + .12, belt - .08):
                m.lathe("door_hinge", "paint", [(.012, -.04), (.012, .04)], (s * (wx + .003), y, zd1), (0, 1, 0), 6)
            m.into()
            m.layout.setdefault("doors", []).append(dict(obj=nm, hinge=[round(s * wx, 4), round(sill, 4), round(zd1, 4)], sign=s))
            for z in (zd1, zd0):
                m.box("door_post", "paint", s * (wx - .05), s * (wx - .026), sill - .01, yt, z - .022, z + .022)
            m.box("door_sill", "paint", s * (wx - .05), s * (wx - .0), sill - .05, sill + .006, zd0 - .02, zd1 + .02)
            if amb:
                m.box("door_header", "paint", s * (wx - .034), s * wx, yt, H - .10, zd0 - .001, zd1 + .06)
        else:                                                   # open tub with a scooped entrance
            zs = [zw + .10, zw - .02, zd1, zd1 - .10, zd1 - .24, zd0 + .16, zd0, ztub]
            ys = [belt, belt, belt - .05, step + .10, step, step, belt - .14, belt - .14 if not big else belt - .14]
            Y = lambda z: float(np.interp(-z, [-q for q in zs], ys))
            us = sorted({0, 1, *[(zs[0] - z) / (zs[0] - ztub) for z in zs[1:-1]], *[(zs[0] - (zb + (Ra - .0001) * math.cos(k))) / (zs[0] - ztub) for k in np.linspace(0, math.pi, 11) if ztub < zb + Ra * math.cos(k) < zs[0]]})
            m.sheet("tub_side", "paint", lambda u, v: (s * wx, lerp(archb(lerp(zs[0], ztub, u)), Y(lerp(zs[0], ztub, u)), v), lerp(zs[0], ztub, u)), us, (0, .5, 1), .022, ref=(0, .8, zb))
            q = [(s * (wx - .010), Y(z) + .002, z) for z in np.linspace(zs[0], ztub, 26)]
            m.tube("tub_beading", "paint", q, .014, 5)
            m.tube("grab_handle", "paint", [(s * (wx - .004), belt - .22, zd0 - .10), (s * (wx + .035), belt - .22, zd0 - .10), (s * (wx + .035), belt - .22, zd0 - .28), (s * (wx - .004), belt - .22, zd0 - .28)], .009, 5)
            if mil and not big and s == dr:                     # pioneer tools on the driver's side
                m.beam("shovel_handle", "wood", (s * (wx + .025), sill + .16, zd1 + .02), (s * (wx + .025), sill + .16, zd0 - .1), .026, .026)
                m.box("shovel_blade", "steel", s * (wx + .012), s * (wx + .026), sill + .08, sill + .24, zd1 + .0, zd1 + .20)
                for z in (zd1 - .15, zd0 + .10):
                    m.box("tool_clip", "black", s * (wx - .002), s * (wx + .042), sill + .14, sill + .18, z - .012, z + .012)
    # screen frame, scuttle and dash
    rk = .06 if not lr else .05
    ys0, ys1 = belt - .01, belt + c["wind"]
    m.sheet("scuttle", "paint", lambda u, v: (v * (hw - .012), belt - .02 * 0 - .012 * abs(v) ** 6, lerp(zw + .12, zw - .10, u)), (0, 1), (-1, -.8, 0, .8, 1), .02, ref=(0, 0, zw))
    m.box("bulkhead", "paint", -hw + .030, hw - .030, sill, belt - .02, zw + .082, zw + .10)
    P = lambda u, v, d=0.: (u * (hw - .04), lerp(ys0, ys1, v), zw - .01 - rk * v + d)
    bxx, by = .045 / hw, .05 / c["wind"]
    hs = [(-1 + bxx, -.022, by, 1 - by), (.022, 1 - bxx, by, 1 - by)]
    m.sheet("windscreen_frame", "paint", P, (-1, 0, 1), (0, 1), .028, hs, ref=(0, 1, zw - 4))
    m.group("window")
    for a, b, v0, v1 in hs:
        m.sheet("windscreen_glass", "glass", lambda u, v: P(u, v, -.011), (a - .008, b + .008), (v0 - .01, v1 + .01), .006, ref=(0, 1, zw - 4))
    m.into()
    for s in (1, -1):
        m.box("screen_hinge", "black", s * (hw - .10), s * (hw - .04), belt - .012, belt + .035, zw - .004, zw + .024)
        u = s * .42
        wiper(m, np.array(P(u, 1 - by * .6, .006)), np.array(P(u + s * .10, .28, .010)))
        mirror(m, s, (s * (hw - .045), belt + .16, zw - .02), .12, .06, .055, "black") if s == dr or not mil else None
    zdash = zw - .10
    m.box("dash_panel", "paint", -hw + .036, hw - .036, belt - .20, belt - .015, zdash - .02, zdash)
    m.box("instrument_panel", "black", -.17, .17, belt - .17, belt - .04, zdash - .028, zdash - .018)
    m.decal(("dial", "row"), (0, belt - .105, zdash - .032), .30, .09, "z-", .004)
    for k in range(4):
        m.lathe("dash_switch", "chrome", [(.009, 0), (.009, .012)], (.22 + .045 * k, belt - .11, zdash - .02), (0, 0, -1), 6)
    if amb:
        # closed ambulance cab and body
        yt = H - .16
        xr = hw - .02
        m.box("cab_front_header", "paint", -hw + .012, hw - .012, ys1 - .012, H - .08, zw - .10, zw - .06)
        for s in (1, -1):
            m.beam("cab_front_post", "paint", (s * (hw - .035), belt - .01, zw - .02), (s * (hw - .035), H - .10, zw - .085), .05, .05)
            m.sheet("cab_front_quarter", "paint", lambda u, v: (s * (wx - .0), lerp(belt - .002, H - .10, v), lerp(zw - .0 - .075 * v, zd1 - .001, u)), (0, 1), (0, 1), .024, ref=(0, 1, zw - .3))
        zb1 = zd0 - .012
        boxbody(m, zb1, z0 + .04, sill + .02, hw - .008, H, windows=[], front_open=(.42, H - .32))
        m.sheet("cab_roof", "paint", lambda u, v: (v * (hw - .014), H - .10 + .10 * (1 - abs(v) ** 4) * (1 - .3 * max(0, 1 - u * 4) ** 2), lerp(zw - .052, zb1 + .02, u)), (0, .12, .5, 1), np.linspace(-1, 1, 11), .028, ref=(0, 0, zw - .5), inner="trim")
        yb = sill + .02
        m.box("ambulance_floor", "floor", -hw + .04, hw - .04, fl - .0, fl + .02, zb + Ra * .72, zb1 + .002)
        m.box("ambulance_floor", "floor", -hw + .42, hw - .42, fl - .0, fl + .02, z0 + .05, zb + Ra * .72)
        for s in (1, -1):
            wheelhouse(m, s, zb, R, Ra, hw - .42, hw - .045, "steel")
            m.box("rear_side_floor", "floor", s * (hw - .43), s * (hw - .04), fl, fl + .0195, z0 + .05, zb - Ra * .72)
            m.box("wheel_side_mask", "black", s * (hw - .06), s * (hw - .045), sill, fl + .01, zb + Ra * .7, zb + Ra * .95) if False else None
            m.decal(("redcross",), (s * (hw + .004), belt + .22, (zb1 + z0) / 2), .46, .46, "x+" if s > 0 else "x-", .006)
            for y in (fl + .42, fl + .98):
                m.cbox("stretcher", "canvas", s * (hw - .60), s * (hw - .08), y, y + .06, z0 + .12, z0 + 1.98, .02)
                for e in (.61, .07):
                    m.tube("stretcher_pole", "wood", [(s * (hw - e), y + .02, z0 + .06), (s * (hw - e), y + .02, z0 + 2.06)], .016, 6)
                for z in (z0 + .30, z0 + 1.76):
                    m.box("stretcher_bracket", "steel", s * (hw - .62), s * (hw - .03), y - .03, y - .003, z - .018, z + .018)
            for z in (z0 + .30, z0 + 1.76):
                m.box("stretcher_post", "steel", s * (hw - .645), s * (hw - .61), fl + .01, fl + 1.24, z - .014, z + .014)
            seatpos(m, s * (hw - .34), fl + .50, z0 + 1.05, False, hw, H - .30, z0 - .8)
        m.box("rear_step", "steel", -.50, .50, yfr - .16, yfr - .13, z0 - .20, z0 + .06)
        m.layout["crates"].append(dict(pos=[0, round(fl + .3, 3), round(z0 + .5, 3)], part="medical"))
        for s in (1, -1):
            m.decal(("redcross",), (s * .42, yb + .52, z0 + .022), .26, .26, "z-", .004)
    else:
        for s in (1, -1):                                       # inner wheel boxes double as benches
            yb = max(R + Ra + .02, belt - .46 if not big else fl + .36)
            za, zc = zb + Ra + .02, ztub + .018
            xi = hw - (.34 if not big else .46)
            m.box("wheel_box_top", "paint", s * xi, s * (hw - .03), yb - .02, yb, zc, za)
            m.box("wheel_box_side", "paint", s * xi, s * (xi + .018), fl - .0245, yb - .019, zc, za)
            m.box("wheel_box_front", "paint", s * xi, s * (hw - .031), fl - .023, yb - .019, za - .018, za - .0015)
            if big:
                for k in range(3):
                    m.box("bench_slat", "wood", s * (xi + .02 + k * .125), s * (xi + .125 + k * .125), yb + .0, yb + .03, zc + .05, za - .03)
                for z in (lerp(zc, za, .27), lerp(zc, za, .75)):
                    seatpos(m, s * (hw - .24), yb + .04, z, False, hw, H - .02)
        m.box("bed_floor", "floor" if not lr else "alu", -hw + .33 if not big else -hw + .45, hw - .33 if not big else hw - .45, fl - .0195, fl + .0005, ztub + .01, zb + Ra * .9 + .01)
        ytail = belt - .14 if not lr else belt - .08
        if lr:                                                  # Series I tub sides
            for s in (1, -1):
                ys_ = lambda z: archb(z)
                us = sorted({0, 1, *[(zd0 - (zb + (Ra - .0001) * math.cos(k))) / (zd0 - ztub) for k in np.linspace(0, math.pi, 11) if ztub < zb + Ra * math.cos(k) < zd0]})
                m.sheet("tub_side", "paint", lambda u, v: (s * wx, lerp(ys_(lerp(zd0, ztub, u)), belt - .02, v), lerp(zd0, ztub, u)), us, (0, .5, 1), .02, ref=(0, .8, zb))
                m.tube("tub_capping", "alu", [(s * (wx - .012), belt - .018, zd0), (s * (wx - .012), belt - .018, ztub)], .014, 5)
            ytail = belt - .03
            m.box("seat_box", "alu", -hw + .036, hw - .036, fl - .01, fl + .30, zd0 - .02, zd0 + .40)
        m.box("tailgate", "paint", -hw + .035, hw - .035, fl - .03, ytail, ztub - .004, ztub + .022)
        for s in (1, -1):
            m.tube("tail_chain", "steel", [(s * (hw - .03), ytail - .03, ztub + .10), (s * (hw - .05), ytail - .06, ztub - .012), (s * (hw - .12), ytail - .04, ztub - .010)], .006, 4)
            m.tube("tailgate_hinge", "black", [(s * .45, fl - .03, ztub - .006), (s * .55, fl - .03, ztub - .006)], .012, 6)
            m.box("rear_corner", "paint", s * (hw - .05), s * (hw - .008), sill - .02, belt - .14 if not lr else belt - .02, ztub - .002, ztub + .03)
        if c.get("tilt"):
            if lr:
                tilt(m, hw - .02, belt - .01, H, ztub + .0, zw - .10, 4)
                m.sheet("cab_side_screen", "canvas", lambda u, v: (0, 0, 0), (0, 1), (0, 1)) if False else None
            else:
                tilt(m, hw - .012, belt - .12, H, ztub + .02, zd0 - .02, 4)
                tilt(m, hw - .035, belt + .10, H - .02, zd0 - .015, zw - .08, 2) if False else None
                m.sheet("cab_hood", "canvas", lambda u, v: (v * (hw - .05), lerp(belt + c["wind"] - .01, H - .03, u ** .6) - .06 * abs(v) ** 6, lerp(zw - .05, zd0 + .0, u)), (0, .3, .65, 1), np.linspace(-1, 1, 9), .012, ref=(0, 0, zw - .5))
        elif not lr:                                            # folded hood behind the rear seat
            m.tube("folded_hood", "canvas", [(-hw + .10, belt - .06, ztub + .05), (0, belt - .05, ztub + .05), (hw - .10, belt - .06, ztub + .05)], .055, 8)
            for s in (1, -1):
                m.tube("hood_bow", "paint", [(s * (hw - .035), belt - .30, zb + .1), (s * (hw - .06), belt - .05, ztub + .05)], .012, 5)
        else:
            for s in (1, -1):                                   # hood sticks left up
                m.tube("hood_stick", "alu", [(s * (hw - .035), belt - .05, ztub + .06), (s * (hw - .035), H - .10, ztub + .10), (s * (hw - .12), H, ztub + .10)], .012, 5)
                m.tube("hood_stick", "alu", [(s * (hw - .035), belt - .05, zd0 - .02), (s * (hw - .035), H - .10, zd0 - .02), (s * (hw - .12), H, zd0 - .02)], .012, 5)
                m.tube("hood_rail", "alu", [(s * (hw - .12), H, ztub + .10), (s * (hw - .12), H, zd0 - .02), (s * (hw - .06), ys1 - .01, zw - .06)], .010, 5)
            for z in (ztub + .10, zd0 - .02):
                m.tube("hood_cross", "alu", [(-hw + .12, H, z), (hw - .12, H, z)], .012, 5)
    # ---- controls and seats
    x_d = dr * hw * .48
    sy = fl + (.36 if not big else .32)
    zs = zdash - .36
    steering_wheel(m, x_d, sy + .28, zdash - .17, 40, .20, .52, 3)
    pedals(m, x_d, fl, zw + .02)
    gear_lever(m, 0, fl, zdash - .20, .42)
    m.tube("transfer_lever", "steel", [(.09, fl - .01, zdash - .28), (.09, fl + .26, zdash - .34)], .008, 5)
    m.lathe("transfer_knob", "red" if lr else "black", [(.01, -.018), (.018, 0), (.01, .018)], (.09, fl + .27, zdash - .34), (0, 1, 0), 8)
    base = fl if not lr else fl + .29
    for s in (1, -1):
        a = hw * .48
        seat(m, s * (a - .22), s * (a + .22), sy, zs, .42, .44, base=base, t=.09)
    if lr:
        seat(m, -.13, .13, sy, zs, .42, .44, base=base, t=.09)
    seatpos(m, x_d, sy, zs - .2, True, hw, H + (0 if c.get("tilt") or amb else .5))
    m.layout["seats"].insert(0, m.layout["seats"].pop())
    m.layout["seats"].insert(1, None)
    seatpos(m, -x_d, sy, zs - .2, False, hw, H + (0 if c.get("tilt") or amb else .5))
    m.layout["seats"][1] = m.layout["seats"].pop()
    if big:                                                     # eye level below the header rail of the low windscreen
        for q in m.layout["seats"][:2]:
            q["scale"] = .66
    if not big and not lr:                                      # rear bench of the jeep
        m.cbox("rear_seat", "seat", -.40, .40, fl + .26, fl + .36, zb - .32, zb + .10, .03)
        m.prism("rear_seat_back", "seat", [(zb - .26, fl + .33), (zb - .33, fl + .33), (zb - .40, fl + .72), (zb - .34, fl + .73)], "x", -.40, .40)
        for x in (-.36, .36):
            m.tube("rear_seat_frame", "paint", [(x, fl - .01, zb + .05), (x, fl + .27, zb + .05), (x, fl + .27, zb - .30), (x, fl - .01, zb - .30)], .012, 5)
        for x in (-.24, .24):
            seatpos(m, x, fl + .37, zb - .10, False, hw, H + .5)
    if lr:
        for s in (1, -1):
            seatpos(m, s * (hw - .20), max(R + Ra + .02, belt - .46) + .01, zb - .05, False, hw, H + (0 if c.get("tilt") else .5))
        m.layout["barrels"].append(dict(pos=[0, round(fl + .3, 3), round(ztub + .30, 3)], part="jerrycan"))
    if not amb:
        m.layout["crates"].append(dict(pos=[0, round(fl + .25, 3), round(ztub + (.30 if not lr else .62), 3)], part="utility" if big or lr else "boot"))
        # spare wheel and petrol can on the tail
        if not big:
            sx = -.22 if not lr else 0
            if lr:
                wheel_static(m, (0, belt + .05, zr - .52), wd["d"], wd["w"], (0, 1, 0))
                m.lathe("spare_clamp", "black", [(.04, -.12), (.04, .05)], (0, belt + .05, zr - .52), (0, 1, 0), 8)
            else:
                wheel_static(m, (sx, fl + .26, ztub - .11), wd["d"], wd["w"], (0, 0, -1))
                m.lathe("spare_carrier", "black", [(.10, -.12), (.10, .0)], (sx, fl + .26, ztub - .11), (0, 0, -1), 10)
                m.cbox("jerrycan", "paint", .28, .62, fl + .02, fl + .46, ztub - .19, ztub - .03, .025)
                m.box("jerrycan_rack", "black", .27, .63, fl - .01, fl + .025, ztub - .20, ztub + .0)
                m.box("jerrycan_strap", "black", .275, .625, fl + .26, fl + .30, ztub - .195, ztub + .0)
                m.tube("jerrycan_handle", "paint", [(.34, fl + .45, ztub - .11), (.34, fl + .49, ztub - .11), (.56, fl + .49, ztub - .11), (.56, fl + .45, ztub - .11)], .009, 5)
        else:
            s = dr
            wheel_static(m, (s * (hw + .06), fl + .28, zd0 + .22), wd["d"] * .96, wd["w"], (s, 0, 0))
            m.lathe("spare_carrier", "black", [(.08, -.16), (.08, .0)], (s * (hw + .06), fl + .28, zd0 + .22), (s, 0, 0), 10)
    for s in (1, -1):
        y = yfr + .02 if not amb else sill + .10
        xx = s * (hw - .16)
        z = (ztub if not amb else z0 + .04) - .008
        if lr:
            y = fl + .16
        m.box("tail_lamp_bracket", "black", xx - .05, xx + .05, y - .14, y + .06, z - .002, z + .035)
        tail_lamp(m, s, (xx, y, z - .008), .032)
    reg = registration(id_, mil)
    zt = (ztub if not amb else z0 + .04)
    px = 0 if not (mil and not big) else .46
    plate(m, reg, (px * 0 + (0 if big or lr else .0), (yfr - .04) if not lr else fl + .14, zt - (.022 if not mil else .0275)), "z-", .42 if not mil else .36, .10)
    if not lr:
        m.box("rear_cross_beam", "black", -X - .06, X + .06, yfr - .12, yfr - .0, zt - .008, zt + .06)
    plate(m, reg, (0, yfr - .085, zbp + .024), "z+", .42 if not mil else .36, .10)
    tow_hitch(m, max(.50, yfr - .10) - (.0 if lr else .06), zt - .035 + (.0 if not lr else .02), ring=True)
    m.box("tow_beam", "black", -.20, .20, yfr - .14, yfr - .03, zt - .012, zt + .05)
    B = []
    for k in range(4):
        z = lerp(z0 + .4, zfront - .45, k / 3)
        t = belt if z > zw - .2 or not (amb or c.get("tilt")) else H
        for s in (1, -1):
            B.append([round(s * hw / 2, 3), round((yfr - .1 + t) / 2, 3), round(z, 3), round(hw, 3), round(t - yfr + .1, 3)])
    m.layout.update(kind="car" if not big else "truck", wheel=c["wheel"], wheels=[dict(pos=[round(s * trk / 2, 4), round(R, 4), round(z, 4)], steer=z > 0, mirror=s < 0) for z in (zf, zb) for s in (1, -1)],
                    engine=[0, round(yfr + .2, 3), round(ze, 3)], body=B)
    if amb:
        m.layout["closed"] = [0, round(belt + .12, 3), round(zs - .1, 3)]
    return m.save()
