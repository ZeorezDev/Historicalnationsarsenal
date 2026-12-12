import json, sys
sys.path.insert(0, "../../../tools")
from garments import *
S = {}
cord = lambda c, d: {"match": ".*", "material": "matte", "color": c, "pattern": [{"type": "stripes", "color": d}]}
# --- work suit (grey corduroy, 1945-50) ---
S["de_work_jacket"] = spec("de_work_jacket",
  "German grey cotton corduroy work jacket of the late 1940s: single-breasted with grey buttons, turn-down collar, two patch hip pockets and a breast pocket",
  TORSO, tunic_body(hem_bottom=10.8, cuff=False),
  [[C("collar", [-3.4, 23.0, -2.4], [3.4, 24.6, 2.4], "body", inflate=0.36),
    C("placket", [-0.5, 11.0, -2.55], [0.5, 23.0, -2.3], "body"),
    C("breast_pocket", [-3.4, 18.6, -2.65], [-1.2, 21.0, -2.35], "body")]
   + button_column(0, [12.4, 14.8, 17.2, 19.6, 22.0], z=-2.7)
   + pair("hip_pocket", [1.0, 11.0, -2.75], [3.8, 13.8, -2.4], "body")
   + pair("cuff_tab", [6.0, 12.6, -2.55], [8.0, 13.6, -2.3], "right_arm")],
  "#6b6a64",
  paint(111, [m("button", "#4e4e4a"), m("collar|placket|pocket|tab", "#76756e"), cord("#6b6a64", "#5d5c57")]),
  "placket|breast_pocket|button|hip_pocket|cuff_tab")
S["de_work_trousers"] = spec("de_work_trousers",
  "German grey cotton corduroy work trousers of the late 1940s with straight legs, side pockets and a button fly",
  LEGS, trousers_base(bottom=0.8),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"knee_{side}", [x0 + 0.4, 5.2, -2.45], [x1 - 0.4, 7.6, -2.2], b),
      C(f"pocket_{side}", [outer(x0, x1, s, 0.0, 0.3)[0], 8.8, -1.6], [outer(x0, x1, s, 0.0, 0.3)[1], 11.6, -0.4], b),
      C(f"hem_{side}", [x0, 0.8, -2], [x1, 1.6, 2], b, inflate=0.32)])
   + button_column(0, [9.4, 10.8], z=-2.5)
   + pair("belt_loop", [3.0, 11.0, -2.55], [3.6, 12.4, -2.3], "body")],
  "#6b6a64",
  paint(112, [m("button", "#4e4e4a"), m("knee", "#605f59"), m("pocket|hem|loop", "#76756e"), cord("#6b6a64", "#5d5c57")]),
  "knee|pocket|button|belt_loop", texture=(64, 32))
# --- blue bib overalls (factory / mechanic) ---
S["de_bib_overalls"] = spec("de_bib_overalls",
  "German blue cotton work bib overalls (Latzhose) for factory workers and mechanics: bib with chest pocket, crossed braces with metal buckles, tool pocket on the leg",
  LEGS,
  trousers_base(bottom=0.6, inflate=0.3) + [
   C("bib", [-3.4, 12.0, -2.6], [3.4, 19.6, -2.3], "body"),
   C("back_bib", [-3.0, 12.0, 2.3], [3.0, 17.0, 2.6], "body")],
  [[C("bib_pocket", [-2.0, 15.6, -2.85], [2.0, 18.4, -2.55], "body"),
    C("pencil_slot", [0.6, 18.4, -2.85], [1.4, 19.4, -2.55], "body")]
   + pair("brace", [1.6, 19.6, -2.6], [2.8, 24.2, 2.6], "body")
   + pair("buckle", [1.6, 18.6, -2.85], [2.8, 19.8, -2.55], "body")
   + pair("side_button", [3.85, 11.4, -0.5], [4.35, 12.4, 0.5], "body")
   + [C("tool_pocket", [-3.9, 3.6, -1.2], [-3.5, 8.6, 1.2], "left_leg"),
      C("hammer_loop", [-4.0, 5.4, 1.0], [-3.6, 6.4, 1.8], "left_leg"),
      C("knee_patch", [0.4, 5.0, -2.45], [3.4, 7.6, -2.2], "right_leg")]],
  "#2f4a78",
  paint(113, [m("buckle|button", "#a8aaa6", "metal"), m("pocket|slot|loop|patch", "#36548a"), m("brace", "#2a4370"),
              cloth("#2f4a78", "#274066", 0.08)]),
  "bib_pocket|pencil_slot|buckle|side_button|tool_pocket|hammer_loop|knee_patch|brace", texture=(64, 32))
