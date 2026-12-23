"""British passenger cars and the light vans, utilities and staff cars built on them. Dimensions in metres."""
import math
import numpy as np
from geo import Model, curve, lerp, spline
from kit import *

GREEN, SCC2, SCC15 = "#46502f", "#5b4a33", "#4a4b2f"
W = {}


def car(id_, **k):
    W[id_] = k


# id, wheelbase, overall length, width, height, paint ...
# zr: radiator face ahead of the front axle; bon: bonnet length to the windscreen foot; ov: front overhang to the bumper
car("gb_austin_seven", wb=1.905, L=3.12, W=1.29, H=1.57, wheel="gb_wheel_wire19", paint="#23405c", paint2="#17181a", doors=2, zr=.04, bon=.88, ov=.42, belt=.99,
    grille=dict(w=[(0, .17), (.6, .19), (.9, .17), (1, .10)], y=(.50, .93), prow=.05, rake=.06, bars="v", n=11, shell="paint", b=.035), lamps="stalk", spare="disc", tailx=.40, hw=.55)
car("gb_austin_8", wb=2.243, L=3.78, W=1.42, H=1.60, wheel="gb_wheel_easi17", paint="#1d1e21", doors=4, zr=.16, bon=1.02, ov=.55, belt=1.0,
    grille=dict(w=[(0, .13), (.5, .19), (.9, .20), (1, .12)], y=(.46, .95), prow=.09, rake=.12, bars="h", n=13, shell="paint", b=.03), lamps="pod", hw=.60)
car("gb_austin_10", wb=2.388, L=4.02, W=1.47, H=1.63, wheel="gb_wheel_easi16", paint="#4c1d22", doors=4, zr=.18, bon=1.08, ov=.57, belt=1.02,
    grille=dict(w=[(0, .13), (.5, .20), (.9, .21), (1, .13)], y=(.46, .98), prow=.10, rake=.13, bars="h", n=14, shell="paint", b=.03), lamps="pod", hw=.63, strip=True)
car("gb_austin_12", wb=2.642, L=4.34, W=1.70, H=1.68, wheel="gb_wheel_large16", paint="#1f2f28", doors=4, zr=.15, bon=1.16, ov=.62, belt=1.05,
    grille=dict(w=[(0, .15), (.5, .22), (.9, .24), (1, .15)], y=(.48, 1.03), prow=.09, rake=.11, bars="h", n=15, shell="paint", b=.035), lamps="pod", hw=.68, six=True)
car("gb_austin_a40", wb=2.350, L=3.89, W=1.55, H=1.63, wheel="gb_wheel_easi16", paint="#7d8a86", doors=4, zr=.42, bon=1.30, ov=.68, belt=1.03, style="post",
    grille=dict(w=[(0, .34), (.5, .30), (1, .20)], y=(.44, .84), prow=.06, rake=.03, bars="h", n=7, shell="chrome", b=.018), lamps="flush", hw=.68, bonw=.47)
car("gb_morris_8", wb=2.286, L=3.66, W=1.40, H=1.58, wheel="gb_wheel_easi17", paint="#1b2f4d", paint2="#17181a", doors=2, zr=.06, bon=1.02, ov=.46, belt=1.0,
    grille=dict(w=[(0, .17), (.6, .20), (.92, .20), (1, .14)], y=(.48, .97), prow=.05, rake=.05, bars="v", n=13, shell="chrome", b=.035), lamps="stalk", spare="disc", hw=.58)
car("gb_morris_10", wb=2.388, L=4.01, W=1.52, H=1.60, wheel="gb_wheel_easi17", paint="#2d4a35", paint2="#17181a", doors=4, zr=.14, bon=1.10, ov=.55, belt=1.01,
    grille=dict(w=[(0, .16), (.5, .21), (.9, .22), (1, .14)], y=(.47, .99), prow=.08, rake=.10, bars="v", n=15, shell="chrome", b=.03), lamps="stalk", hw=.63)
car("gb_morris_minor", wb=2.184, L=3.76, W=1.55, H=1.52, wheel="gb_wheel_small14", paint="#8a8f7c", doors=2, zr=.46, bon=1.20, ov=.62, belt=.93, style="post", sill=.27,
    grille=dict(w=[(0, .35), (.5, .33), (1, .24)], y=(.42, .64), prow=.06, rake=.02, bars="h", n=6, shell="paint", b=.03), lamps="grille", hw=.69, bonw=.50, round=True)
car("gb_ford_y", wb=2.286, L=3.58, W=1.40, H=1.60, wheel="gb_wheel_wire19", paint="#17181a", doors=2, zr=.10, bon=.98, ov=.42, belt=1.0,
    grille=dict(w=[(0, .06), (.35, .14), (.8, .20), (1, .15)], y=(.44, .97), prow=.09, rake=.13, bars="v", n=15, shell="paint", b=.03), lamps="stalk", spare="disc", hw=.57)
car("gb_ford_prefect", wb=2.388, L=3.95, W=1.45, H=1.61, wheel="gb_wheel_easi17", paint="#5a5146", paint2="#17181a", doors=4, zr=.20, bon=1.10, ov=.54, belt=1.02,
    grille=dict(w=[(0, .08), (.4, .15), (.85, .17), (1, .11)], y=(.46, .98), prow=.12, rake=.17, bars="v", n=11, shell="paint", b=.03), lamps="pod", hw=.61)
car("gb_ford_anglia", wb=2.286, L=3.87, W=1.44, H=1.60, wheel="gb_wheel_easi17", paint="#17181a", doors=2, zr=.16, bon=1.00, ov=.52, belt=1.01,
    grille=dict(w=[(0, .10), (.5, .17), (.9, .18), (1, .12)], y=(.46, .96), prow=.09, rake=.12, bars="v", n=13, shell="paint", b=.03), lamps="pod", hw=.60)
car("gb_hillman_minx", wb=2.337, L=3.96, W=1.54, H=1.60, wheel="gb_wheel_easi16", paint="#39414c", doors=4, zr=.24, bon=1.14, ov=.60, belt=1.0,
    grille=dict(w=[(0, .11), (.5, .19), (.85, .20), (1, .10)], y=(.46, .93), prow=.13, rake=.15, bars="h", n=15, shell="paint", b=.025), lamps="pod", hw=.65)
car("gb_standard_8", wb=2.108, L=3.53, W=1.42, H=1.52, wheel="gb_wheel_easi17", paint="#5c5b4d", doors=2, zr=.17, bon=.98, ov=.50, belt=.96,
    grille=dict(w=[(0, .10), (.5, .18), (.9, .21), (1, .15)], y=(.46, .92), prow=.10, rake=.12, bars="v", n=13, shell="paint", b=.025), lamps="pod", hw=.60)
car("gb_standard_vanguard", wb=2.388, L=4.22, W=1.75, H=1.63, wheel="gb_wheel_easi16", paint="#4d5d6b", doors=4, zr=.52, bon=1.32, ov=.78, belt=1.02, style="slab",
    grille=dict(w=[(0, .42), (.5, .40), (1, .34)], y=(.50, .78), prow=.07, rake=.02, bars="h", n=5, shell="chrome", b=.02), lamps="flush", hw=.80, bonw=.56, fast=True, six=True)
car("gb_rover_10", wb=2.680, L=4.24, W=1.56, H=1.60, wheel="gb_wheel_easi17", paint="#1f2430", doors=4, zr=.02, bon=1.18, ov=.52, belt=1.02,
    grille=dict(w=[(0, .20), (.7, .22), (.95, .21), (1, .16)], y=(.48, 1.02), prow=.03, rake=.03, bars="v", n=17, shell="chrome", b=.04), lamps="stalk", hw=.66, six=True)
car("gb_rover_p3", wb=2.807, L=4.37, W=1.65, H=1.61, wheel="gb_wheel_large16", paint="#3e4a45", doors=4, zr=.05, bon=1.24, ov=.60, belt=1.02,
    grille=dict(w=[(0, .20), (.7, .23), (.95, .22), (1, .17)], y=(.48, 1.03), prow=.04, rake=.04, bars="v", n=19, shell="chrome", b=.04), lamps="stalk", hw=.71, six=True)
car("gb_vauxhall_10", wb=2.388, L=3.95, W=1.55, H=1.60, wheel="gb_wheel_easi16", paint="#5b1f1c", doors=4, zr=.26, bon=1.14, ov=.58, belt=1.0,
    grille=dict(w=[(0, .12), (.5, .19), (.9, .20), (1, .13)], y=(.46, .93), prow=.13, rake=.14, bars="h", n=17, shell="paint", b=.025), lamps="pod", hw=.66, flutes=True)
