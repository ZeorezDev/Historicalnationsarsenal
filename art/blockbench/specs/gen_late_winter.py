import json, sys
sys.path.insert(0, "../../../tools")
from garments import *
S = {}
# Feldbluse M1944: short waist-length jacket, two breast pockets, six buttons, waistband
S["de_m44_field_tunic"] = spec("de_m44_field_tunic",
  "German Army M1944 field blouse: waist length with a buttoned waistband, two breast pockets with plain flaps, six front buttons, no hip pockets",
  TORSO,
  [C("torso", [-4, 12.2, -2], [4, 24, 2], "body", inflate=0.3),
   C("waistband", [-4, 11.0, -2], [4, 12.4, 2], "body", inflate=0.42)]
  + pair("sleeve", [4, 13.2, -2], [8, 24, 2], "right_arm", inflate=0.35)
  + pair("cuff", [4, 12.0, -2], [8, 13.4, 2], "right_arm", inflate=0.47),
  [[C("collar", [-3.0, 23.3, -2.15], [3.0, 24.5, 2.15], "body", inflate=0.35),
    C("placket", [-0.5, 11.2, -2.5], [0.5, 23.2, -1.5], "body"),
    C("waist_tab_button", [3.2, 11.3, -2.75], [4.2, 12.3, -2.45], "body")]
   + button_column(0, [11.4, 13.4, 15.4, 17.4, 19.4, 21.4], z=-2.55)
   + [c for c in patch_pockets(pleat=False) if "breast" in c["name"]]
   + pair("pocket_button", [1.7, 20.6, -2.95], [2.7, 21.6, -2.7], "body")
   + shoulder_straps()],
  "#5d5a4c",
  paint(44, [m("button", "#55534a", "metal"), m("collar|shoulder_strap", "#545144"), m("placket", "#4e4c40"),
             m("flap|waistband|cuff", "#67645a"), cloth("#5d5a4c", "#4e4c40", 0.12)], vary=0.02),
  "placket|button|pocket|flap|shoulder_strap")
# Ankle boots with canvas gaiters (Schnürschuhe + Gamaschen 43)
S["de_ankle_boots_gaiters"] = spec("de_ankle_boots_gaiters",
  "German Army black leather ankle boots (Schnuerschuhe) worn with short field-grey canvas gaiters fastened by two leather straps",
  FEET,
  boots(3.0, shaft_inflate=0.5, extra=lambda side, x0, x1, s, b: [
      C(f"gaiter_{side}", [x0, 2.6, -2], [x1, 6.0, 2], b, inflate=0.6)]),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"gaiter_strap_upper_{side}", [x0 - 0.1, 5.0, -2.85], [x1 + 0.1, 5.6, 2.85], b, inflate=0.0),
      C(f"gaiter_strap_lower_{side}", [x0 - 0.1, 3.4, -2.85], [x1 + 0.1, 4.0, 2.85], b, inflate=0.0),
      C(f"gaiter_buckle_upper_{side}", [outer(x0, x1, s, 0.55, 0.85)[0], 4.8, -1.0], [outer(x0, x1, s, 0.55, 0.85)[1], 5.8, 0.0], b),
      C(f"gaiter_buckle_lower_{side}", [outer(x0, x1, s, 0.55, 0.85)[0], 3.2, -1.0], [outer(x0, x1, s, 0.55, 0.85)[1], 4.2, 0.0], b),
      C(f"laces_{side}", [x0 + 1.4, 1.2, -2.75], [x1 - 1.4, 2.8, -2.45], b)])],
  "#1d1b19",
  paint(45, [m("buckle", "#7a776c", "metal"), m("strap", "#4a3222", "leather"), m("laces", "#2b2723"),
             {"match": "gaiter", "material": "matte", "color": "#6b6a55",
              "pattern": [{"type": "speckle", "color": "#5a5946", "density": 0.1}]},
             m("sole|heel", "#2a221c"), {"match": ".*", "material": "leather", "color": "#1d1b19"}], ao=0.35, bevel=0.6),
  "laces|buckle|toe_cap", texture=(64, 32))
# Mountain boots (Bergschuhe): brown lace-up, heavy nailed sole, socks rolled over the top
S["de_mountain_boots"] = spec("de_mountain_boots",
  "German mountain troops dark brown lace-up mountain boots (Bergschuhe) with heavy hobnailed sole and grey wool socks rolled over the top",
  FEET,
  boots(3.4, shaft_inflate=0.55, extra=lambda side, x0, x1, s, b: [
      C(f"sock_roll_{side}", [x0, 3.2, -2], [x1, 4.6, 2], b, inflate=0.62),
      C(f"tongue_{side}", [x0 + 1.0, 2.6, -2.9], [x1 - 1.0, 3.8, -2.55], b)]),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"laces_{side}", [x0 + 1.3, 1.1, -2.95], [x1 - 1.3, 3.0, -2.6], b),
      C(f"sole_edge_nails_{side}", [x0 - 0.65, -0.35, -3.45], [x1 + 0.65, -0.05, 2.7], b),
      C(f"welt_{side}", [x0 - 0.6, 0.1, -3.4], [x1 + 0.6, 0.45, 2.65], b),
      C(f"heel_counter_{side}", [x0 + 0.4, 0.5, 2.5], [x1 - 0.4, 2.2, 2.8], b)])],
  "#3b2a1e",
  paint(46, [m("sock", "#8a877c"), m("laces", "#1f1813"), m("nails", "#77736a", "metal"),
             m("sole|heel$|welt", "#221a14"), m("tongue|counter|toe", "#33241a", "leather"),
             {"match": ".*", "material": "leather", "color": "#3b2a1e"}], ao=0.35, bevel=0.6),
  "laces|tongue|heel_counter|toe_cap", texture=(64, 32))
