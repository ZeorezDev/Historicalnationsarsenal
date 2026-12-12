import json, sys
sys.path.insert(0, "../../../tools")
from garments import *
S = {}
NAVY, NAVY_S = "#1f2433", "#181c28"
S["de_km_sailor_jumper"] = spec("de_km_sailor_jumper",
  "Kriegsmarine sailor's navy blue jumper: wide square collar with white border stripes lying across the back, V neck with striped undershirt, black scarf knot",
  TORSO,
  [C("torso", [-4, 11.4, -2], [4, 24, 2], "body", inflate=0.35),
   C("waist_band", [-4, 10.6, -2], [4, 11.8, 2], "body", inflate=0.45)]
  + pair("sleeve", [4, 13.0, -2], [8, 24, 2], "right_arm", inflate=0.38)
  + pair("cuff", [4, 12.0, -2], [8, 13.4, 2], "right_arm", inflate=0.48),
  [[C("square_collar_back", [-3.7, 17.6, 2.35], [3.7, 24.3, 2.65], "body"),
    C("vee_insert", [-1.5, 19.4, -2.55], [1.5, 24.0, -2.3], "body"),
    C("scarf_knot", [-0.7, 18.4, -2.85], [0.7, 19.6, -2.5], "body")]
   + pair("collar_side", [1.2, 18.8, -2.75], [3.9, 24.3, -2.45], "body", rotation=[0, 0, -16], origin=[2.5, 21.5, -2.6])
   + pair("collar_shoulder", [2.6, 24.0, -2.4], [3.9, 24.5, 2.4], "body")
   + pair("scarf_tail", [0.15, 15.8, -2.75], [0.85, 18.5, -2.5], "body", rotation=[0, 0, 8], origin=[0.5, 17, -2.6])
   + pair("cuff_button", [6.6, 12.6, -2.6], [7.3, 13.3, -2.35], "right_arm")],
  NAVY,
  paint(81, [{"match": "square_collar|collar_side|collar_shoulder", "material": "matte", "color": "#1b2030",
              "pattern": [{"type": "border", "color": "#e8e6dc"}]},
             {"match": "vee_insert", "material": "matte", "color": "#e8e6dc",
              "pattern": [{"type": "stripes", "color": "#1f2433"}]},
             m("scarf", "#0f0f12"), m("cuff_button", "#c9a24a", "metal"), m("waist_band|cuff", "#1b2030"),
             cloth(NAVY, NAVY_S, 0.05)]),
  "square_collar|vee_insert|scarf|collar_side|collar_shoulder|cuff_button")
S["de_km_sailor_cap"] = spec("de_km_sailor_cap",
  "Kriegsmarine sailor's round navy cap (Matrosenmuetze) with black cap tally band and two long ribbons hanging at the back",
  HEAD,
  [C("band", [-4.2, 30.0, -4.2], [4.2, 31.6, 4.2], "head", inflate=0.12),
   C("crown_body", [-4.4, 31.6, -4.4], [4.4, 32.4, 4.4], "head"),
   C("crown_top", [-4.9, 32.4, -4.9], [4.9, 33.2, 4.9], "head")]
  + pair("ribbon", [0.3, 25.8, 4.3], [1.3, 30.4, 4.6], "head", rotation=[8, 0, -6], origin=[0.8, 30.2, 4.45]),
  [[C("tally", [-4.35, 30.3, -4.35], [4.35, 31.2, 4.35], "head"),
    C("cockade", [-0.55, 31.7, -5.05], [0.55, 32.6, -4.75], "head"),
    C("crown_piping", [-4.95, 32.35, -4.95], [4.95, 32.55, 4.95], "head"),
    C("ribbon_knot", [-0.9, 30.0, 4.3], [0.9, 31.4, 4.7], "head"),
    C("crown_seam", [-0.2, 33.15, -4.9], [0.2, 33.3, 4.9], "head")]
   + pair("tally_end", [3.9, 30.2, -1.0], [4.5, 31.4, 1.0], "head")
   + pair("crown_side_seam", [4.4, 31.6, -0.2], [4.55, 32.4, 0.2], "head")],
  NAVY,
  paint(82, [m("cockade", "#c9a24a", "metal"), m("tally|ribbon", "#0f0f12"), m("piping|seam", "#2a3044"),
             cloth(NAVY, NAVY_S, 0.05)]),
  "tally|cockade|piping|knot|seam|tally_end", texture=(64, 32))
