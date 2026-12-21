"""Blockbench MCP specs for the Soviet and Lend-Lease trucks at 1:1 scale (MTS axes: +Z front, +Y up, +X vehicle left).

Origin on the ground midway between the front axle and the rear axle (or the centre of the rear bogie).
Every truck writes a `layout` block (wheels, seats, crates, lights, collision boxes) that the MTS definition reads,
so the definition can never drift away from the model.

Front ends:
  pre   - 1930s bonneted trucks (GAZ-AA family, ZIS-5 family, YaG): narrow bonnet, separate mudguards
  post  - postwar trucks (GAZ-51, GAZ-63, ZIS-150, ZIS-151): wide grille, full mudguards, rounded steel cab
  stude - Studebaker US6 (Lend-Lease): flat-topped mudguards, upright mesh grille, rounded cab
Bodies: cargo (optional canvas tilt and troop benches), tanker, fire, ambulance, workshop.

Usage: python -I gen_su_trucks.py [id ...]
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb_su import Spec

G4BO = "#4a5232"     # Soviet 4BO protective green
TRUCKS = {
    # GAZ-AA (1932-1950): 1.5 t 4x2, 5.335 x 2.03 x 1.97 m, wb 3.44 m, track 1.405/1.600 m, 6.50-20 singles
    "su_gaz_aa": dict(
        wb=3.44, bogie=0, r=0.43, trk=0.70, rear_x=0.80, duals=None, front=2.57, rear=-2.765,
        style="pre", grille="aa", fenders="curved", lamps=2, hw=0.80, bw=0.36, by=1.46, g=0.62, bon=1.15,
        cab=1.20, roof=1.97, W=1.015, bedfloor=1.10, bedh=0.45, body="cargo", wood=False, paint=G4BO,
        wheel="su_wheel_gaz_truck",
        subject="1936 GAZ-AA Soviet 1.5-ton 4x2 cargo truck: narrow louvred bonnet, rounded-top radiator shell with "
                "vertical bars, arched separate front mudguards with headlights on a cross bar, closed steel-and-wood "
                "cab with flat windscreen, wooden drop-side bed, single rear wheels, 4BO green"),
    # GAZ-MM in its 1942 simplified wartime form (GAZ-MM-V): one headlight, flat mudguards, wooden cab, canvas doors
    "su_gaz_mm": dict(
        wb=3.44, bogie=0, r=0.43, trk=0.70, rear_x=0.80, duals=None, front=2.57, rear=-2.765,
        style="pre", grille="aa", fenders="flat", lamps=1, hw=0.80, bw=0.36, by=1.46, g=0.62, bon=1.15,
        cab=1.20, roof=1.97, W=1.015, bedfloor=1.10, bedh=0.45, body="cargo", wood=True, canvas_doors=True,
        paint="#4d5333", wheel="su_wheel_gaz_truck",
        subject="1942 GAZ-MM-V Soviet wartime simplified 1.5-ton truck: GAZ-AA bonnet with a single left headlight, "
                "flat bent-steel mudguards, wooden cab with canvas side doors, fixed wooden bed with only the tailgate "
                "opening, no front bumper, 4BO green"),
    # GAZ-AAA (1936-1943): 6x4 2 t troop and cargo truck, 5.40 m, front axle to bogie centre 3.67 m, bogie 0.94 m
    "su_gaz_aaa": dict(
        wb=3.67, bogie=0.94, r=0.43, trk=0.70, rear_x=0.80, duals=(0.68, 0.92), front=2.60, rear=-2.80,
        style="pre", grille="aa", fenders="curved", lamps=2, hw=0.80, bw=0.36, by=1.46, g=0.62, bon=1.15,
        cab=1.20, roof=1.97, W=1.02, bedfloor=1.16, bedh=0.45, body="cargo", tilt=True, benches=True, wood=False,
        paint=G4BO, wheel="su_wheel_gaz_truck",
        subject="1937 GAZ-AAA Soviet 6x4 troop carrier: GAZ-AA front end, twin rear axles with twin wheels on a "
                "walking-beam bogie, spare wheel behind the cab, long wooden bed with troop benches and a canvas tilt "
                "on bows, 4BO green"),
    # GAZ-55 (1938-1950): GAZ-AA chassis ambulance, 5.40 x 2.04 x 2.27 m, four stretchers
    "su_gaz_55": dict(
        wb=3.44, bogie=0, r=0.43, trk=0.70, rear_x=0.80, duals=None, front=2.57, rear=-2.83,
        style="pre", grille="aa", fenders="curved", lamps=2, hw=0.80, bw=0.36, by=1.46, g=0.62, bon=1.15,
        cab=1.20, roof=1.97, W=1.02, bedfloor=1.06, bedh=1.21, body="ambulance", wood=False, paint="#56603e",
        wheel="su_wheel_gaz_truck",
        subject="1938 GAZ-55 Soviet ambulance on the GAZ-AA chassis: GAZ-AA bonnet and cab, tall wooden-framed "
                "ambulance body reaching over the cab roof line, frosted side windows, red crosses, two rear doors "
                "with a step, four stretcher berths inside, khaki green"),
    # PRM type A mobile repair workshop on the GAZ-AAA chassis
    "su_gaz_aaa_prm": dict(
        wb=3.67, bogie=0.94, r=0.43, trk=0.70, rear_x=0.80, duals=(0.68, 0.92), front=2.60, rear=-2.90,
        style="pre", grille="aa", fenders="curved", lamps=2, hw=0.80, bw=0.36, by=1.46, g=0.62, bon=1.15,
        cab=1.20, roof=1.97, W=1.05, bedfloor=1.16, bedh=1.20, body="workshop", wood=False, paint=G4BO,
        wheel="su_wheel_gaz_truck",
        subject="Soviet type A mobile repair workshop (PRM) on the GAZ-AAA 6x4 chassis: closed box van body with a "
                "side door, small windows, stove chimney, exterior tool lockers and a fold-down workbench, 4BO green"),
    # GAZ-51 (1946-1975): 2.5 t 4x2, 5.715 x 2.28 x 2.13 m, wb 3.30 m, track 1.585/1.650 m, 7.50-20 twins
    "su_gaz_51": dict(
        wb=3.30, bogie=0, r=0.46, trk=0.79, rear_x=0.825, duals=(0.71, 0.94), front=2.60, rear=-3.115,
        style="post", grille="vert", fenders="post", lamps=2, hw=0.95, bw=0.50, by=1.60, g=0.64, bon=1.38,
        cab=1.35, roof=2.13, W=1.14, bedfloor=1.24, bedh=0.55, body="cargo", wood=False, paint="#55603f",
        wheel="su_wheel_gaz_truck",
        subject="1948 GAZ-51 Soviet postwar 2.5-ton cargo truck: rounded bonnet with tall vertical-bar grille, full "
                "rounded front mudguards with headlights faired in, rounded all-steel cab with split windscreen, "
                "wooden drop-side bed, twin rear wheels, dark khaki green"),
    # GAZ-63 (1948-1968): 4x4 2 t, 5.525 x 2.20 x 2.245 m, wb 3.30 m, 10.00-18 singles all round
    "su_gaz_63": dict(
        wb=3.30, bogie=0, r=0.50, trk=0.80, rear_x=0.80, duals=None, front=2.60, rear=-2.925,
        style="post", grille="vert", fenders="post", lamps=2, hw=0.95, bw=0.50, by=1.70, g=0.64, bon=1.38,
        cab=1.35, roof=2.245, W=1.10, bedfloor=1.36, bedh=0.55, body="cargo", tilt=True, benches=True, wood=False,
        paint=G4BO, wheel="su_wheel_gaz_offroad", frame_lift=0.10, awd=True,
        subject="1949 GAZ-63 Soviet 4x4 two-ton military truck: GAZ-51 bonnet, grille and cab raised on an all-wheel "
                "drive chassis with front driven axle, large single tyres on all four wheels, high wooden bed with "
                "troop benches and canvas tilt, 4BO green"),
    # ZIS-5 (1933-1948): 3 t 4x2, 6.06 x 2.235 x 2.16 m, wb 3.81 m, track 1.525/1.600 m, 34x7 twins
    "su_zis_5": dict(
        wb=3.81, bogie=0, r=0.45, trk=0.76, rear_x=0.80, duals=(0.69, 0.91), front=2.855, rear=-3.205,
        style="pre", grille="zis", fenders="curved", lamps=2, hw=0.88, bw=0.42, by=1.62, g=0.66, bon=1.40,
        cab=1.30, roof=2.16, W=1.1175, bedfloor=1.20, bedh=0.52, body="cargo", wood=False, paint=G4BO,
        wheel="su_wheel_zis_truck",
        subject="1936 ZIS-5 Soviet three-ton 4x2 cargo truck: tall rectangular radiator shell with vertical bars and "
                "ZIS badge, long bonnet with louvres, curved separate mudguards and running boards, square steel cab, "
                "wooden drop-side bed with twin rear wheels, 4BO green"),
    # ZIS-6 (1933-1941): 6x4 4 t, 6.60 m, front axle to bogie centre 4.06 m, bogie 1.08 m
    "su_zis_6": dict(
        wb=4.06, bogie=1.08, r=0.45, trk=0.76, rear_x=0.80, duals=(0.69, 0.91), front=2.98, rear=-3.62,
        style="pre", grille="zis", fenders="curved", lamps=2, hw=0.88, bw=0.42, by=1.62, g=0.66, bon=1.40,
        cab=1.30, roof=2.16, W=1.1175, bedfloor=1.24, bedh=0.52, body="cargo", wood=False, paint=G4BO,
        wheel="su_wheel_zis_truck", spare_cab=True,
        subject="1936 ZIS-6 Soviet 6x4 four-ton truck: ZIS-5 front end and cab, two driven rear axles with twin wheels "
                "on a bogie, spare wheels behind the cab, long wooden drop-side bed, 4BO green"),
    # BZ-35 fuel tanker on the ZIS-6 chassis (3.5 m3 class)
    "su_zis_6_bz35": dict(
        wb=4.06, bogie=1.08, r=0.45, trk=0.76, rear_x=0.80, duals=(0.69, 0.91), front=2.98, rear=-3.62,
        style="pre", grille="zis", fenders="curved", lamps=2, hw=0.88, bw=0.42, by=1.62, g=0.66, bon=1.40,
        cab=1.30, roof=2.16, W=1.10, bedfloor=1.24, bedh=1.10, body="tanker", wood=False, paint="#4f5638",
        wheel="su_wheel_zis_truck",
        subject="Soviet BZ-35 fuel tanker on the ZIS-6 6x4 chassis: ZIS-5 front end and cab, elliptical steel fuel "
                "cistern with two filler domes and a top walkway, rear pump cabinet with hose drum, side ladder, "
                "fire extinguishers, 4BO green"),
    # PMZ-2 fire engine on the ZIS-5 family (ZIS-11) chassis
    "su_zis_5_pmz2": dict(
        wb=4.00, bogie=0, r=0.45, trk=0.76, rear_x=0.80, duals=(0.69, 0.91), front=2.95, rear=-3.45,
        style="pre", grille="zis", fenders="curved", lamps=2, hw=0.88, bw=0.42, by=1.62, g=0.66, bon=1.40,
        cab=1.30, roof=2.16, W=1.10, bedfloor=1.20, bedh=0.50, body="fire", wood=False, paint="#9b2018",
        wheel="su_wheel_zis_truck",
        subject="Soviet PMZ-2 fire engine on the ZIS-5 family chassis: red ZIS bonnet and closed cab, open fire body "
                "with outward-facing crew benches and grab rails, centrifugal pump at the rear, two hose reels, "
                "extension ladder on a roof rack, brass bell and searchlight, fire red with white lining"),
    # YaG-6 (1936-1942): 5 t 4x2, 6.50 x 2.47 x 2.55 m, wb 4.20 m
    "su_yag_6": dict(
        wb=4.20, bogie=0, r=0.50, trk=0.86, rear_x=0.88, duals=(0.75, 1.01), front=3.15, rear=-3.35,
        style="pre", grille="yag", fenders="curved", lamps=2, hw=0.98, bw=0.47, by=1.80, g=0.72, bon=1.55,
        cab=1.35, roof=2.45, W=1.235, bedfloor=1.36, bedh=0.60, body="cargo", wood=False, paint="#3e4a33",
        wheel="su_wheel_zis_truck",
        subject="1937 YaG-6 Soviet five-ton heavy truck from Yaroslavl: very tall upright radiator shell with "
                "horizontal bars, long high bonnet, big curved mudguards, large square cab, heavy wooden drop-side "
                "bed and twin rear wheels, dark green"),
    # YaG-10 (1932-1940): 6x4 8 t heavy truck
    "su_yag_10": dict(
        wb=4.84, bogie=1.28, r=0.50, trk=0.86, rear_x=0.88, duals=(0.75, 1.01), front=3.47, rear=-3.53,
        style="pre", grille="yag", fenders="curved", lamps=2, hw=0.98, bw=0.47, by=1.80, g=0.72, bon=1.55,
        cab=1.35, roof=2.45, W=1.235, bedfloor=1.40, bedh=0.60, body="cargo", wood=False, paint="#3e4a33",
        wheel="su_wheel_zis_truck", spare_cab=True,
        subject="1935 YaG-10 Soviet 6x4 eight-ton heavy truck: YaG front end with tall horizontal-bar radiator, "
                "large cab, two driven rear axles on a bogie with twin wheels, spare wheel behind the cab, long heavy "
                "wooden bed, dark green"),
    # ZIS-150 (1947-1957): 4 t 4x2, 6.72 x 2.385 x 2.18 m, wb 4.00 m, 9.00-20 twins
    "su_zis_150": dict(
        wb=4.00, bogie=0, r=0.50, trk=0.85, rear_x=0.87, duals=(0.74, 1.00), front=3.00, rear=-3.72,
        style="post", grille="horiz", fenders="post", lamps=2, hw=1.00, bw=0.56, by=1.66, g=0.70, bon=1.55,
        cab=1.45, roof=2.18, W=1.19, bedfloor=1.32, bedh=0.60, body="cargo", wood=False, paint="#52603c",
        wheel="su_wheel_zis_truck",
        subject="1948 ZIS-150 Soviet postwar four-ton cargo truck: wide grille of horizontal chrome-and-steel bars, "
                "alligator bonnet, broad rounded front mudguards, roomy rounded all-steel cab, wooden drop-side bed "
                "with twin rear wheels, dark khaki green"),
    # ZIS-151 (1948-1958): 6x6 4.5 t, 6.93 x 2.32 x 2.74 m (tilt), 3.665 m + 1.12 m bogie
    "su_zis_151": dict(
        wb=4.225, bogie=1.12, r=0.51, trk=0.80, rear_x=0.87, duals=(0.74, 1.00), front=3.11, rear=-3.82,
        style="post", grille="horiz", fenders="post", lamps=2, hw=1.00, bw=0.56, by=1.80, g=0.70, bon=1.55,
        cab=1.45, roof=2.31, W=1.16, bedfloor=1.44, bedh=0.60, body="cargo", tilt=True, benches=True, wood=False,
        paint=G4BO, wheel="su_wheel_zis_truck", frame_lift=0.12, winch=True, awd=True,
        subject="1949 ZIS-151 Soviet 6x6 military truck: ZIS-150 style horizontal-bar grille on a high all-wheel "
                "drive chassis, front winch and tow hooks, single front wheels and twin wheels on two driven rear "
                "axles, high wooden bed with troop benches and canvas tilt, 4BO green"),
    # Studebaker US6 (Lend-Lease, 1942-1945 in the USSR): 6x6, 6.19 x 2.235 x 2.21 m, 4.12 m + 1.12 m bogie
    "su_studebaker_us6": dict(
        wb=4.12, bogie=1.12, r=0.48, trk=0.81, rear_x=0.86, duals=(0.73, 0.99), front=3.08, rear=-3.11,
        style="stude", grille="stude", fenders="flat_stude", lamps=2, hw=0.94, bw=0.50, by=1.66, g=0.66, bon=1.42,
        cab=1.32, roof=2.21, W=1.115, bedfloor=1.36, bedh=0.55, body="cargo", tilt=True, benches=True, wood=False,
        paint="#4d5236", wheel="su_wheel_zis_truck", frame_lift=0.06, winch=True, awd=True,
        subject="Studebaker US6 U3 2.5-ton 6x6 truck in Soviet Lend-Lease service: upright grille of vertical bars in "
                "a flat front panel, flat-topped front mudguards with headlights beside the grille, rounded American "
                "cab, front winch, single front and twin rear wheels on two driven axles, steel bed with canvas tilt, "
                "olive drab with Soviet markings"),
}


def build_truck(tid, C):
    S = Spec(tid, C["subject"],
             {"paint": C["paint"], "wood": "#6b5a43", "canvas": "#5d5f48", "tyre": "#252626", "metal": "#5a5c58",
              "glass": "#a9bcc4", "seat": "#3b3631", "lens": "#fff1c8", "red": "#a52a22", "white": "#dcd8cb"},
             {"pre": ["upright radiator shell", "separate mudguards and running boards", "wooden drop-side bed"],
              "post": ["wide postwar grille", "rounded steel cab", "full front mudguards"],
              "stude": ["flat-topped mudguards", "vertical-bar grille", "front winch"]}[C["style"]],
             cabin_cam=None)
    S.jitter = True
    b, sl, sx_ = S.box, S.slope, S.slope_x
    wb, r = C["wb"], C["r"]
    FA, RA = wb / 2, -wb / 2
    FRONT, REAR = C["front"], C["rear"]
    POST, STUDE, PRE = C["style"] == "post", C["style"] == "stude", C["style"] == "pre"
    lift = C.get("frame_lift", 0.0)
    ft = r + 0.28 + lift                     # frame top
    cf = ft + 0.16                           # cab floor
    hw, bw, by = C["hw"], C["bw"], C["by"]
    zg = FA + C["g"]                         # radiator front plane
    zc = zg - C["bon"]                       # cab front wall
    zb = zc - C["cab"]                       # cab rear wall
    roof = C["roof"]
    belt = cf + 0.62
    yfc = 2 * r + 0.30 + lift * 0.5          # mudguard crown
    W = C["W"]
    axles_r = [RA] if not C["bogie"] else [RA + C["bogie"] / 2, RA - C["bogie"] / 2]
    duals = C["duals"]
    WOOD = C.get("wood")
    body_kind = C["body"]
    swx, swy, swz = hw * 0.52, belt + 0.10, zc - 0.30
    S.cabin_cam = [[0.0, belt + 0.30, zb + 0.35], [swx, belt, zc]]

    # ================================================================ groups
    S.group("$door_l", [hw, (cf + belt) / 2, zc - 0.02])
    S.group("$door_r", [-hw, (cf + belt) / 2, zc - 0.02])
    S.group("$steering_wheel", [swx, swy, swz], [38 if not POST else 30, 0, 0])
    if POST:
        hl = [("l", bw + 0.30, yfc - 0.12, zg - 0.08), ("r", -(bw + 0.30), yfc - 0.12, zg - 0.08)]
    elif STUDE:
        hl = [("l", bw + 0.16, yfc + 0.10, zg - 0.04), ("r", -(bw + 0.16), yfc + 0.10, zg - 0.04)]
    elif C["lamps"] == 1:
        hl = [("l", bw + 0.22, yfc + 0.16, FA + 0.42)]
    else:
        hl = [("l", bw + 0.24, yfc + 0.16, FA + 0.42), ("r", -(bw + 0.24), yfc + 0.16, FA + 0.42)]
    for s, x, y, z in hl:
        S.group(f"&headlight_{s}", [x, y, z])
    tl_y = ft + 0.10
    for s, x in (("l", W - 0.10), ("r", -(W - 0.10))):
        S.group(f"&taillight_{s}", [x, tl_y, REAR + 0.08])
        S.group(f"&brakelight_{s}", [x, tl_y + 0.09, REAR + 0.08])
    if body_kind == "cargo" and C.get("tilt"):
        S.group("tarp", [0, C["bedfloor"] + 1.0, (zb + REAR) / 2])
    if body_kind in ("ambulance", "workshop"):
        S.group("$door_rear_left", [W - 0.04, C["bedfloor"] + 0.6, REAR])
        S.group("$door_rear_right", [-(W - 0.04), C["bedfloor"] + 0.6, REAR])

    # ================================================================ chassis
    b("frame_rail_l", 0.40, 0.50, ft - 0.18, ft, REAR + 0.02, zg - 0.02, mirror=True)
    b("crossmember_front", -0.40, 0.40, ft - 0.16, ft - 0.02, zg - 0.14, zg - 0.04)
    b("crossmember_mid", -0.40, 0.40, ft - 0.16, ft - 0.04, zb - 0.06, zb + 0.04)
    b("crossmember_rear", -(W - 0.04), W - 0.04, ft - 0.16, ft - 0.02, REAR + 0.02, REAR + 0.12)
    b("axle_front", -(C["trk"] - 0.10), C["trk"] - 0.10, r - 0.05, r + 0.05, FA - 0.05, FA + 0.05)
    b("spring_front_l", 0.40, 0.48, r + 0.05, ft - 0.17, FA - 0.50, FA + 0.50, mirror=True)
    rx_in = (duals[1] - 0.12) if duals else (C["rear_x"] - 0.10)
    for i, z in enumerate(axles_r):
        b(f"axle_rear_{i}", -rx_in, rx_in, r - 0.07, r + 0.07, z - 0.07, z + 0.07)
        b(f"diff_rear_{i}", -0.17, 0.17, r - 0.16, r + 0.17, z - 0.18, z + 0.18)
    if C["bogie"]:
        b("bogie_beam_l", 0.44, 0.52, r - 0.02, r + 0.12, axles_r[1] - 0.20, axles_r[0] + 0.20, mirror=True)
        b("bogie_trunnion_l", 0.40, 0.56, r + 0.10, ft - 0.17, RA - 0.18, RA + 0.18, mirror=True)
        b("prop_shaft_bogie", -0.04, 0.04, r + 0.04, r + 0.12, axles_r[1], axles_r[0])
    else:
        b("spring_rear_l", 0.40, 0.48, r + 0.07, ft - 0.17, RA - 0.65, RA + 0.65, mirror=True)
    b("prop_shaft", -0.045, 0.045, r + 0.06, r + 0.15, axles_r[0] + 0.18, zc + 0.10)
    if C.get("awd"):
        b("diff_front", -0.16, 0.16, r - 0.15, r + 0.15, FA - 0.17, FA + 0.17)
        b("prop_shaft_front", -0.04, 0.04, r + 0.04, r + 0.12, zc - 0.20, FA - 0.17)
        b("transfer_case", -0.20, 0.20, r + 0.02, r + 0.30, zc - 0.55, zc - 0.20)

    # ================================================================ front end
    b("engine_block", -0.30, 0.30, ft - 0.10, by - 0.30, zc + 0.05, zg - 0.18)
    b("engine_mount_l", 0.28, 0.44, ft - 0.10, ft + 0.04, zc + 0.20, zc + 0.36, mirror=True)
    b("bonnet_top", -(bw - 0.08), bw - 0.08, by - 0.06, by, zc - 0.02, zg - (0.20 if POST else 0.02))
    sx_("bonnet_shoulder_l", bw - 0.09, by - 0.01, bw, by - 0.11, zc - 0.02, zg - (0.06 if POST else 0.02), t=0.05,
        mirror=True)
    b("bonnet_side_l", bw - 0.04, bw, ft + 0.06, by - 0.09, zc - 0.02, zg - 0.04, mirror=True)
    b("inner_apron_l", bw - 0.035, bw - 0.005, ft - 0.18, ft + 0.08, zc - 0.02, zg - 0.06, mirror=True)
    if POST:
        sl("bonnet_nose", -(bw - 0.08), bw - 0.08, zg - 0.22, by - 0.02, zg + 0.01, by - 0.16, t=0.05)
    gy0 = ft - 0.06
    gy1 = by - (0.14 if POST else 0.0)
    if C["grille"] == "horiz":
        gw = bw + 0.42
    elif C["grille"] == "stude":
        gw = bw - 0.02
    else:
        gw = bw + 0.02
    b("radiator_shell", -gw, gw, gy0, gy1 + 0.02, zg - 0.06, zg + 0.03)
    b("radiator_core", -(gw - 0.05), gw - 0.05, gy0 + 0.06, gy1 - 0.04, zg - 0.12, zg - 0.05)
    if not (C.get("canvas_doors") or tid == "su_gaz_mm"):
        b("bumper_front", -(C["trk"] + 0.22), C["trk"] + 0.22, ft - 0.12, ft + 0.04, FRONT - 0.10, FRONT)
        b("bumper_iron_l", 0.40, 0.48, ft - 0.10, ft + 0.02, zg - 0.04, FRONT - 0.10, mirror=True)
    else:
        b("front_tow_bar", -0.48, 0.48, ft - 0.12, ft - 0.02, zg - 0.04, FRONT - 0.01)
    # scuttle between bonnet and cab, closing the gap below the windscreen
    b("scuttle", -hw, hw, cf, belt, zc - 0.04, zc + 0.04)
    b("cowl_fill_l", bw - 0.013, hw - 0.007, ft + 0.035, belt - 0.017, zc - 0.037, zc + 0.117, mirror=True)
    sx_("cowl_flare_l", bw - 0.02, by - 0.06, hw, belt - 0.03, zc - 0.02, zc + 0.12, t=0.05, mirror=True)

    # ---- mudguards
    xo = max(C["trk"] + 0.16, hw + 0.06)            # mudguard outer edge
    xi = bw - 0.01
    rb = ft - 0.06                                    # running board height
    if C["fenders"] == "curved":
        sl("fender_front_l", xi, xo, FA + r + 0.42, ft - 0.02, FA + r * 0.55, yfc, mirror=True)
        b("fender_crown_l", xi, xo, yfc - 0.04, yfc + 0.01, FA - r * 0.45, FA + r * 0.60, mirror=True)
        sl("fender_back_l", xi, xo, FA - r * 0.40, yfc, zc + 0.10, rb + 0.04, mirror=True)
        b("fender_apron_l", xi - 0.02, xi + 0.02, ft - 0.10, yfc, zc + 0.10, FA + r * 0.55, mirror=True)
        b("running_board_l", hw - 0.04, xo, rb - 0.04, rb, zb - 0.02, zc + 0.14, mirror=True)
        b("running_board_valance_l", hw - 0.04, hw + 0.02, rb - 0.04, cf + 0.02, zb - 0.02, zc + 0.14, mirror=True)
    elif C["fenders"] == "flat":
        # 1942 simplified: flat bent sheet, vertical front plate and straight sloping back plate
        b("fender_crown_l", xi, xo, yfc - 0.03, yfc + 0.01, FA - r * 0.55, FA + r + 0.10, mirror=True)
        b("fender_front_plate_l", xi, xo, yfc - 0.26, yfc, FA + r + 0.06, FA + r + 0.10, mirror=True)
        sl("fender_back_l", xi, xo, FA - r * 0.50, yfc, zc + 0.06, rb + 0.02, t=0.03, mirror=True)
        b("fender_apron_l", xi - 0.02, xi + 0.02, ft - 0.10, yfc, zc + 0.06, FA + r + 0.10, mirror=True)
        b("running_board_l", hw - 0.04, xo, rb - 0.04, rb, zb - 0.02, zc + 0.10, mirror=True)
        b("running_board_valance_l", hw - 0.04, hw + 0.02, rb - 0.04, cf + 0.02, zb - 0.02, zc + 0.10, mirror=True)
    elif C["fenders"] == "post":
        # full, rounded front mudguards that meet the grille, the bonnet sides and the cab
        xo = max(C["trk"] + 0.20, hw + 0.04)
        b("fender_body_l", gw - 0.02, xo, yfc - 0.36, yfc, zc + 0.04, FA + r * 0.50, mirror=True)
        sl("fender_nose_l", gw - 0.02, xo, FA + r + 0.34, ft + 0.04, FA + r * 0.48, yfc - 0.01, mirror=True)
        b("fender_nose_fill_l", gw - 0.02, xo, ft - 0.02, yfc - 0.36, FA + r * 0.48, FA + r * 0.70, mirror=True)
        sx_("fender_crown_l", xo - 0.14, yfc + 0.01, xo, yfc - 0.12, zc + 0.04, FA + r * 0.50, t=0.05, mirror=True)
        b("fender_inner_l", bw + 0.005, gw, ft + 0.04, yfc - 0.02, zc + 0.02, zg - 0.04, mirror=True)
        b("fender_rear_skirt_l", hw - 0.02, xo, rb, yfc - 0.36, zc - 0.02, zc + 0.24, mirror=True)
        b("step_board_l", hw - 0.04, xo, rb - 0.04, rb, zb + 0.30, zc + 0.04, mirror=True)
        b("grille_surround", -(gw + 0.01), gw + 0.01, gy1, gy1 + 0.05, zg - 0.30, zg + 0.03)
    else:  # flat_stude
        xo = max(C["trk"] + 0.20, hw + 0.04)
        b("fender_top_l", gw - 0.02, xo, yfc - 0.04, yfc, zc + 0.04, FA + r + 0.18, mirror=True)
        b("fender_lip_l", xo - 0.05, xo, yfc - 0.22, yfc, zc + 0.04, FA + r + 0.18, mirror=True)
        sl("fender_front_l", gw - 0.02, xo, FA + r + 0.26, yfc - 0.30, FA + r + 0.16, yfc - 0.02, mirror=True)
        b("fender_inner_l", gw - 0.02, gw + 0.02, ft - 0.10, yfc, zc + 0.04, zg - 0.02, mirror=True)
        b("front_panel_l", bw - 0.02, gw + 0.02, ft - 0.10, gy1, zg - 0.06, zg + 0.02, mirror=True)
        sl("fender_back_l", hw - 0.02, xo, zc + 0.30, yfc - 0.02, zc + 0.04, rb + 0.08, mirror=True)
        b("step_board_l", hw - 0.04, xo, rb - 0.04, rb, zb + 0.30, zc + 0.06, mirror=True)

    # ================================================================ cab
    b("cab_floor", -hw, hw, cf - 0.08, cf, zb, zc + 0.02)
    b("cab_front_lower", -hw, hw, cf, belt, zc - 0.04, zc)
    b("cab_rear_wall", -hw, hw, cf, roof - 0.04, zb, zb + 0.08)
    b("cab_side_rear_l", hw - 0.04, hw, cf, roof - 0.06, zb, zb + 0.30, mirror=True)
    b("door_sill_l", hw - 0.05, hw, cf - 0.10, cf + 0.06, zb + 0.28, zc, mirror=True)
    if POST or STUDE:
        b("roof", -(hw - 0.10), hw - 0.10, roof - 0.05, roof, zb + 0.02, zc - 0.12)
        sx_("roof_edge_l", hw - 0.12, roof - 0.02, hw, roof - 0.16, zb + 0.02, zc - 0.12, t=0.05, mirror=True)
        sl("roof_front", -(hw - 0.06), hw - 0.06, zc - 0.10, roof - 0.03, zc + 0.02, roof - 0.16, t=0.05)
        b("roof_rail_l", hw - 0.05, hw, roof - 0.20, roof - 0.10, zb + 0.02, zc - 0.02, mirror=True)
    else:
        b("roof", -(hw + 0.02), hw + 0.02, roof - 0.06, roof, zb - 0.02, zc + 0.06)
        b("roof_rail_l", hw - 0.05, hw, roof - 0.14, roof - 0.05, zb + 0.02, zc + 0.02, mirror=True)
        if not WOOD:
            sl("roof_visor", -(hw + 0.02), hw + 0.02, zc + 0.04, roof - 0.04, zc + 0.16, roof - 0.12, t=0.03)
    b("ws_post_l", hw - 0.06, hw, belt, roof - 0.06, zc - 0.05, zc + 0.01, mirror=True)
    b("ws_post_centre", -0.025, 0.025, belt, roof - 0.06, zc - 0.05, zc + 0.01)
    b("ws_header", -hw, hw, roof - 0.14, roof - 0.04, zc - 0.058, zc + 0.017)
    # doors: lower panel, rear frame, top frame; glass goes in the details pass
    dz0, dz1 = zc - 0.03, zb + 0.30
    for side, sx in (("l", 1), ("r", -1)):
        g = f"$door_{side}"
        x0, x1 = sorted((sx * (hw - 0.04), sx * hw))
        if C.get("canvas_doors"):
            b(f"door_frame_low_{side}", x0, x1, cf, cf + 0.10, dz1, dz0, parent=g)
            b(f"door_canvas_{side}", x0 + sx * 0.01, x1 - sx * 0.0, cf + 0.10, belt, dz1, dz0, parent=g)
        else:
            b(f"door_lower_{side}", x0, x1, cf, belt, dz1, dz0, parent=g)
        b(f"door_frame_rear_{side}", x0, x1, belt, roof - 0.14, dz1, dz1 + 0.05, parent=g)
        b(f"door_frame_top_{side}", x0, x1, roof - 0.18, roof - 0.13, dz1, dz0 - 0.04, parent=g)
        b(f"door_frame_front_{side}", x0, x1, belt, roof - 0.14, dz0 - 0.05, dz0, parent=g)

    # ================================================================ rear bodies
    bz0, bz1 = zb - 0.10, REAR
    bf = C["bedfloor"]
    if body_kind == "cargo":
        b("bed_floor", -W, W, bf - 0.08, bf, bz1, bz0)
        b("bed_bearer_l", 0.36, 0.56, ft, bf - 0.08, bz1 + 0.05, bz0 - 0.05, mirror=True)
        for i, z in enumerate((bz0 - 0.30, (bz0 + bz1) / 2, bz1 + 0.30)):
            b(f"bed_crossbearer_{i}", -W, W, bf - 0.16, bf - 0.08, z - 0.05, z + 0.05)
        b("bed_side_l", W - 0.04, W, bf, bf + C["bedh"], bz1, bz0, mirror=True)
        b("bed_headboard", -W, W, bf, bf + C["bedh"] + 0.30, bz0 - 0.06, bz0)
        b("bed_tailgate", -W, W, bf, bf + C["bedh"], bz1, bz1 + 0.04)
        for i, z in enumerate(axles_r):
            if bf - 0.1 < 2 * r + 0.06:
                b(f"wheel_box_{i}_l", (duals[0] - 0.14) if duals else (C["rear_x"] - 0.14), W - 0.04, bf,
                  2 * r + 0.10, z - r - 0.08, z + r + 0.08, mirror=True)
        if C.get("tilt"):
            th = bf + C["bedh"] + 1.05
            b("tarp_roof", -(W - 0.18), W - 0.18, th - 0.04, th + 0.02, bz1 - 0.02, bz0 + 0.02, parent="tarp")
            sx_("tarp_shoulder_l", W - 0.20, th, W + 0.01, th - 0.22, bz1 - 0.02, bz0 + 0.02, t=0.04, parent="tarp",
                mirror=True)
            b("tarp_side_l", W - 0.01, W + 0.03, bf + C["bedh"] - 0.06, th - 0.20, bz1 - 0.02, bz0 + 0.02,
              parent="tarp", mirror=True)
            b("tarp_back_top", -W, W, th - 0.36, th, bz1 - 0.03, bz1 + 0.01, parent="tarp")
            b("tarp_front", -W, W, bf + C["bedh"] + 0.28, th, bz0 - 0.02, bz0 + 0.02, parent="tarp")
    elif body_kind == "tanker":
        b("tank_saddle_l", 0.30, 0.66, ft, ft + 0.22, bz1 + 0.10, bz0 - 0.10, mirror=True)
        cy = ft + 0.22 + 0.62
        # elliptical cistern: a round shell widened by a shallower slab, as on the BZ-35
        S.cylinder("cistern", [0, cy, (bz0 + bz1) / 2 + 0.05], 0.66, (bz0 - bz1) - 0.70, "z", 20, "body")
        b("cistern_belly", -0.80, 0.80, cy - 0.30, cy + 0.30, bz1 + 0.40, bz0 - 0.30)
        b("cistern_walkway", -0.30, 0.30, cy + 0.62, cy + 0.66, bz1 + 0.40, bz0 - 0.30)
        b("pump_cabinet", -W, W, ft - 0.10, cy + 0.20, bz1, bz1 + 0.34)
        b("pump_cabinet_roof", -W, W, cy + 0.20, cy + 0.24, bz1 - 0.02, bz1 + 0.36)
        b("tank_mudguard_l", (duals[0] - 0.14) if duals else 0.60, W, 2 * r + 0.06, 2 * r + 0.10,
          axles_r[-1] - r - 0.10, axles_r[0] + r + 0.10, mirror=True)
        b("tank_sidebox_l", 0.46, W, ft - 0.20, ft + 0.18, zb - 0.70, zb - 0.10, mirror=True)
    elif body_kind == "fire":
        b("fire_floor", -W, W, bf - 0.08, bf, bz1, bz0)
        b("fire_bearer_l", 0.36, 0.56, ft, bf - 0.08, bz1 + 0.05, bz0 - 0.05, mirror=True)
        b("fire_hose_bin", -0.42, 0.42, bf, bf + 0.78, bz1 + 0.55, bz0 - 0.05)
        b("fire_hose_bin_lid", -0.44, 0.44, bf + 0.78, bf + 0.82, bz1 + 0.53, bz0 - 0.03)
        b("fire_bench_l", 0.42, W - 0.06, bf + 0.36, bf + 0.44, bz1 + 0.70, bz0 - 0.10, mirror=True)
        b("fire_bench_box_l", 0.42, 0.70, bf, bf + 0.36, bz1 + 0.70, bz0 - 0.10, mirror=True)
        b("fire_side_l", W - 0.04, W, bf, bf + 0.22, bz1, bz0, mirror=True)
        b("fire_pump_house", -W, W, ft - 0.12, bf + 0.60, bz1, bz1 + 0.60)
        b("fire_pump_top", -W, W, bf + 0.60, bf + 0.64, bz1 - 0.02, bz1 + 0.62)
        b("fire_headboard", -W, W, bf, bf + 0.70, bz0 - 0.06, bz0)
        b("fire_mudguard_l", (duals[0] - 0.14) if duals else 0.60, W, bf - 0.10, bf - 0.06,
          axles_r[-1] - r - 0.10, axles_r[0] + r + 0.10, mirror=True)
    else:   # ambulance / workshop box body
        top = bf + C["bedh"]
        b("box_floor", -W, W, bf - 0.10, bf, bz1, bz0)
        b("box_bearer_l", 0.36, 0.56, ft, bf - 0.10, bz1 + 0.05, bz0 - 0.05, mirror=True)
        b("box_side_l", W - 0.04, W, bf, top, bz1 + 0.04, bz0, mirror=True)
        b("box_front", -W, W, bf, top, bz0 - 0.06, bz0)
        b("box_roof", -(W + 0.02), W + 0.02, top, top + 0.06, bz1 - 0.02, bz0 + 0.04)
        sx_("box_roof_edge_l", W - 0.14, top + 0.08, W + 0.02, top, bz1 - 0.02, bz0 + 0.04, t=0.04, mirror=True)
        b("box_rear_lintel", -W, W, top - 0.16, top, bz1, bz1 + 0.04)
        b("box_rear_sill", -W, W, bf - 0.10, bf + 0.04, bz1, bz1 + 0.04)
        b("door_rear_leaf_l", 0.0, W - 0.04, bf + 0.04, top - 0.16, bz1 - 0.02, bz1 + 0.02, parent="$door_rear_left")
        b("door_rear_leaf_r", -(W - 0.04), 0.0, bf + 0.04, top - 0.16, bz1 - 0.02, bz1 + 0.02,
          parent="$door_rear_right")
        b("box_post_rear_l", W - 0.06, W, bf, top, bz1, bz1 + 0.06, mirror=True)
        b("box_mudguard_l", (duals[0] - 0.14) if duals else (C["rear_x"] - 0.14), W - 0.04, 2 * r + 0.06,
          2 * r + 0.10, axles_r[-1] - r - 0.10, axles_r[0] + r + 0.10, mirror=True)
        b("box_step", -0.55, 0.55, ft - 0.26, ft - 0.22, bz1 - 0.30, bz1 + 0.04)
        b("box_step_hanger_l", 0.44, 0.50, ft - 0.26, ft - 0.08, bz1 - 0.28, bz1 + 0.08, mirror=True)

    # ================================================================ details
    S.details()
    # grilles
    if C["grille"] == "aa":
        S.ribs("grille_bar", -(gw - 0.06), gw - 0.06, gy0 + 0.08, gy1 - 0.06, zg + 0.03, zg + 0.045, 11, axis="x")
        sl("radiator_crown", -(gw - 0.04), gw - 0.04, zg - 0.02, gy1 + 0.07, zg + 0.03, gy1 + 0.01, t=0.04)
        b("gaz_badge", -0.07, 0.07, gy1 - 0.12, gy1 - 0.04, zg + 0.045, zg + 0.06)
    elif C["grille"] == "zis":
        S.ribs("grille_bar", -(gw - 0.06), gw - 0.06, gy0 + 0.08, gy1 - 0.05, zg + 0.03, zg + 0.045, 13, axis="x")
        b("zis_badge", -0.10, 0.10, gy1 - 0.16, gy1 - 0.08, zg + 0.045, zg + 0.06)
        b("radiator_header", -gw, gw, gy1 - 0.06, gy1 + 0.02, zg + 0.03, zg + 0.05)
    elif C["grille"] == "yag":
        S.ribs("grille_bar", -(gw - 0.06), gw - 0.06, gy0 + 0.08, gy1 - 0.05, zg + 0.03, zg + 0.045, 12, axis="y")
        b("yag_badge", -0.08, 0.08, gy1 - 0.20, gy1 - 0.10, zg + 0.045, zg + 0.06)
    elif C["grille"] == "vert":
        S.ribs("grille_bar", -(gw - 0.06), gw - 0.06, gy0 + 0.10, gy1 - 0.06, zg + 0.03, zg + 0.045, 15, axis="x")
        b("grille_frame_top", -gw, gw, gy1 - 0.06, gy1 + 0.02, zg + 0.02, zg + 0.05)
        b("gaz_deer_badge", -0.05, 0.05, by - 0.08, by - 0.02, zg - 0.10, zg + 0.02)
    elif C["grille"] == "horiz":
        S.ribs("grille_bar", -(gw - 0.06), gw - 0.06, gy0 + 0.10, gy1 - 0.04, zg + 0.03, zg + 0.05, 9, axis="y")
        b("grille_spine", -0.03, 0.03, gy0 + 0.08, gy1, zg + 0.04, zg + 0.065)
        b("zis_badge", -0.12, 0.12, by - 0.10, by - 0.04, zg - 0.12, zg + 0.01)
    else:   # stude
        S.ribs("grille_bar", -(gw - 0.06), gw - 0.06, gy0 + 0.10, gy1 - 0.06, zg + 0.03, zg + 0.045, 12, axis="x")
        S.ribs("grille_mesh", -(gw - 0.06), gw - 0.06, gy0 + 0.10, gy1 - 0.06, zg + 0.02, zg + 0.03, 5, axis="y")
        b("stude_nameplate", -0.18, 0.18, gy1 - 0.08, gy1 - 0.02, zg + 0.03, zg + 0.05)
    if PRE or STUDE:
        S.ribs("louvre", bw, bw + 0.012, by - 0.40, by - 0.16, zc + 0.20, zg - 0.30, 8, axis="z", mirror=True)
    else:
        S.ribs("louvre", bw, bw + 0.012, by - 0.36, by - 0.20, zc + 0.20, zc + 0.60, 3, axis="y", mirror=True)
    b("radiator_cap", -0.035, 0.035, by, by + 0.05, zg - 0.08, zg - 0.02)
    b("bonnet_hinge", -0.015, 0.015, by, by + 0.018, zc, zg - 0.08)
    b("crank_handle", -0.02, 0.02, ft - 0.02, ft + 0.02, zg + 0.03, zg + 0.16)
    b("tow_hook_front_l", 0.30, 0.36, ft - 0.10, ft - 0.02, FRONT - 0.06, FRONT + 0.06, mirror=True)
    if C.get("winch"):
        S.cylinder("winch_drum", [0, ft + 0.04, FRONT - 0.18], 0.13, 0.70, "x", 12, "body")
        b("winch_frame_l", 0.36, 0.42, ft - 0.12, ft + 0.20, FRONT - 0.32, FRONT - 0.04, mirror=True)
    # lamps
    for s, x, y, z in hl:
        S.cylinder(f"headlight_{s}", [x, y, z], 0.11, 0.16, "z", 12, "body")
        S.cylinder(f"headlight_lens_{s}", [x, y, z + 0.085], 0.095, 0.012, "z", 12, f"&headlight_{s}")
        if PRE:
            b(f"headlight_post_{s}", x - 0.02, x + 0.02, yfc, y - 0.08, z - 0.02, z + 0.02)
    if PRE and C["lamps"] == 2:
        b("lamp_bar", -(bw + 0.24), bw + 0.24, yfc + 0.03, yfc + 0.07, FA + 0.40, FA + 0.44)
    b("horn", -0.54, -0.40, ft - 0.02, ft + 0.08, zg - 0.30, zg - 0.18)
    b("plate_front", -0.24, 0.24, ft - 0.11, ft - 0.01, FRONT - 0.02, FRONT + 0.01)
    # cab glass and interior
    S.glass("windscreen_l", 0.03, hw - 0.06, belt + 0.02, roof - 0.15, zc - 0.035, zc - 0.02)
    S.glass("windscreen_r", -(hw - 0.06), -0.03, belt + 0.02, roof - 0.15, zc - 0.035, zc - 0.02)
    S.glass("rear_window", -0.34, 0.34, belt + 0.06, roof - 0.22, zb + 0.07, zb + 0.08)
    for side, sx in (("l", 1), ("r", -1)):
        g = f"$door_{side}"
        S.glass(f"door_glass_{side}", sx * (hw - 0.03), sx * (hw - 0.015), belt, roof - 0.18, dz1 + 0.05, dz0 - 0.05,
                parent=g)
        b(f"door_handle_{side}", sx * hw, sx * (hw + 0.022), belt - 0.12, belt - 0.08, dz1 + 0.06, dz1 + 0.18,
          parent=g)
        b(f"door_hinge_{side}", sx * hw, sx * (hw + 0.02), cf + 0.10, cf + 0.20, dz0 - 0.04, dz0, parent=g)
    b("mirror_arm_l", hw, hw + 0.24, belt + 0.30, belt + 0.32, zc - 0.03, zc - 0.01, mirror=True)
    b("mirror_glass_l", hw + 0.22, hw + 0.26, belt + 0.22, belt + 0.40, zc - 0.05, zc + 0.01, mirror=True)
    b("wiper_l", 0.20, hw * 0.65, roof - 0.15, roof - 0.13, zc - 0.015, zc, mirror=True)
    b("dash", -(hw - 0.05), hw - 0.05, belt - 0.22, belt - 0.02, zc - 0.16, zc - 0.04)
    b("instrument_panel", 0.10, hw - 0.20, belt - 0.18, belt - 0.06, zc - 0.17, zc - 0.16)
    b("gauge_speedo", swx - 0.05, swx + 0.05, belt - 0.17, belt - 0.07, zc - 0.175, zc - 0.165)
    b("steering_column", swx - 0.022, swx + 0.022, cf + 0.12, swy, swz + 0.02, zc - 0.10,
      rot=[-38, 0, 0], origin=[swx, (cf + swy) / 2 + 0.05, (swz + zc) / 2])
    S.cylinder("steering_rim", [swx, swy, swz], 0.21, 0.03, "z", 16, "$steering_wheel", inner=0.185)
    S.cylinder("steering_hub", [swx, swy, swz], 0.05, 0.05, "z", 10, "$steering_wheel")
    b("steering_spoke", swx - 0.19, swx + 0.19, swy - 0.012, swy + 0.012, swz - 0.01, swz + 0.01,
      parent="$steering_wheel")
    b("gear_lever", 0.02, 0.05, cf, cf + 0.48, zc - 0.40, zc - 0.37)
    b("handbrake", hw - 0.30, hw - 0.27, cf, cf + 0.36, zc - 0.48, zc - 0.45)
    b("pedal_clutch", swx + 0.08, swx + 0.14, cf, cf + 0.14, zc - 0.16, zc - 0.12)
    b("pedal_brake", swx - 0.04, swx + 0.02, cf, cf + 0.14, zc - 0.16, zc - 0.12)
    b("engine_tunnel", -0.30, 0.30, cf, cf + 0.18, zc - 0.40, zc - 0.04)
    bench_z0, bench_z1 = zb + 0.12, zb + 0.62
    b("bench_base", -(hw - 0.12), hw - 0.12, cf, cf + 0.20, bench_z0 + 0.04, bench_z1 - 0.06)
    b("bench_seat", -(hw - 0.08), hw - 0.08, cf + 0.20, cf + 0.32, bench_z0, bench_z1)
    b("bench_back", -(hw - 0.08), hw - 0.08, cf + 0.32, belt + 0.30, zb + 0.08, zb + 0.18)
    b("cab_drip_l", hw, hw + 0.02, roof - 0.10, roof - 0.08, zb, zc, mirror=True)
    b("fuel_filler", hw - 0.02, hw + 0.03, cf + 0.06, cf + 0.12, zb + 0.10, zb + 0.18)
    if WOOD:
        S.ribs("cab_plank", hw, hw + 0.006, cf + 0.02, belt - 0.02, zb + 0.02, zb + 0.28, 3, axis="y", mirror=True)
    # rear running gear
    b("exhaust_pipe", -0.62, -0.56, ft - 0.30, ft - 0.24, REAR + 0.60, zc)
    S.cylinder("exhaust_tip", [-0.59, ft - 0.27, REAR + 0.55], 0.04, 0.10, "z", 8, "body")
    b("fuel_tank", -(hw - 0.02), -(hw - 0.46), ft - 0.30, ft + 0.02, zb + 0.30, zc - 0.10)
    b("battery_box", hw - 0.46, hw - 0.02, ft - 0.30, ft + 0.02, zb + 0.30, zc - 0.20)
    for i, z in enumerate(axles_r):
        b(f"brake_drum_{i}_l", rx_in - 0.04, rx_in + 0.04, r - 0.16, r + 0.16, z - 0.16, z + 0.16, mirror=True)
    b("hitch", -0.06, 0.06, ft - 0.12, ft, REAR - 0.08, REAR + 0.08)
    b("plate_rear", -0.24, 0.24, ft - 0.12, ft + 0.02, REAR, REAR + 0.03)
    for s, sx in (("l", 1), ("r", -1)):
        x0, x1 = sorted((sx * (W - 0.18), sx * (W - 0.02)))
        b(f"taillight_{s}", x0, x1, tl_y - 0.04, tl_y + 0.04, REAR + 0.02, REAR + 0.08, parent=f"&taillight_{s}")
        b(f"brakelight_{s}", x0, x1, tl_y + 0.04, tl_y + 0.12, REAR + 0.02, REAR + 0.08, parent=f"&brakelight_{s}")
        b(f"lamp_bracket_{s}", x0, x1, ft - 0.08, tl_y - 0.03, REAR + 0.03, REAR + 0.12)
    if C.get("spare_cab") or tid in ("su_gaz_aaa", "su_gaz_aaa_prm"):
        S.cylinder("spare_tyre", [0.0, ft + r + 0.02, zb - 0.06], r - 0.01, 0.20, "z", 18, "body", inner=r - 0.16)
        S.cylinder("spare_rim", [0.0, ft + r + 0.02, zb - 0.06], r - 0.16, 0.14, "z", 12, "body")

    # body details
    if body_kind == "cargo":
        S.ribs("bed_plank", W, W + 0.008, bf + 0.02, bf + C["bedh"] - 0.02, bz1 + 0.04, bz0 - 0.04, 3, axis="y",
               mirror=True)
        S.ribs("tailgate_plank", -(W - 0.04), W - 0.04, bf + 0.02, bf + C["bedh"] - 0.02, bz1 - 0.008, bz1, 3,
               axis="y")
        n = max(3, int((bz0 - bz1) / 0.85))
        for i in range(n + 1):
            z = bz1 + 0.08 + (bz0 - bz1 - 0.16) * i / n
            b(f"bed_stake_l_{i}", W, W + 0.03, bf - 0.04, bf + C["bedh"] + 0.02, z - 0.04, z + 0.04)
            b(f"bed_stake_r_{i}", -(W + 0.03), -W, bf - 0.04, bf + C["bedh"] + 0.02, z - 0.04, z + 0.04)
        b("tailgate_hinge_l", W - 0.30, W - 0.20, bf - 0.04, bf + 0.02, bz1 - 0.02, bz1 + 0.04, mirror=True)
        b("tailgate_chain_l", W - 0.06, W - 0.04, bf + 0.10, bf + C["bedh"], bz1 + 0.02, bz1 + 0.06, mirror=True)
        if C.get("benches"):
            b("troop_bench_l", 0.46, W - 0.06, bf + 0.40, bf + 0.46, bz1 + 0.20, bz0 - 0.20, mirror=True)
            for i in range(3):
                z = bz1 + 0.40 + (bz0 - bz1 - 0.80) * i / 2
                b(f"troop_bench_leg_l_{i}", 0.52, 0.56, bf, bf + 0.40, z - 0.03, z + 0.03)
                b(f"troop_bench_leg_r_{i}", -0.56, -0.52, bf, bf + 0.40, z - 0.03, z + 0.03)
        if C.get("tilt"):
            th = bf + C["bedh"] + 1.05
            nb = max(3, int((bz0 - bz1) / 1.0))
            for i in range(nb):
                z = bz1 + 0.30 + (bz0 - bz1 - 0.60) * i / (nb - 1)
                b(f"tarp_bow_{i}", -(W - 0.18), W - 0.18, th + 0.02, th + 0.04, z - 0.03, z + 0.03, parent="tarp")
                b(f"tarp_strap_l_{i}", W + 0.03, W + 0.04, bf + C["bedh"], th - 0.22, z - 0.02, z + 0.02,
                  parent="tarp")
                b(f"tarp_strap_r_{i}", -(W + 0.04), -(W + 0.03), bf + C["bedh"], th - 0.22, z - 0.02, z + 0.02,
                  parent="tarp")
            b("tarp_rear_flap_l", W - 0.50, W - 0.02, bf + C["bedh"] + 0.10, th - 0.36, bz1 - 0.035, bz1 - 0.025,
              parent="tarp", mirror=True)
            b("tarp_rope", -(W - 0.04), W - 0.04, bf + C["bedh"] - 0.04, bf + C["bedh"] - 0.01, bz1 - 0.015,
              bz1 + 0.01, parent="tarp")
    elif body_kind == "tanker":
        cy = ft + 0.22 + 0.62
        for k, z in enumerate((bz0 - 0.70, bz1 + 1.10)):
            S.cylinder(f"filler_dome_{k}", [0, cy + 0.66, z], 0.20, 0.16, "y", 12, "body")
            b(f"filler_lid_{k}", -0.10, 0.10, cy + 0.74, cy + 0.78, z - 0.10, z + 0.10)
        b("walkway_rail_l", 0.34, 0.36, cy + 0.66, cy + 0.94, bz1 + 0.50, bz0 - 0.40, mirror=True)
        b("ladder_l", 0.78, 0.82, ft, cy + 0.20, bz1 + 0.40, bz1 + 0.46)
        for i in range(5):
            b(f"ladder_rung_{i}", 0.76, 0.86, ft + 0.15 + i * 0.18, ft + 0.17 + i * 0.18, bz1 + 0.36,
              bz1 + 0.50)
        S.cylinder("hose_drum", [0, ft + 0.50, bz1 - 0.02], 0.22, 0.70, "x", 14, "body")
        b("pump_door_l", 0.06, W - 0.06, ft + 0.10, cy + 0.10, bz1 - 0.012, bz1)
        b("pump_door_r", -(W - 0.06), -0.06, ft + 0.10, cy + 0.10, bz1 - 0.012, bz1)
        S.cylinder("extinguisher_l", [W - 0.12, ft + 0.30, zb - 0.30], 0.07, 0.45, "y", 10, "body", mirror=True)
        b("tank_band_0", -0.66, 0.66, cy - 0.66, cy + 0.66, bz0 - 0.62, bz0 - 0.58)
        b("tank_band_1", -0.66, 0.66, cy - 0.66, cy + 0.66, bz1 + 0.98, bz1 + 1.02)
        b("flammable_plate_l", 0.80, 0.81, cy - 0.10, cy + 0.10, bz1 + 1.60, bz1 + 2.10, mirror=True)
    elif body_kind == "fire":
        b("ladder_rack_l", 0.30, 0.42, bf + 0.82, roof + 0.20, zb - 0.06, zb + 0.02, mirror=True)
        b("ladder_rail_l", 0.30, 0.42, roof + 0.20, roof + 0.26, bz1 - 0.30, zc + 0.30, mirror=True)
        for i in range(int((zc - bz1) / 0.32)):
            z = bz1 - 0.20 + i * 0.32
            b(f"ladder_rung_{i}", -0.30, 0.30, roof + 0.21, roof + 0.24, z - 0.015, z + 0.015)
        b("ladder_rack_front_l", 0.30, 0.42, roof - 0.01, roof + 0.21, zc - 0.10, zc - 0.04, mirror=True)
        S.cylinder("hose_reel_l", [W - 0.20, bf + 0.30, bz1 + 0.30], 0.32, 0.26, "x", 16, "body", mirror=True)
        b("hose_reel_axle", -W, W, bf + 0.28, bf + 0.32, bz1 + 0.28, bz1 + 0.32)
        b("pump_outlet_l", W - 0.04, W + 0.06, ft + 0.10, ft + 0.20, bz1 + 0.20, bz1 + 0.34, mirror=True)
        b("grab_rail_l", W - 0.04, W - 0.02, bf + 0.60, bf + 0.64, bz1 + 0.70, bz0 - 0.10, mirror=True)
        b("grab_post_l", W - 0.04, W - 0.02, bf + 0.22, bf + 0.62, bz0 - 0.14, bz0 - 0.10, mirror=True)
        b("crew_step_l", W - 0.02, W + 0.18, ft - 0.10, ft - 0.06, bz1 + 0.70, bz0 - 0.10, mirror=True)
        b("crew_step_hanger_front_l", W - 0.06, W - 0.01, ft - 0.10, bf - 0.04, bz0 - 0.16, bz0 - 0.10, mirror=True)
        b("crew_step_hanger_rear_l", W - 0.06, W - 0.01, ft - 0.10, bf - 0.04, bz1 + 0.70, bz1 + 0.76, mirror=True)
        b("fire_bell_bracket", hw - 0.02, hw + 0.12, belt + 0.02, belt + 0.05, zc - 0.02, zc + 0.14)
        S.cylinder("fire_bell", [hw + 0.08, belt - 0.03, zc + 0.08], 0.09, 0.12, "y", 12, "body")
        S.cylinder("searchlight", [-(hw - 0.10), roof + 0.08, zc - 0.10], 0.10, 0.18, "z", 12, "body")
        b("white_lining_l", hw, hw + 0.006, belt - 0.06, belt - 0.03, zb + 0.30, zc, mirror=True)
        b("fire_side_lining_l", W, W + 0.006, bf + 0.12, bf + 0.16, bz1, bz0, mirror=True)
    else:
        top = bf + C["bedh"]
        if body_kind == "ambulance":
            for i, z in enumerate((bz0 - 0.80, bz0 - 1.70)):
                S.glass(f"box_window_l_{i}", W, W + 0.008, top - 0.52, top - 0.16, z - 0.32, z + 0.32)
                S.glass(f"box_window_r_{i}", -(W + 0.008), -W, top - 0.52, top - 0.16, z - 0.32, z + 0.32)
            zc_ = bz1 + 0.70
            for side, sx in (("l", 1), ("r", -1)):
                x0, x1 = sorted((sx * W, sx * (W + 0.012)))
                b(f"cross_panel_{side}", x0, x1, bf + 0.30, bf + 0.78, zc_ - 0.24, zc_ + 0.24)
                x2, x3 = sorted((sx * (W + 0.012), sx * (W + 0.022)))
                b(f"cross_bar_v_{side}", x2, x3, bf + 0.34, bf + 0.74, zc_ - 0.05, zc_ + 0.05)
                b(f"cross_bar_h_{side}", x2, x3, bf + 0.49, bf + 0.59, zc_ - 0.20, zc_ + 0.20)
            b("cross_panel_roof", -0.30, 0.30, top + 0.06, top + 0.07, bz0 - 1.20, bz0 - 0.60)
            b("cross_bar_roof_a", -0.05, 0.05, top + 0.07, top + 0.08, bz0 - 1.14, bz0 - 0.66)
            b("cross_bar_roof_b", -0.24, 0.24, top + 0.07, top + 0.08, bz0 - 0.95, bz0 - 0.85)
            b("stretcher_rack_l", 0.30, W - 0.03, bf + 0.55, bf + 0.58, bz1 + 0.10, bz0 - 0.10, mirror=True)
            b("stretcher_l", 0.34, W - 0.10, bf + 0.58, bf + 0.64, bz1 + 0.20, bz0 - 0.30, mirror=True)
            b("stretcher_rack_upper_l", 0.30, W - 0.03, bf + 0.97, bf + 1.00, bz1 + 0.10, bz0 - 0.10, mirror=True)
            b("stretcher_upper_l", 0.34, W - 0.10, bf + 1.00, bf + 1.06, bz1 + 0.20, bz0 - 0.30, mirror=True)
            b("attendant_seat", -0.26, 0.26, bf, bf + 0.40, bz0 - 0.50, bz0 - 0.10)
            S.glass("door_rear_window_l", 0.18, W - 0.20, top - 0.56, top - 0.24, bz1 - 0.03, bz1 - 0.02,
                    parent="$door_rear_left")
            S.glass("door_rear_window_r", -(W - 0.20), -0.18, top - 0.56, top - 0.24, bz1 - 0.03, bz1 - 0.02,
                    parent="$door_rear_right")
        else:
            S.glass("box_window_l_0", W, W + 0.008, top - 0.52, top - 0.20, bz0 - 0.80, bz0 - 0.30)
            S.glass("box_window_r_0", -(W + 0.008), -W, top - 0.52, top - 0.20, bz0 - 0.80, bz0 - 0.30)
            S.cylinder("stove_chimney", [-(W - 0.25), top + 0.22, bz0 - 0.40], 0.06, 0.40, "y", 10, "body")
            b("tool_locker_l", W, W + 0.10, ft - 0.30, bf - 0.10, bz1 + 0.30, bz0 - 0.60, mirror=True)
            b("locker_handle_l", W + 0.10, W + 0.12, ft - 0.20, ft - 0.16, bz1 + 0.60, bz1 + 0.80, mirror=True)
            b("workbench", -(W - 0.03), -(W - 0.60), bf + 0.70, bf + 0.76, bz1 + 0.40, bz0 - 0.50)
            b("vice", -(W - 0.20), -(W - 0.40), bf + 0.76, bf + 0.88, bz1 + 0.60, bz1 + 0.80)
            b("lathe_bed", 0.20, W - 0.10, bf, bf + 0.80, bz1 + 0.30, bz1 + 1.30)
            b("roof_rack_l", W - 0.20, W - 0.16, top + 0.06, top + 0.16, bz1 + 0.20, bz0 - 0.20, mirror=True)
        b("door_rear_handle", 0.04, 0.08, bf + 0.60, bf + 0.80, bz1 - 0.045, bz1 - 0.02, parent="$door_rear_left")
        b("door_rear_hinge_l", W - 0.04, W + 0.02, bf + 0.30, bf + 0.40, bz1 - 0.04, bz1 + 0.04, mirror=True)
        b("box_rib_l", W, W + 0.015, bf, top, bz0 - 0.40, bz0 - 0.36, mirror=True)

    # ================================================================ layout for the MTS definition
    wheels = []
    wheels.append(dict(pos=[C["trk"], r, FA], steer=True, mirror=False))
    wheels.append(dict(pos=[-C["trk"], r, FA], steer=True, mirror=True))
    for z in axles_r:
        xs = [duals[0], duals[1]] if duals else [C["rear_x"]]
        for x in xs:
            wheels.append(dict(pos=[x, r, z], steer=False, mirror=False))
            wheels.append(dict(pos=[-x, r, z], steer=False, mirror=True))
    seat_y = cf + 0.28
    seat_z = (bench_z0 + bench_z1) / 2 + 0.04
    seats = [dict(pos=[swx, seat_y, seat_z], controller=True, dismount=[hw + 0.75, 0.3, seat_z + 0.4]),
             dict(pos=[-swx, seat_y, seat_z], controller=False, dismount=[-(hw + 0.75), 0.3, seat_z + 0.4])]
    crates, barrels = [], []
    if body_kind == "cargo":
        if C.get("benches"):
            n = max(2, int((bz0 - bz1 - 0.4) / 0.75))
            for i in range(n):
                z = bz0 - 0.55 - i * (bz0 - bz1 - 1.0) / max(1, n - 1)
                for sx in (1, -1):
                    seats.append(dict(pos=[sx * (W - 0.32), bf + 0.42, round(z, 3)], controller=False,
                                      dismount=[sx * 0.4, 0.3, bz1 - 1.0]))
        else:
            for i, z in enumerate((bz0 - 0.55, bz0 - 1.35)):
                for sx in (1, -1):
                    seats.append(dict(pos=[sx * (W - 0.40), bf + 0.10, round(z, 3)], controller=False,
                                      dismount=[sx * 0.4, 0.3, bz1 - 1.0]))
        crates.append(dict(pos=[0, bf + 0.40, round(bz1 + 0.55, 3)], part="su_storage_truck"))
    elif body_kind == "tanker":
        barrels.append(dict(pos=[0, ft + 0.84, round(bz1 + 0.17, 3)], part="su_barrel_fuel"))
    elif body_kind == "fire":
        for i, z in enumerate((bz0 - 0.40, bz0 - 1.10, bz0 - 1.80)):
            for sx in (1, -1):
                seats.append(dict(pos=[sx * (W - 0.24), bf + 0.42, round(z, 3)], controller=False,
                                  dismount=[sx * (W + 0.80), 0.3, round(z, 3)]))
        barrels.append(dict(pos=[0, bf + 0.40, round(bz1 + 1.40, 3)], part="su_barrel_water"))
    elif body_kind == "ambulance":
        seats.append(dict(pos=[0, bf + 0.36, round(bz0 - 0.30, 3)], controller=False, dismount=[0.4, 0.3, bz1 - 1.0]))
        for sx in (1, -1):
            seats.append(dict(pos=[sx * (W - 0.40), bf + 0.62, round((bz0 + bz1) / 2 - 0.20, 3)], controller=False,
                              dismount=[sx * 0.4, 0.3, bz1 - 1.0], laying=True))
        crates.append(dict(pos=[0, bf + 0.35, round(bz1 + 0.45, 3)], part="su_storage_medical"))
    else:
        seats.append(dict(pos=[-(W - 0.40), bf + 0.40, round(bz0 - 0.40, 3)], controller=False,
                          dismount=[0.4, 0.3, bz1 - 1.0]))
        crates.append(dict(pos=[0, bf + 0.40, round(bz1 + 0.50, 3)], part="su_storage_workshop"))
    top_y = max(roof, bf + C["bedh"] + (1.10 if C.get("tilt") else 0.08))
    bodyboxes = []
    nz = max(3, int((FRONT - REAR) / 1.2))
    for i in range(nz):
        z0 = REAR + (FRONT - REAR) * i / nz
        z1 = REAR + (FRONT - REAR) * (i + 1) / nz
        zm = (z0 + z1) / 2
        if zm > zc:      # bonnet
            yt = by
            w = 2 * max(bw, 0.5)
        elif zm > zb:    # cab
            yt = roof
            w = 2 * hw
        else:
            yt = top_y
            w = 2 * W
        y0 = ft - 0.10
        for xs in ((w / 4, ), (-w / 4, )):
            bodyboxes.append([round(xs[0], 3), round((y0 + yt) / 2, 3), round(zm, 3), round(min(w / 2, 1.2), 3),
                              round(yt - y0, 3)])
    S.layout = dict(
        kind="truck", wheels=wheels, wheel=C["wheel"], seats=seats, crates=crates, barrels=barrels,
        engine=[0, (ft + by) / 2, round((zc + zg) / 2, 3)],
        exhaust=[-0.59, ft - 0.27, round(REAR + 0.50, 3)],
        hitch=[0, ft - 0.06, round(REAR - 0.12, 3)],
        steering=dict(center=[swx, swy, swz], tilt=38 if not POST else 30),
        doors=[dict(obj="$door_l", hinge=[hw, (cf + belt) / 2, zc - 0.02], sign=-1),
               dict(obj="$door_r", hinge=[-hw, (cf + belt) / 2, zc - 0.02], sign=1)]
              + ([dict(obj="$door_rear_left", hinge=[W - 0.04, bf + 0.6, REAR], sign=-1),
                  dict(obj="$door_rear_right", hinge=[-(W - 0.04), bf + 0.6, REAR], sign=1)]
                 if body_kind in ("ambulance", "workshop") else []),
        headlights=[[s, x, y, z] for s, x, y, z in hl], body=bodyboxes,
        size=[round(FRONT - REAR, 3), round(2 * max(W, xo), 3), round(top_y, 3)],
        siren=body_kind in ("fire", "ambulance"), diesel=False,
    )

    P = C["paint"]
    rules = [
        {"match": "glass|windscreen|rear_window|box_window", "material": "glass", "color": "#a9bcc4"},
        {"match": "lens", "material": "emissive", "color": "#fff1c8"},
        {"match": "brakelight", "material": "emissive", "color": "#e02818"},
        {"match": "taillight_(l|r|left|right)$", "material": "glass", "color": "#7a1f1a"},
        {"match": "tyre", "material": "rubber", "color": "#252626"},
        {"match": "tarp|canvas|stretcher_", "material": "cloth", "color": "#5d5f48"},
        {"match": "bed_|tailgate_plank|troop_bench|cab_plank|fire_bench$|fire_bench_l|fire_bench_r|workbench",
         "material": "wood", "color": "#6b5a43"},
        {"match": "bench_seat|bench_back|attendant", "material": "leather", "color": "#3b3631"},
        {"match": "steering_rim|steering_hub|steering_spoke|gear_lever|handbrake", "material": "plastic",
         "color": "#1d1b19"},
        {"match": "cross_bar|flammable", "material": "matte", "color": "#a52a22"},
        {"match": "cross_panel|lining|plate_", "material": "matte", "color": "#dcd8cb"},
        {"match": "instrument|gauge", "material": "matte", "color": "#1a1a1a"},
        {"match": "badge|nameplate|fire_bell|searchlight|hose_reel|pump_outlet", "material": "metal",
         "color": "#b8963e" if body_kind == "fire" else "#c6cacd"},
        {"match": "grille_bar|grille_spine|grille_frame|grille_surround|radiator_header" if C["grille"] == "horiz"
         else "grille_frame", "material": "metal", "color": "#c6cacd" if POST else "#5a5c58"},
        {"match": "frame_rail|crossmember|axle|diff|prop_shaft|spring|engine|exhaust|drum|hitch|hinge|handle|cap|"
                  "crank|tow_hook|bracket|wiper|mirror_arm|bumper|grille|radiator_core|horn|chain|rim|filler|"
                  "steering_column|pedal|battery|rail|ladder|rack|vent|bogie|trunnion|transfer|winch|step|stake|"
                  "post_|tunnel|floor|bearer|saddle|band|dome|lid|walkway|vice|lathe|chimney|tow_bar|"
                  "rope|extinguisher|hanger", "material": "metal", "color": "#4a4c48"},
        {"match": "cistern|tank_|pump_", "material": "metal", "color": P},
        {"match": ".*", "material": "metal", "color": P,
         "pattern": [{"type": "speckle", "color": P, "density": 0.04}]},
    ]
    S.write(rules)


if __name__ == "__main__":
    for k in sys.argv[1:] or list(TRUCKS):
        build_truck(k, TRUCKS[k])
