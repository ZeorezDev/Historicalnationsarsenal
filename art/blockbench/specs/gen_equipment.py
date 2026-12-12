"""Specs for the v0.3 German equipment models (tools/bb_build.py, kind 'equipment').
Blockbench coordinates: model faces -Z, +X is its right side, units are pixels; items sit around (0, 8, 0)."""
import json, pathlib
OUT = pathlib.Path(__file__).parent

def c(name, f, t, parent, **kw):
    d = {"name": name, "from": f, "to": t, "parent": parent}; d.update(kw); return d

def pair(name, f, t, parent):  # mirrored left/right pair across x = 0 (f/t given for the right side, +X)
    return [c(name + "_right", f, t, parent), c(name + "_left", [-t[0], f[1], f[2]], [-f[0], t[1], t[2]], parent)]

def disp(tp, fp, gui, ground=0.5, fixed=0.9):
    d = {"thirdperson_righthand": tp, "thirdperson_lefthand": tp, "firstperson_righthand": fp, "firstperson_lefthand": fp,
         "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [ground] * 3}, "gui": gui,
         "fixed": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [fixed] * 3}}
    return d
def t(r, tr, s): return {"rotation": r, "translation": tr, "scale": [s] * 3}
SMALL = disp(t([0, 0, 0], [0, 3, 1], 0.55), t([0, -20, 0], [1, 3, 1], 0.42), t([25, -30, 0], [0, 0, 0], 0.9))
BAG = disp(t([0, 0, 0], [0, 1, 2], 0.5), t([0, -25, 0], [1.5, 2, 0], 0.35), t([20, -30, 0], [0, 0, 0], 0.85))
TOOL = disp(t([0, -90, 55], [0, 2, 0.5], 0.85), t([0, -90, 25], [1.13, 2, 1.13], 0.48), t([0, 90, -45], [0, 0, 0], 0.8), 0.5, 0.85)
def paint(seed, *rules): return {"finish": "pixel", "ao": 0.5, "bevel": 0.8, "vary": 0.03, "seed": seed,
                                 "materials": [{"match": m, "material": mat, "color": col} for m, mat, col in rules]}
S = []
def add(id, subject, fill, cubes, pnt, display, tex=(64, 64)):
    root = cubes[0]["parent"]
    S.append({"id": id, "kind": "equipment", "subject": subject, "texture": list(tex), "fill": fill,
              "bones": [{"name": root, "origin": [0, 8, 0]}], "cubes": cubes, "paint": pnt, "display": display})

b = "binoculars"
add("de_binoculars", "Dienstglas 6x30 service binoculars", "#2b2b2a",
    pair("prism_housing", [0.6, 6, -1.6], [3.4, 9.4, 1.6], b) + pair("objective", [1.0, 6.5, -4.2], [3.0, 8.5, -1.6], b)
    + pair("objective_rim", [0.9, 6.4, -4.5], [3.1, 8.6, -4.2], b) + pair("lens", [1.3, 6.8, -4.6], [2.7, 8.2, -4.5], b)
    + pair("eyepiece", [1.2, 7.0, 1.6], [2.8, 8.6, 3.0], b) + pair("eyecup", [1.1, 6.9, 3.0], [2.9, 8.7, 3.6], b)
    + pair("strap_lug", [3.4, 8.6, -0.4], [3.8, 9.2, 0.4], b)
    + [c("hinge_bridge", [-0.6, 8.6, -1.0], [0.6, 9.4, 1.0], b), c("hinge_axle", [-0.5, 6.4, -1.4], [0.5, 9.6, 1.4], b),
       c("focus_ring", [-0.7, 8.9, 1.0], [0.7, 9.7, 1.8], b)],
    paint(30, ("lens", "metal", "#5f8496"), ("eyecup", "leather", "#1e1d1c"), ("rim|ring|lug|axle", "metal", "#45464a"),
          (".", "metal", "#2b2b2a")), SMALL)

