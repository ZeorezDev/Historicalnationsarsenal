"""1930s German cars at 1:1 scale from one parametric body: separate front wings, running boards, upright or
rounded radiator, closed saloon (2 or 4 doors) or open tourer body.

Usage: python -I gen_de_car.py <variant>     variants: see CARS below
Dimensions are listed per car with their source in HISTORICAL_REFERENCES.md ("German ground vehicles").
MTS axes: +Z front, +Y up, +X vehicle left (the driver sits on the left); origin on the ground between the axles.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb import Spec

BASE = {
    # Mercedes-Benz 170 V (W 136) saloon: wb 2.845 m, 4.27 x 1.57 x 1.56 m, 5.25-16 tyres, from 1936
    "mb170v": dict(id="de_mb_170v", wb=2.845, front=1.97, rear=-2.03, trk=0.66, r=0.335, ww=0.785, hw=0.68,
                   bw=0.34, by=1.04, belt=1.00, top=1.56, zc=0.48, floor=0.30, rake=0.22, body="saloon4",
                   d0=0.38, zB=-0.50, zC=-1.07, zr=-1.25, ylow=0.80, grille="upright", lamps="bracket",
                   spare="rear", chrome=True, paint="#1d1f22",
                   subject="1936 Mercedes-Benz 170 V W136 four-door saloon: upright radiator grille with chrome "
                           "surround, long bonnet with vertical louvres, separate flowing front wings with "
                           "running boards, bowl headlights on a bar beside the grille, fastback rear with the "
                           "spare wheel on the boot lid, black"),
    # Opel Olympia OL 38: wb 2.43 m, about 4.0 x 1.5 x 1.5 m, 5.00-16 tyres, 1937-1940
    "olympia": dict(id="de_opel_olympia", wb=2.43, front=1.80, rear=-2.15, trk=0.60, r=0.33, ww=0.75, hw=0.66,
                    bw=0.31, by=0.98, belt=0.94, top=1.50, zc=0.55, floor=0.28, rake=0.32, body="saloon2",
                    d0=0.45, zB=-0.62, zC=-0.88, zr=-1.00, ylow=0.72, grille="rounded", lamps="wing",
                    spare=None, chrome=True, paint="#38404c",
                    subject="1938 Opel Olympia OL38 two-door saloon with unitary steel body: rounded nose with a "
                            "narrow vertical-bar grille, headlights on the front wings, short running boards, "
                            "smooth fastback rear, dark blue-grey"),
    # Mercedes-Benz 770 (W 150) open tourer: wb 3.88 m, about 6.0 x 2.07 m, from 1938
    "mb770": dict(id="de_mb_770", wb=3.88, front=2.74, rear=-3.20, trk=0.78, r=0.385, ww=1.035, hw=0.90,
                  bw=0.46, by=1.30, belt=1.22, top=1.72, zc=0.80, floor=0.40, rake=0.10, body="tourer",
                  d0=0.30, zB=-0.62, zC=-1.45, zr=-1.70, ylow=0.95, grille="upright", lamps="bracket",
                  spare="wings", chrome=True, hood="folded", paint="#161b25",
                  subject="1938 Mercedes-Benz 770 W150 large open touring car: very long bonnet, tall upright "
                          "chrome radiator, sweeping front wings with spare wheels set into them behind the front "
                          "wheels, four doors, folded hood at the rear, dark blue"),
    # Horch 901 (Kfz. 15) medium cross-country car: wb 3.10 m, 4.70 x 1.86 x 2.07 m
    "horch901": dict(id="de_horch_901", wb=3.10, front=2.25, rear=-2.40, trk=0.73, r=0.375, ww=0.93, hw=0.85,
                     bw=0.40, by=1.30, belt=1.28, top=1.80, zc=0.85, floor=0.48, rake=0.06, body="tourer",
                     d0=0.28, zB=-0.51, zC=-1.12, zr=-1.30, ylow=1.00, grille="flat", lamps="bracket",
                     spare="sides", chrome=False, hood="up", paint="#4a4f4c",
                     subject="1937 Horch 901 Kfz. 15 German medium cross-country car: flat mesh radiator front, "
                             "long bonnet, open four-door body with canvas hood up, spare wheels against the "
                             "body sides behind the front wings, dark grey"),
}
VARIANTS = {
    **{k: (k, {}) for k in BASE},
    "mb170v_taxi": ("mb170v", dict(id="de_mb_170v_taxi", sign="taxi", subject_add=", taxi with roof sign")),
    "mb170v_police": ("mb170v", dict(id="de_mb_170v_police", sign="police", paint="#34402f",
                                     subject_add=", police car in dark green with a roof sign")),
}

V = sys.argv[1] if len(sys.argv) > 1 else "mb170v"
base, extra = VARIANTS[V]
C = dict(BASE[base], **extra)
C.setdefault("sign", None)
C.setdefault("hood", None)
if "subject_add" in C:
    C["subject"] += C["subject_add"]

FA, RA = C["wb"] / 2, -C["wb"] / 2
r, trk, ww, hw, bw = C["r"], C["trk"], C["ww"], C["hw"], C["bw"]
by, belt, top, fl = C["by"], C["belt"], C["top"], C["floor"]
zc, zA = C["zc"], C["zc"] - 0.10
zg = C["front"] - 0.12                      # grille face
REAR = C["rear"]
OPEN = C["body"] == "tourer"
DOORS = [("l", C["d0"], C["zB"])] if C["body"] == "saloon2" else [("fl", C["d0"], C["zB"]), ("rl", C["zB"] - 0.06, C["zC"])]
ZQ = C["zB"] if C["body"] == "saloon2" else C["zC"]   # front edge of the fixed rear side panel
yc = 2 * r + 0.08                           # wing crown height
rb = fl + 0.10                              # running board top
CHROME = "#b9bcbd" if C["chrome"] else "#5a5c58"

S = Spec(C["id"], C["subject"],
         {"paint": C["paint"], "chrome": CHROME, "tyre": "#232323", "glass": "#a9bcc4", "seat": "#3b3631",
          "lens": "#e9e3c4", "canvas": "#5f604f"},
         ["radiator grille bars", "bonnet louvres", "running boards"])
b = S.box

# ================================================================ groups
for d, z0, z1 in DOORS:
    S.group(f"$door_{d}", [hw, (fl + belt) / 2, z0])
    S.group(f"$door_{d[:-1]}r", [-hw, (fl + belt) / 2, z0])
swy = belt + 0.02
S.group("$steering_wheel", [0.36 * hw / 0.68, swy, zA - 0.30], [35, 0, 0])
if C["lamps"] == "wing":
    HL = [(s, x * (trk + 0.02), yc + 0.10, FA + 0.30) for s, x in (("l", 1), ("r", -1))]
else:
    HL = [(s, x * (bw + 0.16), by - 0.10, zg - 0.08) for s, x in (("l", 1), ("r", -1))]
for s, x, y, z in HL:
    S.group(f"&headlight_{s}", [x, y, z])
TLY = (C["ylow"] if not OPEN else belt) - 0.12
for s, x in (("l", 1), ("r", -1)):
    S.group(f"&taillight_{s}", [x * (ww - 0.10), rb + 0.30, RA - r - 0.20])
if OPEN and C["hood"] == "up":
    S.group("top", [0, top, zA - 0.8])

# ================================================================ pass 1: masses
# ---- chassis and floor
b("floor_pan", -hw + 0.04, hw - 0.04, fl - 0.06, fl, REAR + 0.10, zc)
b("frame_rail_l", bw - 0.12, bw - 0.04, fl - 0.18, fl - 0.06, REAR + 0.20, zg - 0.06, mirror=True)
b("axle_front", -trk + 0.08, trk - 0.08, r - 0.05, r + 0.05, FA - 0.05, FA + 0.05)
b("axle_rear", -trk + 0.08, trk - 0.08, r - 0.06, r + 0.06, RA - 0.06, RA + 0.06)
b("diff_rear", -0.13, 0.13, r - 0.12, r + 0.12, RA - 0.14, RA + 0.14)
b("axle_link_front_l", bw - 0.12, bw - 0.04, r + 0.05, fl - 0.18, FA - 0.04, FA + 0.04, mirror=True)
b("axle_link_rear_l", bw - 0.12, bw - 0.04, r + 0.06, fl - 0.18, RA - 0.04, RA + 0.04, mirror=True)
b("prop_shaft", -0.04, 0.04, r + 0.02, r + 0.10, RA + 0.14, zc)
# ---- bonnet and radiator
b("engine_block", -bw + 0.04, bw - 0.04, fl - 0.04, by - 0.45, zc + 0.10, zg - 0.25)
b("bonnet_side_l", bw - 0.04, bw, by - 0.48, by - 0.08, zc, zg - 0.05, mirror=True)
b("bonnet_top", -bw + 0.10, bw - 0.10, by - 0.05, by, zc, zg - (0.25 if C["grille"] == "rounded" else 0.05))
S.slope_x("bonnet_shoulder_l", bw - 0.10, by - 0.01, bw - 0.01, by - 0.09, zc, zg - 0.05, t=0.04, mirror=True)
if C["grille"] == "rounded":
    S.slope("bonnet_nose", -bw + 0.10, bw - 0.10, zg - 0.25, by - 0.025, zg - 0.02, by - 0.16)
    gy1, gw = by - 0.15, bw * 0.55
else:
    gy1, gw = by + 0.03, bw * (0.92 if C["grille"] == "flat" else 0.85)
b("radiator_shell", -gw, gw, fl + 0.10, gy1, zg - 0.06, zg + 0.02)
b("radiator_core", -gw + 0.05, gw - 0.05, fl + 0.16, gy1 - 0.06, zg - 0.10, zg - 0.06)
b("radiator_apron", -bw, bw, fl + 0.06, fl + 0.14, zg - 0.30, zg)
b("scuttle", -hw + 0.02, hw - 0.02, by - 0.40, belt if not OPEN else belt - 0.02, zA, zc + 0.02)
# ---- front wings, aprons, running boards, rear wings
ztip = min(FA + r + 0.30, C["front"] - 0.10)
S.slope("wing_front_l", trk - 0.12, ww, ztip, r + 0.22, FA + 0.30, yc, mirror=True)
b("wing_crown_l", trk - 0.12, ww, yc - 0.03, yc + 0.01, FA - 0.30, FA + 0.30, mirror=True)
S.slope("wing_back_l", trk - 0.12, ww, FA - 0.30, yc, FA - r - 0.25, rb + 0.02, mirror=True)
if yc > by - 0.40:
    b("wing_apron_l", trk - 0.14, trk - 0.10, by - 0.48, yc, zc, zg - 0.30, mirror=True)
b("splash_plate_l", bw - 0.01, trk - 0.10, by - 0.48, by - 0.44, zc, zg - 0.30, mirror=True)
b("inner_apron_l", bw - 0.04, bw, fl - 0.04, by - 0.47, zc, zg - 0.06, mirror=True)
b("running_board_l", hw - 0.06, ww - 0.02, rb - 0.04, rb, RA + r + 0.15, FA - r - 0.30, mirror=True)
b("rb_bracket_l", hw - 0.10, hw - 0.04, fl - 0.04, rb - 0.04, -0.05, 0.05, mirror=True)
S.slope("wing_rear_front_l", hw - 0.04, ww - 0.03, RA + r + 0.25, rb - 0.02, RA + 0.28, yc - 0.02, mirror=True)
b("wing_rear_crown_l", hw - 0.04, ww - 0.03, yc - 0.05, yc - 0.01, RA - 0.28, RA + 0.28, mirror=True)
S.slope("wing_rear_back_l", hw - 0.04, ww - 0.03, RA - 0.28, yc - 0.02, RA - r - 0.32, r + 0.18, mirror=True)
# ---- body sides (fixed parts) and sills
b("sill_l", hw - 0.06, hw, fl - 0.04, fl + 0.08, C["zC"], C["d0"], mirror=True)
b("cowl_side_l", hw - 0.04, hw, fl + 0.04, belt, C["d0"], zc, mirror=True)
b("quarter_l", hw - 0.04, hw, fl + 0.04, belt, REAR + 0.08, ZQ, mirror=True)
b("bumper_front", -ww + 0.05, ww - 0.05, fl + 0.02, fl + 0.12, C["front"] - 0.08, C["front"])
b("bumper_iron_front_l", bw - 0.12, bw - 0.04, fl + 0.02, fl + 0.10, zg - 0.10, C["front"] - 0.08, mirror=True)
b("bumper_rear", -ww + 0.05, ww - 0.05, fl + 0.02, fl + 0.12, REAR - 0.04, REAR + 0.04)
b("bumper_iron_rear_l", bw - 0.12, bw - 0.04, fl + 0.02, fl + 0.10, REAR + 0.04, REAR + 0.24, mirror=True)

# ---- doors (lower panel; saloons add window frames and glass below)
for d, z0, z1 in DOORS:
    for side, sx in ((d, 1), (d[:-1] + "r", -1)):
        g = f"$door_{side}"
        b(f"door_panel_{side}", sx * (hw - 0.04), sx * hw, fl + 0.06, belt, z1, z0, parent=g)
if C["body"] != "saloon2":
    # B-post between front and rear doors, sill to waist (saloons continue it as the B-pillar above)
    b("b_post_l", hw - 0.035, hw - 0.002, fl + 0.04, belt, C["zB"] - 0.058, C["zB"] - 0.002, mirror=True)

if not OPEN:
    # ---- closed saloon: pillars, roof, fastback
    zt = zA - C["rake"]                       # roof front edge
    zr, yl = C["zr"], C["ylow"]
    S.slope("a_pillar_l", hw - 0.05, hw, zA, belt, zt, top - 0.06, t=0.05, mirror=True)
    b("roof", -hw + 0.08, hw - 0.08, top - 0.05, top, zr, zt)
    S.slope_x("roof_edge_l", hw - 0.09, top - 0.02, hw, top - 0.11, zr, zt, t=0.05, mirror=True)
    b("b_pillar_l", hw - 0.05, hw, belt, top - 0.08, C["zB"] - 0.06, C["zB"], mirror=True)
    b("c_pillar_l", hw - 0.05, hw, belt, top - 0.08, zr, zr + 0.06, mirror=True)
    b("quarter_sill_l", hw - 0.05, hw, belt - 0.02, belt + 0.03, zr, ZQ, mirror=True)
    b("roof_rail_l", hw - 0.05, hw, top - 0.11, top - 0.06, zr, zt, mirror=True)
    S.slope("fastback", -hw + 0.04, hw - 0.04, zr, top - 0.02, REAR + 0.04, yl)
    b("rear_panel", -hw + 0.04, hw - 0.04, fl + 0.04, yl, REAR + 0.04, REAR + 0.10)
    # fastback side: solid panel under the slope, down to the waist (below it the quarter panel)
    S.slope_fill("fastback_side", hw - 0.05, hw, zr + 0.02, top - 0.04, REAR + 0.06, yl, belt - 0.02, steps=8,
                 mirror=True)
    b("rear_shelf", -hw + 0.06, hw - 0.06, belt - 0.04, belt, REAR + 0.10, zr)
else:
    # ---- open tourer: windscreen frame, rear deck, hood
    b("ws_post_l", hw - 0.10, hw - 0.04, belt, top, zA - 0.04, zA, mirror=True)
    b("ws_header", -hw + 0.04, hw - 0.04, top - 0.05, top, zA - 0.04, zA)
    b("ws_base", -hw + 0.04, hw - 0.04, belt - 0.02, belt + 0.04, zA - 0.06, zA)
    zd = C["zr"]                                # front of the rear deck (behind the rear seat)
    b("rear_deck", -hw + 0.04, hw - 0.04, belt - 0.05, belt, zd - 0.30, zd)
    S.slope("rear_deck_slope", -hw + 0.04, hw - 0.04, zd - 0.30, belt - 0.025, REAR + 0.06, C["ylow"])
    b("rear_panel", -hw + 0.04, hw - 0.04, fl + 0.04, C["ylow"], REAR + 0.04, REAR + 0.10)
    b("body_top_rail_l", hw - 0.06, hw, belt - 0.03, belt + 0.01, REAR + 0.10, zA, mirror=True)
    b("seat_divider", -hw + 0.04, hw - 0.04, fl, belt - 0.10, C["zB"] - 0.20, C["zB"] - 0.14)
    if C["hood"] == "folded":
        b("hood_folded", -hw + 0.10, hw - 0.10, belt, belt + 0.26, zd - 0.45, zd - 0.05)
        S.slope("hood_cover", -hw + 0.10, hw - 0.10, zd - 0.05, belt + 0.26, zd - 0.55, belt + 0.12, t=0.03)
    else:
        b("top_canvas", -hw + 0.02, hw - 0.02, 2.00, 2.05, zd - 0.10, zA - 0.06, parent="top")
        S.slope_x("top_edge_l", hw - 0.10, 2.03, hw + 0.01, 1.95, zd - 0.10, zA - 0.06, t=0.04, parent="top",
                  mirror=True)
        b("top_rear", -hw + 0.02, hw - 0.02, belt, 2.00, zd - 0.14, zd - 0.10, parent="top")
        b("top_side_rear_l", hw - 0.02, hw + 0.01, belt + 0.25, 1.96, zd - 0.10, C["zC"], parent="top", mirror=True)
        b("top_front", -hw + 0.02, hw - 0.02, top - 0.02, 2.02, zA - 0.08, zA - 0.04, parent="top")

# ================================================================ details
S.details()
# radiator grille
if C["grille"] == "flat":
    S.ribs("grille_mesh", -gw + 0.05, gw - 0.05, fl + 0.18, gy1 - 0.08, zg + 0.02, zg + 0.03, 6, axis="y")
    S.ribs("grille_bar", -gw + 0.05, gw - 0.05, fl + 0.18, gy1 - 0.08, zg + 0.03, zg + 0.04, 8, axis="x")
else:
    S.ribs("grille_bar", -gw + 0.04, gw - 0.04, fl + 0.16, gy1 - 0.05, zg + 0.02, zg + 0.035, 9, axis="x")
    b("grille_surround_top", -gw, gw, gy1 - 0.03, gy1, zg + 0.02, zg + 0.04)
    if C["chrome"]:
        b("radiator_emblem", -0.03, 0.03, gy1, gy1 + 0.08, zg - 0.02, zg + 0.02)
if C["grille"] != "rounded":
    b("radiator_cap", -0.03, 0.03, by, by + 0.03, zg - 0.10, zg - 0.04)
S.ribs("louvre", bw, bw + 0.012, by - 0.40, by - 0.14, zc + 0.20, zc + 0.20 + min(0.7, (zg - zc) * 0.5), 7,
       axis="z", mirror=True)
b("bonnet_hinge", -0.015, 0.015, by, by + 0.02, zc, zg - 0.05 - (0.20 if C["grille"] == "rounded" else 0))
b("bonnet_catch_l", bw, bw + 0.02, by - 0.30, by - 0.24, zg - 0.30, zg - 0.24, mirror=True)
# headlights
if C["lamps"] == "bracket":
    b("lamp_bar", -(bw + 0.16), bw + 0.16, by - 0.32, by - 0.28, zg - 0.12, zg - 0.08)
    b("lamp_stem_l", bw + 0.14, bw + 0.18, by - 0.28, by - 0.18, zg - 0.12, zg - 0.08, mirror=True)
for s, x, y, z in HL:
    S.cylinder(f"headlight_{s}", [x, y, z], 0.10, 0.14, "z", 12, "body")
    S.cylinder(f"headlight_lens_{s}", [x, y, z + 0.075], 0.085, 0.01, "z", 12, f"&headlight_{s}")
b("horn_l", bw, bw + 0.06, by - 0.42, by - 0.36, zg - 0.20, zg - 0.10, mirror=True)
b("fog_bar_front", -0.20, 0.20, fl + 0.12, fl + 0.14, C["front"] - 0.06, C["front"] - 0.04)
b("plate_front", -0.24, 0.24, fl + 0.12, fl + 0.22, C["front"] - 0.05, C["front"] - 0.03)
b("plate_rear", -0.24, 0.24, fl + 0.14, fl + 0.28, REAR + 0.01, REAR + 0.04)
for s, sx in (("l", 1), ("r", -1)):
    b(f"taillight_{s}", sx * (ww - 0.14), sx * (ww - 0.06), rb + 0.26, rb + 0.34, RA - r - 0.24, RA - r - 0.16,
      parent=f"&taillight_{s}")
b("taillight_stem_l", ww - 0.12, ww - 0.08, yc - 0.20, rb + 0.26, RA - r - 0.22, RA - r - 0.18, mirror=True)
b("wing_bead_l", ww - 0.02, ww + 0.005, yc - 0.03, yc + 0.01, FA - 0.30, FA + 0.30, mirror=True)
S.ribs("rb_tread", hw - 0.02, ww - 0.04, rb, rb + 0.01, RA + r + 0.20, FA - r - 0.20, 5, axis="x")
S.ribs("rb_tread_r", -ww + 0.04, -hw + 0.02, rb, rb + 0.01, RA + r + 0.20, FA - r - 0.20, 5, axis="x")
b("exhaust_pipe", -bw - 0.02, -bw + 0.04, fl - 0.16, fl - 0.10, REAR + 0.20, zc)
S.cylinder("exhaust_tip", [-bw + 0.01, fl - 0.13, REAR + 0.16], 0.035, 0.10, "z", 8, "body")
# doors: handles, window frames and glass
for d, z0, z1 in DOORS:
    for side, sx in ((d, 1), (d[:-1] + "r", -1)):
        g = f"$door_{side}"
        b(f"door_handle_{side}", sx * hw, sx * (hw + 0.02), belt - 0.12, belt - 0.09, z1 + 0.04, z1 + 0.14, parent=g)
        b(f"door_hinge_{side}", sx * hw, sx * (hw + 0.015), belt - 0.25, belt - 0.15, z0 - 0.06, z0 - 0.01, parent=g)
        if not OPEN:
            zf = z0 - (C["rake"] * 0.6 if side in ("fl", "fr", "l", "r") else 0.0)
            b(f"door_frame_top_{side}", sx * (hw - 0.04), sx * hw, top - 0.13, top - 0.08, z1 + 0.01, zf, parent=g)
            b(f"door_frame_rear_{side}", sx * (hw - 0.04), sx * hw, belt, top - 0.13, z1, z1 + 0.05, parent=g)
            b(f"door_glass_{side}", sx * (hw - 0.03), sx * (hw - 0.02), belt, top - 0.13, z1 + 0.05, zf, parent=g)
            if side in ("fl", "fr", "l", "r"):
                # quarter-light: fills the triangle between the glass edge and the raked A-pillar, in 5 bands
                H = top - 0.06 - belt
                for k in range(5):
                    ya_, yb_ = belt + H * k / 5, belt + H * (k + 1) / 5
                    zp = zA - C["rake"] * min(yb_ - belt, top - 0.13 - belt) / H + 0.03
                    if zp > zf + 0.005:
                        b(f"door_glass_vent_{side}_{k}", sx * (hw - 0.03), sx * (hw - 0.02), ya_,
                          min(yb_, top - 0.13), zf - 0.01, zp, parent=g)
                b(f"door_frame_vent_{side}", sx * (hw - 0.04), sx * hw, belt, top - 0.13, zf - 0.02, zf + 0.01,
                  parent=g)
if not OPEN:
    zt = zA - C["rake"]
    S.slope("windscreen", -hw + 0.05, hw - 0.05, zA, belt + 0.01, zt, top - 0.07, t=0.02)
    b("ws_divider", -0.015, 0.015, belt, top - 0.07, zt + 0.02, zA, rot=None)
    yl = C["ylow"]
    zr = C["zr"]
    S.slope("rear_window", -0.30, 0.30, zr - 0.05, top - 0.02 + 0.03, zr - 0.35, top - 0.02 + 0.03
            - 0.30 * (top - 0.02 - yl) / (zr - REAR - 0.04), t=0.01)
    b("quarter_glass_l", hw - 0.03, hw - 0.02, belt, top - 0.10, zr + 0.05, ZQ + 0.005, mirror=True)
    if C["body"] == "saloon2":
        b("quarter_frame_l", hw - 0.05, hw, belt, top - 0.08, C["zC"] - 0.03, C["zC"], mirror=True)
    b("boot_handle", -0.06, 0.06, yl - 0.10, yl - 0.07, REAR + 0.09, REAR + 0.11)
    b("rain_gutter_l", hw, hw + 0.012, top - 0.12, top - 0.10, zr, zt, mirror=True)
    b("roof_vent", -0.20, 0.20, top, top + 0.015, zt - 0.40, zt - 0.20)
    b("wiper_l", 0.08, 0.40, belt + 0.02, belt + 0.035, zA - 0.01, zA + 0.01, mirror=True)
else:
    b("windscreen_glass", -hw + 0.10, hw - 0.10, belt + 0.04, top - 0.05, zA - 0.03, zA - 0.02)
    b("ws_bracket_l", hw - 0.10, hw - 0.04, belt - 0.15, belt, zA - 0.08, zA - 0.02, mirror=True)
    b("grab_handle_l", hw - 0.05, hw - 0.02, belt, belt + 0.10, C["zB"] - 0.14, C["zB"] - 0.10, mirror=True)
    if C["hood"] == "up":
        for i, z in enumerate((zA - 0.70, C["zB"] - 0.20, C["zr"] + 0.20)):
            b(f"top_bow_{i}", -hw + 0.02, hw - 0.02, 2.05, 2.07, z - 0.03, z + 0.03, parent="top")
        b("top_window_rear", -0.30, 0.30, 1.55, 1.80, C["zr"] - 0.15, C["zr"] - 0.14, parent="top")
        b("top_strap_l", hw - 0.02, hw + 0.02, belt - 0.10, belt + 0.25, C["zr"] - 0.12, C["zr"] - 0.08, mirror=True)
    else:
        b("hood_strap_l", hw - 0.14, hw - 0.10, belt + 0.10, belt + 0.27, C["zr"] - 0.30, C["zr"] - 0.26, mirror=True)
        b("trunk_rack", -hw + 0.20, hw - 0.20, fl + 0.20, fl + 0.24, REAR - 0.20, REAR + 0.04)
        b("trunk_rack_arm_l", hw - 0.24, hw - 0.20, fl + 0.20, C["ylow"] - 0.05, REAR - 0.02, REAR + 0.04, mirror=True)
# interior (benches, dash, steering)
ZRB = C["zr"] if OPEN else C["zC"] - 0.30          # back of the rear bench
b("rear_bench", -hw + 0.08, hw - 0.08, fl + 0.06, fl + 0.36, ZRB + 0.10, ZRB + 0.60)
b("rear_bench_back", -hw + 0.08, hw - 0.08, fl + 0.36, belt - 0.02, ZRB + 0.02, ZRB + 0.14)
b("front_bench", -hw + 0.08, hw - 0.08, fl + 0.06, fl + 0.36, zA - 0.95, zA - 0.45)
b("front_bench_back", -hw + 0.08, hw - 0.08, fl + 0.36, belt + (0.05 if not OPEN else -0.02), zA - 1.02, zA - 0.92)
b("dash", -hw + 0.06, hw - 0.06, belt - 0.22, belt - 0.02, zA - 0.08, zA)
b("instrument_panel", 0.10, 0.40, belt - 0.18, belt - 0.06, zA - 0.09, zA - 0.08)
b("steering_column", 0.36 * hw / 0.68 - 0.02, 0.36 * hw / 0.68 + 0.02, fl + 0.20, swy, zA - 0.30, zA - 0.08,
  rot=[-35, 0, 0], origin=[0.36 * hw / 0.68, (fl + swy) / 2 + 0.1, zA - 0.20])
b("gear_lever", 0.02, 0.05, fl, fl + 0.40, zA - 0.40, zA - 0.37)
S.cylinder("steering_rim", [0.36 * hw / 0.68, swy, zA - 0.30], 0.19, 0.03, "z", 16, "$steering_wheel", inner=0.165)
S.cylinder("steering_hub", [0.36 * hw / 0.68, swy, zA - 0.30], 0.045, 0.05, "z", 8, "$steering_wheel")
# spare wheels
if C["spare"] == "rear":
    S.cylinder("spare_tyre", [0, r + 0.20, REAR - 0.04], r - 0.01, 0.15, "z", 16, "body", inner=r - 0.13)
    S.cylinder("spare_cover", [0, r + 0.20, REAR - 0.04], r - 0.12, 0.13, "z", 12, "body")
elif C["spare"] in ("wings", "sides"):
    zs = FA - r - 0.40 if C["spare"] == "wings" else C["d0"] + r + 0.04
    S.cylinder("spare_tyre_l", [hw + 0.09, r + 0.24, zs], r - 0.01, 0.15, "x", 16, "body", inner=r - 0.13,
               mirror=True)
    S.cylinder("spare_hub_l", [hw + 0.09, r + 0.24, zs], r - 0.12, 0.19, "x", 12, "body", mirror=True)
# roof sign (taxi / police)
if C["sign"] and not OPEN:
    zt = zA - C["rake"]
    b("roof_sign", -0.22, 0.22, top, top + 0.16, zt - 0.40, zt - 0.32)
    b("roof_sign_foot", -0.12, 0.12, top - 0.01, top + 0.02, zt - 0.42, zt - 0.30)
    if C["sign"] == "taxi":
        b("taxi_band_l", hw, hw + 0.006, belt - 0.08, belt - 0.03, REAR + 0.20, C["d0"] - 0.02, mirror=True)

P = C["paint"]
S.write([
    {"match": "glass|windscreen|rear_window", "material": "glass", "color": "#a9bcc4"},
    {"match": "lens", "material": "emissive", "color": "#e9e3c4"},
    {"match": "taillight_(l|r|left|right)$", "material": "glass", "color": "#7a1f1a"},
    {"match": "tyre", "material": "rubber", "color": "#232323"},
    {"match": "top_|hood", "material": "cloth", "color": "#5f604f" if C["hood"] == "up" else "#2a2724"},
    {"match": "bench|seat_divider", "material": "leather", "color": "#4a3a2c" if C["chrome"] else "#3b3631"},
    {"match": "steering_rim|steering_hub|gear_lever", "material": "plastic", "color": "#1d1b19"},
    {"match": "plate_", "material": "matte", "color": "#d9d5c7"},
    {"match": "roof_sign$", "material": "matte", "color": "#e3d9a8" if C["sign"] == "taxi" else "#d9d5c7"},
    {"match": "taxi_band", "material": "matte", "color": "#d8c34a"},
    {"match": "instrument", "material": "matte", "color": "#1a1a1a"},
    {"match": "rb_tread", "material": "rubber", "color": "#2a2a2a"},
    {"match": "grille|radiator_shell|surround|emblem|bumper_front$|bumper_rear$|lamp_bar|lamp_stem|headlight_(l|r|"
              "left|right)$|horn|handle|wiper|radiator_cap|spare_cover|spare_hub|hinge|rain_gutter|exhaust_tip|"
              "fog_bar", "material": "metal", "color": CHROME},
    {"match": "frame_rail|axle|diff|prop_shaft|engine|exhaust|bumper_iron|bracket|catch|mount|ws_post|ws_header|"
              "ws_base|rack|strap|radiator_core|floor|column|rb_bracket|bow|link", "material": "metal",
     "color": "#4c4e4b"},
    {"match": ".*", "material": "metal", "color": P,
     "pattern": [{"type": "speckle", "color": P, "density": 0.0}]},
])
