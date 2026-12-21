"""Writes vehicles/specs/de_vw_type82.json: VW Type 82 (Kfz. 1) Kuebelwagen body at 1:1 scale.

Reference dimensions (see HISTORICAL_REFERENCES.md, section "German ground vehicles"):
length 3.74 m, width 1.60 m, height 1.65 m with the top up, wheelbase 2.40 m, track 1.356 m front,
ground clearance about 0.28 m, 5.25-16 tyres (about 0.69 m diameter). Production from 1940.
MTS axes: +Z front, +Y up, +X = left side. Origin on the ground, midway between the axles.
"""
import json, math, pathlib

OUT = pathlib.Path(__file__).with_name("de_vw_type82.json")
P = []          # cubes in build order; split into passes of <= 60 below
G = []          # groups


def box(name, x0, x1, y0, y1, z0, z1, parent="body", rot=None, origin=None, mirror=False):
    c = {"name": name, "from": [x0, y0, z0], "to": [x1, y1, z1], "parent": parent}
    if rot:
        c["rotation"] = rot
        if origin:
            c["origin"] = origin
    P.append(c)
    if mirror:
        m = dict(c, name=name[:-2] + "_r", **{"from": [-x1, y0, z0], "to": [-x0, y1, z1]})
        if parent.endswith("_fl") or parent.endswith("_rl"):
            m["parent"] = parent[:-1] + "r"
        if origin:
            m["origin"] = [-origin[0], origin[1], origin[2]]
        P.append(m)


def slope(name, x0, x1, za, ya, zb, yb, t=0.04, parent="body"):
    """Flat panel from (za, ya) to (zb, yb) in the side view, thickness t, as one rotated cube."""
    L = math.hypot(zb - za, yb - ya)
    ang = math.degrees(math.atan2(ya - yb, zb - za))  # +X rotation turns +Z downwards
    cz, cy = (za + zb) / 2, (ya + yb) / 2
    box(name, x0, x1, cy - t / 2, cy + t / 2, cz - L / 2, cz + L / 2, parent, [round(ang, 2), 0, 0], [0, cy, cz])


G += [{"name": "body", "origin": [0, 0, 0]}]
for d, z in (("fl", 0.62), ("rl", 0.02)):
    G.append({"name": f"$door_{d}", "origin": [0.74, 0.70, z]})
    G.append({"name": f"$door_{d[0]}r", "origin": [-0.74, 0.70, z]})
G += [{"name": "windscreen", "origin": [0, 0.98, 0.62], "rotation": [-8, 0, 0]},
      {"name": "top", "origin": [0, 1.4, -0.2]},
      {"name": "spare_wheel", "origin": [0, 0.84, 1.50], "rotation": [39, 0, 0]},
      {"name": "$steering_wheel", "origin": [0.33, 1.00, 0.40], "rotation": [-32, 0, 0]},
      {"name": "&headlight_l", "origin": [0.68, 0.81, 1.535]}, {"name": "&headlight_r", "origin": [-0.68, 0.81, 1.535]},
      {"name": "&taillight_l", "origin": [0.57, 0.75, -1.86]}, {"name": "&taillight_r", "origin": [-0.57, 0.75, -1.86]}]