car("gb_rolls_phantom_iii", wb=3.607, L=5.44, W=1.95, H=1.83, wheel="gb_wheel_rolls18", paint="#17181a", paint2="#4a1a20", doors=4, zr=.16, bon=1.62, ov=.72, belt=1.13, sill=.42,
    grille=dict(w=[(0, .24), (.9, .24), (.96, .235), (1, .22)], y=(.52, 1.16), prow=.0, rake=.0, bars="v", n=21, shell="chrome", b=.05, temple=True), lamps="stalk", lampr=.135, hw=.74,
    six=True, sidemount=True, division=True, seats7=True, lampstyle="chrome")
car("gb_bentley_mk6", wb=3.048, L=4.88, W=1.78, H=1.64, wheel="gb_wheel_rolls18", paint="#2f3a33", doors=4, zr=.10, bon=1.40, ov=.68, belt=1.04,
    grille=dict(w=[(0, .17), (.6, .24), (.92, .22), (1, .12)], y=(.50, 1.05), prow=.07, rake=.04, bars="v", n=19, shell="chrome", b=.045), lamps="pod", lampr=.115, hw=.76, lampstyle="chrome")
car("gb_wolseley_1885_police", wb=2.654, L=4.37, W=1.70, H=1.68, wheel="gb_wheel_large16", paint="#101113", doors=4, zr=.12, bon=1.22, ov=.60, belt=1.04,
    grille=dict(w=[(0, .20), (.6, .23), (.9, .22), (1, .13)], y=(.48, 1.03), prow=.06, rake=.06, bars="v", n=17, shell="chrome", b=.045), lamps="stalk", hw=.70, six=True, police=True)
car("gb_austin_fx3", wb=2.810, L=4.40, W=1.72, H=1.78, wheel="gb_wheel_large16", paint="#131416", doors=4, zr=.10, bon=1.16, ov=.55, belt=1.10,
    grille=dict(w=[(0, .20), (.6, .22), (.92, .21), (1, .14)], y=(.50, 1.05), prow=.05, rake=.05, bars="v", n=15, shell="chrome", b=.035), lamps="stalk", hw=.74, taxi=True, division=True, seats7=True)
car("gb_humber_snipe_staff", wb=2.896, L=4.45, W=1.79, H=1.70, wheel="gb_wheel_large16_wd", paint=GREEN, camo=(SCC2, 1.1, .56), doors=4, zr=.16, bon=1.30, ov=.62, belt=1.05,
    grille=dict(w=[(0, .14), (.5, .23), (.88, .25), (1, .15)], y=(.48, 1.03), prow=.12, rake=.12, bars="h", n=13, shell="paint", b=.03), lamps="pod", hw=.74, six=True, mil=True, chrome=False)
car("gb_ford_woa2", wb=2.896, L=4.39, W=1.90, H=1.80, wheel="gb_wheel_large16_wd", paint=GREEN, doors=4, zr=.30, bon=1.20, ov=.58, belt=1.14, sill=.44, body="estate",
    grille=dict(w=[(0, .16), (.5, .24), (.88, .25), (1, .17)], y=(.58, 1.10), prow=.12, rake=.10, bars="v", n=13, shell="paint", b=.03), lamps="pod", hw=.80, mil=True, chrome=False, lift=.06, six=True)
# light utilities ("Tillies"): saloon front, two-seat cab, steel body with a canvas tilt
car("gb_tilly_austin", wb=2.388, L=4.02, W=1.60, H=1.98, wheel="gb_wheel_easi17_wd", paint=GREEN, camo=(SCC2, 1.3, .57), doors=2, zr=.18, bon=1.08, ov=.52, belt=1.05, body="tilly",
    grille=dict(w=[(0, .13), (.5, .20), (.9, .21), (1, .13)], y=(.50, 1.0), prow=.10, rake=.13, bars="h", n=14, shell="paint", b=.03), lamps="pod", hw=.63, mil=True, chrome=False)
car("gb_tilly_hillman", wb=2.337, L=3.90, W=1.57, H=1.95, wheel="gb_wheel_easi17_wd", paint=SCC2, doors=2, zr=.24, bon=1.12, ov=.52, belt=1.03, body="tilly",
    grille=dict(w=[(0, .11), (.5, .19), (.85, .20), (1, .10)], y=(.50, .96), prow=.13, rake=.15, bars="h", n=11, shell="paint", b=.025), lamps="pod", hw=.63, mil=True, chrome=False, frame=True)
car("gb_tilly_morris", wb=2.388, L=4.04, W=1.60, H=1.98, wheel="gb_wheel_easi17_wd", paint=GREEN, doors=2, zr=.14, bon=1.10, ov=.52, belt=1.04, body="tilly",
    grille=dict(w=[(0, .16), (.5, .21), (.9, .22), (1, .14)], y=(.50, 1.01), prow=.08, rake=.10, bars="v", n=15, shell="paint", b=.03), lamps="stalk", hw=.63, mil=True, chrome=False)
car("gb_tilly_standard", wb=2.540, L=4.20, W=1.63, H=1.95, wheel="gb_wheel_easi17_wd", paint="#56606a", doors=2, zr=.17, bon=1.12, ov=.54, belt=1.03, body="tilly",
    grille=dict(w=[(0, .10), (.5, .19), (.9, .22), (1, .15)], y=(.50, .99), prow=.10, rake=.12, bars="v", n=13, shell="paint", b=.025), lamps="pod", hw=.64, mil=True, chrome=False, raf=True)
car("gb_austin_8_military", wb=2.243, L=3.78, W=1.42, H=1.62, wheel="gb_wheel_easi17_wd", paint=GREEN, doors=2, zr=.16, bon=1.02, ov=.52, belt=.98, body="tourer",
    grille=dict(w=[(0, .13), (.5, .19), (.9, .20), (1, .12)], y=(.48, .95), prow=.09, rake=.12, bars="h", n=13, shell="paint", b=.03), lamps="pod", hw=.60, mil=True, chrome=False)
car("gb_morris_z_van", wb=2.261, L=3.66, W=1.45, H=1.83, wheel="gb_wheel_easi17", paint="#a3171b", paint2="#17181a", doors=2, zr=.15, bon=1.00, ov=.46, belt=1.05, body="van",
    grille=dict(w=[(0, .14), (.5, .19), (.9, .20), (1, .13)], y=(.48, .96), prow=.07, rake=.09, bars="v", n=13, shell="paint", b=.03), lamps="stalk", hw=.62, sign=("ROYAL MAIL", "#a3171b", "#d9b64a"), chrome=False)
car("gb_austin_10_ambulance", wb=2.743, L=4.60, W=1.75, H=2.08, wheel="gb_wheel_large16", paint="#d8d2bd", paint2="#1d2a49", doors=2, zr=.15, bon=1.16, ov=.58, belt=1.12, body="van",
    grille=dict(w=[(0, .15), (.5, .22), (.9, .24), (1, .15)], y=(.48, 1.03), prow=.09, rake=.11, bars="h", n=15, shell="paint", b=.035), lamps="pod", hw=.76, sign=("AMBULANCE", "#d8d2bd", "#8a1a16"), ambulance=True)
car("gb_humber_fwd", wb=2.838, L=4.29, W=1.88, H=1.96, wheel="gb_wheel_large16_wd", paint=GREEN, camo=(SCC2, 1.1, .56), doors=4, zr=.34, bon=1.20, ov=.62, belt=1.22, sill=.50, body="estate",
    grille=dict(w=[(0, .22), (.5, .27), (.88, .28), (1, .20)], y=(.68, 1.18), prow=.07, rake=.07, bars="v", n=11, shell="paint", b=.03), lamps="pod", hw=.80, mil=True, chrome=False, lift=.12, six=True)


