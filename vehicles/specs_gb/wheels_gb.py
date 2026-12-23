"""Wheel models: pressed-steel, wire, military divided-disc, commercial, tractor and roller wheels. Outer face towards +X."""
import math, sys
import numpy as np
from geo import Model

# id: overall diameter, tyre width, rim diameter, style, tread, options
W = {
    "gb_wheel_wire19": dict(d=.665, w=.115, rim=.485, style="wire", tread="rib", col="#2a2b2e"),
    "gb_wheel_easi17": dict(d=.665, w=.125, rim=.440, style="easi", tread="rib", col="#2a2b2e"),
    "gb_wheel_easi17_cream": dict(d=.665, w=.125, rim=.440, style="easi", tread="rib", col="#c9bd98"),
    "gb_wheel_easi17_wd": dict(d=.665, w=.140, rim=.430, style="easi", tread="block", col="#4a4f36"),
    "gb_wheel_easi16": dict(d=.665, w=.145, rim=.415, style="easi", tread="rib", col="#55585a"),
    "gb_wheel_small14": dict(d=.600, w=.140, rim=.365, style="easi", tread="rib", col="#c9bd98"),
    "gb_wheel_large16": dict(d=.720, w=.170, rim=.420, style="easi", tread="rib", col="#2a2b2e"),
    "gb_wheel_large16_wd": dict(d=.760, w=.200, rim=.420, style="easi", tread="block", col="#4a4f36"),
    "gb_wheel_rolls18": dict(d=.800, w=.180, rim=.470, style="rolls", tread="rib", col="#1e1f22"),
    "gb_wheel_wd16": dict(d=.720, w=.165, rim=.420, style="wd", tread="block"),
    "gb_wheel_landrover": dict(d=.710, w=.160, rim=.420, style="wd", tread="block", col="#31553a"),
    "gb_wheel_ndt16": dict(d=.735, w=.165, rim=.420, style="wd", tread="bar"),
    "gb_wheel_truck16": dict(d=.890, w=.240, rim=.430, style="wd", tread="block"),
    "gb_wheel_truck20": dict(d=.900, w=.200, rim=.530, style="truck", tread="rib"),
    "gb_wheel_truck20_dual": dict(d=.900, w=.200, rim=.530, style="truck", tread="rib", dual=.245),
    "gb_wheel_truck20_civ": dict(d=.900, w=.200, rim=.530, style="truck", tread="rib", col="#7a2019"),
    "gb_wheel_truck20_civ_dual": dict(d=.900, w=.200, rim=.530, style="truck", tread="rib", dual=.245, col="#7a2019"),
    "gb_wheel_heavy20_civ": dict(d=1.060, w=.270, rim=.540, style="truck", tread="rib", col="#7a2019"),
    "gb_wheel_heavy20_civ_dual": dict(d=1.060, w=.250, rim=.540, style="truck", tread="rib", dual=.30, col="#7a2019"),
    "gb_wheel_wd20": dict(d=1.060, w=.285, rim=.540, style="wd", tread="bar"),
    "gb_wheel_heavy20": dict(d=1.060, w=.270, rim=.540, style="truck", tread="rib"),
    "gb_wheel_heavy20_dual": dict(d=1.060, w=.250, rim=.540, style="truck", tread="rib", dual=.30),
    "gb_wheel_scammell": dict(d=1.270, w=.340, rim=.560, style="truck", tread="bar"),
    "gb_wheel_cmp16": dict(d=.920, w=.250, rim=.430, style="wd", tread="bar"),
    "gb_wheel_cmp20": dict(d=1.080, w=.280, rim=.540, style="wd", tread="bar"),
    "gb_wheel_bus": dict(d=1.000, w=.240, rim=.560, style="bus", tread="rib", col="#6d1f1c"),
    "gb_wheel_bus_dual": dict(d=1.000, w=.230, rim=.560, style="bus", tread="rib", col="#6d1f1c", dual=.28),
    "gb_wheel_moto19": dict(d=.660, w=.085, rim=.500, style="moto", tread="block"),
    "gb_wheel_moto_flea": dict(d=.600, w=.065, rim=.480, style="moto", tread="rib"),
    "gb_wheel_tractor_front": dict(d=.730, w=.130, rim=.480, style="easi", tread="rib3", col="#c0501f"),
    "gb_wheel_tractor_rear": dict(d=1.250, w=.290, rim=.720, style="tractor", tread="lug", col="#c0501f"),
    "gb_wheel_te20_front": dict(d=.640, w=.110, rim=.480, style="easi", tread="rib3", col="#8a8f8f"),
    "gb_wheel_te20_rear": dict(d=1.200, w=.265, rim=.720, style="tractor", tread="lug", col="#8a8f8f"),
    "gb_wheel_db_front": dict(d=.690, w=.140, rim=.480, style="easi", tread="rib3", col="#8f2018"),
    "gb_wheel_db_rear": dict(d=1.240, w=.290, rim=.720, style="tractor", tread="lug", col="#8f2018"),
    "gb_wheel_fm_front": dict(d=.740, w=.160, rim=.480, style="easi", tread="rib3", col="#b9b7ac"),
    "gb_wheel_fm_rear": dict(d=1.330, w=.330, rim=.720, style="tractor", tread="lug", col="#b9b7ac"),
    "gb_wheel_steel_front": dict(d=.720, w=.130, rim=.60, style="steel", tread="guide", col="#c0501f"),
    "gb_wheel_steel_rear": dict(d=1.200, w=.300, rim=1.08, style="steel", tread="spud", col="#c0501f"),
    "gb_wheel_roll_front": dict(d=1.040, w=.58, rim=.9, style="roll"),
    "gb_wheel_roll_rear": dict(d=1.320, w=.46, rim=1.2, style="roll", spokes=True),
    "gb_wheel_fork_front": dict(d=.560, w=.180, rim=.30, style="easi", tread="rib", col="#b5561c"),
    "gb_wheel_fork_rear": dict(d=.440, w=.150, rim=.24, style="easi", tread="rib", col="#b5561c"),
    "gb_wheel_trailer": dict(d=.740, w=.170, rim=.420, style="easi", tread="rib", col="#3b4538"),
    "gb_wheel_farm_trailer": dict(d=.800, w=.200, rim=.420, style="easi", tread="rib", col="#8f2018"),
}