# ---- pass 1: main masses -------------------------------------------------------------
box("floor_pan", -0.62, 0.62, 0.30, 0.38, -1.60, 1.60)
box("tunnel", -0.10, 0.10, 0.38, 0.50, -0.90, 0.80)
box("sill_l", 0.66, 0.76, 0.34, 0.42, -0.80, 0.80, mirror=True)
box("cowl_side_l", 0.72, 0.76, 0.42, 0.96, 0.62, 0.86, mirror=True)
box("tub_post_l", 0.72, 0.76, 0.42, 0.98, 0.02, 0.05, mirror=True)
box("tub_side_l", 0.72, 0.76, 0.42, 0.98, -0.94, -0.60, mirror=True)
box("front_quarter_l", 0.70, 0.76, 0.72, 0.96, 0.86, 1.56, mirror=True)
box("rear_quarter_l", 0.70, 0.76, 0.74, 0.98, -1.56, -0.94, mirror=True)
box("rear_corner_l", 0.70, 0.76, 0.42, 0.90, -1.84, -1.56, mirror=True)
box("cowl", -0.72, 0.72, 0.92, 0.98, 0.56, 0.74)
box("front_deck", -0.70, 0.70, 0.93, 0.97, 0.74, 1.24)
slope("nose", -0.66, 0.66, 1.24, 0.95, 1.86, 0.50)
box("front_valance", -0.66, 0.66, 0.40, 0.52, 1.80, 1.86)
slope("rear_deck", -0.70, 0.70, -0.94, 0.98, -1.84, 0.70)
box("rear_panel", -0.70, 0.70, 0.40, 0.72, -1.88, -1.84)
box("firewall", -0.70, 0.70, 0.40, 0.96, -0.98, -0.94)
box("front_fender_l", 0.60, 0.80, 0.70, 0.73, 0.78, 1.62, mirror=True)
box("rear_fender_l", 0.60, 0.80, 0.72, 0.75, -1.62, -0.78, mirror=True)
box("front_well_l", 0.56, 0.60, 0.40, 0.72, 0.80, 1.60, mirror=True)
box("rear_well_l", 0.56, 0.60, 0.40, 0.74, -1.60, -0.80, mirror=True)
# doors (front-hinged), in their own animated groups
for d, (z0, z1) in (("fl", (0.05, 0.62)), ("rl", (-0.60, 0.02))):
    box(f"door_panel_{d}", 0.72, 0.76, 0.42, 0.96, z0, z1, parent=f"$door_{d}")
    box(f"door_panel_{d[0]}r", -0.76, -0.72, 0.42, 0.96, z0, z1, parent=f"$door_{d[0]}r")
box("top_canvas", -0.74, 0.74, 1.57, 1.63, -0.97, 0.58, parent="top")
box("top_rear", -0.74, 0.74, 1.02, 1.57, -0.99, -0.95, parent="top")
box("top_side_l", 0.72, 0.74, 1.30, 1.57, -0.95, -0.34, parent="top", mirror=True)
box("top_front", -0.74, 0.74, 1.47, 1.57, 0.55, 0.59, parent="top")

# ---- pass 2: second layer (frames, seats, bumpers, ribs) ------------------------------
box("ws_frame_bottom", -0.72, 0.72, 0.98, 1.02, 0.60, 0.64, parent="windscreen")
box("ws_frame_top", -0.72, 0.72, 1.44, 1.48, 0.60, 0.64, parent="windscreen")
box("ws_post_l", 0.68, 0.72, 1.02, 1.44, 0.60, 0.64, parent="windscreen", mirror=True)
box("ws_glass", -0.68, 0.68, 1.02, 1.44, 0.61, 0.63, parent="windscreen")
box("ws_divider", -0.01, 0.01, 1.02, 1.44, 0.605, 0.635, parent="windscreen")
for i, z in enumerate((-0.62, -0.12, 0.33)):
    box(f"top_bow_{i}", -0.73, 0.73, 1.54, 1.57, z - 0.02, z + 0.02, parent="top")
box("top_post_l", 0.70, 0.72, 0.98, 1.57, -0.97, -0.94, parent="top", mirror=True)
box("seat_base_l", 0.12, 0.56, 0.48, 0.58, -0.05, 0.40, mirror=True)
box("seat_back_l", 0.12, 0.56, 0.58, 1.06, -0.12, -0.05, rot=[-10, 0, 0], origin=[0.34, 0.58, -0.08], mirror=True)
box("bench_base", -0.62, 0.62, 0.48, 0.58, -0.86, -0.46)
box("bench_back", -0.62, 0.62, 0.58, 1.02, -0.92, -0.86, rot=[-8, 0, 0], origin=[0, 0.58, -0.89])
box("dash", -0.70, 0.70, 0.80, 0.94, 0.54, 0.60)
box("steering_column", 0.31, 0.35, 0.80, 1.00, 0.42, 0.62, rot=[-32, 0, 0], origin=[0.33, 0.90, 0.52])
box("front_bumper", -0.80, 0.80, 0.38, 0.45, 1.88, 1.94)
box("front_bumper_bracket_l", 0.40, 0.46, 0.38, 0.45, 1.80, 1.88, mirror=True)
box("rear_bumper", -0.78, 0.78, 0.40, 0.47, -1.94, -1.88)
for i, y in enumerate((0.60, 0.80)):
    box(f"tub_rib_{i}_l", 0.76, 0.775, y, y + 0.03, -0.94, -0.60, mirror=True)
    box(f"cowl_rib_{i}_l", 0.76, 0.775, y, y + 0.03, 0.62, 0.86, mirror=True)
    for d, (z0, z1) in (("fl", (0.07, 0.60)), ("rl", (-0.58, 0.00))):
        box(f"door_rib_{i}_{d}", 0.76, 0.775, y, y + 0.03, z0, z1, parent=f"$door_{d}")
        box(f"door_rib_{i}_{d[0]}r", -0.775, -0.76, y, y + 0.03, z0, z1, parent=f"$door_{d[0]}r")