# --- workshop coat (Arbeitskittel) ---
S["de_workshop_coat"] = spec("de_workshop_coat",
  "German men's grey cotton twill workshop coat (Arbeitskittel) about 1950: long, single-breasted with dark green buttons, patch pockets and a turn-down collar",
  TORSO,
  [C("torso", [-4, 12.5, -2], [4, 24, 2], "body", inflate=0.35),
   C("skirt", [-4, 6.4, -2], [4, 12.6, 2], "body", inflate=0.55)]
  + pair("sleeve", [4, 12.4, -2], [8, 24, 2], "right_arm", inflate=0.38),
  [[C("collar", [-3.4, 23.0, -2.45], [3.4, 24.6, 2.45], "body", inflate=0.36),
    C("placket", [-0.5, 6.6, -2.95], [0.5, 23.0, -2.6], "body"),
    C("breast_pocket", [-3.4, 18.6, -2.65], [-1.2, 21.0, -2.35], "body"),
    C("pen_clip", [-2.4, 20.4, -2.85], [-1.8, 21.6, -2.6], "body")]
   + button_column(0, [8.0, 11.0, 14.0, 17.0, 20.0], z=-3.0)
   + pair("hip_pocket", [1.0, 8.4, -3.05], [3.8, 11.4, -2.7], "body")
   + pair("cuff", [4, 12.0, -2], [8, 13.0, 2], "right_arm", inflate=0.46)],
  "#7a7a74",
  paint(114, [m("button", "#2f4a32"), m("pen_clip", "#a8aaa6", "metal"), m("collar|placket|pocket|cuff", "#85857e"),
              cloth("#7a7a74", "#6c6c66", 0.06)]),
  "placket|breast_pocket|pen_clip|button|hip_pocket")
# --- miner (sand-coloured jacket/trousers 1945-55; leather helmet 1926-39) ---
S["de_miner_jacket"] = spec("de_miner_jacket",
  "German coal miner's sand-coloured cotton work jacket: turn-down collar, double row of five plastic buttons, two lower patch pockets, worn with a neckerchief",
  TORSO, tunic_body(hem_bottom=10.8, cuff=False),
  [[C("collar", [-3.4, 23.0, -2.4], [3.4, 24.6, 2.4], "body", inflate=0.36),
    C("neckerchief", [-1.2, 21.2, -2.75], [1.2, 23.6, -2.45], "body"),
    C("wrap_edge", [-1.4, 11.0, -2.65], [-0.6, 23.0, -2.4], "body")]
   + [b for y in (12.2, 14.6, 17.0, 19.4) for b in pair(f"button_{int(y)}", [1.4, y, -2.8], [2.4, y + 1, -2.5], "body")]
   + pair("hip_pocket", [0.6, 11.0, -2.85], [3.8, 13.8, -2.5], "body")
   + pair("elbow_patch", [7.95, 15.6, -1.4], [8.4, 18.4, 1.4], "right_arm")],
  "#a99a76",
  paint(115, [m("button", "#3a3a36"), m("neckerchief", "#3c4f78"), m("elbow", "#8e8062"), m("collar|wrap|pocket", "#b4a682"),
              cloth("#a99a76", "#9a8b68", 0.1)]),
  "neckerchief|wrap_edge|button|hip_pocket|elbow_patch")