def tyre(m, d, w, rim, x0, tread):
    R, r = d / 2, rim / 2
    h = R - r
    q = w / 2
    m.ring("tyre", "rubber", [(r - .012, x0 - q * .62), (r + h * .25, x0 - q * .93), (r + h * .6, x0 - q), (R - h * .14, x0 - q * .86), (R - .006, x0 - q * .62),
                              (R - .006, x0 + q * .62), (R - h * .14, x0 + q * .86), (r + h * .6, x0 + q), (r + h * .25, x0 + q * .93), (r - .012, x0 + q * .62)], (0, 0, 0), (1, 0, 0), 28)

    def pad(a, wa, xa, xb, r0=R - .02, r1=R, skew=0., mat="tread"):
        V = []
        for x, sk in ((xa, -skew), (xb, skew)):
            V.append([(x, rr * math.cos(a + b * wa + sk), rr * math.sin(a + b * wa + sk)) for rr, b in ((r0, -.5), (r1, -.45), (r1, .45), (r0, .5))])
        m.loft("tread_block", mat, V)
    if tread in ("rib", "rib3"):
        for x in ((-.42, 0, .42) if tread == "rib" else (0,)):
            wd = w * (.075 if tread == "rib" else .1)
            t = 0. if tread == "rib" else .012
            m.ring("tread_rib", "tread", [(R - .012, x0 + x * w - wd), (R + t, x0 + x * w - wd * .9), (R + t, x0 + x * w + wd * .9), (R - .012, x0 + x * w + wd)], (0, 0, 0), (1, 0, 0), 28)
    elif tread == "block":
        n = max(14, int(math.pi * d / .115))
        for k in range(n):
            a = 2 * math.pi * k / n
            pad(a, 3.7 / n, x0 - w * .42, x0 - w * .07)
            pad(a + math.pi / n, 3.7 / n, x0 + w * .07, x0 + w * .42)
    elif tread == "bar":
        n = max(14, int(math.pi * d / .15))
        for k in range(n):
            a = 2 * math.pi * k / n
            pad(a, 2.6 / n, x0 - w * .47, x0 - w * .02, r0=R - .035)
            pad(a + math.pi / n, 2.6 / n, x0 + w * .02, x0 + w * .47, r0=R - .035)
    elif tread == "lug":
        for k in range(16):
            a = 2 * math.pi * k / 16
            pad(a, .13, x0 - w * .47, x0 + w * .03, r0=R - .04, skew=.13)
            pad(a + math.pi / 16, .13, x0 + w * .47, x0 - w * .03, r0=R - .04, skew=.13)