box("fender_lip_front_l", 0.78, 0.80, 0.64, 0.70, 0.80, 1.60, mirror=True)
box("fender_lip_rear_l", 0.78, 0.80, 0.66, 0.72, -1.60, -0.80, mirror=True)
box("engine_block", -0.36, 0.36, 0.36, 0.66, -1.76, -1.08)
box("front_axle", -0.66, 0.66, 0.30, 0.38, 1.17, 1.23)

# ---- pass 3: details ------------------------------------------------------------------
for d, z in (("fl", 0.12), ("rl", -0.52)):
    box(f"door_handle_{d}", 0.76, 0.78, 0.86, 0.88, z, z + 0.08, parent=f"$door_{d}")
    box(f"door_handle_{d[0]}r", -0.78, -0.76, 0.86, 0.88, z, z + 0.08, parent=f"$door_{d[0]}r")
for i in range(6):
    t = -1.08 - i * 0.12
    y = 0.98 + (t + 0.94) * (0.28 / 0.90) + 0.03
    box(f"louvre_{i}", -0.40, 0.40, y - 0.008, y + 0.008, t - 0.03, t + 0.03, rot=[-17.3, 0, 0], origin=[0, y, t])
box("taillight_l", 0.52, 0.62, 0.72, 0.78, -1.86, -1.82, parent="&taillight_l")
box("taillight_r", -0.62, -0.52, 0.72, 0.78, -1.86, -1.82, parent="&taillight_r")
box("plate_rear", -0.24, 0.24, 0.48, 0.64, -1.90, -1.88)
box("plate_front", -0.24, 0.24, 0.40, 0.52, 1.86, 1.88)
box("speedometer", 0.24, 0.42, 0.84, 0.92, 0.535, 0.545)
box("gear_lever", -0.02, 0.02, 0.50, 0.78, 0.18, 0.22, rot=[-12, 0, 0], origin=[0, 0.50, 0.20])
box("handbrake", -0.02, 0.02, 0.50, 0.64, 0.02, 0.06, rot=[-30, 0, 0], origin=[0, 0.50, 0.04])
box("notek_lamp", 0.52, 0.62, 0.73, 0.80, 1.48, 1.56)
box("hinge_front_l", 0.76, 0.78, 0.50, 0.58, 0.60, 0.64, mirror=True)
box("hinge_rear_l", 0.76, 0.78, 0.50, 0.58, -0.02, 0.02, mirror=True)
box("mirror_arm", 0.70, 0.74, 1.10, 1.22, 0.62, 0.64)
box("mirror_glass", 0.72, 0.86, 1.18, 1.26, 0.62, 0.65)
box("wiper", 0.10, 0.44, 1.015, 1.035, 0.635, 0.65, parent="windscreen")
box("steering_spoke_v", -0.012, 0.012, -0.17, 0.17, -0.01, 0.01, parent="$steering_wheel")
box("steering_spoke_h", -0.17, 0.17, -0.012, 0.012, -0.01, 0.01, parent="$steering_wheel")
box("shovel_handle", 0.74, 0.76, 0.48, 0.52, -0.92, -0.62)
box("shovel_blade", 0.74, 0.77, 0.44, 0.58, -0.60, -0.48)

