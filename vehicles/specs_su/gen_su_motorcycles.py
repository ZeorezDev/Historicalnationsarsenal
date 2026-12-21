"""Blockbench MCP specs for the Soviet heavy motorcycles at 1:1 scale (MTS axes: +Z front, +X vehicle left).

  su_pmz_a750     PMZ-A-750 (Podolsk, 1934-1939): 45-degree V-twin, chain drive, girder fork, 2.18 x 0.82 x 1.00 m
  su_tiz_am600    TIZ-AM-600 (Taganrog, 1931-1943): upright single, chain drive, girder fork, 2.23 x 0.82 x 1.04 m
  su_m72          M-72 (Moscow/Irbit, 1941-1960): flat twin, shaft drive, telescopic fork, 2.13 x 0.815 x 0.98 m
  *_sidecar       the same machines with the sidecar on the right, as built for the Red Army (overall width ~1.6 m)
The fork, handlebar and front mudguard turn together as $steering_wheel about the raked steering axis.
Every spec writes a `layout` block for the MTS definition. Usage: python -I gen_su_motorcycles.py [id ...]
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb_su import Spec

BIKES = {
    "su_pmz_a750": dict(engine="vtwin", fork="girder", drive="chain", wb=1.43, paint="#3f4a33", tank="#3f4a33",
                        subject="1936 PMZ-A-750 Soviet heavy motorcycle (Podolsk): 750 cc 45-degree V-twin, girder "
                                "front fork, chain final drive with guard, saddle tank with knee pads, sprung saddle "
                                "and pillion, twin exhaust pipes on the right, khaki green"),
    "su_tiz_am600": dict(engine="single", fork="girder", drive="chain", wb=1.45, paint="#3b4532", tank="#3b4532",
                         subject="1937 TIZ-AM-600 Soviet heavy motorcycle (Taganrog): 600 cc upright single-cylinder "
                                 "engine, girder front fork, chain drive, flat-sided fuel tank between the frame "
                                 "tubes, toolbox on the rear carrier, single exhaust on the right, dark green"),
    "su_m72": dict(engine="boxer", fork="tele", drive="shaft", wb=1.40, paint="#454f37", tank="#454f37",
                   subject="1942 M-72 Soviet heavy motorcycle: 750 cc flat-twin with cylinders out to both sides, "
                           "telescopic front fork, plunger rear suspension, shaft drive, rounded saddle tank with "
                           "knee pads, sprung saddle and pillion, two exhausts, 4BO green"),
}
for _k in list(BIKES):
    BIKES[_k + "_sidecar"] = dict(BIKES[_k], sidecar=True,
                                  subject=BIKES[_k]["subject"] + ", with a boat-shaped sidecar on the right side "
                                                                 "carrying a passenger seat, spare wheel and grab rail")


def build_bike(bid, C):
    SC = C.get("sidecar", False)
    S = Spec(bid, C["subject"],
             {"paint": C["paint"], "metal": "#3a3c3a", "alloy": "#8a8e8a", "tyre": "#252626", "seat": "#3a2d24",
              "lens": "#fff1c8"},
             ["heavy motorcycle frame and engine", "sprung saddle and pillion"] + (["sidecar"] if SC else []),
             cabin_cam=None)
    S.jitter = True
    b, sl, sx_ = S.box, S.slope, S.slope_x
    r, wb = 0.34, C["wb"]
    FA, RA = wb / 2, -wb / 2
    rake = 25.0                              # steering axis rake from vertical
    hy = 0.96                                # steering head top
    hz = FA - 0.10 - (hy - r) * math.tan(math.radians(rake)) + 0.10
    S.cabin_cam = [[0.0, 1.70, RA - 0.80], [0.0, 0.90, FA]]

    # steering axis passes through the head; the fork runs from the head down to the front axle
    S.group("$steering_wheel", [0, hy, hz], None)
    S.group("&headlight_c", [0, hy - 0.06, hz + 0.20])
    S.group("&taillight_c", [0, 0.64, RA - 0.29])
    S.group("&brakelight_c", [0, 0.70, RA - 0.29])

    # ---- frame (double cradle)
    seat_z, seat_y = -0.24, 0.80
    def tube(name, z0, y0, z1, y1, x=0.0, t=0.045, mirror=False, parent="body"):
        sl(name, x - t / 2, x + t / 2, z0, y0, z1, y1, t=t, mirror=mirror, parent=parent)
    b("steering_head", -0.035, 0.035, hy - 0.22, hy, hz - 0.04, hz + 0.04)
    tube("top_tube", hz - 0.02, hy - 0.06, seat_z + 0.05, seat_y - 0.02)
    tube("down_tube_l", hz - 0.02, hy - 0.18, 0.30, 0.26, x=0.07, mirror=True)
    b("cradle_l", 0.05, 0.095, 0.22, 0.27, -0.30, 0.34, mirror=True)
    tube("seat_tube_l", -0.30, 0.24, seat_z + 0.02, seat_y - 0.04, x=0.07, mirror=True)
    tube("rear_stay_l", seat_z + 0.02, seat_y - 0.04, RA - 0.02, r + 0.04, x=0.10, mirror=True)
    tube("chain_stay_l", -0.30, 0.25, RA - 0.02, r - 0.02, x=0.10, mirror=True)
    b("rear_axle_plate_l", 0.08, 0.13, r - 0.06, r + 0.08, RA - 0.07, RA + 0.06, mirror=True)
    b("rear_axle", -0.13, 0.13, r - 0.018, r + 0.018, RA - 0.018, RA + 0.018)
    if C["fork"] == "tele":
        b("plunger_l", 0.09, 0.14, r - 0.04, r + 0.18, RA - 0.035, RA + 0.035, mirror=True)

    # ---- engine and gearbox
    E = C["engine"]
    if E == "boxer":
        b("crankcase", -0.13, 0.13, 0.26, 0.56, -0.10, 0.30)
        for s, sx in (("l", 1), ("r", -1)):
            x0, x1 = sorted((sx * 0.13, sx * 0.34))
            b(f"cylinder_{s}", x0, x1, 0.38, 0.52, 0.12, 0.26)
            x2, x3 = sorted((sx * 0.33, sx * 0.40))
            b(f"cylinder_head_{s}", x2, x3, 0.36, 0.54, 0.10, 0.28)
    elif E == "vtwin":
        b("crankcase", -0.09, 0.09, 0.24, 0.46, -0.10, 0.30)
        sl("cylinder_front", -0.07, 0.07, 0.18, 0.42, 0.34, 0.72, t=0.14)
        sl("cylinder_rear", -0.07, 0.07, 0.02, 0.42, -0.06, 0.72, t=0.14)
        b("cylinder_head_front", -0.08, 0.08, 0.70, 0.78, 0.30, 0.42)
        b("cylinder_head_rear", -0.08, 0.08, 0.70, 0.78, -0.12, 0.00)
    else:
        b("crankcase", -0.09, 0.09, 0.24, 0.46, -0.08, 0.28)
        b("cylinder", -0.075, 0.075, 0.44, 0.72, 0.04, 0.20)
        b("cylinder_head", -0.085, 0.085, 0.72, 0.80, 0.02, 0.22)
    b("gearbox", -0.10, 0.10, 0.30, 0.54, -0.34, -0.08)
    b("engine_mount_l", 0.05, 0.10, 0.22, 0.32, 0.08, 0.20, mirror=True)

    # ---- tank, saddle, pillion, mudguards
    ty0, ty1 = hy - 0.18, hy + 0.02
    b("fuel_tank", -0.13, 0.13, ty0, ty1 - 0.04, seat_z + 0.12, hz - 0.06)
    sx_("fuel_tank_round_l", 0.09, ty1, 0.14, ty1 - 0.08, seat_z + 0.12, hz - 0.06, t=0.04, mirror=True)
    b("fuel_tank_crown", -0.09, 0.09, ty1 - 0.05, ty1, seat_z + 0.14, hz - 0.08)
    b("saddle", -0.13, 0.13, seat_y, seat_y + 0.07, seat_z - 0.16, seat_z + 0.14)
    b("saddle_nose", -0.06, 0.06, seat_y - 0.01, seat_y + 0.05, seat_z + 0.12, seat_z + 0.22)
    b("saddle_spring_l", 0.07, 0.10, seat_y - 0.16, seat_y, seat_z - 0.14, seat_z - 0.10, mirror=True)
    b("rear_carrier", -0.10, 0.10, 0.80, 0.83, RA - 0.18, seat_z - 0.16)
    b("pillion", -0.11, 0.11, 0.83, 0.89, RA + 0.06, seat_z - 0.20)
    R = r + 0.06
    for i in range(5):                                # rear mudguard arc
        a0, a1 = math.radians(20 + 150 * i / 5), math.radians(20 + 150 * (i + 1) / 5)
        sl(f"rear_mudguard_{i}", -0.075, 0.075, RA + R * math.cos(a0), r + R * math.sin(a0),
           RA + R * math.cos(a1), r + R * math.sin(a1), t=0.02)
    b("rear_mudguard_stay_l", 0.075, 0.095, r, r + R, RA - 0.30, RA - 0.27, mirror=True)
    # ---- fork, handlebar and front mudguard: all in $steering_wheel
    fz0 = FA + 0.02
    ang = math.degrees(math.atan2(hz - fz0, hy - r))
    for s, sx in (("l", 1), ("r", -1)):
        x = sx * 0.085
        L = math.hypot(hz - fz0, hy - 0.10 - r)
        b(f"fork_leg_{s}", x - 0.02, x + 0.02, (hy - 0.10 + r) / 2 - L / 2, (hy - 0.10 + r) / 2 + L / 2,
          (hz + fz0) / 2 - 0.02, (hz + fz0) / 2 + 0.02, parent="$steering_wheel",
          rot=[ang, 0, 0], origin=[x, (hy - 0.10 + r) / 2, (hz + fz0) / 2])
    b("fork_crown_lower", -0.11, 0.11, hy - 0.25, hy - 0.20, hz - 0.05 + 0.05, hz + 0.07 + 0.05,
      parent="$steering_wheel")
    b("fork_crown_upper", -0.11, 0.11, hy - 0.01, hy + 0.04, hz - 0.06, hz + 0.06, parent="$steering_wheel")
    b("front_axle", -0.11, 0.11, r - 0.018, r + 0.018, fz0 - 0.018, fz0 + 0.018, parent="$steering_wheel")
    if C["fork"] == "girder":
        b("girder_link_l", 0.10, 0.13, r - 0.02, r + 0.10, fz0 - 0.16, fz0 + 0.02, parent="$steering_wheel",
          mirror=True)
        b("girder_spring", -0.03, 0.03, hy - 0.20, hy + 0.10, hz + 0.08, hz + 0.14, parent="$steering_wheel")
    b("handlebar", -0.36, 0.36, hy + 0.08, hy + 0.11, hz - 0.12, hz - 0.09, parent="$steering_wheel")
    b("handlebar_riser", -0.03, 0.03, hy + 0.03, hy + 0.10, hz - 0.11, hz - 0.02, parent="$steering_wheel")
    b("grip_l", 0.29, 0.38, hy + 0.07, hy + 0.12, hz - 0.13, hz - 0.08, parent="$steering_wheel", mirror=True)
    b("lever_l", 0.18, 0.32, hy + 0.06, hy + 0.075, hz - 0.08, hz - 0.06, parent="$steering_wheel", mirror=True)
    S.cylinder("headlight", [0, hy - 0.06, hz + 0.14], 0.095, 0.14, "z", 14, "$steering_wheel")
    S.cylinder("headlight_lens", [0, hy - 0.06, hz + 0.215], 0.082, 0.012, "z", 14, "&headlight_c")
    b("headlight_bracket_l", 0.08, 0.11, hy - 0.10, hy - 0.02, hz + 0.02, hz + 0.12, parent="$steering_wheel",
      mirror=True)
    for i in range(4):                                # front mudguard arc
        a0, a1 = math.radians(30 + 120 * i / 4), math.radians(30 + 120 * (i + 1) / 4)
        sl(f"front_mudguard_{i}", -0.07, 0.07, fz0 + R * math.cos(a0), r + R * math.sin(a0),
           fz0 + R * math.cos(a1), r + R * math.sin(a1), t=0.02, parent="$steering_wheel")
    b("front_mudguard_stay_l", 0.07, 0.09, r - 0.02, r + R, fz0 - 0.02, fz0 + 0.02, parent="$steering_wheel",
      mirror=True)

    # ================================================================ details
    S.details()
    if E == "boxer":
        for s, sx in (("l", 1), ("r", -1)):
            S.ribs(f"cyl_fin_{s}", *sorted((sx * 0.15, sx * 0.33)), 0.36, 0.54, 0.10, 0.28, 6, axis="x")
            tube(f"exhaust_pipe_{s}", 0.20, 0.42, RA + 0.10, 0.30, x=sx * 0.30, t=0.04)
            S.cylinder(f"muffler_{s}", [sx * 0.30, 0.30, RA - 0.05], 0.045, 0.40, "z", 10, "body")
            b(f"muffler_hanger_{s}", *sorted((sx * 0.12, sx * 0.30)), 0.29, 0.32, RA - 0.08, RA - 0.04)
            b(f"spark_plug_{s}", *sorted((sx * 0.40, sx * 0.43)), 0.44, 0.47, 0.18, 0.21)
        b("shaft_drive_tube", -0.12, -0.08, r - 0.03, r + 0.03, RA + 0.04, -0.34)
        b("final_drive_housing", -0.16, -0.08, r - 0.09, r + 0.09, RA - 0.09, RA + 0.09)
    else:
        if E == "vtwin":
            S.ribs("cyl_fin_front", -0.075, 0.075, 0.46, 0.70, 0.36, 0.58, 5, axis="y")
            S.ribs("cyl_fin_rear", -0.075, 0.075, 0.46, 0.70, -0.10, 0.10, 5, axis="y")
            tube("exhaust_pipe_front", 0.42, 0.62, RA + 0.10, 0.30, x=-0.16, t=0.04)
            tube("exhaust_pipe_rear", -0.04, 0.62, RA + 0.10, 0.36, x=-0.20, t=0.04)
            S.cylinder("muffler_r", [-0.18, 0.33, RA - 0.05], 0.05, 0.42, "z", 10, "body")
        else:
            S.ribs("cyl_fin", -0.08, 0.08, 0.46, 0.70, 0.03, 0.21, 6, axis="y")
            tube("exhaust_pipe_r", 0.20, 0.60, RA + 0.10, 0.30, x=-0.16, t=0.04)
            S.cylinder("muffler_r", [-0.16, 0.30, RA - 0.05], 0.05, 0.44, "z", 10, "body")
        b("muffler_hanger_r", -0.20, -0.08, 0.29, 0.32, RA - 0.08, RA - 0.04)
        b("chain_guard", 0.10, 0.13, r - 0.05, r + 0.08, RA, -0.30)
        b("primary_cover", 0.09, 0.14, 0.26, 0.50, -0.30, 0.06)
        b("magneto", -0.13, -0.08, 0.44, 0.54, -0.06, 0.06)
    b("carburettor_l", 0.10, 0.16, 0.50, 0.58, -0.10, 0.00, mirror=True)
    b("air_filter", -0.06, 0.06, 0.56, 0.62, -0.30, -0.16)
    b("knee_pad_l", 0.13, 0.15, ty0 + 0.04, ty0 + 0.12, seat_z + 0.20, seat_z + 0.40, mirror=True)
    b("filler_cap", -0.04, 0.04, ty1, ty1 + 0.025, hz - 0.30, hz - 0.22)
    b("speedometer", -0.04, 0.04, ty1 - 0.01, ty1 + 0.03, hz - 0.16, hz - 0.09)
    b("footrest_l", 0.10, 0.26, 0.28, 0.31, -0.08, -0.04, mirror=True)
    b("footboard_pillion_l", 0.10, 0.24, 0.40, 0.43, -0.50, -0.44, mirror=True)
    b("kickstart", 0.10, 0.13, 0.36, 0.40, -0.32, -0.12)
    b("gear_lever", -0.14, -0.11, 0.62, 0.92, -0.06, -0.02)
    b("tool_box", 0.10, 0.18, 0.56, 0.70, RA + 0.12, RA + 0.36)
    b("stand", -0.11, 0.11, 0.06, 0.10, RA + 0.08, RA + 0.12)
    b("stand_leg_l", 0.09, 0.11, 0.06, r - 0.02, RA + 0.08, RA + 0.12, mirror=True)
    b("taillight", -0.04, 0.04, 0.59, 0.67, RA - 0.32, RA - 0.26, parent="&taillight_c")
    b("brakelight", -0.04, 0.04, 0.67, 0.72, RA - 0.32, RA - 0.26, parent="&brakelight_c")
    b("plate_rear", -0.10, 0.10, 0.62, 0.78, RA - 0.42, RA - 0.40)
    b("plate_bracket", -0.02, 0.02, 0.58, 0.72, RA - 0.42, RA - 0.30)
    b("horn", -0.05, 0.05, hy - 0.26, hy - 0.18, hz - 0.02, hz + 0.06, parent="$steering_wheel")

    seats = [dict(pos=[0, seat_y + 0.04, seat_z], controller=True, dismount=[0.85, 0.3, seat_z], compact=True),
             dict(pos=[0, 0.89, (RA + 0.06 + seat_z - 0.20) / 2], controller=False, dismount=[0.85, 0.3, -0.70],
                  compact=True)]
    wheels = [dict(pos=[0, r, FA + 0.02], steer=True, mirror=False), dict(pos=[0, r, RA], steer=False, mirror=False)]
    crates = []
    size = [round(FA + r + 0.10 - (RA - R - 0.06), 3), 0.82, round(hy + 0.12, 3)]
    if SC:
        X = -1.08                                     # sidecar wheel track
        zs = RA + 0.30
        cx0, cx1 = -1.36, -0.62                        # boat sides
        cz0, cz1 = RA - 0.30, FA - 0.05                # boat tail and nose
        b("sidecar_chassis_front", -0.62, -0.06, 0.24, 0.28, 0.22, 0.26)
        b("sidecar_chassis_rear", -1.12, -0.08, 0.24, 0.28, RA + 0.18, RA + 0.22)
        b("sidecar_chassis_rail", -1.14, -1.10, 0.24, 0.28, RA + 0.18, 0.26)
        b("sidecar_chassis_rail_in", -0.66, -0.62, 0.24, 0.28, RA + 0.18, 0.26)
        b("sidecar_strut_front", -0.64, -0.10, 0.60, 0.64, 0.20, 0.24)
        b("sidecar_axle", -1.16, -0.98, r - 0.02, r + 0.02, zs - 0.02, zs + 0.02)
        b("sidecar_axle_arm", -1.14, -1.08, r, 0.28, zs - 0.03, zs + 0.03)
        b("sidecar_spring_l", -0.70, -0.64, 0.28, 0.40, RA + 0.10, 0.10)
        b("sidecar_spring_r", -1.10, -1.04, 0.28, 0.40, RA + 0.10, 0.10)
        b("boat_floor", cx0 + 0.04, cx1 - 0.04, 0.38, 0.42, cz0 + 0.10, cz1 - 0.40)
        b("boat_side_l", cx1 - 0.04, cx1, 0.40, 0.78, cz0 + 0.10, cz1 - 0.40)
        b("boat_side_r", cx0, cx0 + 0.04, 0.40, 0.78, cz0 + 0.10, cz1 - 0.40)
        sl("boat_nose_top", cx0 + 0.02, cx1 - 0.02, cz1 - 0.42, 0.80, cz1, 0.56, t=0.04)
        sl("boat_nose_bottom", cx0 + 0.04, cx1 - 0.04, cz1 - 0.42, 0.40, cz1 - 0.02, 0.52, t=0.04)
        b("boat_nose_tip", cx0 + 0.06, cx1 - 0.06, 0.48, 0.58, cz1 - 0.06, cz1)
        b("boat_nose_side_l", cx1 - 0.04, cx1, 0.40, 0.80, cz1 - 0.42, cz1 - 0.10)
        b("boat_nose_side_r", cx0, cx0 + 0.04, 0.40, 0.80, cz1 - 0.42, cz1 - 0.10)
        b("boat_cowl", cx0 + 0.02, cx1 - 0.02, 0.76, 0.80, cz1 - 0.70, cz1 - 0.40)
        sl("boat_tail_top", cx0 + 0.02, cx1 - 0.02, cz0 + 0.12, 0.78, cz0 - 0.02, 0.62, t=0.04)
        b("boat_tail", cx0 + 0.02, cx1 - 0.02, 0.40, 0.64, cz0, cz0 + 0.12)
        b("boat_rim_l", cx1 - 0.05, cx1 + 0.01, 0.76, 0.80, cz0 + 0.10, cz1 - 0.70)
        b("boat_rim_r", cx0 - 0.01, cx0 + 0.05, 0.76, 0.80, cz0 + 0.10, cz1 - 0.70)
        b("boat_seat_base", cx0 + 0.08, cx1 - 0.08, 0.42, 0.56, cz0 + 0.30, cz0 + 0.70)
        b("boat_seat_cushion", cx0 + 0.06, cx1 - 0.06, 0.56, 0.62, cz0 + 0.26, cz0 + 0.74)
        b("boat_seat_back", cx0 + 0.06, cx1 - 0.06, 0.56, 0.86, cz0 + 0.14, cz0 + 0.28)
        S.details()
        R2 = r + 0.06
        for i in range(4):
            a0, a1 = math.radians(30 + 120 * i / 4), math.radians(30 + 120 * (i + 1) / 4)
            sl(f"sidecar_mudguard_{i}", -1.16, -1.00, zs + R2 * math.cos(a0), r + R2 * math.sin(a0),
               zs + R2 * math.cos(a1), r + R2 * math.sin(a1), t=0.02)
        b("sidecar_mudguard_stay", -1.02, -0.99, 0.28, r + R2 * 0.6, zs - 0.30, zs - 0.27)
        b("grab_rail", cx0 + 0.10, cx1 - 0.10, 0.84, 0.86, cz1 - 0.68, cz1 - 0.66)
        b("grab_rail_post_l", cx1 - 0.12, cx1 - 0.10, 0.78, 0.86, cz1 - 0.68, cz1 - 0.66)
        b("grab_rail_post_r", cx0 + 0.10, cx0 + 0.12, 0.78, 0.86, cz1 - 0.68, cz1 - 0.66)
        S.cylinder("spare_tyre", [(cx0 + cx1) / 2, 0.66, cz0 - 0.10], r - 0.02, 0.10, "z", 18, "body",
                   inner=r - 0.10)
        S.cylinder("spare_hub", [(cx0 + cx1) / 2, 0.66, cz0 - 0.10], r - 0.09, 0.08, "z", 12, "body")
        b("spare_bracket", (cx0 + cx1) / 2 - 0.04, (cx0 + cx1) / 2 + 0.04, 0.60, 0.72, cz0 - 0.08, cz0 + 0.02)
        b("boat_step", cx1 - 0.02, cx1 + 0.10, 0.34, 0.37, cz0 + 0.40, cz0 + 0.70)
        S.group("&taillight_s", [cx0 + 0.06, 0.60, cz0])
        b("sidecar_taillight", cx0 + 0.02, cx0 + 0.10, 0.56, 0.64, cz0 - 0.03, cz0, parent="&taillight_s")
        S.cylinder("sidecar_lamp", [cx0 + 0.06, 0.86, cz1 - 0.55], 0.04, 0.06, "z", 10, "body")
        b("sidecar_lamp_post", cx0 + 0.05, cx0 + 0.07, 0.78, 0.84, cz1 - 0.57, cz1 - 0.53)
        wheels.append(dict(pos=[X, r, zs], steer=False, mirror=True))
        seats.append(dict(pos=[(cx0 + cx1) / 2, 0.58, cz0 + 0.50], controller=False,
                          dismount=[-1.85, 0.3, cz0 + 0.50]))
        crates.append(dict(pos=[(cx0 + cx1) / 2, 0.50, cz1 - 0.55], part="su_storage_boot"))
        size[1] = round(-cx0 + 0.42, 3)

    S.layout = dict(
        kind="motorcycle", wheel="su_wheel_moto", wheels=wheels, seats=seats, crates=crates, barrels=[],
        engine=[0, 0.42, 0.10], exhaust=[-0.30 if E == "boxer" else -0.17, 0.31, round(RA - 0.27, 3)],
        steering=dict(center=[0, hy, hz], axis=[0, math.cos(math.radians(rake)), -math.sin(math.radians(rake))],
                      tilt=0),
        headlights=[["c", 0, hy - 0.06, hz + 0.22]], doors=[], sidecar=SC,
        body=[[0, 0.60, z, 0.8, 1.0] for z in (RA + 0.1, 0.0, FA - 0.1)]
             + ([[-0.99, 0.60, z, 0.8, 0.6] for z in (RA - 0.1, 0.0, 0.40)] if SC else []),
        size=size, siren=False, diesel=False,
    )

    P = C["paint"]
    rules = [
        {"match": "lens", "material": "emissive", "color": "#fff1c8"},
        {"match": "brakelight", "material": "emissive", "color": "#e02818"},
        {"match": "taillight$|sidecar_taillight", "material": "glass", "color": "#7a1f1a"},
        {"match": "tyre", "material": "rubber", "color": "#252626"},
        {"match": "saddle$|saddle_nose|pillion|boat_seat_cushion|boat_seat_back|knee_pad|grip", "material": "leather",
         "color": "#3a2d24"},
        {"match": "cyl_fin|cylinder|crankcase|gearbox|primary_cover|final_drive|carburettor", "material": "metal",
         "color": "#8a8e8a"},
        {"match": "exhaust|muffler|frame|tube|stay|cradle|fork_leg|crown|axle|plate_|link|spring|handlebar|riser|"
                  "lever|footrest|footboard|kickstart|stand|bracket|hanger|chassis|strut|arm|rail|carrier|magneto|"
                  "plug|horn|shaft|cap|speedometer|step|post|steering_head|plunger|chain|air_filter",
         "material": "metal", "color": "#3a3c3a"},
        {"match": ".*", "material": "metal", "color": P,
         "pattern": [{"type": "speckle", "color": P, "density": 0.03}]},
    ]
    S.write(rules)


if __name__ == "__main__":
    for k in sys.argv[1:] or list(BIKES):
        build_bike(k, BIKES[k])
