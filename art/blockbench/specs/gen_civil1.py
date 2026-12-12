import json, sys
sys.path.insert(0, "../../../tools")
from garments import *
S = {}
lap = lambda col_rot=-14, y0=18.4: pair("lapel", [0.4, y0, -2.75], [3.9, 23.6, -2.45], "body", rotation=[0, 0, col_rot], origin=[2.1, 21, -2.6])
# Civilian overcoat (Herrenmantel): long, single-breasted, notch lapels, flapped hip pockets
S["de_civ_overcoat"] = spec("de_civ_overcoat",
  "German civilian men's grey wool overcoat of the 1930s-40s: knee length, single-breasted with covered buttons, notch lapels, flapped hip pockets, breast welt pocket",
  TORSO,
  [C("torso", [-4, 12.5, -2], [4, 24, 2], "body", inflate=0.42),
   C("skirt", [-4, 5.0, -2], [4, 12.6, 2], "body", inflate=0.66)]
  + pair("sleeve", [4, 12.6, -2], [8, 24, 2], "right_arm", inflate=0.45)
  + pair("cuff", [4, 11.6, -2], [8, 12.8, 2], "right_arm", inflate=0.55),
  [lap(-12) + [C("collar", [-3.4, 23.0, 0.8], [3.4, 24.8, 2.6], "body", inflate=0.38),
               C("fly_front", [-0.6, 5.2, -2.95], [0.6, 18.6, -2.6], "body"),
               C("scarf", [-1.4, 20.0, -2.85], [1.4, 24.0, -2.5], "body"),
               C("back_vent", [-0.3, 5.2, 2.65], [0.3, 10.0, 2.85], "body")]
   + pair("hip_flap", [1.4, 11.0, -3.0], [3.9, 12.0, -2.65], "body")
   + [C("breast_welt", [-3.4, 19.4, -2.9], [-1.4, 19.9, -2.6], "body")]],
  "#6a6a66",
  paint(91, [m("scarf", "#7c2e2a"), m("lapel|collar|flap|welt|fly", "#74746f"), m("vent", "#585854"),
             cloth("#6a6a66", "#5a5a56", 0.07)]),
  "lapel|fly_front|scarf|hip_flap|breast_welt|back_vent")
# Felt hat (Herrenhut): fedora shape, pinched crown, ribbon band, wide brim
S["de_civ_felt_hat"] = spec("de_civ_felt_hat",
  "German men's grey felt hat (fedora type) with a centre-dent crown, black ribbon band and a wide brim",
  HEAD,
  [C("crown", [-3.7, 31.2, -3.7], [3.7, 34.2, 3.7], "head", inflate=0.25),
   C("brim", [-6.0, 30.6, -6.2], [6.0, 31.2, 5.8], "head"),
   C("band", [-3.7, 31.2, -3.7], [3.7, 32.2, 3.7], "head", inflate=0.38)],
  [[C("crown_top_right", [0.4, 34.2, -3.3], [3.5, 34.8, 3.3], "head"),
    C("crown_top_left", [-3.5, 34.2, -3.3], [-0.4, 34.8, 3.3], "head"),
    C("dent", [-0.4, 34.0, -3.0], [0.4, 34.3, 3.0], "head"),
    C("bow", [3.9, 31.3, -0.4], [4.3, 32.1, 1.2], "head"),
    C("brim_edge", [-6.05, 30.55, -6.25], [6.05, 30.75, 5.85], "head"),
    C("pinch", [-1.6, 33.2, -4.05], [1.6, 34.0, -3.85], "head")]
   + pair("brim_curl", [5.2, 31.2, -5.0], [6.0, 31.6, 4.6], "head")
   + [C("sweatband", [-3.75, 30.9, -3.75], [3.75, 31.2, 3.75], "head")]],
  "#6d6c66",
  paint(92, [m("band|bow", "#1c1c1e"), m("sweatband", "#5a3b24", "leather"), m("edge|dent|pinch", "#5e5d58"),
             cloth("#6d6c66", "#62615c", 0.05)]),
  "bow|brim_edge|dent|pinch|sweatband", texture=(64, 32))