# ---- pass 4: second detail layer ------------------------------------------------------
box("seat_frame_front_l", 0.14, 0.54, 0.38, 0.48, 0.30, 0.34, mirror=True)
box("seat_frame_rear_l", 0.14, 0.54, 0.38, 0.48, -0.03, 0.01, mirror=True)
box("bench_frame", -0.60, 0.60, 0.38, 0.48, -0.70, -0.62)
box("door_top_trim_fl", 0.715, 0.765, 0.955, 0.975, 0.06, 0.61, parent="$door_fl")
box("door_top_trim_fr", -0.765, -0.715, 0.955, 0.975, 0.06, 0.61, parent="$door_fr")
box("door_top_trim_rl", 0.715, 0.765, 0.955, 0.975, -0.59, 0.01, parent="$door_rl")
box("door_top_trim_rr", -0.765, -0.715, 0.955, 0.975, -0.59, 0.01, parent="$door_rr")
box("ws_hinge_l", 0.66, 0.74, 0.96, 1.00, 0.58, 0.66, mirror=True)
box("horn", 0.40, 0.48, 0.52, 0.60, 1.82, 1.88)
box("tow_hook_l", 0.30, 0.36, 0.36, 0.42, 1.94, 2.00, mirror=True)
box("rear_tow_hook", -0.04, 0.04, 0.36, 0.44, -2.00, -1.94)
box("hood_handle", -0.08, 0.08, 0.97, 0.99, 1.10, 1.14)
box("engine_lid_handle", -0.08, 0.08, 0.72, 0.75, -1.83, -1.80)
box("top_strap_l", 0.40, 0.46, 1.62, 1.635, -0.97, 0.58, parent="top", mirror=True)
box("top_window", -0.20, 0.20, 1.30, 1.44, -1.00, -0.99, parent="top")
box("arch_trim_front_l", 0.76, 0.79, 0.70, 0.72, 0.84, 1.58, mirror=True)
box("arch_trim_rear_l", 0.76, 0.79, 0.72, 0.74, -1.58, -0.84, mirror=True)
box("quarter_rib_l", 0.76, 0.775, 0.84, 0.87, -1.54, -0.96, mirror=True)
box("front_quarter_rib_l", 0.76, 0.775, 0.82, 0.85, 0.88, 1.54, mirror=True)
box("convoy_light", -0.06, 0.06, 0.62, 0.70, -1.89, -1.87)
box("fuel_cap", -0.30, -0.22, 0.965, 0.99, 0.80, 0.88)
box("pedal_clutch", 0.42, 0.46, 0.37, 0.52, 0.66, 0.70)
box("pedal_brake", 0.30, 0.34, 0.37, 0.52, 0.66, 0.70)
box("pedal_gas", 0.20, 0.23, 0.37, 0.50, 0.66, 0.70)
box("grab_handle", -0.50, -0.20, 0.92, 0.95, 0.52, 0.54)
box("rifle_rack_l", 0.66, 0.725, 0.62, 0.66, -0.90, -0.10, mirror=True)
box("jerrycan_bracket", -0.36, -0.10, 0.75, 0.79, -1.86, -1.84)
# steering group parts are expressed relative to the group's own origin below
for c in P:
    if c["parent"] == "$steering_wheel":
        c["from"] = [c["from"][0] + 0.33, c["from"][1] + 1.00, c["from"][2] + 0.40]
        c["to"] = [c["to"][0] + 0.33, c["to"][1] + 1.00, c["to"][2] + 0.40]

cyl = [
    {"name": "steering_rim", "center": [0.33, 1.00, 0.40], "radius": 0.19, "inner_radius": 0.165, "length": 0.03,
     "axis": "z", "sides": 16, "parent": "$steering_wheel"},
    {"name": "steering_hub", "center": [0.33, 1.00, 0.40], "radius": 0.04, "length": 0.05, "axis": "z", "sides": 8,
     "parent": "$steering_wheel"},
    {"name": "headlight_l", "center": [0.68, 0.81, 1.46], "radius": 0.09, "length": 0.14, "axis": "z", "sides": 12, "parent": "body"},
    {"name": "headlight_r", "center": [-0.68, 0.81, 1.46], "radius": 0.09, "length": 0.14, "axis": "z", "sides": 12, "parent": "body"},
    {"name": "headlight_lens_l", "center": [0.68, 0.81, 1.535], "radius": 0.075, "length": 0.01, "axis": "z", "sides": 12, "parent": "&headlight_l"},
    {"name": "headlight_lens_r", "center": [-0.68, 0.81, 1.535], "radius": 0.075, "length": 0.01, "axis": "z", "sides": 12, "parent": "&headlight_r"},
    {"name": "spare_tyre", "center": [0, 0.84, 1.50], "radius": 0.335, "inner_radius": 0.21, "length": 0.14, "axis": "y",
     "sides": 16, "parent": "spare_wheel"},
    {"name": "spare_rim", "center": [0, 0.84, 1.50], "radius": 0.21, "length": 0.10, "axis": "y", "sides": 16,
     "parent": "spare_wheel"},
    {"name": "exhaust", "center": [-0.42, 0.44, -1.93], "radius": 0.03, "length": 0.14, "axis": "z", "sides": 8, "parent": "body"},
]

