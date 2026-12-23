"""Lanz Bulldog D 9506 (HR 8) farm tractor at 1:1 scale.

Wikibooks Traktorenlexikon: length 3.445 m, width 1.78 m, height 2.185 m, wheelbase 2.035 m.
Single-cylinder hot-bulb engine lying flat in the front, radiator at the very front, flywheel on the left side,
belt pulley on the right, large rear wheels with fenders, driver standing/sitting at the rear.
MTS axes: +Z front, +Y up, +X vehicle left; origin on the ground between the axles.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb import Spec

FA, RA = 1.0175, -1.0175
RF, RR = 0.40, 0.65                 # front / rear wheel radius
S = Spec("de_lanz_bulldog",
         "1938 Lanz Bulldog D 9506 German single-cylinder hot-bulb farm tractor: flat-topped engine body with a "
         "rounded front, rectangular radiator at the very front, large flywheel on the left side, belt pulley on "
         "the right, tall exhaust stack, big rear wheels with curved mudguards, steering column rising to a "
         "large steering wheel, sprung seat at the rear, blue-grey paint with red wheels",
         {"paint": "#4f6170", "wheel": "#9a2b22", "tyre": "#232323", "metal": "#4c4e4b", "seat": "#2e2b28"},
         ["radiator grille bars", "big rear wheels"])
b = S.box

S.group("$steering_wheel", [0.0, 1.62, -0.55], [35, 0, 0])        # the face looks up at the driver
for s, x in (("l", 0.40), ("r", -0.40)):
    S.group(f"&headlight_{s}", [x, 1.30, 1.62])
    S.group(f"&taillight_{s}", [x * 2.0, 1.10, RA - 0.62])

# ================================================================ masses
b("engine_body", -0.34, 0.34, 0.62, 1.22, -0.10, 1.55)
S.slope_x("engine_shoulder_l", 0.20, 1.27, 0.35, 1.17, -0.10, 1.55, t=0.05, mirror=True)
b("engine_top", -0.21, 0.21, 1.22, 1.28, -0.10, 1.55)
b("cylinder_head", -0.28, 0.28, 0.58, 1.10, 1.55, 1.62)
b("radiator_shell", -0.40, 0.40, 0.50, 1.38, 1.62, 1.72)
b("radiator_core", -0.34, 0.34, 0.56, 1.32, 1.58, 1.62)
b("sump", -0.28, 0.28, 0.42, 0.62, 0.20, 1.50)
b("gearbox", -0.30, 0.30, 0.40, 0.92, -1.30, -0.10)
b("rear_axle_housing", -0.62, 0.62, RR - 0.08, RR + 0.08, RA - 0.08, RA + 0.08)
b("final_drive_l", 0.30, 0.46, RR - 0.18, RR + 0.18, RA - 0.18, RA + 0.18, mirror=True)
b("front_axle", -0.58, 0.58, RF - 0.05, RF + 0.07, FA - 0.06, FA + 0.06)
b("front_pivot", -0.10, 0.10, RF + 0.07, 0.62, FA - 0.10, FA + 0.10)
b("stub_axle_l", 0.58, 0.62, RF - 0.05, RF + 0.10, FA - 0.04, FA + 0.04, mirror=True)
b("platform", -0.58, 0.58, 0.78, 0.84, -1.42, -0.40)
b("platform_side_l", 0.56, 0.60, 0.70, 0.84, -1.42, -0.40, mirror=True)
b("step_l", 0.58, 0.76, 0.48, 0.52, -0.55, -0.35, mirror=True)
b("step_hanger_l", 0.58, 0.62, 0.52, 0.78, -0.50, -0.40, mirror=True)
# rear mudguards
yc = 2 * RR + 0.10
S.slope("guard_front_l", 0.58, 0.92, RA + 0.72, 0.84, RA + 0.32, yc, t=0.04, mirror=True)
b("guard_crown_l", 0.58, 0.92, yc - 0.02, yc + 0.02, RA - 0.32, RA + 0.32, mirror=True)
S.slope("guard_back_l", 0.58, 0.92, RA - 0.32, yc, RA - 0.70, RR + 0.10, t=0.04, mirror=True)
b("guard_inner_l", 0.56, 0.60, 0.84, yc, RA - 0.40, RA + 0.60, mirror=True)
b("guard_edge_l", 0.90, 0.93, yc - 0.06, yc + 0.02, RA - 0.30, RA + 0.30, mirror=True)
b("drawbar_frame", -0.40, 0.40, 0.48, 0.60, RA - 0.62, RA - 0.08)
b("drawbar", -0.06, 0.06, 0.50, 0.58, RA - 0.68, RA - 0.62)
b("front_weight", -0.30, 0.30, 0.40, 0.56, 1.62, 1.80)

# ================================================================ details
S.details()
S.ribs("grille_bar", -0.32, 0.32, 0.60, 1.30, 1.72, 1.735, 9, axis="x")
b("maker_plate", -0.16, 0.16, 1.32, 1.38, 1.72, 1.74)
b("radiator_cap", -0.04, 0.04, 1.38, 1.44, 1.64, 1.70)
S.cylinder("flywheel", [0.40, 0.88, 0.75], 0.34, 0.08, "x", 20, "body")
S.cylinder("flywheel_hub", [0.45, 0.88, 0.75], 0.08, 0.06, "x", 10, "body")
S.cylinder("belt_pulley", [-0.40, 0.88, 0.75], 0.18, 0.16, "x", 16, "body")
S.cylinder("glow_bulb", [0, 0.86, 1.68], 0.10, 0.10, "z", 10, "body")
S.cylinder("exhaust_stack", [-0.16, 1.62, 1.20], 0.05, 0.70, "y", 10, "body")
S.cylinder("exhaust_cap", [-0.16, 2.00, 1.20], 0.08, 0.06, "y", 10, "body")
S.cylinder("air_intake", [0.16, 1.45, 1.10], 0.06, 0.36, "y", 10, "body")
S.cylinder("air_filter", [0.16, 1.68, 1.10], 0.10, 0.12, "y", 10, "body")
b("fuel_tank", -0.22, 0.22, 1.28, 1.42, -0.05, 0.60)
b("fuel_cap", -0.04, 0.04, 1.42, 1.46, 0.20, 0.28)
b("lamp_bracket_l", 0.34, 0.42, 1.20, 1.26, 1.50, 1.58, mirror=True)
for s, x in (("l", 0.40), ("r", -0.40)):
    S.cylinder(f"headlight_{s}", [x, 1.30, 1.56], 0.07, 0.10, "z", 10, "body")
    S.cylinder(f"headlight_lens_{s}", [x, 1.30, 1.615], 0.06, 0.01, "z", 10, f"&headlight_{s}")
    b(f"taillight_{s}", (0.78 if x > 0 else -0.86), (0.86 if x > 0 else -0.78), 1.06, 1.14, RA - 0.68, RA - 0.62,
      parent=f"&taillight_{s}")
b("steering_column", -0.025, 0.025, 1.595, 1.645, -0.55, 0.09, rot=[35, 0, 0], origin=[0, 1.62, -0.55])
b("column_support", -0.05, 0.05, 0.84, 1.48, -0.40, -0.30)
S.cylinder("steering_rim", [0, 1.62, -0.55], 0.24, 0.03, "z", 16, "$steering_wheel", inner=0.215)
S.cylinder("steering_hub", [0, 1.62, -0.55], 0.05, 0.05, "z", 8, "$steering_wheel")
b("seat_spring", -0.03, 0.03, 0.84, 1.18, -1.40, -1.30)
b("seat_pan", -0.22, 0.22, 1.18, 1.24, -1.55, -1.20)
b("seat_back", -0.22, 0.22, 1.24, 1.44, -1.58, -1.52)
b("gear_lever", 0.20, 0.23, 0.84, 1.30, -0.80, -0.77)
b("brake_lever", -0.26, -0.23, 0.84, 1.20, -0.90, -0.87)
b("toolbox", -0.56, -0.30, 0.84, 1.00, -0.90, -0.50)
b("drawbar_pin", -0.02, 0.02, 0.58, 0.66, RA - 0.66, RA - 0.64)
S.ribs("platform_plate", -0.50, 0.50, 0.84, 0.85, -1.38, -0.44, 6, axis="x")

S.write([
    {"match": "lens", "material": "emissive", "color": "#e9e3c4"},
    {"match": "taillight_(l|r|left|right)$", "material": "glass", "color": "#7a1f1a"},
    {"match": "seat_pan|seat_back", "material": "metal", "color": "#2e2b28"},
    {"match": "steering_rim|steering_hub", "material": "plastic", "color": "#1d1b19"},
    {"match": "maker_plate", "material": "matte", "color": "#c9b46a"},
    {"match": "exhaust|glow_bulb|cylinder_head|drawbar|pin|lever|column|spring|axle|pivot|final_drive|gearbox|"
              "sump|radiator_core|grille|platform|step|bracket|flywheel_hub|cap|weight|hanger", "material": "metal",
     "color": "#3f4240"},
    {"match": "flywheel|belt_pulley", "material": "metal", "color": "#9a2b22"},
    {"match": ".*", "material": "metal", "color": "#4f6170"},
])