S["de_miner_trousers"] = spec("de_miner_trousers",
  "German coal miner's sand-coloured cotton work trousers with reinforced knees and a belt",
  LEGS, trousers_base(bottom=1.4),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"knee_pad_{side}", [x0 + 0.3, 4.8, -2.5], [x1 - 0.3, 8.0, -2.2], b),
      C(f"pocket_{side}", [outer(x0, x1, s, 0.0, 0.3)[0], 8.6, -1.6], [outer(x0, x1, s, 0.0, 0.3)[1], 11.4, -0.4], b),
      C(f"tie_{side}", [x0, 1.4, -2], [x1, 2.4, 2], b, inflate=0.35)])
   + [C("belt", [-4, 11.0, -2], [4, 12.0, 2], "body", inflate=0.4),
      C("buckle", [-0.8, 10.9, -2.7], [0.8, 12.1, -2.4], "body")]],
  "#a99a76",
  paint(116, [m("buckle", "#8a8a84", "metal"), m("^belt", "#3a2a1a", "leather"), m("knee", "#8e8062"), m("pocket|tie", "#b4a682"),
              cloth("#a99a76", "#9a8b68", 0.1)]),
  "knee_pad|pocket|buckle", texture=(64, 32))
S["de_miner_leather_helmet"] = spec("de_miner_leather_helmet",
  "German coal miner's brown leather helmet of 1926-39: two quarter-shell crown with a reinforced centre ridge, narrow peak, two oval vents per side and a lamp bracket",
  HEAD,
  [C("shell", [-4.3, 30.0, -4.3], [4.3, 33.6, 4.3], "head", inflate=0.2),
   C("dome", [-3.8, 33.6, -3.8], [3.8, 34.6, 3.8], "head", inflate=0.2),
   C("rim", [-4.4, 29.6, -4.4], [4.4, 30.4, 4.4], "head", inflate=0.3),
   C("peak", [-3.4, 29.8, -6.2], [3.4, 30.3, -4.3], "head", rotation=[-12, 0, 0], origin=[0, 30, -4.3])],
  [[C("ridge", [-0.6, 34.4, -4.4], [0.6, 35.2, 4.4], "head"),
    C("ridge_front", [-0.6, 30.4, -4.85], [0.6, 34.4, -4.5], "head"),
    C("ridge_back", [-0.6, 30.4, 4.5], [0.6, 34.4, 4.85], "head"),
    C("lamp_bracket", [-1.0, 31.0, -5.0], [1.0, 32.6, -4.55], "head"),
    C("lamp_hook", [-0.5, 32.6, -5.1], [0.5, 33.4, -4.7], "head")]
   + pair("vent_front", [4.45, 32.0, -1.8], [4.6, 33.0, -0.8], "head")
   + pair("vent_back", [4.45, 32.0, 0.8], [4.6, 33.0, 1.8], "head")
   + pair("rivet", [4.45, 30.6, -3.2], [4.75, 31.4, -2.4], "head")],
  "#5c3a22",
  paint(117, [m("vent", "#1a120c"), m("lamp|rivet", "#6e6e68", "metal"), m("ridge", "#4a2e1a", "leather"),
              {"match": ".*", "material": "leather", "color": "#5c3a22"}], bevel=0.8),
  "ridge|lamp|vent|rivet")
