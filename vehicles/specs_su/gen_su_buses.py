"""Generates Blockbench MCP specs for all 5 Soviet Public Transportation Buses at 1:1 scale:
  - su_gaz_03_30 (GAZ-03-30, 1933-1950, 5.30 x 2.10 x 2.53 m, wb 3.34 m, bonneted GAZ-AA bus)
  - su_zis_8     (ZIS-8,     1934-1938, 7.37 x 2.30 x 2.75 m, wb 4.42 m, angular prewar ZIS-5 bus)
  - su_zis_16    (ZIS-16,    1938-1941, 8.525 x 2.40 x 2.80 m, wb 4.97 m, streamlined Art-Deco city bus)
  - su_zis_154   (ZIS-154,   1947-1950, 9.50 x 2.50 x 2.94 m, wb 5.46 m, cab-over diesel-electric transit bus)
  - su_zis_155   (ZIS-155,   1949-1957, 8.26 x 2.50 x 2.94 m, wb 4.09 m, cab-over red/amber municipal transit bus)
All feature genuine transparent `window` & `$window_door_*` glazing, full passenger seat interiors, grab rails,
driver dashboards, functional doors, steering wheels, headlights, taillights & brake lights, and zero bodywork gaps.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb_su import Spec

BUSES = {
    "su_gaz_03_30": dict(
        L=5.30, W=2.10, H=2.53, wb=3.34, r=0.425, cabover=False, nose="gaz_aa",
        front=2.45, rear=-2.85, zf=0.98, windows=4, rows=4,
        upper="#d8cca8", lower="#3e4e38", trim="#2a3326",
        subject="1936 GAZ-03-30 Soviet seventeen-seat bus on GAZ-AA chassis: GAZ-AA rounded radiator and bonnet, "
                "wooden-framed bus body with four side windows, right-side entrance door, cream upper and olive-green lower livery",
    ),
    "su_zis_8": dict(
        L=7.37, W=2.30, H=2.75, wb=4.42, r=0.445, cabover=False, nose="zis_5",
        front=3.15, rear=-4.22, zf=1.50, windows=5, rows=5,
        upper="#dfd5b8", lower="#74231e", trim="#4a1612",
        subject="1936 ZIS-8 Soviet twenty-one-seat city bus on lengthened ZIS-5 chassis: upright rectangular ZIS "
                "radiator and louvred bonnet, tall angular passenger body with five large windows, roof route box and "
                "rear ladder, cream and crimson Moscow livery",
    ),
    "su_zis_16": dict(
        L=8.525, W=2.40, H=2.80, wb=4.97, r=0.445, cabover=False, nose="zis_16_stream",
        front=3.55, rear=-4.975, zf=1.82, windows=6, rows=6,
        upper="#e2ded0", lower="#274666", trim="#c2c6ca",
        subject="1938 ZIS-16 streamlined Soviet city bus: sloped Art-Deco rounded radiator grille, teardrop front "
                "mudguards, raked split windscreen, rounded roofline with destination header, ivory and cobalt-blue livery",
    ),
    "su_zis_154": dict(
        L=9.50, W=2.50, H=2.94, wb=5.46, r=0.500, cabover=True, nose="cabover_154",
        front=4.55, rear=-4.95, zf=4.40, windows=7, rows=7, clerestory=True,
        upper="#e6e2d2", lower="#2a6278", trim="#c8ccce",
        subject="1947 ZIS-154 Soviet postwar rear-engine diesel-electric forward-control transit bus: flat curved "
                "tram-style front with twin windscreens and route indicator, upper standee clerestory windows, two "
                "right-side folding doors, cream and turquoise-blue Moscow livery",
    ),
    "su_zis_155": dict(
        L=8.26, W=2.50, H=2.94, wb=4.09, r=0.500, cabover=True, nose="cabover_155",
        front=3.95, rear=-4.31, zf=3.80, windows=5, rows=6, clerestory=True,
        upper="#d9a438", lower="#9c261e", trim="#cfd3d6",
        subject="1949 ZIS-155 Soviet postwar forward-control municipal city bus: flat rounded front with chrome "
                "trim and circular headlights, five side window bays with upper skylight windows, two right-side "
                "passenger doors, classic red and amber-yellow Soviet bus livery",
    ),
}


def build_bus(bid, C):
    FA, RA = C["wb"] / 2, -C["wb"] / 2
    hw = C["W"] / 2
    r = C["r"]
    FRONT, REAR, zf = C["front"], C["rear"], C["zf"]
    H = C["H"]
    fl = 0.78 if C["cabover"] else 0.88
    belt = 1.48 if C["cabover"] else 1.52
    wtop = 2.08 if C["cabover"] else 2.12
    yc = 2 * r + 0.08

    S = Spec(
        bid, C["subject"],
        {"lower": C["lower"], "upper": C["upper"], "trim": C["trim"], "tyre": "#252626",
         "glass": "#9eb6c2", "seat": "#5c3428", "metal": "#5a5e5c", "lens": "#fff1c8"},
        ["panoramic passenger window band", "full transit seating and grab rails", "illuminated route header"],
        cabin_cam=[[0.0, fl + 1.05, (zf + REAR) / 2], [0.25, fl + 0.75, zf - 0.5]],
    )
    b = S.box

    # ---- Doors: driver door on left, passenger entrance door(s) on right
    dw = 0.82
    dz_drv = zf - 0.92 if C["cabover"] else zf - 0.07
    S.group("$door_l", [hw, fl + 0.55, dz_drv])
    dz_fr = (FA + r + 0.95) if C["cabover"] else zf - 0.07
    S.group("$door_r", [-hw, fl + 0.55, dz_fr])
    has_rear_door = C["cabover"]
    dz_rr = REAR + 1.45
    if has_rear_door:
        S.group("$door_rr", [-hw, fl + 0.55, dz_rr])

    swx = 0.56 if C["cabover"] else 0.44
    swz = zf - 0.42 if C["cabover"] else zf - 0.32
    swy = fl + 0.74
    S.group("$steering_wheel", [swx, swy, swz], [24 if C["cabover"] else 38, 0, 0])

    hl_z = FRONT - 0.06 if C["cabover"] else FRONT - 0.24
    hl_x = hw - 0.28 if C["cabover"] else 0.74
    hl_y = 1.08 if C["cabover"] else 1.24
    for s, x in (("l", hl_x), ("r", -hl_x)):
        S.group(f"&headlight_{s}", [x, hl_y, hl_z])
    for s, x in (("l", hw - 0.18), ("r", -(hw - 0.18))):
        S.group(f"&taillight_{s}", [x, 0.96, REAR + 0.08])
        S.group(f"&brakelight_{s}", [x, 1.06, REAR + 0.08])

    # ---- Chassis & axles
    b("frame_rail_l", 0.40, 0.50, 0.50, 0.68, REAR + 0.24, FRONT - 0.20, mirror=True)
    b("axle_front", -(hw - 0.22), hw - 0.22, r - 0.06, r + 0.06, FA - 0.06, FA + 0.06)
    b("axle_rear", -(hw - 0.20), hw - 0.20, r - 0.07, r + 0.07, RA - 0.07, RA + 0.07)
    # leaf springs hang both axles from the frame rails
    b("spring_front_l", 0.41, 0.49, r + 0.04, 0.52, FA - 0.45, FA + 0.45, mirror=True)
    b("spring_rear_l", 0.41, 0.49, r + 0.05, 0.52, RA - 0.60, RA + 0.60, mirror=True)
    b("diff_rear", -0.18, 0.18, r - 0.15, r + 0.15, RA - 0.18, RA + 0.18)
    b("prop_shaft", -0.05, 0.05, r + 0.02, r + 0.10, RA + 0.18, FA - 0.40)

    # ---- Bonnet (for prewar bonneted buses: GAZ-03-30, ZIS-8, ZIS-16)
    if not C["cabover"]:
        bw = 0.46 if C["nose"] == "gaz_aa" else 0.52
        by = 1.44 if C["nose"] == "gaz_aa" else 1.54
        zg = FRONT - 0.14
        b("engine_block", -0.30, 0.30, 0.56, by - 0.28, zf, zg - 0.22)
        b("bonnet_top", -bw + 0.08, bw - 0.08, by - 0.06, by, zf - 0.02, zg - (0.22 if C["nose"] == "zis_16_stream" else 0.04))
        S.slope_x("bonnet_shoulder_l", bw - 0.08, by - 0.01, bw, by - 0.10, zf - 0.02, zg - 0.06, t=0.04, mirror=True)
        b("bonnet_side_l", bw - 0.04, bw, 0.68, by - 0.09, zf - 0.02, zg - 0.05, mirror=True)
        if C["nose"] == "zis_16_stream":
            S.slope("bonnet_nose", -bw + 0.06, bw - 0.06, zg - 0.22, by - 0.02, FRONT - 0.04, 0.78, t=0.06)
        b("radiator_shell", -bw, bw, 0.68, by + 0.01, zg - 0.06, zg + 0.02)
        b("cowl_flare_l", bw - 0.02, hw, 0.68, belt, zf - 0.04, zf + 0.06, mirror=True)
        S.slope("fender_front_l", bw - 0.02, hw - 0.02, FRONT - 0.06, 0.78, FA + 0.34, yc + 0.04, mirror=True)
        b("fender_crown_l", bw - 0.02, hw - 0.02, yc, yc + 0.05, FA - 0.34, FA + 0.34, mirror=True)
        S.slope("fender_back_l", bw - 0.02, hw - 0.02, FA - 0.34, yc + 0.04, zf - 0.02, 0.66, mirror=True)
        b("bumper_front", -hw + 0.04, hw - 0.04, 0.56, 0.70, FRONT - 0.08, FRONT)
        b("bumper_iron_f_l", 0.40, 0.48, 0.54, 0.64, FRONT - 0.24, FRONT - 0.06, mirror=True)
    else:
        # Forward-control cab-over front wall (ZIS-154 / ZIS-155) — open windscreen bays!
        b("front_lower_wall", -hw + 0.04, hw - 0.04, 0.54, belt + 0.02, zf - 0.06, FRONT - 0.06)
        b("front_corner_l", hw - 0.10, hw, 0.54, belt + 0.02, zf - 0.14, FRONT - 0.08, mirror=True)
        S.slope("front_pillar_l", hw - 0.09, hw, FRONT - 0.09, belt, zf - 0.18, wtop + 0.10, t=0.07, mirror=True)
        S.slope("front_center_post", -0.035, 0.035, FRONT - 0.09, belt, zf - 0.18, wtop + 0.10, t=0.05)
        b("bumper_front", -hw - 0.01, hw + 0.01, 0.52, 0.66, FRONT - 0.06, FRONT + 0.02)
        b("bumper_iron_f_l", 0.40, 0.48, 0.52, 0.64, FRONT - 0.24, FRONT - 0.04, mirror=True)
        if bid == "su_zis_155":
            b("engine_doghouse", -0.32, 0.22, fl, fl + 0.44, zf - 0.85, zf + 0.10)
        else:
            b("rear_engine_bay", -hw + 0.12, hw - 0.12, 0.58, 1.38, REAR + 0.12, REAR + 0.92)

    # ---- Passenger Saloon Body (exact event-breakpoint skirts — zero gaps around wheel arches & doors!)
    z_body_front = (FRONT - 0.12) if C["cabover"] else zf
    b("bus_floor", -hw + 0.02, hw - 0.02, fl - 0.08, fl, REAR + 0.10, z_body_front)

    def side_skirt(side_name, sx, door_spans):
        x0, x1 = (hw - 0.05, hw) if sx > 0 else (-hw, -(hw - 0.05))
        z_lo_all, z_hi_all = REAR + 0.10, z_body_front
        pts = {round(z_lo_all, 4), round(z_hi_all, 4), round(RA - r - 0.12, 4), round(RA + r + 0.12, 4)}
        if C["cabover"]:
            pts.update([round(FA - r - 0.10, 4), round(FA + r + 0.10, 4)])
        for d0, d1 in door_spans:
            pts.update([round(max(z_lo_all, min(z_hi_all, d0)), 4), round(max(z_lo_all, min(z_hi_all, d1)), 4)])
        z_sorted = sorted(z for z in pts if z_lo_all - 1e-5 <= z <= z_hi_all + 1e-5)
        runs = []
        for za, zb in zip(z_sorted[:-1], z_sorted[1:]):
            if zb - za < 1e-4:
                continue
            zm = (za + zb) / 2
            in_door = any(d1 + 1e-4 <= zm <= d0 - 1e-4 for d0, d1 in door_spans)
            in_fa = C["cabover"] and (FA - r - 0.10 + 1e-4 <= zm <= FA + r + 0.10 - 1e-4)
            in_ra = (RA - r - 0.12 + 1e-4 <= zm <= RA + r + 0.12 - 1e-4)
            if in_door:
                ylo, yhi = 0.48, fl
            elif in_fa or in_ra:
                ylo, yhi = yc, belt
            else:
                ylo, yhi = 0.54, belt
            if runs and abs(runs[-1][2] - ylo) < 1e-4 and abs(runs[-1][3] - yhi) < 1e-4:
                runs[-1][1] = zb
            else:
                runs.append([za, zb, ylo, yhi])
        for idx, (za, zb, ylo, yhi) in enumerate(runs):
            if yhi > ylo + 0.02:
                b(f"skirt_{side_name}_{idx}", x0, x1, ylo, yhi, za, zb)

    side_skirt("left", 1, [(dz_drv, dz_drv - dw)])
    r_doors = [(dz_fr, dz_fr - dw)] + ([(dz_rr, dz_rr - dw)] if has_rear_door else [])
    side_skirt("right", -1, r_doors)

    # Wheel wells inside arches so underside & side rays have zero see-through cavities
    b("wheel_house_rear_l", hw - 0.48, hw - 0.03, 0.54, yc + 0.04, RA - r - 0.14, RA + r + 0.14, mirror=True)
    if C["cabover"]:
        b("wheel_house_front_l", hw - 0.44, hw - 0.03, 0.54, yc + 0.04, FA - r - 0.12, FA + r + 0.12, mirror=True)

    # Upper window belt, cant rail, pillars, roof & rounded rear wall
    b("belt_rail_l", hw - 0.055, hw + 0.005, belt - 0.04, belt + 0.04, REAR + 0.12, z_body_front, mirror=True)
    b("cant_rail_l", hw - 0.05, hw, wtop, wtop + 0.20, REAR + 0.12, z_body_front, mirror=True)
    b("bus_roof", -hw + 0.14, hw - 0.14, H - 0.07, H, REAR + 0.22, z_body_front - 0.06)
    if not C.get("clerestory"):
        S.slope_x("roof_crown_l", hw - 0.15, H - 0.02, hw, wtop + 0.18, REAR + 0.20, z_body_front - 0.06, t=0.06, mirror=True)
    else:
        l_hi_c = dz_drv - dw - 0.015
        r_hi_c = dz_fr - dw - 0.015
        r_lo_c = (dz_rr + 0.015) if has_rear_door else (REAR + 0.26)
        S.slope_x("roof_crown_fl", hw - 0.15, H - 0.02, hw, wtop + 0.18, l_hi_c, z_body_front - 0.06, t=0.06)
        S.slope_x("roof_crown_fr", -hw, wtop + 0.18, -(hw - 0.15), H - 0.02, r_hi_c, z_body_front - 0.06, t=0.06)
        S.slope_x("roof_crown_rl", hw - 0.15, H - 0.02, hw, wtop + 0.18, REAR + 0.20, REAR + 0.27, t=0.06)
        S.slope_x("roof_crown_rr", -hw, wtop + 0.18, -(hw - 0.15), H - 0.02, REAR + 0.20, r_lo_c, t=0.06)
    b("front_header_cap", -hw + 0.02, hw - 0.02, wtop + 0.06, H - 0.02,
      (zf - 0.22 if C["cabover"] else z_body_front - 0.12), z_body_front + 0.02)
    b("rear_wall_lower", -hw + 0.04, hw - 0.04, 0.56, belt, REAR + 0.08, REAR + 0.16)
    b("rear_wall_upper", -hw + 0.04, hw - 0.04, belt, wtop + 0.18, REAR + 0.08, REAR + 0.16)
    b("rear_pillar_center", -0.10, 0.10, belt, wtop + 0.18, REAR + 0.08, REAR + 0.16)
    b("rear_corner_l", hw - 0.10, hw, 0.56, wtop + 0.20, REAR + 0.08, REAR + 0.26, mirror=True)
    S.slope("rear_roof_cap", -hw + 0.08, hw - 0.08, REAR + 0.10, wtop + 0.17, REAR + 0.26, H - 0.02, t=0.06)
    S.slope_fill("rear_roof_side", hw - 0.08, hw, REAR + 0.26, H - 0.03, REAR + 0.10, wtop + 0.18, wtop + 0.16,
                 steps=4, mirror=True)
    b("bumper_rear", -hw, hw, 0.54, 0.66, REAR, REAR + 0.08)

    if not C["cabover"]:
        b("ws_post_l", hw - 0.075, hw - 0.046, belt, wtop + 0.04, zf - 0.085, zf, mirror=True)
        b("ws_post_outer_l", hw - 0.046, hw, belt, wtop + 0.04, zf - 0.068, zf, mirror=True)
        b("ws_post_center", -0.03, 0.03, belt, wtop + 0.04, zf - 0.068, zf)

    # Doors (solid lower panel + upper frame)
    all_doors = [("$door_l", 1, dz_drv), ("$door_r", -1, dz_fr)] + ([("$door_rr", -1, dz_rr)] if has_rear_door else [])
    for gname, sx, dz0 in all_doors:
        x0, x1 = (hw - 0.045, hw) if sx > 0 else (-hw, -(hw - 0.045))
        b(f"panel_{gname[1:]}", x0, x1, 0.56, belt, dz0 - dw, dz0, parent=gname)
        b(f"frame_top_{gname[1:]}", x0, x1, wtop - 0.06, wtop + 0.02, dz0 - dw, dz0, parent=gname)
        b(f"frame_a_{gname[1:]}", x0, x1, belt, wtop, dz0 - 0.06, dz0, parent=gname)
        b(f"frame_b_{gname[1:]}", x0, x1, belt, wtop, dz0 - dw, dz0 - dw + 0.06, parent=gname)

    # Side window pillars & glazing computed independently for left and right sides so asymmetric doors leave zero unglazed gaps!
    def build_window_bay(side, sx, z_hi, z_lo, n_win, add_glass=False):
        x0, x1 = (hw - 0.05, hw) if sx > 0 else (-hw, -(hw - 0.05))
        gx0, gx1 = (hw - 0.032, hw - 0.018) if sx > 0 else (-(hw - 0.018), -(hw - 0.032))
        span = (z_hi - z_lo) / n_win
        if not add_glass:
            for i in range(n_win + 1):
                zp = z_hi - i * span
                p_lo = max(z_lo - 0.01, zp - 0.04)
                p_hi = min(z_hi + 0.01, zp + 0.04)
                if p_hi - p_lo > 0.02:
                    b(f"win_pillar_{i}_{side}", x0, x1, belt, wtop + 0.01, p_lo, p_hi)
                    if C.get("clerestory"):
                        if sx > 0:
                            S.slope_x(f"roof_rib_{i}_l", hw - 0.15, H - 0.02, hw, wtop + 0.18, p_lo, p_hi, t=0.055)
                        else:
                            S.slope_x(f"roof_rib_{i}_r", -hw, wtop + 0.18, -(hw - 0.15), H - 0.02, p_lo, p_hi, t=0.055)
        else:
            for i in range(n_win):
                za = z_hi - (i + 1) * span + 0.035
                zb = z_hi - i * span - 0.035
                S.glass(f"bus_window_{i}_{side}", gx0, gx1, belt + 0.01, wtop - 0.01, za, zb)
                if C.get("clerestory"):
                    if sx > 0:
                        S.slope_x(f"clerestory_{i}_l", hw - 0.14, H - 0.04, hw - 0.01, wtop + 0.19, za, zb,
                                  t=0.02, glass=True)
                    else:
                        S.slope_x(f"clerestory_{i}_r", -(hw - 0.01), wtop + 0.19, -(hw - 0.14), H - 0.04, za, zb,
                                  t=0.02, glass=True)

    l_hi = dz_drv - dw - 0.008
    l_lo = REAR + 0.262
    r_hi = dz_fr - dw - 0.008
    r_lo = (dz_rr + 0.008) if has_rear_door else (REAR + 0.262)
    build_window_bay("l", 1, l_hi, l_lo, C["windows"] + (1 if has_rear_door else 0), add_glass=False)
    build_window_bay("r", -1, r_hi, r_lo, C["windows"], add_glass=False)
    if C["cabover"]:
        S.slope_fill("cab_corner", hw - 0.05, hw, zf - 0.22, wtop + 0.08, FRONT - 0.08, belt, belt,
                     steps=6, mirror=True)
        if zf - 0.16 > dz_drv + 0.01:
            b("cab_pillar_fl", hw - 0.05, hw, belt, wtop + 0.01, dz_drv + 0.004, min(dz_drv + 0.07, zf - 0.14))
            b("cab_seal_fl", hw - 0.065, hw - 0.046, belt, wtop + 0.01, dz_drv - 0.02, dz_drv + 0.02)
        if zf - 0.16 > dz_fr + 0.01:
            b("cab_pillar_fr", -hw, -(hw - 0.05), belt, wtop + 0.01, dz_fr + 0.004, min(dz_fr + 0.07, zf - 0.14))
            b("cab_seal_fr", -(hw - 0.046), -(hw - 0.065), belt, wtop + 0.01, dz_fr - 0.02, dz_fr + 0.02)

    # ================================================================ details & transparent glazing
    S.details()
    # Transparent windscreens, side windows, door windows, rear windows & clerestory windows
    if C["cabover"]:
        S.slope("windscreen_l", 0.035, hw - 0.085, FRONT - 0.09, belt + 0.01, zf - 0.18, wtop + 0.08, t=0.02, glass=True)
        S.slope("windscreen_r", -(hw - 0.085), -0.035, FRONT - 0.09, belt + 0.01, zf - 0.18, wtop + 0.08, t=0.02, glass=True)
        if zf - 0.16 > dz_drv + 0.05:
            S.glass("cab_side_glass_l", hw - 0.032, hw - 0.018, belt + 0.01, wtop - 0.01, dz_drv + 0.05, zf - 0.12)
        if zf - 0.16 > dz_fr + 0.05:
            S.glass("cab_side_glass_r", -(hw - 0.018), -(hw - 0.032), belt + 0.01, wtop - 0.01, dz_fr + 0.05, zf - 0.12)
        if dz_rr - dw > REAR + 0.27:
            b("rear_door_post_r", -hw, -(hw - 0.05), belt, wtop + 0.01, dz_rr - dw - 0.06, dz_rr - dw - 0.002)
            S.glass("rear_bay_glass_r", -(hw - 0.018), -(hw - 0.032), belt + 0.01, wtop - 0.01, REAR + 0.25, dz_rr - dw - 0.05)
    else:
        S.glass("windscreen_l", 0.03, hw - 0.07, belt + 0.02, wtop, zf - 0.04, zf - 0.02)
        S.glass("windscreen_r", -(hw - 0.07), -0.03, belt + 0.02, wtop, zf - 0.04, zf - 0.02)

    build_window_bay("l", 1, l_hi, l_lo, C["windows"] + (1 if has_rear_door else 0), add_glass=True)
    build_window_bay("r", -1, r_hi, r_lo, C["windows"], add_glass=True)

    for gname, sx, dz0 in all_doors:
        gx0, gx1 = (hw - 0.032, hw - 0.018) if sx > 0 else (-(hw - 0.018), -(hw - 0.032))
        S.glass(f"door_glass_{gname[1:]}", gx0, gx1, belt, wtop - 0.05, dz0 - dw + 0.055, dz0 - 0.055, parent=gname)
        hx = sx * (hw + 0.015)
        b(f"door_handle_{gname[1:]}", sx * hw, hx, belt - 0.16, belt - 0.11, dz0 - dw + 0.06, dz0 - dw + 0.18, parent=gname)

    S.glass("rear_window_l", 0.12, hw - 0.22, belt + 0.14, wtop - 0.06, REAR + 0.07, REAR + 0.09, mirror=True)
    b("route_board", -0.56, 0.56, wtop + 0.14, H - 0.08, z_body_front - 0.05, z_body_front + 0.03)
    b("rub_rail_l", hw, hw + 0.018, 0.92, 0.97, REAR + 0.24, z_body_front - 0.18, mirror=True)

    # Grille, headlights, taillights, brake lights, exhaust
    if C["cabover"]:
        S.ribs("front_trim_bar", -hw + 0.28, hw - 0.28, 0.78, 1.24, FRONT - 0.06, FRONT - 0.035, 5, axis="y")
        if bid == "su_zis_154":
            S.ribs("rear_diesel_louvre", -0.65, 0.65, 0.78, 1.26, REAR + 0.06, REAR + 0.08, 7, axis="y")
    else:
        bw = 0.46 if C["nose"] == "gaz_aa" else 0.52
        zg = FRONT - 0.14
        S.ribs("grille_bar", -bw + 0.06, bw - 0.06, 0.76, 1.38, zg + 0.01, zg + 0.035, 9, axis="x")
        S.ribs("bonnet_louvre", bw, bw + 0.012, 0.96, 1.32, zf + 0.20, zg - 0.24, 7, axis="z", mirror=True)
    if bid == "su_zis_8":
        b("rear_ladder_l", 0.72, 0.76, 0.85, H - 0.04, REAR + 0.04, REAR + 0.08, mirror=True)
        b("roof_rack_l", 0.78, 0.82, H, H + 0.08, REAR + 0.50, zf - 0.40, mirror=True)

    for s, x in (("l", hl_x), ("r", -hl_x)):
        S.cylinder(f"headlight_{s}", [x, hl_y, hl_z], 0.105, 0.14, "z", 12, "body")
        S.cylinder(f"headlight_lens_{s}", [x, hl_y, hl_z + 0.075], 0.09, 0.012, "z", 12, f"&headlight_{s}")
        if not C["cabover"]:
            b(f"lamp_stay_{s}", x - 0.02, x + 0.02, yc - 0.02, hl_y - 0.06, hl_z - 0.04, hl_z + 0.02)
    for s, sx in (("l", 1), ("r", -1)):
        tx0, tx1 = sx * (hw - 0.24), sx * (hw - 0.12)
        b(f"taillight_{s}", tx0, tx1, 0.92, 0.99, REAR + 0.05, REAR + 0.08, parent=f"&taillight_{s}")
        b(f"brakelight_{s}", tx0, tx1, 1.01, 1.08, REAR + 0.05, REAR + 0.08, parent=f"&brakelight_{s}")
    S.cylinder("exhaust_tip", [-0.58, 0.52, REAR + 0.06], 0.045, 0.12, "z", 10, "body")

    # ---- Full Interior: Driver Cockpit, Dashboard, Overhead Grab Rails & Passenger Bench Rows
    b("dash", -hw + 0.08, hw - 0.08, belt - 0.28, belt - 0.02, zf - 0.26, zf - 0.06)
    b("instrument_panel", swx - 0.24, swx + 0.24, belt - 0.22, belt - 0.06, zf - 0.27, zf - 0.25)
    b("driver_partition", 0.12, hw - 0.06, fl, wtop - 0.10, swz - 0.52, swz - 0.46)
    b("driver_seat", swx - 0.24, swx + 0.24, fl + 0.22, fl + 0.36, swz - 0.42, swz + 0.02)
    b("driver_seat_back", swx - 0.24, swx + 0.24, fl + 0.36, fl + 0.84, swz - 0.46, swz - 0.38)
    b("steering_column", swx - 0.025, swx + 0.025, fl + 0.12, swy, swz - 0.02, swz + 0.16,
      rot=[-24 if C["cabover"] else -38, 0, 0], origin=[swx, (fl + swy) / 2, swz + 0.06])
    S.cylinder("steering_rim", [swx, swy, swz], 0.23, 0.03, "z", 16, "$steering_wheel", inner=0.20)
    S.cylinder("steering_hub", [swx, swy, swz], 0.055, 0.05, "z", 10, "$steering_wheel")
    b("handrail_overhead_l", 0.38, 0.41, wtop + 0.02, wtop + 0.05, REAR + 0.65, swz - 0.60, mirror=True)
    b("handrail_post_f_l", 0.38, 0.41, wtop + 0.04, H - 0.05, swz - 0.72, swz - 0.66, mirror=True)
    b("handrail_post_r_l", 0.38, 0.41, wtop + 0.04, H - 0.05, REAR + 0.68, REAR + 0.74, mirror=True)

    row_start = swz - 1.15
    row_end = REAR + 1.05
    row_step = (row_start - row_end) / max(1, C["rows"] - 1)
    for i in range(C["rows"]):
        zr = row_start - i * row_step
        b(f"pass_seat_{i}_l", 0.24, hw - 0.08, fl + 0.24, fl + 0.36, zr - 0.22, zr + 0.22, mirror=True)
        b(f"pass_back_{i}_l", 0.24, hw - 0.08, fl + 0.36, fl + 0.84, zr - 0.26, zr - 0.19, mirror=True)
        b(f"pass_leg_{i}_l", 0.34, 0.42, fl, fl + 0.24, zr - 0.06, zr + 0.06, mirror=True)
    b("rear_sofa", -hw + 0.10, hw - 0.10, fl + 0.24, fl + 0.38, REAR + 0.18, REAR + 0.66)
    b("rear_sofa_back", -hw + 0.10, hw - 0.10, fl + 0.38, fl + 0.88, REAR + 0.16, REAR + 0.25)

    # ---- layout for the MTS definition
    sy = fl + 0.31
    seats = [dict(pos=[swx, sy, swz - 0.20], controller=True, dismount=[hw + 0.75, 0.3, dz_drv - 0.40])]
    for i in range(C["rows"]):
        zr = row_start - i * row_step
        for x in (hw - 0.28, 0.44, -0.44, -(hw - 0.28)):
            seats.append(dict(pos=[round(x, 3), sy, round(zr, 3)], controller=False, compact=True,
                              dismount=[-(hw + 0.75), 0.3, round(dz_fr - 0.40, 3)]))
    for x in (hw - 0.40, 0.0, -(hw - 0.40)):
        seats.append(dict(pos=[round(x, 3), fl + 0.33, round(REAR + 0.42, 3)], controller=False, compact=True,
                          dismount=[-(hw + 0.75), 0.3, round((dz_rr if has_rear_door else dz_fr) - 0.40, 3)]))
    doors = [dict(obj="$door_l", hinge=[hw, fl + 0.55, dz_drv], sign=-1),
             dict(obj="$door_r", hinge=[-hw, fl + 0.55, dz_fr], sign=1)]
    if has_rear_door:
        doors.append(dict(obj="$door_rr", hinge=[-hw, fl + 0.55, dz_rr], sign=1))
    xf, xr0, xr1 = hw - 0.22, hw - 0.14, hw - 0.37
    S.layout = dict(
        kind="bus", wheel="su_wheel_gaz_truck" if C["nose"] == "gaz_aa" else (
            "su_wheel_bus_heavy" if C["cabover"] else "su_wheel_zis_truck"),
        wheels=[dict(pos=[xf, r, FA], steer=True, mirror=False), dict(pos=[-xf, r, FA], steer=True, mirror=True)]
               + [dict(pos=[sx * x, r, RA], steer=False, mirror=sx < 0) for x in (xr0, xr1) for sx in (1, -1)],
        seats=seats, crates=[], barrels=[],
        engine=[0, 1.0, round(REAR + 0.8 if bid == "su_zis_154" else (FA + 0.3 if C["cabover"] else (zf + FRONT) / 2), 3)],
        exhaust=[-(hw - 0.30), 0.40, round(REAR + 0.05, 3)],
        steering=dict(center=[swx, swy, swz], tilt=24 if C["cabover"] else 38), doors=doors,
        headlights=[["l", hl_x, hl_y, hl_z + 0.06], ["r", -hl_x, hl_y, hl_z + 0.06]],
        body=[[0, H / 2, round(z, 3), round(2 * hw, 3), round(H - 0.3, 3)]
              for z in [REAR + (FRONT - REAR) * (k + 0.5) / 5 for k in range(5)]],
        size=[round(FRONT - REAR, 3), round(2 * hw, 3), H], siren=False, diesel=bid == "su_zis_154",
    )

    rules = [
        {"match": "glass|windscreen|window|clerestory", "material": "glass", "color": "#9eb6c2"},
        {"match": "lens", "material": "emissive", "color": "#fff1c8"},
        {"match": "route_board", "material": "emissive", "color": "#f2e6b6"},
        {"match": "brakelight", "material": "emissive", "color": "#e5281a"},
        {"match": "taillight", "material": "glass", "color": "#8a1e18"},
        {"match": "tyre", "material": "rubber", "color": "#252626"},
        {"match": "pass_seat|pass_back|rear_sofa|driver_seat", "material": "leather", "color": "#5c3428"},
        {"match": "steering_", "material": "plastic", "color": "#1e1c1a"},
        {"match": "instrument", "material": "matte", "color": "#1a1c1a"},
        {"match": "cant_rail|win_pillar|cab_pillar|cab_corner|rear_door_post|rear_bay_pillar|rear_wall_upper|"
                  "rear_pillar|front_upper_mask|front_pillar|front_center_post|front_header|bus_roof|roof_crown|"
                  "roof_rib|rear_roof|frame_top|frame_a|frame_b",
         "material": "metal", "color": C["upper"]},
        {"match": "belt_rail|rub_rail|front_trim|grille|headlight_(l|r|left|right)$|handle|handrail|ladder|roof_rack",
         "material": "metal", "color": C["trim"]},
        {"match": "frame_rail|spring|axle|diff|prop_shaft|engine|exhaust|bumper|floor|wheel_house|pass_leg|partition|dash",
         "material": "metal", "color": "#3d4240"},
        {"match": ".*", "material": "metal", "color": C["lower"],
         "pattern": [{"type": "speckle", "color": C["lower"], "density": 0.03}]},
    ]
    S.write(rules)


if __name__ == "__main__":
    targets = sys.argv[1:] or list(BUSES)
    for k in targets:
        build_bus(k, BUSES[k])
