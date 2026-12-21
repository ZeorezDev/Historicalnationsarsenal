"""Opel Blitz 3.6 family at 1:1 scale: cargo truck (3.6-36 S), ambulance box body (3.6-36 S chassis) and
3.6-47 bus with Ludewig W39-type body.

Usage: python -I gen_de_opel_blitz.py [cargo|ambulance|bus]

de.wikipedia "Opel Blitz 3,6": 3.6-36 S wheelbase 3.60 m, length 6.05 m, width 2.26 m, height 2.02 m without and
2.56 m with the canvas cover, track 1.54 m front / 1.62 m rear, 190-20 tyres. 3.6-47 bus: extra-long chassis
4,650 mm, length 7.45 m, width 2.04 m, 28-30 seats, Ludewig "Modell W39" standard body, 1939-1944.
The ambulance body has no published dimensions in the sources found; it uses the cargo truck's envelope.
MTS axes: +Z front, +Y up, +X vehicle left; origin on the ground midway between the axles.
The front end (bonnet, wings, cab front) is authored for a front axle at z = 1.80 and shifted with S.dz.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb import Spec

V = sys.argv[1] if len(sys.argv) > 1 else "cargo"
CFG = {
    "cargo": ("de_opel_blitz", 3.60, -3.36,
              "1937 Opel Blitz 3.6-36S German three-ton 4x2 cargo truck: long narrow bonnet with louvres, vertical-bar "
              "radiator grille, separate flowing front mudguards with headlights on them, closed steel cab with split "
              "flat windscreen, wooden drop-side cargo bed with canvas cover on bows, single rear wheels, dark grey"),
    "ambulance": ("de_opel_blitz_ambulance", 3.60, -3.36,
                  "Opel Blitz 3.6-36S ambulance: the Blitz bonnet, wings and cab with a tall closed box body behind "
                  "the cab, frosted side windows, two rear doors, roof ventilators, red-cross panels, dark grey"),
    "bus": ("de_opel_blitz_bus", 4.65, -4.205,
            "1939 Opel Blitz 3.6-47 bus with Ludewig W39-type body: the Blitz bonnet and wings in front of a long "
            "rounded-roof passenger body, window band of six side windows, front entrance door, roof luggage rail, "
            "rounded rear with small rear window, dark grey"),
}
ID, WB, REAR, SUBJECT = CFG[V]
FA, RA = WB / 2, -WB / 2
DZ = FA - 1.80                       # shift for the front end
S = Spec(ID, SUBJECT,
         {"paint": "#4a4f4c", "canvas": "#5f604f", "wood": "#6b5a43", "tyre": "#232323", "metal": "#686a66",
          "glass": "#a9bcc4", "seat": "#3b3631", "lens": "#e9e3c4", "cross": "#a52a22", "white": "#d9d5c7"},
         ["vertical radiator bars", "bonnet side louvres"] + {
             "cargo": ["cargo bed planks", "canvas cover bows"], "ambulance": ["red cross panels", "roof vents"],
             "bus": ["window band", "roof luggage rail"]}[V])
b = S.box
CAB = V != "bus"                     # truck cab; the bus body starts at the windscreen

# ================================================================ groups
S.dz = DZ
S.group("$door_l", [0.99, 1.30, 0.98])
S.group("$door_r", [-0.99, 1.30, 0.98])
S.group("$steering_wheel", [0.42, 1.62, 0.70], [40, 0, 0])
for s, x in (("l", 0.78), ("r", -0.78)):
    S.group(f"&headlight_{s}", [x, 1.20, 2.30])
S.dz = 0
for s, x in (("l", 0.98), ("r", -0.98)):
    S.group(f"&taillight_{s}", [x, 0.92, REAR + 0.12])
if V == "cargo":
    S.group("tarp", [0, 2.0, -1.85])
if V == "ambulance":
    S.group("$door_rear_left", [0.98, 1.70, REAR])
    S.group("$door_rear_right", [-0.98, 1.70, REAR])

# ================================================================ pass 1: main masses
# ---- chassis (absolute z)
b("frame_rail_l", 0.38, 0.48, 0.58, 0.76, REAR + 0.16, FA + 0.65, mirror=True)
b("crossmember_rear", -0.38, 0.38, 0.60, 0.74, REAR + 0.21, REAR + 0.31)
b("crossmember_mid", -0.38, 0.38, 0.60, 0.72, (FA + RA) / 2 - 0.05, (FA + RA) / 2 + 0.05)
b("axle_rear", -0.72, 0.72, 0.38, 0.52, RA - 0.08, RA + 0.08)
b("diff_rear", -0.16, 0.16, 0.32, 0.56, RA - 0.18, RA + 0.18)
b("prop_shaft", -0.04, 0.04, 0.52, 0.64, RA, FA - 0.70)
b("spring_rear_l", 0.40, 0.48, 0.48, 0.60, RA - 0.70, RA + 0.70, mirror=True)
b("rear_crossbar", -1.00, 1.00, 0.70, 0.82, REAR + 0.06, REAR + 0.16)

# ---- front end (authored for FA = 1.80)
S.dz = DZ
b("crossmember_front", -0.38, 0.38, 0.58, 0.74, 2.30, 2.40)
b("engine_block", -0.30, 0.30, 0.62, 1.20, 1.00, 2.34)
b("bonnet_top", -0.30, 0.30, 1.42, 1.48, 1.00, 2.44)
S.slope_x("bonnet_shoulder_l", 0.30, 1.47, 0.44, 1.38, 1.00, 2.44, t=0.04, mirror=True)
b("bonnet_side_l", 0.42, 0.46, 0.96, 1.38, 0.98, 2.44, mirror=True)
b("inner_apron_l", 0.42, 0.46, 0.60, 0.97, 0.98, 2.40, mirror=True)       # engine bay side under the bonnet
b("radiator_shell", -0.44, 0.44, 0.78, 1.46, 2.44, 2.54)
b("radiator_core", -0.36, 0.36, 0.86, 1.38, 2.40, 2.44)
b("scuttle", -0.62, 0.62, 1.20, 1.50, 0.92, 1.02)
S.slope("fender_front_l", 0.46, 0.98, 2.70, 0.92, 2.36, 1.20, mirror=True)
b("fender_crown_l", 0.46, 0.98, 1.18, 1.22, 1.70, 2.36, mirror=True)
S.slope("fender_back_l", 0.46, 0.98, 1.70, 1.20, 1.18, 0.86, mirror=True)
S.slope("fender_tail_l", 0.62, 0.98, 1.18, 0.86, 0.98, 0.70, mirror=True)
b("fender_apron_l", 0.44, 0.48, 0.80, 1.20, 1.18, 2.36, mirror=True)
b("cab_front_lower", -1.00, 1.00, 0.92, 1.50, 0.92, 0.98)
b("ws_post_l", 0.94, 1.00, 1.50, 1.96, 0.92, 0.98, mirror=True)
b("ws_post_centre", -0.03, 0.03, 1.50, 1.96, 0.92, 0.98)
b("ws_header", -1.00, 1.00, 1.90, 1.96, 0.92, 0.98)
b("bumper_front", -1.00, 1.00, 0.62, 0.76, 2.62, 2.72)
b("bumper_iron_l", 0.36, 0.44, 0.60, 0.80, 2.40, 2.62, mirror=True)
b("axle_front", -0.70, 0.70, 0.40, 0.50, 1.74, 1.86)
b("spring_front_l", 0.40, 0.48, 0.50, 0.60, 1.25, 2.35, mirror=True)
b("door_lower_l", 0.96, 1.00, 0.92, 1.42, 0.08, 0.96, parent="$door_l")
b("door_lower_r", -1.00, -0.96, 0.92, 1.42, 0.08, 0.96, parent="$door_r")
b("door_frame_rear_l", 0.96, 1.00, 1.42, 1.90, 0.08, 0.14, parent="$door_l")
b("door_frame_rear_r", -1.00, -0.96, 1.42, 1.90, 0.08, 0.14, parent="$door_r")
b("door_frame_top_l", 0.96, 1.00, 1.86, 1.92, 0.08, 0.96, parent="$door_l")
b("door_frame_top_r", -1.00, -0.96, 1.86, 1.92, 0.08, 0.96, parent="$door_r")
if CAB:
    b("running_board_l", 0.62, 1.02, 0.66, 0.70, -0.32, 1.00, mirror=True)
    b("cab_floor", -1.00, 1.00, 0.72, 0.92, -0.32, 0.98)
    b("cab_side_rear_l", 0.96, 1.00, 0.92, 1.96, -0.32, 0.08, mirror=True)
    b("cab_rear_wall", -1.00, 1.00, 0.92, 1.96, -0.40, -0.30)
    b("roof", -1.02, 1.02, 1.96, 2.02, -0.40, 1.00)
    S.slope("roof_visor", -1.02, 1.02, 1.00, 1.98, 1.10, 1.94, t=0.03)
    b("visor_valance_l", 0.98, 1.02, 1.90, 1.98, 0.96, 1.10, mirror=True)
    b("fuel_tank", 0.50, 0.96, 0.72, 0.92, -0.25, 0.70)
    b("battery_box", -0.96, -0.50, 0.72, 0.92, 0.10, 0.70)
S.dz = 0

# ---- rear bodies (absolute z)
if V == "cargo":
    b("bed_floor", -1.13, 1.13, 1.10, 1.18, -3.30, -0.42)
    b("bed_bearer_l", 0.30, 0.50, 0.70, 1.12, -3.25, -0.45, mirror=True)
    b("bed_side_l", 1.09, 1.13, 1.18, 1.66, -3.30, -0.42, mirror=True)
    b("bed_headboard", -1.13, 1.13, 1.18, 1.90, -0.46, -0.40)
    b("bed_tailgate", -1.13, 1.13, 1.18, 1.66, -3.34, -3.30)
    b("mudguard_rear_l", 0.60, 1.10, 1.06, 1.12, -2.30, -1.30, mirror=True)
    b("mudguard_rear_side_l", 0.60, 0.64, 0.80, 1.10, -2.30, -1.30, mirror=True)
    b("tarp_roof", -1.10, 1.10, 2.50, 2.56, -3.32, -0.42, parent="tarp")
    S.slope_x("tarp_shoulder_l", 0.92, 2.55, 1.13, 2.36, -3.32, -0.42, t=0.04, parent="tarp", mirror=True)
    b("tarp_side_l", 1.11, 1.15, 1.62, 2.38, -3.32, -0.42, parent="tarp", mirror=True)
    b("tarp_back", -1.13, 1.13, 1.66, 2.50, -3.36, -3.32, parent="tarp")
    b("tarp_front", -1.13, 1.13, 1.90, 2.50, -0.44, -0.40, parent="tarp")
elif V == "ambulance":
    # closed box body ("Koffer"), 2.20 m wide, roof at 2.60 m
    b("box_floor", -1.10, 1.10, 1.06, 1.16, -3.30, -0.42)
    b("bed_bearer_l", 0.30, 0.50, 0.70, 1.10, -3.25, -0.45, mirror=True)
    b("box_side_l", 1.06, 1.10, 1.16, 2.52, -3.33, -0.42, mirror=True)
    b("box_front", -1.10, 1.10, 1.16, 2.52, -0.46, -0.40)
    b("box_roof", -1.12, 1.12, 2.52, 2.58, -3.34, -0.38)
    S.slope_x("box_roof_edge_l", 0.98, 2.62, 1.12, 2.54, -3.34, -0.38, t=0.04, mirror=True)
    b("box_rear_frame_top", -1.10, 1.10, 2.36, 2.52, -3.34, -3.30)
    b("box_rear_sill", -1.10, 1.10, 1.06, 1.20, -3.34, -3.30)
    b("door_rear_leaf_l", 0.0, 0.98, 1.20, 2.36, -3.36, -3.32, parent="$door_rear_left")
    b("door_rear_leaf_r", -0.98, 0.0, 1.20, 2.36, -3.36, -3.32, parent="$door_rear_right")
    b("mudguard_rear_l", 0.60, 1.10, 1.02, 1.08, -2.30, -1.30, mirror=True)
    b("mudguard_rear_side_l", 0.60, 0.64, 0.80, 1.06, -2.30, -1.30, mirror=True)
    b("box_step", -0.60, 0.60, 0.66, 0.70, -3.62, -3.30)
else:   # bus body from the windscreen to the rear, 2.04 m wide, roof at about 2.60 m
    zf = 0.92 + DZ                       # windscreen plane
    b("bus_floor", -1.02, 1.02, 0.92, 1.00, REAR + 0.10, zf)
    b("bus_skirt_rear_l", 0.98, 1.02, 0.66, 1.50, REAR + 0.15, RA - 0.52, mirror=True)
    b("bus_skirt_mid_l", 0.98, 1.02, 0.66, 1.50, RA + 0.52, zf - 0.84, mirror=True)
    b("bus_arch_top_l", 0.98, 1.02, 1.08, 1.50, RA - 0.52, RA + 0.52, mirror=True)
    b("bus_door_sill_l", 0.96, 1.02, 0.54, 0.92, zf - 0.88, zf, mirror=True)       # below the cab doors
    b("bus_door_lintel_l", 0.96, 1.02, 1.92, 2.08, zf - 0.88, zf, mirror=True)     # above the cab doors
    b("bus_belt_l", 0.98, 1.02, 1.50, 1.58, REAR + 0.15, zf - 0.84, mirror=True)
    # solid panel between the first window pillar and the entrance door
    b("bus_panel_front_l", 0.98, 1.02, 1.58, 2.06, zf - 1.06, zf - 0.84, mirror=True)
    b("bus_cant_l", 0.98, 1.02, 2.06, 2.16, REAR + 0.15, zf, mirror=True)
    b("bus_roof", -0.90, 0.90, 2.56, 2.62, REAR + 0.20, zf)
    S.slope_x("bus_roof_edge_l", 0.88, 2.60, 1.03, 2.14, REAR + 0.20, zf, t=0.05, mirror=True)
    b("bus_front_cap", -1.02, 1.02, 1.96, 2.58, zf - 0.04, zf + 0.02)
    b("bus_rear_wall", -1.00, 1.00, 0.80, 2.20, REAR + 0.10, REAR + 0.16)
    S.slope("bus_rear_roof", -0.95, 0.95, REAR + 0.13, 2.18, REAR + 0.40, 2.60, t=0.05)
    b("bus_rear_corner_l", 0.94, 1.02, 0.80, 2.22, REAR + 0.10, REAR + 0.30, mirror=True)
    for i in range(6):                     # window pillars
        z = zf - 1.10 - i * 0.75
        b(f"bus_pillar_l_{i}", 0.98, 1.02, 1.58, 2.06, z - 0.05, z + 0.05)
        b(f"bus_pillar_r_{i}", -1.02, -0.98, 1.58, 2.06, z - 0.05, z + 0.05)
    b("mudguard_rear_l", 0.60, 1.00, 1.02, 1.08, RA - 0.50, RA + 0.50, mirror=True)
    b("wheel_house_l", 0.60, 0.64, 0.66, 1.04, RA - 0.52, RA + 0.52, mirror=True)   # inner wheel arch
    b("bus_luggage_rail_l", 0.70, 0.74, 2.62, 2.70, REAR + 0.60, zf - 0.30, mirror=True)

# ================================================================ details
S.details()
S.dz = DZ
S.ribs("grille_bar", -0.34, 0.34, 0.88, 1.36, 2.53, 2.56, 9, axis="x")
b("grille_badge", -0.05, 0.05, 1.30, 1.40, 2.54, 2.57)
S.ribs("louvre", 0.455, 0.47, 1.05, 1.30, 1.50, 2.30, 6, axis="z", mirror=True)
b("bonnet_hinge", -0.02, 0.02, 1.47, 1.50, 1.00, 2.44)
b("bonnet_catch_l", 0.45, 0.48, 1.10, 1.16, 1.80, 1.86, mirror=True)
b("radiator_cap", -0.04, 0.04, 1.46, 1.52, 2.46, 2.52)
b("crank_handle", -0.02, 0.02, 0.84, 0.88, 2.54, 2.66)
b("tow_hook_front_l", 0.30, 0.36, 0.66, 0.74, 2.72, 2.80, mirror=True)
b("headlight_bracket_l", 0.74, 0.82, 1.20, 1.30, 2.24, 2.30, mirror=True)
b("notek_lamp", 0.62, 0.70, 1.22, 1.30, 2.38, 2.46)
b("sidelight_l", 0.90, 0.96, 1.22, 1.28, 2.10, 2.16, mirror=True)
b("horn", -0.30, -0.22, 1.10, 1.18, 2.40, 2.50)
b("fender_bead_l", 0.97, 0.99, 1.18, 1.22, 1.70, 2.36, mirror=True)
b("plate_front", -0.26, 0.26, 0.64, 0.74, 2.72, 2.74)
b("windscreen_glass_l", 0.03, 0.94, 1.52, 1.88, 0.94, 0.95)
b("windscreen_glass_r", -0.94, -0.03, 1.52, 1.88, 0.94, 0.95)
b("door_glass_l", 0.97, 0.98, 1.42, 1.86, 0.14, 0.94, parent="$door_l")
b("door_glass_r", -0.98, -0.97, 1.42, 1.86, 0.14, 0.94, parent="$door_r")
b("door_handle_l", 1.00, 1.02, 1.30, 1.34, 0.16, 0.30, parent="$door_l")
b("door_handle_r", -1.02, -1.00, 1.30, 1.34, 0.16, 0.30, parent="$door_r")
b("door_hinge_l", 1.00, 1.02, 1.10, 1.20, 0.90, 0.96, mirror=True)
b("door_hinge_top_l", 1.00, 1.02, 1.62, 1.72, 0.90, 0.96, mirror=True)
b("mirror_arm_l", 1.00, 1.22, 1.70, 1.72, 0.94, 0.96, mirror=True)
b("mirror_glass_l", 1.20, 1.24, 1.62, 1.80, 0.92, 0.98, mirror=True)
b("wiper_l", 0.30, 0.60, 1.88, 1.90, 0.95, 0.96, mirror=True)
b("step_l", 0.92, 1.02, 0.50, 0.54, 0.20, 0.60, mirror=True)
b("step_hanger_l", 0.96, 0.98, 0.54, 0.66, 0.24, 0.56, mirror=True)
b("dash", -0.94, 0.94, 1.40, 1.50, 0.80, 0.92)
b("instrument_panel", 0.20, 0.60, 1.42, 1.48, 0.79, 0.80)
b("steering_column", 0.40, 0.44, 1.10, 1.60, 0.70, 0.88, rot=[-40, 0, 0], origin=[0.42, 1.35, 0.80])
b("gear_lever", 0.10, 0.13, 0.92, 1.36, 0.50, 0.53)
b("handbrake", 0.62, 0.65, 0.92, 1.25, 0.40, 0.43)
b("pedal_l", 0.30, 0.56, 0.92, 1.05, 0.78, 0.82)
b("engine_tunnel", -0.30, 0.30, 0.92, 1.12, 0.40, 0.92)
b("bench_seat", -0.90, 0.90, 1.08, 1.22, -0.25, 0.30)
b("bench_base", -0.80, 0.80, 0.90, 1.10, -0.20, 0.25)
b("bench_back", -0.90, 0.90, 1.22, 1.72, -0.30, -0.18)
if CAB:
    b("rear_window", -0.30, 0.30, 1.50, 1.80, -0.41, -0.40)
    b("fuel_filler", 0.92, 0.98, 0.92, 0.98, 0.50, 0.58)
    b("cab_drip_l", 1.00, 1.03, 1.94, 1.96, -0.38, 1.00, mirror=True)
    b("roof_vent", -0.20, 0.20, 2.02, 2.04, 0.40, 0.70)
S.cylinder("steering_rim", [0.42, 1.62, 0.70], 0.22, 0.03, "z", 16, "$steering_wheel", inner=0.195)
S.cylinder("steering_hub", [0.42, 1.62, 0.70], 0.05, 0.05, "z", 8, "$steering_wheel")
for s, x in (("l", 0.78), ("r", -0.78)):
    S.cylinder(f"headlight_{s}", [x, 1.38, 2.30], 0.12, 0.18, "z", 12, "body")
    S.cylinder(f"headlight_lens_{s}", [x, 1.38, 2.395], 0.10, 0.01, "z", 12, f"&headlight_{s}")
S.dz = 0

# ---- rear details (absolute z)
TZ = REAR + (0.05 if V == "bus" else 0.10)
b("taillight_l", 0.94, 1.02, 0.88, 0.96, TZ, TZ + 0.05, parent="&taillight_l")
b("taillight_r", -1.02, -0.94, 0.88, 0.96, TZ, TZ + 0.05, parent="&taillight_r")
if V != "bus":
    b("taillight_bracket_l", 0.94, 1.00, 0.82, 0.88, REAR + 0.12, REAR + 0.16, mirror=True)
b("plate_rear", -0.26, 0.26, 0.78, 0.92, REAR + 0.03, REAR + 0.07)
b("hitch", -0.06, 0.06, 0.66, 0.78, REAR - 0.06, REAR + 0.06)
b("exhaust_pipe", -0.60, -0.54, 0.52, 0.58, REAR + 0.56, FA - 0.90)
b("brake_drum_rear_l", 0.62, 0.70, 0.30, 0.62, RA - 0.16, RA + 0.16, mirror=True)
b("spring_shackle_l", 0.40, 0.48, 0.58, 0.68, RA + 0.68, RA + 0.74, mirror=True)
S.cylinder("exhaust_tip", [-0.57, 0.55, REAR + 0.52], 0.04, 0.10, "z", 8, "body")

if V == "cargo":
    b("toolbox", -1.02, -0.62, 0.78, 1.12, -1.10, -0.50)
    b("jerrycan_holder", 0.62, 0.70, 0.76, 1.12, -1.10, -0.88)
    b("jerrycan", 0.70, 1.02, 0.78, 1.10, -1.08, -0.92)
    S.ribs("bed_plank", 1.13, 1.14, 1.18, 1.66, -3.28, -0.44, 4, axis="y", mirror=True)
    for i, z in enumerate((-0.80, -1.60, -2.40, -3.10)):
        b(f"bed_stake_l_{i}", 1.13, 1.16, 1.12, 1.68, z - 0.04, z + 0.04)
        b(f"bed_stake_r_{i}", -1.16, -1.13, 1.12, 1.68, z - 0.04, z + 0.04)
    S.ribs("tailgate_plank", -1.12, 1.12, 1.18, 1.66, -3.35, -3.34, 4, axis="y")
    b("tailgate_hinge_l", 0.80, 0.90, 1.14, 1.20, -3.36, -3.32, mirror=True)
    b("tailgate_chain_l", 1.06, 1.08, 1.30, 1.66, -3.34, -3.30, mirror=True)
    b("bench_side_l", 0.80, 1.08, 1.40, 1.46, -3.20, -0.60, mirror=True)
    b("bench_leg_l", 0.84, 0.88, 1.18, 1.40, -2.00, -1.96, mirror=True)
    for i, z in enumerate((-0.95, -1.85, -2.75)):
        b(f"tarp_bow_{i}", -1.12, 1.12, 2.56, 2.58, z - 0.03, z + 0.03, parent="tarp")
        b(f"tarp_strap_l_{i}", 1.15, 1.16, 1.66, 2.36, z - 0.02, z + 0.02, parent="tarp")
        b(f"tarp_strap_r_{i}", -1.16, -1.15, 1.66, 2.36, z - 0.02, z + 0.02, parent="tarp")
    b("tarp_rear_flap", -0.60, 0.60, 1.70, 2.46, -3.37, -3.36, parent="tarp")
    S.cylinder("spare_tyre", [0, 0.80, -2.75], 0.45, 0.20, "y", 16, "body", inner=0.28)
    S.cylinder("spare_rim", [0, 0.80, -2.75], 0.28, 0.14, "y", 12, "body")
elif V == "ambulance":
    for i, z in enumerate((-1.10, -2.30)):
        b(f"box_window_l_{i}", 1.10, 1.11, 1.80, 2.20, z - 0.40, z + 0.40)
        b(f"box_window_r_{i}", -1.11, -1.10, 1.80, 2.20, z - 0.40, z + 0.40)
    b("cross_panel_l", 1.10, 1.115, 1.30, 1.70, -1.90, -1.50)
    b("cross_bar_v_l", 1.115, 1.125, 1.34, 1.66, -1.74, -1.66)
    b("cross_bar_h_l", 1.115, 1.125, 1.46, 1.54, -1.86, -1.54)
    b("cross_panel_r", -1.115, -1.10, 1.30, 1.70, -1.90, -1.50)
    b("cross_bar_v_r", -1.125, -1.115, 1.34, 1.66, -1.74, -1.66)
    b("cross_bar_h_r", -1.125, -1.115, 1.46, 1.54, -1.86, -1.54)
    b("cross_panel_roof", -0.30, 0.30, 2.58, 2.59, -2.10, -1.50)
    b("cross_bar_roof_a", -0.05, 0.05, 2.59, 2.60, -2.04, -1.56)
    b("cross_bar_roof_b", -0.22, 0.22, 2.59, 2.60, -1.85, -1.75)
    b("door_rear_window_l", 0.20, 0.80, 1.85, 2.20, -3.37, -3.36, parent="$door_rear_left")
    b("door_rear_window_r", -0.80, -0.20, 1.85, 2.20, -3.37, -3.36, parent="$door_rear_right")
    b("door_rear_handle", 0.06, 0.10, 1.60, 1.76, -3.39, -3.36, parent="$door_rear_left")
    b("door_rear_hinge_l", 1.00, 1.10, 1.40, 1.56, -3.38, -3.28, mirror=True)
    b("box_vent_l", 0.40, 0.70, 2.58, 2.68, -1.00, -0.70, mirror=True)
    b("box_rib_l", 1.10, 1.12, 1.16, 2.52, -0.80, -0.76, mirror=True)
    b("box_rib_rear_l", 1.10, 1.12, 1.16, 2.52, -2.86, -2.82, mirror=True)
    b("stretcher_rack_l", 0.40, 1.08, 1.50, 1.54, -3.20, -0.60, mirror=True)
    b("stretcher_l", 0.45, 1.00, 1.54, 1.60, -3.10, -1.10, mirror=True)
    b("attendant_seat", -0.30, 0.30, 1.16, 1.50, -0.80, -0.50)
else:
    zf = 0.92 + DZ
    for i in range(6):
        z = zf - 1.10 - i * 0.75
        b(f"bus_window_l_{i}", 0.99, 1.00, 1.58, 2.06, z - 0.70, z - 0.05)
        b(f"bus_window_r_{i}", -1.00, -0.99, 1.58, 2.06, z - 0.70, z - 0.05)
    b("bus_front_glass_l", 0.10, 0.94, 1.98, 2.50, zf + 0.02, zf + 0.03)
    b("bus_front_glass_r", -0.94, -0.10, 1.98, 2.50, zf + 0.02, zf + 0.03)
    b("bus_rear_window", -0.45, 0.45, 1.70, 2.05, REAR + 0.09, REAR + 0.10)
    b("bus_destination_board", -0.50, 0.50, 2.18, 2.30, zf + 0.02, zf + 0.04)
    b("bus_rub_strip_l", 1.02, 1.04, 1.00, 1.04, REAR + 0.20, zf - 0.86, mirror=True)
    b("bus_ladder_l", 0.86, 0.90, 0.90, 2.60, REAR + 0.06, REAR + 0.10, mirror=True)
    for i in range(5):
        z = zf - 1.40 - i * 0.80
        b(f"bus_seat_leg_l_{i}", 0.50, 0.60, 1.00, 1.20, z - 0.05, z + 0.05)
        b(f"bus_seat_leg_r_{i}", -0.60, -0.50, 1.00, 1.20, z - 0.05, z + 0.05)
        b(f"bus_seat_l_{i}", 0.20, 0.92, 1.20, 1.32, z - 0.25, z + 0.25)
        b(f"bus_seat_back_l_{i}", 0.20, 0.92, 1.32, 1.80, z - 0.30, z - 0.24)
        b(f"bus_seat_r_{i}", -0.92, -0.20, 1.20, 1.32, z - 0.25, z + 0.25)
        b(f"bus_seat_back_r_{i}", -0.92, -0.20, 1.32, 1.80, z - 0.30, z - 0.24)
    b("bus_rear_bench", -0.92, 0.92, 1.00, 1.32, REAR + 0.20, REAR + 0.70)
    b("bus_luggage_rail_cross", -0.74, 0.74, 2.66, 2.70, REAR + 0.58, REAR + 0.62)
    S.cylinder("spare_tyre", [0, 2.70, REAR + 1.30], 0.42, 0.18, "y", 16, "body", inner=0.26)

T = "#232323"
S.write([
    {"match": "window|glass", "material": "glass", "color": "#a9bcc4" if V != "ambulance" else "#b8c2c0"},
    {"match": "lens", "material": "emissive", "color": "#e9e3c4"},
    {"match": "taillight", "material": "glass", "color": "#7a1f1a"},
    {"match": "cross_bar", "material": "matte", "color": "#a52a22"},
    {"match": "cross_panel|destination", "material": "matte", "color": "#d9d5c7"},
    {"match": "tyre", "material": "rubber", "color": T},
    {"match": "tarp|stretcher_", "material": "cloth", "color": "#5f604f"},
    {"match": "bed_|tailgate_plank|bench_side|bench_leg", "material": "wood", "color": "#6b5a43"},
    {"match": "bench_seat|bench_back|bus_seat|bus_rear_bench|attendant", "material": "leather", "color": "#3b3631"},
    {"match": "steering_rim|steering_hub|gear_lever|handbrake", "material": "plastic", "color": "#1d1b19"},
    {"match": "plate_", "material": "matte", "color": "#d9d5c7"},
    {"match": "instrument", "material": "matte", "color": "#1a1a1a"},
    {"match": "frame_rail|crossmember|axle|diff|prop_shaft|spring|engine|exhaust|drum|hitch|hinge|handle|catch|cap|"
              "crank|tow_hook|bracket|wiper|mirror_arm|step|bumper|grille_bar|radiator_core|horn|chain|jerrycan_holder|"
              "spare_rim|filler|steering_column|pedal|shackle|battery|rail|ladder|rack|vent|rub_strip", "material": "metal",
     "color": "#5a5c58"},
    {"match": "jerrycan", "material": "metal", "color": "#4a4f4c"},
    {"match": "floor|tunnel", "material": "metal", "color": "#3f4341"},
    {"match": ".*", "material": "metal", "color": "#4a4f4c",
     "pattern": [{"type": "speckle", "color": "#424744", "density": 0.05}]},
])
