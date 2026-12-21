"""Blockbench MCP specs for the Soviet agricultural and industrial tractors at 1:1 scale (MTS axes: +Z front).

Wheeled (steel-lugged wheels are separate MTS parts, the body carries fenders, platform and steering):
  su_stz_1      STZ-1 (STZ 15/30, 1930-1937): 3.40 x 1.85 x 1.75 m, wb 2.13 m, kerosene, standard tread
  su_universal  Universal U-2 (Krasny Putilovets, 1934-1940): 3.15 x 1.90 x 1.86 m, tricycle row-crop tractor
Crawlers (tracks are part of the body; road wheels, sprocket and idler spin as $wheel_<side><n>, the upper run moves
as $track_<side> and the lower run as $lower_<side>, driven by hna_spin*/hna_phase* from TankVisuals):
  su_kommunar   Kommunar (1924-1931): 4.60 x 2.00 x 2.50 m, artillery and logging crawler, engine under a long box
  su_stz_3      STZ-3 (STZ-NATI 1TA, 1937-1949): 3.69 x 1.86 x 2.21 m, track gauge 1.435 m
  su_s_60       S-60 Stalinets (1933-1937): 4.07 x 2.42 x 2.72 m, gauge 1.88 m, kerosene
  su_s_65       S-65 Stalinets (1937-1941): 4.09 x 2.42 x 2.72 m, the diesel S-60 with a closed cab
  su_dt_54      DT-54 (1949-1963): 3.66 x 1.865 x 2.30 m, gauge 1.435 m, diesel with closed cab
Every spec writes a `layout` block for the MTS definition. Usage: python -I gen_su_tractors.py [id ...]
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vb_su import Spec

TRACTORS = {
    "su_stz_1": dict(kind="wheeled", wb=2.13, rf=0.40, rr=0.64, tf=0.62, tr=0.78, front=1.48, rear=-1.92,
                     hood_w=0.30, hood_y=1.32, rad_h=1.48, tricycle=False, paint="#4f5a3d", trim="#a3281f",
                     subject="1932 STZ-1 Soviet wheeled tractor (Stalingrad copy of the International 15-30): cast "
                             "frame, tall radiator with side shutters, narrow engine hood with fuel tank on top, "
                             "vertical exhaust and air intake stacks, big steel rear wheels with angle lugs under "
                             "curved fenders, open operator platform with pan seat, grey-green with red wheels"),
    "su_universal": dict(kind="wheeled", wb=2.13, rf=0.40, rr=0.64, tf=0.15, tr=0.82, front=1.36, rear=-1.79,
                         hood_w=0.27, hood_y=1.36, rad_h=1.48, tricycle=True, paint="#5a5f44", trim="#8f2a20",
                         subject="1936 Universal U-2 Soviet row-crop tractor (Krasny Putilovets, Farmall pattern): "
                                 "tricycle layout with twin close-set front wheels on a vertical pedestal, tall "
                                 "narrow hood, long steering shaft along the hood, high rear seat between tall "
                                 "steel rear wheels, grey-green with red wheels"),
    "su_kommunar": dict(kind="crawler", L=2.30, gauge=0.80, tw=0.34, r_spr=0.34, r_idl=0.32, r_rw=0.15, n_rw=6,
                        front=2.30, rear=-2.30, body_w=0.62, body_y=1.62, cab="open_rear", paint="#4c5439",
                        subject="1928 Kommunar Soviet heavy crawler tractor (Kharkov, Hanomag pattern): long "
                                "box-shaped engine housing with radiator at the front, high track frames with six "
                                "small road wheels per side, driver's open position at the rear, used to tow "
                                "artillery and logging sleds, dark green"),
    "su_stz_3": dict(kind="crawler", L=1.62, gauge=0.7175, tw=0.31, r_spr=0.33, r_idl=0.30, r_rw=0.21, n_rw=4,
                     front=1.80, rear=-1.89, body_w=0.40, body_y=1.42, cab="canopy", paint="#4e5a3a",
                     subject="1938 STZ-3 (STZ-NATI) Soviet crawler tractor: narrow engine hood with radiator grille, "
                             "fuel tank before the operator, two-bogie suspension with four road wheels per side, "
                             "raised rear sprocket and front idler, open operator seat under a canopy roof, "
                             "olive green"),
    "su_s_60": dict(kind="crawler", L=2.30, gauge=0.94, tw=0.50, r_spr=0.42, r_idl=0.42, r_rw=0.20, n_rw=5,
                    front=2.08, rear=-1.99, body_w=0.52, body_y=1.74, cab="canopy", paint="#4a4f3a",
                    subject="1934 S-60 Stalinets Soviet heavy crawler tractor (Chelyabinsk, Caterpillar Sixty pattern): "
                            "big radiator with STALINETS plate, long tall engine hood, wide tracks with five road "
                            "wheels and large front idler and rear sprocket, open platform with canopy roof, "
                            "dark grey-green"),
    "su_s_65": dict(kind="crawler", L=2.30, gauge=0.94, tw=0.50, r_spr=0.42, r_idl=0.42, r_rw=0.20, n_rw=5,
                    front=2.10, rear=-1.99, body_w=0.52, body_y=1.74, cab="closed", paint="#4b513a",
                    subject="1938 S-65 Stalinets Soviet diesel crawler tractor: S-60 chassis with diesel engine and "
                            "starting engine, big radiator, long engine hood, wide tracks with five road wheels, "
                            "closed steel-and-glass operator cab, used as artillery tractor, dark grey-green"),
    "su_dt_54": dict(kind="crawler", L=1.62, gauge=0.7175, tw=0.39, r_spr=0.34, r_idl=0.32, r_rw=0.21, n_rw=4,
                     front=1.78, rear=-1.88, body_w=0.42, body_y=1.44, cab="closed", paint="#4d5c3f",
                     subject="1950 DT-54 Soviet diesel crawler tractor: rounded engine hood with horizontal grille, "
                             "two-bogie suspension with four road wheels per side, rear sprocket and front idler, "
                             "closed cab with large windows behind the engine, green"),
}


def build_wheeled(tid, C):
    S = Spec(tid, C["subject"],
             {"paint": C["paint"], "trim": C["trim"], "metal": "#3f4240", "tyre": "#3a3a36", "seat": "#5e5a54",
              "lens": "#fff1c8"},
             ["radiator with shutters", "steel lug wheels", "open operator platform"], cabin_cam=None)
    S.jitter = True
    b, sl, sx_ = S.box, S.slope, S.slope_x
    wb, rf, rr, tf, tr = C["wb"], C["rf"], C["rr"], C["tf"], C["tr"]
    FA, RA = wb / 2, -wb / 2
    FRONT, REAR = C["front"], C["rear"]
    hw, hy = C["hood_w"], C["hood_y"]
    TRI = C["tricycle"]
    fy0 = 0.48                              # bottom of the cast frame / engine sump
    fy1 = 0.92                              # top of the frame rails
    zr = FRONT - 0.26                       # radiator rear face
    zd = RA + 0.42                          # dashboard / firewall
    seat = [0.0, rr * 2 + 0.06 if TRI else 1.30, RA - 0.36]
    sw = [0.0, seat[1] + 0.34, RA + 0.10]
    S.cabin_cam = [[0.0, seat[1] + 0.95, RA - 0.90], [0.0, hy, FA]]

    S.group("$steering_wheel", [sw[0], sw[1], sw[2]], [55, 0, 0])
    hl = [("l", hw + 0.10, C["rad_h"] - 0.30, FRONT - 0.05), ("r", -(hw + 0.10), C["rad_h"] - 0.30, FRONT - 0.05)]
    for s, x, y, z in hl:
        S.group(f"&headlight_{s}", [x, y, z])
    for s, x in (("l", 0.36), ("r", -0.36)):
        S.group(f"&taillight_{s}", [x, 1.04, REAR + 0.16])

    # ---- cast frame, engine and transmission
    b("frame_rail_l", 0.26, 0.34, fy0 + 0.20, fy1, zd - 0.30, FRONT - 0.20, mirror=True)
    b("engine_sump", -0.26, 0.26, fy0, fy0 + 0.30, zd, zr - 0.10)
    b("engine_block", -0.24, 0.24, fy0 + 0.28, hy - 0.06, zd + 0.06, zr - 0.06)
    b("cylinder_head", -0.20, 0.20, hy - 0.08, hy - 0.02, zd + 0.10, zr - 0.10)
    b("transmission_case", -0.36, 0.36, rr - 0.24, fy1 + 0.04, RA - 0.30, zd)
    b("final_drive_l", 0.34, tr - 0.17, rr - 0.12, rr + 0.12, RA - 0.12, RA + 0.12, mirror=True)
    b("rear_axle_hub_l", tr - 0.17, tr - 0.12, rr - 0.08, rr + 0.08, RA - 0.08, RA + 0.08, mirror=True)
    b("flywheel_housing", -0.30, 0.30, fy0 + 0.04, fy1, zd - 0.06, zd + 0.10)
    # ---- radiator and hood
    rh = C["rad_h"]
    b("radiator_shell", -(hw + 0.06), hw + 0.06, fy0 + 0.02, rh, zr, FRONT - 0.04)
    b("radiator_top_tank", -(hw + 0.04), hw + 0.04, rh, rh + 0.08, zr + 0.02, FRONT - 0.06)
    b("radiator_base", -(hw + 0.08), hw + 0.08, fy0 - 0.04, fy0 + 0.06, zr - 0.02, FRONT - 0.02)
    b("hood_top", -hw, hw, hy, hy + 0.04, zd - 0.02, zr + 0.02)
    b("hood_side_l", hw - 0.03, hw, fy1 - 0.04, hy + 0.02, zd - 0.02, zr + 0.02, mirror=True)
    b("dash_plate", -(hw + 0.10), hw + 0.10, fy1 - 0.10, hy + 0.10, zd - 0.06, zd)
    S.cylinder("fuel_tank", [0, hy + 0.20, (zd + zr) / 2], 0.18, zr - zd - 0.10, "z", 16, "body")
    b("fuel_tank_saddle_l", 0.04, 0.16, hy + 0.02, hy + 0.10, zd + 0.10, zd + 0.20, mirror=True)
    b("fuel_tank_saddle_front_l", 0.04, 0.16, hy + 0.02, hy + 0.10, zr - 0.20, zr - 0.10, mirror=True)
    # ---- front axle
    if TRI:
        b("front_pedestal", -0.10, 0.10, rf + 0.10, fy0 + 0.10, FA - 0.10, FA + 0.10)
        b("front_spindle", -(tf + 0.02), tf + 0.02, rf - 0.04, rf + 0.04, FA - 0.04, FA + 0.04)
        b("front_fork", -0.12, 0.12, rf + 0.02, rf + 0.12, FA - 0.08, FA + 0.08)
    else:
        b("front_axle", -(tf - 0.04), tf - 0.04, rf - 0.04, rf + 0.06, FA - 0.05, FA + 0.05)
        b("front_axle_pivot", -0.08, 0.08, rf + 0.04, fy0 + 0.06, FA - 0.08, FA + 0.08)
        b("front_spindle_l", tf - 0.06, tf - 0.02, rf - 0.08, rf + 0.08, FA - 0.04, FA + 0.04, mirror=True)
    # ---- rear fenders (quarter arcs over the drive wheels) and the operator platform
    fx0, fx1 = tr - 0.18, tr + 0.18
    n = 6
    R = rr + 0.08
    for i in range(n):                       # arc from ahead of the axle over the top to behind it
        a0, a1 = math.radians(25 + 140 * i / n), math.radians(25 + 140 * (i + 1) / n)
        za, ya = RA + R * math.cos(a0), rr + R * math.sin(a0)
        zb, yb = RA + R * math.cos(a1), rr + R * math.sin(a1)
        sl(f"fender_seg_{i}_l", fx0, fx1, za, ya, zb, yb, t=0.03, mirror=True)
    # inner fender plate stepped to follow the arc so the fender is closed against the transmission
    b("fender_web_l", fx0 - 0.03, fx0, fy1 - 0.02, rr + R * 0.97, RA - 0.25, RA + 0.25, mirror=True)
    yh = rr + math.sqrt(R * R - 0.55 * 0.55) + 0.02
    b("fender_web_front_l", fx0 - 0.03, fx0, fy1 - 0.02, yh, RA + 0.24, RA + 0.55, mirror=True)
    b("fender_web_rear_l", fx0 - 0.03, fx0, fy1 - 0.02, yh, RA - 0.55, RA - 0.24, mirror=True)
    b("fender_bracket_l", 0.34, fx0, fy1 - 0.06, fy1 + 0.02, RA - 0.30, RA - 0.20, mirror=True)
    py = fy1 - 0.06
    b("platform", -(fx0 - 0.01), fx0 - 0.01, py - 0.03, py, REAR + 0.10, RA - 0.10)
    b("platform_hanger_l", 0.30, 0.36, py - 0.03, fy1, RA - 0.36, RA - 0.10, mirror=True)
    b("seat_spring", -0.03, 0.03, py, seat[1] - 0.06, RA - 0.50, RA - 0.44)
    b("seat_spring_bar", -0.03, 0.03, seat[1] - 0.10, seat[1] - 0.04, RA - 0.50, seat[2] + 0.06)
    b("drawbar", -0.30, 0.30, rr - 0.30, rr - 0.24, REAR + 0.02, RA - 0.20)
    b("drawbar_hanger_l", 0.24, 0.30, rr - 0.30, rr - 0.16, RA - 0.36, RA - 0.20, mirror=True)
    b("drawbar_pin", -0.03, 0.03, rr - 0.36, rr - 0.18, REAR + 0.06, REAR + 0.12)

    # ---- details
    S.details()
    S.ribs("radiator_core", -(hw - 0.02), hw - 0.02, fy0 + 0.12, rh - 0.08, FRONT - 0.045, FRONT - 0.03, 10,
           axis="y")
    S.ribs("radiator_shutter", hw + 0.06, hw + 0.075, fy0 + 0.16, rh - 0.12, zr + 0.04, FRONT - 0.10, 7,
           axis="y", mirror=True)
    b("radiator_cap", -0.04, 0.04, rh + 0.08, rh + 0.13, zr + 0.06, zr + 0.14)
    b("crank_handle", -0.02, 0.02, fy0 + 0.20, fy0 + 0.24, FRONT - 0.04, FRONT + 0.10)
    b("name_plate", -0.16, 0.16, rh - 0.10, rh - 0.02, FRONT - 0.05, FRONT - 0.035)
    for s, x, y, z in hl:
        S.cylinder(f"headlight_{s}", [x, y, z], 0.07, 0.10, "z", 12, "body")
        S.cylinder(f"headlight_lens_{s}", [x, y, z + 0.055], 0.06, 0.012, "z", 12, f"&headlight_{s}")
        b(f"headlight_bracket_{s}", min(x, x - math.copysign(0.10, x)), max(x, x - math.copysign(0.10, x)),
          y - 0.02, y + 0.02, z - 0.04, z)
    S.cylinder("exhaust_stack", [-0.12, hy + 0.36, zr - 0.26], 0.045, 0.60, "y", 10, "body")
    S.cylinder("exhaust_cap", [-0.12, hy + 0.68, zr - 0.26], 0.06, 0.04, "y", 10, "body")
    S.cylinder("air_intake", [0.12, hy + 0.30, zr - 0.26], 0.05, 0.48, "y", 10, "body")
    S.cylinder("air_cleaner", [0.12, hy + 0.58, zr - 0.26], 0.08, 0.12, "y", 12, "body")
    b("magneto", 0.24, 0.32, fy1 - 0.10, fy1 + 0.08, zr - 0.40, zr - 0.24)
    b("carburettor", -0.32, -0.24, fy1 - 0.04, fy1 + 0.10, zd + 0.30, zd + 0.46)
    S.ribs("hood_louvre", hw, hw + 0.01, fy1 + 0.04, hy - 0.04, zd + 0.10, zr - 0.10, 6, axis="z", mirror=True)
    # steering: column from the dash to the steering box over the front axle
    zc0 = sw[2] + 0.06
    if TRI:
        L = math.hypot(FA - zc0, (sw[1] - 0.05) - (hy + 0.06))
        ang = math.degrees(math.atan2((sw[1] - 0.05) - (hy + 0.06), FA - zc0))
        b("steering_shaft", -0.02, 0.02, (sw[1] + hy) / 2 - 0.02, (sw[1] + hy) / 2 + 0.02,
          (FA + zc0) / 2 - L / 2, (FA + zc0) / 2 + L / 2, rot=[ang, 0, 0], origin=[0, (sw[1] + hy) / 2, (FA + zc0) / 2])
        b("steering_gearbox", -0.08, 0.08, hy - 0.04, hy + 0.10, FA - 0.10, FA + 0.06)
        b("shaft_support", -0.03, 0.03, hy, hy + 0.24, zd + 0.30, zd + 0.36)
    else:
        b("steering_column", 0.0 - 0.025, 0.025, hy - 0.10, sw[1], sw[2] - 0.02, sw[2] + 0.30,
          rot=[-55, 0, 0], origin=[0, (hy + sw[1]) / 2 - 0.05, sw[2] + 0.14])
        b("steering_rod_l", 0.18, 0.22, fy0 + 0.04, fy0 + 0.08, zd, FA - 0.04, mirror=False)
        b("steering_box", 0.14, 0.26, fy0 + 0.02, fy1, zd + 0.02, zd + 0.16)
    S.cylinder("steering_rim", sw, 0.21, 0.03, "y", 16, "$steering_wheel", inner=0.185)
    S.cylinder("steering_hub", sw, 0.05, 0.05, "y", 10, "$steering_wheel")
    b("steering_spoke", -0.19, 0.19, sw[1] - 0.012, sw[1] + 0.012, sw[2] - 0.012, sw[2] + 0.012,
      parent="$steering_wheel")
    b("seat_pan", -0.22, 0.22, seat[1] - 0.06, seat[1], seat[2] - 0.20, seat[2] + 0.20)
    b("seat_pan_rim", -0.24, 0.24, seat[1], seat[1] + 0.10, seat[2] - 0.22, seat[2] - 0.17)
    b("clutch_lever", 0.20, 0.23, py, py + 0.70, RA - 0.02, RA + 0.02)
    b("gear_lever", -0.15, -0.12, py, py + 0.62, RA + 0.02, RA + 0.06)
    b("throttle_lever", 0.05, 0.08, hy + 0.02, hy + 0.18, zd - 0.04, zd)
    b("tool_box", -(fx0 - 0.02), -(fx0 - 0.32), py, py + 0.18, REAR + 0.14, REAR + 0.40)
    for s, x in (("l", 0.36), ("r", -0.36)):
        b(f"taillight_{s}", x - 0.04, x + 0.04, 1.00, 1.08, REAR + 0.10, REAR + 0.16, parent=f"&taillight_{s}")
    b("taillight_bracket", -0.42, 0.42, 0.98, 1.00, REAR + 0.10, RA - 0.30)
    b("pto_shaft", -0.04, 0.04, rr - 0.14, rr - 0.06, REAR + 0.02, RA - 0.28)

    front = [dict(pos=[tf, rf, FA], steer=True, mirror=False), dict(pos=[-tf, rf, FA], steer=True, mirror=True)]
    S.layout = dict(
        kind="wheeled_tractor", wheel_front="su_wheel_tractor_front", wheel_rear="su_wheel_tractor_rear",
        wheels=front + [dict(pos=[tr, rr, RA], steer=False, mirror=False, rear=True),
                        dict(pos=[-tr, rr, RA], steer=False, mirror=True, rear=True)],
        seats=[dict(pos=[0, seat[1] - 0.02, seat[2]], controller=True, dismount=[tr + 0.80, 0.3, RA - 0.20])],
        crates=[dict(pos=[-(fx0 - 0.17), py + 0.10, REAR + 0.27], part="su_storage_agri")], barrels=[],
        engine=[0, (fy0 + hy) / 2, round((zd + zr) / 2, 3)], exhaust=[-0.12, round(hy + 0.70, 3), round(zr - 0.26, 3)],
        exhaust_up=True, hitch=[0, rr - 0.30, round(REAR + 0.06, 3)],
        steering=dict(center=sw, tilt=55, axis_y=True), doors=[],
        headlights=[[s, x, y, z] for s, x, y, z in hl],
        body=[[0, 0.95, round((zd + FRONT) / 2, 3), 2 * hw + 0.2, 1.0], [0, 1.0, round(RA - 0.20, 3), 2 * fx0, 1.1]],
        size=[round(FRONT - REAR, 3), round(2 * (tr + 0.15), 3), round(max(hy + 0.70, sw[1] + 0.1), 3)],
        siren=False, diesel=False,
    )
    return S


def build_crawler(tid, C):
    S = Spec(tid, C["subject"],
             {"paint": C["paint"], "metal": "#3d403d", "track": "#2f302d", "glass": "#a9bcc4", "seat": "#4e4a44",
              "lens": "#fff1c8"},
             ["crawler tracks with road wheels", "radiator and engine hood", "operator position"], cabin_cam=None)
    S.jitter = True
    b, sl, sx_ = S.box, S.slope, S.slope_x
    L, g, tw = C["L"], C["gauge"], C["tw"]
    r_s, r_i, r_w, n = C["r_spr"], C["r_idl"], C["r_rw"], C["n_rw"]
    FRONT, REAR = C["front"], C["rear"]
    bw, by = C["body_w"], C["body_y"]
    th = 0.035                                   # track plate thickness
    z_i = L / 2 + r_i * 0.55                     # idler centre (front)
    y_i = r_i + 0.02
    z_s = -L / 2 - r_s * 0.45                    # sprocket centre (rear, raised)
    y_s = r_s + 0.16
    yt = max(y_i + r_i, y_s + r_s)               # top run height
    ft = yt + 0.06                               # track frame / mainframe top
    COMMUNAR = C["cab"] == "open_rear"
    cab_w = g + tw / 2 - 0.02 if L < 2 else g - 0.05
    if COMMUNAR:
        yt = max(y_i + r_i, y_s + r_s) + 0.10
        ft = yt + 0.04
    zr = FRONT - 0.30                            # radiator rear face
    zd = z_s + r_s + 0.55                        # dash / cab front
    if C["cab"] == "closed":
        zd = -0.25 if L < 2 else -0.20
    swh = ft + 0.95
    S.cabin_cam = [[0.0, ft + 1.6, REAR - 0.6], [0.0, ft + 0.6, zd + 0.4]]

    # ---- groups: spinning wheels and moving track runs per side
    wheels = []
    road = [(-L / 2 + 0.12 + (L - 0.24) * i / (n - 1)) for i in range(n)]
    for s, sx in (("l", 1), ("r", -1)):
        x = sx * g
        k = 0
        for zz in road:
            S.group(f"$wheel_{s}{k}", [x, r_w + th, zz]); wheels.append((s, k, [x, r_w + th, zz], r_w)); k += 1
        S.group(f"$wheel_{s}{k}", [x, y_i, z_i]); wheels.append((s, k, [x, y_i, z_i], r_i)); k += 1
        S.group(f"$wheel_{s}{k}", [x, y_s, z_s]); wheels.append((s, k, [x, y_s, z_s], r_s)); k += 1
        S.group(f"$track_{s}", [x, yt, 0])
        S.group(f"$lower_{s}", [x, 0, 0])
    if COMMUNAR:
        S.group("$steering_wheel", [0.0, swh, zd - 0.30], [50, 0, 0])
    hl = [("l", bw + 0.08, by - 0.30, FRONT - 0.04), ("r", -(bw + 0.08), by - 0.30, FRONT - 0.04)]
    for s_, x_, y_, z_ in hl:
        S.group(f"&headlight_{s_}", [x_, y_, z_])
    for s_, x_ in (("l", g), ("r", -g)):
        S.group(f"&taillight_{s_}", [x_, ft + 0.10, REAR + 0.06])
    if C["cab"] == "closed":
        S.group("$door_l", [cab_w, ft + 0.6, zd - 0.06])
        S.group("$door_r", [-cab_w, ft + 0.6, zd - 0.06])

    # ---- tracks
    for s, sx in (("l", 1), ("r", -1)):
        x0, x1 = sorted((sx * (g - tw / 2), sx * (g + tw / 2)))
        xi0, xi1 = sorted((sx * (g - tw / 2 + 0.03), sx * (g + tw / 2 - 0.03)))
        # static belt: ground run, top run and the wraps round idler and sprocket
        b(f"track_ground_{s}", x0, x1, 0.0, th, road[0] - 0.05, road[-1] + 0.05)
        b(f"track_top_{s}", x0, x1, yt - th, yt, z_s, z_i)
        m = 6
        for j in range(m):                           # front wrap around the idler
            a0 = math.radians(90 - 180 * j / m)
            a1 = math.radians(90 - 180 * (j + 1) / m)
            R = r_i + th / 2
            za, ya = z_i + R * math.cos(a0), y_i + R * math.sin(a0)
            zb, yb = z_i + R * math.cos(a1), y_i + R * math.sin(a1)
            sl(f"track_wrap_front_{j}_{s}", x0, x1, za, ya, zb, yb, t=th)
        for j in range(m):                           # rear wrap around the sprocket
            a0 = math.radians(90 + 180 * j / m)
            a1 = math.radians(90 + 180 * (j + 1) / m)
            R = r_s + th / 2
            za, ya = z_s + R * math.cos(a0), y_s + R * math.sin(a0)
            zb, yb = z_s + R * math.cos(a1), y_s + R * math.sin(a1)
            sl(f"track_wrap_rear_{j}_{s}", x0, x1, za, ya, zb, yb, t=th)
        # ramps from the ground run up to the idler and sprocket bottoms
        sl(f"track_ramp_front_{s}", x0, x1, road[-1] + 0.04, th / 2, z_i, y_i - r_i - th / 2 + 0.005, t=th)
        sl(f"track_ramp_rear_{s}", x0, x1, z_s, y_s - r_s - th / 2 + 0.005, road[0] - 0.04, th / 2, t=th)
        # track frame (roller frame) carrying the road wheels
        b(f"track_frame_{s}", xi0, xi1, r_w + th + 0.06, r_w * 2 + th + 0.10, road[0] - 0.10, z_i - 0.08)
        b(f"track_frame_inner_{s}", *sorted((sx * (g - tw / 2 - 0.08), sx * (g - tw / 2 + 0.02))),
          r_w + th, ft - 0.02, z_s + 0.10, z_i - 0.16)
        # spinning wheels
        k = 0
        for zz in road:
            S.cylinder(f"road_wheel_{s}{k}", [sx * g, r_w + th, zz], r_w, tw - 0.08, "x", 14, f"$wheel_{s}{k}")
            b(f"road_wheel_spoke_{s}{k}", *sorted((sx * (g + tw / 2 - 0.04), sx * (g + tw / 2 - 0.03))),
              r_w + th - r_w * 0.75, r_w + th + r_w * 0.75, zz - 0.02, zz + 0.02, parent=f"$wheel_{s}{k}")
            k += 1
        S.cylinder(f"idler_{s}", [sx * g, y_i, z_i], r_i - 0.01, tw - 0.06, "x", 18, f"$wheel_{s}{k}")
        b(f"idler_spoke_{s}", *sorted((sx * (g + tw / 2 - 0.03), sx * (g + tw / 2 - 0.02))),
          y_i - r_i * 0.8, y_i + r_i * 0.8, z_i - 0.03, z_i + 0.03, parent=f"$wheel_{s}{k}")
        k += 1
        S.cylinder(f"sprocket_{s}", [sx * g, y_s, z_s], r_s - 0.01, tw - 0.10, "x", 18, f"$wheel_{s}{k}")
        for q in range(4):
            ang = q * 45
            b(f"sprocket_tooth_{s}{q}", *sorted((sx * (g - 0.03), sx * (g + 0.03))),
              y_s - r_s - 0.005, y_s + r_s + 0.005, z_s - 0.03, z_s + 0.03, parent=f"$wheel_{s}{k}",
              rot=[ang, 0, 0], origin=[sx * g, y_s, z_s])
        # moving cleats: upper run in $track_<s>, ground run in $lower_<s>
        step = 0.17
        nc = int((z_i - z_s) / step)
        for c in range(nc):
            zz = z_s + 0.08 + c * step
            b(f"cleat_top_{s}{c}", x0 - 0.0, x1, yt - 0.005, yt + 0.025, zz - 0.025, zz + 0.025, parent=f"$track_{s}")
        nc = int((road[-1] - road[0] + 0.10) / step)
        for c in range(nc):
            zz = road[0] - 0.02 + c * step
            b(f"cleat_low_{s}{c}", x0, x1, -0.025, 0.005, zz - 0.025, zz + 0.025, parent=f"$lower_{s}")
        # mudguard over the top run
        b(f"track_guard_{s}", *sorted((sx * (g - tw / 2 - 0.02), sx * (g + tw / 2 + 0.02))), yt + 0.03, yt + 0.06,
          z_s, z_i + 0.06)

    # ---- mainframe, engine, radiator and hood
    b("mainframe", -(g - tw / 2 - 0.08), g - tw / 2 - 0.08, r_w + th + 0.10, ft, z_s + 0.10, z_i - 0.10)
    b("belly_pan", -(bw + 0.02), bw + 0.02, r_w + th + 0.06, r_w + th + 0.12, zd, zr + 0.10)
    b("engine_block", -(bw - 0.10), bw - 0.10, ft - 0.02, by - 0.10, zd + 0.06, zr - 0.06)
    b("radiator_shell", -(bw + 0.06), bw + 0.06, r_w + th + 0.10, by + 0.06, zr, FRONT - 0.04)
    b("radiator_top_tank", -(bw + 0.03), bw + 0.03, by + 0.06, by + 0.14, zr + 0.03, FRONT - 0.07)
    if C["cab"] == "closed" and L < 2:          # DT-54: rounded hood
        b("hood_top", -(bw - 0.10), bw - 0.10, by - 0.04, by + 0.02, zd - 0.02, zr + 0.02)
        sx_("hood_round_l", bw - 0.12, by + 0.01, bw, by - 0.12, zd - 0.02, zr + 0.02, t=0.04, mirror=True)
        b("hood_side_l", bw - 0.035, bw, ft - 0.02, by - 0.10, zd - 0.02, zr + 0.02, mirror=True)
    elif COMMUNAR:                              # Kommunar: full-length box engine housing
        b("hood_top", -bw, bw, by - 0.04, by, zd - 0.02, zr + 0.02)
        b("hood_side_l", bw - 0.035, bw, ft - 0.02, by - 0.02, zd - 0.02, zr + 0.02, mirror=True)
    else:
        b("hood_top", -bw, bw, by - 0.04, by, zd - 0.02, zr + 0.02)
        b("hood_side_l", bw - 0.035, bw, ft - 0.02, by - 0.02, zd - 0.02, zr + 0.02, mirror=True)
    b("dash_plate", -(g - tw / 2 - 0.02), g - tw / 2 - 0.02, ft - 0.04, by + 0.06, zd - 0.06, zd)
    b("deck_l", bw, g + tw / 2 + 0.02, ft - 0.04, ft, z_s + 0.20, zd, mirror=True)
    b("deck_rear", -(g + tw / 2 + 0.02), g + tw / 2 + 0.02, ft - 0.04, ft, REAR + 0.04, z_s + 0.22)
    b("rear_plate", -(g - tw / 2 - 0.06), g - tw / 2 - 0.06, r_w + th + 0.14, ft, REAR + 0.02, REAR + 0.10)
    b("drawbar", -0.30, 0.30, r_w + th + 0.20, r_w + th + 0.28, REAR - 0.12, REAR + 0.06)
    b("drawbar_pin", -0.03, 0.03, r_w + th + 0.14, r_w + th + 0.34, REAR - 0.10, REAR - 0.04)
    b("front_bumper", -(g - tw / 2 - 0.04), g - tw / 2 - 0.04, r_w + th + 0.06, r_w + th + 0.22, FRONT - 0.08,
      FRONT)
    b("front_bumper_web_l", bw - 0.02, g - tw / 2 - 0.04, r_w + th + 0.06, r_w + th + 0.22, zr - 0.02, FRONT - 0.06,
      mirror=True)

    # ---- operator position
    py = ft
    if COMMUNAR:
        seat = [0.0, py + 0.46, REAR + 0.55]
    else:
        seat = [0.0 if C["cab"] != "closed" else 0.20, py + 0.46, zd - 0.70]
    b("seat_base", seat[0] - 0.24, seat[0] + 0.24, py, seat[1] - 0.10, seat[2] - 0.20, seat[2] + 0.20)
    b("seat_cushion", seat[0] - 0.26, seat[0] + 0.26, seat[1] - 0.10, seat[1], seat[2] - 0.24, seat[2] + 0.22)
    b("seat_back", seat[0] - 0.26, seat[0] + 0.26, seat[1], seat[1] + 0.42, seat[2] - 0.30, seat[2] - 0.22)
    if C["cab"] != "closed":
        b("fuel_tank", -(bw - 0.02), bw - 0.02, ft, ft + 0.46, zd - 0.42, zd - 0.02)
    if C["cab"] == "canopy":
        roof = ft + 1.62
        for s, sx in (("l", 1), ("r", -1)):
            for nm, zz in (("front", zd - 0.06), ("rear", REAR + 0.20)):
                b(f"canopy_post_{nm}_{s}", *sorted((sx * (g - 0.02), sx * (g + 0.02))), ft, roof,
                  zz - 0.02, zz + 0.02)
        b("canopy_roof", -(g + 0.10), g + 0.10, roof, roof + 0.04, REAR + 0.10, zd + 0.06)
        b("canopy_rail_l", g - 0.03, g + 0.03, roof - 0.06, roof, REAR + 0.16, zd - 0.02, mirror=True)
    elif C["cab"] == "closed":
        roof = ft + 1.45 if L < 2 else ft + 1.55
        cw = cab_w
        zb = REAR + 0.12
        b("cab_front_low", -cw, cw, ft, ft + 0.55, zd - 0.06, zd)
        b("cab_back_low", -cw, cw, ft, ft + 0.55, zb, zb + 0.06)
        b("cab_side_back_l", cw - 0.04, cw, ft, roof, zb, zb + 0.30, mirror=True)
        b("cab_post_front_l", cw - 0.05, cw, ft + 0.55, roof, zd - 0.06, zd, mirror=True)
        b("cab_post_back_l", cw - 0.05, cw, ft + 0.55, roof, zb, zb + 0.06, mirror=True)
        b("cab_roof", -(cw + 0.04), cw + 0.04, roof, roof + 0.05, zb - 0.04, zd + 0.06)
        b("cab_header", -cw, cw, roof - 0.08, roof, zd - 0.06, zd)
        b("cab_rear_header", -cw, cw, roof - 0.08, roof, zb, zb + 0.06)
        b("cab_ws_mid", -0.025, 0.025, ft + 0.55, roof - 0.08, zd - 0.06, zd)
        dz0, dz1 = zd - 0.06, zb + 0.30
        for s, sx in (("l", 1), ("r", -1)):
            x0, x1 = sorted((sx * (cw - 0.04), sx * cw))
            b(f"door_low_{s}", x0, x1, ft, ft + 0.55, dz1, dz0, parent=f"$door_{s}")
            b(f"door_frame_rear_{s}", x0, x1, ft + 0.55, roof - 0.08, dz1, dz1 + 0.05, parent=f"$door_{s}")
            b(f"door_frame_top_{s}", x0, x1, roof - 0.12, roof - 0.07, dz1, dz0, parent=f"$door_{s}")
            S.glass(f"door_glass_{s}", *sorted((sx * (cw - 0.025), sx * (cw - 0.015))), ft + 0.55, roof - 0.12,
                    dz1 + 0.05, dz0 - 0.02, parent=f"$door_{s}")
            b(f"door_handle_{s}", *sorted((sx * cw, sx * (cw + 0.02))), ft + 0.45, ft + 0.49, dz1 + 0.06,
              dz1 + 0.16, parent=f"$door_{s}")
        S.glass("cab_windscreen_l", 0.025, cw - 0.05, ft + 0.55, roof - 0.08, zd - 0.04, zd - 0.025)
        S.glass("cab_windscreen_r", -(cw - 0.05), -0.025, ft + 0.55, roof - 0.08, zd - 0.04, zd - 0.025)
        S.glass("cab_rear_window", -(cw - 0.05), cw - 0.05, ft + 0.55, roof - 0.08, zb + 0.02, zb + 0.035)
        S.glass("cab_side_rear_glass_l", cw - 0.025, cw - 0.015, ft + 0.55, roof - 0.08, zb + 0.06, zb + 0.30,
                mirror=True)
    else:   # Kommunar: open rear position with a cowl
        b("rear_cowl_l", bw, g + tw / 2, ft, ft + 0.50, REAR + 0.10, REAR + 0.16, mirror=True)
        b("rear_cowl_back", -(g + tw / 2), g + tw / 2, ft, ft + 0.40, REAR + 0.04, REAR + 0.10)
        b("operator_screen", -bw, bw, by, by + 0.30, zd - 0.04, zd)

    # ---- details
    S.details()
    S.ribs("radiator_core", -(bw - 0.02), bw - 0.02, r_w + th + 0.18, by - 0.02, FRONT - 0.045, FRONT - 0.03, 12,
           axis="y" if C["cab"] == "closed" and L < 2 else "x")
    b("radiator_cap", -0.04, 0.04, by + 0.14, by + 0.19, zr + 0.06, zr + 0.14)
    b("name_plate", -0.20, 0.20, by - 0.10, by - 0.01, FRONT - 0.05, FRONT - 0.035)
    b("crank_handle", -0.02, 0.02, r_w + th + 0.30, r_w + th + 0.34, FRONT - 0.04, FRONT + 0.10)
    for s_, x_, y_, z_ in hl:
        S.cylinder(f"headlight_{s_}", [x_, y_, z_], 0.075, 0.10, "z", 12, "body")
        S.cylinder(f"headlight_lens_{s_}", [x_, y_, z_ + 0.055], 0.064, 0.012, "z", 12, f"&headlight_{s_}")
        b(f"headlight_bracket_{s_}", *sorted((x_, x_ - math.copysign(0.10, x_))), y_ - 0.02, y_ + 0.02,
          z_ - 0.05, z_ - 0.01)
    S.ribs("hood_louvre", bw, bw + 0.01, ft + 0.04, by - 0.12, zd + 0.10, zr - 0.10, 7, axis="z", mirror=True)
    S.cylinder("exhaust_stack", [-(bw - 0.14), by + 0.40, zr - 0.40], 0.055, 0.80, "y", 10, "body")
    S.cylinder("exhaust_cap", [-(bw - 0.14), by + 0.82, zr - 0.40], 0.07, 0.05, "y", 10, "body")
    S.cylinder("air_intake", [bw - 0.14, by + 0.28, zr - 0.40], 0.06, 0.56, "y", 10, "body")
    S.cylinder("air_cleaner", [bw - 0.14, by + 0.60, zr - 0.40], 0.09, 0.14, "y", 12, "body")
    if COMMUNAR:
        sw_ = [0.0, swh, REAR + 1.05]
        S.groups[[g_["name"] for g_ in S.groups].index("$steering_wheel")]["origin"] = [round(v, 4) for v in sw_]
        S.cylinder("steering_rim", sw_, 0.20, 0.028, "y", 16, "$steering_wheel", inner=0.175)
        S.cylinder("steering_hub", sw_, 0.045, 0.05, "y", 10, "$steering_wheel")
        b("steering_spoke", sw_[0] - 0.18, sw_[0] + 0.18, sw_[1] - 0.012, sw_[1] + 0.012, sw_[2] - 0.012,
          sw_[2] + 0.012, parent="$steering_wheel")
        b("steering_column", sw_[0] - 0.025, sw_[0] + 0.025, ft, sw_[1] - 0.02, sw_[2] - 0.025, sw_[2] + 0.025)
        steer = dict(center=sw_, tilt=50, axis_y=True)
    else:
        # steering clutch levers: each pivots at the floor and swings back when that track is braked
        lz = seat[2] + 0.38
        for s, sx in (("l", 1), ("r", -1)):
            x = seat[0] + sx * 0.12
            S.group(f"$lever_{s}", [x, ft, lz])
            b(f"steering_lever_{s}", x - 0.015, x + 0.015, ft, ft + 0.75, lz - 0.015, lz + 0.015, parent=f"$lever_{s}")
            b(f"steering_lever_grip_{s}", x - 0.025, x + 0.025, ft + 0.68, ft + 0.80, lz - 0.025, lz + 0.025,
              parent=f"$lever_{s}")
        b("lever_quadrant", seat[0] - 0.20, seat[0] + 0.20, ft, ft + 0.08, lz - 0.05, lz + 0.05)
        steer = dict(levers=[["$lever_l", [seat[0] + 0.12, ft, lz]], ["$lever_r", [seat[0] - 0.12, ft, lz]]])
    b("gear_lever", seat[0] + 0.30, seat[0] + 0.33, ft, ft + 0.62, seat[2] + 0.10, seat[2] + 0.13)
    b("tool_box", -(g + tw / 2 - 0.02), -(g + tw / 2 - 0.42), ft, ft + 0.20, REAR + 0.14, REAR + 0.42)
    for s_, x_ in (("l", g), ("r", -g)):
        b(f"taillight_{s_}", x_ - 0.04, x_ + 0.04, ft + 0.06, ft + 0.14, REAR + 0.04, REAR + 0.10,
          parent=f"&taillight_{s_}")
        b(f"taillight_post_{s_}", x_ - 0.015, x_ + 0.015, ft - 0.02, ft + 0.07, REAR + 0.05, REAR + 0.09)

    contacts = []
    for s, sx in (("l", 1), ("r", -1)):
        for zz in (road[0], (road[0] + road[-1]) / 2, road[-1]):
            contacts.append(dict(pos=[sx * g, 0.44, round(zz, 3)], steer=False, mirror=sx < 0))
    S.layout = dict(
        kind="crawler", wheel="su_track_contact", wheels=contacts,
        spinners=[dict(obj=f"$wheel_{s}{k}", center=[round(v, 4) for v in c], side=s, radius=rr)
                  for s, k, c, rr in wheels],
        track_step=0.17, track_radius=r_w, track_half=g,
        seats=[dict(pos=[seat[0], seat[1] - 0.02, seat[2]], controller=True,
                    dismount=[g + tw / 2 + 0.70, 0.3, seat[2]])],
        crates=[dict(pos=[-(g + tw / 2 - 0.22), ft + 0.10, REAR + 0.28], part="su_storage_agri")], barrels=[],
        engine=[0, (ft + by) / 2, round((zd + zr) / 2, 3)],
        exhaust=[-(bw - 0.14), round(by + 0.86, 3), round(zr - 0.40, 3)], exhaust_up=True,
        hitch=[0, round(r_w + th + 0.24, 3), round(REAR - 0.07, 3)],
        steering=steer,
        doors=([dict(obj="$door_l", hinge=[cab_w, ft + 0.6, zd - 0.06], sign=-1),
                dict(obj="$door_r", hinge=[-cab_w, ft + 0.6, zd - 0.06], sign=1)]
               if C["cab"] == "closed" else []),
        headlights=[[s_, x_, y_, z_] for s_, x_, y_, z_ in hl],
        body=[[0, (ft + by) / 2, round((zd + FRONT) / 2, 3), 2 * bw + 0.2, by - ft + 0.3],
              [0, ft / 2, 0, 2 * (g + tw / 2), ft]],
        size=[round(FRONT - REAR, 3), round(2 * (g + tw / 2 + 0.02), 3), round(by + 0.86, 3)],
        siren=False, diesel=C["cab"] == "closed",
    )
    return S


def build(tid, C):
    S = build_wheeled(tid, C) if C["kind"] == "wheeled" else build_crawler(tid, C)
    P = C["paint"]
    rules = [
        {"match": "glass|windscreen|rear_window", "material": "glass", "color": "#a9bcc4"},
        {"match": "lens", "material": "emissive", "color": "#fff1c8"},
        {"match": "taillight_(l|r|left|right)$", "material": "emissive", "color": "#c22a1c"},
        {"match": "track_|cleat_|sprocket_tooth", "material": "metal", "color": "#2f302d"},
        {"match": "seat_cushion|seat_back", "material": "leather", "color": "#4e4a44"},
        {"match": "seat_pan", "material": "metal", "color": "#5e5a54"},
        {"match": "steering_rim|steering_hub|steering_spoke", "material": "plastic", "color": "#1d1b19"},
        {"match": "name_plate", "material": "metal", "color": "#b8963e"},
        {"match": "radiator_core|radiator_shutter", "material": "metal", "color": "#2c2e2c"},
        {"match": "road_wheel|idler|sprocket|spoke", "material": "metal", "color": "#3d403d"},
        {"match": "exhaust|air_|magneto|carburettor|engine|sump|cylinder_head|transmission|final_drive|axle|"
                  "flywheel|frame|spindle|pedestal|fork|pivot|drawbar|pin|pto|lever|column|shaft|gearbox|rod|"
                  "steering_box|bracket|hanger|spring|platform|deck|cap|crank|post|rail|belly|bumper|tool_box|"
                  "handle", "material": "metal", "color": "#3d403d"},
        {"match": ".*", "material": "metal", "color": P,
         "pattern": [{"type": "speckle", "color": P, "density": 0.05}]},
    ]
    S.write(rules)


if __name__ == "__main__":
    for k in sys.argv[1:] or list(TRACTORS):
        build(k, TRACTORS[k])
