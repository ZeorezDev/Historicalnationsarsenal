import json, sys
sys.path.insert(0, "../../../tools")
from garments import *
S = {}
# Luftwaffe cloth service tunic (Tuchrock): blue-grey, open collar, shirt and tie, yellow collar patches
S["de_lw_service_tunic"] = spec("de_lw_service_tunic",
  "Luftwaffe blue-grey cloth tunic (Tuchrock): open collar with lapels, white shirt and black tie, four pockets, yellow collar patches",
  TORSO, tunic_body(hem_bottom=10.4) + belt(),
  [pair("lapel", [0.5, 18.8, -2.75], [3.8, 23.6, -2.45], "body", rotation=[0, 0, -12], origin=[2.1, 21.2, -2.6])[0],
   pair("lapel", [0.5, 18.8, -2.75], [3.8, 23.6, -2.45], "body", rotation=[0, 0, -12], origin=[2.1, 21.2, -2.6])[1],
   C("shirt_vee", [-1.2, 19.4, -2.55], [1.2, 24.0, -2.3], "body"),
   C("tie", [-0.4, 19.6, -2.8], [0.4, 23.6, -2.55], "body"),
   C("collar", [-3.2, 23.2, 1.0], [3.2, 24.5, 2.4], "body", inflate=0.3)]
  + pair("collar_patch", [1.6, 22.4, -3.05], [3.2, 23.4, -2.8], "body")
  + button_column(0, [13.2, 15.0, 16.8, 18.4], z=-2.4)
  + [c for c in patch_pockets(pleat=True) if "breast" in c["name"]]
  + pair("hip_flap", [0.8, 15.6, -2.75], [3.6, 16.6, -2.4], "body", rotation=[0, 0, 8], origin=[2.2, 16.1, -2.6])
  + shoulder_straps(),
  "#5a6474",
  paint(51, [m("button|buckle", "#a9aba3", "metal"), m("collar_patch", "#c9a227"), m("tie", "#141416"),
             m("shirt", "#d9d8d0"), m("^belt", "#1e1c1a", "leather"), m("lapel|flap|cuff", "#64707f"),
             m("pleat", "#4a5361"), cloth("#5a6474", "#4a5361", 0.06)]),
  "lapel|shirt|tie|collar_patch|button|pocket|flap|pleat|shoulder_strap|buckle")
# fix the lapel pair generation (one call)
lap = pair("lapel", [0.5, 18.8, -2.75], [3.8, 23.6, -2.45], "body", rotation=[0, 0, -12], origin=[2.1, 21.2, -2.6])
S["de_lw_service_tunic"]["passes"] = [lap + S["de_lw_service_tunic"]["passes"][2:]]
# Luftwaffe straight trousers, worn long over shoes
S["de_lw_trousers"] = spec("de_lw_trousers",
  "Luftwaffe blue-grey straight long trousers worn over shoes, front crease, side seams",
  LEGS, trousers_base(bottom=0.7),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"crease_{side}", [(x0 + x1) / 2 - 0.2, 0.8, -2.45], [(x0 + x1) / 2 + 0.2, 10.5, -2.25], b),
      C(f"turn_up_{side}", [x0, 0.6, -2], [x1, 1.6, 2], b, inflate=0.33),
      C(f"pocket_slit_{side}", [outer(x0, x1, s, 0.0, 0.3)[0], 9.0, -1.6], [outer(x0, x1, s, 0.0, 0.3)[1], 11.6, -1.2], b)])
   + side_seams(0.8) + [C("fly_button", [-0.4, 11.6, -2.6], [0.4, 12.3, -2.3], "body"),
                         C("back_pocket", [0.6, 9.6, 2.25], [3.0, 10.8, 2.45], "body")]],
  "#5a6474",
  paint(52, [m("button", "#7c818a", "metal"), m("seam|slit|crease", "#4a5361"), m("turn_up", "#55606e"),
             cloth("#5a6474", "#4a5361", 0.06)]),
  "crease|seam|slit|fly_button|back_pocket", texture=(64, 32))