# Schutzpolizei tunic: police green, brown collar and cuffs, eight buttons, four pockets
S["de_police_tunic"] = spec("de_police_tunic",
  "German Schutzpolizei tunic of the 1930s: police green cloth, brown collar and cuffs, single-breasted with eight white-metal buttons, four flapped pockets, black belt",
  TORSO, tunic_body() + belt(),
  [[C("collar", [-3.0, 23.3, -2.15], [3.0, 24.5, 2.15], "body", inflate=0.38),
    C("placket", [-0.5, 12.2, -2.5], [0.5, 23.2, -1.5], "body")]
   + button_column(0, [12.8, 14.4, 16.0, 17.6, 19.2, 20.8, 22.2], z=-2.55)
   + patch_pockets(pleat=False)
   + pair("collar_patch", [1.0, 23.1, -2.95], [2.6, 24.2, -2.75], "body")
   + shoulder_straps()],
  "#55654a",
  paint(93, [m("button|buckle", "#b4b6b0", "metal"), m("collar_patch", "#c4c6c0"), m("collar|cuff", "#5e4330"),
             m("^belt", "#151515", "leather"), m("placket", "#4a5841"), m("flap", "#61724f"),
             cloth("#55654a", "#4a5841", 0.07)]),
  "placket|button|pocket|flap|collar_patch|shoulder_strap|buckle")
# Police shako
S["de_police_shako"] = spec("de_police_shako",
  "German Schutzpolizei shako: tall body with leather top and band, black leather peak, chin strap and aluminium fittings with a cockade",
  HEAD,
  [C("body", [-3.9, 30.0, -3.9], [3.9, 35.6, 3.9], "head", inflate=0.3),
   C("top", [-4.0, 35.6, -4.0], [4.0, 36.2, 4.0], "head", inflate=0.35),
   C("band", [-3.9, 30.0, -3.9], [3.9, 31.0, 3.9], "head", inflate=0.42),
   C("peak", [-3.8, 29.6, -6.6], [3.8, 30.2, -4.2], "head", rotation=[-18, 0, 0], origin=[0, 30, -4.2])],
  [[C("badge_star", [-1.2, 32.2, -4.55], [1.2, 34.6, -4.25], "head"),
    C("cockade", [-0.5, 34.8, -4.6], [0.5, 35.8, -4.3], "head"),
    C("chin_strap", [-3.9, 30.2, -4.6], [3.9, 30.8, -4.3], "head"),
    C("top_rim", [-4.05, 35.5, -4.05], [4.05, 35.7, 4.05], "head", inflate=0.38),
    C("back_peak", [-3.2, 29.9, 4.25], [3.2, 30.5, 5.2], "head")]
   + pair("strap_boss", [3.9, 30.0, -1.0], [4.5, 31.0, 0.0], "head")
   + pair("vent", [4.25, 34.2, -0.5], [4.4, 35.0, 0.5], "head")],
  "#1e2320",
  paint(94, [m("badge|cockade|strap_boss|vent", "#b4b6b0", "metal"), m("chin_strap|peak|top|band|back_peak", "#121212", "leather"),
             cloth("#1e2320", "#272c29", 0.05)]),
  "badge_star|cockade|chin_strap|top_rim|vent")
# Reichspost tunic: dark blue, red collar and piping, copper buttons
S["de_post_tunic"] = spec("de_post_tunic",
  "German Reichspost official's dark blue service tunic: red collar, red front piping and shoulder straps, copper-coloured buttons, flapped hip pockets",
  TORSO, tunic_body(),
  [[C("collar", [-3.0, 23.3, -2.15], [3.0, 24.5, 2.15], "body", inflate=0.38),
    C("piping_front", [-0.15, 11.0, -2.55], [0.85, 23.2, -2.3], "body")]
   + button_column(-0.6, [12.0, 14.2, 16.4, 18.6, 20.8], z=-2.55)
   + pair("hip_flap", [1.4, 13.6, -2.8], [3.8, 14.6, -2.45], "body")
   + pair("cuff_button", [6.4, 12.4, -2.65], [7.4, 13.4, -2.35], "right_arm")
   + pair("piping_cuff", [4, 13.4, -2], [8, 13.8, 2], "right_arm", inflate=0.48)
   + shoulder_straps()],
  "#23283a",
  paint(95, [m("button", "#b56f3e", "metal"), m("collar|piping|shoulder_strap", "#a32a2a"), m("flap", "#2a3044"),
             cloth("#23283a", "#1c2030", 0.05)]),
  "piping|button|hip_flap|shoulder_strap")