b = "telephone"
add("de_field_telephone", "Feldfernsprecher 33 field telephone", "#3b2a20",
    [c("case_body", [-4, 4, -2.2], [4, 9.5, 2.2], b), c("case_lid", [-4.1, 9.5, -2.3], [4.1, 10.3, 2.3], b),
     c("lid_hinge", [-3.5, 9.3, 2.2], [3.5, 9.8, 2.5], b), c("latch", [-0.6, 8.6, -2.5], [0.6, 9.9, -2.2], b),
     c("handset_grip", [-3.2, 10.9, -0.6], [3.2, 11.7, 0.6], b), c("handset_ear", [2.6, 10.3, -1.1], [4.0, 12.0, 1.1], b),
     c("handset_mouth", [-4.0, 10.3, -1.1], [-2.6, 12.0, 1.1], b)]
    + pair("handset_cradle", [1.8, 10.3, -0.8], [2.4, 11.0, 0.8], b)
    + [c("crank_hub", [4.0, 6.2, -0.8], [4.5, 7.8, 0.8], b), c("crank_arm", [4.5, 6.7, -0.3], [5.0, 9.2, 0.3], b),
       c("crank_knob", [5.0, 8.4, -0.4], [6.0, 9.2, 0.4], b)]
    + pair("terminal", [2.4, 9.0, -2.5], [3.2, 9.6, -2.2], b) + pair("strap_loop", [3.6, 9.6, -0.5], [4.2, 10.6, 0.5], b),
    paint(33, ("handset_ear|handset_mouth|handset_grip", "metal", "#2a221c"), ("crank|terminal|hinge|latch|loop|cradle", "metal", "#6b6e70"),
          (".", "metal", "#3b2a20")), BAG)

b = "tornister"
add("de_tornister", "Tornister 34 backpack with cowhide flap", "#6d6b4f",
    [c("pack_body", [-4, 3, -1.6], [4, 12, 1.8], b), c("back_panel", [-4.1, 3, 1.8], [4.1, 12, 2.2], b),
     c("cowhide_flap", [-4.2, 6, -2.0], [4.2, 12.4, -1.6], b), c("flap_top", [-4.2, 12.0, -2.0], [4.2, 12.4, 1.8], b),
     c("flap_edge", [-4.25, 5.6, -2.05], [4.25, 6.1, -1.55], b), c("top_handle", [-1.2, 12.4, -0.4], [1.2, 13.0, 0.4], b)]
    + pair("strap", [2.0, 4.0, -2.2], [3.0, 12.6, -1.9], b) + pair("strap_buckle", [1.9, 4.6, -2.4], [3.1, 5.4, -2.1], b)
    + pair("d_ring", [4.0, 10.6, -0.4], [4.5, 11.6, 0.4], b) + pair("shoulder_strap", [1.6, 3.4, 2.2], [3.0, 12.0, 2.5], b),
    paint(34, ("cowhide|flap_top", "fur", "#8a6644"), ("strap|edge|handle|shoulder", "leather", "#3a2a1d"),
          ("buckle|d_ring", "metal", "#6b6e70"), (".", "cloth", "#6d6b4f")), BAG)

b = "bread_bag"
add("de_bread_bag", "Brotbeutel bread bag", "#7b7656",
    [c("bag_body", [-3.6, 4, -1.2], [3.6, 10, 1.2], b), c("bag_flap", [-3.7, 6.2, -1.5], [3.7, 10.2, -1.2], b),
     c("flap_edge", [-3.75, 6.0, -1.55], [3.75, 6.4, -1.15], b), c("bag_bottom_seam", [-3.7, 3.8, -1.3], [3.7, 4.2, 1.3], b)]
    + pair("flap_strap", [1.2, 5.0, -1.8], [2.0, 9.6, -1.5], b) + pair("strap_buckle", [1.1, 5.2, -2.0], [2.1, 5.8, -1.7], b)
    + pair("belt_loop", [1.0, 8.6, 1.2], [2.4, 10.4, 1.6], b) + pair("d_ring", [3.6, 9.4, -0.3], [4.1, 10.3, 0.3], b)
    + pair("bag_gusset", [3.6, 4.4, -0.9], [3.8, 9.6, 0.9], b),
    paint(36, ("strap|loop", "leather", "#2c2520"), ("buckle|d_ring", "metal", "#6b6e70"), (".", "cloth", "#7b7656")), BAG)