S["de_km_sailor_trousers"] = spec("de_km_sailor_trousers",
  "Kriegsmarine sailor's navy blue bell-bottom trousers with a buttoned front flap",
  LEGS,
  trousers_base(bottom=4.0) + each_leg(lambda side, x0, x1, s, b: [
      C(f"flare_{side}", [x0, 0.4, -2], [x1, 4.2, 2], b, inflate=0.5)]),
  [[C("front_flap", [-3.7, 8.6, -2.55], [3.7, 11.9, -2.3], "body")]
   + pair("flap_button_top", [2.8, 11.0, -2.8], [3.5, 11.7, -2.55], "body")
   + pair("flap_button_low", [2.8, 8.9, -2.8], [3.5, 9.6, -2.55], "body")
   + side_seams(0.6) + each_leg(lambda side, x0, x1, s, b: [
      C(f"crease_{side}", [(x0 + x1) / 2 - 0.2, 4.4, -2.45], [(x0 + x1) / 2 + 0.2, 8.4, -2.25], b)])],
  NAVY,
  paint(83, [m("button", "#2a2a2e", "metal"), m("seam|crease", "#151925"), m("flap", "#1b2030"),
             cloth(NAVY, NAVY_S, 0.05)]),
  "front_flap|button|seam|crease", texture=(64, 32))
S["de_km_officer_jacket"] = spec("de_km_officer_jacket",
  "Kriegsmarine officer's navy reefer jacket: double-breasted with two rows of gilt buttons, open lapels with white shirt and black tie, gold sleeve rings",
  TORSO, tunic_body(hem_bottom=10.0, cuff=False),
  [pair("lapel", [0.4, 18.4, -2.75], [3.9, 23.6, -2.45], "body", rotation=[0, 0, -14], origin=[2.1, 21, -2.6])
   + [C("shirt_vee", [-1.2, 19.0, -2.55], [1.2, 24.0, -2.3], "body"),
      C("tie", [-0.4, 19.2, -2.8], [0.4, 23.6, -2.55], "body"),
      C("collar", [-3.2, 23.2, 1.0], [3.2, 24.5, 2.4], "body", inflate=0.3)]
   + [b for y in (17.4, 15.2, 13.0) for b in pair(f"button_{int(y)}", [2.0, y, -2.7], [2.7, y + 0.7, -2.45], "body")]
   + pair("hip_flap", [0.6, 12.4, -2.75], [3.7, 13.4, -2.4], "body", rotation=[0, 0, 6], origin=[2.1, 12.9, -2.6])
   + pair("sleeve_ring", [4, 13.4, -2], [8, 13.9, 2], "right_arm", inflate=0.4)
   + pair("sleeve_ring_lower", [4, 12.4, -2], [8, 12.9, 2], "right_arm", inflate=0.4)],
  NAVY,
  paint(84, [m("button|sleeve_ring", "#c9a24a", "metal"), m("tie", "#0f0f12"), m("shirt", "#e8e6dc"),
             m("lapel|flap", "#232839"), cloth(NAVY, NAVY_S, 0.04)]),
  "lapel|shirt|tie|button|flap")
S["de_km_officer_cap"] = spec("de_km_officer_cap",
  "Kriegsmarine officer's peaked cap: navy crown, black band, gold chin cord, black peak with gold edge, cockade in a wreath",
  HEAD,
  [C("band", [-4.2, 30.0, -4.2], [4.2, 31.6, 4.2], "head", inflate=0.1),
   C("crown_body", [-4.4, 31.6, -4.4], [4.4, 32.5, 4.4], "head"),
   C("crown_top", [-5.0, 32.5, -5.2], [5.0, 33.4, 4.8], "head"),
   C("peak", [-3.9, 29.5, -7.0], [3.9, 30.1, -4.2], "head", rotation=[-20, 0, 0], origin=[0, 30, -4.2])],
  [[C("peak_edge", [-3.95, 29.45, -7.1], [3.95, 29.7, -6.6], "head", rotation=[-20, 0, 0], origin=[0, 30, -4.2]),
    C("chin_cord", [-3.9, 30.25, -4.65], [3.9, 30.65, -4.35], "head"),
    C("cockade", [-0.55, 30.5, -4.75], [0.55, 31.4, -4.35], "head"),
    C("wreath", [-1.3, 30.3, -4.6], [1.3, 31.6, -4.35], "head"),
    C("crown_piping", [-5.05, 32.45, -5.25], [5.05, 32.65, 4.85], "head"),
    C("top_seam", [-0.2, 33.35, -5.1], [0.2, 33.5, 4.7], "head")]
   + pair("cord_button", [3.6, 30.1, -4.7], [4.3, 30.8, -4.3], "head")
   + pair("crown_side_seam", [4.4, 31.6, -0.2], [4.55, 32.5, 0.2], "head")],
  NAVY,
  paint(85, [m("chin_cord|cord_button|cockade|peak_edge", "#c9a24a", "metal"), m("wreath", "#a8873c", "metal"),
             m("band", "#101014"), m("peak", "#0d0d0f", "leather"), m("piping|seam", "#2a3044"),
             cloth(NAVY, NAVY_S, 0.04)]),
  "peak_edge|chin_cord|cockade|wreath|piping|seam|cord_button")
for k, v in S.items():
    json.dump(v, open(f"{k}.json", "w"), indent=1)
print(list(S))
