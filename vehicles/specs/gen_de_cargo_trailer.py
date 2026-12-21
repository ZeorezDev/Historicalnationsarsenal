"""Tandem-axle cargo trailer with wooden drop sides and drawbar, 1:1 scale.

Representative of the light cargo trailers towed by German trucks and tractors 1936-1950; it is not one documented
type, so its dimensions are chosen from typical bodies: bed 2.6 x 1.7 m, length 4.0 m with drawbar, width 1.86 m.
MTS axes: +Z front (drawbar), +Y up, +X left; origin on the ground midway between the axles.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb import Spec

r, AX = 0.375, 0.45
BED_Y, ZB0, ZB1, HW = 0.86, -1.30, 1.30, 0.85
S = Spec("de_cargo_trailer",
         "1940s German tandem-axle cargo trailer: flat wooden bed with low drop sides and stakes, steel frame, "
         "A-frame drawbar with towing eye and a support leg, mudguards over twin axles, canvas cover on bows, "
         "dark grey steel with natural wood",
         {"paint": "#4a4f4c", "wood": "#6b5a43", "canvas": "#5f604f", "tyre": "#232323", "metal": "#3f4240"},
         ["side planks", "stakes", "cover bows"])
b = S.box
S.group("tarp", [0, 1.8, 0])
for s, x in (("l", 0.75), ("r", -0.75)):
    S.group(f"&taillight_{s}", [x, 0.72, ZB0 - 0.04])

# ================================================================ masses
b("frame_rail_l", 0.40, 0.50, BED_Y - 0.16, BED_Y - 0.04, ZB0 + 0.05, ZB1 - 0.05, mirror=True)
b("crossmember_front", -0.80, 0.80, BED_Y - 0.14, BED_Y - 0.04, ZB1 - 0.15, ZB1 - 0.05)
b("crossmember_rear", -0.80, 0.80, BED_Y - 0.14, BED_Y - 0.04, ZB0 + 0.05, ZB0 + 0.15)
for i, z in enumerate((AX, -AX)):
    b(f"axle_{i}", -0.78, 0.78, r - 0.05, r + 0.05, z - 0.05, z + 0.05)
    b(f"spring_l_{i}", 0.40, 0.50, r + 0.05, BED_Y - 0.16, z - 0.35, z + 0.35)
    b(f"spring_r_{i}", -0.50, -0.40, r + 0.05, BED_Y - 0.16, z - 0.35, z + 0.35)
b("bed_floor", -HW, HW, BED_Y - 0.04, BED_Y + 0.04, ZB0, ZB1)
b("side_l", HW - 0.04, HW, BED_Y + 0.04, BED_Y + 0.50, ZB0, ZB1, mirror=True)
b("headboard", -HW, HW, BED_Y + 0.04, BED_Y + 0.70, ZB1 - 0.04, ZB1)
b("tailgate", -HW, HW, BED_Y + 0.04, BED_Y + 0.50, ZB0, ZB0 + 0.04)
b("mudguard_l", 0.70, 0.94, BED_Y + 0.02, BED_Y + 0.06, -0.90, 0.90, mirror=True)
b("mudguard_side_l", 0.70, 0.74, BED_Y - 0.20, BED_Y + 0.02, -0.90, 0.90, mirror=True)
S.slope("drawbar_l", 0.40, 0.48, ZB1 - 0.05, BED_Y - 0.10, 2.30, 0.58, t=0.08)
S.slope("drawbar_r", -0.48, -0.40, ZB1 - 0.05, BED_Y - 0.10, 2.30, 0.58, t=0.08)
b("drawbar_head", -0.48, 0.48, 0.52, 0.62, 2.24, 2.34)
b("tow_eye", -0.06, 0.06, 0.50, 0.62, 2.34, 2.46)
b("tarp_roof", -HW, HW, 1.96, 2.00, ZB0, ZB1, parent="tarp")
S.slope_x("tarp_shoulder_l", HW - 0.15, 1.99, HW + 0.01, 1.84, ZB0, ZB1, t=0.04, parent="tarp", mirror=True)
b("tarp_side_l", HW - 0.01, HW + 0.02, BED_Y + 0.46, 1.86, ZB0, ZB1, parent="tarp", mirror=True)
b("tarp_back", -HW, HW, BED_Y + 0.46, 1.97, ZB0 - 0.03, ZB0, parent="tarp")
b("tarp_front", -HW, HW, BED_Y + 0.66, 1.97, ZB1, ZB1 + 0.03, parent="tarp")

# ================================================================ details
S.details()
S.ribs("side_plank", HW, HW + 0.01, BED_Y + 0.04, BED_Y + 0.50, ZB0 + 0.02, ZB1 - 0.02, 5, axis="y", mirror=True)
S.ribs("tailgate_plank", -HW + 0.02, HW - 0.02, BED_Y + 0.04, BED_Y + 0.50, ZB0 - 0.01, ZB0, 5, axis="y")
S.ribs("head_plank", -HW + 0.02, HW - 0.02, BED_Y + 0.04, BED_Y + 0.70, ZB1, ZB1 + 0.01, 6, axis="y")
for i, z in enumerate((-1.10, -0.40, 0.40, 1.10)):
    b(f"stake_l_{i}", HW, HW + 0.03, BED_Y - 0.06, BED_Y + 0.52, z - 0.04, z + 0.04)
    b(f"stake_r_{i}", -HW - 0.03, -HW, BED_Y - 0.06, BED_Y + 0.52, z - 0.04, z + 0.04)
for i, z in enumerate((-1.00, 0.0, 1.00)):
    b(f"tarp_bow_{i}", -HW, HW, 2.00, 2.02, z - 0.03, z + 0.03, parent="tarp")
    b(f"tarp_strap_l_{i}", HW + 0.02, HW + 0.03, BED_Y + 0.50, 1.84, z - 0.02, z + 0.02, parent="tarp")
    b(f"tarp_strap_r_{i}", -HW - 0.03, -HW - 0.02, BED_Y + 0.50, 1.84, z - 0.02, z + 0.02, parent="tarp")
S.ribs("floor_board", -HW + 0.02, HW - 0.02, BED_Y + 0.04, BED_Y + 0.045, ZB0 + 0.05, ZB1 - 0.05, 10, axis="x")
b("tailgate_hinge_l", 0.60, 0.70, BED_Y, BED_Y + 0.06, ZB0 - 0.02, ZB0 + 0.02, mirror=True)
b("tailgate_latch_l", HW - 0.06, HW, BED_Y + 0.40, BED_Y + 0.46, ZB0 - 0.03, ZB0 + 0.02, mirror=True)
b("support_leg", 0.40, 0.48, 0.08, 0.66, 1.90, 1.98)
b("support_foot", 0.34, 0.54, 0.04, 0.08, 1.86, 2.02)
b("support_crank", 0.42, 0.46, 0.66, 0.80, 1.92, 1.96)
b("brake_lever", 0.48, 0.52, 0.60, 0.98, 1.50, 1.54)
b("brake_rod_l", 0.40, 0.42, 0.55, 0.58, -AX, 1.50)
b("chain_hook_l", 0.30, 0.34, 0.56, 0.62, 2.20, 2.26, mirror=True)
b("plate_rear", -0.24, 0.24, BED_Y - 0.14, BED_Y - 0.02, ZB0 - 0.06, ZB0 - 0.02)
b("lamp_bar", -0.82, 0.82, 0.66, 0.72, ZB0 - 0.02, ZB0 + 0.04)
b("lamp_hanger_l", 0.44, 0.48, 0.66, BED_Y - 0.10, ZB0 + 0.00, ZB0 + 0.06, mirror=True)
for s, x in (("l", 0.75), ("r", -0.75)):
    b(f"taillight_{s}", x - 0.05, x + 0.05, 0.68, 0.76, ZB0 - 0.06, ZB0 - 0.02, parent=f"&taillight_{s}")
b("reflector_l", 0.55, 0.62, 0.66, 0.72, ZB0 - 0.035, ZB0 - 0.02, mirror=True)
S.cylinder("spare_tyre", [0, BED_Y + 0.40, ZB1 + 0.12], r - 0.01, 0.16, "z", 16, "body", inner=r - 0.13)
S.cylinder("spare_hub", [0, BED_Y + 0.40, ZB1 + 0.12], r - 0.12, 0.18, "z", 10, "body")

for i, z in enumerate((-0.80, 0.0, 0.80)):
    b(f"crossmember_mid_{i}", -0.80, 0.80, BED_Y - 0.12, BED_Y - 0.04, z - 0.04, z + 0.04)
for i, z in enumerate((-0.95, -0.25, 0.45, 1.05)):
    b(f"side_hinge_l_{i}", HW, HW + 0.02, BED_Y + 0.02, BED_Y + 0.10, z - 0.06, z + 0.06)
    b(f"side_hinge_r_{i}", -HW - 0.02, -HW, BED_Y + 0.02, BED_Y + 0.10, z - 0.06, z + 0.06)
b("rub_rail_l", HW + 0.01, HW + 0.03, BED_Y + 0.48, BED_Y + 0.52, ZB0, ZB1, mirror=True)
b("rope_rail_l", HW + 0.01, HW + 0.025, BED_Y - 0.02, BED_Y + 0.02, ZB0, ZB1, mirror=True)
b("drawbar_brace", -0.44, 0.44, 0.62, 0.70, 1.72, 1.80)
b("safety_chain_l", 0.28, 0.30, 0.50, 0.56, 2.26, 2.50, mirror=True)
b("toolbox", -0.42, 0.42, BED_Y - 0.36, BED_Y - 0.13, 0.95, 1.25)
b("wheel_chock_l", 0.48, 0.62, BED_Y - 0.30, BED_Y - 0.14, -1.25, -1.05, mirror=True)
b("side_reflector_l", HW + 0.03, HW + 0.035, BED_Y + 0.20, BED_Y + 0.26, ZB0 + 0.10, ZB0 + 0.20, mirror=True)
b("jerrycan", 0.10, 0.42, BED_Y + 0.04, BED_Y + 0.38, ZB1 - 0.22, ZB1 - 0.06)

S.write([
    {"match": "taillight_(l|r|left|right)$", "material": "glass", "color": "#7a1f1a"},
    {"match": "reflector", "material": "glass", "color": "#a3241b"},
    {"match": "tyre", "material": "rubber", "color": "#232323"},
    {"match": "tarp", "material": "cloth", "color": "#5f604f"},
    {"match": "plank|floor_board|bed_floor|side_(l|r|left|right)$|headboard|tailgate$", "material": "wood",
     "color": "#6b5a43"},
    {"match": "plate_", "material": "matte", "color": "#d9d5c7"},
    {"match": ".*", "material": "metal", "color": "#4a4f4c"},
])