b = "pouches"
cubes = []
for k, x in enumerate([-2.7, 0, 2.7]):
    cubes += [c(f"pouch_{k}", [x - 1.2, 4.5, -1.0], [x + 1.2, 8.3, 1.0], b), c(f"flap_{k}", [x - 1.25, 7.0, -1.3], [x + 1.25, 8.6, 1.05], b),
              c(f"stud_{k}", [x - 0.25, 6.6, -1.5], [x + 0.25, 7.1, -1.3], b)]
cubes += [c("back_strap", [-4.1, 7.6, 1.0], [4.1, 8.6, 1.4], b), c("d_ring", [-0.4, 8.6, 0.6], [0.4, 9.6, 1.2], b), c("seam", [-4.0, 4.3, -1.05], [4.0, 4.6, 1.05], b)]
cubes += pair("belt_loop", [2.2, 6.2, 1.0], [3.4, 8.4, 1.6], b)
add("de_cartridge_pouches", "Patronentaschen three-cell cartridge pouches", "#262220", cubes,
    paint(37, ("stud|d_ring", "metal", "#6b6e70"), ("flap", "leather", "#1e1b19"), (".", "leather", "#262220")), BAG)

b = "canteen"
add("de_canteen", "Feldflasche canteen with felt cover and cup", "#8a6a4a",
    [c("body_core", [-2.4, 3.6, -1.3], [2.4, 9.4, 1.3], b), c("body_v", [-2.0, 3.2, -1.1], [2.0, 9.8, 1.1], b),
     c("body_h", [-2.7, 4.0, -1.0], [2.7, 9.0, 1.0], b), c("shoulder", [-1.6, 9.8, -0.9], [1.6, 10.4, 0.9], b),
     c("neck", [-0.7, 10.4, -0.7], [0.7, 11.2, 0.7], b), c("cap", [-0.8, 11.2, -0.8], [0.8, 11.8, 0.8], b),
     c("cup_body", [-2.3, 5.0, -2.6], [2.3, 8.6, -1.3], b), c("cup_rim", [-2.4, 8.3, -2.7], [2.4, 8.7, -1.3], b),
     c("cup_handle", [2.3, 6.0, -2.2], [2.8, 8.0, -1.7], b), c("strap_vertical", [-0.5, 3.0, -2.8], [0.5, 10.6, 1.4], b),
     c("strap_horizontal", [-2.8, 6.4, -2.8], [2.8, 7.2, 1.4], b), c("strap_buckle", [-0.7, 9.4, -2.9], [0.7, 10.0, -2.6], b),
     c("cover_seam", [-2.75, 3.9, -0.15], [2.75, 9.1, 0.15], b), c("cover_buttons", [-0.4, 9.0, 1.1], [0.4, 9.6, 1.4], b)],
    paint(31, ("cup", "metal", "#2b2b2a"), ("strap", "leather", "#2c2520"), ("buckle|cap|neck|buttons", "metal", "#6b6e70"),
          (".", "cloth", "#8a6a4a")), SMALL)