# Leather flight helmet with ear cups and goggles
S["de_lw_flight_helmet"] = spec("de_lw_flight_helmet",
  "Luftwaffe brown leather flying helmet (LKp W101 type) with round ear cups, chin strap and goggles resting on the forehead",
  HEAD,
  [C("crown", [-4, 30.8, -4], [4, 32, 4], "head", inflate=0.45),
   C("back", [-4, 25, 1], [4, 30.8, 4], "head", inflate=0.45),
   C("forehead", [-4, 30, -4], [4, 30.8, -3], "head", inflate=0.45)]
  + pair("side", [3.2, 24.6, -2.6], [4, 30.8, 1], "head", inflate=0.45),
  [pair("ear_cup", [4.4, 25.6, -1.7], [5.3, 28.5, 0.9], "head")
   + pair("lens", [0.6, 30.7, -4.95], [3.2, 32.0, -4.45], "head")
   + pair("chin_strap", [3.5, 23.8, -2.4], [4.5, 24.8, -1.4], "head")
   + [C("goggle_strap", [-4, 30.9, -4], [4, 31.7, 4], "head", inflate=0.55),
      C("goggle_bridge", [-0.6, 31.0, -4.8], [0.6, 31.6, -4.5], "head"),
      C("seam_crown", [-0.25, 32.45, -4.2], [0.25, 32.6, 4.2], "head")]],
  "#5a3b24",
  paint(53, [m("lens", "#7d9aa6", "glass"), m("goggle_strap|goggle_bridge", "#2a2a2a", "leather"),
             m("ear_cup", "#4a2f1c", "leather"), m("chin_strap", "#3a2618", "leather"),
             m("seam", "#3f2919"), {"match": ".*", "material": "leather", "color": "#5a3b24"}]),
  "lens|chin_strap|goggle_bridge|seam|ear_cup")
# Dark blue zipped flight jacket
S["de_lw_flight_jacket"] = spec("de_lw_flight_jacket",
  "Luftwaffe dark blue zipped flight jacket: waist length, knitted cuffs and waistband, turn-down collar, slanted zip chest pockets",
  TORSO,
  [C("torso", [-4, 12.4, -2], [4, 24, 2], "body", inflate=0.4),
   C("waistband", [-4, 11.0, -2], [4, 12.6, 2], "body", inflate=0.48)]
  + pair("sleeve", [4, 13.4, -2], [8, 24, 2], "right_arm", inflate=0.42)
  + pair("cuff", [4, 12.0, -2], [8, 13.6, 2], "right_arm", inflate=0.5),
  [[C("collar", [-3.6, 23.0, -2.6], [3.6, 24.8, 2.6], "body", inflate=0.4),
    C("zip", [-0.3, 11.2, -2.75], [0.3, 23.2, -2.4], "body"),
    C("zip_pull", [-0.45, 22.0, -2.95], [0.45, 23.0, -2.7], "body")]
   + pair("chest_zip", [1.0, 17.5, -2.65], [3.6, 17.9, -2.4], "body", rotation=[0, 0, 20], origin=[2.3, 17.7, -2.5])
   + pair("collar_point", [1.2, 22.4, -2.95], [3.8, 23.4, -2.6], "body", rotation=[0, 0, -18], origin=[2.5, 22.9, -2.8])
   + pair("elbow_seam", [3.8, 18.0, -0.2], [4.0, 18.3, 0.2], "right_arm")],
  "#2c3442",
  paint(54, [m("zip", "#9a9a92", "metal"), m("waistband|cuff", "#232a36"), m("collar", "#262d39"),
             m("seam", "#1f2530"), cloth("#2c3442", "#252c38", 0.06)], bevel=0.9),
  "zip|collar_point|seam")
# Sheepskin-lined flying boots
S["de_lw_flying_boots"] = spec("de_lw_flying_boots",
  "Luftwaffe sheepskin-lined black suede flying boots with fleece top, side zip and ankle strap",
  FEET,
  boots(9.0, shaft_inflate=0.65, toe=False, extra=lambda side, x0, x1, s, b: [
      C(f"fleece_top_{side}", [x0, 8.4, -2], [x1, 9.6, 2], b, inflate=0.78)]),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"zip_{side}", [outer(x0, x1, s, 0.6, 0.75)[0], 1.4, -0.3], [outer(x0, x1, s, 0.6, 0.75)[1], 8.4, 0.3], b),
      C(f"ankle_strap_{side}", [x0 - 0.1, 2.4, -2.8], [x1 + 0.1, 3.0, -2.6], b),
      C(f"strap_buckle_{side}", [x0 + 1.4, 2.3, -3.0], [x0 + 2.4, 3.1, -2.75], b)])],
  "#2b2a28",
  paint(55, [m("fleece", "#d8cdb4"), m("zip|buckle", "#8a8a82", "metal"), m("strap", "#1a1918", "leather"),
             m("sole|heel", "#1c1714"), cloth("#2b2a28", "#353330", 0.1)], ao=0.35, bevel=0.6),
  "zip|ankle_strap|strap_buckle", texture=(64, 32))
for k, v in S.items():
    json.dump(v, open(f"{k}.json", "w"), indent=1)
print(list(S))