masses = {"floor_pan", "tunnel", "sill", "cowl_side", "tub_post", "tub_side", "front_quarter", "rear_quarter",
          "rear_corner", "cowl", "front_deck", "nose", "front_valance", "rear_deck", "rear_panel", "firewall",
          "front_fender", "rear_fender", "front_well", "rear_well", "door_panel", "top_canvas", "top_rear", "top_side",
          "top_front"}
details = {"door_handle", "louvre", "taillight", "plate_rear", "plate_front", "speedometer", "gear_lever", "handbrake",
           "notek_lamp", "seat_frame_front", "seat_frame_rear", "bench_frame", "door_top_trim", "ws_hinge", "horn", "tow_hook", "rear_tow_hook", "hood_handle", "engine_lid_handle", "top_strap", "top_window", "arch_trim_front", "arch_trim_rear", "quarter_rib", "front_quarter_rib", "convoy_light", "fuel_cap", "pedal_clutch", "pedal_brake", "pedal_gas", "grab_handle", "rifle_rack", "jerrycan_bracket", "hinge_front", "hinge_rear", "mirror_arm", "mirror_glass", "wiper", "steering_spoke_v",
           "steering_spoke_h", "shovel_handle", "shovel_blade", "headlight", "headlight_lens", "steering_hub", "exhaust"}
n1 = next(i for i, c in enumerate(P) if c["name"] == "ws_frame_bottom")
n2 = next(i for i, c in enumerate(P) if c["name"].startswith("door_handle"))
passes = []
n3 = next(i for i, c in enumerate(P) if c["name"] == "seat_frame_front_l")
for seg in (P[:n1], P[n1:n2], P[n2:n3], P[n3:]):
    for k in range(0, len(seg), 60):
        passes.append(seg[k:k + 60])

GREY, CANVAS, TYRE, METAL, GLASS, SEAT, LENS, RED = "#4b504d", "#5d5f4e", "#242424", "#6f716d", "#a9bcc4", "#3b3631", "#e9e3c4", "#7a1f1a"
spec = {
    "id": "de_vw_type82", "pack": "hna_de", "type": "vehicles",
    "subject": "1940 Volkswagen Type 82 Kuebelwagen, open four-door military utility car, flat ribbed body panels, "
               "folding canvas top raised, spare wheel on the sloping nose, dark grey finish",
    "kind": "mechanism", "detail": "hero",
    "materials": {"paint": GREY, "canvas": CANVAS, "tyre": TYRE, "metal": METAL, "glass": GLASS, "seat": SEAT,
                  "lens": LENS},
    "motifs": ["horizontal pressed ribs along the flat body sides", "folding top bows"],
    "layers": {**{m: "mass" for m in masses}, **{d: "detail" for d in details}},
    "groups": G, "passes": passes, "cylinders": cyl,
    "paint": {"materials": [
        {"match": "top_window", "material": "glass", "color": "#8a9a90"},
        {"match": "glass|mirror_glass", "material": "glass", "color": GLASS},
        {"match": "lens", "material": "emissive", "color": LENS},
        {"match": "taillight", "material": "glass", "color": RED},
        {"match": "tyre", "material": "rubber", "color": TYRE},
        {"match": "top_|canvas", "material": "cloth", "color": CANVAS},
        {"match": "seat|bench", "material": "leather", "color": SEAT},
        {"match": "steering_rim|steering_hub|gear|handbrake", "material": "plastic", "color": "#1d1b19"},
        {"match": "plate_", "material": "matte", "color": "#d9d5c7"},
        {"match": "engine|axle|exhaust|wiper|hinge|handle|frame|horn|tow_hook|pedal|fuel_cap|rack|bracket|top_strap|bumper_bracket|steering_spoke|steering_column|shovel_blade|"
                  "ws_divider|mirror_arm|spare_rim", "material": "metal", "color": METAL},
        {"match": "shovel_handle", "material": "wood", "color": "#7a5a36"},
        {"match": "speedometer", "material": "matte", "color": "#1a1a1a"},
        {"match": "floor|tunnel|well|firewall", "material": "metal", "color": "#3f4341"},
        {"match": ".*", "material": "metal", "color": GREY,
         "pattern": [{"type": "speckle", "color": "#424744", "density": 0.05}]},
    ]},
}
OUT.write_text(json.dumps(spec, indent=1), encoding="utf-8")
print(OUT, "cubes:", len(P), "cylinders:", len(cyl), "passes:", [len(p) for p in passes])
