import json, sys
sys.path.insert(0, "../../../tools")
from garments import *
S = {}
lap = lambda rot=-14, y0=18.4: pair("lapel", [0.4, y0, -2.75], [3.9, 23.6, -2.45], "body", rotation=[0, 0, rot], origin=[2.1, 21, -2.6])
def peaked_service_cap(id, subj, crown, band, piping, badge, seed):
    return spec(id, subj, HEAD,
      [C("band", [-4.2, 30.0, -4.2], [4.2, 31.6, 4.2], "head", inflate=0.12),
       C("crown_body", [-4.4, 31.6, -4.4], [4.4, 32.6, 4.4], "head"),
       C("crown_top", [-4.8, 32.6, -4.9], [4.8, 33.4, 4.6], "head"),
       C("peak", [-3.8, 29.5, -6.8], [3.8, 30.1, -4.2], "head", rotation=[-20, 0, 0], origin=[0, 30, -4.2])],
      [[C("piping_crown", [-4.85, 32.55, -4.95], [4.85, 32.75, 4.65], "head"),
        C("piping_band", [-4.35, 31.5, -4.35], [4.35, 31.7, 4.35], "head"),
        C("badge", [-0.7, 30.4, -4.7], [0.7, 31.4, -4.3], "head"),
        C("cockade", [-0.5, 31.8, -4.75], [0.5, 32.6, -4.45], "head"),
        C("chin_strap", [-3.9, 30.15, -4.6], [3.9, 30.65, -4.35], "head"),
        C("top_seam", [-0.2, 33.35, -4.8], [0.2, 33.5, 4.5], "head")]
       + pair("strap_button", [3.6, 30.0, -4.7], [4.4, 30.9, -4.3], "head")
       + pair("crown_side_seam", [4.4, 31.6, -0.2], [4.55, 32.6, 0.2], "head")],
      crown,
      paint(seed, [m("badge|strap_button", badge, "metal"), m("cockade", "#b4a46a", "metal"), m("piping", piping),
                   m("chin_strap|peak", "#111111", "leather"), m("^band", band), cloth(crown, crown, 0.0)]),
      "piping|badge|cockade|chin_strap|seam|strap_button")
S["de_civ_suit_jacket"] = spec("de_civ_suit_jacket",
  "German men's 1930s double-breasted suit jacket in dark brown wool with wide peak lapels, two rows of buttons, breast welt pocket and flapped hip pockets, worn with shirt and tie",
  TORSO, tunic_body(hem_bottom=10.6, cuff=False),
  [lap(-16) + [C("shirt_vee", [-1.2, 19.0, -2.55], [1.2, 24.0, -2.3], "body"),
               C("tie", [-0.5, 17.6, -2.8], [0.5, 23.6, -2.55], "body"),
               C("collar", [-3.2, 23.2, 1.0], [3.2, 24.5, 2.4], "body", inflate=0.3),
               C("breast_welt", [-3.4, 19.6, -2.75], [-1.4, 20.1, -2.45], "body"),
               C("pocket_square", [-3.1, 20.1, -2.7], [-2.1, 20.7, -2.45], "body")]
   + [b for y in (12.4, 14.8) for b in pair(f"button_{int(y)}", [1.4, y, -2.75], [2.4, y + 1, -2.45], "body")]
   + pair("hip_flap", [1.2, 11.2, -2.8], [3.9, 12.0, -2.45], "body")
   + pair("sleeve_button", [6.6, 12.4, -2.6], [7.6, 13.4, -2.3], "right_arm")],
  "#3e3229",
  paint(101, [m("tie", "#6b2a2a"), m("shirt|pocket_square", "#e4e2d8"), m("button", "#2a211b", "metal"),
              m("lapel|flap|welt", "#463930"), cloth("#3e3229", "#352a22", 0.06)]),
  "lapel|shirt|tie|welt|pocket_square|button|flap")
