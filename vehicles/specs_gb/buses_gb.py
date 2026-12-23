"""Buses and coaches: half-cab double and single deckers, bonneted coaches, wartime utility bodies. Dimensions in metres."""
import math
import numpy as np
from geo import Model, lerp, spline
from kit import *
from cars_gb import wheelhouse, seatpos
import wheels_gb

W = {}


def bus(id_, **k):
    W[id_] = k


RED, CREAM = "#a3201c", "#e4dcc0"
bus("gb_aec_regent", decks=2, wb=4.98, L=7.92, Wd=2.29, H=4.34, paint=RED, band="#e4dcc0", roof="#8d8f8c", r=.24, bays=5, rad=(.80, 1.62, .33, "chrome"), blind="11 HAMMERSMITH", name="LONDON TRANSPORT", gold="#d9b64a")
bus("gb_aec_regent_rt", decks=2, wb=4.98, L=7.95, Wd=2.29, H=4.38, paint=RED, band="#e4dcc0", roof=RED, r=.34, bays=4, rad=(.70, 1.42, .30, "paint"), blind="24 PIMLICO", name="LONDON TRANSPORT", gold="#d9b64a", low=True, thin=True)
bus("gb_leyland_titan", decks=2, wb=4.95, L=7.92, Wd=2.29, H=4.32, paint="#1f4a33", band="#e4dcc0", roof="#e4dcc0", r=.20, bays=5, rad=(.82, 1.66, .34, "chrome"), blind="6 CITY CENTRE", name="CORPORATION", gold="#d9b64a", deep=True)
bus("gb_bristol_k", decks=2, wb=4.97, L=7.92, Wd=2.29, H=4.30, paint="#2f5a37", band="#cfc7ab", roof="#5b5f58", r=.07, bays=5, rad=(.80, 1.70, .33, "paint"), blind="1 BRISTOL", utility=True)
bus("gb_daimler_cwa6", decks=2, wb=4.96, L=7.92, Wd=2.29, H=4.36, paint="#6b5b4a", band="#5a4c3d", roof="#5a4c3d", r=.06, bays=5, rad=(.78, 1.64, .33, "chrome"), blind="RELIEF", utility=True)
bus("gb_aec_regal", decks=1, wb=5.33, L=8.38, Wd=2.29, H=3.02, paint="#2f6b46", band="#e4dcc0", roof="#8d8f8c", r=.26, bays=6, rad=(.80, 1.62, .33, "chrome"), blind="GREEN LINE", name="GREEN LINE", gold="#d9b64a")
bus("gb_leyland_tiger", decks=1, wb=5.33, L=8.38, Wd=2.29, H=3.05, paint="#7d2230", band="#e4dcc0", roof="#e4dcc0", r=.24, bays=6, rad=(.82, 1.66, .34, "chrome"), blind="EXCURSION", name="MOTOR SERVICES", gold="#d9b64a", deep=True)
bus("gb_aec_regal_sydney", decks=1, wb=5.33, L=8.38, Wd=2.44, H=3.00, paint="#2c5a3c", band="#dcd3ae", roof="#dcd3ae", r=.16, bays=6, rad=(.80, 1.62, .33, "chrome"), blind="BONDI BEACH", name="GOVERNMENT BUS", gold="#d9b64a", deep=True)
bus("gb_bedford_ob", decks=1, wb=4.42, L=7.32, Wd=2.24, H=2.75, paint="#e0d6b4", band="#2f6b46", roof="#e0d6b4", r=.36, bays=6, bonnet=True, blind="PRIVATE", name="COACHWAYS", gold="#d9b64a", coach=True)
bus("gb_bedford_owb", decks=1, wb=4.42, L=7.25, Wd=2.24, H=2.72, paint="#6b5b4a", band="#5a4c3d", roof="#5a4c3d", r=.08, bays=6, bonnet=True, blind="WORKMEN", utility=True)


class Path:
    """Plan outline of a wall: points (x, z) with rounded corners."""

    def __init__(self, pts, r=0., n=5, fine=()):
        q = [np.array(pts[0], float)]
        for a, b, c in zip(pts[:-2], pts[1:-1], pts[2:]):
            a, b, c = (np.array(p, float) for p in (a, b, c))
            d1, d2 = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
            o = b + (d1 + d2) * r
            t = np.linspace(0, math.pi / 2, n)
            q += [o - d2 * r * math.cos(k) - d1 * r * math.sin(k) for k in t]
        q.append(np.array(pts[-1], float))
        self.q = np.array(q)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.q, axis=0), axis=1))]
        self.d, self.L = d, d[-1]
        us = []
        for a, b in zip(d[:-1], d[1:]):
            k = max(1, int((b - a) / 1.4))
            us += [lerp(a, b, i / k) for i in range(k)]
            za, zb = np.interp([a, b], d, self.q[:, 1])
            if abs(zb - za) > .3:                              # extra divisions where a wheel arch is cut out
                us += [a + (z - za) / (zb - za) * (b - a) for z in fine if min(za, zb) + .01 < z < max(za, zb) - .01]
        self.us = np.unique(np.round(us + [d[-1]], 4)) / self.L
        self.us[-1] = 1.
        self.dense = np.linspace(0, 1, 4000)
        self.dp = np.array([self(u) for u in self.dense])

    def __call__(self, u):
        s = u * self.L
        return np.array([np.interp(s, self.d, self.q[:, 0]), np.interp(s, self.d, self.q[:, 1])])

    def u(self, x, z):
        return float(self.dense[np.hypot(self.dp[:, 0] - x, self.dp[:, 1] - z).argmin()])


def wall(m, name, mat, P, y0, y1, win=(), lin="cream", ref=None, t=.035, tum=0., off=0., lo=None, nv=3, glass=True):
    """Vertical wall along a plan path; win: ((x, z), (x, z), y0, y1)."""
    ref = ref if ref is not None else (0, (y0 + y1) / 2, float(P.q[:, 1].mean()))

    hx = max(abs(P.q[:, 0]))

    def F(u, v):
        x, z = P(u)
        a = lo(x, z) if lo else y0
        y = lerp(a, y1, v)
        k = tum * max(0., (y - y0)) / (y1 - y0)
        return x * (1 - k / hx), y, z
    hs = []
    for a, b, ya, yb in win:
        u0, u1 = sorted((P.u(*a), P.u(*b)))
        hs.append((u0, u1, (ya - y0) / (y1 - y0), (yb - y0) / (y1 - y0)))
    m.sheet(name, mat, F, P.us, np.linspace(0, 1, nv), t, hs, ref, inner=lin)
    if glass:
        keep = m.cur
        m.group("window")
        c = np.array(ref, float)
        for u0, u1, v0, v1 in hs:
            def G(u, v):
                p = np.array(F(u, v)); d = c - p; d[1] = 0
                return p + d / np.linalg.norm(d) * .0175
            m.sheet("window_glass", "glass", G, sorted({u0 - .004 / P.L, u1 + .004 / P.L, *[q for q in P.us if u0 < q < u1]}), (v0 - .004, v1 + .004), .006, ref=ref)
        m.cur = keep
    return F