b = "spade"
add("de_field_spade", "Feldspaten fixed-handle entrenching spade", "#5b5e55",
    [c("handle", [-0.6, 0, -0.6], [0.6, 9.4, 0.6], b), c("handle_end_cap", [-0.75, -0.4, -0.75], [0.75, 0.2, 0.75], b),
     c("handle_band_upper", [-0.65, 7.2, -0.65], [0.65, 7.6, 0.65], b), c("handle_band_lower", [-0.65, 2.0, -0.65], [0.65, 2.4, 0.65], b),
     c("socket", [-0.8, 9.0, -0.6], [0.8, 11.0, 0.6], b), c("socket_rivet_front", [-0.25, 9.7, -0.75], [0.25, 10.2, -0.6], b),
     c("socket_rivet_back", [-0.25, 9.7, 0.6], [0.25, 10.2, 0.75], b), c("blade_main", [-2.6, 10.6, -0.3], [2.6, 15.0, 0.3], b),
     c("blade_tip", [-1.8, 15.0, -0.3], [1.8, 16.0, 0.3], b), c("blade_ridge", [-0.4, 10.8, -0.5], [0.4, 15.4, 0.5], b)]
    + pair("blade_shoulder", [1.0, 10.4, -0.35], [2.4, 10.8, 0.35], b) + pair("blade_edge", [2.6, 11.0, -0.25], [2.8, 14.6, 0.25], b),
    paint(38, ("^handle$|handle_band", "wood", "#a9844f"), ("end_cap|rivet", "metal", "#45464a"), (".", "metal", "#5b5e55")), TOOL)

b = "medical_bag"
add("de_medical_bag", "Sanitätstasche medical orderly's pouch", "#5a3b24",
    [c("bag_body", [-3.2, 4, -1.3], [3.2, 9, 1.3], b), c("bag_flap", [-3.3, 6.6, -1.6], [3.3, 9.3, 1.3], b),
     c("flap_edge", [-3.35, 6.3, -1.65], [3.35, 6.7, -1.25], b), c("flap_strap", [-0.5, 5.0, -1.9], [0.5, 9.0, -1.6], b),
     c("flap_buckle", [-0.7, 5.2, -2.1], [0.7, 5.9, -1.8], b), c("bottom_seam", [-3.3, 3.8, -1.4], [3.3, 4.2, 1.4], b),
     c("bandage_roll", [-1.8, 9.0, -0.6], [1.8, 9.9, 0.6], b), c("flap_stitching", [-3.35, 9.0, -1.65], [3.35, 9.35, 1.35], b)]
    + pair("belt_loop", [1.2, 6.8, 1.3], [2.4, 8.8, 1.7], b) + pair("d_ring", [3.2, 8.2, -0.3], [3.7, 9.1, 0.3], b)
    + pair("bag_corner", [2.9, 4.0, -1.4], [3.3, 4.4, 1.4], b),
    paint(39, ("bandage", "cloth", "#e8e2d0"), ("buckle|d_ring", "metal", "#6b6e70"), ("strap|loop|edge", "leather", "#3e2818"),
          (".", "leather", "#5a3b24")), BAG)

b = "holster"
add("de_pistol_holster", "Pistolentasche officer's pistol holster", "#3e2a1a",
    [c("holster_body", [-2.6, 5, -1.1], [2.0, 9.8, 1.1], b), c("holster_toe", [-1.8, 3.0, -0.9], [1.0, 5.0, 0.9], b),
     c("toe_cap", [-1.9, 2.7, -0.95], [1.1, 3.1, 0.95], b), c("grip_bulge", [-2.8, 8.2, -1.25], [0.6, 10.6, 1.25], b),
     c("flap", [-2.9, 9.0, -1.4], [2.2, 10.9, 1.2], b), c("flap_strap", [-0.4, 7.0, -1.6], [0.4, 9.6, -1.4], b),
     c("flap_stud", [-0.3, 7.0, -1.8], [0.3, 7.5, -1.6], b), c("magazine_pocket", [2.0, 5.6, -0.7], [2.8, 8.8, 0.7], b),
     c("mag_pocket_flap", [1.95, 8.2, -0.75], [2.9, 9.0, 0.75], b), c("seam", [-2.65, 4.8, -0.15], [2.05, 9.8, 0.15], b),
     c("belt_loop_upper", [-1.6, 8.0, 1.1], [1.0, 9.6, 1.5], b), c("belt_loop_lower", [-1.6, 5.6, 1.1], [1.0, 7.0, 1.5], b),
     c("d_ring", [-3.0, 9.6, -0.3], [-2.6, 10.4, 0.3], b), c("pull_strap", [-2.7, 5.4, -0.4], [-2.4, 8.2, 0.4], b)],
    paint(40, ("stud|d_ring", "metal", "#6b6e70"), ("flap|strap", "leather", "#33220f"), (".", "leather", "#3e2a1a")), BAG)