# --- carter / farm smock ---
S["de_farm_smock"] = spec("de_farm_smock",
  "German blue cotton carter's and farm worker's smock (Fuhrmannskittel): long loose pullover smock with a gathered yoke, stand collar, short button placket with silver buttons and full sleeves",
  TORSO,
  [C("yoke", [-4, 20.0, -2], [4, 24, 2], "body", inflate=0.35),
   C("smock", [-4, 7.2, -2], [4, 20.2, 2], "body", inflate=0.6)]
  + pair("sleeve", [4, 13.0, -2], [8, 24, 2], "right_arm", inflate=0.5)
  + pair("cuff", [4, 12.0, -2], [8, 13.4, 2], "right_arm", inflate=0.38),
  [[C("collar", [-3.0, 23.4, -2.3], [3.0, 24.8, 2.3], "body", inflate=0.38),
    C("placket", [-0.6, 18.4, -2.8], [0.6, 23.4, -2.5], "body"),
    C("yoke_seam", [-4, 19.8, -2], [4, 20.4, 2], "body", inflate=0.62)]
   + button_column(0, [19.0, 21.0, 22.6], z=-2.85)
   + [b for x in (-2.8, -1.6, 1.0, 2.2) for b in [C(f"gather_{int((x+3)*10)}", [x, 16.6, -2.95], [x + 0.6, 19.8, -2.6], "body")]]
   + pair("side_slit", [4.55, 7.4, -0.4], [4.75, 10.0, 0.4], "body")],
  "#3a5a8a",
  paint(118, [m("button", "#b8bab4", "metal"), m("gather|seam", "#30507e"), m("collar|placket|cuff", "#42649a"),
              cloth("#3a5a8a", "#324f7a", 0.06)]),
  "placket|button|gather|side_slit")
# --- boots and shoes ---
S["de_rubber_boots"] = spec("de_rubber_boots",
  "German black rubber safety boots of the late 1940s with protective toe caps, deep tread soles and a turned top edge",
  FEET,
  boots(9.6, shaft_inflate=0.55, extra=lambda side, x0, x1, s, b: [
      C(f"top_roll_{side}", [x0, 8.8, -2], [x1, 9.8, 2], b, inflate=0.75),
      C(f"tread_{side}", [x0 - 0.5, -0.5, -2.8], [x1 + 0.5, -0.2, 0.6], b),
      C(f"ankle_ridge_{side}", [x0, 2.6, -2], [x1, 3.4, 2], b, inflate=0.62)]),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"pull_tab_{side}", [(x0 + x1) / 2 - 0.5, 9.8, 2.4], [(x0 + x1) / 2 + 0.5, 10.8, 2.8], b),
      C(f"side_seam_{side}", [outer(x0, x1, s, 0.5, 0.65)[0], 1.4, -0.3], [outer(x0, x1, s, 0.5, 0.65)[1], 8.8, 0.3], b)])],
  "#1c1c1e",
  paint(119, [m("toe_cap", "#2a2a2c"), m("tread|sole|heel", "#121213"), m("roll|ridge|tab|seam", "#262628"),
              {"match": ".*", "material": "leather", "color": "#1c1c1e"}], bevel=0.7),
  "pull_tab|side_seam", texture=(64, 32))
S["de_work_shoes"] = spec("de_work_shoes",
  "German black leather work shoes of about 1945 with a side strap and buckle closure and a thick nailed sole",
  FEET,
  each_leg(lambda side, x0, x1, s, b: [
      C(f"upper_{side}", [x0, 0, -2], [x1, 3.0, 2], b, inflate=0.5),
      C(f"toe_{side}", [x0 + 0.2, 0.0, -3.3], [x1 - 0.2, 1.6, -2.2], b),
      C(f"sole_{side}", [x0 - 0.55, -0.5, -3.5], [x1 + 0.55, 0.1, 2.6], b),
      C(f"heel_{side}", [x0 - 0.5, -0.6, 1.0], [x1 + 0.5, 0.2, 2.6], b)]),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"strap_{side}", [x0 - 0.1, 2.0, -2.75], [x1 + 0.1, 3.0, 0.4], b, inflate=0.5),
      C(f"buckle_{side}", [outer(x0, x1, s, 0.5, 1.0)[0], 1.9, -1.2], [outer(x0, x1, s, 0.5, 1.0)[1], 3.1, 0.0], b),
      C(f"nails_{side}", [x0 - 0.3, -0.65, -3.2], [x1 + 0.3, -0.45, 2.3], b),
      C(f"toe_seam_{side}", [x0 + 0.2, 1.5, -3.2], [x1 - 0.2, 1.7, -2.3], b)])],
  "#1e1a17",
  paint(120, [m("buckle|nails", "#7a7a74", "metal"), m("sole|heel", "#2e241a"), m("strap|seam", "#2a2420", "leather"),
              {"match": ".*", "material": "leather", "color": "#1e1a17"}], bevel=0.7),
  "strap|buckle|nails|toe_seam", texture=(64, 32))