def grille(m, z, g, chrome):
    w = curve(g["w"])
    y0, y1 = g["y"]
    b = g["b"]
    prow, rake = g["prow"], g["rake"]

    def G(u, v, d=0.):
        a = abs(u)
        x = math.copysign(min(a, 1) * w(max(0, min(1, v))) + max(0, a - 1) * b, u)
        return x, y0 + (y1 - y0) * v, z - prow * min(a, 1.4) ** 1.7 - rake * max(0, v) ** 1.5 + d
    ref = (0, (y0 + y1) / 2, z - 6)
    us, vs = np.linspace(-1, 1, 9), np.linspace(0, 1, 7)
    m.sheet("radiator_core", "mesh", lambda u, v: G(u, v, -.03), us, vs, .06, ref=ref)
    dv = b / (y1 - y0)
    top = 1 + dv * (1.6 if g["shell"] == "chrome" else 1.2)
    sh = "chrome" if g["shell"] == "chrome" and chrome else "paint"
    m.sheet("radiator_shell", sh, lambda u, v: G(u, v, .012), sorted(set([-2, 2, *us])), sorted(set([-dv, top, *vs])), .16, [(-1, 1, 0, 1)], ref=ref)
    q = "chrome" if chrome else "paint"
    n = g["n"]
    if g["bars"] == "v":
        for k in range(n):
            u = -1 + 2 * (k + .5) / n
            m.tube("grille_bar", q, [G(u, v, .004) for v in np.linspace(-.01, 1.01, 6)], .0055, 4)
        m.tube("grille_centre", q, [G(0, v, .014) for v in np.linspace(-dv * .5, top, 7)], .010, 5)
    else:
        for k in range(n):
            v = (k + .5) / n
            m.tube("grille_bar", q, [G(u, v, .004) for u in np.linspace(-.995, .995, 7)], .0065, 4)
        m.tube("grille_centre", q, [G(0, v, .014) for v in np.linspace(-dv * .5, top, 7)], .013, 5)
    if g.get("temple"):
        zt = z + .012
        m.prism("radiator_pediment", "chrome", [(-w(1) - b, y1 + dv * .2), (w(1) + b, y1 + dv * .2), (0, y1 + .075)], "z", z - .14, zt + .01)
        m.lathe("mascot_base", "chrome", [(.022, 0), (.018, .02), (.008, .03)], (0, y1 + .068, z - .03), (0, 1, 0), 10)
        m.loft("mascot_figure", "chrome", [[(-.008, y1 + .095, z - .02), (.008, y1 + .095, z - .02), (.008, y1 + .095, z - .04), (-.008, y1 + .095, z - .04)],
                                           [(-.012, y1 + .14, z + .005), (.012, y1 + .14, z + .005), (.03, y1 + .15, z - .06), (-.03, y1 + .15, z - .06)],
                                           [(-.006, y1 + .175, z + .025), (.006, y1 + .175, z + .025), (.006, y1 + .175, z + .010), (-.006, y1 + .175, z + .010)]])
    elif not g.get("nocap"):
        m.lathe("badge", "chrome" if chrome else "paint", [(.020, 0), (.024, .006), (.012, .012)], G(0, top - dv * .7, .012), (0, 0, 1), 10)
    return G, top


def wheelhouse(m, s, z, y, R, x0, x1, mat="under", a0=-.25):
    """Inner arch above a wheel, closed towards the cabin."""
    a = np.linspace(-a0 * 0 + .0, math.pi, 9)
    m.sheet("wheel_arch", mat, lambda u, v: (s * lerp(x0, x1, v), max(y - .02, y + R * math.sin(u)), z + R * math.cos(u)), a, (0, 1), .015, ref=(s * (x0 + x1) / 2, y, z))
    poly = [(z + R * math.cos(t), max(y - .02, y + R * math.sin(t))) for t in a]
    m.prism("wheel_arch_wall", mat, poly, "x", s * x0, s * (x0 - .015))


def seatpos(m, x, y, z, ctrl, side_x, roof, zd=None):
    k = max(.72, min(1., (roof - .06 - y) / 1.24))
    d = dict(pos=[round(x, 4), round(y, 4), round(z, 4)], controller=ctrl, dismount=[round(math.copysign(side_x + .75, x if abs(x) > .05 else 1), 3), .3, round(z if zd is None else zd, 3)])
    if k < .995:
        d["scale"] = round(k, 3)
    m.layout.setdefault("seats", []).append(d)


def bumper(m, z, y, hw, mat, sweep=.10, h=.075, rear=False, over=True):
    d = -1 if rear else 1
    P = lambda u, v: (u * hw, y + (v - .5) * h, z - d * (sweep * abs(u) ** 2.2 + .012 * (2 * v - 1) ** 2))
    m.sheet("bumper_rear" if rear else "bumper_front", mat, P, np.linspace(-1, 1, 11), np.linspace(0, 1, 4), .012, ref=(0, y, z - d * 4))
    if over:
        for s in (1, -1):
            m.cbox("overrider", mat, s * hw * .52 - .02, s * hw * .52 + .02, y - .07, y + .08, z - d * .03 - .02, z - d * .03 + .035, .012)
    for s in (1, -1):
        m.beam("bumper_iron", "black", (s * .34, y, z - d * (.02 + sweep * (.34 / hw) ** 2.2)), (s * .34, y + .03, z - d * .30), .035, .02)