def disc(m, r, x, dish, holes, mat="wheel", hr=(.62, .82), hw=.5, hub=.32, t=.008):
    """Pressed wheel centre with real ventilation holes."""
    def P(u, v):
        a = 2 * math.pi * u
        rr = r * (hub * .8 + (1 - hub * .8) * v)
        q = (rr / r - hub) / (1 - hub)
        xx = x - dish * math.sin(max(0, min(1, q)) * math.pi) ** 1.0 * .6 + dish * .4 * (1 - q)
        return xx, rr * math.cos(a), rr * math.sin(a)
    hv = [(h - hub * .8) / (1 - hub * .8) for h in hr]
    hs = [((k + .5 - hw / 2) / holes, (k + .5 + hw / 2) / holes, hv[0], hv[1]) for k in range(holes)] if holes else []
    m.sheet("wheel_disc", mat, P, np.linspace(0, 1, 25), np.linspace(0, 1, 6), t, hs, ref=(-9, 0, 0))


def nuts(m, n, r, x, s=.012):
    for k in range(n):
        a = 2 * math.pi * k / n
        m.lathe("wheel_nut", "steel", [(s, -.006), (s, .014), (s * .5, .02)], (x, r * math.cos(a), r * math.sin(a)), (1, 0, 0), 6)