def band(m, name, mat, P, y0, y1, d=.010, lo=None, tum=0.):
    c = P.q.mean(0)

    def F(u, v):
        x, z = P(u)
        a, b = P(max(0, u - 1e-3)), P(min(1, u + 1e-3))
        n = np.array([(b - a)[1], -(b - a)[0]]); n /= np.linalg.norm(n)
        if n @ (np.array([x, z]) - c) < 0:
            n = -n
        k = tum
        return x * (1 - k / abs(P.q[:, 0]).max()) + n[0] * d, lerp(y0, y1, v), z + n[1] * d
    m.sheet(name, mat, F, P.us, (0, 1), .018, ref=(c[0], (y0 + y1) / 2, c[1]))


def dome(m, name, mat, z0, z1, hw, r, y, rise, lin="cream", e=6., c_flat=False):
    def hx(z):
        d = min(z1 - z, z - z0)
        return hw - r + math.sqrt(max(0, r * r - (r - d) ** 2)) if d < r else hw
    us = sorted({0., 1., *[lerp(0, r / (z1 - z0), 1 - math.cos(k)) for k in np.linspace(0, math.pi / 2, 5)], *[1 - lerp(0, r / (z1 - z0), 1 - math.cos(k)) for k in np.linspace(0, math.pi / 2, 5)], .25, .5, .75})

    def F(u, v):
        z = lerp(z1, z0, u)
        k = abs(2 * u - 1) ** (z1 - z0) * 1.0
        k = min(1., (min(u, 1 - u) * (z1 - z0)) / max(.45 if not c_flat else .22, r * 1.6))
        f = math.sqrt(max(0, 1 - (1 - k) ** 2.6))
        return hx(z) * v, y + rise * f * (1 - abs(v) ** e * 1.) ** .75, z
    vs = [-1, -.97, -.9, -.78, -.55, 0, .55, .78, .9, .97, 1]
    m.sheet(name, mat, F, us, vs, .03, ref=(0, y - 1, (z0 + z1) / 2), inner=lin)
    return F


def flatdoor(m, key, x, zf, zr, y0, y1, ywin, hinge="front", mat="paint", s=1):
    """Flat hinged door in the plane x with a glazed upper half."""
    zh = zf if hinge == "front" else zr
    nm = f"$door_{key}"
    m.group(nm, (x, y0, zh))
    a, b = zf - .006, zr + .006
    m.sheet("door_panel", mat, lambda u, v: (x, lerp(y0 + .006, y1 - .006, v), lerp(a, b, u)), (0, 1), (0, 1), .03, [(.09 / (a - b), 1 - .09 / (a - b), (ywin - y0) / (y1 - y0), 1 - .09 / (y1 - y0))], ref=(x - s, 1, (zf + zr) / 2), inner="cream")
    m.group(f"$window_door_{key}")
    m.box("door_glass", "glass", x - s * .018, x - s * .012, ywin - .01, y1 - .08, b + .08, a - .08)
    m.group(nm)
    zl = zr + .09 if hinge == "front" else zf - .09
    m.tube("door_handle", "chrome", [(x - s * .004, ywin - .10, zl), (x + s * .035, ywin - .10, zl), (x + s * .035, ywin - .10, zl + (.10 if hinge == "front" else -.10))], .009, 6)
    for y in (y0 + .15, y1 - .15):
        m.lathe("door_hinge", mat, [(.012, -.035), (.012, .035)], (x + s * .003, y, zh), (0, 1, 0), 6)
    m.into()
    for z, d in ((zf, 1), (zr, -1)):
        m.box("door_post", mat, x - s * .06, x - s * .034, y0, y1, z - .025, z + .025)
    m.layout.setdefault("doors", []).append(dict(obj=nm, hinge=[round(x, 4), round(y0, 4), round(zh, 4)], sign=int(s if hinge == "front" else -s)))


def bench(m, s, x0, x1, y, z, h=.42, back=.50, legs=True):
    """Moquette double seat with a chrome grab rail."""
    m.cbox("bus_seat", "seat", s * x0, s * x1, y + h - .10, y + h, z - .21, z + .21, .03)
    m.prism("bus_seat_back", "seat", [(z - .19, y + h - .06), (z - .26, y + h - .06), (z - .33, y + h + back), (z - .28, y + h + back + .01)], "x", s * x0, s * x1)
    m.tube("bus_seat_rail", "chrome", [(s * (x0 + .02), y + h + back - .08, z - .30), (s * (x0 + .02), y + h + back + .04, z - .33), (s * (x1 - .02), y + h + back + .04, z - .33), (s * (x1 - .02), y + h + back - .08, z - .30)], .011, 5)
    if legs:
        m.box("bus_seat_leg", "steel", s * (x0 + .03), s * (x0 + .06), y, y + h - .08, z - .16, z + .14)
        m.box("bus_seat_foot", "steel", s * (x1 - .06), s * (x1 - .03), y, y + h - .08, z - .16, z + .14)


