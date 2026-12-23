"""British, imported and Canadian Military Pattern lorries: chassis, cabs and working bodies. Dimensions in metres."""
import math
import numpy as np
from geo import curve, lerp, spline, superarch
from kit import *
from cars_gb import tilt, wheelhouse, seatpos, GREEN, SCC2, SCC15
import wheels_gb

BLUEGREY = "#56636d"
W = {}


def truck(id_, **k):
    W[id_] = k


# cab: bonnet | fc (forward control) | cmp ; open: canvas-topped cab with half doors. rear: axle positions behind the front axle
MIL = dict(mil=True, paint=GREEN)
truck("gb_bedford_mw", wb=[2.51], L=4.37, W=1.98, H=2.28, wheel="gb_wheel_truck16", cab="bonnet", open=True, snub=True, nose=.42, bon=.86, yf=.98, body="gs", tilt=2.28, seats=4, **MIL)
truck("gb_bedford_oy", wb=[3.99], L=6.22, W=2.18, H=3.05, wheel="gb_wheel_wd20", cab="bonnet", snub=True, nose=.48, bon=1.12, yf=1.24, body="gs", tilt=3.05, seats=6, camo=(SCC2, .7, .55), **MIL)
truck("gb_bedford_ox", wb=[2.82], L=5.10, W=2.16, H=2.75, wheel="gb_wheel_wd20", cab="bonnet", snub=True, nose=.48, bon=1.12, yf=1.24, body="gs", tilt=2.75, seats=4, **MIL)
truck("gb_bedford_ql", wb=[3.63], L=5.99, W=2.26, H=3.00, wheel="gb_wheel_wd20", cab="fc", nose=.86, yf=1.26, body="gs", tilt=3.0, seats=6, awd=True, camo=("#2c2d2a", .75, .58), slope=.10, grillew=.36, **MIL)
truck("gb_bedford_ql_ambulance", wb=[3.63], L=5.99, W=2.26, H=2.95, wheel="gb_wheel_wd20", cab="fc", nose=.86, yf=1.26, body="ambulance", awd=True, slope=.10, grillew=.36, **MIL)
truck("gb_austin_k2", wb=[3.40], L=5.55, W=2.20, H=2.78, wheel="gb_wheel_truck20", rear="gb_wheel_truck20_dual", cab="bonnet", nose=.30, bon=1.18, yf=1.06, body="canteen", paint="#4a5b6b", paint2="#23282d", sign=("NAAFI", "#4a5b6b", "#e6e1cf"), civ=True)
truck("gb_austin_k2y", wb=[3.40], L=5.49, W=2.26, H=2.79, wheel="gb_wheel_truck20", rear="gb_wheel_truck20_dual", cab="bonnet", open=True, nose=.30, bon=1.18, yf=1.02, body="ambulance", pass_through=True, **MIL)
truck("gb_austin_k3", wb=[4.01], L=6.45, W=2.18, H=3.02, wheel="gb_wheel_truck20", rear="gb_wheel_truck20_dual", cab="bonnet", nose=.30, bon=1.18, yf=1.10, body="gs", tilt=3.02, seats=6, **MIL)
truck("gb_austin_k5", wb=[3.66], L=5.99, W=2.21, H=3.02, wheel="gb_wheel_wd20", cab="fc", nose=.70, yf=1.26, body="gs", tilt=3.02, seats=6, awd=True, slope=.03, grillew=.40, bars="v", **MIL)
truck("gb_morris_cs8", wb=[2.49], L=4.22, W=1.93, H=2.10, wheel="gb_wheel_truck16", cab="bonnet", open=True, nose=.22, bon=1.02, yf=.98, body="gs", tilt=2.10, seats=4, round=True, paint="#a08a5c", mil=True)
truck("gb_morris_c4", wb=[2.74], L=4.48, W=1.98, H=2.18, wheel="gb_wheel_truck16", cab="bonnet", open=True, nose=.24, bon=1.04, yf=.98, body="gs", tilt=2.18, seats=4, round=True, camo=(SCC2, .9, .56), **MIL)
truck("gb_morris_c8", wb=[2.49], L=4.49, W=2.21, H=2.26, wheel="gb_wheel_wd20", cab="fat", nose=.40, bon=.92, yf=1.0, body="none", seats=4, awd=True, **MIL)
truck("gb_fordson_wot2", wb=[2.69], L=4.50, W=2.00, H=2.28, wheel="gb_wheel_truck16", cab="bonnet", open=True, snub=True, nose=.46, bon=.80, yf=.98, body="gs", tilt=2.28, seats=4, **MIL)
truck("gb_fordson_wot6", wb=[3.64], L=6.07, W=2.28, H=3.15, wheel="gb_wheel_wd20", cab="fc", nose=.78, yf=1.28, body="gs", tilt=3.15, seats=6, awd=True, slope=.06, grillew=.42, bars="v", camo=(SCC2, .7, .56), **MIL)
truck("gb_fordson_wot8", wb=[2.95], L=5.10, W=2.28, H=2.85, wheel="gb_wheel_wd20", cab="fc", nose=.78, yf=1.28, body="gs", tilt=2.85, seats=4, awd=True, slope=.06, grillew=.42, bars="v", **MIL)
truck("gb_leyland_retriever", wb=[3.35, 4.57], L=6.95, W=2.26, H=3.12, wheel="gb_wheel_truck20", cab="bonnet", open=True, nose=.18, bon=.92, yf=1.20, body="gs", tilt=3.12, seats=6, tall=True, **MIL)
truck("gb_retriever_workshop", wb=[3.35, 4.57], L=6.95, W=2.26, H=3.15, wheel="gb_wheel_truck20", cab="bonnet", open=True, nose=.18, bon=.92, yf=1.20, body="workshop", tall=True, camo=(SCC2, .7, .56), **MIL)
truck("gb_leyland_hippo", wb=[4.27, 5.64], L=8.31, W=2.46, H=3.33, wheel="gb_wheel_heavy20", rear="gb_wheel_heavy20_dual", cab="fc", nose=.98, yf=1.30, body="gs", tilt=3.33, seats=6, slope=.05, grillew=.40, bars="v", **MIL)
truck("gb_aec_matador", wb=[3.84], L=6.32, W=2.39, H=3.10, wheel="gb_wheel_scammell", cab="fc", nose=.96, yf=1.40, body="gun", seats=6, awd=True, slope=.02, grillew=.34, bars="v", camo=("#2c2d2a", .75, .58), **MIL)
truck("gb_aec_marshal", wb=[3.50, 4.72], L=6.90, W=2.29, H=3.05, wheel="gb_wheel_heavy20", cab="fc", open=True, nose=.72, yf=1.28, body="gs", tilt=3.05, seats=6, slope=.0, grillew=.34, bars="v", **MIL)
truck("gb_scammell_r100", wb=[3.05, 4.37], L=6.28, W=2.59, H=2.97, wheel="gb_wheel_scammell", cab="bonnet", nose=.38, bon=1.45, yf=1.42, body="gun", seats=6, tall=True, tower=True, narrow=True, **MIL)
truck("gb_scammell_pioneer", wb=[3.05, 4.37], L=6.17, W=2.59, H=2.87, wheel="gb_wheel_scammell", cab="bonnet", nose=.38, bon=1.45, yf=1.36, body="recovery", tall=True, tower=True, narrow=True, camo=(SCC2, .7, .55), **MIL)
truck("gb_albion_by5", wb=[3.40, 4.62], L=6.75, W=2.26, H=3.15, wheel="gb_wheel_truck20", cab="fc", open=True, nose=.74, yf=1.22, body="gs", tilt=3.15, seats=6, slope=.0, grillew=.36, bars="v", **MIL)
truck("gb_crossley_q", wb=[3.50], L=6.25, W=2.29, H=3.05, wheel="gb_wheel_wd20", cab="fc", nose=.90, yf=1.28, body="gs", tilt=3.05, seats=6, awd=True, slope=.04, grillew=.38, bars="v", paint=BLUEGREY, mil=True, raf=True)
truck("gb_foden_dg", wb=[3.90], L=6.95, W=2.29, H=2.62, wheel="gb_wheel_heavy20_civ", rear="gb_wheel_heavy20_civ_dual", cab="fc", nose=.88, yf=1.22, body="drop", paint="#7a1f1c", paint2="#1b1c1e", slope=.0, grillew=.36, bars="v", chrome=True, sign=("FODEN", "#7a1f1c", "#d9b64a"), civ=True)
truck("gb_foden_dg6", wb=[4.20, 5.56], L=8.20, W=2.29, H=2.62, wheel="gb_wheel_heavy20_civ", rear="gb_wheel_heavy20_civ_dual", cab="fc", nose=.88, yf=1.22, body="flat", paint="#24402c", paint2="#1b1c1e", slope=.0, grillew=.36, bars="v", chrome=True, sign=("FODEN", "#24402c", "#d9b64a"), civ=True)
# civilian and specialised
BED = dict(cab="bonnet", nose=.50, bon=1.22, round=True, civ=True, chrome=True, wheel="gb_wheel_truck20_civ", rear="gb_wheel_truck20_civ_dual")
truck("gb_bedford_o", wb=[3.99], L=6.45, W=2.18, H=2.20, yf=1.08, body="drop", paint="#28496b", paint2="#17181a", **BED)
truck("gb_bedford_o_tipper", wb=[2.82], L=5.00, W=2.13, H=2.20, yf=1.16, body="tipper", paint="#8a2a1c", paint2="#17181a", **BED)
truck("gb_bedford_o_van", wb=[3.99], L=6.45, W=2.18, H=2.95, yf=1.08, body="van", paint="#2d4a35", paint2="#17181a", sign=("CARRIERS LTD", "#2d4a35", "#e2d4a0"), **BED)
truck("gb_bedford_o_fridge", wb=[3.99], L=6.45, W=2.18, H=3.00, yf=1.08, body="fridge", paint="#d9d5c4", paint2="#28496b", sign=("CHILLED MEAT", "#d9d5c4", "#28496b"), **BED)
truck("gb_bedford_oy_tanker", wb=[3.99], L=6.22, W=2.18, H=2.45, wheel="gb_wheel_wd20", cab="bonnet", snub=True, nose=.48, bon=1.12, yf=1.20, body="tanker", sign=("PETROL", GREEN, "#e6e1cf"), **MIL)
truck("gb_aec_refueller", wb=[3.75, 5.05], L=7.55, W=2.41, H=2.85, wheel="gb_wheel_heavy20", rear="gb_wheel_heavy20", cab="fc", nose=.96, yf=1.30, body="tanker", big=True, awd=True, slope=.0, grillew=.34, bars="v", paint=BLUEGREY, mil=True, raf=True, sign=("100 OCTANE", BLUEGREY, "#e6e1cf"))
truck("gb_austin_k4_fire", wb=[3.40], L=6.30, W=2.18, H=2.75, wheel="gb_wheel_truck20_civ", rear="gb_wheel_truck20_civ_dual", cab="bonnet", nose=.30, bon=1.18, yf=1.00, body="fire", paint="#6b7072", paint2="#2b2d2e", civ=True, sign=("N F S", "#6b7072", "#a81a14"), seats=4)
truck("gb_dennis_light4", wb=[3.35], L=6.10, W=2.05, H=2.60, wheel="gb_wheel_truck20_civ", rear="gb_wheel_truck20_civ_dual", cab="bonnet", nose=.16, bon=1.25, yf=1.00, body="fire", paint="#a5181a", paint2="#a5181a", civ=True, chrome=True, sign=("FIRE BRIGADE", "#a5181a", "#d9b64a"), seats=4)
# Canadian Military Pattern
CMP = dict(cab="cmp", mil=True, nose=.62, wheel="gb_wheel_cmp16", awd=True)
truck("gb_cmp_chevrolet_c8", wb=[2.57], L=4.22, W=2.11, H=2.18, yf=1.0, body="gs", tilt=2.18, seats=4, paint=GREEN, **dict(CMP, awd=False))
truck("gb_cmp_chevrolet_c15", wb=[2.57], L=4.34, W=2.13, H=2.28, yf=1.04, body="gs", tilt=2.28, seats=4, paint=GREEN, camo=(SCC2, .8, .56), **CMP)
truck("gb_cmp_chevrolet_c30", wb=[3.40], L=5.20, W=2.13, H=2.90, yf=1.22, body="gs", tilt=2.90, seats=6, paint=GREEN, **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_chevrolet_c60", wb=[4.01], L=6.20, W=2.28, H=3.02, yf=1.24, body="gs", tilt=3.02, seats=6, paint=GREEN, **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_ford_f15", wb=[2.57], L=4.30, W=2.13, H=2.28, yf=1.04, body="gs", tilt=2.28, seats=4, paint="#a08a5c", ford=True, **dict(CMP, awd=False))
truck("gb_cmp_ford_f30", wb=[3.40], L=5.18, W=2.13, H=2.95, yf=1.22, body="gs", tilt=2.95, seats=6, paint=GREEN, ford=True, **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_ford_f60", wb=[4.01], L=6.20, W=2.28, H=3.02, yf=1.24, body="gs", tilt=3.02, seats=6, paint=GREEN, camo=("#2c2d2a", .75, .58), ford=True, **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_ambulance", wb=[3.40], L=5.55, W=2.20, H=2.85, yf=1.18, body="ambulance", paint=GREEN, **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_hup", wb=[2.57], L=4.30, W=2.13, H=2.24, yf=1.0, body="hup", paint=GREEN, seats=4, **CMP)
truck("gb_cmp_petrol_tanker", wb=[4.01], L=6.10, W=2.20, H=2.40, yf=1.20, body="tanker", paint=GREEN, ford=True, sign=("PETROL", GREEN, "#e6e1cf"), **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_wrecker", wb=[4.01], L=6.30, W=2.28, H=2.75, yf=1.22, body="recovery", paint=GREEN, **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_australian_blitz", wb=[4.01], L=6.20, W=2.29, H=2.35, yf=1.24, body="flat", tray=True, paint="#4e5230", ford=True, **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_australian_ambulance", wb=[3.40], L=5.45, W=2.18, H=2.80, yf=1.18, body="ambulance", paint="#4e5230", canvas_side=True, **dict(CMP, wheel="gb_wheel_cmp20"))
truck("gb_cmp_indian_f60", wb=[4.01], L=6.25, W=2.30, H=3.05, yf=1.24, body="gs", tilt=3.05, seats=6, slat=True, paint="#a08a5c", ford=True, **dict(CMP, wheel="gb_wheel_cmp20"))


# ---------------------------------------------------------------- bodies
def planks(m, name, s, x, y0, y1, z0, z1, n, mat="wood", t=.03):
    for k in range(n):
        a, b = lerp(y0, y1, k / n), lerp(y0, y1, (k + 1) / n)
        m.box(name, mat, s * (x - t), s * x, a + .004, b - .004, z0, z1)
    m.box(name + "_back", "paint", s * (x - t + .004), s * (x - .006), y0, y1, z0 + .002, z1 - .002)


def bed(m, c, z1, z0, yf, hw, yfr, side=.52, mat="paint", tail=True, floor="wood", cross=True, slat=False):
    m.box("bed_floor", floor, -hw + .03, hw - .03, yf - .04, yf, z0 + .02, z1 - .02)
    for s in (1, -1):
        m.box("bed_long_sill", "wood", s * .386, s * .478, yfr, yf - .075, z0 + .03, z1 - .04)
        m.box("bed_side_rave", "paint", s * (hw - .045), s * hw, yf - .11, yf + .02, z0, z1)
    n = max(4, int((z1 - z0) / .55))
    for k in range(n):
        z = lerp(z0 + .06, z1 - .06, k / (n - 1))
        m.box("bed_cross_bearer", "paint", -hw + .037, hw - .037, yf - .112, yf - .033, z - .035, z + .035)
    m.box("bed_front_rave", "paint", -hw + .04, hw - .04, yf - .11, yf + .02, z1 - .03, z1)
    m.box("bed_rear_rave", "paint", -hw + .04, hw - .04, yf - .11, yf + .02, z0, z0 + .03)
    if side:
        yt = yf + side
        bays = max(2, round((z1 - z0) / 1.1))
        for s in (1, -1):
            for b in range(bays):
                a0, a1 = lerp(z0 + .05, z1 - .05, b / bays), lerp(z0 + .05, z1 - .05, (b + 1) / bays)
                if slat:
                    for k in range(3):
                        y = yf + .05 + k * (side - .1) / 2.4
                        m.box("bed_slat", "wood", s * (hw - .035), s * (hw - .008), y, y + .10, a0 + .02, a1 - .02)
                else:
                    planks(m, "bed_side_board", s, hw - .008, yf + .022, yt, a0 + .012, a1 - .012, 3, mat)
                for z in (a0 + .22, a1 - .22):
                    m.box("side_strap", "black", s * (hw - .010), s * (hw + .003), yf - .06, yt - .02, z - .02, z + .02)
                    m.tube("side_hinge", "black", [(s * hw, yf + .005, z - .035), (s * hw, yf + .005, z + .035)], .014, 6)
            for b in range(bays + 1):
                z = lerp(z0 + .05, z1 - .05, b / bays)
                m.box("bed_post", "paint", s * (hw - .05), s * (hw + .006), yf - .02, yt + .02, z - .025, z + .025)
                if 0 < b < bays:
                    m.beam("side_catch", "steel", (s * (hw + .012), yt - .03, z - .05), (s * (hw + .012), yt - .03, z + .05), .012, .022)
        for zz, nm in ((z1 - .03, "headboard"), (z0 + .005, "tailboard")):
            if nm == "tailboard" and not tail:
                continue
            for k in range(3):
                a, b = lerp(yf + .022, yt, k / 3), lerp(yf + .022, yt, (k + 1) / 3)
                m.box(nm, mat, -hw + .055, hw - .055, a + .004, b - .004, zz, zz + .03)
            m.box(nm + "_core", "paint", -hw + .058, hw - .058, yf + .02, yt, zz + .006, zz + .024)
            for x in (-.55, 0, .55):
                m.box(nm + "_strap", "black", x - .022, x + .022, yf - .05, yt - .02, zz - .008 if nm == "tailboard" else zz + .022, zz + .008 if nm == "tailboard" else zz + .038)
        for s in (1, -1):
            m.tube("tail_chain", "steel", [(s * (hw - .06), yt, z0 + .04), (s * (hw - .08), yt - .16, z0 - .025), (s * (hw - .14), yt - .26, z0 - .008)], .007, 4)


def bench_seats(m, z1, z0, yf, hw, n, Wd, roof):
    per = n // 2
    for s in (1, -1):
        for k in range(3):
            m.box("bench_slat", "wood", s * (hw - .42 + k * .12), s * (hw - .42 + k * .12 + .095), yf + .40, yf + .43, z0 + .25, z1 - .15)
        for z in np.linspace(z0 + .32, z1 - .22, per + 1):
            m.box("bench_leg", "paint", s * (hw - .40), s * (hw - .37), yf, yf + .40, z - .02, z + .02)
            m.box("bench_bearer", "paint", s * (hw - .43), s * (hw - .03), yf + .365, yf + .40, z - .018, z + .018)
        for k in range(per):
            z = lerp(z0 + .30, z1 - .20, (k + .5) / per)
            seatpos(m, s * (hw - .25), yf + .44, z, False, .3, roof, z0 - .8)


def boxbody(m, z1, z0, yf, hw, H, round_=.10, windows=(), door="double", mat="paint", rear_win=True, lining="trim", front_open=None):
    """Panelled van body with framed roof; windows: (z0, z1, y0, y1) on both sides."""
    yt = H - .10
    for s in (1, -1):
        hs = [((z1 - b) / (z1 - z0), (z1 - a) / (z1 - z0), (c - yf) / (yt - yf), (d - yf) / (yt - yf)) for a, b, c, d in windows]
        m.sheet("body_side", mat, lambda u, v: (s * (hw - .02 * v), lerp(yf, yt, v), lerp(z1, z0, u)), np.linspace(0, 1, 3), (0, .35, 1), .035, hs, ref=(0, yf + .8, (z0 + z1) / 2), inner=lining)
        for a, b, c, d in windows:
            m.group("window")
            m.box("body_window", "glass", s * (hw - .030), s * (hw - .024), c - .01, d + .01, a - .01, b + .01)
            m.into()
            for y in (c, d):
                m.box("window_bead", "black", s * (hw - .02), s * (hw + .006), y - .012, y + .012, a - .015, b + .015)
        for y in (yf + .03, lerp(yf, yt, .42)):
            m.box("body_waist_rail", mat, s * (hw - .012), s * (hw + .012), y - .02, y + .02, z0 + .01, z1 - .01)
        n = max(2, int((z1 - z0) / .8))
        for k in range(n + 1):
            z = lerp(z0 + .02, z1 - .02, k / n)
            if not any(a - .03 < z < b + .03 for a, b, *_ in windows):
                m.box("body_pillar", mat, s * (hw - .015), s * (hw + .008), yf, yt - .02, z - .02, z + .02)
    q = [(x, y) for x, y in superarch(hw - .015, yt - .10, H, 4., 13)]
    m.loft("body_roof", "paint", [[(x, y, z) for x, y in q + [(-(hw - .05), yt - .10), (hw - .05, yt - .10)]] for z in (z0 - .015, z1 + .015)]) if False else \
        m.sheet("body_roof", "paint", lambda u, v: (np.interp(v * 12, range(13), [p[0] for p in q]), np.interp(v * 12, range(13), [p[1] for p in q]), lerp(z1 + .012, z0 - .012, u)), (0, .5, 1), np.linspace(0, 1, 13), .03, ref=(0, yf, (z0 + z1) / 2), inner=lining)
    for s in (1, -1):
        m.tube("body_gutter", mat, [(s * (hw - .012), yt - .03, z0 - .01), (s * (hw - .012), yt - .03, z1 + .01)], .014, 5)
    arch = [(x * .985, y - .012) for x, y in q]
    prof = [(-(hw - .03), yf), (hw - .03, yf)] + arch
    # front wall, with an optional opening into the cab
    if front_open:
        a, b = front_open
        m.prism("body_front", mat, [(hw - .03, yf), (hw - .03, yt - .05)] + arch[1:7] + [(0, b), (a, b), (a, yf)], "z", z1 - .035, z1)
        m.prism("body_front", mat, [(-(hw - .03), yf), (-(hw - .03), yt - .05)] + arch[-2:5:-1] + [(0, b), (-a, b), (-a, yf)], "z", z1 - .035, z1)
    else:
        m.prism("body_front", mat, prof, "z", z1 - .035, z1)
    if door == "double":
        for s in (1, -1):
            poly = [(s * .008, yf + .02), (s * (hw - .10), yf + .02), (s * (hw - .10), yt - .02)] + [(s * .008, yt - .02)]
            k = (yt - yf)
            wa, wb = yf + k * .58, yf + k * .86
            x0, x1 = .008, hw - .10
            hl = [((.10) / (x1 - x0), 1 - .10 / (x1 - x0), (wa - yf - .02) / (k - .04), (wb - yf - .02) / (k - .04))] if rear_win else []
            m.sheet("rear_door", mat, lambda u, v: (s * lerp(x0, x1, u), lerp(yf + .02, yt - .02, v), z0 - .002), (0, 1), (0, 1), .035, hl, ref=(0, yf + 1, z0 + 4), inner=lining)
            if rear_win:
                m.group("window")
                m.box("rear_door_glass", "glass", s * (x0 + .09), s * (x1 - .09), wa - .01, wb + .01, z0 + .014, z0 + .020)
                m.into()
            for y in (yf + .25, yf + k * .5, yt - .22):
                m.box("rear_door_strap", "black", s * (x1 - .28), s * (x1 + .03), y - .018, y + .018, z0 - .012, z0 + .002)
        m.box("rear_door_stile", mat, -.03, .03, yf + .025, yt - .025, z0 - .014, z0 - .001)
        m.tube("rear_door_handle", "steel", [(.06, yf + .75, z0), (.06, yf + .75, z0 - .04), (.18, yf + .75, z0 - .04), (.18, yf + .75, z0)], .010, 6)
        for s in (1, -1):
            m.box("rear_frame", mat, s * (hw - .105), s * (hw - .012), yf, yt - .02, z0 - .001, z0 + .04)
        m.prism("rear_header", mat, [(-(hw - .03), yt - .025), (hw - .03, yt - .025)] + arch[1:-1], "z", z0 - .001, z0 + .035)


def mudguard(m, s, x, z, y, r, w, a0=15, a1=165, mat="paint", stay=None):
    A = np.radians(np.linspace(a0, a1, 9))
    m.sheet("rear_mudguard", mat, lambda u, v: (s * (x + (v - .5) * w), y + r * math.sin(u), z + r * math.cos(u)), A, (0, 1), .012, ref=(s * x, y, z))
    if stay is not None:
        for a in (a0 + 15, a1 - 15):
            t = math.radians(a)
            m.beam("mudguard_stay", "black", (s * stay, y + r * math.sin(t) * .98, z + r * math.cos(t) * .98), (s * (x + w * .3), y + r * math.sin(t) * .98, z + r * math.cos(t) * .98), .025, .025)


def wheel_static(m, p, d, w, axis=(1, 0, 0), name="spare", rim="paint"):
    r = d / 2
    m.ring(name + "_tyre", "rubber", [(r * .58, -w * .42), (r * .82, -w * .5), (r * .97, -w * .38), (r, 0), (r * .97, w * .38), (r * .82, w * .5), (r * .58, w * .42)], p, axis, 22)
    m.lathe(name + "_wheel", rim, [(r * .59, -w * .3), (r * .59, w * .2), (r * .50, w * .1), (r * .30, w * .12), (r * .2, w * .28)], p, axis, 22)


def body_gs(m, c, z1, z0, yf, hw, yfr):
    top = c["tilt"]
    small = hw < 1.03
    side = .46 if small else .60
    bed(m, c, z1, z0, yf, hw, yfr, side, "paint", slat=c.get("slat"))
    n = max(4, round((z1 - z0) / .62))
    tilt(m, hw - .014, yf + side + .01, top, z0 + .03, z1 - .03, n, front=True)
    bench_seats(m, z1, z0, yf, hw, c.get("seats", 4), c["W"], top)
    m.layout["crates"].append(dict(pos=[0, round(yf + .42, 3), round((z0 + z1) / 2, 3)], part="truck" if not small else "utility"))


def body_drop(m, c, z1, z0, yf, hw, yfr):
    bed(m, c, z1, z0, yf, hw, yfr, .46, "paint")
    m.box("cab_rack", "wood", -hw + .05, hw - .05, yf + .52, yf + .60, z1 - .03, z1 - .0)
    for x in (-hw + .1, 0, hw - .1):
        m.box("cab_rack_post", "wood", x - .03, x + .03, yf + .44, yf + .60, z1 + .0, z1 + .03)
    # part load, lashed down
    for i, (x, z) in enumerate(((-.45, .6), (.45, .6), (-.45, 1.35), (.42, 1.4))):
        m.box("packing_case", "wood", x - .34, x + .34, yf + .003, yf + .46, z1 - z - .30, z1 - z + .30)
        for dz in (-.22, .22):
            m.box("case_batten", "tan", x - .35, x + .35, yf + .001, yf + .47, z1 - z + dz - .03, z1 - z + dz + .03)
    m.layout["crates"].append(dict(pos=[0, round(yf + .42, 3), round(z0 + .8, 3)], part="truck"))
    if z1 - z0 > 3.4:
        m.layout["crates"].append(dict(pos=[0, round(yf + .42, 3), round(z0 + 2.2, 3)], part="truck"))


def body_flat(m, c, z1, z0, yf, hw, yfr):
    bed(m, c, z1, z0, yf, hw, yfr, .30 if c.get("tray") else 0, "wood", slat=False)
    yt = yf + .62
    for k in range(0 if c.get("tray") else 4):
        m.box("headboard_plank", "wood", -hw + .04, hw - .04, yf + .02 + k * .15, yf + .155 + k * .15, z1 - .02, z1 + .012)
    for x in (-hw + .08, -.35, .35, hw - .08):
        m.box("headboard_post", "paint", x - .03, x + .03, yf - .03, yt + .02, z1 + .010, z1 + .05)
    if not c.get("tray"):
        for s in (1, -1):
            for z in np.linspace(z0 + .3, z1 - .4, 6):
                m.tube("rope_hook", "steel", [(s * (hw - .01), yf - .05, z), (s * (hw + .03), yf - .07, z), (s * (hw + .03), yf - .03, z)], .009, 5)
        for i, z in enumerate((z1 - .75, z1 - 1.75)):                           # sheeted load
            m.cbox("sheeted_load", "canvas", -hw + .18, hw - .18, yf, yf + .85, z - .46, z + .46, .12)
            for dz in (-.25, .25):
                m.tube("load_rope", "rope", [(-hw + .02, yf - .04, z + dz), (-hw + .17, yf + .72, z + dz), (-hw + .32, yf + .86, z + dz), (hw - .32, yf + .86, z + dz), (hw - .17, yf + .72, z + dz), (hw - .02, yf - .04, z + dz)], .010, 5)
    m.layout["crates"].append(dict(pos=[0, round(yf + .42, 3), round(z0 + .8, 3)], part="truck"))
    if z1 - z0 > 3.2:
        m.layout["crates"].append(dict(pos=[0, round(yf + .42, 3), round(z0 + 2.1, 3)], part="truck"))


def body_tipper(m, c, z1, z0, yf, hw, yfr):
    hw = hw - .04
    for s in (1, -1):
        m.box("subframe", "black", s * .36, s * .46, yfr, yf - .095, z0 + .1, z1 - .05)
        m.group("$tip", (0, yf - .10, z0 + .10))
        m.box("tipper_runner", "paint2", s * .36, s * .46, yf - .10, yf - .02, z0 + .02, z1 - .03)
        m.sheet("tipper_side", "paint", lambda u, v: (s * (hw - .06 + .06 * v), lerp(yf - .02, yf + .62, v), lerp(z1, z0, u)), (0, 1), (0, 1), .025, ref=(0, yf + .3, (z0 + z1) / 2))
        for z in np.linspace(z0 + .08, z1 - .08, 6):
            m.beam("tipper_rib", "paint", (s * (hw - .045), yf - .02, z), (s * (hw + .015), yf + .62, z), .05, .05, (0, 0, 1))
        m.box("tipper_top_rail", "paint", s * (hw - .03), s * (hw + .03), yf + .60, yf + .66, z0, z1)
        m.into()
        m.tube("tipper_hinge", "steel", [(s * .34, yf - .10, z0 + .10), (s * .48, yf - .10, z0 + .10)], .03, 8)
    m.group("$tip", (0, yf - .10, z0 + .10))
    m.box("tipper_floor", "steel", -hw + .05, hw - .05, yf - .03, yf, z0 + .01, z1 - .01)
    m.box("tipper_headboard", "paint", -hw + .03, hw - .03, yf - .02, yf + .95, z1 - .03, z1)
    m.box("tipper_tailboard", "paint", -hw + .05, hw - .05, yf + .01, yf + .60, z0 - .012, z0 + .018)
    m.into()
    m.layout["tip"] = dict(obj="$tip", center=[0, round(yf - .10, 4), round(z0 + .10, 4)], deg=-42)
    m.lathe("tipping_ram", "steel", [(.09, 0), (.09, .30), (.06, .31), (.06, .38)], (0, yfr - .16, z1 - .55), (0, 1, 0), 12)
    m.box("ram_cradle", "black", -.38, .38, yfr - .20, yfr - .13, z1 - .62, z1 - .48)
    # half load of ballast
    n, k = 9, 7
    rng = np.random.default_rng(4)
    hgt = rng.random((n, k)) * .06
    P = lambda u, v: ((v - .5) * 2 * (hw - .075), yf + .16 + .20 * math.sin(math.pi * u) * math.sin(math.pi * v) + hgt[int(round(u * 8)), int(round(v * 6))], lerp(z0 + .06, z1 - .05, u))
    m.group("$tip", (0, yf - .10, z0 + .10))
    m.sheet("ballast", "sand", P, np.linspace(0, 1, n), np.linspace(0, 1, k), .14, ref=(0, yf - 5, 0))
    m.into()
    m.layout["crates"].append(dict(pos=[0, round(yf + .45, 3), round((z0 + z1) / 2, 3)], part="truck"))


def body_van(m, c, z1, z0, yf, hw, yfr, fridge=False):
    bed(m, c, z1, z0, yf, hw, yfr, 0, floor="floor")
    boxbody(m, z1, z0, yf, hw, c["H"], rear_win=False)
    for s in (1, -1):
        m.decal(("text",) + c["sign"], (s * (hw + .010), yf + 1.18, (z0 + z1) / 2), 1.9, .40, "x+" if s > 0 else "x-", .006)
        m.box("body_stripe", "paint2", s * (hw - .01), s * (hw + .009), yf + .10, yf + .22, z0 + .02, z1 - .02)
    if fridge:
        for s in (1, -1):
            for x in (.45,):
                m.lathe("roof_ice_hatch", "paint", [(.22, -.06), (.22, .03), (.18, .05)], (s * x, c["H"] - .02, lerp(z0, z1, .7)), (0, 1, 0), 14)
        m.cbox("ventilator", "paint", -.18, .18, c["H"] - .03, c["H"] + .09, lerp(z0, z1, .3) - .2, lerp(z0, z1, .3) + .2, .03)
        for s in (1, -1):
            for z in np.linspace(z0 + .4, z1 - .3, 5):
                m.tube("meat_rail_hook", "steel", [(s * .35, c["H"] - .20, z), (s * .35, c["H"] - .34, z), (s * .39, c["H"] - .38, z)], .007, 4)
            m.tube("meat_rail", "steel", [(s * .35, c["H"] - .20, z0 + .1), (s * .35, c["H"] - .20, z1 - .1)], .014, 6)
            for z in np.linspace(z0 + .3, z1 - .3, 3):
                m.box("meat_rail_hanger", "steel", s * .35 - .012, s * .35 + .012, c["H"] - .21, c["H"] - .02, z - .015, z + .015)
        for y in (yf + .3, yf + .75, yf + 1.2):
            m.box("insulated_door_clamp", "steel", -.10, .10, y - .02, y + .02, z0 - .035, z0 - .004)
    m.layout["crates"] += [dict(pos=[0, round(yf + .42, 3), round(z, 3)], part="cold" if fridge else "truck") for z in (z0 + .8, z0 + 2.1)]


def body_canteen(m, c, z1, z0, yf, hw, yfr):
    bed(m, c, z1, z0, yf, hw, yfr, 0, floor="floor")
    zc = (z0 + z1) / 2
    boxbody(m, z1, z0, yf, hw, c["H"], windows=[(zc - .75, zc + .75, yf + .85, yf + 1.38)])
    for s in (1, -1):
        m.box("serving_counter", "wood", s * (hw - .16), s * (hw + .22), yf + .80, yf + .84, zc - .78, zc + .78)
        for z in (zc - .6, zc + .6):
            m.beam("counter_bracket", "steel", (s * (hw + .19), yf + .80, z), (s * (hw - .005), yf + .58, z), .03, .015)
        m.beam("serving_flap", "paint", (s * (hw + .0), yf + 1.42, zc), (s * (hw + .52), yf + 1.55, zc), 1.56, .022, (0, 1, 0))
        for z in (zc - .7, zc + .7):
            m.beam("flap_stay", "steel", (s * (hw + .45), yf + 1.52, z), (s * (hw + .002), yf + 1.05, z), .012, .012)
        m.decal(("text",) + c["sign"], (s * (hw + .010), yf + .40, zc + .2), 1.1, .30, "x+" if s > 0 else "x-", .006)
    for k in range(2):
        m.lathe("tea_urn", "chrome", [(.13, 0), (.14, .05), (.14, .36), (.10, .40), (.03, .43)], (-.25 + k * .5, yf + .85, z1 - .42), (0, 1, 0), 14)
    m.box("galley_worktop", "wood", -hw + .10, hw - .10, yf + .81, yf + .85, z1 - .70, z1 - .06)
    m.box("galley_cupboard", "cream", -hw + .10, hw - .10, yf, yf + .81, z1 - .66, z1 - .06)
    m.layout["crates"].append(dict(pos=[0, round(yf + .42, 3), round(z0 + .75, 3)], part="utility"))


def body_ambulance(m, c, z1, z0, yf, hw, yfr):
    bed(m, c, z1, z0, yf, hw, yfr, 0, floor="floor")
    boxbody(m, z1, z0, yf, hw, c["H"], mat="canvas" if c.get("canvas_side") else "paint", front_open=(.32, yf + 1.55) if c.get("pass_through") else None)
    for s in (1, -1):
        m.decal(("redcross",), (s * (hw + .010), yf + 1.0, (z0 + z1) / 2 + .2), .55, .55, "x+" if s > 0 else "x-", .006)
        m.decal(("redcross",), (s * .42, yf + .50, z0 - .018), .30, .30, "z-", .004)
        for y, nm in ((yf + .38, "lower"), (yf + 1.05, "upper")):
            m.cbox("stretcher_" + nm, "canvas", s * (hw - .66), s * (hw - .08), y, y + .06, z0 + .12, z0 + 2.02, .02)
            for e in (.66, .08):
                m.tube("stretcher_pole", "wood", [(s * (hw - e), y + .02, z0 + .05), (s * (hw - e), y + .02, z0 + 2.12)], .018, 6)
            for z in (z0 + .30, z0 + 1.80):
                m.box("stretcher_bracket", "steel", s * (hw - .68), s * (hw - .03), y - .035, y - .003, z - .02, z + .02)
        for z in (z0 + .30, z0 + 1.80):
            m.box("stretcher_post", "steel", s * (hw - .70), s * (hw - .67), yf, yf + 1.62, z - .015, z + .015)
        seatpos(m, s * (hw - .37), yf + .46, z0 + 1.1, False, .3, yf + 1.35, z0 - .8)
    m.cbox("roof_ventilator", "paint", -.16, .16, c["H"] - .03, c["H"] + .08, lerp(z0, z1, .6) - .16, lerp(z0, z1, .6) + .16, .03)
    m.box("rear_step", "paint", -.55, .55, yfr - .22, yfr - .19, z0 - .22, z0 + .02)
    for s in (1, -1):
        m.beam("rear_step_stay", "black", (s * .42, yfr - .20, z0 - .02), (s * .42, yf - .06, z0 + .10), .03, .03)
    m.cbox("medical_locker", "white", -.30, .30, yf, yf + .78, z1 - .40, z1 - .06, .015) if not c.get("pass_through") else m.cbox("medical_locker", "white", hw - .55, hw - .06, yf, yf + .9, z1 - .40, z1 - .06, .015)
    m.layout["crates"].append(dict(pos=[0 if not c.get("pass_through") else round(hw - .4, 3), round(yf + .5, 3), round(z1 - .5, 3)], part="medical"))


def body_workshop(m, c, z1, z0, yf, hw, yfr):
    bed(m, c, z1, z0, yf, hw, yfr, 0, floor="floor")
    zc = (z0 + z1) / 2
    boxbody(m, z1, z0, yf, hw, c["H"], windows=[(zc - 1.05, zc - .12, yf + .95, yf + 1.48), (zc + .12, zc + 1.05, yf + .95, yf + 1.48)])
    m.box("work_bench", "wood", hw - .60, hw - .06, yf + .82, yf + .88, z0 + .35, z1 - .10)
    for z in np.linspace(z0 + .45, z1 - .2, 4):
        m.box("work_bench_leg", "paint", hw - .58, hw - .52, yf, yf + .82, z - .03, z + .03)
    m.cbox("lathe_bed", "cast", -hw + .12, -hw + .46, yf + .55, yf + .70, zc - .75, zc + .75, .02)
    for z in (zc - .6, zc + .6):
        m.cbox("lathe_foot", "cast", -hw + .14, -hw + .44, yf, yf + .56, z - .12, z + .12, .02)
    m.cbox("lathe_headstock", "cast", -hw + .13, -hw + .45, yf + .69, yf + 1.0, zc + .42, zc + .74, .03)
    m.lathe("lathe_chuck", "steel", [(.09, 0), (.09, .07), (.04, .08), (.02, .09), (.02, .62)], (-hw + .29, yf + .86, zc + .43), (0, 0, -1), 14)
    m.cbox("lathe_tailstock", "cast", -hw + .20, -hw + .38, yf + .69, yf + .93, zc - .52, zc - .26, .02)
    m.cbox("bench_vice", "cast", hw - .56, hw - .38, yf + .875, yf + 1.02, zc - .1, zc + .1, .02)
    m.cbox("tool_chest", "red", hw - .50, hw - .12, yf + .875, yf + 1.10, z1 - .75, z1 - .25, .015)
    for s in (1, -1):
        m.box("folded_awning", "canvas", s * (hw + .0), s * (hw + .09), c["H"] - .30, c["H"] - .19, z0 + .15, z1 - .15)
    m.cbox("generator", "paint2", -.35, .35, yfr - .28, yfr - .02, z0 + .5, z0 + 1.0, .03) if False else None
    m.layout["crates"].append(dict(pos=[0, round(yf + .42, 3), round(z0 + .8, 3)], part="workshop"))


def body_tanker(m, c, z1, z0, yf, hw, yfr):
    a, b = hw - .10, (c["H"] - yf - .10) / 2
    b = min(b, .66)
    yc = yf + b + .02
    N = 20
    ring = lambda k, z: [(a * k * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), yc + b * k * math.copysign(abs(math.sin(t)) ** .8, math.sin(t)), z) for t in np.linspace(0, 2 * math.pi, N + 1)[:-1]]
    ze, zs = z0 + .34, z1 - .03
    m.loft("tank_shell", "paint", [ring(.80, ze - .05), ring(.97, ze - .02), ring(1, ze + .03), ring(1, zs - .03), ring(.97, zs + .0), ring(.80, zs + .03)])
    for z in np.linspace(ze + .25, zs - .25, 4):
        m.ring if False else m.tube("tank_strap", "black", [(x * 1.004, yc + (y - yc) * 1.004, q) for x, y, q in ring(1, z)], .012, 4, closed=True)
        for s in (1, -1):
            m.prism("tank_cradle", "paint", [(s * .30, yfr), (s * (a * .92), yfr + .16), (s * (a * .97), yc - b * .45), (s * a * .72, yc - b * .72), (s * .30, yc - b * .92)], "z", z - .035, z + .035)
    for z in (lerp(ze, zs, .3), lerp(ze, zs, .72)):
        m.lathe("tank_manhole", "paint", [(.24, -.04), (.24, .07), (.20, .09), (.05, .10)], (0, yc + b, z), (0, 1, 0), 16)
        m.box("manhole_clamp", "steel", -.27, .27, yc + b + .085, yc + b + .11, z - .02, z + .02)
    m.box("tank_walkway", "steel", -.42, -.30, yc + b * .93, yc + b * .93 + .02, ze + .1, zs - .1)
    m.box("tank_walkway", "steel", .30, .42, yc + b * .93, yc + b * .93 + .02, ze + .1, zs - .1)
    for s in (1, -1):
        for z in np.linspace(ze + .15, zs - .15, 5):
            m.box("walkway_bracket", "steel", s * .30, s * .42, yc + b * .70, yc + b * .94, z - .012, z + .012)
    m.box("pump_locker", "paint", -hw + .10, hw - .10, yfr + .02, yf + .62, z0 + .02, z0 + .32)
    for s in (1, -1):
        m.box("pump_locker_door", "paint", s * .02, s * (hw - .13), yfr + .108, yf + .58, z0 + .010, z0 + .022)
        m.box("pump_locker_handle", "steel", s * .06, s * .10, yf + .15, yf + .28, z0 - .006, z0 + .008)
        m.tube("delivery_hose", "rubber", [(s * (a + .02) , yc - b * .47, zs - .25), (s * (a + .055), yc - b * .55, zs - .6), (s * (a + .055), yc - b * .55, ze + .6), (s * (a + .02), yc - b * .47, ze + .2)], .038, 8)
        for z in (zs - .6, (zs + ze) / 2, ze + .6):
            m.box("hose_clip", "steel", s * (a * .72), s * (a + .10), yc - b * .55 - .07, yc - b * .55 - .035, z - .02, z + .02)
        m.decal(("text",) + c["sign"], (s * (a + .012), yc + .10, (ze + zs) / 2), 1.2, .34, "x+" if s > 0 else "x-", .02)
        m.box("fire_extinguisher_bracket", "black", s * (hw - .30), s * (hw - .12), yfr + .20, yfr + .24, z1 - .32, z1 - .14)
        m.lathe("fire_extinguisher", "red", [(.06, 0), (.065, .02), (.065, .36), (.03, .42), (.02, .46)], (s * (hw - .20), yfr + .235, z1 - .22), (0, 1, 0), 10)
        m.box("extinguisher_arm", "black", s * .42, s * (hw - .14), yfr + .195, yfr + .235, z1 - .28, z1 - .18)
    for x in (-.25, .25):
        m.lathe("delivery_valve", "brass", [(.05, 0), (.05, .06), (.035, .08), (.035, .13)], (x, yfr + .22, z0 + .01), (0, 0, -1), 10)
    m.tube("tank_ladder", "steel", [(.55, yf - .1, z0 + .0), (.55, yc + b * .8, z0 + .02), (.50, yc + b * .95, ze + .1)], .014, 6)
    m.tube("tank_ladder", "steel", [(.25, yf - .1, z0 + .0), (.25, yc + b * .8, z0 + .02), (.25, yc + b * .98, ze + .1)], .014, 6)
    for y in np.linspace(yf + .05, yc + b * .7, 5):
        m.tube("tank_rung", "steel", [(.24, y, z0 + .005), (.56, y, z0 + .005)], .011, 5)
    m.layout["barrels"].append(dict(pos=[0, round(yc - .1, 3), round((ze + zs) / 2, 3)], part="fuel_big" if c.get("big") else "fuel"))


def body_recovery(m, c, z1, z0, yf, hw, yfr):
    m.box("deck", "steel", -hw + .02, hw - .02, yf - .03, yf, z0 + .02, z1 - .02)
    for z in np.linspace(z0 + .1, z1 - .1, 6):
        m.box("deck_bearer", "paint", -hw + .04, hw - .04, yf - .12, yf - .028, z - .04, z + .04)
    for s in (1, -1):
        m.box("deck_runner", "paint", s * .36, s * .46, yfr, yf - .10, z0 + .05, z1 - .05)
        m.box("deck_edge", "paint", s * (hw - .04), s * hw, yf - .12, yf + .03, z0, z1)
        m.cbox("tool_locker", "paint", s * (hw - .46), s * (hw - .03), yf, yf + .52, z1 - 1.25, z1 - .10, .02)
        for z in (z1 - .95, z1 - .42):
            m.box("locker_lid", "paint", s * (hw - .032), s * (hw - .018), yf + .08, yf + .46, z - .22, z + .22)
            m.box("locker_hasp", "steel", s * (hw - .02), s * (hw - .006), yf + .38, yf + .46, z - .02, z + .02)
    zp = lerp(z0, z1, .52)
    yp = yf + .95
    # crane post, jib and running tackle
    for s in (1, -1):
        m.beam("crane_a_frame", "paint", (s * .40, yf - .01, zp + .55), (s * .16, yp + .30, zp + .05), .09, .10)
        m.beam("crane_a_frame", "paint", (s * .40, yf - .01, zp - .40), (s * .16, yp + .30, zp + .0), .09, .10)
        m.beam("crane_jib", "paint", (s * .16, yf + .55, zp + .10), (s * .07, yf + 1.62, z0 - .42), .07, .12)
        m.beam("jib_stay", "steel", (s * .15, yp + .30, zp + .02), (s * .08, yf + 1.60, z0 - .30), .02, .03)
    for t in (.15, .35, .55, .75):
        m.box("jib_lacing", "paint", -.17 + .09 * t, .17 - .09 * t, lerp(yf + .55, yf + 1.62, t) - .03, lerp(yf + .55, yf + 1.62, t) + .03, lerp(zp + .10, z0 - .42, t) - .02, lerp(zp + .10, z0 - .42, t) + .02)
    m.lathe("crane_head_pin", "steel", [(.05, -.19), (.05, .19)], (0, yp + .28, zp + .02), (1, 0, 0), 10)
    m.lathe("jib_sheave", "steel", [(.13, -.03), (.10, -.015), (.10, .015), (.13, .03)], (0, yf + 1.62, z0 - .44), (1, 0, 0), 18)
    m.lathe("jib_pin", "steel", [(.03, -.12), (.03, .12)], (0, yf + 1.62, z0 - .44), (1, 0, 0), 8)
    m.tube("hoist_cable", "rope", [(0, yf + 1.62, z0 - .565), (0, yf + .72, z0 - .565)], .010, 5)
    m.lathe("hook_block", "yellow", [(.07, -.04), (.09, -.02), (.09, .02), (.07, .04)], (0, yf + .66, z0 - .565), (1, 0, 0), 12)
    m.tube("crane_hook", "steel", [(0, yf + .60, z0 - .565), (0, yf + .50, z0 - .565), (0, yf + .43, z0 - .62), (0, yf + .38, z0 - .565), (0, yf + .43, z0 - .50)], [.022, .022, .024, .024, .010], 6)
    m.lathe("winch_drum", "steel", [(.17, -.26), (.17, -.23), (.10, -.225), (.10, .225), (.17, .23), (.17, .26)], (0, yf + .32, zp + .42), (1, 0, 0), 16)
    m.lathe("winch_rope", "rope", [(.13, -.22), (.13, .22)], (0, yf + .32, zp + .42), (1, 0, 0), 16)
    for s in (1, -1):
        m.prism("winch_cheek", "paint", [(zp + .20, yf), (zp + .64, yf), (zp + .52, yf + .50), (zp + .32, yf + .50)], "x", s * .27, s * .32)
    m.tube("winch_cable", "rope", [(0, yf + .45, zp + .40), (0, yf + 1.62, z0 - .33)], .010, 5)
    wheel_static(m, (0, yf + .42, z1 - .30), .92, .24, (0, 0, 1)) if hw > 1.2 else None
    for s in (1, -1):
        m.tube("tow_chain", "steel", [(s * .5, yf + .02, zp - .2), (s * .62, yf + .02, zp - .5), (s * .5, yf + .02, zp - .8), (s * .66, yf + .02, z0 + .3)], .022, 5)
        m.beam("skid_plank", "wood", (s * (hw - .16), yf + .03, z0 + .10), (s * (hw - .16), yf + .03, z1 - 1.35), .22, .06)
    m.layout["crates"].append(dict(pos=[0, round(yf + .30, 3), round(z0 + .55, 3)], part="workshop"))


def body_gun(m, c, z1, z0, yf, hw, yfr):
    """Crew and ammunition body of the artillery tractors."""
    bed(m, c, z1, z0, yf, hw, yfr, .62, "paint")
    top = c["H"]
    zl = lerp(z0, z1, .36)
    for s in (1, -1):
        m.sheet("crew_side", "paint", lambda u, v: (s * (hw - .02), lerp(yf + .60, yf + .98, v), lerp(z1, zl, u)), (0, 1), (0, 1), .025, ref=(0, yf, z1 - .6))
        m.box("ammunition_locker", "paint", s * .30, s * (hw - .05), yf, yf + .58, z0 + .06, zl - .10)
        for z in np.linspace(z0 + .22, zl - .28, 3):
            m.box("ammunition_door", "paint", s * .285, s * .302, yf + .05, yf + .54, z - .13, z + .13)
    tilt(m, hw - .014, yf + .98, top, zl, z1 - .03, 4, front=True)
    m.box("crew_partition", "paint", -hw + .03, hw - .03, yf, yf + .98, zl - .02, zl + .01)
    n = c.get("seats", 6)
    for zz, back in ((z1 - .62, z1 - .14), (zl + .46, zl + .05)):
        m.box("crew_bench", "wood", -hw + .08, hw - .08, yf + .38, yf + .43, zz - .20 if back > zz else zz - .24, zz + .20)
        for x in (-hw + .2, 0, hw - .2):
            m.box("crew_bench_leg", "paint", x - .02, x + .02, yf, yf + .385, zz - .03, zz + .03)
        for x in (-hw * .6, 0, hw * .6)[: n // 2]:
            seatpos(m, x, yf + .44, zz, False, hw + .1, top)
    m.lathe("winch_guide", "steel", [(.05, -.3), (.05, .3)], (0, yfr - .10, z0 + .06), (1, 0, 0), 10)
    m.layout["crates"].append(dict(pos=[0, round(yf + .45, 3), round((z0 + zl) / 2, 3)], part="truck"))


def body_fire(m, c, z1, z0, yf, hw, yfr):
    brass = "brass" if c.get("chrome") else "steel"
    m.box("deck", "steel", -hw + .02, hw - .02, yf - .03, yf, z0 + .02, z1 - .02)
    for z in np.linspace(z0 + .12, z1 - .12, 5):
        m.box("deck_bearer", "black", -hw + .06, hw - .06, yfr, yf - .028, z - .035, z + .035)
    zm = z1 - .72
    m.box("crew_cab_back", "paint", -hw + .03, hw - .03, yf, yf + 1.12, zm - .02, zm)
    for s in (1, -1):
        m.box("locker_side", "paint", s * (hw - .42), s * (hw - .02), yf, yf + .78, z0 + .55, zm - .02)
        for z in (lerp(z0 + .55, zm, .27), lerp(z0 + .55, zm, .74)):
            w = (zm - z0 - .55) * .21
            m.box("locker_door", "paint", s * (hw - .022), s * (hw - .006), yf + .06, yf + .72, z - w, z + w)
            m.box("locker_handle", brass, s * (hw - .008), s * (hw + .012), yf + .38, yf + .42, z - .06, z + .06)
        m.tube("grab_rail", brass, [(s * (hw - .06), yf + .80, zm - .1), (s * (hw - .06), yf + .95, zm - .12), (s * (hw - .06), yf + .95, z0 + .62), (s * (hw - .06), yf + .77, z0 + .60)], .016, 6)
        m.decal(("text",) + c["sign"], (s * (hw - .004), yf + .55 - .18 * 0, zm + .36), .58, .20, "x+" if s > 0 else "x-", .02)
        m.box("crew_side", "paint", s * (hw - .035), s * (hw - .01), yf, yf + .80, zm, z1 - .01)
        m.lathe("suction_hose", "rubber", [(.065, 0), (.065, zm - z0 - .75)], (s * (hw - .24), yf + .845, z0 + .65), (0, 0, 1), 10)
        for z in (z0 + .65, zm - .10):
            m.lathe("suction_coupling", brass, [(.078, -.04), (.078, .04)], (s * (hw - .24), yf + .845, z), (0, 0, 1), 10)
    # crew bench behind the cab
    m.cbox("crew_bench", "seat", -hw + .06, hw - .06, yf + .30, yf + .42, zm + .03, zm + .46, .03)
    m.box("crew_bench_base", "paint", -hw + .08, hw - .08, yf, yf + .31, zm + .03, zm + .42)
    for x in (-.55, .55) if c.get("seats", 4) < 5 else (-.6, 0, .6):
        seatpos(m, x, yf + .43, zm + .28, False, hw, yf + 1.9)
    # ladder gantry and wheeled escape ladder
    H = c["H"]
    yl = H - .20
    for z in (z0 + .55, zm - .06):
        for s in (1, -1):
            m.tube("ladder_gantry", "paint", [(s * .46, yf + .0, z), (s * .46, yl, z)], .024, 6)
        m.box("ladder_gantry_bar", "paint", -.50, .50, yl - .03, yl, z - .03, z + .03)
    zc1 = m.layout["_cab_front"] + .15
    for y, e in ((yl + .03, 0), (yl + .068, .055)):
        for s in (1, -1):
            m.beam("ladder_string", "wood", (s * (.33 - e), y, z0 - .35), (s * (.33 - e), y, zc1), .035, .06)
        for z in np.linspace(z0 - .20, zc1 - .15, 15):
            m.box("ladder_rung", "wood", -.31 + e, .31 - e, y - .012, y + .012, z - .014, z + .014)
    m.box("ladder_rest", "paint", -.40, .40, yl - .10, yl + .002, zc1 - .6, zc1 - .54)
    for s in (1, -1):
        m.box("ladder_rest_post", "paint", s * .36, s * .40, m.layout["_roof"] - .05, yl - .02, zc1 - .6, zc1 - .54)
    # pump with its control panel at the rear
    m.cbox("pump_casing", "cast", -.36, .36, yf, yf + .46, z0 + .06, z0 + .52, .06)
    m.lathe("pump_volute", "cast", [(.22, 0), (.24, .05), (.24, .12), (.12, .16)], (0, yf + .30, z0 + .08), (0, 0, -1), 18)
    m.box("pump_panel", "paint", -.52, .52, yf + .46, yf + .80, z0 + .20, z0 + .24)
    for s in (1, -1):
        m.box("pump_panel_post", "paint", s * .48, s * .52, yf, yf + .80, z0 + .19, z0 + .25)
        m.lathe("delivery_outlet", brass, [(.055, 0), (.055, .10), (.065, .10), (.065, .14), (.05, .15)], (s * .27, yf + .18, z0 + .08), (0, 0, -1), 12)
        m.lathe("delivery_wheel", "red", [(.05, 0), (.05, .015)], (s * .27, yf + .36, z0 + .06), (0, 1, 0), 10)
        m.lathe("valve_stem", brass, [(.012, 0), (.012, .14)], (s * .27, yf + .22, z0 + .06), (0, 1, 0), 6)
    m.decal(("dial", "row"), (0, yf + .66, z0 + .196), .60, .20, "z-", .004)
    m.lathe("hose_reel", "red", [(.30, -.24), (.30, -.21), (.12, -.20), (.12, .20), (.30, .21), (.30, .24)], (0, yf + 1.02, z0 + .78), (1, 0, 0), 20)
    m.lathe("hose_reel_hose", "rubber", [(.25, -.19), (.25, .19)], (0, yf + 1.02, z0 + .78), (1, 0, 0), 20)
    for s in (1, -1):
        m.beam("hose_reel_stand", "paint", (s * .28, yf - .01, z0 + .78), (s * .28, yf + 1.02, z0 + .78), .05, .03, (0, 0, 1))
    m.lathe("fire_bell", brass, [(.02, 0), (.11, .02), (.12, .08), (.08, .14), (.03, .16)], (RH * .55, m.layout["_roof"] + .08, zc1 - .62), (0, 0, 1), 16)
    m.beam("fire_bell_post", "black", (RH * .55, m.layout["_roof"] - .05, zc1 - .60), (RH * .55, m.layout["_roof"] + .10, zc1 - .60), .03, .03)
    m.layout["siren"] = [round(RH * .55, 3), round(m.layout["_roof"] + .1, 3), round(zc1 - .6, 3)]
    m.layout["barrels"].append(dict(pos=[0, round(yf + .42, 3), round(lerp(z0 + .55, zm, .55), 3)], part="water"))
    m.cbox("water_tank", "paint2", -hw + .46, hw - .46, yf, yf + .62, z0 + 1.05, zm - .06, .03)
    m.layout["crates"].append(dict(pos=[0, round(yf + .85, 3), round(zm - .35, 3)], part="utility"))


BODIES = dict(gs=body_gs, drop=body_drop, flat=body_flat, tipper=body_tipper, van=body_van, canteen=body_canteen, ambulance=body_ambulance,
              workshop=body_workshop, tanker=body_tanker, recovery=body_recovery, gun=body_gun, fire=body_fire, fridge=lambda *a: body_van(*a, fridge=True))


# ---------------------------------------------------------------- the lorry
def build(id_):
    c = W[id_]
    mil = c.get("mil")
    chrome = c.get("chrome", False)
    m = Model(id_, c["paint"], c.get("paint2") or ("#1b1c1e" if c.get("civ") else None), c.get("camo"), dirt=.45 if mil else .25,
              mats=dict({"trim": "#5a5136" if mil else "#6e5a40", "seat": "#4a3f2a" if mil else "#4b2f22"}, **({"sand": "#8b8578"} if c["body"] == "tipper" else {})))
    CH = "chrome" if chrome else "paint"
    wd = wheels_gb.W[c["wheel"]]
    r = wd["d"] / 2
    rw = c.get("rear", c["wheel"])
    Wd, H, L, yf = c["W"], c["H"], c["L"], c["yf"]
    rears = c["wb"]
    wb = sum(rears) / len(rears)
    zf = wb / 2
    zrs = [zf - q for q in rears]
    zfront = zf + c["nose"] + (.16 if c["cab"] != "fc" else .06)
    z0 = zfront - L + .08                                       # rear of the body
    hw = Wd / 2 - (.05 if not wheels_gb.W[rw].get("dual") else .03)
    yfr = min(yf - .20, r + .34)                               # top of the frame
    trk = min(Wd - wd["w"] - .10, 1.72 if Wd < 2.2 else 1.84)
    m.layout.update(crates=[], barrels=[], seats=[])
    cab, opn = c["cab"], c.get("open")
    X = .42

    # ---- frame and running gear
    chassis(m, z0 + .12, zfront - .20, yfr - .09, X, .18, .06, 6 if L > 5.5 else 5)
    ax = r
    axle(m, zf, ax, trk - .10, live=c.get("awd", False), r=.042)
    for z in zrs:
        axle(m, z, ax, trk - .10, live=True, r=.045)
    sp = yfr - .19 - (ax + .02)
    for s in (1, -1):
        leaf(m, s * X, ax + .10, zf, .52, max(.04, yfr - .29 - ax), 6, .07)
        if len(zrs) == 1:
            leaf(m, s * X, ax + .10, zrs[0], .60, max(.04, yfr - .29 - ax), 7, .07)
        else:
            zc = sum(zrs) / 2
            d = (zrs[0] - zrs[1]) / 2
            m.sheet("bogie_spring", "black", lambda u, v: (s * X + (v - .5) * .08, ax + .17 + .10 * (1 - (2 * u - 1) ** 2), zc + (2 * u - 1) * d), np.linspace(0, 1, 7), (0, 1), .09, ref=(s * X, ax + 5, zc))
            m.lathe("bogie_trunnion", "black", [(.09, -.10), (.09, .10), (.05, .13)], (s * X, ax + .24, zc), (s, 0, 0), 12)
            m.box("trunnion_bracket", "black", s * X - .04, s * X + .04, ax + .20, yfr - .10, zc - .10, zc + .10)
        for z in [zf] + zrs:
            m.box("axle_seat", "black", s * X - .05, s * X + .05, ax + .02, ax + .12, z - .06, z + .06)
            m.tube("brake_rod", "steel", [(s * (trk / 2 - .30), ax - .02, z), (s * (trk / 2 - .30), ax + .03, z + .22)], .010, 5)
    m.tube("track_rod", "steel", [(-trk / 2 + .16, ax - .05, zf - .16), (trk / 2 - .16, ax - .05, zf - .16)], .016, 6)
    for s in (1, -1):
        m.beam("steering_arm", "steel", (s * (trk / 2 - .16), ax - .05, zf - .17), (s * (trk / 2 - .12), ax, zf), .03, .03)
    nose_z = zfront - (.12 if cab == "bonnet" else .06)
    ze = zf - .10 if cab == "fc" else min(zf + .10, nose_z - .68)
    zeb = max(ze - .55, nose_z - c["bon"] + .13) if cab == "bonnet" else ze - .55
    m.cbox("engine_block", "cast", -.19, .19, yfr - .20, yfr + (.28 if cab != "fc" else .14), zeb, ze + .45, .03)
    m.cbox("sump", "cast", -.16, .16, yfr - .34, yfr - .17, ze - .45, ze + .35, .04)
    m.cbox("gearbox", "cast", -.17, .17, yfr - .24, yfr + .02, ze - 1.05, zeb + .03, .04)
    m.tube("propeller_shaft", "steel", [(0, yfr - .10, ze - 1.02), (0, ax + .02, zrs[0] + .16)], .040, 8)
    if len(zrs) > 1:
        m.tube("propeller_shaft", "steel", [(0, ax + .02, zrs[0] - .12), (0, ax + .02, zrs[1] + .12)], .040, 8)
    if c.get("awd"):
        m.cbox("transfer_box", "cast", -.10, .26, yfr - .34, yfr - .08, ze - 1.48, ze - 1.18, .04)
        for x in (-.03,):
            m.box("transfer_hanger", "black", -.38, .38, yfr - .12, yfr - .07, ze - 1.38, ze - 1.28)
        m.tube("front_shaft", "steel", [(.18, yfr - .22, ze - 1.2), (.05, ax + .02, zf - .15)], .032, 8)
    exhaust(m, -RH * .56, yfr - .20, ze - .2, max(z0 + .4, ze - 2.4), .034, True, tail=(-RH * (hw - .18), yfr - .22, max(z0 + .4, ze - 2.4) - .25))

    # ---- cab
    zfl = None
    if cab == "bonnet":
        zr = zfront - .12
        zw0 = zr - c["bon"]
        snub = c.get("snub")
        tall = c.get("tall")
        chw = min(hw - .06, .96 if not c.get("narrow") else .98)
        fl = yfr + .10
        belt = fl + .78 if not tall else fl + .80
        Hc = c.get("Hcab") or min(H - .08, belt + (.66 if opn else .70))
        zb = zw0 - 1.18
        sill = fl - .10
        bw = (.62 if snub else .40 if not c.get("round") else .45)
        yb0 = yfr - .06
        ytop = belt - (.10 if snub else .06)
        yrt = ytop - (.12 if not tall else .02)
        zn = zr
    elif cab == "cmp":
        zr = zfront - .06
        zw0 = zr - .74
        chw = min(hw - .02, 1.00)
        fl = yfr + .06
        belt = fl + .74
        Hc = belt + .66
        zb = zw0 - 1.18
        sill = fl - .12
        zn = zr
    elif cab == "fat":
        return morris_quad(m, c, dict(r=r, trk=trk, zf=zf, zrs=zrs, z0=z0, zfront=zfront, yfr=yfr, hw=hw, ax=ax, ze=ze))
    else:
        zr = zfront - .02
        zw0 = zr - c.get("slope", .04) - .02
        chw = min(hw - .02, 1.08)
        fl = max(yfr + .18, 2 * r + .02)
        belt = fl + .68
        Hc = c.get("Hcab") or min(H - .06 if H > 2.7 else H, belt + .74)
        zb = zw0 - (1.42 if not opn else 1.30)
        sill = fl - .20
        zn = zr
    rk = {"bonnet": .06 if not c.get("round") else .12, "cmp": -.10, "fc": .05}[cab]
    zw1 = zw0 - rk
    xr = chw - .05
    E = [(zw1, Hc - .055, xr - .01), (lerp(zw1, zb, .3), Hc - .035, xr), (lerp(zw1, zb, .7), Hc - .035, xr), (zb, Hc - .05, xr)]
    C = [(zw1 + (.03 if cab != "cmp" else .05), Hc - .005), (lerp(zw1, zb, .3), Hc + .02), (lerp(zw1, zb, .7), Hc + .02), (zb, Hc)]
    sh = Shell(m, zw0, zw1, belt, sill, [(zw0, chw), (zb, chw)], E, C, tuck=.03, lining="paint" if mil else "trim", crown=3., roof="canvas" if opn else None)
    m.layout["_cab_front"], m.layout["_roof"] = zw1, Hc
    x_dr = RH * chw * .52
    z1d = zw0 - .06
    zbd = zb + (.20 if cab != "fc" else .30)
    wh = cab == "fc"
    wheel_top = 2 * r + .06
    lo = lambda z: sill
    if wh:
        Ra = r + .12
        lo = lambda z: max(sill, ax + math.sqrt(max(0, Ra * Ra - (z - zf) ** 2))) if abs(z - zf) < Ra else sill
        # cab door sits behind or over the wheel according to the wheel position
        if zf - .1 > (zw0 + zb) / 2:
            zdA, zdB = min(z1d, zw0 - .34), zb + .12
        else:
            zdA, zdB = z1d, zb + .30
        z1d, zbd = zdA, zdB
    for s, k in SIDES:
        if opn:
            sh.lower("cab_side_front", s, zw0, z1d, lo, nv=4)
            sh.door(s, "f" + k, z1d, zbd, lambda z: lo(z) + .03, "rear" if tallrear(c) else "front", window=False, handle="steel")
            sh.lower("cab_side_rear", s, zbd, zb, lo, nv=4)
            for z in (zw1 - .02, lerp(zw1, zb, .5), zb + .02):
                m.tube("hood_stick", "wood" if z != zw1 - .02 else "black", [(s * (chw - .03), belt - .02, z), (s * (sh.xc(z) - .015), sh.cant(z) - .02, z)], .014, 6)
            m.sheet("side_curtain", "canvas", lambda u, v: (s * (sh.X(lerp(belt, sh.cant(zb), v), lerp(zbd, zb, u)) - .015), lerp(belt - .024, sh.cant(lerp(zbd, zb, u)), v), lerp(zbd - .006, zb + .009, u)), (0, 1), np.linspace(0, 1, 4), .012, ref=(0, 2, zb + .5))
            m.box("cab_waist_rail", "paint", s * (chw - .03), s * (chw + .008), belt - .012, belt + .014, zb, zbd)
        else:
            sh.upper("a_post", s, ((zw0 - .001, zw1 - .001), (z1d if z1d > zw0 - .1 else zw0 - .06, (z1d if z1d > zw0 - .1 else zw0 - .06) - rk)))
            zA = zw0 - .06
            sh.lower("cab_side_front", s, zw0, z1d, lo, nv=4, nu=6)
            if z1d < zA - .05:
                sh.upper("front_quarter", s, ((zA, zA - rk), (z1d, z1d)), window=z1d < zA - .22, mz=.045)
                sh.door(s, "f" + k, z1d, zbd, lambda z: lo(z) + .03, "front", handle="steel" if mil else CH)
            else:
                sh.door(s, "f" + k, z1d, zbd, lambda z: lo(z) + .03, "front", zft=z1d - rk, handle="steel" if mil else CH)
            sh.lower("cab_side_rear", s, zbd, zb, lo, nv=4)
            sh.upper("cab_rear_quarter", s, (zbd, zb))
        if wh:
            wheelhouse(m, s, zf, ax, Ra + .002, chw - .42, chw - .03)
            mudguard(m, s, trk / 2 + .02, zf, ax, r + .10, wd["w"] + .12, 5, 175, "paint2" if c.get("civ") else "paint", stay=trk / 2 - .2)
    sh.roof((), gutter=None if opn else "paint")
    split = True
    sh.windscreen(split=split, border=.05, wipers=2 if not opn else 1, frame="black" if opn else None, crownb=.0 if cab != "bonnet" else .02)
    if opn:
        m.box("cab_back_lower", "paint", -chw + .02, chw - .02, sill, belt, zb, zb + .025)
        if not c.get("pass_through"):
            yb = sh.cant(zb)
            ytop2 = sh.roofP(1, 0)[1]
            m.prism("cab_back_curtain", "canvas", [(-chw + .02, belt - .02), (chw - .02, belt - .02), (sh.xc(zb) - .005, yb - .01), (chw * .5, ytop2 - .012), (-chw * .5, ytop2 - .012), (-sh.xc(zb) + .005, yb - .01)], "z", zb + .002, zb + .016)
    else:
        w = [(-.40, .40, belt + .12, min(belt + .42, Hc - .15))] if c["body"] not in ("van", "fridge", "canteen") else []
        sh.back(zb, sill, w)
    zf0 = zw0 + (.0 if cab != "fc" else -.0)
    if not wh:
        m.box("cab_floor", "floor", -chw + .035, chw - .035, fl - .03, fl, zb + .02, zw0 + .10)
    else:
        m.box("cab_floor", "floor", -chw + .43, chw - .43, fl - .03, fl, zb + .02, zr - c.get("slope", .04) * .1 - .03)
        for s in (1, -1):
            ch = math.sqrt(max(0, Ra * Ra - (fl - .02 - ax) ** 2)) - .012       # where the wheel arch passes through the floor
            m.box("cab_foot_floor", "floor", s * (chw - .45), s * (chw - .035), fl - .031, fl - .001, min(zf + ch, zr - .10), zr - .065)
            if zf - ch > zb + .06:
                m.box("cab_side_floor", "floor", s * (chw - .45), s * (chw - .035), fl - .031, fl - .001, zb + .02, zf - ch)
    for s in (1, -1):
        for z in (zb + .10, zw0 - .12):
            m.box("cab_mount", "black", s * (X - .06), s * (X + .10), yfr - .005, fl - .028, z - .05, z + .05)

    # ---- front end
    if cab == "bonnet":
        ygr0 = yfr - .02
        zs1 = zw0 + .20
        n = 6. if snub else 3.6
        if c.get("round"):
            st = [(zr - .10, bw * .72, yb0, yrt - .06, 3.0), (lerp(zr, zw0, .45), bw * 1.02, yb0, ytop - .03, 3.4), (zs1, lerp(bw, chw, .75), yb0, belt - .0, 4.6)]
        else:
            st = [(zr - .10, bw * (.92 if snub else .88), yb0, yrt, n), (lerp(zr, zw0, .5), bw * 1.02, yb0, (yrt + ytop) / 2 + .01, n), (zs1, lerp(bw, chw, .45 if not snub else .75), yb0, belt - .02, 5.)]
        if c.get("round"):
            st[0] = (zr - .14, bw * .62 + .055, yb0, yrt + .005, 6.)
        bx = bonnet(m, st, hinge=CH)

        def scut(u, v):
            z = lerp(zs1 + .015, zw0 - .02, u)
            h = lerp(st[2][1], chw, min(1, u * 1.15))
            nn = lerp(4.8, 14., u)
            yt = lerp(belt - .012, belt + .022, u)
            if v < .08 or v > .92:
                return h * (1 if v < .5 else -1), lerp(sill, yb0 + .02, min(v, 1 - v) / .08), z
            a = math.pi * (v - .08) / .84
            return h * math.copysign(abs(math.cos(a)) ** (2 / nn), math.cos(a)), yb0 + .02 + (yt - yb0 - .02) * abs(math.sin(a)) ** (2 / nn), z
        m.sheet("scuttle", "paint", scut, np.linspace(0, 1, 5), [0, .04, *np.linspace(.08, .92, 17), .96, 1], .025, ref=(0, fl + .3, zw0), inner="paint" if mil else "trim")
        m.box("bulkhead", "black", -chw * .8, chw * .8, sill, belt - .06, zw0 + .085, zw0 + .105)
        louvres(m, bx, yb0 + .16, lerp(yb0, ytop, .66), zw0 + .30, zr - .25, 10 if not snub else 7)
        for s in (1, -1):
            m.tube("bonnet_catch", "steel", [(s * (bx(yb0 + .10, zr - .5) + .002), yb0 + .10, zr - .5), (s * (bx(yb0 + .10, zr - .5) + .03), yb0 + .14, zr - .5), (s * (bx(yb0 + .2, zr - .5) + .004), yb0 + .20, zr - .5)], .008, 5)
        rw_ = bw * (.86 if snub else .80 if not c.get("round") else .62)
        y0g, y1g = yfr + .02, yrt - .05
        rad = "chrome" if chrome else "paint"
        prow = .05 if c.get("round") else .0
        RP = lambda u, v, d=0.: (u * rw_ * (1 - (.12 if c.get("round") else 0) * (1 - v)), lerp(y0g, y1g, v), zr - prow * abs(u) ** 1.7 - (.03 * v if c.get("round") else .0) + d)
        bdx, bdy = .05 / rw_, .06 / (y1g - y0g)
        us, vs = np.linspace(-1, 1, 7), np.linspace(0, 1, 5)
        m.sheet("radiator_core", "mesh", lambda u, v: RP(u, v, -.03), us, vs, .05, ref=(0, 1, zr - 5))
        m.sheet("radiator_shell", rad if not mil else "paint", lambda u, v: RP(u, v, .01), sorted({-1 - bdx, 1 + bdx, *us}), sorted({-bdy, 1 + bdy, *vs}), .14, [(-1, 1, 0, 1)], ref=(0, 1, zr - 5))
        if snub:
            for u in np.linspace(-.92, .92, 13):
                m.tube("grille_bar", "paint", [RP(u, -.02, .008), RP(u, 1.02, .008)], .008, 4)
        else:
            for u in np.linspace(-.94, .94, 15):
                m.tube("grille_bar", rad, [RP(u, v, .004) for v in (-.01, .33, .66, 1.01)], .006, 4)
        m.lathe("radiator_cap", CH if chrome else "brass", [(.035, 0), (.035, .02), (.045, .025), (.045, .045), (.02, .05)], (0, yrt - .02, zr - .08), (0, 1, 0), 10)
        if c.get("tower"):                     # Scammell's exposed header tank with its steam dome
            m.lathe("header_tank", "paint", [(.10, -.02), (.12, .02), (.12, .14), (.09, .18), (.02, .19)], (0, yrt, zr - .10), (0, 1, 0), 14)
            m.lathe("front_winch_roller", "steel", [(.045, -.30), (.045, .30)], (0, yfr - .24, zr + .06), (1, 0, 0), 10)
            for s in (1, -1):
                m.box("winch_roller_bracket", "black", s * .29, s * .33, yfr - .30, yfr - .06, zr - .12, zr + .10)
        # wings
        R = r + .10
        WM = "paint2" if c.get("civ") else "paint"
        xo = Wd / 2 - .02
        yb = min(fl - .28, yfr - .16)
        zst = zw0 - .10
        if snub or c.get("tower") or tallflat(c):
            pth = [(zf + R * .98, ax + R * .35), (zf + R * .80, ax + R * .86), (zf + R * .4, ax + R + .05), (zf - R * .45, ax + R + .05), (zf - R * .98, ax + R * .55), (min(zf - R - .22, zst + .28), yb + .02)]
            lip, crown = [(0, .03), (.5, .05), (1, .01)], .015
        else:
            pth = [(zf + R + .05, ax + .04), (zf + R * .84, ax + R * .66), (zf + .04, ax + R + .03), (zf - R * .72, ax + R * .74), (zf - R - .10, ax + R * .10), (min(zf - R - .30, zst + .22), yb + .02)]
            lip, crown = [(0, .05), (.35, .13), (.8, .10), (1, .01)], .04
        q = spline(pth, 17)
        zc = lambda u: float(np.interp(u * 16, np.arange(17), q[:, 0]))
        for s in (1, -1):
            wing(m, "front_wing", s, pth, lambda u: max(.30, bx.hw(zc(u)) - .03) if zc(u) > zw0 + .2 else chw - .12, xo, WM, lip=lip, crown=crown, n=17)
            m.sheet("engine_valance", "black", lambda u, v: (s * max(.32, bx.hw(lerp(zr - .10, zw0 + .20, u)) - .03), lerp(yfr - .12, yb0 + .05, v), lerp(zr - .10, zw0 + .20, u)), np.linspace(0, 1, 5), (0, 1), .012, ref=(0, .5, zf - .3))
            z_a = pth[-1][0]
            m.box("cab_step", WM, s * (chw - .16), s * xo, yb - .015, yb + .018, zbd - .02, z_a + .02)
            for z in (zbd + .10, z_a - .12):
                m.beam("step_bracket", "black", (s * X, yfr - .10, z), (s * (xo - .06), yb - .02, z), .05, .025)
            m.sheet("step_valance", WM, lambda u, v: (s * (chw * .97 - .015), lerp(yb - .01, sill + .02, v), lerp(z_a, zbd, u)), (0, 1), (0, 1), .014, ref=(0, yb, zb))
            lr = .105
            hx = (rw_ + xo) / 2 + .06
            yl = (ax + R + .16) if not snub else ax + R + .13
            headlamp(m, s, (s * hx, yl, zf + R * .62 + (.08 if not snub else .10)), lr, body="paint" if mil else CH, stand=(s * hx, ax + R * .84, zf + R * .45), rim=CH, hood=bool(mil and s < 0))
            if snub:                       # brush guard hoop
                z = zf + R * .62 + .20
                m.tube("lamp_guard", "paint", [(s * (hx - .13), ax + R * .75, z - .04), (s * (hx - .13), yl + .10, z), (s * (hx + .13), yl + .10, z), (s * (hx + .13), ax + R * .75, z - .04)], .010, 5)
            m.lathe("side_lamp", "paint", [(.02, -.05), (.035, -.02), (.036, .02)], (s * (xo - .08), ax + R + .09, zf + .02), (0, 0, 1), 10)
            m.lathe("side_lamp_lens", "lens", [(.030, .018), (.02, .032)], (s * (xo - .08), ax + R + .09, zf + .02), (0, 0, 1), 10)
            m.beam("side_lamp_stalk", "black", (s * (xo - .08), ax + R + .0, zf + .0), (s * (xo - .08), ax + R + .08, zf + .0), .015, .015)
    elif cab == "cmp":
        cmp_nose(m, c, locals())
    else:
        # flat front of the forward-control cab
        sl = c.get("slope", .04)
        gw = c.get("grillew", .36)
        FP = lambda u, v, d=0.: (u * chw * (1 - .02 * (1 - v)), lerp(sill - .04, belt + .03, v), zr - sl * v - .05 * abs(u) ** 3 + d)
        hgt = belt + .03 - sill + .04
        v0, v1 = .02, .74 if c.get("bars") == "v" else .66
        gu = gw / chw
        us = np.linspace(-1, 1, 11)
        m.sheet("front_panel", "paint", FP, us, np.linspace(0, 1, 5), .035, [(-gu, gu, v0, v1)], ref=(0, 1.5, zr - 5), inner="trim")
        m.sheet("radiator_core", "mesh", lambda u, v: FP(u, v, -.05), np.linspace(-gu * 1.03, gu * 1.03, 5), np.linspace(v0 - .02, v1 + .02, 4), .05, ref=(0, 1.5, zr - 5))
        rm = CH
        q = [FP(u, v, .008) for u, v in [(u, v1) for u in np.linspace(-gu, gu, 5)] + [(gu, v) for v in np.linspace(v1, v0, 4)[1:]] + [(u, v0) for u in np.linspace(gu, -gu, 5)[1:]] + [(-gu, v) for v in np.linspace(v0, v1, 4)[1:-1]]]
        m.tube("grille_frame", rm, q, .022, 6, closed=True)
        if c.get("bars") == "v":
            for u in np.linspace(-gu * .93, gu * .93, 13):
                m.tube("grille_bar", rm, [FP(u, v, .0) for v in (v0 - .01, (v0 + v1) / 2, v1 + .01)], .007, 4)
            m.lathe("radiator_cap", "brass", [(.03, -.05), (.03, .02), (.04, .025), (.04, .045)], (0, FP(0, v1)[1] + .02, zr - sl * v1 - .02), (0, 1, .0), 10) if False else None
        else:
            for v in np.linspace(v0 + .06, v1 - .05, 7):
                m.tube("grille_bar", rm, [FP(u, v, .0) for u in np.linspace(-gu * 1.02, gu * 1.02, 5)], .011, 5)
        m.box("front_waist", "paint", -chw * .93, chw * .93, belt + .005, belt + .035, zr - sl - .09, zr - sl + .012) if False else None
        m.box("scuttle_top", "paint", -chw + .03, chw - .03, belt - .03, belt + .012, zw0 - .10, zr - sl - .035)
        R = r + .10
        xo = Wd / 2 - .02
        for s in (1, -1):
            x = (gw + chw) / 2 + .02
            y = lerp(sill, belt, .16)
            z = FP(x / chw, .2)[2]
            headlamp(m, s, (s * x, y, z + .15), .11, body="paint" if mil else CH, stand=(s * x, y - .10, z + .0), rim=CH, hood=bool(mil and s < 0))
            m.lathe("side_lamp", "paint", [(.035, -.04), (.036, .03)], (s * (chw - .10), lerp(sill, belt, .52), FP(.9, .5)[2] + .01), (0, 0, 1), 10)
            m.lathe("side_lamp_lens", "lens", [(.030, .028), (.02, .042)], (s * (chw - .10), lerp(sill, belt, .52), FP(.9, .5)[2] + .01), (0, 0, 1), 10)
            zs = zf - R - .22 if z1d < zw0 - .2 else zf + R + .1
            zs = max(zb + .20, zs)
            m.box("cab_step", "steel", s * (chw - .26), s * (chw + .02), sill - .34, sill - .31, zs - .18, zs + .18)
            for d in (-.16, .16):
                m.box("step_hanger", "black", s * (chw - .10), s * (chw - .06), sill - .32, sill + .05, zs + d - .015, zs + d + .015)
        if c.get("sign") and c["body"] in ("drop", "flat"):
            m.decal(("text",) + c["sign"], (0, FP(0, .87)[1], FP(0, .87)[2] + .012), .56, .13, "z+", .008)
        m.cbox("engine_cover", "paint" if mil else "trim", -.28, .28, fl - .02, fl + .50, zb + .32, zr - c.get("slope", .04) - .17, .05)

    # ---- cab interior
    wood = "paint" if mil else "wood"
    dz = {"bonnet": -.10, "cmp": -.02, "fc": -.08}[cab]
    dashboard(m, chw - .09, belt - .015, zw0 + dz - .02, x_dr, .18, wood)
    if cab != "fc":
        m.box("dash_shelf", "paint" if mil else "trim", -chw + .08, chw - .08, belt - .05, belt - .02, zw0 + dz, zw0 + (.02 if cab == "bonnet" else .16))
    sy = fl + .42
    zs = zw0 - (.52 if cab != "fc" else .50)
    if wh:
        tl = 72 - 12
        steering_wheel(m, x_dr, sy + .28, zs + .20, tl, .235, .82, 4)
    else:
        steering_wheel(m, x_dr, sy + .30, zw0 - .28, 42, .225, .62, 4)
    pedals(m, x_dr, fl if not wh else fl, min(zw0 - .02, zs + .52))
    if cab == "fc":
        m.tube("gear_lever", "steel", [(x_dr * .45, fl + .45, zs + .12), (x_dr * .45, fl + .72, zs + .10)], .011, 6)
        m.lathe("gear_knob", "black", [(.014, -.025), (.026, 0), (.014, .025)], (x_dr * .45, fl + .73, zs + .10), (0, 1, 0), 8)
    else:
        if cab == "cmp":
            m.cbox("engine_cover", "paint", -.27, .27, fl - .02, fl + .40, zw0 - .50, zw0 + .02, .05)
        gear_lever(m, 0 if cab != "cmp" else RH * .10, fl if cab != "cmp" else fl + .37, zw0 - .30, .48 if cab != "cmp" else .28)
    xs = chw - .095
    for s in (1, -1):
        a, b = (.30, xs) if wh else (.05, xs)
        seat(m, s * a, s * b, sy, zs, .44, .50, base=fl if not wh else None)
        if wh:
            m.box("seat_box", "paint", s * (a + .02), s * (b - .02), fl - .02, sy - .10, zs - .42, zs - .03)
    roof = Hc - .02
    seatpos(m, x_dr if not wh else RH * (.30 + xs) / 2, sy, zs - .24, True, Wd / 2, roof)
    if wh:
        pass
    seatpos(m, -(x_dr if not wh else RH * (.30 + xs) / 2), sy, zs - .24, False, Wd / 2, roof)
    m.layout["seats"].insert(0, m.layout["seats"].pop(-2)) if m.layout["seats"][0]["controller"] is False else None
    mx = sh.X(belt + .15, zw0 - .02) if not opn else chw - .02
    for s in (1, -1):
        mirror(m, s, (s * mx, belt + (.18 if not opn else .02), zw0 - .04), .20, .10, .07, "black")
    m.layout["closed"] = [0, round(belt + .22, 3), round(zs - .20, 3)] if not opn else None
    if not m.layout["closed"]:
        del m.layout["closed"]

    # ---- body
    z1 = zb - (.06 if not c.get("pass_through") else .004)
    if c["body"] == "hup":
        body_hup(m, c, sh, z1, z0, yf, hw, yfr, zb, Hc, belt)
    else:
        BODIES[c["body"]](m, c, z1, z0, yf, hw, yfr)
    # rear mudguards, side equipment
    xr_ = trk / 2 if not wheels_gb.W[rw].get("dual") else trk / 2 - .07
    rw_w = (wheels_gb.W[rw]["w"] + wheels_gb.W[rw].get("dual", 0) + .08)
    if yf - .13 > 2 * r + .05:
        for z in zrs:
            for s in (1, -1):
                mudguard(m, s, xr_, z, ax, min(r + .09, yf - .13 - ax), rw_w, 8, 172, "black" if c.get("civ") else "paint", stay=X)
    else:
        for z in zrs:
            for s in (1, -1):
                if z == min(zrs) and min(zrs) - r - .10 > z0 + .05:
                    zm = min(zrs) - r - .0925
                    m.box("mud_flap", "rubber", s * (xr_ - rw_w / 2), s * (xr_ + rw_w / 2), .42, max(yf - .115, yfr - .03), zm - .0075, zm + .0075)
                    m.box("mud_flap_arm", "black", s * .43, s * (xr_ + rw_w / 2 - .03), yfr - .10, yfr - .05, zm + .005, zm + .035)
    # fuel tank, battery and tools hang from the frame between the axles
    za, zb2 = zf - r - .30, zrs[0] + r + .22
    za = min(za, zb - .02 if cab != "fc" else zb + .10)
    room = za - zb2
    if room > .45:
        lt = min(.75, room * .6)
        s = -RH
        m.cbox("fuel_tank", "paint", s * .52, s * (hw - .10), yfr - .42, yfr - .10, za - lt, za, .05)
        for z in (za - .12, za - lt + .12):
            m.box("tank_strap", "black", s * .47, s * (hw - .092), yfr - .43, yfr - .09, z - .02, z + .02)
        m.lathe("tank_filler", "brass", [(.045, 0), (.045, .05), (.055, .05), (.055, .075)], (s * (hw - .20), yfr - .11, za - lt / 2), (0, 1, 0), 10)
        s = RH
        for z in (za - .33, za - .09):
            m.box("battery_bracket", "black", s * .43, s * (hw - .24), yfr - .385, yfr - .34, z - .02, z + .02)
            m.box("battery_hanger", "black", s * .435, s * .475, yfr - .385, yfr - .06, z - .02, z + .02)
        m.cbox("battery_box", "black", s * .47, s * (hw - .22), yfr - .36, yfr - .08, za - .40, za - .02, .02)
        if room > .95:
            for z in (za - .82, za - .54):
                m.box("tool_box_hanger", "black", s * .435, s * .478, yfr - .30, yfr - .06, z - .02, z + .02)
            m.box("tool_box", "paint", s * .47, s * (hw - .12), yfr - .34, yfr - .06, za - .90, za - .46)
            m.box("tool_box_hasp", "steel", s * (hw - .13), s * (hw - .108), yfr - .20, yfr - .14, za - .70, za - .66)
        if room > 1.7:
            p = (0, yfr - .30, za - 1.35)
            m.box("spare_carrier", "black", -.44, .44, yfr - .20, yfr - .16, za - 1.75, za - .95) if False else None
    if c["body"] in ("gs", "drop", "flat", "gun") and cab != "fc" and L > 5 and z1 - z0 > 3:
        pass
    # rear end
    zt = z0
    m.box("rear_cross_member", "black", -X - .04, X + .04, yfr - .20, yfr + .0, zt + .10, zt + .16)
    for s in (1, -1):
        m.box("tail_lamp_bracket", "black", s * (hw - .32), s * (hw - .12), yf - .20, yf - .10, zt + .004, zt + .034)
        tail_lamp(m, s, (s * (hw - .22), yf - .155, zt - .02), .038)
        m.box("rear_reflector", "red", s * (hw - .36), s * (hw - .32), yf - .18, yf - .14, zt - .014, zt + .01)
    if c["body"] in ("tipper", "recovery", "fire", "hup", "tanker"):         # no rear rave to carry the lamps
        m.box("rear_lamp_bar", "black", -hw + .10, hw - .10, yf - .215, yf - .175, zt + .006, zt + .04)
        for s in (1, -1):
            m.beam("lamp_bar_arm", "black", (s * X, yfr - .06, zt + .14), (s * X, yf - .195, zt + .02), .04, .03)
    reg = registration(id_, mil)
    if c.get("raf"):
        reg = "RAF 128 407"
    m.box("plate_bracket", "black", -.28, .28, yf - .23, yf - .107, zt - .0005, zt + .0155)
    plate(m, reg, (0, yf - .165, zt - .022), "z-", .50, .12)
    tow_hitch(m, max(.55, yfr - .10), zt + .09 - .0)
    m.layout["hitch"][2] = round(zt - .02, 4)
    zbp = zfront + (.05 if cab != "cmp" else .06)
    ybp = max(.52, yfr - .10) if cab != "fc" else yfr - .12
    hb = Wd / 2 - .06
    m.cbox("front_bumper", "paint" if mil or not chrome else "chrome", -hb, hb, ybp - .09, ybp + .09, zbp - .04, zbp, .02)
    for s in (1, -1):
        m.box("bumper_iron", "black", s * (X - .03), s * (X + .03), ybp - .07, ybp + .07, zfront - .30, zbp - .035)
        if mil:
            m.tube("tow_hook", "steel", [(s * X, ybp + .09, zbp - .02), (s * X, ybp + .16, zbp + .0), (s * X, ybp + .15, zbp + .07), (s * X, ybp + .10, zbp + .07)], .016, 6)
    plate(m, reg, (-RH * .0, ybp + (.0 if cab == "fc" else .0), zbp + .022), "z+", .50, .12)
    if c.get("raf"):
        for s, k in SIDES:
            zz = (z1d + zbd) / 2
            m.group(f"$door_f{k}")
            m.decal(("raf",), (s * (sh.X(belt - .28, zz) + .004), belt - .28, zz), .30, .30, "x+" if s > 0 else "x-", .005)
            m.into()
    if mil and c.get("camo") and cab == "fc":
        m.decal(("star",), (0, sh.roofP(.5, 0)[1] + .008, (zw1 + zb) / 2), .62, .62, "y+", .012)
    finish(m, c, trk, r, zf, zrs, rw, yfr, ze, z0, zfront, belt, H, hw, chw, zw0, zb)
    return m.save()


def tallrear(c):
    return False


def tallflat(c):
    return bool(c.get("tall"))


def finish(m, c, trk, r, zf, zrs, rw, yfr, ze, z0, zfront, belt, H, hw, chw, zw0, zb):
    for k in ("_cab_front", "_roof"):
        m.layout.pop(k, None)
    dual = wheels_gb.W[rw].get("dual", 0)
    m.layout.update(kind="truck", wheel=c["wheel"], wheels=[dict(pos=[round(s * trk / 2, 4), round(r, 4), round(zf, 4)], steer=True, mirror=s < 0) for s in (1, -1)] +
                    [dict(pos=[round(s * (trk / 2 - (.07 if dual else 0)), 4), round(r, 4), round(z, 4)], steer=False, mirror=s < 0, part=rw) for z in zrs for s in (1, -1)],
                    engine=[0, round(yfr + .25, 3), round(ze, 3)])
    n = max(3, round((zfront - z0) / 1.25))
    w = min(hw, 1.1)
    top = belt if c["body"] in ("drop", "flat", "tipper", "none") else min(H, 2.9)
    bx = []
    for k in range(n):
        z = lerp(z0 + .5, zfront - .55, k / (n - 1))
        y1 = top if z < zb else min(belt + .6, H)
        for s in (1, -1):
            bx.append([round(s * w / 2, 3), round((yfr - .1 + y1) / 2, 3), round(z, 3), round(w, 3), round(y1 - yfr + .1, 3)])
    m.layout["body"] = bx


def cmp_nose(m, c, L):
    """Snub nose of the CMP number 13 cab: full-width flat-sided bonnet, forward-leaning screens, wide grille."""
    g = lambda k: L[k]
    zr, zw0, chw, yfr, belt, sill, r, zf, ax, Wd = (g(k) for k in ("zr", "zw0", "chw", "yfr", "belt", "sill", "r", "zf", "ax", "Wd"))
    mil = True
    yb0 = yfr - .02
    st = [(zr - .19, chw * .64, yb0, belt - .245, 7.), (lerp(zr, zw0, .45), chw * .80, yb0, belt - .08, 6.), (zw0 - .015, chw * .985, yb0, belt + .012, 12.)]
    bx = bonnet(m, st, hinge=None, k=19)
    for s in (1, -1):
        m.sheet("cab_kick_panel", "paint", lambda u, v: (s * chw * .975, lerp(sill, yb0 + .08, v), lerp(zw0 + .02, zw0 - .10, u)), (0, 1), (0, 1), .03, ref=(0, 1, zw0))
        m.beam("bonnet_seam", "black", (s * chw * .42, bx.top(zr - .1) + .001, zr - .10), (s * chw * .55, bx.top(zw0 + .05) + .001, zw0 + .05), .010, .008)
    for z in np.linspace(zw0 + .16, zr - .22, 4):
        m.box("bonnet_vent", "black", -.22, .22, bx.top(z) - .004, bx.top(z) + .012, z - .012, z + .012)
    gw = chw * .56
    y0, y1 = yfr + .04, belt - .30
    GP = lambda u, v, d=0.: (u * gw, lerp(y0, y1, v), zr - .10 * v - .05 * abs(u) ** 2.5 + d)
    us, vs = np.linspace(-1, 1, 7), np.linspace(0, 1, 4)
    m.sheet("radiator_core", "mesh", lambda u, v: GP(u, v, -.03), us, vs, .06, ref=(0, 1, zr - 5))
    m.sheet("grille_surround", "paint", lambda u, v: GP(u, v, .01), sorted({-1.16, 1.16, *us}), sorted({-.10, 1.12, *vs}), .22, [(-1, 1, 0, 1)], ref=(0, 1, zr - 5))
    if c.get("ford"):
        for k in range(8):
            m.tube("grille_bar", "paint", [GP(u, (k + .5) / 8, .004) for u in np.linspace(-1.02, 1.02, 5)], .010, 5)
        m.decal(("text", "FORD", "#46502f", "#d8d2bd"), (0, y1 + .028, GP(0, 1.06)[2] + .016), .15, .044, "z+", .006)
    else:
        for k in range(-3, 9):
            a, b = -1 + k * .25, -1 + k * .25 + .9
            for p, q in (((a, 0), (b, 1)), ((b, 0), (a, 1))):
                u0, u1 = max(-1, min(1, p[0])), max(-1, min(1, q[0]))
                f = lambda uu, p=p, q=q: (uu - p[0]) / (q[0] - p[0])
                if u1 != u0:
                    m.tube("grille_mesh", "paint", [GP(u0, f(u0), .004), GP((u0 + u1) / 2, f((u0 + u1) / 2), .004), GP(u1, f(u1), .004)], .007, 4)
        m.decal(("text", "CHEVROLET", "#46502f", "#d8d2bd"), (0, y1 + .028, GP(0, 1.06)[2] + .016), .30, .044, "z+", .006)
    R = r + .10
    xo = Wd / 2 - .01
    yb = yfr - .12
    pth = [(zf + R * 1.02, ax + R * .22), (zf + R * .86, ax + R * .80), (zf + R * .45, ax + R + .05), (zf - R * .45, ax + R + .05), (zf - R * .92, ax + R * .62), (zf - R - .14, yb + .02)]
    q = spline(pth, 17)
    zc = lambda u: float(np.interp(u * 16, np.arange(17), q[:, 0]))
    for s in (1, -1):
        wing(m, "front_wing", s, pth, lambda u: max(.42, bx.hw(zc(u)) - .06) if zc(u) > zw0 else chw - .05, xo, "paint", lip=[(0, .05), (.5, .08), (1, .02)], crown=.01, n=17)
        m.sheet("engine_valance", "black", lambda u, v: (s * .44, lerp(yfr - .14, yb0 + .05, v), lerp(zr - .10, zw0, u)), (0, 1), (0, 1), .012, ref=(0, .5, zf))
        x = chw * .80
        headlamp(m, s, (s * x, ax + R + .16, zf + R * .62 + .08), .095, body="paint", stand=(s * x, ax + R * .84, zf + R * .46), rim="paint", hood=s < 0)
        m.tube("lamp_guard", "paint", [(s * (x - .12), ax + R * .78, zf + R * .62 + .14), (s * (x - .12), ax + R + .27, zf + R * .62 + .18), (s * (x + .12), ax + R + .27, zf + R * .62 + .18), (s * (x + .12), ax + R * .78, zf + R * .62 + .14)], .010, 5)
        m.lathe("side_lamp", "paint", [(.030, -.05), (.032, .02)], (s * (xo - .07), ax + R + .085, zf + .05), (0, 0, 1), 10)
        m.lathe("side_lamp_lens", "lens", [(.027, .018), (.018, .03)], (s * (xo - .07), ax + R + .085, zf + .05), (0, 0, 1), 10)
        zs = g("zbd")
        za = zf - R - .12
        if za - zs > .15:
            m.box("cab_step", "steel", s * (chw - .22), s * xo, yb - .015, yb + .012, zs + .02, za)
            for z in (zs + .08, za - .06):
                m.beam("step_bracket", "black", (s * .42, yfr - .10, z), (s * (xo - .05), yb - .015, z), .05, .025)


def body_hup(m, c, sh, z1, z0, yf, hw, yfr, zb, Hc, belt):
    """Heavy utility, personnel: steel estate body continuing the cab line, with side windows and folding seats."""
    z1 = zb + .0
    H = Hc
    m.box("cargo_floor", "wood", -hw + .05, hw - .05, yf - .04, yf, z0 + .03, z1 - .005)
    for s in (1, -1):
        m.box("floor_sill", "wood", s * .38, s * .48, yfr, yf - .038, z0 + .05, z1 - .03)
    zc = (z0 + z1) / 2
    boxbody(m, z1 - .004, z0, yf - .06, hw - .01, H + .02, windows=[(z0 + .16, zc - .06, belt + .06, H - .22), (zc + .06, z1 - .16, belt + .06, H - .22)])
    for z, n in ((lerp(z0, z1, .66), 0), (lerp(z0, z1, .28), 1)):
        m.cbox("folding_seat", "seat", -hw + .16, hw - .16, yf + .30, yf + .40, z - .20, z + .20, .03)
        m.prism("folding_seat_back", "seat", [(z - .18, yf + .38), (z - .25, yf + .38), (z - .32, yf + .82), (z - .27, yf + .83)], "x", -hw + .16, hw - .16)
        for x in (-hw + .25, 0, hw - .25):
            m.box("folding_seat_leg", "paint", x - .02, x + .02, yf, yf + .31, z - .12, z + .12)
        for x in (.45, -.45):
            seatpos(m, x, yf + .41, z, False, hw, H - .03)
    m.layout["crates"].append(dict(pos=[0, round(yf + .30, 3), round(z0 + .25, 3)], part="utility"))


def morris_quad(m, c, g):
    """Morris-Commercial C8 field artillery tractor with its sloping all-steel crew body."""
    r, trk, zf, zrs, z0, zfront, yfr, hw, ax, ze = (g[k] for k in ("r", "trk", "zf", "zrs", "z0", "zfront", "yfr", "hw", "ax", "ze"))
    Wd, H = c["W"], c["H"]
    zb = zrs[0]
    zr = zfront - .10
    zw0 = zr - .86
    zw1 = zw0 - .16
    chw = hw - .10
    fl = yfr + .06
    belt = fl + .70
    sill = fl - .10
    zt = z0 + .04
    Ra = r + .10
    E = [(zw1, H - .07, chw - .09), (lerp(zw1, zt, .30), H - .035, chw - .08), (lerp(zw1, zt, .52), H - .08, chw - .08), (lerp(zw1, zt, .78), belt + .16, chw - .06), (zt + .02, belt - .32, chw - .05), (zt, belt - .40, chw - .05)]
    C = [(zw1 + .02, H - .04), (lerp(zw1, zt, .30), H), (lerp(zw1, zt, .52), H - .04), (lerp(zw1, zt, .78) - .01, belt + .18), (zt + .0, belt - .30), (zt - .02, belt - .39)]
    sh = Shell(m, zw0, zw1, belt, sill, [(zw0, chw), (lerp(zw0, zt, .7), chw), (zt, chw - .05)], E, C, tuck=.02, lining="paint", crown=8.)
    lo = lambda z: max(sill, ax + math.sqrt(max(0, Ra * Ra - (z - zb) ** 2))) if abs(z - zb) < Ra else sill
    d1 = zw0 - .06
    mid = d1 - .76
    zr2 = max(mid - .82, zb + .05)
    for s, k in SIDES:
        sh.upper("a_post", s, ((zw0 - .001, zw1 - .001), (d1, d1 - .16)))
        sh.lower("a_post_lower", s, zw0 + .02, d1, nv=4, nu=2)
        sh.door(s, "f" + k, d1, mid + .03, sill + .02, zft=d1 - .16, handle="steel")
        sh.lower("b_post_lower", s, mid + .03, mid - .03, nv=3); sh.upper("b_post", s, (mid + .03, mid - .03))
        sh.door(s, "r" + k, mid - .03, zr2, lambda z: lo(z) + .02, handle="steel")
        sh.side("sill_panel", s, (zw0, zb + Ra), sill - .08, sill + .02, nv=2, lining=False)
        sh.full("rear_quarter", s, zr2, zt + .002, lo, nu=14)
        wheelhouse(m, s, zb, ax, Ra + .002, chw - .46, chw - .03)
        m.sheet("rear_wing", "paint", lambda u, v: (s * lerp(chw - .03, Wd / 2 - .02, v), ax + Ra * math.sin(u) + .01, zb + Ra * math.cos(u)), np.radians(np.linspace(8, 172, 11)), (0, 1), .016, ref=(s * hw, ax, zb))
    sh.roof([(H - .16, belt + .24, -.62, -.10), (H - .16, belt + .24, .10, .62)] if False else [], gutter="paint")
    q = [sh.roofP(u, v) for u, v in ((.60, -.45), (.60, .45), (.88, .45), (.88, -.45))]
    m.tube("rear_hatch_frame", "black", [sh.roofP(u, v) for u, v in [(.58, v) for v in np.linspace(-.5, .5, 5)] + [(u, .5) for u in np.linspace(.58, .9, 5)[1:]] + [(.9, v) for v in np.linspace(.5, -.5, 5)[1:]] + [(u, -.5) for u in np.linspace(.9, .58, 5)[1:-1]]], .010, 4, closed=True)
    m.sheet("tail_plate", "paint", lambda u, v: (u * (chw - .055), lerp(sill - .06, belt - .36, v), zt - .002), (-1, 1), (0, 1), .03, ref=(0, 1, zt + 4), inner="paint")
    sh.windscreen(split=True, border=.05, wipers=2)
    bx = bonnet(m, [(zr - .08, .52, yfr - .04, belt - .16, 5.), (lerp(zr, zw0, .5), .62, yfr - .04, belt - .06, 5.5), (zw0 + .10, chw * .92, yfr - .04, belt + .0, 8.)], hinge="paint")
    m.sheet("scuttle", "paint", lambda u, v: [(lerp(chw * .92, chw, u) * math.copysign(abs(math.cos(math.pi * v)) ** (2 / 14), math.cos(math.pi * v))), sill + (belt + .015 - sill) * abs(math.sin(math.pi * v)) ** (2 / 14), lerp(zw0 + .12, zw0 - .02, u)], (0, .5, 1), np.linspace(0, 1, 21), .025, ref=(0, fl + .3, zw0), inner="paint")
    louvres(m, bx, yfr + .14, belt - .24, zw0 + .20, zr - .22, 7)
    RP = lambda u, v, d=0.: (u * .42, lerp(yfr + .02, belt - .24, v), zr - .03 * v + d)
    m.sheet("radiator_core", "mesh", lambda u, v: RP(u, v, -.03), (-1, 0, 1), (0, 1), .05, ref=(0, 1, zr - 5))
    m.sheet("radiator_shell", "paint", lambda u, v: RP(u, v, .01), (-1.16, -1, 0, 1, 1.16), (-.12, 0, 1, 1.14), .14, [(-1, 1, 0, 1)], ref=(0, 1, zr - 5))
    for u in np.linspace(-.9, .9, 11):
        m.tube("grille_bar", "paint", [RP(u, -.02, .008), RP(u, 1.02, .008)], .008, 4)
    R = r + .10
    xo = Wd / 2 - .02
    pth = [(zf + R * .98, ax + R * .3), (zf + R * .80, ax + R * .84), (zf + R * .4, ax + R + .04), (zf - R * .45, ax + R + .04), (zf - R * .96, ax + R * .55), (zf - R - .16, yfr - .16)]
    qq = spline(pth, 17)
    zc = lambda u: float(np.interp(u * 16, np.arange(17), qq[:, 0]))
    for s in (1, -1):
        wing(m, "front_wing", s, pth, lambda u: max(.40, bx.hw(zc(u)) - .04) if zc(u) > zw0 + .1 else chw - .05, xo, "paint", lip=[(0, .04), (.5, .06), (1, .01)], crown=.012, n=17)
        m.sheet("engine_valance", "black", lambda u, v: (s * .46, lerp(yfr - .14, yfr + .05, v), lerp(zr - .10, zw0 + .1, u)), (0, 1), (0, 1), .012, ref=(0, .5, zf))
        headlamp(m, s, (s * .78, ax + R + .15, zf + R * .62 + .10), .10, body="paint", stand=(s * .78, ax + R * .84, zf + R * .46), rim="paint", hood=s < 0)
        m.box("side_step", "steel", s * (chw - .10), s * (xo - .02), yfr - .175, yfr - .15, zb + Ra + .05, zf - R - .13)
        for z in (zb + Ra + .12, zf - R - .2):
            m.beam("step_bracket", "black", (s * .42, yfr - .10, z), (s * (xo - .06), yfr - .17, z), .05, .025)
        tail_lamp(m, s, (s * (chw - .22), sill + .12, zt - .04), .038)
        mirror(m, s, (s * sh.X(belt + .12, zw0 - .03), belt + .15, zw0 - .05), .18, .08, .06, "black")
        for z in (-.5, .5):
            pass
    zz0 = zb + Ra + .01
    m.box("cab_floor", "floor", -chw + .035, chw - .035, fl - .03, fl, zz0 - .02, zw0 + .08)
    m.box("rear_floor", "floor", -chw + .46, chw - .46, fl - .02, fl + .01, zt + .02, zz0)
    for s in (1, -1):
        for z in (zt + .2, zz0 - .1, zw0 - .3):
            m.box("body_mount", "black", s * .36, s * .52, yfr - .005, fl - .018, z - .05, z + .05)
    x_dr = RH * .50
    dashboard(m, chw - .09, belt - .015, zw0 - .08, x_dr, .18, "paint")
    m.box("dash_shelf", "paint", -chw + .08, chw - .08, belt - .05, belt - .02, zw0 - .06, zw0 + .06)
    sy = fl + .38
    zs = zw0 - .48
    steering_wheel(m, x_dr, sy + .30, zw0 - .27, 42, .22, .60, 4)
    pedals(m, x_dr, fl, zw0 + .0)
    gear_lever(m, 0, fl, zw0 - .26, .46)
    for s in (1, -1):
        seat(m, s * .10, s * (chw - .10), sy, zs, .42, .46, base=fl)
    seatpos(m, x_dr, sy, zs - .22, True, Wd / 2, H - .05)
    seatpos(m, -x_dr, sy, zs - .22, False, Wd / 2, H - .05)
    zz = zs - .80
    m.cbox("crew_bench", "seat", -chw + .12, chw - .12, sy - .10, sy + .02, zz - .40, zz, .03)
    m.box("crew_bench_base", "paint", -chw + .48, chw - .48, fl, sy - .09, zz - .36, zz - .04)
    m.prism("crew_bench_back", "seat", [(zz - .32, sy - .02), (zz - .42, sy - .02), (zz - .48, sy + .42), (zz - .42, sy + .43)], "x", -chw + .12, chw - .12)
    for x in (-.62, 0, .62):
        seatpos(m, x, sy + .03, zz - .20, False, Wd / 2, H - .10)
    m.box("ammunition_rack", "paint", -chw + .50, chw - .50, fl, fl + .42, zt + .08, zz - .58)
    m.layout["crates"].append(dict(pos=[0, round(fl + .50, 3), round((zt + zz - .5) / 2, 3)], part="utility"))
    reg = registration(c.get("id", "quad"), True)
    plate(m, reg, (0, sill + .10, zt - .016), "z-", .50, .12)
    tow_hitch(m, yfr - .10, zt - .02)
    m.box("tow_beam", "black", -.45, .45, yfr - .18, yfr - .02, zt + .0, zt + .10)
    ybp = yfr - .10
    m.cbox("front_bumper", "paint", -xo + .04, xo - .04, ybp - .09, ybp + .09, zfront + .01, zfront + .05, .02)
    for s in (1, -1):
        m.box("bumper_iron", "black", s * .39, s * .45, ybp - .07, ybp + .07, zfront - .30, zfront + .015)
    plate(m, reg, (0, ybp, zfront + .064), "z+", .50, .12)
    m.layout["closed"] = [0, round(belt + .15, 3), round(zs - .3, 3)]
    finish(m, dict(c, body="none"), trk, r, zf, zrs, c["wheel"], yfr, ze, z0, zfront, belt + .5, H, hw, chw, zw0, zt)
    return m.save()