S["de_civ_suit_trousers"] = spec("de_civ_suit_trousers",
  "German men's 1930s dark brown suit trousers with turn-ups, front crease and side pockets",
  LEGS, trousers_base(bottom=0.7),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"crease_{side}", [(x0 + x1) / 2 - 0.2, 1.6, -2.45], [(x0 + x1) / 2 + 0.2, 10.5, -2.25], b),
      C(f"turn_up_{side}", [x0, 0.6, -2], [x1, 1.6, 2], b, inflate=0.36),
      C(f"pocket_slit_{side}", [outer(x0, x1, s, 0.0, 0.3)[0], 9.0, -1.6], [outer(x0, x1, s, 0.0, 0.3)[1], 11.6, -1.2], b)])
   + pair("brace_button", [1.6, 11.6, -2.7], [2.6, 12.6, -2.4], "body")
   + [C("fly_seam", [-0.25, 9.2, -2.55], [0.25, 11.2, -2.3], "body"), C("back_pocket", [0.6, 9.6, 2.25], [3.0, 10.8, 2.45], "body")]],
  "#3e3229",
  paint(102, [m("button", "#2a211b", "metal"), m("crease|slit|fly", "#2f261f"), m("turn_up", "#463930"),
              cloth("#3e3229", "#352a22", 0.06)]),
  "crease|slit|brace_button|fly_seam|back_pocket", texture=(64, 32))
S["de_civ_shoes"] = spec("de_civ_shoes",
  "German men's 1930s brown leather lace-up low shoes with round toes, nailed leather soles and rubber heels",
  FEET,
  each_leg(lambda side, x0, x1, s, b: [
      C(f"upper_{side}", [x0, 0, -2], [x1, 2.0, 2], b, inflate=0.48),
      C(f"toe_{side}", [x0 + 0.2, 0.0, -3.3], [x1 - 0.2, 1.4, -2.2], b),
      C(f"sole_{side}", [x0 - 0.5, -0.25, -3.45], [x1 + 0.5, 0.1, 2.55], b),
      C(f"heel_{side}", [x0 - 0.45, -0.4, 1.0], [x1 + 0.45, 0.2, 2.55], b)]),
  [each_leg(lambda side, x0, x1, s, b: [
      C(f"laces_{side}", [x0 + 1.4, 1.0, -2.85], [x1 - 1.4, 2.2, -2.5], b),
      C(f"tongue_{side}", [x0 + 1.0, 1.9, -2.7], [x1 - 1.0, 2.6, -2.2], b),
      C(f"toe_seam_{side}", [x0 + 0.2, 1.3, -3.2], [x1 - 0.2, 1.5, -2.3], b),
      C(f"sock_{side}", [x0, 2.0, -2], [x1, 3.0, 2], b, inflate=0.3)])],
  "#6b4428",
  paint(103, [m("laces", "#4a2e1a"), m("sole", "#3a2616"), m("heel", "#1c1c1c"), m("sock", "#3a3a3e"),
              m("seam|tongue", "#5a381f", "leather"), {"match": ".*", "material": "leather", "color": "#6b4428"}], ao=0.35, bevel=0.6),
  "laces|tongue|toe_seam", texture=(64, 32))
S["de_flat_cap"] = spec("de_flat_cap",
  "German men's grey tweed flat cap (Schiebermuetze) of the 1930s-40s: flat crown drawn forward over a short stiff peak, top button",
  HEAD,
  [C("band", [-4.2, 30.0, -4.2], [4.2, 31.2, 4.2], "head", inflate=0.12),
   C("crown", [-4.4, 31.2, -5.6], [4.4, 32.4, 4.4], "head", inflate=0.1),
   C("peak", [-3.6, 30.0, -6.3], [3.6, 30.4, -4.2], "head", rotation=[-14, 0, 0], origin=[0, 30.2, -4.2])],
  [[C("crown_front_drop", [-4.2, 30.6, -6.0], [4.2, 31.4, -5.0], "head", rotation=[-12, 0, 0], origin=[0, 31, -5.5]),
    C("top_button", [-0.5, 32.4, -1.0], [0.5, 32.8, 0.0], "head"),
    C("seam_centre", [-0.2, 32.45, -5.5], [0.2, 32.6, 4.3], "head"),
    C("back_seam", [-3.8, 31.0, 4.45], [3.8, 31.3, 4.6], "head"),
    C("peak_edge", [-3.65, 29.9, -6.4], [3.65, 30.05, -6.2], "head", rotation=[-14, 0, 0], origin=[0, 30.2, -4.2])]
   + pair("side_seam", [4.45, 31.2, -2.5], [4.6, 32.3, -2.1], "head")
   + pair("side_panel", [4.3, 30.9, -5.0], [4.55, 32.3, 3.5], "head")],
  "#6a665c",
  paint(104, [m("button", "#4a473f"), m("seam|edge", "#55524a"), m("peak", "#5e5a51"),
              {"match": ".*", "material": "matte", "color": "#6a665c", "pattern": [{"type": "speckle", "color": "#7a766a", "density": 0.18}]}]),
  "top_button|seam|peak_edge|side_panel", texture=(64, 32))
