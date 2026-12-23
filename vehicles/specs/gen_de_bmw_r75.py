"""BMW R 75 motorcycle with driven sidecar at 1:1 scale.

de.wikipedia "BMW R 75": length 2.40 m, width 1.73 m, height 1.00 m, wheelbase 1.444 m, about 420 kg, 4.50-16
tyres, from 1941. Flat-twin engine with the cylinders sticking out on both sides; sidecar on the right (-X).
MTS axes: +Z front, +Y up, +X vehicle left; origin on the ground between the motorcycle axles.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb import Spec

FA, RA, r = 0.722, -0.722, 0.33
SX = -0.85                       # sidecar body centre line
S = Spec("de_bmw_r75",
         "1941 BMW R75 German military motorcycle with sidecar: flat-twin engine with cylinders sticking out "
         "both sides, teardrop fuel tank, sprung saddle and pillion seat, deep mudguards, telescopic fork, "
         "boat-shaped sidecar on the right with a spare wheel on its rear deck, dark grey",
         {"paint": "#4a4f4c", "metal": "#3f4240", "tyre": "#232323", "seat": "#2e2b28", "lens": "#e9e3c4"},
         ["flat twin cylinders", "boat sidecar"])
b = S.box

S.group("$steering_wheel", [0, 1.00, FA - 0.10])
S.group("&headlight_c", [0, 0.90, FA + 0.05])
S.group("&taillight_c", [0, 0.78, RA - 0.45])

# ================================================================ masses
# frame and engine
b("frame_top", -0.03, 0.03, 0.74, 0.80, -0.80, FA - 0.18)
b("frame_down_l", 0.05, 0.09, 0.30, 0.76, FA - 0.30, FA - 0.22, rot=[20, 0, 0], origin=[0.07, 0.53, FA - 0.26],
  mirror=True)
b("frame_lower_l", 0.05, 0.09, 0.26, 0.32, RA + 0.10, FA - 0.30, mirror=True)
b("frame_rear_l", 0.05, 0.09, 0.32, 0.80, RA + 0.06, RA + 0.12, mirror=True)
b("crankcase", -0.14, 0.14, 0.28, 0.58, 0.05, 0.42)
b("cylinder_l", 0.14, 0.32, 0.36, 0.52, 0.18, 0.34, mirror=True)
b("gearbox", -0.12, 0.12, 0.30, 0.56, -0.25, 0.05)
b("tank", -0.13, 0.13, 0.80, 0.96, -0.05, 0.45)
S.slope_x("tank_shoulder_l", 0.08, 0.99, 0.15, 0.90, -0.05, 0.45, t=0.04, mirror=True)
# fork and mudguards
b("fork_l", 0.07, 0.11, r, 0.98, FA - 0.08, FA - 0.02, rot=[-25, 0, 0], origin=[0.09, 0.66, FA - 0.05],
  parent="$steering_wheel", mirror=True)
b("fork_crown", -0.11, 0.11, 0.92, 0.98, FA - 0.24, FA - 0.14, parent="$steering_wheel")
S.slope("guard_front", -0.08, 0.08, FA + 0.42, r + 0.12, FA + 0.10, 2 * r + 0.06, t=0.03, parent="$steering_wheel")
b("guard_front_crown", -0.08, 0.08, 2 * r + 0.04, 2 * r + 0.08, FA - 0.20, FA + 0.10, parent="$steering_wheel")
S.slope("guard_front_back", -0.08, 0.08, FA - 0.20, 2 * r + 0.06, FA - 0.40, r + 0.25, t=0.03, parent="$steering_wheel")
S.slope("guard_rear_front", -0.09, 0.09, RA + 0.40, r + 0.30, RA + 0.15, 2 * r + 0.08, t=0.03)
b("guard_rear_crown", -0.09, 0.09, 2 * r + 0.06, 2 * r + 0.10, RA - 0.25, RA + 0.15)
S.slope("guard_rear_back", -0.09, 0.09, RA - 0.25, 2 * r + 0.08, RA - 0.50, r + 0.05, t=0.03)
# ================================================================ details
S.details()
b("cylinder_head_l", 0.32, 0.38, 0.34, 0.54, 0.16, 0.36, mirror=True)
b("guard_front_stay_l", 0.08, 0.10, r, 2 * r + 0.06, FA - 0.02, FA + 0.02, mirror=True, parent="$steering_wheel")
b("guard_rear_stay_l", 0.09, 0.11, r, 2 * r + 0.08, RA - 0.02, RA + 0.02, mirror=True)
b("final_drive", 0.02, 0.16, r - 0.10, r + 0.10, RA - 0.10, RA + 0.10)
b("drive_shaft", 0.06, 0.12, r - 0.04, r + 0.04, RA, -0.25)
b("saddle", -0.12, 0.12, 0.84, 0.90, -0.40, -0.10)
b("saddle_spring_l", 0.02, 0.06, 0.78, 0.84, -0.38, -0.32, mirror=True)
b("pillion", -0.11, 0.11, 0.86, 0.92, -0.82, -0.58)
b("pillion_post", -0.03, 0.03, 0.80, 0.86, -0.74, -0.66)
b("footboard_l", 0.08, 0.30, 0.24, 0.27, -0.15, 0.10, mirror=True)
b("rack", -0.12, 0.12, 2 * r + 0.10, 2 * r + 0.12, RA - 0.40, RA - 0.10)
# sidecar: chassis links, boat body, wheel guard
b("sc_link_front", SX + 0.10, -0.05, 0.30, 0.36, FA - 0.36, FA - 0.30)
b("sc_link_rear", SX + 0.10, -0.05, 0.30, 0.36, RA + 0.14, RA + 0.20)
b("sc_frame_inner", SX + 0.10, SX + 0.16, 0.26, 0.36, RA - 0.10, FA - 0.20)
b("sc_floor", SX - 0.27, SX + 0.27, 0.36, 0.42, -0.95, 0.45)
b("sc_side_outer", SX - 0.30, SX - 0.26, 0.36, 0.80, -0.95, 0.45)
b("sc_side_inner", SX + 0.26, SX + 0.30, 0.36, 0.80, -0.95, 0.45)
S.slope("sc_nose", SX - 0.26, SX + 0.26, 0.45, 0.80, 0.95, 0.52, t=0.04)
S.slope("sc_nose_bottom", SX - 0.24, SX + 0.24, 0.45, 0.38, 0.95, 0.50, t=0.04)
S.slope_x("sc_nose_side_inner", SX + 0.28, 0.80, SX + 0.20, 0.50, 0.45, 0.85, t=0.04)
S.slope_x("sc_nose_side_outer", SX - 0.28, 0.80, SX - 0.20, 0.50, 0.45, 0.85, t=0.04)
b("sc_deck_front", SX - 0.28, SX + 0.28, 0.78, 0.82, 0.10, 0.48)
b("sc_back", SX - 0.28, SX + 0.28, 0.40, 0.82, -0.99, -0.95)
S.slope("sc_tail", SX - 0.24, SX + 0.24, -0.97, 0.80, -1.20, 0.55, t=0.04)
b("sc_guard", SX - 0.62, SX - 0.42, 2 * r + 0.06, 2 * r + 0.10, RA - 0.10, RA + 0.50)
b("sc_guard_arm", SX - 0.42, SX - 0.30, 0.50, 2 * r + 0.10, RA + 0.15, RA + 0.25)
b("sc_axle", SX - 0.50, SX - 0.30, r - 0.03, r + 0.03, RA + 0.17, RA + 0.23)

b("handlebar", -0.34, 0.34, 0.97, 1.00, FA - 0.24, FA - 0.21, parent="$steering_wheel")
b("grip_l", 0.28, 0.36, 0.96, 1.01, FA - 0.25, FA - 0.20, parent="$steering_wheel", mirror=True)
b("lamp_bracket", -0.04, 0.04, 0.82, 0.92, FA - 0.14, FA - 0.02, parent="$steering_wheel")
S.cylinder("headlight_shell", [0, 0.90, FA + 0.00], 0.09, 0.12, "z", 12, "$steering_wheel")
S.cylinder("headlight_lens", [0, 0.90, FA + 0.065], 0.075, 0.01, "z", 12, "&headlight_c")
b("taillight", -0.04, 0.04, 0.74, 0.80, RA - 0.47, RA - 0.43, parent="&taillight_c")
b("tank_cap", -0.03, 0.03, 0.96, 0.99, 0.20, 0.26)
b("tank_pad_l", 0.13, 0.14, 0.82, 0.92, 0.05, 0.25, mirror=True)
S.ribs("cyl_fin_l", 0.15, 0.31, 0.35, 0.53, 0.17, 0.35, 4, axis="x")
S.ribs("cyl_fin_r", -0.31, -0.15, 0.35, 0.53, 0.17, 0.35, 4, axis="x")
S.cylinder("exhaust_pipe_l", [0.20, 0.26, -0.40], 0.035, 0.90, "z", 8, "body", mirror=True)
S.cylinder("silencer_l", [0.20, 0.30, RA - 0.15], 0.06, 0.40, "z", 10, "body", mirror=True)
b("air_filter", -0.08, 0.08, 0.80, 0.86, 0.46, 0.58)
b("kick_start", 0.12, 0.14, 0.30, 0.50, -0.18, -0.14)
b("plate_front", -0.005, 0.005, 2 * r + 0.08, 2 * r + 0.20, FA - 0.05, FA + 0.15, parent="$steering_wheel")
b("plate_rear", -0.10, 0.10, 0.50, 0.62, RA - 0.50, RA - 0.48)
b("pannier_l", 0.09, 0.22, 0.48, 0.70, RA - 0.30, RA + 0.08, mirror=True)
b("sc_seat", SX - 0.22, SX + 0.22, 0.42, 0.56, -0.70, -0.20)
b("sc_backrest", SX - 0.22, SX + 0.22, 0.56, 0.80, -0.80, -0.70)
b("sc_grab_rail", SX - 0.22, SX + 0.22, 0.82, 0.85, 0.06, 0.10)
b("sc_step", SX + 0.30, SX + 0.46, 0.36, 0.40, -0.30, 0.00)
S.cylinder("sc_spare_tyre", [SX, 0.92, -1.05], r - 0.02, 0.11, "y", 16, "body", inner=r - 0.13)
S.cylinder("sc_spare_hub", [SX, 0.92, -1.05], r - 0.12, 0.12, "y", 10, "body")
b("sc_spare_mount", SX - 0.05, SX + 0.05, 0.80, 0.87, -1.10, -0.98)
b("sc_lamp", SX - 0.04, SX + 0.04, 0.82, 0.90, 0.40, 0.48)

b("lever_l", 0.20, 0.30, 0.965, 0.98, FA - 0.30, FA - 0.25, parent="$steering_wheel", mirror=True)
b("speedometer", -0.04, 0.04, 0.98, 1.03, FA - 0.22, FA - 0.16, parent="$steering_wheel")
b("horn", 0.05, 0.11, 0.70, 0.76, FA - 0.30, FA - 0.24)
b("fork_gaiter_l", 0.065, 0.115, r + 0.05, r + 0.20, FA - 0.04, FA + 0.04, mirror=True, parent="$steering_wheel")
b("carburettor_l", 0.14, 0.20, 0.50, 0.58, 0.05, 0.15, mirror=True)
b("plug_lead_l", 0.12, 0.34, 0.54, 0.555, 0.25, 0.27, mirror=True)
b("engine_guard", 0.30, 0.42, 0.30, 0.35, 0.34, 0.40)
b("gear_lever", 0.11, 0.14, 0.56, 0.80, -0.10, -0.06)
b("pillion_peg_l", 0.09, 0.20, 0.36, 0.39, -0.70, -0.66, mirror=True)
b("pannier_strap_l", 0.22, 0.225, 0.48, 0.70, RA - 0.12, RA - 0.08, mirror=True)
b("sc_tonneau", SX - 0.25, SX + 0.25, 0.80, 0.82, -0.94, -0.80)
b("sc_guard_stay", SX - 0.62, SX - 0.58, r, 2 * r + 0.06, RA + 0.18, RA + 0.22)
b("sc_taillight", SX - 0.04, SX + 0.04, 0.62, 0.68, -1.16, -1.12)
b("sc_handle", SX + 0.20, SX + 0.28, 0.79, 0.84, -0.40, -0.30)
b("sc_plate", SX - 0.10, SX + 0.10, 0.44, 0.54, -1.02, -0.99)
b("sc_rub_strip", SX - 0.31, SX - 0.30, 0.60, 0.64, -0.95, 0.45)
b("brake_rod", 0.10, 0.12, 0.28, 0.30, RA + 0.10, -0.10)

S.write([
    {"match": "lens", "material": "emissive", "color": "#e9e3c4"},
    {"match": "taillight", "material": "glass", "color": "#7a1f1a"},
    {"match": "tyre", "material": "rubber", "color": "#232323"},
    {"match": "saddle$|pillion$|sc_seat|sc_backrest|grip|tank_pad", "material": "leather", "color": "#2e2b28"},
    {"match": "plate_", "material": "matte", "color": "#d9d5c7"},
    {"match": "crankcase|cylinder|fin|gearbox|drive|frame|fork|exhaust|silencer|handlebar|bracket|spring|post|"
              "link|axle|kick|stay|rack|mount|rail|hub|cap|filter|step|footboard", "material": "metal", "color": "#3f4240"},
    {"match": ".*", "material": "metal", "color": "#4a4f4c"},
])
