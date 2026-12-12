"""Weapon rigs for tools/bb_weapon.py. Starting geometry: the user's own WW2 Arsenal models
(art/blockbench/ww2_sources, copies; C:\\WW2 Fabric is never touched). Each entry names the animation bones
(cube-name regexes), the paint rules and which reload template to use. All motion is a fictional game animation."""

BLUED = "#3a3e42"; DARK = "#2a2d30"; WALNUT = "#7a4a26"; BEECH = "#9a6a3a"; BAKELITE = "#3a2a20"; FG = "#4f5340"

def metal(match, color=BLUED): return {"match": match, "material": "metal", "color": color}
def wood(match, color=WALNUT): return {"match": match, "material": "wood", "color": color}

WEAPONS = {
 "de_kar98k": dict(source="kar98k", subject="Karabiner 98k bolt-action rifle", reload="bolt", sound="bolt",
   bones={"bolt": r"^bolt_", "trigger": r"^trigger$"},
   paint=[metal(r"^bolt_knob|^bolt_arm", "#55595c"), metal(r"band|cap|plate|disc|bar|slot|guard|trigger|safety", DARK),
          wood(r"^walnut"), metal(r".")]),
 "de_gewehr43": dict(source="gewehr43", subject="Gewehr 43 self-loading rifle", reload="magazine", sound="magazine",
   bones={"magazine": r"^detachable_box$", "trigger": r"^trigger_hint$"},
   paint=[wood(r"butt|stock|handguard", BEECH), metal(r"heel|band|bow|trigger", DARK), metal(r".")]),
 "de_luger_p08": dict(source="luger_p08", subject="Pistole 08 semi-automatic pistol", reload="toggle", sound="pistol",
   bones={"toggle": r"^toggle|^rear_toggle|^hinge_disc", "trigger": r"^trigger"},
   paint=[wood(r"^walnut"), metal(r"pin|latch|hinge", "#55595c"), metal(r".")]),
 "de_walther_p38": dict(source="walther_p38", subject="Walther P 38 semi-automatic pistol", reload="slide", sound="pistol",
   bones={"slide": r"^open_top_slide|^slide_|^rear_|^front_", "trigger": r"^trigger_hint$"},
   paint=[metal(r"^grip_panel", BAKELITE), metal(r"hammer|bow|trigger", DARK), metal(r".")]),
 "de_mp40": dict(source="mp40", subject="Maschinenpistole 40 submachine gun", reload="magazine", sound="magazine",
   bones={"magazine": r"^straight_magazine$|^magazine_lip$", "trigger": r"^trigger_hint$"},
   paint=[metal(r"^grip_panel|lower_housing", BAKELITE), metal(r"magazine|folding|hinge|shoulder", DARK), metal(r".")]),
 "de_mg34": dict(source="mg34", subject="Maschinengewehr 34 machine gun", reload="cover", sound="belt",
   bones={"cover": r"^feed_cover$|^feed_lip$", "trigger": r"^trigger_hint$"},
   paint=[metal(r"butt|stock|grip_panel", BAKELITE), metal(r"leg|foot|bipod|cover|lip", DARK), metal(r".")]),
 "de_mg42": dict(source="mg42", subject="Maschinengewehr 42 machine gun", reload="cover", sound="belt",
   bones={"cover": r"^feed_cover$|^feed_lip$|^top_cover$", "trigger": r"^trigger_hint$"},
   paint=[metal(r"butt|stock|grip_panel", BAKELITE), metal(r"leg|foot|bipod|cover|lip", DARK), metal(r".")]),
 "de_stg44": dict(source="stg44", subject="Sturmgewehr 44 assault rifle", reload="magazine", sound="magazine",
   bones={"magazine": r"^magazine_(body|curve|base)$", "trigger": r"^trigger_hint$"},
   paint=[wood(r"butt|stock", BEECH), metal(r"grip_panel", BAKELITE), metal(r"magazine|heel", DARK), metal(r".")]),
 "de_panzerfaust": dict(source="panzerfaust", subject="Panzerfaust 30 single-use launcher", reload=None, sound=None,
   bones={"sight": r"^folding_leaf$|^sight_plate$", "lever": r"^lever$"},
   paint=[metal(r"bulb|taper|rounded_nose|shoulder|neck", "#4a4d36"), metal(r"leaf|sight|lever", "#a8963a"),
          metal(r".", "#5b5e44")]),
}