def build(id_):
    c = W[id_]
    m = Model(id_, c["paint"], c.get("paint2"), c.get("camo"), dirt=.42 if c.get("mil") else .22,
              mats={"seat": "#5a3a26" if not c.get("mil") else "#4a3f2a", "trim": "#7d6a4e" if not c.get("mil") else "#5a5136", "wood": "#5f3b20"})
    wb, L, Wd, H = c["wb"], c["L"], c["W"], c["H"]
    chrome = c.get("chrome", True)
    CH = "chrome" if chrome else "paint"
    mil, style, btype = c.get("mil"), c.get("style", "pre"), c.get("body", "saloon")
    dia = __import__("wheels_gb").W[c["wheel"]]["d"]
    r = dia / 2
    lift = c.get("lift", 0)
    zf, zb = wb / 2, -wb / 2
    zbump = zf + c["ov"]
    ztail = zbump - L + .06
    sill = c.get("sill", .31) + lift * .3
    belt, hw = c["belt"], c["hw"]
    zr = zf + c["zr"]
    zw0 = zr - c["bon"]
    rake = {"pre": .13, "post": .25, "slab": .30}[style] if btype != "estate" else .07
    zw1 = zw0 - rake
    trk = Wd - .22 - (0 if style == "pre" else .02)
    xr = hw - .10 if btype in ("saloon", "tilly", "tourer") else hw - .055
    g = c["grille"]
    top = g["y"][1] + g["b"]
    x_dr = RH * (hw * .50)
    six = c.get("six")
    B2 = "paint2" if c.get("paint2") else "paint"

    # ---- running gear
    yax = r
    fr = .37 + lift + (.03 if Wd > 1.6 else 0)
    chassis(m, ztail + .12, zr - .10, fr - .03, .324, .085, .05, 5, up=curve([(zb - .45, .02), (zb, .09), (zb + .55, 0), (zf - .4, 0), (zf, .05), (zf + .3, .04)]))
    axle(m, zf, yax, trk - .12, live=bool(c.get("lift")), r=.026)
    axle(m, zb, yax, trk - .12, live=True, r=.028)
    for s in (1, -1):
        leaf(m, s * .37, yax - .035 + (.0), zb, .42, .06)
        leaf(m, s * .37, yax - .035, zf, .36, .05)
        m.beam("shock_absorber", "black", (s * .37, yax + .02, zb + .10), (s * .355, fr + .10, zb + .20), .035, .035)
    drivetrain(m, zw0 + .45, zb, fr + .02, yax)
    exhaust(m, .22, fr - .10, zw0 + .5, ztail - .03, .02)
    m.cbox("fuel_tank", "black", -.30, .30, fr - .02, fr + .13, ztail + .16, ztail + .50, .03)

    # ---- bonnet, radiator, scuttle
    G, _ = grille(m, zr, g, chrome)
    gw = curve(g["w"])
    bw = c.get("bonw", gw(.6) + g["b"])
    zb0 = zr - g["rake"] * .6 - .13
    ybon = c.get("ybon", .44 + lift * .8)
    hwc = hw * .995
    if style == "pre":
        st = [(zb0, gw(.7) + g["b"] * .9, g["y"][0] - .01, top + .004, 3.2), (lerp(zb0, zw0, .45), lerp(bw, hwc, .30) + .01, ybon, lerp(top, belt, .35) + .01, 3.6),
              (zw0 + .20, lerp(bw, hwc, .86), ybon, belt + .015, 4.6)]
    else:
        st = [(zb0, bw * .86, .52, g["y"][1] + .035, 2.6), (zb0 - .18, bw * .97, .55, lerp(g["y"][1], belt, .62), 2.8), (lerp(zb0, zw0, .6), bw * 1.04, .55, belt - .02, 3.),
              (zw0 + .42, lerp(bw, hwc, .45), .55, belt - .004, 3.4), (zw0 + .20, hw * .97, .55, belt + .014, 4.6)]
        # front panel between the wings, carrying the radiator opening
        yn = g["y"][1] + .02
        m.sheet("front_panel", "paint", lambda u, v: (u * (Wd / 2 - .10), lerp(.36, yn - .06 * abs(u) ** 2, v), zr - .035 - .10 * abs(u) ** 2.2 - .05 * v), np.linspace(-1, 1, 9), np.linspace(0, 1, 4), .10,
                [(-(gw(.5) + g["b"]) / (Wd / 2 - .10), (gw(.5) + g["b"]) / (Wd / 2 - .10), max(0, (g["y"][0] - g["b"] - .36) / (yn - .36)), 1)], ref=(0, .6, zr - 6))
    bx = bonnet(m, st, hinge=CH if style == "pre" else None)
    if style == "pre":
        if c.get("flutes"):
            for s in (1, -1):
                m.beam("bonnet_flute", "chrome", (s * bx.hw(zb0) * .55, bx.top(zb0) - .02, zb0 + .02), (s * bx.hw(zw0 + .3) * .72, bx.top(zw0 + .3) - .035, zw0 + .3), .035, .025)
        louvres(m, bx, ybon + .13, lerp(ybon, bx.top(zw0 + .5), .62), zw0 + .30, zb0 - .22, 14 if L > 4.2 else 11)
    else:
        m.tube("bonnet_moulding", CH, [(0, bx.top(z) + .004, z) for z in np.linspace(zb0 - .02, zw0 + .22, 8)], .011, 5)
    if c.get("strip"):
        for s in (1, -1):
            m.tube("bonnet_strip", CH, [(s * (bx(ybon + .30, z) + .004), ybon + .30, z) for z in np.linspace(zb0 - .03, zw0 + .22, 7)], .008, 5)

    # ---- body shell
    yh = H - .055
    n_rear = {"saloon": 0}.get(btype, 1)
    crown = .055
    zdoor = [zw0 - .05]
    ndoor = c["doors"]
    zq = lerp(zw1, ztail, .50)
    if btype == "saloon":
        if style == "pre" or c.get("fast"):
            E = [(zw1, yh - .045, xr - .02), (zw1 - .25, yh - .012, xr), (lerp(zw1, ztail, .48), yh - .015, xr + .005), (lerp(zw1, ztail, .66), yh - .065, xr - .01), (lerp(zw1, ztail, .79), lerp(yh, belt, .50), xr - .015),
                 (lerp(zw1, ztail, .89), belt - .02, hw - .10), (ztail + .085, lerp(belt, sill, .45), hw - .12), (ztail + .02, sill + .05, hw - .14)]
        elif c.get("round"):
            E = [(zw1, yh - .045, xr - .03), (zw1 - .25, yh - .01, xr), (lerp(zw1, ztail, .30), yh - .02, xr), (lerp(zw1, ztail, .44), yh - .11, xr - .02), (lerp(zw1, ztail, .58), belt + .06, xr - .01),
                 (lerp(zw1, ztail, .72), belt - .07, hw - .12), (ztail + .20, belt - .22, hw - .13), (ztail + .04, .48, hw - .17), (ztail + .02, .34, hw - .18)]
        else:
            E = [(zw1, yh - .045, xr - .02), (zw1 - .25, yh - .01, xr), (lerp(zw1, ztail, .38), yh - .02, xr), (lerp(zw1, ztail, .50), yh - .10, xr - .02), (lerp(zw1, ztail, .60), belt + .07, xr - .02),
                 (lerp(zw1, ztail, .74), belt - .05, hw - .12), (ztail + .14, belt - .22, hw - .14), (ztail + .03, .48, hw - .17), (ztail + .01, .34, hw - .18)]
        bow = [.05, .03, 0, -.03, -.05, -.07, -.06, -.04, -.03]
        up = [crown + .02, crown, crown, crown * .95, crown * .8, crown * .8, crown * .5, .02, .01]
        C = [(z + bow[i], y + up[i]) for i, (z, y, x) in enumerate(E)]
        xbs = [(zw0 + .3, hwc), (zw0, hw), (lerp(zw0, ztail, .45), hw), (lerp(zw1, ztail, .78), hw - .04), (lerp(zw1, ztail, .89), hw - .10), (ztail, hw - .14)]
    else:
        ze = ztail if btype in ("van", "estate") else {"tilly": zw0 - 1.02, "tourer": ztail}[btype]
        hh = yh if btype != "tilly" else min(yh, belt + .62)
        E = [(zw1, hh - .045, xr - .02), (zw1 - .2, hh - .012, xr), (lerp(zw1, ze, .5), hh - .008, xr + .005), (ze, hh - .02, xr)]
        C = [(zw1 + .04, hh + .025), (zw1 - .2, hh + .045), (lerp(zw1, ze, .5), hh + .05), (ze, hh + .035)]
        xbs = [(zw0 + .3, hwc), (zw0, hw), (ze, hw)]
        if btype == "tourer":
            E = [(zw1, belt - .001, hw - .02), (lerp(zw1, ztail, .5), belt - .001, hw - .02), (lerp(zw1, ztail, .72), belt - .01, hw - .03), (lerp(zw1, ztail, .87), belt - .09, hw - .08), (ztail + .08, belt - .32, hw - .13), (ztail + .02, .38, hw - .16)]
            C = [(z - (0, 0, .02, .05, .06, .04)[i], y + (.002, .002, .03, .05, .04, .02)[i]) for i, (z, y, x) in enumerate(E)]
            xbs = [(zw0 + .3, hwc), (zw0, hw), (lerp(zw1, ztail, .72), hw), (ztail, hw - .16)]
    sh = Shell(m, zw0, zw1, belt, sill, xbs, E, C, tuck=.05 if style == "pre" else .03, lining="trim")
    # scuttle
    yfoot = ybon if style == "pre" else .55
    A = [(zw0 - .02, hw, sill, belt + .012), (zw0 + .10, lerp(bw, hwc, .93), sill, belt + .016), (zw0 + .215, lerp(bw, hwc, .86) if style == "pre" else hw * .97, sill if style != "pre" else sill, belt + .016)]
    fa = [curve([(q[0], q[i]) for q in A]) for i in (1, 2, 3)]

    def scut(u, v):
        z = lerp(zw0 + .215, zw0 - .02, u)
        n = lerp(4.6, 13., u)
        if v < .08 or v > .92:                      # straight legs below the bonnet line
            return fa[0](z) * (1 if v < .5 else -1), lerp(sill, yfoot, min(v, 1 - v) / .08), z
        a = math.pi * (v - .08) / .84
        return fa[0](z) * math.copysign(abs(math.cos(a)) ** (2 / n), math.cos(a)), yfoot + (fa[2](z) - yfoot) * abs(math.sin(a)) ** (2 / n), z
    m.sheet("scuttle", "paint", scut, np.linspace(0, 1, 4), [0, .04, *np.linspace(.08, .92, 17), .96, 1], .025, ref=(0, .7, zw0 + .1), inner="trim")
    m.box("bulkhead", "black", -hw * .86, hw * .86, sill, belt - .045, zw0 + .17, zw0 + .19)

    arch_r = r + .07
    lo_r = lambda z: max(sill, yax + math.sqrt(max(0, arch_r ** 2 - (z - zb) ** 2))) if abs(z - zb) < arch_r else sill
    hinge = c.get("hinge", "front")
    if btype == "saloon":
        z1 = zw0 - .055
        zlast = zb + arch_r + .03
        if ndoor == 2:
            zd = [(z1, max(zlast, z1 - 1.0))]
        else:
            mid = lerp(z1, min(zlast, z1 - 1.5), .5)
            zd = [(z1, mid + .03), (mid - .03, max(mid - .82, zlast - (.16 if six else .30)))]
        for s, k in SIDES:
            zft = zw1 - .055
            sh.upper("a_post", s, ((zw0 - .001, zw1 - .001), (z1, zft)))
            sh.lower("a_post_lower", s, zw0 - .018, z1, nv=4, nu=2)
            for i, (a, b) in enumerate(zd):
                lo = (lambda z: max(sill + .02, lo_r(z) + .012)) if i else sill + .02
                sh.door(s, f"{'fr'[i]}{k}" if ndoor == 4 else f"f{k}", a, b, lo, hinge if i == 0 else "front" if hinge == "front" else "rear", zft=zft if i == 0 else a, handle=CH)
            if ndoor == 4:
                sh.lower("b_post_lower", s, zd[0][1], zd[1][0], nv=3)
                sh.upper("b_post", s, (zd[0][1], zd[1][0]))
                m.box("trafficator", "amber", s * (sh.X(belt + .1, mid) + .001), s * (sh.X(belt + .1, mid) + .008), belt + .04, belt + .19, mid - .014, mid + .014)
            sh.side("sill_panel", s, (zw0, zd[-1][1] if zd[-1][1] > zlast else zlast), sill - .07, sill + .02, nv=2, lining=False)
            ze = zd[-1][1]
            # quarter light forward of the point where the roof comes down to the waist
            zq1 = min(ze - .05, max(q for q in np.linspace(ztail + .05, ze, 60) if sh.cant(q) - belt < .24) if sh.cant(ztail + .05) - belt < .24 else ztail)
            if (six or ndoor == 2) and ze - zq1 > .22:
                sh.lower("quarter_lower", s, ze, zq1, lo_r, nu=9)
                sh.upper("quarter_light", s, (ze, zq1), window=True, mz=.05)
            else:
                zq1 = ze
            sh.full("rear_quarter", s, zq1, ztail + .021, lo_r, nu=16)
            wheelhouse(m, s, zb, yax, arch_r + .002, hw - .30, hw - .045)
        yw1 = belt + .03 if style != "pre" else belt + .10
        yw0 = yw1 + (.23 if style == "pre" else .24)
        yw0 = min(yw0, yh - .08)
        sh.roof([(yw0, yw1, -.50 if style == "pre" else -.66, .50 if style == "pre" else .66)])
        sh.windscreen(split=style != "pre" and id_ in ("gb_morris_minor",), wipers=2)
        # boot lid outline and handle on the tail
        ul = sh.u_at(y=belt - .12)
        ud = sh.u_at(y=.47)
        q = [sh.roofP(u, v) for u, v in [(ul, v) for v in np.linspace(-.62, .62, 7)] + [(u, .62) for u in np.linspace(ul, ud, 6)[1:]] + [(ud, v) for v in np.linspace(.62, -.62, 7)[1:]] + [(u, -.62) for u in np.linspace(ud, ul, 6)[1:-1]]]
        m.tube("boot_lid_seam", "black", q, .006, 4, closed=True)
        p = sh.roofP(lerp(ul, ud, .55 if not c.get("spare") else .93), 0)
        m.tube("boot_handle", CH, [(-.05, p[1], p[2] + .004), (-.05, p[1], p[2] - .03), (.05, p[1], p[2] - .03), (.05, p[1], p[2] + .004)], .008, 6)
        if c.get("spare"):
            p = np.array(sh.roofP(lerp(ul, ud, .42), 0))
            nx = np.array(sh.roofP(lerp(ul, ud, .52), 0)) - np.array(sh.roofP(lerp(ul, ud, .32), 0))
            nr = np.array([0, nx[2], -nx[1]]); nr /= np.linalg.norm(nr)
            if nr[2] > 0:
                nr = -nr
            m.lathe("spare_wheel_cover", "paint", [(r * .90, -.06), (r * .98, .02), (r * .98, .10), (r * .90, .135), (r * .60, .145), (r * .2, .155)], p, nr, 24)
            m.ring("spare_cover_trim", CH, [(r * .985, .05), (r * 1.0, .05), (r * 1.0, .07), (r * .985, .07)], p, nr, 24)
        zdr = zd[0]
    else:
        z1 = zw0 - .055
        s_end = {"tilly": zw0 - 1.02, "van": zw0 - .98, "estate": None, "tourer": zw0 - .90}[btype]
        zft = zw1 - .055
        for s, k in SIDES:
            if btype != "tourer":
                sh.upper("a_post", s, ((zw0 - .001, zw1 - .001), (z1, zft)))
            sh.lower("a_post_lower", s, zw0 - .018, z1, nv=4, nu=2)
            if btype == "estate":
                zz = zb + arch_r + .02
                mid = lerp(z1, zz - .10, .5)
                sh.door(s, "f" + k, z1, mid + .03, sill + .02, zft=zft, handle=CH)
                sh.lower("b_post_lower", s, mid + .03, mid - .03, nv=3); sh.upper("b_post", s, (mid + .03, mid - .03))
                sh.door(s, "r" + k, mid - .03, zz - .12, lambda z: max(sill + .02, lo_r(z) + .012), handle=CH)
                sh.lower("quarter_lower", s, zz - .12, ztail, lo_r, nu=12)
                sh.upper("quarter_light", s, (zz - .12, ztail), window=True, mz=.09)
                sh.side("sill_panel", s, (zw0, zz), sill - .07, sill + .02, nv=2, lining=False)
                zdr = (z1, mid)
            else:
                sh.door(s, "f" + k, z1, s_end + (.06 if btype != "tourer" else 0), sill + .02, zft=zft, window=btype != "tourer", handle=CH)
                zdr = (z1, s_end + .06)
                sh.side("sill_panel", s, (zw0, max(s_end, zb + arch_r) if btype != "tilly" else s_end), sill - .07, sill + .02, nv=2, lining=False)
            if btype == "tilly":
                sh.lower("b_post_lower", s, s_end + .06, s_end, nv=3); sh.upper("b_post", s, (s_end + .06, s_end))
            if btype == "van":
                sh.full("van_side", s, s_end + .06, ztail, lo_r, nu=16)
                m.tube("van_moulding", B2, [(s * (sh.X(belt, z) + .004), belt, z) for z in np.linspace(s_end + .05, ztail + .02, 5)], .012, 5)
                if c.get("sign"):
                    m.decal(("text",) + c["sign"], (s * (sh.X(belt + .28, (s_end + ztail) / 2) + .012), belt + .27, (s_end + ztail) / 2), .95, .24, "x+" if s > 0 else "x-", .008)
            if btype == "tourer":
                sh.full("rear_quarter", s, s_end, ztail + .021, lo_r, nu=16)
                m.tube("cockpit_edge", "trim", [(s * (sh.X(belt - .002, z) - .012), belt + .002, z) for z in np.linspace(zw0 - .05, lerp(zw1, ztail, .70), 9)], .016, 6)
            if btype != "tilly":
                wheelhouse(m, s, zb, yax, arch_r + .002, hw - .32, hw - .045)
        if btype == "tourer":
            # open body: only the tail panel of the roof surface is used, behind the rear seat
            u0 = sh.u_at(z=lerp(zw1, ztail, .72))
            m.sheet("tail_panel", "paint", sh.roofP, np.linspace(u0, 1, 14), np.linspace(-1, 1, 11), .03, ref=(0, .5, ztail + .8), inner="trim")
            yt = H - .10
            P = lambda u, v: (u * lerp(hw - .03, hw - .06, v), lerp(belt - .04, yt, v), lerp(zw0 + .01, zw0 - .06, v))
            by = .035 / (yt - belt)
            m.sheet("windscreen_frame", "black", P, np.linspace(-1, 1, 5), (0, 1), .025, [(-1 + .05, 1 - .05, by + .06, 1 - by)], ref=(0, 1, zw0 - 3))
            m.group("window")
            m.sheet("windscreen_glass", "glass", lambda u, v: np.array(P(u, v)) + (0, 0, -.01), np.linspace(-.955, .955, 3), (by + .05, 1 - by + .01), .006, ref=(0, 1, zw0 - 3))
            m.into()
            wiper(m, np.array(P(-.45, .95)) + (0, 0, .01), np.array(P(-.3, .3)) + (0, 0, .01))
            # hood folded down behind the seats
            zh = lerp(zw1, ztail, .74)
            m.cbox("folded_hood", "canvas", -hw + .05, hw - .05, belt - .01, belt + .10, zh - .16, zh + .08, .045)
            for s in (1, -1):
                m.beam("hood_iron", "black", (s * (hw - .045), belt - .03, zh + .35), (s * (hw - .045), belt + .08, zh - .02), .018, .03)
                m.beam("hood_strap", "leather", (s * .3, belt - .005, zh + .088), (s * .3, belt + .105, zh - .04), .03, .012, (0, 0, 1))
        else:
            sh.roof((), gutter="paint")
            sh.windscreen(wipers=2)
        if btype == "tilly":
            sh.back(s_end, sill, [(-.32, .32, belt + .16, belt + .42)])
            utility_back(m, c, s_end - .035, ztail, Wd, H, zb, yax, arch_r, fr, sill)
        if btype in ("van", "estate"):
            yc = sh.cant(ztail)
            yb0 = sill
            w = [(-hw + .20, -.035, belt + .13, yc - .12), (.035, hw - .20, belt + .13, yc - .12)] if btype == "van" else [(-hw + .16, hw - .16, belt + .08, yc - .09)]
            sh.back(ztail, yb0, w, name="rear_doors")
            z = ztail
            if btype == "van":
                m.box("rear_door_seam", "black", -.008, .008, yb0 + .04, yc - .02, z - .004, z + .006)
                for s in (1, -1):
                    for y in (yb0 + .2, belt + .05, yc - .2):
                        m.box("rear_door_hinge", CH, s * (hw - .16), s * (hw - .03), y - .015, y + .015, z - .012, z + .004)
            else:
                m.box("tailgate_seam", "black", -hw + .06, hw - .06, belt - .008, belt + .004, z - .004, z + .006)
            m.tube("rear_handle", CH, [(.05, belt - .1, z + .005), (.05, belt - .1, z - .035), (.16, belt - .1, z - .035), (.16, belt - .1, z + .005)], .009, 6)
            if c.get("ambulance"):
                m.decal(("redcross",), (hw * .48, belt - .30, z - .008), .30, .30, "z-")
                m.decal(("text", "AMBULANCE", "#d8d2bd", "#8a1a16"), (0, sh.roofP(0, 0)[1] + .10, zw1 - .03), .80, .16, "z+")
                m.box("roof_sign", "white", -.42, .42, sh.roofP(.1, 0)[1] - .06, sh.roofP(0, 0)[1] + .20, zw1 - .10, zw1 - .034)

    # ---- floor and cabin fittings
    fl = fr + .055
    zfl = {"tilly": zw0 - 1.02}.get(btype, ztail + .06)
    m.box("floor_pan", "floor", -hw + .035, hw - .035, fl - .025, fl, max(zfl, zb + arch_r + .02), zw0 + .182)
    if btype != "tilly":
        m.box("boot_floor", "floor", -hw + .29, hw - .29, fl + .05, fl + .075, zfl, zb + arch_r + .06)
        m.box("floor_riser", "floor", -hw + .035, hw - .035, fl - .02, max(fl + .075, yax * 0 + fl + .075), zb + arch_r + .005, zb + arch_r + .035)
    for s in (1, -1):
        m.box("body_mount", "black", s * .32, s * (hw - .05), fr - .01, fl - .02, zw0 - .35, zw0 - .29)
        m.box("body_mount", "black", s * .32, s * (hw - .05), fr - .01, fl - .02, zw0 + .05, zw0 + .11)
    m.cbox("transmission_tunnel", "floor", -.10, .10, fl - .01, fl + .07, max(zfl, zb + arch_r + .02), zw0 + .18, .03)
    dy = belt - .015
    dashboard(m, hw - .085, dy, zw0 - .10, x_dr, mat="paint" if mil else "wood")
    # windscreen shelf between the dashboard and the scuttle
    m.box("dash_shelf", "trim", -hw + .09, hw - .09, dy - .03, dy - .002, zw0 - .04, zw0 + .02)
    sy = fl + (.25 if H < 1.75 else .30)
    zs = zw0 - .50
    steering_wheel(m, x_dr, min(dy - .015, sy + .30), zw0 - .30, 38 if H < 1.7 else 34, .20, .50, 3)
    pedals(m, x_dr, fl, zw0 + .08)
    gear_lever(m, .03, fl + .05, zw0 - .12, .30)
    roof = H - .04
    xs = hw - .06
    seat(m, -xs, -.045, sy, zs, .44, .48, base=fl)
    seat(m, .045, xs, sy, zs, .44, .48, base=fl)
    seatpos(m, x_dr, sy, zs - .25, True, Wd / 2, roof)
    seatpos(m, -x_dr, sy, zs - .25, False, Wd / 2, roof)
    if btype in ("saloon", "estate", "tourer"):
        zsr = max(zb + .10 + (.10 if ndoor == 2 else .02), zs - 1.55)
        zsr = min(zsr, zs - .80)
        sr = sy + .03
        if btype == "saloon":                       # keep the squab and shelf inside the tail
            fit = min(q for q in np.linspace(ztail + .05, zs, 120) if sh.cant(q) > sr + .53)
            zrear, squab, deep = max(zsr, fit + .60), .46, .44
            while zrear > zs - .72 and squab > .23:  # short cabins: a lower squab under the rear window instead of a bench in the front seats
                squab, deep = squab - .06, .38
                zrear = max(zsr, min(q for q in np.linspace(ztail + .05, zs, 120) if sh.cant(q) > sr + squab + .02) + .52)
            head = max(zrear - .23, fit + .17)
            zsr = zrear
        else:
            squab, deep, head = .46, .44, zsr - .23
        seat(m, -hw + .30 if hw < .7 else -hw + .24, hw - .30 if hw < .7 else hw - .24, sr, zsr, deep, squab, rake=.10, base=fl)
        m.box("rear_seat_base", "trim", -hw + .28, hw - .28, fl + .02, sr - .10, zsr - deep + .02, zsr - .04)
        xx = hw * .46 if hw < .75 else hw * .55
        for x in ((xx, -xx) if hw < .78 or btype == "tourer" else (xx, 0, -xx)):
            seatpos(m, x, sr, head, False, Wd / 2, roof - .02)
        if btype == "saloon":
            yp = sr + min(.40, squab - .02)
            zp0 = min(q for q in np.linspace(ztail + .03, zs, 160) if sh.cant(q) > yp + .06)
            if zsr - .56 - zp0 > .05 and squab > .4:
                xp = min(sh.X(yp, zp0), sh.X(yp, zsr - .5)) - .035
                m.box("parcel_shelf", "trim", -xp, xp, yp, yp + .02, zp0, zsr - .52)
        if c.get("seats7"):
            zj = (zs - .60 + zsr + .10) / 2 - .02
            for s in (1, -1):
                m.cbox("folding_seat", "seat", s * .14, s * .50, fl + .26, fl + .34, zj - .17, zj + .17, .03)
                m.beam("folding_seat_leg", "black", (s * .32, fl, zj), (s * .32, fl + .27, zj), .04, .04)
                seatpos(m, s * .32, fl + .35, zj, False, Wd / 2, roof)
        if c.get("division"):
            zp = zs - .64
            yt = sh.cant(zp)
            m.box("division_lower", "trim", -hw + .05, hw - .05, fl, belt - .02, zp - .03, zp)
            for s in (1, -1):
                m.box("division_post", "wood", s * (hw - .13), s * (hw - .09), belt - .02, yt - .01, zp - .03, zp)
            m.box("division_rail", "wood", -hw + .09, hw - .09, yt - .05, yt + .02, zp - .03, zp)
            m.group("window")
            m.box("division_glass", "glass", -hw + .125, hw - .125, belt - .03, yt - .045, zp - .018, zp - .012)
            m.into()
    m.layout["crates"] = [dict(pos=[0, round((fl + .30), 3), round(ztail + .38, 3)], part="boot")] if btype in ("saloon", "tourer") else \
        [dict(pos=[0, round(fl + .38, 3), round((ztail + (s_end if btype != "estate" else ztail + .9)) / 2, 3)], part="medical" if c.get("ambulance") else "utility")]
    if c.get("ambulance"):
        for s in (1, -1):
            m.cbox("stretcher", "canvas", s * .10, s * .60, fl + .24, fl + .31, ztail + .10, s_end - .10, .03)
            for z in (ztail + .3, s_end - .3):
                m.box("stretcher_leg", "steel", s * .33, s * .37, fl, fl + .25, z - .02, z + .02)
            seatpos(m, s * .35, fl + .32, (ztail + s_end) / 2, False, .3, H, ztail - .8)
    if btype == "van":
        sh2 = s_end + .02
        m.box("cab_partition", "trim", -hw + .035, hw - .035, fl, belt - .1, sh2 - .02, sh2)

    # ---- wings, running boards
    xo = Wd / 2
    R = r + .085
    yb = max(.30, sill - .02) + lift * .2
    WM = B2
    if style == "pre":
        zrb0, zrb1 = zf - R - .28, zb + R + .10
        fw = [(min(zf + R + .06, zbump - .07), yax + .02), (min(zf + R * .86, zbump - .10), yax + R * .62), (zf + .06, yax + R + .015), (zf - R * .72, yax + R * .70), (zf - R - .08, yax + R * .10), (zrb0, yb + .02)]
        wing(m, "front_wing", 1, fw, lambda u: 0, 0, WM) if False else None
        zc = curve([(0, zf + R), (.5, zf), (1, zrb0)])
        for s in (1, -1):
            P = wing(m, "front_wing", s, fw, lambda u: max(.16, (bx.hw(zc(u)) if zc(u) > zw0 + .22 else hw) - .035), lambda u: xo - (.05 * (1 - min(1, u / .18)) ** 2), WM, lip=[(0, .05), (.3, .13), (.75, .10), (1, .01)], crown=[(0, .0)][0][1] + .035, n=17)
            # inner valance closes the engine side
            m.sheet("wing_valance", "black", lambda u, v: (s * max(.17, bx.hw(lerp(zr - .10, zw0 + .20, u)) - .03), lerp(fr - .05, ybon + .06, v), lerp(zr - .10, zw0 + .20, u)), np.linspace(0, 1, 6), (0, 1), .012, ref=(0, .5, zf - .3))
            rw = [(zrb1 - .02, yb + .02), (zb + R + .01, yax + R * .30), (zb + R * .66, yax + R * .78), (zb - .04, yax + R + .02), (zb - R * .80, yax + R * .56), (max(ztail - .05, zb - R - .16), yax - .06)]
            wing(m, "rear_wing", s, rw, hw - .13 if btype != "tilly" else hw - .10, lambda u: xo - .02 - .03 * u, WM, lip=[(0, .01), (.3, .12), (.7, .13), (1, .05)], crown=.03, n=15)
            m.box("running_board", WM, s * (hw - .06), s * (xo - .01), yb - .015, yb + .018, zrb1 - .03, zrb0 + .01)
            for k in range(5):
                x = lerp(hw + .02, xo - .035, k / 4)
                m.box("running_board_rib", "rubber", s * (x - .006), s * (x + .006), yb + .017, yb + .024, zrb1 + .02, zrb0 - .04)
            for z in (lerp(zrb0, zrb1, .15), lerp(zrb0, zrb1, .85)):
                m.beam("board_bracket", "black", (s * .33, fr - .05, z), (s * (xo - .06), yb - .02, z), .04, .02)
            m.sheet("sill_valance", WM, lambda u, v: (s * (sh.X(sill, zw0) * .985 - .012), lerp(yb - .01, sill + .01, v), lerp(zrb0 + .02, zrb1 - .02, u)), (0, .5, 1), (0, 1), .012, ref=(0, .3, 0))
    else:
        slab = style == "slab"
        zend = zdr[0] - (.06 if slab else .62)
        ye = belt - .17 if not slab else belt - .06
        zc = curve([(0, zf + R), (.5, zf), (1, zend)])
        yt = belt - (.10 if slab else .13)
        fw = [(zr - .055, .40), (zr + .0, yt - .19), (zf + .20, yt - .02), (zf - .15, yt + .005), (lerp(zf - .15, zend, .6), lerp(yt, ye, .5) + .02), (zend, ye)]
        qf = spline(fw, 19)
        yp = lambda u: float(np.interp(u * 18, np.arange(19), qf[:, 1])) - .02
        rw = [(zb + R + (.16 if not slab else .10), ye - .03), (zb + .22, ye + .015), (zb - .10, ye - .02), (zb - R, ye - .15), (ztail + .07, .46)]
        flank = .20 if slab else .16
        for s in (1, -1):
            wing(m, "front_wing", s, fw, lambda u: max(.26, min(bx(min(bx.top(zc(u)) - .03, yp(u)), zc(u)), hw) - .06) if u < .62 else hw - .07, lambda u: xo - .06 * (1 - min(1, u / .22)) ** 2 - (0 if slab else (xo - hw - .012) * max(0, (u - .62) / .38) ** 1.4), WM,
                 lip=[(0, .05), (.25, flank), (.62, flank), (1, .10 if slab else .05)], crown=.02, n=19, skirt=.45)
            wing(m, "rear_wing", s, rw, hw - .13, lambda u: xo - .02 - (xo - hw - .03) * (1 - min(1, u / .28)) ** 1.4 - .03 * u, WM, lip=[(0, .05), (.25, .17), (.75, .17), (1, .05)], crown=.02, n=17, skirt=.45)
            # flank between the front wheel opening and the door
            zq0, zq1 = zf - R + .04, zw0 + .02
            m.sheet("front_flank", "paint", lambda u, v: (s * lerp(xo - .03, hw + .004, u ** 1.2), lerp(sill - .06, belt - .17, v), lerp(zq0, zq1, u)), np.linspace(0, 1, 6), np.linspace(0, 1, 5), .02, ref=(0, .5, zf - .5))
            m.box("sill_board", WM, s * (hw - .06), s * (hw + .015), sill - .09, sill - .03, zb + R - .02, zf - R + .05)
            m.sheet("inner_wing", "black", lambda u, v: (s * .46, lerp(fr - .05, belt - .2, v), lerp(zr - .12, zw0 + .194, u)), (0, .5, 1), (0, 1), .012, ref=(0, .5, zf - .3))
        m.box("front_valance", "black", -.45, .45, fr - .02, .40, zr - .14, zr - .06)

    # ---- lamps
    lr = c.get("lampr", .095)
    LC = "chrome" if c.get("lampstyle") == "chrome" or (chrome and c["lamps"] == "stalk") else "paint"
    mask = bool(mil)
    for s in (1, -1):
        if c["lamps"] == "stalk":
            x = gw(.7) + g["b"] + lr + .075
            y = lerp(*g["y"], .72)
            headlamp(m, s, (s * x, y, zr + .02), lr, body=LC, stand=(s * (gw(.6) + g["b"] - .02), y - .12, zr - .14), rim=CH, hood=mask and s < 0)
        elif c["lamps"] == "pod":
            x = (gw(.6) + g["b"] + xo) / 2 + .015
            y = yax + R - .015 + lift * .4
            headlamp(m, s, (s * x, y, zf + R * .72 + .06), lr, depth=lr * 3.1, body=WM if LC != "chrome" else "chrome", rim=CH, hood=mask and s < 0)
        elif c["lamps"] == "flush":
            headlamp(m, s, (s * (xo - .20), belt - .29, zr + .035), lr, depth=.16, body="paint", rim=CH)
        else:
            headlamp(m, s, (s * .40, .53, zr + .02), .078, depth=.12, body="paint", rim=CH)
        # side lamps
        y = yax + R + (.03 if style == "pre" else 0)
        if style == "pre":
            m.lathe("side_lamp", CH, [(.012, -.07), (.026, -.03), (.028, 0)], (s * (xo - .10), yax + R + .035, zf + .06), (0, 0, 1), 10)
            m.lathe("side_lamp_lens", "lens", [(.025, 0), (.018, .012)], (s * (xo - .10), yax + R + .035, zf + .06), (0, 0, 1), 10)
        else:
            m.lathe("side_lamp", CH, [(.036, -.05), (.036, .01)], (s * (xo - .20), belt - .43, zr + .015), (0, 0, 1), 10)
            m.lathe("side_lamp_lens", "lens", [(.030, .008), (.02, .022)], (s * (xo - .20), belt - .43, zr + .015), (0, 0, 1), 10)
        if btype in ("van", "estate"):
            tail_lamp(m, s, (s * (hw - .09), belt - .22, ztail - .03), .03)
        elif btype == "tilly":
            tail_lamp(m, s, (s * (Wd / 2 - .18), .66, ztail - .03), .03)
        else:
            zt = min(ztail - .02, zb - R - .13) + (.02 if style == "pre" else 0)
            zt = max(ztail - .03, zt)
            m.beam("tail_lamp_bracket", "black", (s * (hw - .30), .50, ztail + .10), (s * (hw - .12), .50, zt + .02), .05, .05)
            tail_lamp(m, s, (s * (hw - .12), .52, zt), .032)
    hwb = xo - .04
    bump = "chrome" if chrome else "paint"
    ybmp = .42 + lift
    bumper(m, zbump - .012, ybmp, hwb, bump, .10 if style == "pre" else .13, .07 if style == "pre" else .10)
    for s in (1, -1):
        m.beam("dumb_iron", "black", (s * .33, fr, zr - .12), (s * .33, ybmp + .02, zbump - .24), .05, .07)
        m.beam("rear_dumb_iron", "black", (s * .33, fr + .01, ztail + .16), (s * .33, ybmp + .02, ztail + .0), .05, .06)
    bumper(m, ztail - .10, ybmp, hwb - .04, bump, .09, .07 if style == "pre" else .10, rear=True, over=not mil)
    for s in (1, -1):
        m.beam("rear_bumper_iron", "black", (s * .33, ybmp, ztail + .02), (s * .33, ybmp, ztail - .085 + .02), .04, .03)
    reg = registration(id_, mil)
    if c.get("raf"):
        reg = "RAF 61243"
    m.box("plate_bracket", "black", -.20, .20, ybmp + .03, ybmp + .05, zbump - .03, zbump - .005)
    plate(m, reg, (0, ybmp + .105, zbump + .0), "z+")
    pz = ztail - .105
    m.box("plate_bracket", "black", -.20, .20, ybmp + .03, ybmp + .05, pz - .005, pz + .035)
    plate(m, reg, (0, ybmp + .105, pz - .002), "z-")
    if btype != "tourer":
        mirror(m, RH, (RH * sh.X(belt + .1, zw0 - .02), belt + .06, zw0 - .02), .13, .06, .045, CH if chrome else "black")
        if mil or L > 4.2:
            mirror(m, -RH, (-RH * sh.X(belt + .1, zw0 - .02), belt + .06, zw0 - .02), .13, .06, .045, CH if chrome else "black")
    m.lathe("horn", "black", [(.018, -.10), (.02, -.04), (.05, .02), (.052, .025)], (.20, .47 + lift, zr - .02 - g["prow"]), (0, 0, 1), 10)
    m.beam("horn_bracket", "black", (.20, .47 + lift, zr - .08 - g["prow"]), (.31, .40 + lift, zr - .16 - g["prow"]), .02, .02)

    # ---- special fittings
    if c.get("sidemount"):
        for s in (1, -1):
            p = (s * (xo - .13), .72, zw0 + .52)
            m.ring("spare_tyre", "rubber", [(r * .62, -.08), (r * .85, -.09), (r * .97, -.06), (r * .97, .06), (r * .85, .09), (r * .62, .08)], p, (s, 0, 0), 22)
            m.lathe("spare_disc", B2, [(r * .63, -.07), (r * .63, .05), (r * .3, .075)], p, (s, 0, 0), 22)
            m.beam("spare_clamp", "black", (s * (xo - .42), .72, zw0 + .52), (s * (xo - .18), .72, zw0 + .52), .08, .08)
    if c.get("police"):
        m.lathe("police_bell", "chrome", [(.02, -.02), (.075, .0), (.08, .05), (.055, .085), (.02, .095)], (-.30, ybmp + .13, zbump - .11), (0, 0, 1), 16)
        m.beam("bell_bracket", "black", (-.30, ybmp + .02, zbump - .10), (-.30, ybmp + .13, zbump - .12), .04, .03)
        y = sh.roofP(.12, 0)[1]
        zz = sh.roofP(.12, 0)[2]
        m.cbox("police_sign", "white", -.24, .24, y - .02, y + .13, zz - .05, zz + .05, .02)
        for d, n in ((.052, "z+"), (-.052, "z-")):
            m.decal(("text", "POLICE", "#e6e4da", "#17233f"), (0, y + .06, zz + d), .42, .11, n)
        m.layout["siren"] = [0, round(y + .1, 3), round(zz, 3)]
    if c.get("taxi"):
        y = sh.roofP(.04, 0)[1]
        zz = sh.roofP(.04, 0)[2]
        m.cbox("taxi_sign", "amber", -.13, .13, y - .02, y + .09, zz - .03, zz + .04, .015)
        m.decal(("text", "TAXI", "#d98a1c", "#141414"), (0, y + .035, zz + .042), .22, .075, "z+")
        m.box("fare_meter", "black", .16, .30, dy + .0, dy + .12, zw0 - .13, zw0 - .06)
        m.decal(("text", "FOR HIRE", "#1a1a1a", "#d8c25a"), (.23, dy + .06, zw0 - .132), .12, .05, "z-")
    if mil and btype in ("saloon", "estate"):
        for s in (1, -1):
            m.beam("roof_rail", "paint", (s * (xr - .10), sh.roofP(.2, .8)[1] + .03, zw1 - .35), (s * (xr - .10), sh.roofP(.2, .8)[1] + .03, zw1 - 1.15), .03, .02)
            for z in (-.38, -.75, -1.12):
                m.beam("roof_rail_foot", "paint", (s * (xr - .10), sh.roofP(.2, .8)[1] - .06, zw1 + z), (s * (xr - .10), sh.roofP(.2, .8)[1] + .03, zw1 + z), .03, .02)
    if mil:
        for s in (1, -1):
            if btype != "tourer":
                pass
            yy = belt - .28
            zz = (zdr[0] + zdr[1]) / 2 - .1
            if c.get("raf"):
                m.group(f"$door_f{'l' if s > 0 else 'r'}")
                m.decal(("raf",), (s * (sh.X(yy, zz) + .004), yy, zz), .22, .22, "x+" if s > 0 else "x-", .004)
                m.into()
        m.decal(("star",), (0, bx.top(zw0 + .5) + .008, zw0 + .5), .30, .30, "y+", .008) if c.get("camo") and btype != "tilly" else None
    if mil:
        tow_hitch(m, ybmp - .0 + .02, ztail - .02)

    x0 = trk / 2
    m.layout.update(kind="car" if btype in ("saloon", "tourer") else "car", wheel=c["wheel"],
                    wheels=[dict(pos=[round(s * x0, 4), round(yax, 4), round(z, 4)], steer=z > 0, mirror=s < 0) for z in (zf, zb) for s in (1, -1)],
                    engine=[0, round(fr + .25, 3), round(zf - .25, 3)], barrels=[],
                    body=[[0, .72, round(z, 3), round(Wd * .92, 3), .85] for z in np.linspace(ztail + .5, zr - .45, 3)] + ([[0, round(H - .35, 3), round(lerp(zw1, ztail, .45), 3), round(hw * 1.7, 3), .60]] if btype != "tourer" else []))
    if btype in ("saloon", "van", "estate", "tilly"):
        m.layout["closed"] = [0, round(belt + .15, 3), round(zs - .25, 3)]
    return m.save()