WHITE, WSH = "#e3e2da", "#c9c8bf"
S["de_winter_parka"] = spec("de_winter_parka",
  "German Army padded reversible winter jacket (Winteranzug), worn white side out: hip length, drawstring waist, covered button flap, flapped hip pockets, tie cuffs",
  TORSO,
  [C("torso", [-4, 10.6, -2], [4, 24, 2], "body", inflate=0.6),
   C("skirt", [-4, 9.4, -2], [4, 10.8, 2], "body", inflate=0.7)]
  + pair("sleeve", [4, 13.0, -2], [8, 24, 2], "right_arm", inflate=0.58)
  + pair("cuff", [4, 12.0, -2], [8, 13.4, 2], "right_arm", inflate=0.66),
  [[C("collar", [-3.8, 23.0, -2.7], [3.8, 25.0, 2.7], "body", inflate=0.4),
    C("front_flap", [-0.8, 9.6, -2.95], [1.2, 23.4, -2.6], "body"),
    C("drawstring", [-4, 13.4, -2], [4, 14.0, 2], "body", inflate=0.66),
    C("draw_cord", [-1.6, 12.0, -3.0], [-1.0, 13.8, -2.75], "body")]
   + pair("hip_pocket_flap", [1.4, 11.8, -2.95], [3.9, 12.8, -2.6], "body")
   + pair("cuff_tie", [5.4, 12.2, -2.95], [6.6, 13.2, -2.65], "right_arm")
   + pair("quilting", [3.5, 14.5, -2.75], [3.7, 22.5, -2.6], "body")],
  WHITE,
  paint(47, [m("draw_cord|cuff_tie", "#9a9890"), m("drawstring", "#d4d3ca"), m("quilting|flap", "#d2d1c8"),
             cloth(WHITE, WSH, 0.06)], ao=0.5, vary=0.01),
  "front_flap|draw_cord|pocket_flap|cuff_tie|quilting")
S["de_winter_trousers"] = spec("de_winter_trousers",
  "German Army padded reversible winter trousers worn white side out, tied at the ankles",
  LEGS,
  [C("waistband", [-4, 11.2, -2], [4, 12.6, 2], "body", inflate=0.45)]
  + each_leg(lambda side, x0, x1, s, b: [
      C(f"leg_{side}", [x0, 2.0, -2], [x1, 12, 2], b, inflate=0.5),
      C(f"ankle_{side}", [x0, 0.8, -2], [x1, 2.2, 2], b, inflate=0.38)]),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"ankle_tie_{side}", [x0 + 1.4, 0.9, -2.75], [x1 - 1.4, 2.0, -2.45], b),
      C(f"knee_quilt_{side}", [x0 + 0.5, 6.8, -2.65], [x1 - 0.5, 7.1, -2.5], b),
      C(f"thigh_quilt_{side}", [x0 + 0.5, 9.4, -2.65], [x1 - 0.5, 9.7, -2.5], b),
      C(f"side_pocket_flap_{side}", [outer(x0, x1, s, 0.3, 0.7)[0], 8.0, -1.4], [outer(x0, x1, s, 0.3, 0.7)[1], 10.4, 1.4], b)])
   + [C("fly_flap", [-0.6, 8.6, -2.75], [0.6, 12.2, -2.5], "body")]],
  WHITE,
  paint(48, [m("tie", "#9a9890"), m("quilt|flap", "#d2d1c8"), cloth(WHITE, WSH, 0.06)], ao=0.5, vary=0.01),
  "ankle_tie|quilt|fly_flap", texture=(64, 32))
S["de_winter_hood"] = spec("de_winter_hood",
  "German Army padded winter suit hood (Kopfhaube zum Winteranzug), white side out, framing the face and tied under the chin",
  HEAD,
  [C("crown", [-4, 30.6, -4], [4, 32, 4], "head", inflate=0.6),
   C("back", [-4, 24.4, 1.0], [4, 30.6, 4], "head", inflate=0.6),
   C("brow", [-4, 30.0, -4], [4, 30.8, -3.2], "head", inflate=0.62)]
  + pair("cheek", [3.0, 24.2, -3.4], [4, 30.6, 1.0], "head", inflate=0.6),
  [[C("face_rim_top", [-3.2, 30.0, -4.75], [3.2, 30.8, -4.45], "head"),
    C("neck_skirt", [-4, 23.2, -1.0], [4, 24.6, 4], "head", inflate=0.66),
    C("crown_seam", [-0.25, 32.55, -4.3], [0.25, 32.7, 4.3], "head")]
   + pair("face_rim_side", [2.8, 24.6, -4.75], [3.6, 30.4, -4.45], "head")
   + pair("chin_tie", [2.4, 23.6, -3.9], [3.4, 24.6, -3.0], "head")
   + pair("side_seam", [4.55, 25.0, -0.2], [4.7, 30.4, 0.2], "head")],
  WHITE,
  paint(49, [m("chin_tie", "#9a9890"), m("rim|seam", "#d2d1c8"), cloth(WHITE, WSH, 0.06)], ao=0.5, vary=0.01),
  "face_rim|chin_tie|seam")
for k, v in S.items():
    json.dump(v, open(f"{k}.json", "w"), indent=1)
print(list(S))