def build(id_):
    c = W[id_]
    m = Model(id_, paint=c.get("col", "#3f4a38"), kind="parts", mats={"wheel": c.get("col", "#3f4a38"), "tread": "#2d2d30", "rubber": "#27272a"}, dirt=.2)
    d, w, rim, st = c["d"], c["w"], c["rim"], c["style"]
    r = rim / 2
    if st == "roll":
        q = w / 2
        m.ring("roll_shell", "steel", [(d / 2 - .03, -q), (d / 2 - .004, -q), (d / 2, -q + .01), (d / 2, q - .01), (d / 2 - .004, q), (d / 2 - .03, q)], (0, 0, 0), (1, 0, 0), 36)
        for x in (-q + .05, q - .05):
            if c.get("spokes"):
                for k in range(8):
                    a = 2 * math.pi * k / 8
                    m.beam("roll_spoke", "wheel", (x, .08 * math.cos(a), .08 * math.sin(a)), (x, (d / 2 - .015) * math.cos(a), (d / 2 - .015) * math.sin(a)), .05, .09, (1, 0, 0))
            else:
                m.lathe("roll_end", "wheel", [(d / 2 - .015, -.01), (d / 2 - .015, .01)], (x, 0, 0), (1, 0, 0), 36)
        m.lathe("roll_hub", "cast", [(.10, -q - .02), (.12, -q), (.12, q), (.10, q + .02), (.05, q + .05)], (0, 0, 0), (1, 0, 0), 14)
        return m.save()
    if st == "steel":
        q = w / 2
        m.ring("steel_rim", "wheel", [(d / 2 - .012, -q), (d / 2, -q), (d / 2, q), (d / 2 - .012, q)], (0, 0, 0), (1, 0, 0), 32)
        for k in range(12):
            a = 2 * math.pi * k / 12
            m.beam("steel_spoke", "wheel", (.03 * (-1) ** k, .06 * math.cos(a), .06 * math.sin(a)), (q * .45 * (-1) ** k, (d / 2 - .006) * math.cos(a), (d / 2 - .006) * math.sin(a)), .035, .012, (1, 0, 0))
        m.lathe("steel_hub", "cast", [(.05, -.09), (.08, -.07), (.08, .07), (.06, .1), (.03, .12)], (0, 0, 0), (1, 0, 0), 14)
        if c["tread"] == "guide":
            m.ring("guide_ring", "steel", [(d / 2 - .002, -.014), (d / 2 + .025, -.008), (d / 2 + .025, .008), (d / 2 - .002, .014)], (0, 0, 0), (1, 0, 0), 32)
        else:
            for k in range(18):
                a = 2 * math.pi * k / 18
                for e in (-1, 1):
                    b = a + (math.pi / 18 if e > 0 else 0)
                    x = e * q * .55
                    R = d / 2 - .002
                    V = [[(x - .055, R * math.cos(b - .055), R * math.sin(b - .055)), (x + .055, R * math.cos(b - .055), R * math.sin(b - .055)),
                          (x + .055, R * math.cos(b + .055), R * math.sin(b + .055)), (x - .055, R * math.cos(b + .055), R * math.sin(b + .055))]]
                    R2 = R + .055
                    V.append([(x - .045, R2 * math.cos(b - .006), R2 * math.sin(b - .006)), (x + .045, R2 * math.cos(b - .006), R2 * math.sin(b - .006)),
                              (x + .045, R2 * math.cos(b + .006), R2 * math.sin(b + .006)), (x - .045, R2 * math.cos(b + .006), R2 * math.sin(b + .006))])
                    m.loft("spade_lug", "steel", V)
        return m.save()
    dual = c.get("dual", 0)
    xs = (dual / 2, -dual / 2) if dual else (0,)
    for x0 in xs:
        tyre(m, d, w, rim, x0, c["tread"])
        q = w * .5 * .74
        m.ring("wheel_rim", "wheel" if st not in ("moto", "rolls") else "steel", [(r - .006, x0 - q), (r + .014, x0 - q - .008), (r + .014, x0 - q + .006), (r - .002, x0 - q + .02), (r - .012, x0),
                                        (r - .002, x0 + q - .02), (r + .014, x0 + q - .006), (r + .014, x0 + q + .008), (r - .006, x0 + q), (r - .03, x0 + q * .6), (r - .03, x0 - q * .6)], (0, 0, 0), (1, 0, 0), 28)
    x = xs[0]
    if st == "easi":
        disc(m, r - .015, x + w * .12, .03, 10, hr=(.70, .86), hw=.5)
        m.lathe("hub_cap", "wheel" if "_wd" in id_ or "trailer" in id_ or "tractor" in id_ or "fork" in id_ else "chrome", [(r * .50, -.012), (r * .52, .012), (r * .44, .035), (r * .22, .05)], (x + w * .17, 0, 0), (1, 0, 0), 18)
        m.lathe("hub", "black", [(r * .3, -w * .5), (r * .3, w * .3)], (x, 0, 0), (1, 0, 0), 12)
    elif st == "rolls":
        m.lathe("wheel_cover", "wheel", [(r - .01, -.02), (r - .012, .012), (r * .7, .035), (r * .35, .045)], (x + w * .2, 0, 0), (1, 0, 0), 28)
        m.ring("cover_trim", "chrome", [(r * .93, .012), (r * .90, .022), (r * .86, .024), (r * .88, .012)], (x + w * .2, 0, 0), (1, 0, 0), 28)
        m.lathe("hub_cap", "chrome", [(r * .36, .02), (r * .36, .05), (r * .26, .07), (r * .12, .075)], (x + w * .2, 0, 0), (1, 0, 0), 18)
        m.lathe("hub", "black", [(r * .3, -w * .5), (r * .3, w * .3)], (x, 0, 0), (1, 0, 0), 12)
    elif st in ("wire", "moto"):
        hr = .055 if st == "wire" else .035
        hx = w * .35 if st == "wire" else .05
        m.lathe("hub", "wheel" if st == "wire" else "steel", [(hr * .7, -hx * 1.2), (hr, -hx), (hr * .75, 0), (hr, hx), (hr * .7, hx * 1.2)], (x, 0, 0), (1, 0, 0), 14)
        n = 32 if st == "wire" else 28
        for k in range(n):
            a = 2 * math.pi * k / n
            e = (-1) ** k
            b = a + (.35 if k // 2 % 2 else -.35)
            m.tube("spoke", "wheel" if st == "wire" else "steel", [(x + e * hx, hr * .95 * math.cos(b), hr * .95 * math.sin(b)), (x, (r - .02) * math.cos(a), (r - .02) * math.sin(a))], .0035, 3)
        if st == "wire":
            m.lathe("hub_cap", "chrome", [(.052, -.01), (.052, .02), (.035, .035)], (x + hx * 1.2, 0, 0), (1, 0, 0), 14)
        else:
            m.lathe("brake_drum", "alu", [(.075, 0), (.088, .006), (.088, .034), (.075, .04)], (x - .06, 0, 0), (1, 0, 0), 18)
            for k in range(3):
                m.ring("drum_fin", "alu", [(.086, .008 + k * .01), (.096, .010 + k * .01), (.096, .013 + k * .01), (.086, .015 + k * .01)], (x - .06, 0, 0), (1, 0, 0), 18)
            m.lathe("wheel_spindle", "steel", [(.011, -.095), (.011, .095)], (x, 0, 0), (1, 0, 0), 6)
    elif st == "wd":
        disc(m, r - .015, x + w * .05, .04, 0, hub=.38)
        m.lathe("hub", "wheel", [(r * .40, -w * .4), (r * .40, .02), (r * .30, .05), (r * .22, .085), (r * .1, .09)], (x + w * .05, 0, 0), (1, 0, 0), 14)
        nuts(m, 12 if d > .85 else 8, r * .84, x + w * .05 - .004, .010)
        nuts(m, 6 if d > .85 else 5, r * .56, x + w * .05 + .002, .013)
    elif st in ("truck", "bus"):
        disc(m, r - .015, x + w * .18, .10 if not dual else -.05, 8, hr=(.62, .84), hw=.46)
        m.lathe("hub", "wheel", [(r * .42, -w * .6), (r * .42, .0), (r * .34, .03), (r * .27, .07), (r * .12, .08)], (x + w * .18 + (.04 if not dual else -.02), 0, 0), (1, 0, 0), 14)
        nuts(m, 8 if st == "truck" else 10, r * .52, x + w * .18 + (.0 if not dual else -.02), .014)
        if st == "bus" and not dual:
            m.ring("wheel_nut_ring", "chrome", [(r * .62, .055), (r * .68, .05), (r * .68, .062), (r * .62, .067)], (x + w * .18, 0, 0), (1, 0, 0), 24)
            for k in range(5):
                a = 2 * math.pi * k / 5
                m.beam("ring_stay", "chrome", (x + w * .18 + .06, r * .65 * math.cos(a), r * .65 * math.sin(a)), (x + w * .18 - .01, r * .78 * math.cos(a), r * .78 * math.sin(a)), .012, .008)
    elif st == "tractor":
        disc(m, r - .015, x + w * .02, .06, 0, hub=.3)
        m.lathe("hub", "cast", [(r * .34, -w * .45), (r * .34, .0), (r * .28, .04), (r * .15, .07)], (x + w * .02, 0, 0), (1, 0, 0), 14)
        nuts(m, 8, r * .5, x + w * .02 + .004, .014)
        for k in range(8):
            a = 2 * math.pi * (k + .5) / 8
            m.box("rim_lug", "wheel", 0, .001, 0, .001, 0, .001) if False else m.beam("rim_lug", "wheel", (x - .01, (r * .82) * math.cos(a), (r * .82) * math.sin(a)), (x - .01, (r - .008) * math.cos(a), (r - .008) * math.sin(a)), .05, .05, (1, 0, 0))
    return m.save()


if __name__ == "__main__":
    for i in sys.argv[1:] or W:
        print(i, build(i).stats())