def utility_back(m, c, z1, z0, Wd, H, zb, yax, R, fr, sill):
    """Steel cargo body with a canvas tilt over hoops, as fitted to the light utilities."""
    fl = fr + .13
    x = Wd / 2 - .05
    top = 1.12
    m.box("bed_floor", "wood", -x + .02, x - .02, fl - .03, fl, z0 + .02, z1)
    for s in (1, -1):
        for zz in (z1 - .12, zb + R + .02, z0 + .12):
            m.box("bed_bearer", "black", s * .30, s * (x - .06), fr, fl - .028, zz - .03, zz + .03)
    for s in (1, -1):
        def lo(z):
            return max(fl - .06, yax + math.sqrt(max(0, R * R - (z - zb) ** 2))) if abs(z - zb) < R else fl - .06
        m.sheet("bed_side", "paint", lambda u, v: (s * x, lerp(lo(lerp(z1, z0, u)), top, v), lerp(z1, z0, u)), np.linspace(0, 1, 15), (0, .5, 1), .022, ref=(0, .8, zb))
        for k in range(4):
            zz = lerp(z1 - .06, z0 + .06, k / 3)
            m.box("bed_stake", "paint", s * (x - .001), s * (x + .018), lo(zz) + .02, top, zz - .02, zz + .02)
        m.box("bed_rail", "paint", s * (x - .03), s * (x + .022), top - .01, top + .025, z0, z1)
        m.box("bed_bench", "wood", s * (x - .33), s * (x - .03), fl + .30, fl + .33, z0 + .12, z1 - .12)
        for zz in (z0 + .2, z1 - .2):
            m.box("bench_leg", "black", s * (x - .31), s * (x - .28), fl, fl + .30, zz - .015, zz + .015)
    m.box("headboard", "paint", -x + .005, x - .005, fl - .03, top, z1 - .025, z1)
    m.box("tailgate", "paint", -x + .02, x - .02, fl - .04, top - .02, z0, z0 + .025)
    for s in (1, -1):
        m.box("tailgate_strap", "paint", s * .42 - .02, s * .42 + .02, fl - .04, top - .02, z0 - .014, z0 + .002)
        m.tube("tailgate_chain", "steel", [(s * (x - .02), top + .01, z0 + .03), (s * (x - .03), top - .12, z0 - .02), (s * (x - .08), top - .2, z0 - .012)], .006, 4)
    tilt(m, x - .004, top + .02, H, z0 + .01, z1 - .01, 4, front=True)
    for zz in (lerp(z0, z1, .3), lerp(z0, z1, .7)):
        for s in (1, -1):
            seatpos(m, s * (x - .22), fl + .34, zz, False, .35, H + .1, z0 - .8)