# Reichsbahn tunic: dark blue double-breasted, two rows of gilt buttons, collar badges
S["de_railway_tunic"] = spec("de_railway_tunic",
  "Deutsche Reichsbahn official's dark blue double-breasted service tunic with two rows of gilt buttons, turn-down collar with small winged-wheel badges",
  TORSO, tunic_body(hem_bottom=10.2) + belt(buckle=False),
  [[C("collar", [-3.4, 23.0, -2.4], [3.4, 24.6, 2.4], "body", inflate=0.38),
    C("wrap_edge", [-1.6, 11.0, -2.65], [-0.8, 23.0, -2.4], "body")]
   + [b for y in (13.0, 15.6, 18.2, 20.8) for b in pair(f"button_{int(y)}", [1.6, y, -2.8], [2.6, y + 1, -2.5], "body")]
   + pair("collar_badge", [1.4, 22.8, -3.05], [2.6, 23.8, -2.8], "body")
   + pair("hip_flap", [1.2, 11.4, -2.85], [3.9, 12.4, -2.5], "body")
   + shoulder_straps()],
  "#1e2433",
  paint(96, [m("button|collar_badge", "#c9a24a", "metal"), m("^belt", "#151515", "leather"), m("collar", "#1a1f2c"),
             m("wrap|flap", "#252b3c"), cloth("#1e2433", "#181d2a", 0.05)]),
  "wrap_edge|button|collar_badge|hip_flap|shoulder_strap")
# DRK nurse dress: blue-white striped, white collar and cuffs, white apron, long skirt
S["de_nurse_dress"] = spec("de_nurse_dress",
  "German Red Cross helper's dress (Helferinnen-Kleid) 1939-45: blue and white striped shirt dress with white detachable collar, wide white cuffs and a long white apron",
  TORSO,
  [C("bodice", [-4, 12.5, -2], [4, 24, 2], "body", inflate=0.3),
   C("skirt", [-4, 4.4, -2], [4, 12.6, 2], "body", inflate=0.62)]
  + pair("sleeve", [4, 13.4, -2], [8, 24, 2], "right_arm", inflate=0.33)
  + pair("cuff", [4, 12.0, -2], [8, 13.8, 2], "right_arm", inflate=0.45),
  [[C("collar", [-3.2, 23.0, -2.5], [3.2, 24.6, 2.5], "body", inflate=0.36),
    C("apron_bib", [-2.6, 17.2, -2.6], [2.6, 22.6, -2.35], "body"),
    C("apron_skirt", [-3.8, 4.6, -3.05], [3.8, 13.0, -2.75], "body"),
    C("waist_band", [-4, 12.4, -2], [4, 13.4, 2], "body", inflate=0.45),
    C("armband", [-8, 19.0, -2], [-4, 21.0, 2], "left_arm", inflate=0.4)]
   + pair("apron_strap", [2.0, 22.6, -2.55], [3.0, 24.4, 2.4], "body")
   + button_column(0, [14.0, 15.6], z=-2.4)
   + pair("pocket", [1.2, 8.6, -3.3], [3.4, 11.0, -3.0], "body")],
  "#6f86a8",
  paint(97, [{"match": "bodice|skirt$|sleeve", "material": "matte", "color": "#e6e6e0",
              "pattern": [{"type": "stripes", "color": "#5f78a0"}]},
             m("apron|collar|cuff|waist_band|armband|pocket", "#eeeee8"), m("button", "#d8d8d0", "metal"),
             cloth("#e6e6e0", "#d8d8d0", 0.03)], ao=0.4),
  "apron|armband|button|pocket")
# DRK nurse cap: white cap with red cross on the front fold
S["de_nurse_cap"] = spec("de_nurse_cap",
  "German Red Cross nurse's white cap worn on the back of the head, with a red cross on the front fold",
  HEAD,
  [C("crown", [-3.8, 30.6, -1.8], [3.8, 32.6, 4.4], "head", inflate=0.25),
   C("front_fold", [-4.1, 30.2, -2.7], [4.1, 31.8, -1.7], "head"),
   C("back_drape", [-3.6, 26.6, 3.8], [3.6, 30.8, 4.6], "head")],
  [[C("red_cross_v", [-0.5, 30.3, -2.95], [0.5, 31.7, -2.7], "head"),
    C("red_cross_h", [-1.0, 30.6, -2.95], [1.0, 31.4, -2.7], "head"),
    C("top_seam", [-0.2, 32.8, -1.6], [0.2, 32.95, 4.4], "head"),
    C("drape_hem", [-3.65, 26.4, 4.4], [3.65, 27.0, 4.75], "head"),
    C("hair_band", [-4.15, 30.1, -1.8], [4.15, 30.6, 1.0], "head")]
   + pair("side_pleat", [3.95, 30.8, 0.0], [4.1, 32.4, 2.5], "head")
   + pair("fold_corner", [3.6, 30.0, -2.8], [4.3, 31.0, -2.2], "head")],
  "#efefe9",
  paint(98, [m("red_cross", "#b3262a"), m("seam|hem|pleat|band", "#dcdcd5"), cloth("#efefe9", "#e2e2db", 0.03)], ao=0.4),
  "red_cross|seam|drape_hem|pleat", texture=(64, 32))
for k, v in S.items():
    json.dump(v, open(f"{k}.json", "w"), indent=1)
print(list(S))
