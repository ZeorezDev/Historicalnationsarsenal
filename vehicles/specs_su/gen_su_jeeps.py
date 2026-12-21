"""Blockbench MCP specs for the Soviet light four-wheel-drive cars at 1:1 scale (MTS axes: +Z front, +X vehicle left).

  su_gaz_64   GAZ-64 (1941-1943): 3.36 x 1.53 x 1.69 m, wb 2.10 m, track 1.25 m, first Soviet jeep, narrow track
  su_gaz_67   GAZ-67 (1943-1944): 3.35 x 1.69 x 1.70 m, wb 2.10 m, track 1.446 m, widened GAZ-64
  su_gaz_67b  GAZ-67B (1944-1953): as GAZ-67 with the reinforced body, canvas top and front tow hooks
The open tub has door cut-outs instead of doors, as on the real cars. Every spec writes a `layout` block for the
MTS definition. Usage: python -I gen_su_jeeps.py [id ...]
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb_su import Spec

JEEPS = {
    "su_gaz_64": dict(trk=0.625, hw=0.60, fw=0.765, front=1.62, rear=-1.74, top=False, hooks=False, paint="#4b5534",
                      subject="1942 GAZ-64 Soviet light four-wheel-drive command car: narrow open tub with door "
                              "cut-outs, flat bonnet with vertical-bar grille, flat cycle-style front mudguards, "
                              "folding framed windscreen, spare wheel on the rear panel, 4BO green"),
    "su_gaz_67": dict(trk=0.723, hw=0.66, fw=0.845, front=1.62, rear=-1.73, top=False, hooks=False, paint="#4a5333",
                      subject="1943 GAZ-67 Soviet light four-wheel-drive car: wide-track version of the GAZ-64, open "
                              "tub with door cut-outs, flat wide front mudguards reaching the body, vertical-bar grille, "
                              "folding windscreen, spare wheel on the rear panel, 4BO green"),
    "su_gaz_67b": dict(trk=0.723, hw=0.66, fw=0.845, front=1.63, rear=-1.715, top=True, hooks=True, paint="#4d5636",
                       subject="1945 GAZ-67B Soviet light four-wheel-drive car: wide-track open tub with door cut-outs, "
                               "vertical-bar grille, flat wide front mudguards, front tow hooks, folding windscreen and "
                               "canvas top on bows, jerrican and spare wheel at the rear, 4BO green"),
}


def build_jeep(jid, C):
    S = Spec(jid, C["subject"],
             {"paint": C["paint"], "canvas": "#59593f", "tyre": "#252626", "metal": "#4a4c48", "glass": "#a9bcc4",
              "seat": "#3d3a30", "lens": "#fff1c8"},
             ["vertical-bar grille", "open tub with door cut-outs", "flat front mudguards"], cabin_cam=None)
    S.jitter = True
    b, sl, sx_ = S.box, S.slope, S.slope_x
    wb, r, trk, hw, fw = 2.10, 0.40, C["trk"], C["hw"], C["fw"]
    FA, RA = wb / 2, -wb / 2
    FRONT, REAR = C["front"], C["rear"]
    ft = 0.66                   # frame top
    fl = 0.62                   # tub floor
    belt = 1.12                 # tub top edge
    bw, by = 0.36, 1.13         # bonnet half-width and height
    zg = FA + 0.40              # grille plane
    zc = 0.42                   # scuttle / windscreen base
    ws_top = 1.62
    S.cabin_cam = [[0.0, 1.55, -0.80], [0.25, 1.05, zc]]
    swx, swy, swz = hw * 0.48, 1.20, zc - 0.30

    S.group("$steering_wheel", [swx, swy, swz], [40, 0, 0])
    hl = [("l", bw + 0.07, by - 0.08, zg - 0.02), ("r", -(bw + 0.07), by - 0.08, zg - 0.02)]
    for s, x, y, z in hl:
        S.group(f"&headlight_{s}", [x, y, z])
    for s, x in (("l", hw - 0.10), ("r", -(hw - 0.10))):
        S.group(f"&taillight_{s}", [x, 0.92, REAR])
        S.group(f"&brakelight_{s}", [x, 1.00, REAR])
    if C["top"]:
        S.group("tarp", [0, 1.70, -0.60])

    # ---- chassis
    b("frame_rail_l", 0.34, 0.42, ft - 0.14, ft, REAR + 0.10, FRONT - 0.10, mirror=True)
    b("crossmember_front", -0.42, 0.42, ft - 0.12, ft - 0.02, zg - 0.06, zg + 0.02)
    b("crossmember_rear", -0.42, 0.42, ft - 0.12, ft - 0.02, REAR + 0.10, REAR + 0.20)
    for nm, z in (("front", FA), ("rear", RA)):
        b(f"axle_{nm}", -(trk - 0.10), trk - 0.10, r - 0.05, r + 0.05, z - 0.05, z + 0.05)
        b(f"diff_{nm}", -0.12, 0.12, r - 0.12, r + 0.12, z - 0.13, z + 0.13)
        b(f"spring_{nm}_l", 0.34, 0.41, r + 0.04, ft - 0.13, z - 0.42, z + 0.42, mirror=True)
    b("transfer_case", -0.15, 0.15, r + 0.04, ft - 0.08, -0.20, 0.12)
    b("prop_shaft_front", -0.035, 0.035, r + 0.04, r + 0.11, 0.12, FA - 0.13)
    b("prop_shaft_rear", -0.035, 0.035, r + 0.04, r + 0.11, RA + 0.13, -0.20)
    b("engine_block", -0.24, 0.24, ft - 0.08, by - 0.20, zc + 0.05, zg - 0.16)
    b("engine_mount_l", 0.22, 0.36, ft - 0.08, ft + 0.04, zc + 0.30, zc + 0.44, mirror=True)
    b("radiator_core", -(bw - 0.05), bw - 0.05, ft - 0.02, by - 0.06, zg - 0.12, zg - 0.04)
    b("bumper_front", -(trk + 0.10), trk + 0.10, ft - 0.10, ft + 0.06, FRONT - 0.10, FRONT)
    b("bumper_iron_l", 0.34, 0.42, ft - 0.08, ft + 0.04, zg - 0.04, FRONT - 0.10, mirror=True)

    # ---- bonnet and grille
    b("bonnet_top", -(bw - 0.05), bw - 0.05, by - 0.05, by, zc - 0.02, zg)
    sx_("bonnet_shoulder_l", bw - 0.06, by - 0.01, bw, by - 0.07, zc - 0.02, zg, t=0.04, mirror=True)
    b("bonnet_side_l", bw - 0.035, bw, ft + 0.02, by - 0.06, zc - 0.02, zg, mirror=True)
    b("grille_shell", -bw, bw, ft - 0.04, by + 0.005, zg, zg + 0.05)
    b("grille_frame_side_l", bw - 0.06, bw, ft - 0.04, by + 0.005, zg + 0.05, zg + 0.07, mirror=True)

    # ---- front mudguards: flat tops running back to the tub, stepped down to the footboards
    yfm = 2 * r + 0.16
    b("fender_top_l", bw + 0.01, fw, yfm - 0.03, yfm, zc + 0.04, FA + r + 0.12, mirror=True)
    sl("fender_nose_l", bw + 0.01, fw, FA + r + 0.10, yfm - 0.01, FA + r + 0.26, yfm - 0.22, t=0.03, mirror=True)
    b("fender_lip_l", fw - 0.03, fw, yfm - 0.12, yfm, zc + 0.04, FA + r + 0.12, mirror=True)
    b("fender_inner_l", bw - 0.005, bw + 0.03, ft - 0.10, yfm, zc + 0.04, zg, mirror=True)
    sl("fender_back_l", hw - 0.02, fw, zc + 0.20, yfm - 0.02, zc + 0.02, fl + 0.04, t=0.03, mirror=True)
    b("footboard_l", hw - 0.04, fw, fl - 0.02, fl + 0.02, -0.35, zc + 0.06, mirror=True)

    # ---- tub
    zt = REAR + 0.02
    b("tub_floor", -hw, hw, fl - 0.04, fl, zt, zc + 0.04)
    b("scuttle", -hw, hw, fl, belt + 0.02, zc - 0.04, zc + 0.04)
    b("scuttle_top", -hw, hw, belt - 0.02, belt + 0.03, zc - 0.20, zc + 0.04)
    sl("scuttle_slope", -(bw + 0.01), bw + 0.01, zc + 0.04, belt + 0.01, zc + 0.20, by - 0.02, t=0.04)
    zcut0, zcut1 = -0.35, zc - 0.04          # door cut-out between the scuttle and the rear seat
    ycut = 0.84                              # cut-out sill height
    b("tub_side_front_l", hw - 0.035, hw, fl, belt, zcut1, zc + 0.04, mirror=True)
    b("tub_side_sill_l", hw - 0.035, hw, fl, ycut, zcut0, zcut1, mirror=True)
    b("tub_side_rear_l", hw - 0.035, hw, fl, belt, zt, zcut0, mirror=True)
    b("tub_rim_l", hw - 0.05, hw + 0.012, belt - 0.02, belt + 0.01, zt, zcut0, mirror=True)
    b("cutout_rim_l", hw - 0.05, hw + 0.012, ycut - 0.02, ycut + 0.01, zcut0, zcut1, mirror=True)
    b("tub_back", -hw, hw, fl, belt, zt - 0.035, zt)
    b("tub_back_rim", -hw - 0.012, hw + 0.012, belt - 0.02, belt + 0.01, zt - 0.05, zt + 0.02)
    # rear wheel houses inside the tub and the outside arches
    b("wheel_house_l", hw - 0.28, hw - 0.03, fl, 2 * r + 0.10, RA - r - 0.08, RA + r + 0.08, mirror=True)
    b("rear_arch_l", hw, fw - 0.06, 2 * r + 0.06, 2 * r + 0.10, RA - r - 0.10, RA + r + 0.10, mirror=True)
    b("rear_arch_lip_l", fw - 0.08, fw - 0.06, 2 * r - 0.06, 2 * r + 0.10, RA - r - 0.10, RA + r + 0.10, mirror=True)
    b("rear_arch_web_l", hw - 0.01, fw - 0.06, 2 * r - 0.06, 2 * r + 0.07, RA - r - 0.10, RA - r - 0.06,
      mirror=True)

    # ---- windscreen (folds forward on the hinge line)
    b("ws_frame_side_l", hw - 0.06, hw - 0.02, belt + 0.02, ws_top, zc - 0.03, zc + 0.01, mirror=True)
    b("ws_frame_top", -(hw - 0.02), hw - 0.02, ws_top - 0.04, ws_top, zc - 0.03, zc + 0.01)
    b("ws_frame_bottom", -(hw - 0.02), hw - 0.02, belt + 0.02, belt + 0.06, zc - 0.03, zc + 0.01)
    b("ws_frame_mid", -0.02, 0.02, belt + 0.06, ws_top - 0.04, zc - 0.03, zc + 0.01)

    # ---- seats
    for s, sx in (("l", 1), ("r", -1)):
        x0, x1 = sorted((sx * 0.06, sx * (hw - 0.06)))
        b(f"front_seat_base_{s}", x0, x1, fl, fl + 0.30, -0.42, -0.04)
        b(f"front_seat_cushion_{s}", x0, x1, fl + 0.30, fl + 0.40, -0.46, -0.02)
        b(f"front_seat_back_{s}", x0, x1, fl + 0.40, fl + 0.88, -0.52, -0.44)
    b("rear_bench_base", -(hw - 0.29), hw - 0.29, fl, fl + 0.30, -1.30, -0.86)
    b("rear_bench_cushion", -(hw - 0.04), hw - 0.04, fl + 0.30, fl + 0.40, -1.34, -0.82)
    b("rear_bench_back", -(hw - 0.04), hw - 0.04, fl + 0.40, belt + 0.10, zt + 0.0, zt + 0.10)

    # ================================================================ details
    S.details()
    S.ribs("grille_bar", -(bw - 0.07), bw - 0.07, ft + 0.02, by - 0.06, zg + 0.05, zg + 0.065, 9, axis="x")
    b("grille_crossbar", -(bw - 0.06), bw - 0.06, (ft + by) / 2 - 0.02, (ft + by) / 2 + 0.02, zg + 0.05, zg + 0.07)
    for s, x, y, z in hl:
        S.cylinder(f"headlight_{s}", [x, y, z + 0.04], 0.085, 0.10, "z", 12, "body")
        S.cylinder(f"headlight_lens_{s}", [x, y, z + 0.095], 0.072, 0.012, "z", 12, f"&headlight_{s}")
    S.ribs("louvre", bw, bw + 0.012, by - 0.30, by - 0.14, zc + 0.15, zg - 0.18, 6, axis="z", mirror=True)
    b("bonnet_catch_l", bw, bw + 0.02, by - 0.20, by - 0.12, zg - 0.10, zg - 0.06, mirror=True)
    b("radiator_cap", -0.03, 0.03, by, by + 0.04, zg - 0.10, zg - 0.04)
    b("crank_hole", -0.03, 0.03, ft + 0.04, ft + 0.10, zg + 0.065, zg + 0.075)
    b("plate_front", -0.20, 0.20, ft - 0.08, ft + 0.02, FRONT - 0.01, FRONT + 0.01)
    if C["hooks"]:
        b("tow_hook_front_l", 0.30, 0.36, ft - 0.08, ft + 0.02, FRONT - 0.04, FRONT + 0.10, mirror=True)
    S.glass("windscreen_glass_l", 0.03, hw - 0.07, belt + 0.07, ws_top - 0.05, zc - 0.02, zc)
    S.glass("windscreen_glass_r", -(hw - 0.07), -0.03, belt + 0.07, ws_top - 0.05, zc - 0.02, zc)
    b("ws_hinge_l", hw - 0.10, hw - 0.02, belt, belt + 0.04, zc - 0.05, zc + 0.03, mirror=True)
    b("ws_brace_l", hw - 0.02, hw + 0.01, belt - 0.10, belt + 0.40, zc - 0.02, zc + 0.01, mirror=True)
    b("wiper_l", 0.12, 0.40, ws_top - 0.06, ws_top - 0.035, zc, zc + 0.02)
    b("mirror_arm", hw - 0.02, hw + 0.16, belt + 0.12, belt + 0.14, zc - 0.02, zc)
    b("mirror_glass", hw + 0.14, hw + 0.18, belt + 0.06, belt + 0.20, zc - 0.03, zc + 0.01)
    b("dash_panel", -(hw - 0.04), hw - 0.04, belt - 0.24, belt - 0.02, zc - 0.07, zc - 0.04)
    b("instrument_cluster", swx - 0.16, swx + 0.16, belt - 0.20, belt - 0.06, zc - 0.075, zc - 0.07)
    b("gauge_speedo", swx - 0.05, swx + 0.05, belt - 0.18, belt - 0.08, zc - 0.08, zc - 0.075)
    b("steering_column", swx - 0.02, swx + 0.02, fl + 0.20, swy, swz + 0.02, zc - 0.06,
      rot=[-40, 0, 0], origin=[swx, (fl + swy) / 2 + 0.05, (swz + zc) / 2])
    S.cylinder("steering_rim", [swx, swy, swz], 0.19, 0.028, "z", 16, "$steering_wheel", inner=0.165)
    S.cylinder("steering_hub", [swx, swy, swz], 0.045, 0.05, "z", 10, "$steering_wheel")
    b("steering_spoke", swx - 0.17, swx + 0.17, swy - 0.012, swy + 0.012, swz - 0.01, swz + 0.01,
      parent="$steering_wheel")
    b("gear_lever", -0.02, 0.02, fl, fl + 0.46, zc - 0.36, zc - 0.33)
    b("transfer_lever", 0.04, 0.07, fl, fl + 0.36, zc - 0.46, zc - 0.43)
    b("handbrake", -0.10, -0.07, fl, fl + 0.32, zc - 0.50, zc - 0.47)
    b("pedal_clutch", swx + 0.06, swx + 0.11, fl - 0.01, fl + 0.14, zc - 0.20, zc - 0.16)
    b("pedal_brake", swx - 0.03, swx + 0.02, fl - 0.01, fl + 0.14, zc - 0.20, zc - 0.16)
    b("grab_handle", -(hw - 0.10), -(hw - 0.40), belt - 0.10, belt - 0.07, zc - 0.10, zc - 0.07)
    b("tub_seam_l", hw, hw + 0.006, fl + 0.18, fl + 0.21, zt, zcut0, mirror=True)
    b("exhaust_pipe", -0.48, -0.43, ft - 0.22, ft - 0.17, REAR + 0.20, zc)
    S.cylinder("exhaust_tip", [-0.455, ft - 0.195, REAR + 0.16], 0.03, 0.10, "z", 8, "body")
    b("fuel_filler", hw - 0.01, hw + 0.03, fl + 0.10, fl + 0.18, -0.30, -0.22)
    # rear panel: spare wheel, lamps, plate, pintle and (67B) jerrican bracket
    S.cylinder("spare_tyre", [0.0, 0.98, zt - 0.14], r - 0.01, 0.17, "z", 18, "body", inner=r - 0.15)
    S.cylinder("spare_rim", [0.0, 0.98, zt - 0.14], r - 0.15, 0.12, "z", 12, "body")
    b("spare_bracket", -0.05, 0.05, 0.92, 1.04, zt - 0.08, zt - 0.03)
    for s, sx in (("l", 1), ("r", -1)):
        x0, x1 = sorted((sx * (hw - 0.16), sx * (hw - 0.04)))
        b(f"taillight_{s}", x0, x1, 0.88, 0.96, zt - 0.06, zt - 0.03, parent=f"&taillight_{s}")
        b(f"brakelight_{s}", x0, x1, 0.96, 1.04, zt - 0.06, zt - 0.03, parent=f"&brakelight_{s}")
    b("plate_rear", -0.20, 0.20, ft - 0.02, ft + 0.10, zt - 0.06, zt - 0.03)
    b("pintle_hook", -0.05, 0.05, ft - 0.12, ft - 0.02, REAR - 0.04, REAR + 0.12)
    if C["top"]:
        b("jerrican", hw - 0.30, hw - 0.04, fl + 0.02, fl + 0.40, zt - 0.17, zt - 0.03)
        b("jerrican_strap", hw - 0.32, hw - 0.02, fl + 0.24, fl + 0.27, zt - 0.18, zt - 0.02)
        th = 1.66
        b("tarp_roof", -(hw - 0.02), hw - 0.02, th - 0.03, th, zt - 0.02, zc + 0.01, parent="tarp")
        sx_("tarp_shoulder_l", hw - 0.06, th - 0.01, hw + 0.01, th - 0.10, zt - 0.02, zc + 0.01, t=0.03,
            parent="tarp", mirror=True)
        b("tarp_rear", -(hw + 0.01), hw + 0.01, belt - 0.02, th - 0.05, zt - 0.04, zt - 0.01, parent="tarp")
        b("tarp_side_l", hw - 0.003, hw + 0.012, belt + 0.38, th - 0.08, zt + 0.02, zcut0, parent="tarp",
          mirror=True)
        b("tarp_side_low_l", hw - 0.003, hw + 0.012, belt, belt + 0.40, zt + 0.02, zt + 0.70, parent="tarp",
          mirror=True)
        S.glass("tarp_rear_window", -0.24, 0.24, th - 0.36, th - 0.16, zt - 0.045, zt - 0.005)
        for i, z in enumerate((zc - 0.02, -0.40, zt + 0.10)):
            b(f"tarp_bow_{i}", -(hw - 0.02), hw - 0.02, th - 0.06, th - 0.03, z - 0.02, z + 0.02, parent="tarp")
            b(f"tarp_bow_leg_l_{i}", hw - 0.05, hw - 0.02, belt, th - 0.04, z - 0.02, z + 0.02, parent="tarp")
            b(f"tarp_bow_leg_r_{i}", -(hw - 0.02), -(hw - 0.05), belt, th - 0.04, z - 0.02, z + 0.02,
              parent="tarp")
    else:
        b("top_bow_stowed", -(hw - 0.02), hw - 0.02, belt + 0.04, belt + 0.08, zt + 0.02, zt + 0.12)
        b("top_bow_bracket_l", hw - 0.05, hw - 0.01, belt - 0.04, belt + 0.08, zt + 0.02, zt + 0.12, mirror=True)
        b("shovel", -(hw + 0.012), -(hw + 0.03), 0.78, 0.84, -1.30, -0.50)

    seat_y = fl + 0.35
    S.layout = dict(
        kind="jeep", wheel="su_wheel_gaz_offroad",
        wheels=[dict(pos=[trk, r, FA], steer=True, mirror=False), dict(pos=[-trk, r, FA], steer=True, mirror=True),
                dict(pos=[trk, r, RA], steer=False, mirror=False), dict(pos=[-trk, r, RA], steer=False, mirror=True)],
        seats=[dict(pos=[swx, seat_y, -0.24], controller=True, dismount=[hw + 0.70, 0.3, -0.20]),
               dict(pos=[-swx, seat_y, -0.24], controller=False, dismount=[-(hw + 0.70), 0.3, -0.20]),
               dict(pos=[0.36, seat_y, -1.08], controller=False, dismount=[hw + 0.70, 0.3, -1.0]),
               dict(pos=[-0.36, seat_y, -1.08], controller=False, dismount=[-(hw + 0.70), 0.3, -1.0])],
        crates=[dict(pos=[0, fl + 0.10, -1.45], part="su_storage_utility")], barrels=[],
        engine=[0, (ft + by) / 2, round((zc + zg) / 2, 3)], exhaust=[-0.455, ft - 0.195, round(REAR + 0.10, 3)],
        hitch=[0, ft - 0.07, round(REAR - 0.02, 3)],
        steering=dict(center=[swx, swy, swz], tilt=40), doors=[],
        headlights=[[s, x, y, z + 0.04] for s, x, y, z in hl],
        body=[[0.0, 0.95, round((zc + FRONT) / 2, 3), 2 * bw + 0.3, 0.62],
              [0.0, 0.95, round((zc + zt) / 2, 3), 2 * hw, 0.70]],
        size=[round(FRONT - REAR, 3), round(2 * fw, 3), 1.70], siren=False, diesel=False,
    )

    P = C["paint"]
    rules = [
        {"match": "glass|tarp_rear_window", "material": "glass", "color": "#a9bcc4"},
        {"match": "lens", "material": "emissive", "color": "#fff1c8"},
        {"match": "brakelight", "material": "emissive", "color": "#e02818"},
        {"match": "taillight", "material": "glass", "color": "#7a1f1a"},
        {"match": "tyre", "material": "rubber", "color": "#252626"},
        {"match": "tarp", "material": "cloth", "color": "#59593f"},
        {"match": "cushion|seat_back|bench_back", "material": "cloth", "color": "#3d3a30"},
        {"match": "steering_rim|steering_hub|steering_spoke|gear_lever|transfer_lever|handbrake", "material": "plastic",
         "color": "#1d1b19"},
        {"match": "instrument|gauge|crank_hole", "material": "matte", "color": "#1a1a1a"},
        {"match": "plate_", "material": "matte", "color": "#d8d4c6"},
        {"match": "shovel", "material": "wood", "color": "#6b5a43"},
        {"match": "frame_rail|crossmember|axle|diff|spring|transfer_case|prop_shaft|engine|radiator_core|exhaust|"
                  "bumper|hook|pintle|hinge|wiper|mirror|pedal|catch|cap|bracket|strap|filler|steering_column|"
                  "grab_handle|ws_brace|footboard|tub_floor|seat_base|bench_base|wheel_house",
         "material": "metal", "color": "#4a4c48"},
        {"match": ".*", "material": "metal", "color": P,
         "pattern": [{"type": "speckle", "color": P, "density": 0.04}]},
    ]
    S.write(rules)


if __name__ == "__main__":
    for k in sys.argv[1:] or list(JEEPS):
        build_jeep(k, JEEPS[k])