S["de_gov_frock_coat"] = spec("de_gov_frock_coat",
  "German black wool frock coat (Gehrock) of about 1930 worn as formal official dress: knee length, closed high with covered buttons, silk-faced lapels, white wing collar and dark tie",
  TORSO,
  [C("torso", [-4, 12.5, -2], [4, 24, 2], "body", inflate=0.36),
   C("skirt", [-4, 5.2, -2], [4, 12.6, 2], "body", inflate=0.55)]
  + pair("sleeve", [4, 12.4, -2], [8, 24, 2], "right_arm", inflate=0.38),
  [lap(-12, 20.0) + [C("collar", [-3.2, 23.0, 0.9], [3.2, 24.6, 2.5], "body", inflate=0.32),
                     C("shirt_vee", [-1.0, 21.4, -2.55], [1.0, 24.0, -2.3], "body"),
                     C("tie", [-0.4, 21.0, -2.8], [0.4, 23.4, -2.55], "body"),
                     C("waist_seam", [-4, 12.4, -2], [4, 12.8, 2], "body", inflate=0.45),
                     C("back_vent", [-0.3, 5.4, 2.6], [0.3, 12.2, 2.8], "body")]
   + button_column(0, [13.2, 15.0, 16.8, 18.6], z=-2.4)
   + pair("cuff_button", [6.6, 12.6, -2.6], [7.6, 13.6, -2.3], "right_arm")
   + pair("skirt_edge", [0.0, 5.4, -2.95], [0.5, 12.4, -2.7], "body")],
  "#141416",
  paint(105, [m("shirt", "#ecebe4"), m("tie", "#2a2a30"), m("lapel", "#202024", "metal"), m("button", "#1c1c20"),
              m("seam|edge|vent", "#0e0e10"), cloth("#141416", "#1c1c20", 0.04)]),
  "lapel|shirt|tie|button|vent|skirt_edge")
S["de_straw_hat"] = spec("de_straw_hat",
  "German men's natural plaited straw summer hat (boater type) with a flat top, flat brim and black and white ribbon band",
  HEAD,
  [C("crown", [-3.8, 31.0, -3.8], [3.8, 33.4, 3.8], "head", inflate=0.2),
   C("top", [-3.9, 33.4, -3.9], [3.9, 33.7, 3.9], "head", inflate=0.2),
   C("brim", [-5.8, 30.6, -5.8], [5.8, 31.1, 5.8], "head")],
  [[C("band", [-3.8, 31.1, -3.8], [3.8, 32.0, 3.8], "head", inflate=0.32),
    C("band_stripe", [-3.8, 31.4, -3.8], [3.8, 31.7, 3.8], "head", inflate=0.36),
    C("bow", [3.95, 31.1, -0.4], [4.4, 32.1, 1.2], "head"),
    C("brim_edge", [-5.85, 30.55, -5.85], [5.85, 30.75, 5.85], "head"),
    C("sweatband", [-3.85, 30.8, -3.85], [3.85, 31.05, 3.85], "head")]
   + pair("crown_weave", [3.95, 32.2, -3.0], [4.05, 33.2, 3.0], "head")
   + pair("brim_weave", [4.3, 31.1, -5.0], [5.3, 31.2, 5.0], "head")],
  "#c9b27a",
  paint(106, [m("band_stripe", "#e8e6dc"), m("band|bow", "#151517"), m("sweatband", "#5a3b24", "leather"),
              m("weave|edge", "#b39b63"),
              {"match": ".*", "material": "matte", "color": "#c9b27a", "pattern": [{"type": "speckle", "color": "#b39b63", "density": 0.2}]}]),
  "bow|brim_edge|sweatband|weave", texture=(64, 32))
S["de_post_cap"] = peaked_service_cap("de_post_cap",
  "German Reichspost official's dark blue service cap with red band and piping, black peak and a small badge",
  "#23283a", "#a32a2a", "#a32a2a", "#c9a24a", 107)
S["de_railway_cap"] = peaked_service_cap("de_railway_cap",
  "Deutsche Reichsbahn official's dark blue service cap with black band, red piping, gold cord and a small gilt winged-wheel badge",
  "#1e2433", "#121214", "#a32a2a", "#c9a24a", 108)
for k, v in S.items():
    json.dump(v, open(f"{k}.json", "w"), indent=1)
print(list(S))