def tilt(m, x, y0, y1, z0, z1, hoops=4, front=False, flap=.55, sag=.018, mat="canvas"):
    """Canvas cover over hoops: slightly slack between them, open at the rear above rolled flaps."""
    n = 2 * (hoops - 1) + 1
    q = superarch(x, y0, y1, 5., 13)

    def P(u, v):
        k = u * (n - 1)
        d = sag * math.sin(math.pi * ((k / 2) % 1)) ** 2
        i = v * 12; j = min(11, int(i)); f = i - j
        a, b = lerp(q[j][0], q[j + 1][0], f), lerp(q[j][1], q[j + 1][1], f)
        c = np.array([a, b - (y0 + y1) / 2]); c = c / (np.linalg.norm(c) + 1e-9)
        return a - c[0] * d, b - max(0, c[1]) * d, lerp(z0, z1, u)
    m.sheet("canvas_tilt", mat, P, np.linspace(0, 1, n), np.linspace(0, 1, 13), .012, ref=(0, (y0 + y1) / 2, (z0 + z1) / 2))
    for k in range(hoops):
        z = lerp(z0 + .03, z1 - .03, k / (hoops - 1))
        m.tube("tilt_hoop", "wood", [(a * (1 - .022 / x), y0 - .03 + (b - y0) * (1 - (.018 + sag * .0) / (y1 - y0)), z) for a, b in q], .012, 4)
    for s in (1, -1):
        for k in range(4):
            z = lerp(z0 + .1, z1 - .1, k / 3)
            m.box("tilt_rope", "rope", s * (x - .002), s * (x + .0125), y0 - .12, y0 + .10, z - .006, z + .006)
    m.tube("rolled_flap", mat, [(-x * .80, y1 - .055, z0 + .03), (0, y1 - .045, z0 + .03), (x * .80, y1 - .055, z0 + .03)], .038, 8)
    if front:
        m.prism("tilt_front", mat, [(a * .995, b - .003) for a, b in q], "z", z1 - .018, z1 - .004)