def build(id_):
    c = W[id_]
    util = c.get("utility")
    m = Model(id_, c["paint"], c["band"], dirt=.35 if util else .18, mats=dict(trim=c["roof"], orange=c["roof"], seat="#5b3a2c" if not util else "#7a5a38", cream="#d8cfae"))
    L, Wd, H, wb, r = c["L"], c["Wd"], c["H"], c["wb"], c["r"]
    hw = Wd / 2
    R = wheels_gb.W["gb_wheel_bus"]["d"] / 2 if not c.get("bonnet") else wheels_gb.W["gb_wheel_truck20_civ"]["d"] / 2
    wf, wr = ("gb_wheel_bus", "gb_wheel_bus_dual") if not c.get("bonnet") else ("gb_wheel_truck20_civ", "gb_wheel_truck20_civ_dual")
    zf, zb = wb / 2, -wb / 2
    bon = c.get("bonnet")
    zfront = zf + (.62 if not bon else .78)
    z0 = zfront - L
    trk = Wd - .34
    dd = c["decks"] == 2
    zc = zfront - (1.52 if not bon else 1.12)                  # front bulkhead of the saloon
    yfl = .86
    ysk = .40 if not bon else .46
    ywa = yfl + .72                                            # waist of the lower deck
    ylt = ywa + (.78 if not c.get("coach") else .70)          # window tops
    yce = 2.62 if dd else H - .34                             # lower deck ceiling
    mx = "paint"
    m.layout.update(seats=[], crates=[], barrels=[])
    # ---- running gear
    yfr = .72
    chassis(m, z0 + .25, zfront - .22, yfr - .09, .42, .17, .06, 7)
    axle(m, zf, R, trk - .16, r=.045)
    axle(m, zb, R, trk - .16, live=True, r=.05)
    for s in (1, -1):
        leaf(m, s * .42, R + .11, zf, .58, .05, 6, .07)
        leaf(m, s * .42, R + .11, zb, .66, .05, 7, .07)
        for z in (zf, zb):
            m.box("axle_seat", "black", s * .42 - .05, s * .42 + .05, R + .02, R + .13, z - .06, z + .06)
    ze = zfront - (.78 if not bon else .66)
    m.cbox("engine_block", "cast", -.20, .20, yfr - .16, 1.20 if not bon else 1.05, ze - .44, ze + .44, .04)
    m.cbox("sump", "cast", -.17, .17, yfr - .34, yfr - .13, ze - .38, ze + .38, .04)
    m.cbox("gearbox", "cast", -.18, .18, yfr - .26, yfr + .06, ze - .98, ze - .42, .04)
    m.tube("propeller_shaft", "steel", [(0, yfr - .14, ze - .95), (0, R + .02, zb + .16)], .042, 8)
    m.tube("track_rod", "steel", [(-trk / 2 + .18, R - .06, zf - .16), (trk / 2 - .18, R - .06, zf - .16)], .016, 6)
    for s in (1, -1):
        m.beam("steering_arm", "steel", (s * (trk / 2 - .18), R - .06, zf - .17), (s * (trk / 2 - .14), R, zf), .03, .03)
    exhaust(m, -RH * .60, yfr - .24, ze - .2, z0 + 1.2, .036, True, tail=(-RH * .72, yfr - .26, z0 + .30))
    m.cbox("fuel_tank", "black", RH * .52, RH * (hw - .10), yfr - .32, yfr - .02, zc - 1.35, zc - .55, .05)
    for z in (zc - 1.2, zc - .7):
        m.box("tank_hanger", "black", RH * .435, RH * (hw - .14), yfr - .05, yfr - .012, z - .025, z + .025)
    for z in (zc - .9, zc - .65):
        m.box("battery_hanger", "black", -RH * .435, -RH * (hw - .14), yfr - .05, yfr - .012, z - .02, z + .02)
    m.cbox("battery_box", "black", -RH * .52, -RH * (hw - .12), yfr - .26, yfr - .02, zc - 1.0, zc - .55, .03)
    for s in (1, -1):
        for z in np.linspace(z0 + .5, zc - .2, 5):
            m.box("body_outrigger", "black", s * .38, s * (hw - .03), yfl - .14, yfl - .04, z - .03, z + .03)
            m.box("body_bearer", "black", s * .38, s * .46, yfr - .02, yfl - .04, z - .05, z + .05)

    # ---- lower saloon
    Ra = R + .13
    ch = Ra
    arch = lambda x, z: max(ysk, R + math.sqrt(max(0, Ra * Ra - (z - zb) ** 2))) if abs(z - zb) < Ra and abs(x) > hw - .02 else ysk
    fine = [zb + (Ra - .0001) * math.cos(k) for k in np.linspace(0, math.pi, 13)]
    plat = dd                                                    # open rear platform
    zpl = z0 + 1.18 if plat else z0
    zdoor = None if plat else ((zc - .10, zc - .84) if not bon else (zc - .12, zc - .86))
    bays = c["bays"]
    tum = .03
    zs0 = zc if not zdoor else zdoor[1]
    corners = lambda a, b: [((hw, lerp(a, b, k / bays) - .045), (hw, lerp(a, b, (k + 1) / bays) + .045)) for k in range(bays)]
    wh = [(ywa, ylt)]
    left = Path([(hw, zs0), (hw, zpl)]) if plat else None
    nb = bays
    if plat:
        PL = Path([(hw, zc), (hw, zpl)], fine=fine)
        PR = Path([(-hw, zc), (-hw, z0), (hw - .10, z0)], r, fine=fine)
        lw = [((hw, lerp(zc, zpl, k / nb) - .05), (hw, lerp(zc, zpl, (k + 1) / nb) + .05), ywa + .02, ylt) for k in range(nb)]
        rw = [((-hw, a[1]), (-hw, b[1]), y0_, y1_) for (a, b, y0_, y1_) in lw] + [((-.62, z0), (.62, z0), ywa + .10, ylt)]
        walls = [(PL, lw), (PR, rw)]
    else:
        PR = Path([(-hw, zc), (-hw, z0), (hw, z0), (hw, zdoor[1])], r, fine=fine)
        zz0 = z0 + r + .10
        rw = [((-hw, lerp(zc, zz0, k / nb) - .05), (-hw, lerp(zc, zz0, (k + 1) / nb) + .05), ywa + .02, ylt) for k in range(nb)]
        n2 = nb - 1
        rw += [((hw, lerp(zdoor[1], zz0, k / n2) - .05), (hw, lerp(zdoor[1], zz0, (k + 1) / n2) + .05), ywa + .02, ylt) for k in range(n2)]
        rw += [((-.72, z0), (-.04, z0), ywa + .10, ylt - .02), ((.04, z0), (.72, z0), ywa + .10, ylt - .02)]
        walls = [(PR, rw)]
    zmid = (zc + z0) / 2
    for P, w in walls:
        wall(m, "lower_panel", mx, P, ysk, ywa, lin="cream", ref=(0, 1, zmid), lo=arch, nv=4)
        wall(m, "window_panel", mx, P, ywa, yce, w, ref=(0, 1.9, zmid), tum=tum, nv=2)
        band(m, "waist_band", "paint2", P, ywa - .10, ywa - .02)
        if c.get("deep"):
            band(m, "cream_band", "paint2", P, ylt + .05, ylt + .17, tum=tum * .8)
        band(m, "waist_rail", "paint2" if not util else mx, P, ywa - .012, ywa + .012, .0187)
        us = P.us
        m.tube("skirt_rail", mx, [(*[P(u)[0]], arch(P(u)[0], P(u)[1]) + .002, P(u)[1]) for u in us], .012, 5) if False else None
        for a, b, ya, yb in w:                                      # opening top lights
            if util and hash((round(a[1], 2))) % 2:
                continue
            (x0, za), (x1, zb_) = a, b
            if abs(x0) > hw - .01:
                q = math.copysign(hw - tum * .7 + .004, x0)
                m.box("window_top_light", "chrome" if not util else mx, q - math.copysign(.012, x0), q + math.copysign(.004, x0), yb - .24, yb - .22, min(za, zb_), max(za, zb_))
    for s in (1, -1):
        wheelhouse(m, s, zb, R, Ra + .002, hw - .62, hw - .034, "steel")
        for z in np.linspace(zc - .1, zpl + .2, 3):
            pass
    # floor, with wells for the wheel arches
    h_ = math.sqrt(max(0, Ra * Ra - (yfl - .02 - R) ** 2)) if yfl - .02 - R < Ra else 0
    zfl0 = zpl if plat else z0 + .03
    m.box("saloon_floor", "wood", -hw + .63, hw - .63, yfl - .04, yfl, zfl0, zc - .032)
    for s in (1, -1):
        a, b = zb + h_ - .01, zb - h_ + .01
        m.box("saloon_floor_front", "wood", s * (hw - .64), s * (hw - .034), yfl - .039, yfl - .001, a, zc - .034 if s < 0 or not zdoor else zdoor[1] + .0)
        if b > zfl0:
            (m.box("saloon_floor_rear", "wood", s * (hw - .64), s * (hw - .034), yfl - .039, yfl - .001, zfl0, b) if plat else
             slab(m, "saloon_floor_rear", "wood", [(s * (hw - .64), b), (s * hw, b), (s * hw, z0 + .03), (s * (hw - .645), z0 + .03)], min(r, (b - z0) * .4), yfl - .039, yfl - .001))
    # front bulkhead with a window beside the driver
    PB = Path([(hw - .002, zc + .004), (-hw + .002, zc + .004)])
    if not bon:
        wall(m, "front_bulkhead", mx, PB, ysk + .05, yce, [((.95, zc), (.42, zc), ywa + .10, ylt), ((-.42, zc), (-.95, zc), ywa + .10, ylt)], ref=(0, 1.5, zc - 5), nv=2)

    # ---- benches of the lower deck
    X0, X1 = .30, hw - .05
    zrow = [zc - .95 - k * .74 for k in range(8)]
    zlow = (zb + Ra + .45) if True else 0
    rows = [z for z in zrow if z > zb + Ra + .32]
    for z in rows:
        for s in (1, -1):
            if zdoor and s > 0 and z > zdoor[1] - .40:
                continue
            if bon and s < 0 and z > zc - 1.0:
                continue                                          # the driver sits here
            bench(m, s, X0, X1, yfl, z)
            seatpos(m, s * (X0 + X1) / 2, yfl + .43, z + .02, False, hw, yce)
    # longitudinal seats over the wheel arches
    for s in (1, -1):
        zA, zB = zb + Ra + .02, zb - Ra - .02
        zB = max(zB, zpl + .05 if plat else z0 + .75)
        m.cbox("wheel_arch_seat", "seat", s * (hw - .60), s * (hw - .06), R + Ra + .02, R + Ra + .13, zB, zA, .03)
        m.prism("wheel_arch_seat_back", "seat", [(s * (hw - .14), R + Ra + .12), (s * (hw - .05), R + Ra + .12), (s * (hw - .06), R + Ra + .56), (s * (hw - .11), R + Ra + .56)], "z", zB, zA)
        m.box("wheel_arch_seat_box", "cream", s * (hw - .60), s * (hw - .05), yfl, R + Ra + .03, zA - .03, zA)
        m.box("wheel_arch_seat_box", "cream", s * (hw - .60), s * (hw - .05), yfl if zB > zpl else ysk, R + Ra + .03, zB, zB + .03)
        m.box("wheel_arch_skirt", "cream", s * (hw - .615), s * (hw - .60), yfl, R + Ra + .03, zB, zA)
    if not plat:                                                  # rear cross bench
        m.cbox("rear_bench", "seat", -hw + .07, hw - .07, yfl + .32, yfl + .43, z0 + .16, z0 + .62, .03)
        m.prism("rear_bench_back", "seat", [(z0 + .20, yfl + .40), (z0 + .08, yfl + .40), (z0 + .05, yfl + .95), (z0 + .10, yfl + .96)], "x", -hw + r * .5 + .04, hw - r * .5 - .04)
        m.box("rear_bench_base", "cream", -hw + .08, hw - .08, yfl, yfl + .33, z0 + .18, z0 + .58)
        for x in (-.7, 0, .7):
            seatpos(m, x, yfl + .44, z0 + .42, False, hw, yce)
    for s in (1, -1):                                             # hand rails along the ceiling
        zz = np.linspace(zc - .3, zpl + .3, 5)
        m.tube("ceiling_rail", "chrome", [(s * .34, yce - .16, z) for z in zz], .014, 6)
        for z in zz:
            m.tube("ceiling_rail_drop", "chrome", [(s * .34, yce - .16, z), (s * .34, yce + (.01 if dd else (H - yce) * .93), z)], .010, 5)
        for z in zz[1::2]:
            m.lathe("saloon_lamp", "lens", [(.05, -.05), (.06, -.02), (.05, .0)], (s * .62, yce + (-.0 if dd else H - yce - .045), z), (0, 1, 0), 10)

    # ---- upper deck or roof
    zuf = zfront - (.20 if not bon else 1.10)
    if dd:
        yuf = yce + .05
        y1 = H - .28
        yw = yuf + .72
        yt = y1 - .10
        PU = Path([(0, z0), (hw, z0), (hw, zuf), (-hw, zuf), (-hw, z0), (-.001, z0)], r)
        PU2, PU3 = (Path([(x, z0), (hw, z0), (hw, zuf), (-hw, zuf), (-hw, z0), (x - .001, z0)], r) for x in (.21, -.27))
        nu = bays + 1
        za, zb2 = zuf - r - .02, z0 + r + .02
        w = []
        for s in (1, -1):
            w += [((s * hw, lerp(za, zb2, k / nu) - .05), (s * hw, lerp(za, zb2, (k + 1) / nu) + .05), yw, yt) for k in range(nu)]
        fx = hw - r - .04
        w += [((fx, zuf), (.035, zuf), yw - .05, yt), ((-.035, zuf), (-fx, zuf), yw - .05, yt)]
        w += [((.52, z0), (-.0 + .03, z0), yw, yt), ((-.03, z0), (-.52, z0), yw, yt)]
        wall(m, "upper_deck_panel", mx, PU, yce - .04, y1, w, ref=(0, 3.4, (zuf + z0) / 2), tum=.05, nv=2)
        band(m, "between_decks_band", "paint2", PU2, yce - .02, yce + .07, .0135)
        if not util:
            band(m, "upper_waist_band", "paint2", PU3, yw - .11, yw - .055, .0125, tum=.02)
        dome(m, "roof_dome", "orange", z0 + (.002 if util else 0), zuf, hw - .05, r, y1 - .012, H - y1 + .012, c_flat=util)
        band(m, "roof_cornice", "orange", PU2, y1 - .035, y1 + .015, .0045, tum=.045)
        # upper floor with the stair well at the rear offside
        zst0, zst1 = z0 + .42, z0 + 2.05
        zi0, zi1 = z0 + .02, zuf - .02
        slab(m, "upper_floor", "wood", [(-.455, zst1), (-.455, zi0), (hw, zi0), (hw, zi1), (-hw, zi1), (-hw, zst1)], r, yce, yuf)
        slab(m, "upper_floor_rear", "wood", [(-.455, zst0), (-hw, zst0), (-hw, zi0), (-.45, zi0)], min(r, (zst0 - zi0) * .95), yce + .0004, yuf - .0004)
        if r > .1:
            pass
        for z in np.linspace(zuf - 1.0, z0 + 2.45, 7 if not util else 7):
            for s in (1, -1):
                bench(m, s, X0, X1 - .02, yuf, z, .40, .46)
                seatpos(m, s * (X0 + X1) / 2, yuf + .41, z + .02, False, hw, H - .06, None)
        bench(m, 1, X0, X1 - .02, yuf, z0 + 1.55, .40, .46)
        seatpos(m, (X0 + X1) / 2, yuf + .41, z0 + 1.57, False, hw, H - .06)
        # staircase
        n = 9
        ypf = .44
        for k in range(n):
            y = lerp(ypf, yuf, (k + 1) / (n + 1))
            z = lerp(z0 + .40, zst1 - .10, k / (n - 1))
            m.box("stair_tread", "steel", -hw + .045, -.50, y - .03, y, z - .02, z + .22)
            m.box("stair_riser", "cream", -hw + .045, -.50, y - (yuf - ypf) / (n + 1), y - .028, z - .02, z - .005)
        for x in (-.50, -.485):
            pass
        m.beam("stair_string", "cream", (-.485, ypf + .10, z0 + .36), (-.485, yuf - .16, zst1 + .02), .025, .34, (0, 1, 0))
        m.tube("stair_rail", "chrome", [(-.47, ypf + .02, z0 + .30), (-.47, ypf + .95, z0 + .34), (-.47, yuf - .02, zst1 - .55)], .016, 6)
        for a, b in (((-.45, zst0), (-.45, zst1 + .05)), ((-.45, zst1 + .05), (-hw + .06, zst1 + .05))):
            m.tube("stair_guard", "chrome", [(a[0], yuf - .01, a[1]), (a[0], yuf + .85, a[1]), (b[0], yuf + .85, b[1]), (b[0], yuf - .01, b[1])], .016, 6)
        # rear platform
        slab(m, "rear_platform", "wood", [(hw + .02, zpl + .02), (hw + .02, z0 + .02), (-hw, z0 + .02), (-hw, zpl + .02)], r, ypf - .05, ypf)
        for z in np.linspace(z0 + .10, zpl - .08, 7):
            m.box("platform_slat", "steel", -.40, hw - .04, ypf - .001, ypf + .008, z - .012, z + .012)
        m.box("platform_bearer", "black", -.40, .40, ypf - .04, yfr - .02, z0 + .20, z0 + .30)
        for s in (1, -1):
            m.box("platform_side_bearer", "black", s * .36, s * .46, ypf - .12, yfr - .02, z0 + .12, zpl)
        m.box("platform_riser", "cream", -hw + .04, hw - .04, ypf - .02, yfl - .006, zpl - .004, zpl + .021)
        m.box("platform_edge", "white", hw - .03, hw + .004, ypf - .055, ypf + .004, z0 + r * .6, zpl)
        m.box("rear_corner_post", mx, hw - .13, hw - .06, ypf - .04, yce, z0 + .0, z0 + .06)
        m.tube("platform_pole", "chrome", [(hw - .10, ypf - .02, zpl - .10), (hw - .10, yce + .01, zpl - .10)], .020, 8)
        m.box("saloon_rear_partition", "cream", .34, hw - .035, yfl - .01, yce, zpl - .003, zpl + .025)
        m.box("saloon_rear_partition", "cream", -hw + .035, -.52, yfl - .01, yce - .3, zst1 + .06, zst1 + .08) if False else None
        m.box("fare_box", "paint2", hw - .30, hw - .16, yce - .55, yce - .30, zpl - .10, zpl - .0)
    else:
        yuf = None
        zrf = zuf if not bon else zc
        rr = r if bon else r
        PU = Path([(0, z0), (hw, z0), (hw, zrf), (-hw, zrf), (-hw, z0), (-.001, z0)], r)
        dome(m, "roof_dome", "orange", z0 + (.002 if util else 0), zrf, hw - tum - .0, r, yce - .012, H - yce + .012, c_flat=util)
        band(m, "roof_cornice", "orange", PU, yce - .045, yce + .012, .006, tum=tum)
        m.cbox("roof_ventilator", "orange", -.20, .20, H - .03, H + .07, zmid + .2, zmid + .8, .03)
        if not bon:
            m.box("canopy_ceiling", "cream", -hw + .06, hw - .06, yce - .02, yce, zc - .01, zrf - .12)
        if c.get("coach"):
            for s in (1, -1):
                m.tube("roof_rack_rail", "chrome", [(s * .8, H - .09, z0 + .5), (s * .8, H + .10, z0 + .5), (s * .8, H + .10, zmid - .2), (s * .8, H - .09, zmid - .2)], .012, 6)
            for z in (z0 + .5, (z0 + .5 + zmid - .2) / 2, zmid - .2):
                m.tube("roof_rack_bar", "chrome", [(-.8, H + .10, z), (.8, H + .10, z)], .011, 6)

    # ---- driver's half cab
    if not bon:
        xi, zcf = -.44, zfront - .20
        yfc = 1.16
        ycw = yfc + .62
        yct = yce - .05
        PF = Path([(xi, zcf), (-hw, zcf), (-hw, zc)], min(r, .20))
        aF = lambda x, z: max(.62, R + math.sqrt(max(0, Ra * Ra - (z - zf) ** 2))) if abs(z - zf) < Ra and abs(x) > hw - .30 else (.62 if x < -hw + .32 else .80)
        zd0, zd1 = zcf - .30, zc + .06
        ff = [zf + (Ra - .0001) * math.cos(k) for k in np.linspace(0, math.pi, 13)]
        PF1 = Path([(xi, zcf), (-hw, zcf), (-hw, zd0)], min(r, .20), fine=ff)
        wall(m, "cab_panel", mx, PF1, .80, ycw, lo=lambda x, z: .80 if x > -hw + .02 else max(.80, aF(x, z)), ref=(-.6, 1.4, zc + .3), nv=3)
        wall(m, "cab_window_panel", mx, PF1, ycw, yce, [((xi - .05, zcf), (-hw + min(r, .20) + .01, zcf), ycw + .03, yct - .20)], ref=(-.6, 2, zc + .3), nv=2)
        PF2 = Path([(-hw, zd1), (-hw, zc)])
        wall(m, "cab_rear_post", mx, PF2, .80, yce, ref=(-.6, 1.4, zc + .3), nv=2)
        PF3 = Path([(-hw, zd0), (-hw, zd1)], fine=ff)
        wall(m, "cab_lower_side", mx, PF3, .80, yfc + .02, lo=lambda x, z: min(yfc, max(.80, aF(x, z))), ref=(-.6, 1.4, zc + .3), nv=2)
        flatdoor(m, "fr", -hw, zd0, zd1, yfc + .02, yct - .12, ycw + .03, "rear", mx, s=-1)
        m.box("cab_door_header", mx, -hw, -hw + .034, yct - .12, yce, zd1 - .001, zd0 + .001)
        wall(m, "cab_inner_side", mx, Path([(xi, zcf - .004), (xi, zc)]), .80, yce, [((xi, zcf - .10), (xi, zc + .10), ycw + .05, yct - .20)], ref=(-1, 1.5, zc + .5), nv=2)
        m.box("cab_floor", "floor", -hw + .035, xi - .034, yfc - .03, yfc, zc + .002, zcf - .034)
        m.sheet("cab_arch_lining", "black", lambda u, v: (lerp(-hw + .02, xi - .01, v), max(.80, R + Ra * math.sin(u)), zf + Ra * math.cos(u)), np.linspace(.35, math.pi - .35, 9), (0, 1), .014, ref=(-.8, 0, zf))
        x_d = (-hw + xi) / 2
        sy = yfc + .42
        zs = zc + .56
        dashboard_half(m, -hw + .05, xi - .05, ycw - .05, zcf - .06, x_d)
        steering_wheel(m, x_d, sy + .28, zs + .20, 62, .245, .80, 4)
        pedals(m, x_d, yfc, min(zcf - .08, zs + .50))
        seat(m, x_d - .24, x_d + .24, sy, zs, .42, .46, base=yfc)
        seatpos(m, x_d, sy, zs - .22, True, hw, yce - .02)
        m.layout["seats"].insert(0, m.layout["seats"].pop())
        m.tube("gear_lever", "steel", [(xi - .10, yfc, zs + .30), (xi - .10, yfc + .50, zs + .26)], .011, 6)
        m.lathe("gear_knob", "black", [(.014, -.025), (.026, 0), (.014, .025)], (xi - .10, yfc + .51, zs + .26), (0, 1, 0), 8)
        w0, w1 = np.array([xi - .20, ycw + .05, zcf + .012]), np.array([xi - .42, yct - .42, zcf + .012])
        wiper(m, w0, w1)
        # bonnet, radiator and nearside wing
        y0r, y1r, hr, rm = c["rad"]
        zr = zfront - .03
        bx = bonnet(m, [(zr - .10, hr + .035, .74, y1r + .02, 7.), (zc + .002, min(.40, hr + .05), .74, y1r + .05, 7.)], hinge="paint")
        louvres(m, bx, .95, 1.35, zc + .20, zr - .25, 9, s=(1,))
        us, vs = np.linspace(-1, 1, 5), np.linspace(0, 1, 5)
        RP = lambda u, v, d=0.: (u * hr * (1 - .06 * (1 - v) ** 2), lerp(y0r, y1r - .06, v), zr + d)
        m.sheet("radiator_core", "mesh", lambda u, v: RP(u, v, -.03), us, vs, .05, ref=(0, 1, zr - 5))
        m.sheet("radiator_shell", rm, lambda u, v: RP(u, v, .01), sorted({-1.16, 1.16, *us}), sorted({-.07, 1.13, *vs}), .13, [(-1, 1, 0, 1)], ref=(0, 1, zr - 5))
        for u in np.linspace(-.93, .93, 13):
            m.tube("radiator_slat", rm, [RP(u, v, .004) for v in (-.01, .33, .66, 1.01)], .006, 4)
        m.lathe("radiator_cap", "chrome", [(.03, -.04), (.03, .02), (.042, .025), (.042, .045), (.02, .05)], (0, y1r + .02, zr - .06), (0, 1, 0), 10)
        m.box("radiator_badge", "brass", -.05, .05, y1r - .035, y1r - .005, zr + .008, zr + .018)
        RR = R + .12
        for s in (1, -1):
            pth = [(min(zfront - .02, zf + RR * .96), R + RR * .25), (zf + RR * .78, R + RR * .72), (zf + .02, R + RR + .02), (zf - RR * .76, R + RR * .70), (zf - RR - .04, R + RR * .05)]
            wing(m, "front_wing", s, pth, .43, hw - .01, mx if c.get("low") else "paint2" if util else mx, lip=[(0, .06), (.4, .10), (1, .02)], crown=.02)
            m.sheet("engine_valance", "black", lambda u, v: (s * .42, lerp(.55, .80, v), lerp(zr - .10, zc, u)), (0, 1), (0, 1), .012, ref=(0, .7, zf))
            xh = (.43 + hw) / 2 + .12
            headlamp(m, s, (s * xh, 1.03, zfront + .02), .105, body="black" if util else "chrome", stand=(s * xh, .74, zf + RR * .66), hood=bool(util))
            m.lathe("side_lamp", "chrome" if not util else "black", [(.02, -.06), (.035, -.02), (.036, .02)], (s * (hw - .10), R + RR + .13, zf + .0), (0, 0, 1), 10)
            m.lathe("side_lamp_lens", "lens", [(.030, .018), (.02, .032)], (s * (hw - .10), R + RR + .13, zf + .0), (0, 0, 1), 10)
            m.beam("side_lamp_stalk", "black", (s * (hw - .10), R + RR + .0, zf - .02), (s * (hw - .10), R + RR + .12, zf - .02), .015, .015)
        m.box("front_dumb_iron_apron", mx, -.44, .44, .58, .76, zfront - .16, zfront - .06)
        m.box("cab_front_skirt", mx, -hw + .10, xi, .74, .82, zcf - .036, zcf - .002) if False else None
        zbp = zfront + .07
        if not dd or not util:
            m.cbox("front_bumper", "chrome" if not util and not c.get("low") else mx, -hw + .04, hw - .04, .50, .62, zbp - .03, zbp, .012)
            for s in (1, -1):
                m.box("bumper_iron", "black", s * .39, s * .45, .52, .62, zfront - .30, zbp - .025)
        else:
            zbp = zfront - .05
        if dd:
            m.box("canopy_bearer", mx, xi + .001, hw - .06, yce - .10, yce + .002, zc, zc + .06)
        mirror(m, -1, (-hw - .0, ycw + .30, zcf - .22), .16, .10, .08, "black")
        mirror(m, 1, (hw - .01, yce - .01, zuf - .30 - r), .14, -.10, .07, "black") if dd else mirror(m, 1, (hw - tum, yce - .10, zc - .02), .14, -.05, .07, "black")
        blind_y, blind_z = (yce + .30, zuf + .012) if dd else (yce - .13, zuf + .02)
        if not dd:                                                     # destination box under the canopy
            m.cbox("canopy_front", mx, -hw + r * .7, hw - r * .7, yce - .26, yce + .01, zuf - .10, zuf + .012, .02)
            for s in (1,):
                m.box("canopy_side", mx, s * (hw - tum - .035), s * (hw - tum), yce - .10, yce, zc, zuf - r * .5)
        m.box("destination_box", "black", -.52, .52, blind_y - .1195, blind_y + .1275, blind_z - .0555, blind_z + .0085)
        m.decal(("text", c["blind"], "#111214", "#efe9d2"), (0, blind_y, blind_z + .010), .94, .20, "z+", .006)
    else:
        coach_front(m, c, dict(zc=zc, hw=hw, yfl=yfl, ysk=ysk, ywa=ywa, ylt=ylt, yce=yce, tum=tum, zfront=zfront, zf=zf, R=R, Ra=Ra, r=r, util=util, mx=mx, trk=trk, yfr=yfr, H=H, zuf=zuf))
    if zdoor:
        zA, zB = zdoor
        flatdoor(m, "fl", hw, zA, zB, ysk + .02, ylt + .06, ywa + .02, "front", mx, s=1)
        m.box("door_header", mx, hw - .034 - tum, hw - tum * .6, ylt + .055, yce, zB, zA)
        if not bon:
            wall(m, "front_post", mx, Path([(hw, zc), (hw, zA)]), ysk, yce, ref=(0, 1.5, zc - 1), nv=2, tum=tum)
        for k, (y, x) in enumerate(((ysk + .04, hw - .30), (ysk + .25, hw - .55))):
            m.box("entrance_step", "steel", x - (.0 if k == 0 else .06), hw - .036 if k == 0 else x + .26, y - .03, y, zB + .02, zA - .02)
            m.box("entrance_riser", "cream", x - .015, x, y - .02, y + .21, zB + .02, zA - .02)
        for z in (zB + .008, zA - .008):
            m.box("entrance_side", "cream", hw - .60, hw - .04, ysk, yfl - .003, z - .008, z + .008)
        m.box("entrance_landing", "wood", hw - .64, hw - .54, yfl - .0385, yfl - .0015, zB, zc)
        m.box("entrance_corner", "wood", hw - .64, hw - .035, yfl - .0383, yfl - .0017, zA, zc) if zc - zA > .02 else None
        m.tube("entrance_rail", "chrome", [(hw - .52, yfl, zB - .02), (hw - .52, yfl + .85, zB - .02), (hw - .06, yfl + .85, zB - .02)], .015, 6)
        m.box("entrance_screen", "cream", hw - .52, hw - .04, yfl - .001, yfl + .80, zB - .035, zB - .012)
    # ---- fleet name, lamps and number plates
    if c.get("name"):
        zn = (zc + zb + Ra) / 2
        for s in (1, -1):
            m.decal(("text", c["name"], c["paint"], c["gold"]), (s * (hw + .004), yfl + .26, zn - (.3 if zdoor and s > 0 else 0)), 1.75, .27, "x+" if s > 0 else "x-", .005)
    reg = registration(id_)
    for s in ((1, -1) if not plat else (-1,)):
        tail_lamp(m, s, (s * (hw - r - .10), ysk + .34, z0 - .005), .038)
    if plat:
        tail_lamp(m, 1, (hw - .16, ywa - .20, z0 - .004), .034)
        m.box("tail_lamp_panel", mx, hw - .24, hw - .06, ywa - .36, ywa - .10, z0 + .0, z0 + .03)
    m.box("plate_bracket", "black", -.30, .30, ysk + .20, ysk + .40, z0 - .006, z0 + .005)
    plate(m, reg, (0 if not plat else -.10, ysk + .30, z0 - .022), "z-", .50, .12)
    plate(m, reg, (0, .56 if util and dd else .56, (zbp if not bon else zfront + .06) + .022), "z+", .50, .12) if not (util and dd) else plate(m, reg, (0, .67, zfront - .038), "z+", .50, .12)
    if not dd or not util:
        m.cbox("rear_bumper", "black" if util else mx, -hw + r * .6, hw - r * .6 - (.0 if not plat else .0), ysk - .06, ysk + .06, z0 - .045, z0 - .008, .012)
        for s in (1, -1):
            m.box("rear_bumper_iron", "black", s * .38, s * .44, ysk - .04, ysk + .04, z0 - .012, z0 + .16)
            m.box("rear_bumper_drop", "black", s * .38, s * .44, ysk - .04, yfr - .02, z0 + .12, z0 + .30)
    m.layout["hitch"] = None
    del m.layout["hitch"]
    n = 6
    B = []
    for k in range(n):
        z = lerp(z0 + .7, zfront - .7, k / (n - 1))
        for s in (1, -1):
            t = H if z < zuf else 1.6
            B.append([round(s * hw / 2, 3), round((.55 + t) / 2, 3), round(z, 3), round(hw, 3), round(t - .55, 3)])
    m.layout["crates"].append(dict(pos=[-.75, round(yfl + .2, 3), round(z0 + (.8 if not plat else 1.6), 3)], part="luggage"))
    m.layout.update(kind="bus", wheel=wf, wheels=[dict(pos=[round(s * trk / 2, 4), R, round(zf, 4)], steer=True, mirror=s < 0) for s in (1, -1)] +
                    [dict(pos=[round(s * (trk / 2 - .11), 4), R, round(zb, 4)], steer=False, mirror=s < 0, part=wr) for s in (1, -1)],
                    engine=[0, 1.0, round(ze, 3)], body=B)
    if not plat:
        m.layout["closed"] = [0, round(ywa + .15, 3), round(zmid + .3, 3)]
    return m.save()