# --- protective helmet (early plastic, 1946-55) ---
S["de_protective_helmet"] = spec("de_protective_helmet",
  "German early grey plastic protective helmet of the late 1940s (Grubenhelm type): rounded shell with three moulded ridges, short peak, narrow brim and a lamp bracket",
  HEAD,
  [C("shell", [-4.3, 30.2, -4.3], [4.3, 34.0, 4.3], "head", inflate=0.2),
   C("dome", [-3.6, 34.0, -3.6], [3.6, 35.0, 3.6], "head", inflate=0.2),
   C("brim", [-4.9, 29.8, -4.9], [4.9, 30.4, 4.9], "head"),
   C("peak", [-3.6, 29.9, -6.6], [3.6, 30.4, -4.8], "head", rotation=[-10, 0, 0], origin=[0, 30.1, -4.8])],
  [[C("ridge_centre", [-0.6, 34.8, -4.0], [0.6, 35.6, 4.0], "head"),
    C("ridge_front", [-0.6, 30.4, -4.85], [0.6, 34.6, -4.5], "head"),
    C("lamp_bracket", [-1.0, 31.2, -5.0], [1.0, 32.8, -4.55], "head"),
    C("cord_clip", [-0.5, 30.4, 4.5], [0.5, 31.6, 4.85], "head"),
    C("harness_band", [-4.25, 29.6, -4.25], [4.25, 30.0, 4.25], "head")]
   + pair("ridge_side", [2.2, 34.4, -3.8], [3.0, 35.2, 3.8], "head")
   + pair("rivet", [4.45, 31.0, -0.5], [4.75, 31.8, 0.5], "head")],
  "#6c6e6c",
  paint(121, [m("lamp|rivet|clip", "#2a2a2a", "metal"), m("harness", "#3a2a1a", "leather"), m("ridge", "#787a78"),
              {"match": ".*", "material": "plastic", "color": "#6c6e6c"}], bevel=0.8),
  "ridge|lamp|cord_clip|rivet")
# --- construction: carpenter's corduroy bell trousers and wide hat ---
S["de_carpenter_trousers"] = spec("de_carpenter_trousers",
  "German carpenter's black corduroy bell-bottom work trousers (Zunfthose) with a front flap closure of pearl buttons and wide flared legs",
  LEGS, trousers_base(bottom=4.0),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"bell_{side}", [x0, 0.2, -2], [x1, 4.2, 2], b, inflate=0.75),
      C(f"hem_{side}", [x0, 0.2, -2], [x1, 0.8, 2], b, inflate=0.85),
      C(f"ruler_pocket_{side}", [outer(x0, x1, s, 0.0, 0.4)[0], 5.0, -0.8], [outer(x0, x1, s, 0.0, 0.4)[1], 10.0, 0.8], b)])
   + [C("front_flap", [-2.8, 8.4, -2.6], [2.8, 11.8, -2.35], "body")]
   + button_column(-2.2, [9.0, 10.6], z=-2.65) + button_column(2.2, [9.0, 10.6], z=-2.65)
   + pair("belt_loop", [3.0, 11.0, -2.55], [3.6, 12.4, -2.3], "body")],
  "#1c1c1e",
  paint(122, [m("button", "#e2ded2", "metal"), m("flap|pocket|hem|loop", "#262628"),
              cord("#1c1c1e", "#141416")]),
  "front_flap|button|ruler_pocket|belt_loop", texture=(64, 32))
