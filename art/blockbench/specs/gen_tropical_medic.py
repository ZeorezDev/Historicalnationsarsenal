import json, sys
sys.path.insert(0, "../../../tools")
from garments import *
S = {}
OL, OLS, OLL = "#757049", "#625e3c", "#85805a"
lap = pair("lapel", [0.5, 18.8, -2.75], [3.8, 23.6, -2.45], "body", rotation=[0, 0, -12], origin=[2.1, 21.2, -2.6])
S["de_dak_tropical_tunic"] = spec("de_dak_tropical_tunic",
  "Afrikakorps olive cotton tropical tunic: open collar with lapels, four pleated patch pockets with scalloped flaps, five buttons, shoulder straps",
  TORSO, tunic_body(hem_bottom=10.6) + belt(),
  [lap + [C("shirt_vee", [-1.2, 19.4, -2.55], [1.2, 24.0, -2.3], "body"),
          C("collar", [-3.2, 23.2, 1.0], [3.2, 24.5, 2.4], "body", inflate=0.3)]
   + button_column(0, [13.4, 15.4, 17.4], z=-2.4) + patch_pockets(pleat=True) + shoulder_straps()],
  OL,
  paint(41, [m("button|buckle", "#8a8a7c", "metal"), m("shirt", "#7d7652"), m("^belt", "#5a4a30", "leather"),
             m("lapel|flap|cuff", OLL), m("pleat", OLS), cloth(OL, OLS, 0.07)]),
  "lapel|shirt|button|pocket|flap|pleat|shoulder_strap|buckle")
S["de_dak_field_cap"] = spec("de_dak_field_cap",
  "Afrikakorps olive cotton tropical field cap with long peak, two side vent eyelets each side and a small cockade",
  HEAD, soft_cap(34.2, 3.6, -10) + [C("band", [-4.2, 30.0, -4.2], [4.2, 31.4, 4.2], "head", inflate=0.4)],
  [[C("cockade", [-0.5, 32.4, -4.75], [0.5, 33.4, -4.4], "head"),
    C("seam", [-0.2, 34.6, -3.9], [0.2, 34.8, 3.9], "head"),
    C("peak_under", [-3.4, 29.55, -7.6], [3.4, 29.7, -4.2], "head", rotation=[-10, 0, 0], origin=[0, 30, -4.2])]
   + pair("vent_front", [4.3, 32.0, -1.6], [4.55, 33.0, -0.6], "head")
   + pair("vent_back", [4.3, 32.0, 0.6], [4.55, 33.0, 1.6], "head")
   + pair("side_seam", [4.3, 31.4, -0.2], [4.45, 34.2, 0.2], "head")],
  "#7d7650",
  paint(42, [m("cockade", "#a3a39a", "metal"), m("vent", "#5c5a50", "metal"), m("peak|band", "#6c6644"),
             m("seam", "#625e3c"), cloth("#7d7650", "#6a6444", 0.08)]),
  "cockade|vent|seam", texture=(64, 32))
S["de_dak_trousers"] = spec("de_dak_trousers",
  "Afrikakorps olive cotton long trousers with tie tapes at the ankles and a front thigh pocket",
  LEGS, trousers_base(bottom=1.8) + each_leg(lambda side, x0, x1, s, b: [
      C(f"ankle_{side}", [x0, 0.6, -2], [x1, 2.0, 2], b, inflate=0.34)]),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"thigh_pocket_{side}", [x0 + 0.5, 7.0, -2.5], [x1 - 0.5, 9.8, -2.25], b),
      C(f"thigh_pocket_flap_{side}", [x0 + 0.4, 9.2, -2.75], [x1 - 0.4, 10.2, -2.45], b),
      C(f"ankle_tie_{side}", [x0 + 1.4, 0.8, -2.65], [x1 - 1.4, 1.8, -2.4], b)])
   + side_seams(0.8) + [C("fly_button", [-0.5, 11.5, -2.6], [0.5, 12.5, -2.3], "body")]],
  OL,
  paint(43, [m("button", "#8a8a7c", "metal"), m("tie|seam", OLS), m("pocket", OLL), cloth(OL, OLS, 0.07)]),
  "pocket|tie|seam|fly_button", texture=(64, 32))
S["de_medic_tunic"] = spec("de_medic_tunic",
  "German Army medical orderly's field tunic: field-grey four-pocket tunic with a white Red Cross armband on the left upper arm and two leather medical pouches on the belt",
  TORSO, tunic_body() + belt(),
  [[C("collar", [-3.0, 23.3, -2.15], [3.0, 24.5, 2.15], "body", inflate=0.35),
    C("placket", [-0.5, 13.2, -2.5], [0.5, 23.2, -1.5], "body"),
    C("armband", [-8, 18.5, -2], [-4, 21.5, 2], "left_arm", inflate=0.48),
    C("red_cross_v", [-8.95, 18.6, -0.5], [-7.95, 21.4, 0.5], "left_arm"),
    C("red_cross_h", [-8.95, 19.5, -1.5], [-7.95, 20.5, 1.5], "left_arm")]
   + button_column(0, [14.0, 16.2, 18.4, 20.6], z=-2.55)
   + patch_pockets(pleat=True)
   + pair("medic_pouch", [1.0, 10.4, -3.5], [3.6, 12.8, -2.4], "body")
   + shoulder_straps()],
  "#5f6650",
  paint(37, [m("red_cross", "#b3262a"), m("armband", "#e8e6dc"), m("medic_pouch", "#4a3222", "leather"),
             m("button|buckle", "#6f7366", "metal"), m("^belt", "#1e1c1a", "leather"),
             m("collar|shoulder_strap", "#2f3d33"), m("pleat|placket", "#4b5140"), m("flap", "#737a62"),
             cloth("#5f6650", "#4b5140", 0.08)]),
  "placket|button|pocket|flap|pleat|shoulder_strap|buckle")
for k, v in S.items():
    json.dump(v, open(f"{k}.json", "w"), indent=1)
print(list(S))
