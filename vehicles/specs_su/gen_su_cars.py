"""Generates Blockbench MCP specs for all 8 Soviet Civilian & Government Automobiles (+ 3 authentic livery variants)
at 1:1 scale, with genuine transparent `window` & `$window_door_*` glass, detailed interiors, functional doors,
animated steering wheels, headlights, taillights, and brake lights, and zero bodywork gaps.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb_su import Spec

CARS = {
    # 1. GAZ-A (1932-1936): open 4-door phaeton, 3.875 x 1.71 x 1.78 m, wb 2.63 m
    "su_gaz_a": dict(
        wb=2.63, front=1.88, rear=-1.995, trk=0.71, r=0.375, ww=0.855, hw=0.66,
        bw=0.33, by=1.08, belt=1.06, top=1.78, zc=0.58, floor=0.36, rake=0.05,
        style="phaeton", doors="4", d0=0.48, zB=-0.34, zC=-1.08, zr=-1.30, ylow=0.84,
        grille="upright", lamps="bar", spare="rear", chrome=True, paint="#273326",
        subject="1934 GAZ-A Soviet four-door open phaeton automobile: upright flat radiator shell, narrow louvred "
                "bonnet, sweeping arched front mudguards and running boards, flat windscreen, open four-door body "
                "with folded canvas hood at the rear, rear wire-spoked spare wheel, dark green",
    ),
    # 2. GAZ-M1 "Emka" (1936-1942): 4-door saloon, 4.625 x 1.77 x 1.78 m, wb 2.845 m
    "su_gaz_m1": dict(
        wb=2.845, front=2.18, rear=-2.445, trk=0.72, r=0.380, ww=0.885, hw=0.74,
        bw=0.37, by=1.16, belt=1.12, top=1.775, zc=0.62, floor=0.35, rake=0.22,
        style="fender_saloon", doors="4", d0=0.50, zB=-0.38, zC=-1.16, zr=-1.52, ylow=0.82,
        grille="emka_v", lamps="bracket", spare="rear", chrome=True, paint="#1b1e22",
        subject="1936 GAZ-M1 Emka Soviet four-door passenger saloon: vertical-bar V-radiator grille, horizontal "
                "bonnet side vents, flowing mudguards and running boards, six-window steel saloon cabin, sloped "
                "fastback tail with rear-mounted spare tyre, black enamel",
    ),
    "su_gaz_m1_taxi": dict(
        wb=2.845, front=2.18, rear=-2.445, trk=0.72, r=0.380, ww=0.885, hw=0.74,
        bw=0.37, by=1.16, belt=1.12, top=1.775, zc=0.62, floor=0.35, rake=0.22,
        style="fender_saloon", doors="4", d0=0.50, zB=-0.38, zC=-1.16, zr=-1.52, ylow=0.82,
        grille="emka_v", lamps="bracket", spare="rear", chrome=True, paint="#4f585e", sign="taxi",
        subject="1938 GAZ-M1 Moscow municipal taxi saloon: slate-grey finish with checkered taxi beltline band and illuminated roof taxi sign",
    ),
    "su_gaz_m1_nkvd": dict(
        wb=2.845, front=2.18, rear=-2.445, trk=0.72, r=0.380, ww=0.885, hw=0.74,
        bw=0.37, by=1.16, belt=1.12, top=1.775, zc=0.62, floor=0.35, rake=0.22,
        style="fender_saloon", doors="4", d0=0.50, zB=-0.38, zC=-1.16, zr=-1.52, ylow=0.82,
        grille="emka_v", lamps="bracket", spare="rear", chrome=True, paint="#19282f", sign="service",
        subject="GAZ-M1 Soviet state security and militia service car in dark midnight blue-green livery",
    ),
    # 3. GAZ-11-73 (1940-1948): modernized 6-cyl saloon with convex horizontal-bar bull-nose grille
    "su_gaz_11_73": dict(
        wb=2.845, front=2.20, rear=-2.425, trk=0.72, r=0.380, ww=0.885, hw=0.74,
        bw=0.39, by=1.18, belt=1.12, top=1.775, zc=0.62, floor=0.35, rake=0.22,
        style="fender_saloon", doors="4", d0=0.50, zB=-0.38, zC=-1.16, zr=-1.52, ylow=0.82,
        grille="rounded_horiz", lamps="wing", spare="rear", chrome=True, paint="#4c5342",
        subject="1940 GAZ-11-73 modernized six-cylinder Soviet saloon: rounded bull-nose horizontal-slat radiator "
                "grille, smooth bonnet sides with chrome trim spear, headlights on front wings, olive-grey finish",
    ),
    # 4. KIM-10-50 (1940-1941): compact 2-door saloon, 3.94 x 1.43 x 1.65 m, wb 2.385 m
    "su_kim_10": dict(
        wb=2.385, front=1.89, rear=-2.05, trk=0.58, r=0.325, ww=0.715, hw=0.63,
        bw=0.31, by=1.04, belt=1.02, top=1.65, zc=0.52, floor=0.30, rake=0.26,
        style="fender_saloon", doors="2", d0=0.44, zB=-0.54, zC=-0.92, zr=-1.18, ylow=0.74,
        grille="rounded_horiz", lamps="wing_faired", spare=None, chrome=True, paint="#5c2320",
        subject="1940 KIM-10-50 Soviet compact two-door economy saloon: alligator hood, low horizontal nose grille, "
                "headlights faired into front fenders, rounded fastback rear, burgundy finish",
    ),
    # 5. ZIS-101 (1937-1941): 7-seat straight-8 state limousine, 5.75 x 1.89 x 1.87 m, wb 3.605 m
    "su_zis_101": dict(
        wb=3.605, front=2.72, rear=-3.03, trk=0.75, r=0.400, ww=0.945, hw=0.82,
        bw=0.42, by=1.26, belt=1.20, top=1.86, zc=0.82, floor=0.38, rake=0.24,
        style="limo_prewar", doors="4", d0=0.68, zB=-0.32, zC=-1.32, zr=-1.98, ylow=0.88,
        grille="zis_prow", lamps="bracket", spare="rear", chrome=True, paint="#14161a",
        subject="1937 ZIS-101 Soviet seven-seat straight-eight state limousine: long chrome-louvred bonnet, tall "
                "V-prowed chrome radiator grille, sweeping wings, six-window limousine body with built-in rear trunk, jet black",
    ),
    # 6. ZIS-110 (1945-1958): postwar flagship 7-seat state limousine, 6.00 x 1.96 x 1.73 m, wb 3.76 m
    "su_zis_110": dict(
        wb=3.760, front=2.88, rear=-3.12, trk=0.77, r=0.400, ww=0.980, hw=0.88,
        bw=0.46, by=1.22, belt=1.15, top=1.73, zc=0.84, floor=0.34, rake=0.32,
        style="limo_postwar", doors="4", d0=0.70, zB=-0.35, zC=-1.42, zr=-2.05, ylow=0.78,
        grille="zis110_waterfall", lamps="wing_faired", spare=None, chrome=True, paint="#121417",
        subject="1945 ZIS-110 Soviet postwar seven-seat state limousine: wide horizontal chrome waterfall grille, "
                "recessed fender headlights with chrome spears, split V-windscreen, streamlined limousine body, black lacquer",
    ),
    # 7. GAZ-M20 Pobeda (1946-1958): flush pontoon-body fastback saloon, 4.665 x 1.695 x 1.64 m, wb 2.70 m
    "su_gaz_m20": dict(
        wb=2.700, front=2.22, rear=-2.445, trk=0.68, r=0.355, ww=0.8475, hw=0.8475,
        bw=0.8475, by=1.14, belt=1.08, top=1.64, zc=0.64, floor=0.32, rake=0.36,
        style="pontoon", doors="4", d0=0.54, zB=-0.34, zC=-1.18, zr=-1.36, ylow=0.84,
        grille="pobeda", lamps="pontoon", spare=None, chrome=True, paint="#cfc9b4",
        subject="1946 GAZ-M20 Pobeda Soviet postwar pontoon-body fastback saloon: full-width flush slab sides without "
                "separate protruding mudguards, horizontal chrome bar grille, split V-windscreen, sweeping teardrop fastback, ivory-beige",
    ),
    "su_gaz_m20_taxi": dict(
        wb=2.700, front=2.22, rear=-2.445, trk=0.68, r=0.355, ww=0.8475, hw=0.8475,
        bw=0.8475, by=1.14, belt=1.08, top=1.64, zc=0.64, floor=0.32, rake=0.36,
        style="pontoon", doors="4", d0=0.54, zB=-0.34, zC=-1.18, zr=-1.36, ylow=0.84,
        grille="pobeda", lamps="pontoon", spare=None, chrome=True, paint="#5c666e", sign="taxi",
        subject="1948 GAZ-M20 Pobeda Moscow taxi: two-tone grey pontoon fastback with checkered taxi beltline and roof sign",
    ),
    # 8. Moskvich-400 (1946-1954): compact 4-door saloon, 3.855 x 1.40 x 1.555 m, wb 2.34 m
    "su_moskvich_400": dict(
        wb=2.340, front=1.84, rear=-2.015, trk=0.56, r=0.325, ww=0.700, hw=0.62,
        bw=0.30, by=1.01, belt=0.98, top=1.555, zc=0.50, floor=0.28, rake=0.28,
        style="fender_saloon", doors="4", d0=0.42, zB=-0.28, zC=-0.96, zr=-1.18, ylow=0.70,
        grille="rounded_horiz", lamps="wing_faired", spare=None, chrome=True, paint="#395366",
        subject="1946 Moskvich-400 Soviet compact four-door unitary saloon: curved horizontal-bar nose grille, pod "
                "headlights on front wings, split V-windscreen, four compact doors, rounded fastback rear, slate blue",
    ),
}


def build_car(cid, C):
    FA, RA = C["wb"] / 2, -C["wb"] / 2
    r, trk, ww, hw, bw = C["r"], C["trk"], C["ww"], C["hw"], C["bw"]
    by, belt, top, fl = C["by"], C["belt"], C["top"], C["floor"]
    zc, zA = C["zc"], C["zc"] - 0.10
    zg = C["front"] - 0.12
    REAR = C["rear"]
    OPEN = C["style"] == "phaeton"
    PONTOON = C["style"] == "pontoon"
    LIMO_POST = C["style"] == "limo_postwar"
    DOORS = [("l", C["d0"], C["zB"])] if C["doors"] == "2" else [("fl", C["d0"], C["zB"]), ("rl", C["zB"] - 0.06, C["zC"])]
    ZQ = C["zB"] if C["doors"] == "2" else C["zC"]
    yc = 2 * r + 0.08
    rb = fl + 0.09
    CHROME = "#c6cacd" if C["chrome"] else "#5c605c"

    S = Spec(
        cid, C["subject"],
        {"paint": C["paint"], "chrome": CHROME, "tyre": "#252626", "glass": "#9eb6c2",
         "seat": "#4a382b", "lens": "#fff1c8", "canvas": "#4f4d42"},
        ["authentic Soviet radiator grille", "detailed cabin dashboard and seats", "transparent glazing"],
        cabin_cam=[[0.0, belt + 0.26, C["zB"] - 0.15], [0.18, belt - 0.05, zA]],
    )
    b = S.box

    # ---- groups
    for d, z0, z1 in DOORS:
        S.group(f"$door_{d}", [hw, (fl + belt) / 2, z0])
        S.group(f"$door_{d[:-1]}r", [-hw, (fl + belt) / 2, z0])
    swx = 0.34 * (hw / 0.72)
    swy = belt + 0.02
    S.group("$steering_wheel", [swx, swy, zA - 0.28], [34, 0, 0])

    if PONTOON:
        HL = [(s, x * (ww - 0.20), by - 0.18, zg - 0.02) for s, x in (("l", 1), ("r", -1))]
    elif C["lamps"] in ("wing", "wing_faired"):
        HL = [(s, x * (trk + 0.02), yc + 0.08, FA + 0.32) for s, x in (("l", 1), ("r", -1))]
    else:
        HL = [(s, x * (bw + 0.16), by - 0.12, zg - 0.08) for s, x in (("l", 1), ("r", -1))]
    for s, x, y, z in HL:
        S.group(f"&headlight_{s}", [x, y, z])
    for s, x in (("l", 1), ("r", -1)):
        tx = x * (ww - 0.14)
        ty = rb + 0.32
        tz = REAR + 0.04 if PONTOON else RA - r - 0.18
        S.group(f"&taillight_{s}", [tx, ty, tz])
        S.group(f"&brakelight_{s}", [tx, ty + 0.07, tz])

    # ---- chassis & undercarriage
    rail_x = min(0.42, hw - 0.18)
    b("floor_pan", -hw + 0.04, hw - 0.04, fl - 0.06, fl, REAR + 0.12, zc + 0.04)
    b("frame_rail_l", rail_x - 0.08, rail_x, fl - 0.17, fl - 0.05, REAR + 0.20, zg - 0.08, mirror=True)
    b("crossmember_front", -rail_x, rail_x, fl - 0.15, fl - 0.06, FA - 0.06, FA + 0.06)
    b("crossmember_rear", -rail_x, rail_x, fl - 0.15, fl - 0.06, RA - 0.06, RA + 0.06)
    b("axle_front", -trk + 0.08, trk - 0.08, r - 0.045, r + 0.045, FA - 0.045, FA + 0.045)
    b("axle_rear", -trk + 0.08, trk - 0.08, r - 0.055, r + 0.055, RA - 0.055, RA + 0.055)
    b("diff_rear", -0.13, 0.13, r - 0.12, r + 0.12, RA - 0.14, RA + 0.14)
    b("spring_front_l", rail_x - 0.07, rail_x - 0.01, r + 0.04, fl - 0.14, FA - 0.36, FA + 0.36, mirror=True)
    b("spring_rear_l", rail_x - 0.07, rail_x - 0.01, r + 0.05, fl - 0.14, RA - 0.42, RA + 0.42, mirror=True)
    b("prop_shaft", -0.04, 0.04, r + 0.01, r + 0.09, RA + 0.14, zc)

    if PONTOON:
        # ---- Full-width flush pontoon body (GAZ-M20 Pobeda) - zero gaps around wheel arches!
        b("engine_block", -0.28, 0.28, fl, by - 0.35, zc + 0.10, zg - 0.28)
        b("pontoon_nose", -ww + 0.04, ww - 0.04, fl + 0.04, by - 0.08, zg - 0.14, C["front"] - 0.04)
        b("bonnet_top", -ww + 0.18, ww - 0.18, by - 0.05, by, zc - 0.04, zg - 0.22)
        S.slope("bonnet_nose", -ww + 0.16, ww - 0.16, zg - 0.24, by - 0.02, zg - 0.01, by - 0.14, t=0.05)
        S.slope_x("bonnet_crown_l", ww - 0.18, by - 0.01, ww - 0.02, belt - 0.02, zc - 0.04, zg - 0.10, t=0.05, mirror=True)
        # Front pontoon side flanks around front wheel arch (solid before, above, and behind wheel!)
        b("fender_ahead_l", ww - 0.08, ww, fl + 0.04, belt, FA + r + 0.06, C["front"] - 0.04, mirror=True)
        b("fender_over_l", ww - 0.08, ww, yc - 0.04, belt, FA - r - 0.08, FA + r + 0.08, mirror=True)
        b("fender_behind_l", ww - 0.08, ww, fl + 0.02, belt, C["d0"] - 0.02, FA - r - 0.06, mirror=True)
        b("wheel_well_front_l", trk - 0.14, ww - 0.06, fl, yc, FA - r - 0.08, FA + r + 0.08, mirror=True)
        # Rear pontoon side flanks around rear wheel arch (rear section stops at ylow so teardrop fastback curves cleanly!)
        b("quarter_ahead_l", ww - 0.08, ww, fl + 0.02, belt, RA + r + 0.06, ZQ + 0.02, mirror=True)
        b("quarter_over_l", ww - 0.08, ww, yc - 0.06, belt, RA - r - 0.08, RA + r + 0.08, mirror=True)
        b("quarter_behind_l", ww - 0.08, ww, fl + 0.04, C["ylow"] + 0.01, REAR + 0.03, RA - r - 0.06, mirror=True)
        b("wheel_well_rear_l", trk - 0.14, ww - 0.06, fl, yc - 0.02, RA - r - 0.08, RA + r + 0.08, mirror=True)
        b("sill_l", ww - 0.08, ww, fl - 0.04, fl + 0.08, ZQ - 0.02, C["d0"] + 0.02, mirror=True)
        b("scuttle", -ww + 0.03, ww - 0.03, fl + 0.40, belt, zA, zc + 0.04)
    else:
        # ---- Separate mudguards + running boards + narrowed bonnet (1930s/1940s cars & limos)
        b("engine_block", -bw + 0.04, bw - 0.04, fl - 0.04, by - 0.42, zc + 0.10, zg - 0.25)
        b("bonnet_side_l", bw - 0.04, bw, by - 0.48, by - 0.07, zc - 0.02, zg - 0.05, mirror=True)
        b("bonnet_top", -bw + 0.09, bw - 0.09, by - 0.05, by, zc - 0.02,
          zg - (0.24 if C["grille"] == "rounded_horiz" else 0.05))
        S.slope_x("bonnet_shoulder_l", bw - 0.10, by - 0.01, bw - 0.01, by - 0.09, zc - 0.02, zg - 0.05, t=0.04, mirror=True)
        if C["grille"] == "rounded_horiz":
            S.slope("bonnet_nose", -bw + 0.09, bw - 0.09, zg - 0.24, by - 0.02, zg - 0.01, by - 0.15)
            gy1, gw = by - 0.13, bw * 0.80
        elif C["grille"] == "zis110_waterfall":
            gy1, gw = by - 0.08, bw * 1.05
        else:
            gy1, gw = by + 0.02, bw * 0.88
        b("radiator_shell", -gw, gw, fl + 0.08, gy1, zg - 0.06, zg + 0.02)
        b("radiator_core", -gw + 0.04, gw - 0.04, fl + 0.14, gy1 - 0.05, zg - 0.10, zg - 0.05)
        b("radiator_apron", -bw - 0.06, bw + 0.06, fl + 0.04, fl + 0.24, zg - 0.32, C["front"] - 0.05)
        # Transition cowl between narrow bonnet and wider cabin (closed completely - zero triangular slit!)
        b("scuttle", -hw + 0.02, hw - 0.02, fl, belt - (0.02 if OPEN else 0.0), zA, zc + 0.04)
        S.slope_x("cowl_flare_l", bw - 0.02, by - 0.02, hw, belt - 0.02, zA, zc + 0.02, t=0.05, mirror=True)
        b("cowl_fill_l", bw - 0.02, hw, fl, belt - 0.04, zA, zc + 0.02, mirror=True)

        ztip = min(FA + r + 0.30, C["front"] - 0.08)
        wf_in = min(bw - 0.02, trk - 0.12) if LIMO_POST else trk - 0.12
        S.slope("wing_front_l", wf_in, ww, ztip, r + 0.20, FA + 0.28, yc, mirror=True)
        b("wing_crown_l", wf_in, ww, yc - 0.04, yc + 0.01, FA - 0.30, FA + 0.30, mirror=True)
        if LIMO_POST:
            # Postwar ZIS-110 pontoon-transition front fenders flow straight back to the front doors
            b("wing_pontoon_l", hw - 0.02, ww, rb, yc - 0.02, C["d0"] - 0.05, FA + 0.26, mirror=True)
        else:
            S.slope("wing_back_l", wf_in, ww, FA - 0.28, yc, FA - r - 0.26, rb + 0.01, mirror=True)
        b("wing_apron_l", bw - 0.02, trk - 0.08, fl, min(yc, by - 0.08), zc - 0.02, zg - 0.22, mirror=True)
        b("inner_apron_l", bw - 0.04, bw, fl - 0.04, by - 0.46, zc - 0.02, zg - 0.06, mirror=True)
        b("running_board_l", hw - 0.06, ww - 0.02, rb - 0.04, rb, RA + r + 0.14, FA - r - 0.24, mirror=True)
        b("rb_valance_l", hw - 0.06, hw + 0.02, fl - 0.04, rb, RA + r + 0.14, FA - r - 0.24, mirror=True)
        S.slope("wing_rear_front_l", hw - 0.04, ww - 0.02, RA + r + 0.24, rb - 0.02, RA + 0.28, yc - 0.02, mirror=True)
        b("wing_rear_crown_l", hw - 0.04, ww - 0.02, yc - 0.05, yc - 0.01, RA - 0.28, RA + 0.28, mirror=True)
        S.slope("wing_rear_back_l", hw - 0.04, ww - 0.02, RA - 0.28, yc - 0.02, RA - r - 0.30, r + 0.16, mirror=True)

        b("sill_l", hw - 0.06, hw, fl - 0.04, fl + 0.08, ZQ - 0.02, C["d0"] + 0.02, mirror=True)
        b("cowl_side_l", hw - 0.05, hw, fl + 0.04, belt, C["d0"] - 0.01, zc + 0.02, mirror=True)
        b("quarter_l", hw - 0.05, hw, fl + 0.04, belt, REAR + 0.08, ZQ + 0.02, mirror=True)

    # ---- bumpers
    b("bumper_front", -ww + 0.04, ww - 0.04, fl + 0.03, fl + 0.14, C["front"] - 0.08, C["front"])
    b("bumper_iron_front_l", rail_x - 0.06, rail_x, fl + 0.03, fl + 0.11, zg - 0.08, C["front"] - 0.08, mirror=True)
    b("bumper_rear", -ww + 0.04, ww - 0.04, fl + 0.03, fl + 0.14, REAR, REAR + 0.08)
    b("bumper_iron_rear_l", rail_x - 0.06, rail_x, fl + 0.03, fl + 0.11, REAR + 0.08, REAR + 0.24, mirror=True)

    # ---- doors
    for d, z0, z1 in DOORS:
        for side, sx in ((d, 1), (d[:-1] + "r", -1)):
            g = f"$door_{side}"
            b(f"door_panel_{side}", sx * (hw - 0.05), sx * hw, fl + 0.06, belt, z1, z0, parent=g)
    if C["doors"] == "4":
        b("b_post_l", hw - 0.045, hw, fl + 0.04, belt, C["zB"] - 0.062, C["zB"] + 0.002, mirror=True)

    if not OPEN:
        zt = zA - C["rake"]
        zr, yl = C["zr"], C["ylow"]
        S.slope("a_pillar_l", hw - 0.05, hw, zA, belt, zt, top - 0.06, t=0.055, mirror=True)
        b("roof", -hw + 0.07, hw - 0.07, top - 0.05, top, zr, zt)
        S.slope_x("roof_edge_l", hw - 0.08, top - 0.02, hw, top - 0.11, zr, zt, t=0.05, mirror=True)
        if C["doors"] == "4":
            b("b_pillar_l", hw - 0.05, hw, belt, top - 0.08, C["zB"] - 0.062, C["zB"] + 0.002, mirror=True)
        b("c_pillar_l", hw - 0.05, hw, belt, top - 0.08, zr, zr + 0.07, mirror=True)
        b("quarter_sill_l", hw - 0.05, hw, belt - 0.02, belt + 0.03, zr, ZQ + 0.01, mirror=True)
        b("roof_rail_l", hw - 0.05, hw, top - 0.11, top - 0.06, zr, zt, mirror=True)
        S.slope("fastback", -hw + 0.04, hw - 0.04, zr, top - 0.02, REAR + 0.08, yl, t=0.05)
        b("rear_panel", -hw + 0.04, hw - 0.04, fl + 0.04, yl + 0.02, REAR + 0.03, REAR + 0.14)
        fb_base = yl - 0.02 if PONTOON else min(yl - 0.02, belt - 0.02)
        S.slope_fill("fastback_side", hw - 0.05, hw, zr + 0.02, top - 0.04, REAR + 0.08, yl, fb_base,
                     steps=10, mirror=True)
        b("rear_shelf", -hw + 0.06, hw - 0.06, min(belt - 0.04, yl), min(belt, yl + 0.04), REAR + 0.12, zr + 0.02)
    else:
        # Open GAZ-A phaeton
        b("ws_post_l", hw - 0.06, hw, belt, top - 0.22, zA - 0.04, zA, mirror=True)
        b("ws_header", -hw + 0.02, hw - 0.02, top - 0.27, top - 0.22, zA - 0.04, zA)
        b("ws_base", -hw + 0.02, hw - 0.02, belt - 0.02, belt + 0.04, zA - 0.06, zA)
        zd = C["zr"]
        b("rear_deck", -hw + 0.04, hw - 0.04, belt - 0.05, belt, zd - 0.28, zd + 0.04)
        S.slope("rear_deck_slope", -hw + 0.04, hw - 0.04, zd - 0.26, belt - 0.02, REAR + 0.08, C["ylow"])
        b("rear_panel", -hw + 0.04, hw - 0.04, fl + 0.04, C["ylow"] + 0.02, REAR + 0.06, REAR + 0.14)
        S.slope_fill("phaeton_rear_side", hw - 0.05, hw, zd - 0.26, belt - 0.02, REAR + 0.08, C["ylow"],
                     fl + 0.04, steps=6, mirror=True)
        b("hood_folded", -hw + 0.06, hw - 0.06, belt, belt + 0.24, zd - 0.42, zd - 0.02)

    # ================================================================ details
    S.details()
    # Authentic Soviet radiator grilles
    if PONTOON:
        S.ribs("grille_bar", -ww + 0.22, ww - 0.22, fl + 0.18, by - 0.16, zg + 0.01, zg + 0.035, 7, axis="y")
        b("grille_center_post", -0.025, 0.025, fl + 0.16, by - 0.12, zg + 0.02, zg + 0.045)
        b("pobeda_crest", -0.04, 0.04, by - 0.12, by - 0.04, zg, zg + 0.03)
    elif C["grille"] == "zis110_waterfall":
        S.ribs("grille_bar", -bw, bw, fl + 0.16, by - 0.12, zg + 0.01, zg + 0.04, 9, axis="y")
        b("grille_spine", -0.03, 0.03, fl + 0.14, by - 0.06, zg + 0.02, zg + 0.055)
        b("hood_ornament", -0.015, 0.015, by, by + 0.07, zg - 0.18, zg - 0.02)
    elif C["grille"] == "rounded_horiz":
        S.ribs("grille_bar", -bw * 0.72, bw * 0.72, fl + 0.16, by - 0.18, zg + 0.01, zg + 0.035, 8, axis="y")
        b("bonnet_spear_l", bw, bw + 0.012, by - 0.16, by - 0.13, zc + 0.08, zg - 0.22, mirror=True)
    elif C["grille"] == "zis_prow":
        S.ribs("grille_bar", -bw * 0.80, bw * 0.80, fl + 0.16, by - 0.04, zg + 0.02, zg + 0.045, 11, axis="x")
        b("grille_prow", -0.025, 0.025, fl + 0.14, by + 0.04, zg + 0.02, zg + 0.065)
        S.ribs("louvre_upper", bw, bw + 0.012, by - 0.24, by - 0.14, zc + 0.20, zg - 0.30, 8, axis="z", mirror=True)
        S.ribs("louvre_lower", bw, bw + 0.012, by - 0.38, by - 0.28, zc + 0.20, zg - 0.30, 8, axis="z", mirror=True)
    else:
        S.ribs("grille_bar", -bw * 0.78, bw * 0.78, fl + 0.16, by - 0.05, zg + 0.02, zg + 0.035, 9, axis="x")
        if C["grille"] == "emka_v":
            S.ribs("louvre_emka", bw, bw + 0.012, by - 0.36, by - 0.16, zc + 0.18, zg - 0.24, 3, axis="y", mirror=True)
        else:
            S.ribs("louvre_gaza", bw, bw + 0.012, by - 0.38, by - 0.14, zc + 0.14, zg - 0.18, 7, axis="z", mirror=True)
        b("radiator_cap", -0.025, 0.025, by, by + 0.035, zg - 0.08, zg - 0.03)

    b("bonnet_hinge", -0.015, 0.015, by, by + 0.018, zc, zg - 0.24)
    for ox in (-0.42, 0.42):
        b(f"overrider_f_{'l' if ox > 0 else 'r'}", ox - 0.03, ox + 0.03, fl + 0.01, fl + 0.20, C["front"] - 0.02, C["front"] + 0.02)
        b(f"overrider_r_{'l' if ox > 0 else 'r'}", ox - 0.03, ox + 0.03, fl + 0.01, fl + 0.20, REAR - 0.02, REAR + 0.02)

    # Headlights, taillights & brake lights
    if C["lamps"] in ("bar", "bracket"):
        b("lamp_bar", -(bw + 0.16), bw + 0.16, by - 0.30, by - 0.26, zg - 0.11, zg - 0.07)
    for s, x, y, z in HL:
        S.cylinder(f"headlight_{s}", [x, y, z], 0.095, 0.13, "z", 12, "body")
        S.cylinder(f"headlight_lens_{s}", [x, y, z + 0.07], 0.082, 0.012, "z", 12, f"&headlight_{s}")
        if not PONTOON:
            # stalk carrying the lamp down to the wing crown or the lamp bar
            b(f"headlight_stalk_{s}", x - 0.02, x + 0.02, y - 0.17, y - 0.07, z - 0.02, z + 0.02)
    tz = REAR + 0.04 if PONTOON else RA - r - 0.18
    for s, sx in (("l", 1), ("r", -1)):
        tx0, tx1 = sx * (ww - 0.18), sx * (ww - 0.10)
        b(f"taillight_{s}", tx0, tx1, rb + 0.28, rb + 0.34, tz - 0.03, tz + 0.03, parent=f"&taillight_{s}")
        b(f"brakelight_{s}", tx0, tx1, rb + 0.34, rb + 0.40, tz - 0.03, tz + 0.03, parent=f"&brakelight_{s}")
        b(f"taillight_housing_{s}", sx * (ww - 0.19), sx * (ww - 0.09), rb + 0.27, rb + 0.41, tz, tz + 0.08)

    b("plate_front", -0.22, 0.22, fl + 0.06, fl + 0.16, C["front"] - 0.01, C["front"] + 0.012)
    b("plate_rear", -0.22, 0.22, fl + 0.16, fl + 0.28, REAR + 0.04, REAR + 0.06)
    b("exhaust_pipe", -rail_x + 0.04, -rail_x + 0.09, fl - 0.16, fl - 0.11, REAR + 0.14, zc)
    S.cylinder("exhaust_tip", [-rail_x + 0.065, fl - 0.135, REAR + 0.10], 0.032, 0.10, "z", 8, "body")

    # Doors + GENUINE TRANSPARENT DOOR WINDOWS ($window_door_*) & FIXED WINDOWS (window)
    for d, z0, z1 in DOORS:
        for side, sx in ((d, 1), (d[:-1] + "r", -1)):
            g = f"$door_{side}"
            b(f"door_handle_{side}", sx * hw, sx * (hw + 0.022), belt - 0.12, belt - 0.09, z1 + 0.05, z1 + 0.15, parent=g)
            b(f"door_trim_{side}", sx * hw, sx * (hw + 0.008), belt - 0.04, belt - 0.015, z1 + 0.01, z0 - 0.01, parent=g)
            if not OPEN:
                zf = z0 - (C["rake"] * 0.62 if side in ("fl", "fr", "l", "r") else 0.0)
                b(f"door_frame_top_{side}", sx * (hw - 0.05), sx * hw, top - 0.13, top - 0.075, z1, zf + 0.02, parent=g)
                b(f"door_frame_rear_{side}", sx * (hw - 0.05), sx * hw, belt, top - 0.12, z1, z1 + 0.055, parent=g)
                S.glass(f"door_glass_{side}", sx * (hw - 0.032), sx * (hw - 0.018), belt, top - 0.125, z1 + 0.05, zf, parent=g)
                if side in ("fl", "fr", "l", "r"):
                    H = top - 0.06 - belt
                    for k in range(5):
                        ya_, yb_ = belt + H * k / 5, belt + H * (k + 1) / 5
                        zp = zA - C["rake"] * min(yb_ - belt, top - 0.125 - belt) / H + 0.03
                        if zp > zf + 0.005:
                            S.glass(f"door_glass_vent_{side}_{k}", sx * (hw - 0.032), sx * (hw - 0.018), ya_,
                                    min(yb_, top - 0.125), zf - 0.01, zp, parent=g)
                    b(f"door_frame_vent_{side}", sx * (hw - 0.045), sx * hw, belt, top - 0.125, zf - 0.02, zf + 0.01, parent=g)

    if not OPEN:
        zt = zA - C["rake"]
        zr, yl = C["zr"], C["ylow"]
        S.slope("windscreen", -hw + 0.05, hw - 0.05, zA, belt + 0.01, zt, top - 0.07, t=0.02, glass=True)
        S.slope("ws_divider", -0.016, 0.016, zA + 0.008, belt, zt + 0.008, top - 0.06, t=0.022)
        S.slope("rear_window", -0.34, 0.34, zr - 0.06, top - 0.01, zr - 0.38,
                top - 0.01 - 0.32 * (top - 0.02 - yl) / max(0.3, zr - REAR - 0.08), t=0.015, glass=True)
        if ZQ > zr + 0.06:
            S.glass("quarter_glass_l", hw - 0.032, hw - 0.018, belt, top - 0.10, zr + 0.06, ZQ + 0.005, mirror=True)
        b("boot_handle", -0.06, 0.06, yl - 0.08, yl - 0.05, REAR + 0.05, REAR + 0.08)
        b("rain_gutter_l", hw, hw + 0.012, top - 0.12, top - 0.10, zr, zt, mirror=True)
        b("wiper_l", 0.08, 0.38, belt + 0.02, belt + 0.035, zA - 0.01, zA + 0.015, mirror=True)
    else:
        S.glass("windscreen_glass", -hw + 0.06, hw - 0.06, belt + 0.04, top - 0.27, zA - 0.03, zA - 0.015)
        b("wiper_l", 0.10, 0.38, top - 0.285, top - 0.265, zA - 0.01, zA + 0.01)

    # ---- Detailed Cabin & Dashboard Interior (clearly visible through transparent windows!)
    ZRB = (C["zr"] + 0.05) if OPEN else (ZQ - 0.32)
    b("rear_bench", -hw + 0.08, hw - 0.08, fl + 0.06, fl + 0.35, ZRB + 0.08, ZRB + 0.56)
    b("rear_bench_back", -hw + 0.08, hw - 0.08, fl + 0.35, belt - 0.02, ZRB, ZRB + 0.12)
    b("front_bench", -hw + 0.08, hw - 0.08, fl + 0.06, fl + 0.35, zA - 0.90, zA - 0.42)
    b("front_bench_back", -hw + 0.08, hw - 0.08, fl + 0.35, belt - 0.02, zA - 0.98, zA - 0.88)
    if C["style"] in ("limo_prewar", "limo_postwar"):
        # Middle jump seats & chauffeur partition bar in 7-seat ZIS-101 / ZIS-110 state limousines
        b("jump_seat_l", 0.08, hw - 0.12, fl - 0.01, fl + 0.30, C["zB"] - 0.55, C["zB"] - 0.20, mirror=True)
        b("limo_divider", -hw + 0.07, hw - 0.07, fl, belt - 0.04, C["zB"] - 0.08, C["zB"] - 0.02)
    b("dash", -hw + 0.06, hw - 0.06, belt - 0.24, belt - 0.02, zA - 0.12, zA)
    b("glovebox", -hw + 0.14, -0.06, belt - 0.20, belt - 0.07, zA - 0.13, zA - 0.115)
    b("instrument_cluster", 0.08, hw - 0.14, belt - 0.20, belt - 0.06, zA - 0.13, zA - 0.115)
    b("gauge_speedo", swx - 0.05, swx + 0.05, belt - 0.18, belt - 0.08, zA - 0.136, zA - 0.128)
    b("steering_column", swx - 0.022, swx + 0.022, fl + 0.18, swy, zA - 0.28, zA - 0.08,
      rot=[-34, 0, 0], origin=[swx, (fl + swy) / 2 + 0.08, zA - 0.18])
    b("gear_lever", -0.015, 0.015, fl, fl + 0.42, zA - 0.36, zA - 0.33)
    b("pedal_clutch", swx + 0.06, swx + 0.11, fl - 0.01, fl + 0.14, zA - 0.18, zA - 0.14)
    b("pedal_brake", swx - 0.02, swx + 0.03, fl - 0.01, fl + 0.14, zA - 0.18, zA - 0.14)
    if OPEN:
        b("rearview_mirror", -0.09, 0.09, top - 0.31, top - 0.255, zA - 0.07, zA - 0.035)
    else:
        b("rearview_mirror", -0.09, 0.09, top - 0.16, top - 0.11, zA - 0.16, zA - 0.14)
    S.cylinder("steering_rim", [swx, swy, zA - 0.28], 0.19, 0.028, "z", 16, "$steering_wheel", inner=0.165)
    S.cylinder("steering_hub", [swx, swy, zA - 0.28], 0.045, 0.048, "z", 10, "$steering_wheel")
    b("steering_spoke_h", swx - 0.17, swx + 0.17, swy - 0.012, swy + 0.012, zA - 0.29, zA - 0.27, parent="$steering_wheel")

    if C["spare"] == "rear":
        S.cylinder("spare_tyre", [0, r + 0.20, REAR - 0.05], r - 0.01, 0.16, "z", 18, "body", inner=r - 0.13)
        S.cylinder("spare_cover", [0, r + 0.20, REAR - 0.05], r - 0.12, 0.14, "z", 12, "body")

    if C.get("sign") == "taxi":
        zt = zA - C["rake"]
        b("roof_sign", -0.20, 0.20, top, top + 0.13, zt - 0.36, zt - 0.26)
        b("taxi_band_l", ww if PONTOON else hw, (ww if PONTOON else hw) + 0.006,
          belt - 0.09, belt - 0.03, REAR + 0.18, C["d0"] - 0.01, mirror=True)
    elif C.get("sign") == "service":
        b("spotlight_l", hw + 0.01, hw + 0.08, belt + 0.04, belt + 0.12, zA - 0.06, zA + 0.02)

    P = C["paint"]
    rules = [
        {"match": "glass|windscreen|rear_window", "material": "glass", "color": "#9eb6c2"},
        {"match": "lens", "material": "emissive", "color": "#fff1c8"},
        {"match": "brakelight", "material": "emissive", "color": "#e02818"},
        {"match": "taillight_(l|r|left|right)$", "material": "glass", "color": "#8a1e18"},
        {"match": "tyre", "material": "rubber", "color": "#252626"},
        {"match": "hood_folded", "material": "cloth", "color": "#4f4d42"},
        {"match": "bench|jump_seat", "material": "leather", "color": "#584232" if C["style"].startswith("limo") else "#46362a"},
        {"match": "steering_|gear_lever", "material": "plastic", "color": "#dfd9c8" if PONTOON or LIMO_POST else "#1e1c1a"},
        {"match": "plate_", "material": "matte", "color": "#1c1e1c" if C.get("sign") != "taxi" else "#e5dec9"},
        {"match": "roof_sign", "material": "emissive", "color": "#6bd87a"},
        {"match": "taxi_band", "material": "matte", "color": "#e8e4d8",
         "pattern": [{"type": "checker", "color": "#1b1d1e", "size": 2}]},
        {"match": "gauge_|instrument", "material": "matte", "color": "#1c1c1a"},
        {"match": "grille|radiator_shell|prow|spine|spear|crest|ornament|bumper_front|bumper_rear|overrider|lamp_bar|"
                  "headlight_(l|r|left|right)$|handle|trim|wiper|radiator_cap|spare_cover|rain_gutter|exhaust_tip|"
                  "ws_divider|rearview", "material": "metal", "color": CHROME},
        {"match": "frame_rail|crossmember|axle|diff|prop_shaft|spring|engine|exhaust|bumper_iron|floor|pedal|divider|"
                  "wheel_well|rb_valance|running_board", "material": "metal", "color": "#3c403e"},
        {"match": ".*", "material": "metal", "color": P,
         "pattern": [{"type": "speckle", "color": P, "density": 0.02}]},
    ]
    # ---- layout for the MTS definition (before any lift; lift_body raises it with the body)
    sy = fl + 0.30
    seats = [dict(pos=[swx, sy, zA - 0.66], controller=True, dismount=[hw + 0.75, 0.3, zA - 0.66]),
             dict(pos=[-swx, sy, zA - 0.66], controller=False, dismount=[-(hw + 0.75), 0.3, zA - 0.66])]
    for sx in (1, -1):
        seats.append(dict(pos=[sx * (hw - 0.36), sy, ZRB + 0.32], controller=False,
                          dismount=[sx * (hw + 0.75), 0.3, ZRB + 0.32]))
    if C["style"] in ("limo_prewar", "limo_postwar"):
        for sx in (1, -1):
            seats.append(dict(pos=[sx * (hw - 0.40), fl + 0.25, C["zB"] - 0.38], controller=False,
                              dismount=[sx * (hw + 0.75), 0.3, C["zB"] - 0.38]))
    doors = []
    for d, z0, z1 in DOORS:
        doors.append(dict(obj=f"$door_{d}", hinge=[hw, (fl + belt) / 2, z0], sign=-1))
        doors.append(dict(obj=f"$door_{d[:-1]}r", hinge=[-hw, (fl + belt) / 2, z0], sign=1))
    S.layout = dict(
        kind="car", wheel=C.get("wheel"),
        wheels=[dict(pos=[trk, r, FA], steer=True, mirror=False), dict(pos=[-trk, r, FA], steer=True, mirror=True),
                dict(pos=[trk, r, RA], steer=False, mirror=False), dict(pos=[-trk, r, RA], steer=False, mirror=True)],
        seats=seats, crates=[dict(pos=[0, fl + 0.25, round(REAR + 0.40, 3)], part="su_storage_boot")], barrels=[],
        engine=[0, (fl + by) / 2, round((zc + zg) / 2, 3)],
        exhaust=[round(-rail_x + 0.065, 3), round(fl - 0.135, 3), round(REAR + 0.05, 3)],
        steering=dict(center=[swx, swy, zA - 0.28], tilt=34), doors=doors,
        headlights=[[s_, x_, y_, z_ + 0.07] for s_, x_, y_, z_ in HL],
        body=[[0, (fl + by) / 2, round((zc + C["front"]) / 2, 3), round(2 * ww, 3), round(by - fl + 0.2, 3)],
              [0, (fl + top) / 2, round((zc + REAR) / 2, 3), round(2 * ww, 3), round(top - fl + 0.2, 3)]],
        size=[round(C["front"] - REAR, 3), round(2 * ww, 3), round(top, 3)], siren=C.get("sign") == "service",
        diesel=False,
    )
    if C.get("lift"):
        lift_body(S, C["lift"], r, FA, RA, trk)
    S.write(rules)


def lift_body(S, lift, r, FA, RA, trk):
    """Raise the body of a 4x4 conversion (GAZ-61) on longer springs; axles stay at the wheel centre."""
    keep = ("axle_", "diff_")
    for c in S.cubes:
        if c["name"].startswith(keep):
            continue
        if c["name"].startswith("spring_"):
            c["to"][1] = round(c["to"][1] + lift, 4)
            continue
        c["from"][1] = round(c["from"][1] + lift, 4)
        c["to"][1] = round(c["to"][1] + lift, 4)
        if "origin" in c:
            c["origin"][1] = round(c["origin"][1] + lift, 4)
    for c in S.cyl:
        c["center"][1] = round(c["center"][1] + lift, 4)
    for g in S.groups:
        g["origin"][1] = round(g["origin"][1] + lift, 4)
    if S.cabin_cam:
        S.cabin_cam = [[p[0], p[1] + lift, p[2]] for p in S.cabin_cam]
    L_ = S.layout
    for k in ("seats", "crates"):
        for e in L_[k]:
            e["pos"][1] = round(e["pos"][1] + lift, 4)
    for d in L_["doors"]:
        d["hinge"][1] = round(d["hinge"][1] + lift, 4)
    for k in ("engine", "exhaust"):
        L_[k][1] = round(L_[k][1] + lift, 4)
    L_["steering"]["center"][1] = round(L_["steering"]["center"][1] + lift, 4)
    L_["headlights"] = [[h[0], h[1], round(h[2] + lift, 4), h[3]] for h in L_["headlights"]]
    L_["body"] = [[x, round(y + lift, 4), z, w, h] for x, y, z, w, h in L_["body"]]
    L_["size"][2] = round(L_["size"][2] + lift, 3)
    # driven front axle: differential, transfer case and the front propeller shaft
    S.box("diff_front", -0.12, 0.12, r - 0.11, r + 0.11, FA - 0.13, FA + 0.13)
    S.box("transfer_case", -0.15, 0.15, r + 0.02, r + 0.26 + lift, -0.10, 0.20)
    S.box("prop_shaft_front", -0.035, 0.035, r + 0.02, r + 0.09, 0.20, FA - 0.13)
    S.box("skid_plate", -0.30, 0.30, r + 0.12, r + 0.15, FA + 0.10, FA + 0.60)
    S.box("tow_hook_front_l", 0.28, 0.33, r + 0.18, r + 0.26, FA + 0.55, FA + 0.70, mirror=True)


CARS["su_gaz_61"] = dict(
    CARS["su_gaz_11_73"], r=0.41, lift=0.12, paint="#4a5134", chrome=False, spare="rear",
    subject="1941 GAZ-61-73 Soviet four-wheel-drive staff saloon: GAZ-11-73 body raised on a driven front axle "
            "and longer springs, large off-road tyres, painted radiator grille, khaki green for front commanders",
)


if __name__ == "__main__":
    targets = sys.argv[1:] or list(CARS)
    for k in targets:
        build_car(k, CARS[k])