b = "pick"
add("de_mining_pick", "Doppelkeilhaue miner's double pick", "#4a4c4e",
    [c("handle", [-0.6, 0, -0.6], [0.6, 12.4, 0.6], b), c("handle_end", [-0.7, -0.3, -0.7], [0.7, 0.3, 0.7], b),
     c("handle_band_upper", [-0.65, 10.0, -0.65], [0.65, 10.4, 0.65], b), c("handle_band_lower", [-0.65, 2.4, -0.65], [0.65, 2.8, 0.65], b),
     c("eye", [-1.1, 11.6, -0.9], [1.1, 14.0, 0.9], b), c("wedge", [-0.3, 13.9, -0.4], [0.3, 14.3, 0.4], b)]
    + pair("arm_inner", [1.1, 12.0, -0.7], [3.4, 13.6, 0.7], b) + pair("arm_outer", [3.4, 11.6, -0.55], [5.4, 13.0, 0.55], b)
    + pair("point", [5.4, 11.0, -0.4], [6.6, 12.2, 0.4], b) + pair("arm_bevel", [1.1, 13.6, -0.5], [3.0, 13.9, 0.5], b),
    paint(41, ("^handle$|handle_band", "wood", "#9a7448"), ("point", "metal", "#7a7c7e"), (".", "metal", "#4a4c4e")), TOOL)

b = "toolkit"
add("de_weapon_toolkit", "Reinigungsgerät rifle cleaning kit", "#3f4337",
    [c("tin_base", [-3.0, 4, -1.8], [3.0, 5.2, 1.8], b), c("tin_lid", [-3.1, 5.2, -1.9], [3.1, 5.8, 1.9], b),
     c("tin_rim", [-3.05, 5.0, -1.85], [3.05, 5.3, 1.85], b), c("lid_hinge", [-2.6, 5.0, 1.8], [2.6, 5.6, 2.1], b),
     c("lid_latch", [-0.5, 4.6, -2.1], [0.5, 5.7, -1.8], b), c("oil_bottle", [3.4, 4, -0.8], [4.8, 7.0, 0.8], b),
     c("oil_cap", [3.6, 7.0, -0.5], [4.6, 7.8, 0.5], b), c("brush_handle", [-4.6, 4, 0.2], [-4.0, 4.5, 3.4], b),
     c("brush_head", [-4.8, 3.9, 3.4], [-3.8, 4.8, 4.6], b), c("cloth_roll", [-2.4, 5.8, -0.8], [0.6, 6.6, 0.4], b)]
    + [c(f"chain_link_{k}", [-3.8 + k * 1.1, 4.0, -3.4 + (k % 2) * 0.2], [-3.0 + k * 1.1, 4.4, -2.6 + (k % 2) * 0.2], b) for k in range(5)],
    paint(42, ("chain|latch|hinge|cap", "metal", "#6b6e70"), ("oil_bottle", "metal", "#2e3a2a"), ("cloth", "cloth", "#d8cfb0"),
          ("brush_head", "fur", "#3a2e22"), ("brush_handle", "wood", "#8a6a3a"), (".", "metal", "#3f4337")), SMALL)

for s in S:
    (OUT / f"{s['id']}.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
print(" ".join(s["id"] for s in S))