def slab(m, name, mat, pts, r, y0, y1, inset=.030):
    """Floor slab following a rounded plan outline; pts is a closed loop of corners, rounded wherever r allows."""
    q = Path(pts, r).q if r else np.array(pts)
    c = q.mean(0)
    out = []
    for x, z in q:
        out.append((x - math.copysign(min(inset, abs(x)), x) if abs(x) > .7 else x, z))
    keep = []
    for a in out:
        if not keep or math.hypot(a[0] - keep[-1][0], a[1] - keep[-1][1]) > .004:
            keep.append(a)
    m.prism(name, mat, keep, "y", y0, y1)


def dashboard_half(m, x0, x1, y, z, xd):
    m.box("cab_dash", "wood", x0, x1, y - .16, y, z - .10, z - .02)
    m.box("cab_dash_panel", "black", xd - .22, xd + .22, y - .135, y - .025, z - .112, z - .098)
    m.decal(("dial", "row"), (xd, y - .08, z - .116), .36, .10, "z-", .004)
    for k in range(4):
        m.lathe("cab_switch", "chrome", [(.010, 0), (.010, .014)], (x0 + .05 + k * .035, y - .08, z - .098), (0, 0, -1), 6)


def coach_front(m, c, g):
    """Bonneted front of the Bedford O chassis: windscreens in a rounded front wall, bonnet, waterfall grille and wings."""
    zc, hw, yfl, ysk, ywa, ylt, yce, tum, zfront, zf, R, Ra, r, util, mx = (g[k] for k in ("zc", "hw", "yfl", "ysk", "ywa", "ylt", "yce", "tum", "zfront", "zf", "R", "Ra", "r", "util", "mx"))
    r = min(r, .30)
    P = Path([(hw, zc - .13), (hw, zc), (-hw, zc), (-hw, zc - .13)], .125 if r > .1 else .06)
    aF = lambda x, z: ysk + .30
    wall(m, "front_lower", mx, P, ysk + .30, ywa - .10, ref=(0, 1.3, zc - 4), nv=3)
    wall(m, "front_window_panel", mx, P, ywa - .10, yce, [((hw - .16, zc), (.03, zc), ywa - .02, ylt + .02), ((-.03, zc), (-hw + .16, zc), ywa - .02, ylt + .02)], ref=(0, 2, zc - 4), tum=tum, nv=2)
    band(m, "front_waist", "paint2", P, ywa - .17, ywa - .10)
    m.box("destination_box", "black", -.52, .52, ylt + .07, ylt + .27, zc - .03, zc + .016)
    m.decal(("text", c["blind"], "#111214", "#efe9d2"), (0, ylt + .17, zc + .020), .94, .17, "z+", .006)
    m.box("front_floor", "wood", -hw + .036, hw - .036, yfl - .0395, yfl - .0005, zc - .125, zc - .034)
    # bonnet
    CH = "chrome" if not util else "paint"
    zr = zfront - .12
    bw = .44
    yt = ywa - .14
    bx = bonnet(m, [(zr - .13, .34, .66, yt - .13, 6.), (lerp(zr, zc, .5), .48, .66, yt - .03, 3.8), (zc - .01, .64, .66, yt + .02, 3.4)], hinge=CH)
    louvres(m, bx, .86, 1.12, zc + .25, zr - .25, 8)
    y0, y1 = .74, yt - .19
    RP = lambda u, v, d=0.: (u * .28 * (1 - .10 * (1 - v)), lerp(y0, y1, v), zr - .05 * abs(u) ** 1.7 - .03 * v + d)
    us, vs = np.linspace(-1, 1, 7), np.linspace(0, 1, 5)
    m.sheet("radiator_core", "mesh", lambda u, v: RP(u, v, -.03), us, vs, .05, ref=(0, 1, zr - 5))
    m.sheet("radiator_shell", CH, lambda u, v: RP(u, v, .01), sorted({-1.18, 1.18, *us}), sorted({-.10, 1.12, *vs}), .16, [(-1, 1, 0, 1)], ref=(0, 1, zr - 5))
    for u in np.linspace(-.93, .93, 13):
        m.tube("grille_bar", CH, [RP(u, v, .004) for v in (-.01, .33, .66, 1.01)], .006, 4)
    RR = R + .11
    xo = hw - .02
    pth = [(zf + RR + .04, R + .02), (zf + RR * .82, R + RR * .66), (zf + .03, R + RR + .03), (zf - RR * .72, R + RR * .76), (zf - RR - .08, R + RR * .12), (zf - RR - .26, ysk + .02)]
    q = spline(pth, 15)
    zq = lambda u: float(np.interp(u * 14, np.arange(15), q[:, 0]))
    for s in (1, -1):
        wing(m, "front_wing", s, pth, lambda u: max(.36, bx.hw(zq(u)) - .03) if zq(u) > zc else hw - .42, xo, "paint2" if not util else mx, lip=[(0, .05), (.35, .13), (.8, .08), (1, .01)], crown=.04)
        m.sheet("engine_valance", "black", lambda u, v: (s * .40, lerp(.55, .74, v), lerp(zr - .12, zc - .02, u)), (0, 1), (0, 1), .012, ref=(0, .6, zf))
        m.sheet("front_step_valance", mx, lambda u, v: (s * (hw - .009), lerp(ysk, ysk + .32, v), lerp(zc - .001, zc - .121, u)), (0, 1), (0, 1), .02, ref=(0, .6, zc))
        headlamp(m, s, (s * .60, R + RR + .17, zf + RR * .60), .115, body=CH, stand=(s * .60, R + RR * .88, zf + RR * .45), rim="chrome" if not util else "paint", hood=bool(util))
        m.lathe("side_lamp", CH, [(.02, -.05), (.035, -.02), (.036, .02)], (s * (xo - .12), R + RR + .115, zf + .0), (0, 0, 1), 10)
        m.lathe("side_lamp_lens", "lens", [(.030, .018), (.02, .032)], (s * (xo - .12), R + RR + .115, zf), (0, 0, 1), 10)
        m.beam("side_lamp_stalk", "black", (s * (xo - .12), R + RR + .0, zf - .02), (s * (xo - .12), R + RR + .105, zf - .02), .015, .015)
        mirror(m, s, (s * (hw - .02), ywa + .25, zc - .06), .16, .10, .07, "chrome" if not util else "black")
        for k, u in enumerate((.16, .62)):
            x = s * lerp(.05, hw, u)
            if k == 0:
                wiper(m, (x, ywa - .035, zc + .012), (x + s * .20, ylt - .12, zc + .012))
    m.cbox("front_bumper", CH, -hw + .05, hw - .05, .50, .63, zfront + .02, zfront + .06, .02)
    for s in (1, -1):
        m.box("bumper_iron", "black", s * .39, s * .45, .53, .62, zfront - .34, zfront + .025)
    # driver
    x_d = RH * .60
    wood = "wood" if not util else "paint"
    dashboard(m, hw - .13, ywa - .10, zc - .155, x_d, .17, wood)
    m.cbox("engine_cover", "trim", -.27, .27, yfl - .02, yfl + .44, zc - .62, zc - .02, .06)
    sy = yfl + .42
    zs = zc - .50
    steering_wheel(m, x_d, sy + .28, zc - .30, 48, .225, .62, 4)
    pedals(m, x_d, yfl, zc - .14)
    m.tube("gear_lever", "steel", [(RH * .20, yfl + .40, zc - .40), (RH * .22, yfl + .72, zc - .46)], .011, 6)
    m.lathe("gear_knob", "black", [(.014, -.025), (.026, 0), (.014, .025)], (RH * .22, yfl + .73, zc - .46), (0, 1, 0), 8)
    seat(m, x_d - .25, x_d + .25, sy, zs, .42, .48, base=yfl)
    seatpos(m, x_d, sy, zs - .22, True, hw, yce)
    m.layout["seats"].insert(0, m.layout["seats"].pop())
