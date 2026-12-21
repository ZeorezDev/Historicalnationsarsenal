"""VW Type 11 saloon (the post-war Volkswagen, series production from 27 Dec 1945) at 1:1 scale.

Volkswagen newsroom: length 4.07 m, width 1.54 m, height 1.55 m, wheelbase 2.40 m. Track about 1.29/1.25 m,
5.00-16 tyres. Rounded two-door body with separate wings, running boards, split oval rear window, rear engine.
The body is lofted from a side profile: each profile segment is one sloped top panel plus side panels.
MTS axes: +Z front, +Y up, +X vehicle left; origin on the ground between the axles.
"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb import Spec

FA, RA, r, trk, ww = 1.20, -1.20, 0.335, 0.645, 0.77
FL, SILL, BELT = 0.34, 0.40, 0.96
S = Spec("de_vw_type11",
         "1946 Volkswagen Type 11 saloon (Beetle): rounded two-door body, sloping front lid without grille, "
         "separate round wings with headlights set into the front wings, running boards, split oval rear "
         "window, louvred rear engine lid, chrome blade bumpers, dark grey-green paint",
         {"paint": "#4b5249", "chrome": "#b9bcbd", "tyre": "#232323", "glass": "#a9bcc4", "seat": "#5b5145",
          "lens": "#e9e3c4"},
         ["split rear window", "round wings"])
b = S.box

# side profile of the body top: (z, y, segment type to the next point)
P = [(2.00, 0.50, "nose"), (1.92, 0.72, "hood"), (1.70, 0.86, "hood"), (1.35, 0.94, "hood"), (0.92, 0.99, "cowl"),
     (0.78, 1.00, "ws"), (0.52, 1.42, "roof"), (0.35, 1.48, "roof"), (0.10, 1.52, "roof"), (-0.26, 1.53, "roof"),
     (-0.45, 1.52, "roof"), (-0.65, 1.50, "roof"), (-0.85, 1.44, "rearwin"), (-1.20, 1.27, "lid"),
     (-1.55, 1.02, "lid"), (-1.88, 0.78, "lid"), (-2.05, 0.52, None)]
DOOR = (-0.26, 0.76)


def W(z):
    """Half width of the body shell (without wings) at z."""
    if z > 1.60:
        return 0.50 + (2.0 - z) * 0.125
    if z > 0.95:
        return 0.55 + (1.60 - z) * 0.14
    if z > -1.20:
        return 0.68
    return 0.68 - (-1.20 - z) * 0.18


S.group("$door_l", [0.68, 0.70, DOOR[1]])
S.group("$door_r", [-0.68, 0.70, DOOR[1]])
S.group("$steering_wheel", [0.35, 1.00, 0.40], [-30, 0, 0])
for s, x in (("l", trk + 0.02), ("r", -trk - 0.02)):
    S.group(f"&headlight_{s}", [x, 2 * r + 0.07, FA + 0.36])
    S.group(f"&taillight_{s}", [x * 1.03, 2 * r + 0.02, RA - 0.42])

# ================================================================ masses
b("floor_pan", -0.62, 0.62, FL - 0.06, FL, -1.95, 1.90)
b("tunnel", -0.10, 0.10, FL, FL + 0.12, -1.05, 0.80)
b("sill_l", 0.62, 0.68, FL - 0.04, SILL, DOOR[0] - 0.95, DOOR[1] + 0.17, mirror=True)
b("axle_front", -trk + 0.08, trk - 0.08, r - 0.05, r + 0.05, FA - 0.05, FA + 0.05)
b("axle_rear", -trk + 0.08, trk - 0.08, r - 0.06, r + 0.06, RA - 0.06, RA + 0.06)
b("axle_link_l", trk - 0.16, trk - 0.10, r + 0.05, FL - 0.06, FA - 0.04, FA + 0.04, mirror=True)
b("axle_link_rear_l", trk - 0.16, trk - 0.10, r + 0.06, FL - 0.06, RA - 0.04, RA + 0.04, mirror=True)
b("engine_block", -0.40, 0.40, FL - 0.02, 0.76, -1.92, -1.32)
# lofted shell
for i in range(len(P) - 1):
    (z0, y0, kind), (z1, y1, _) = P[i], P[i + 1]
    wz = min(W(z0), W(z1))
    if kind == "ws":
        S.slope("windscreen_glass", -0.52, 0.52, z0, y0, z1, y1, t=0.02)
        S.slope("a_pillar_l", 0.52, 0.64, z0, y0 - 0.02, z1, y1, t=0.05, mirror=True)
        continue
    if kind in ("roof", "rearwin"):
        S.slope(f"roof_{i}", -0.52, 0.52, z0, y0, z1, y1)
        ym = min(y0, y1)
        S.slope_x(f"roof_edge_l_{i}", 0.51, ym - 0.01, 0.61, ym - 0.08, z1, z0, t=0.04)
        S.slope_x(f"roof_edge_r_{i}", -0.51, ym - 0.01, -0.61, ym - 0.08, z1, z0, t=0.04)
        # rain gutter along the roofline: closes the triangle between the sloped roof and the window band
        tg = 0.10 + abs(y1 - y0)
        dg = tg / 2 - 0.01
        S.slope(f"roof_gutter_{i}_l", 0.58, 0.62, z0, y0 - dg, z1, y1 - dg, t=tg, mirror=True)
        # window band (tumblehome): glass inside the door and quarter openings, body colour elsewhere
        in_door = z1 >= DOOR[0] - 0.01
        nm = "side_glass" if kind == "roof" else "c_panel"
        S.slope_x(f"{nm}_l_{i}", 0.68, BELT, 0.60, ym - 0.07, z1, z0, t=0.02,
                  parent="$door_l" if in_door else "body")
        S.slope_x(f"{nm}_r_{i}", -0.68, BELT, -0.60, ym - 0.07, z1, z0, t=0.02,
                  parent="$door_r" if in_door else "body")
        continue
    nm = {"nose": "nose", "hood": "front_lid", "cowl": "cowl", "lid": "engine_lid"}[kind]
    S.slope(f"{nm}_{i}", -wz + 0.03, wz - 0.03, z0, y0, z1, y1)
    S.slope_fill(f"side_{i}", wz - 0.04, wz, z0, y0, z1, y1, 0.56 if z1 < -1.98 else SILL - 0.02,   # rear apron below
                 steps=max(2, math.ceil(abs(y1 - y0) / 0.05)), mirror=True)
b("cowl_side_l", 0.64, 0.68, SILL - 0.02, BELT, DOOR[1], 0.92, mirror=True)
b("quarter_l", 0.64, 0.68, SILL - 0.02, BELT, -1.20, DOOR[0] - 0.01, mirror=True)
b("belt_rail_l", 0.66, 0.70, BELT - 0.03, BELT + 0.01, -1.20, DOOR[0] - 0.01, mirror=True)
b("rear_shelf", -0.62, 0.62, BELT - 0.04, BELT, -1.20, -0.85)
b("rear_apron", -0.56, 0.56, FL, 0.56, -2.06, -1.98)
b("front_apron", -0.48, 0.48, FL, 0.52, 1.96, 2.02)
# doors
for s, sx in (("l", 1), ("r", -1)):
    b(f"door_panel_{s}", sx * 0.64, sx * 0.68, SILL, BELT, DOOR[0], DOOR[1], parent=f"$door_{s}")
    b(f"door_frame_rear_{s}", sx * 0.62, sx * 0.67, BELT, 1.40, DOOR[0], DOOR[0] + 0.04, parent=f"$door_{s}")
# wings, running boards
yc = 2 * r + 0.10
S.slope("wing_front_l", trk - 0.10, ww, FA + 0.62, 0.50, FA + 0.25, yc, t=0.05, mirror=True)
b("wing_crown_l", trk - 0.10, ww, yc - 0.03, yc + 0.02, FA - 0.25, FA + 0.25, mirror=True)
S.slope("wing_back_l", trk - 0.10, ww, FA - 0.25, yc, FA - 0.62, SILL + 0.02, t=0.05, mirror=True)
b("wing_valance_l", trk - 0.12, trk - 0.08, 0.60, yc, FA - 0.30, FA + 0.30, mirror=True)
b("running_board_l", 0.64, ww - 0.02, SILL - 0.02, SILL + 0.02, RA + 0.55, FA - 0.55, mirror=True)
S.slope("wing_rear_front_l", trk - 0.08, ww, RA + 0.62, SILL + 0.02, RA + 0.25, yc, t=0.05, mirror=True)
b("wing_rear_crown_l", trk - 0.08, ww, yc - 0.03, yc + 0.02, RA - 0.25, RA + 0.25, mirror=True)
S.slope("wing_rear_back_l", trk - 0.08, ww, RA - 0.25, yc, RA - 0.68, 0.42, t=0.05, mirror=True)
b("wing_rear_valance_l", trk - 0.10, trk - 0.06, 0.60, yc, RA - 0.30, RA + 0.30, mirror=True)
b("bumper_front", -0.70, 0.70, 0.36, 0.46, 2.06, 2.11)
b("bumper_iron_front_l", 0.36, 0.42, 0.38, 0.44, 1.96, 2.06, mirror=True)
b("bumper_rear", -0.70, 0.70, 0.36, 0.46, -2.15, -2.10)
b("bumper_iron_rear_l", 0.36, 0.42, 0.38, 0.44, -2.10, -2.00, mirror=True)

# ================================================================ details
S.details()
for s, sx in (("l", 1), ("r", -1)):
    S.cylinder(f"headlight_{s}", [sx * (trk + 0.02), yc - 0.03, FA + 0.36], 0.085, 0.16, "z", 12, "body")
    S.cylinder(f"headlight_lens_{s}", [sx * (trk + 0.02), yc - 0.03, FA + 0.445], 0.072, 0.01, "z", 12,
               f"&headlight_{s}")
    b(f"taillight_{s}", sx * (trk - 0.02), sx * (trk + 0.08), yc - 0.08, yc + 0.03, RA - 0.47, RA - 0.37,
      parent=f"&taillight_{s}")
    b(f"door_handle_{s}", sx * 0.68, sx * 0.70, BELT - 0.10, BELT - 0.07, DOOR[0] + 0.06, DOOR[0] + 0.16,
      parent=f"$door_{s}")
    b(f"door_hinge_{s}", sx * 0.68, sx * 0.695, 0.55, 0.65, DOOR[1] - 0.06, DOOR[1] - 0.01, parent=f"$door_{s}")
    b(f"door_hinge_top_{s}", sx * 0.68, sx * 0.695, 0.80, 0.90, DOOR[1] - 0.06, DOOR[1] - 0.01,
      parent=f"$door_{s}")
    # vent glass under the raked A-pillar, in bands that follow the pillar line (0.78, 0.98) -> (0.52, 1.42)
    for k in range(6):
        ya_, yb_ = BELT + (1.42 - BELT) * k / 6, BELT + (1.42 - BELT) * (k + 1) / 6
        zp = 0.78 - (yb_ - 0.98) / 0.44 * 0.26 + 0.03
        b(f"vent_glass_{s}_{k}", sx * 0.63, sx * 0.64, ya_, yb_, 0.50, min(zp, DOOR[1]), parent=f"$door_{s}")
b("b_pillar_l", 0.60, 0.69, BELT, 1.45, DOOR[0] - 0.10, DOOR[0] - 0.01, mirror=True)
# split oval rear window on the rear window segment (-0.85 -> -1.20)
for s, x0, x1 in (("l", 0.03, 0.30), ("r", -0.30, -0.03)):
    S.slope(f"rear_window_{s}", x0, x1, -0.90, 1.455, -1.12, 1.35, t=0.01)
b("rear_window_bar", -0.03, 0.03, 1.32, 1.47, -1.12, -0.90)
S.ribs("lid_louvre", -0.30, 0.30, 1.16, 1.18, -1.30, -1.24, 4, axis="x")
b("lid_handle", -0.06, 0.06, 0.66, 0.70, -1.96, -1.92)
b("plate_rear", -0.20, 0.20, 0.50, 0.62, -2.08, -2.06)
b("plate_lamp", -0.06, 0.06, 0.62, 0.68, -2.08, -2.02)
b("plate_front", -0.20, 0.20, 0.44, 0.53, 2.10, 2.12)
b("front_lid_handle", -0.05, 0.05, 0.70, 0.74, 1.92, 1.98)
b("lid_trim", -0.02, 0.02, 0.86, 0.99, 0.92, 1.70)
S.cylinder("emblem", [0, 0.80, 1.85], 0.06, 0.02, "z", 12, "body")
b("wiper_l", 0.06, 0.34, BELT + 0.04, BELT + 0.055, 0.76, 0.78, mirror=True)
b("horn_grille_l", 0.28, 0.40, 0.56, 0.64, 2.00, 2.03, mirror=True)
S.ribs("rb_tread", 0.66, ww - 0.04, SILL + 0.02, SILL + 0.03, RA + 0.60, FA - 0.60, 5, axis="x")
S.ribs("rb_tread_r", -ww + 0.04, -0.66, SILL + 0.02, SILL + 0.03, RA + 0.60, FA - 0.60, 5, axis="x")
S.cylinder("exhaust_tip_l", [0.28, 0.42, -2.10], 0.03, 0.12, "z", 8, "body", mirror=True)
# interior
b("seat_front_l", 0.12, 0.56, FL + 0.08, FL + 0.32, -0.05, 0.40, mirror=True)
b("seat_front_back_l", 0.12, 0.56, FL + 0.32, BELT + 0.10, -0.12, -0.02, mirror=True)
b("seat_base_l", 0.16, 0.52, FL, FL + 0.08, 0.00, 0.35, mirror=True)
b("rear_bench", -0.60, 0.60, FL, FL + 0.32, -0.95, -0.50)
b("rear_bench_back", -0.60, 0.60, FL + 0.32, BELT + 0.04, -1.04, -0.94)
b("dash", -0.62, 0.62, BELT - 0.18, BELT, 0.70, 0.80)
b("instrument_panel", 0.20, 0.44, BELT - 0.16, BELT - 0.04, 0.69, 0.70)
b("steering_column", 0.33, 0.37, FL + 0.20, 1.00, 0.40, 0.70, rot=[30, 0, 0], origin=[0.35, 0.70, 0.55])
b("gear_lever", -0.015, 0.015, FL + 0.12, FL + 0.50, 0.25, 0.28)
S.cylinder("steering_rim", [0.35, 1.00, 0.40], 0.19, 0.03, "z", 16, "$steering_wheel", inner=0.165)
S.cylinder("steering_hub", [0.35, 1.00, 0.40], 0.04, 0.05, "z", 8, "$steering_wheel")

S.write([
    {"match": "glass|window_(l|r|left|right)$", "material": "glass", "color": "#a9bcc4"},
    {"match": "lens", "material": "emissive", "color": "#e9e3c4"},
    {"match": "taillight_(l|r|left|right)$", "material": "glass", "color": "#7a1f1a"},
    {"match": "tyre", "material": "rubber", "color": "#232323"},
    {"match": "seat_front|bench", "material": "cloth", "color": "#5b5145"},
    {"match": "steering_rim|steering_hub|gear_lever", "material": "plastic", "color": "#1d1b19"},
    {"match": "plate_(front|rear)", "material": "matte", "color": "#d9d5c7"},
    {"match": "instrument", "material": "matte", "color": "#1a1a1a"},
    {"match": "rb_tread", "material": "rubber", "color": "#2a2a2a"},
    {"match": "bumper_front$|bumper_rear$|headlight_(l|r|left|right)$|handle|hinge|emblem|wiper|lid_trim|"
              "exhaust_tip|horn_grille|plate_lamp|window_bar", "material": "metal", "color": "#b9bcbd"},
    {"match": "axle|engine_block|tunnel|floor|bumper_iron|link|column|seat_base", "material": "metal",
     "color": "#4c4e4b"},
    {"match": ".*", "material": "metal", "color": "#4b5249"},
])