S["de_carpenter_hat"] = spec("de_carpenter_hat",
  "German carpenter's wide-brimmed black felt hat (Zimmermannshut) with a low round crown and band",
  HEAD,
  [C("crown", [-3.7, 31.0, -3.7], [3.7, 33.6, 3.7], "head", inflate=0.25),
   C("top", [-3.3, 33.6, -3.3], [3.3, 34.2, 3.3], "head", inflate=0.2),
   C("brim", [-6.8, 30.5, -6.8], [6.8, 31.0, 6.8], "head")],
  [[C("band", [-3.7, 31.0, -3.7], [3.7, 31.8, 3.7], "head", inflate=0.36),
    C("brim_edge", [-6.85, 30.45, -6.85], [6.85, 30.65, 6.85], "head"),
    C("sweatband", [-3.85, 30.7, -3.85], [3.85, 31.0, 3.85], "head"),
    C("top_round", [-2.6, 34.2, -2.6], [2.6, 34.5, 2.6], "head"),
    C("brim_front_dip", [-4.0, 30.2, -6.9], [4.0, 30.6, -5.6], "head", rotation=[-8, 0, 0], origin=[0, 30.5, -5.6])]
   + pair("brim_curl", [6.0, 31.0, -6.0], [6.8, 31.4, 6.0], "head")
   + pair("band_eyelet", [3.95, 31.1, -0.5], [4.2, 31.7, 0.5], "head")],
  "#18181a",
  paint(123, [m("band", "#0e0e10"), m("sweatband", "#4a2e1a", "leather"), m("eyelet", "#8a8a84", "metal"),
              m("edge|curl|dip|round", "#202022"), cloth("#18181a", "#202022", 0.05)]),
  "brim_edge|sweatband|top_round|eyelet|brim_front_dip", texture=(64, 32))
# --- railway maintenance: track worker's cap ---
S["de_track_worker_cap"] = spec("de_track_worker_cap",
  "German railway track worker's dark blue wool oval peaked cap with a grey button-on reflective band",
  HEAD,
  [C("band", [-4.2, 30.0, -4.2], [4.2, 31.4, 4.2], "head", inflate=0.15),
   C("crown", [-4.3, 31.4, -4.4], [4.3, 32.8, 4.4], "head", inflate=0.15),
   C("peak", [-3.6, 29.6, -6.6], [3.6, 30.1, -4.2], "head", rotation=[-16, 0, 0], origin=[0, 29.9, -4.2])],
  [[C("reflect_band", [-4.2, 30.3, -4.2], [4.2, 31.3, 4.2], "head", inflate=0.32),
    C("top_seam", [-0.2, 32.95, -4.3], [0.2, 33.1, 4.3], "head"),
    C("peak_edge", [-3.65, 29.5, -6.7], [3.65, 29.7, -6.5], "head", rotation=[-16, 0, 0], origin=[0, 29.9, -4.2]),
    C("air_hole_front", [-0.4, 31.8, -4.75], [0.4, 32.4, -4.6], "head")]
   + pair("band_button", [3.0, 30.4, -4.7], [3.9, 31.3, -4.4], "head")
   + pair("side_seam", [4.45, 31.4, -0.2], [4.6, 32.8, 0.2], "head")
   + pair("ear_flap_fold", [4.3, 29.6, 0.6], [4.55, 30.4, 3.6], "head")],
  "#1f2638",
  paint(124, [m("reflect", "#a9aba6"), m("band_button", "#2a2a2a"), m("peak", "#121214", "leather"),
              m("seam|edge|hole|fold", "#181e2e"), cloth("#1f2638", "#252c40", 0.05)]),
  "reflect_band|top_seam|peak_edge|band_button|side_seam|air_hole|ear_flap_fold", texture=(64, 32))
for k, v in S.items():
    json.dump(v, open(f"{k}.json", "w"), indent=1)
print(" ".join(S))
