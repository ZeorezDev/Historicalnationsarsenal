"""Writes 12 Soviet wheel part specs (MTS ground_wheel models) at 1:1 scale for Blockbench MCP."""
import json, math, pathlib

HERE = pathlib.Path(__file__).parent

# id: (R_outer, r_rim, tyre_w, rim_w, lugs, paint, hub_color, style, subject)
WHEELS = {
    "su_wheel_gaz_a": (0.375, 0.240, 0.140, 0.100, 20, "#242826", "#b8bcbe", "spoked",
                       "5.50-19 wire-spoked wheel with chrome hub cap (GAZ-A phaeton)"),
    "su_wheel_emka": (0.380, 0.215, 0.175, 0.125, 28, "#1c2022", "#c8ccce", "chrome_cap",
                      "7.00-16 artillery-slotted pressed steel wheel with GAZ chrome hub cap (GAZ-M1, GAZ-11-73)"),
    "su_wheel_pobeda": (0.355, 0.205, 0.160, 0.115, 30, "#cfd2ca", "#d6dade", "chrome_cap",
                        "6.00-16 postwar disc wheel with domed chrome hub cap (GAZ-M20 Pobeda)"),
    "su_wheel_compact": (0.325, 0.195, 0.130, 0.095, 26, "#2d3b46", "#c8ccce", "chrome_cap",
                         "5.00-16 compact saloon pressed-steel disc wheel with chrome cap (KIM-10, Moskvich-400)"),
    "su_wheel_zis_limo": (0.400, 0.225, 0.190, 0.135, 32, "#171a20", "#dcdfe2", "whitewall",
                          "7.50-17 state limousine wheel with whitewall trim and ZIS chrome medallion cap (ZIS-101, ZIS-110)"),
    "su_wheel_gaz_offroad": (0.375, 0.210, 0.175, 0.120, 18, "#4b5738", "#3d472e", "offroad",
                             "6.50-16 deep chevron-lug cross-country wheel in 4BO protective green (GAZ-61/64/67/67B)"),
    "su_wheel_gaz_truck": (0.425, 0.255, 0.185, 0.145, 22, "#465236", "#353c2c", "truck",
                           "6.50-20 five-window pressed-steel truck and bus wheel (GAZ-AA/MM/AAA/51/55/03-30)"),
    "su_wheel_zis_truck": (0.445, 0.265, 0.220, 0.170, 22, "#3f4a32", "#2e3426", "truck",
                           "34x7 / 9.00-20 heavy six-window pressed-steel truck wheel (ZIS-5/6/150/151, YaG-6/10, US6)"),
    "su_wheel_bus_heavy": (0.500, 0.285, 0.250, 0.190, 28, "#8c2820", "#c6c8c4", "truck",
                           "10.50-20 heavy transit bus disc wheel (ZIS-154, ZIS-155)"),
    "su_wheel_moto": (0.340, 0.235, 0.105, 0.075, 20, "#3b462e", "#767a78", "spoked",
                      "3.75-19 wire-spoked heavy motorcycle wheel with finned brake drum (PMZ-A-750, TIZ-AM-600, M-72)"),
    "su_wheel_tractor_front": (0.400, 0.270, 0.150, 0.115, 16, "#4d563c", "#393e30", "tractor_front",
                               "Front agricultural tractor wheel with central steering rib (STZ-1, Universal U-2)"),
    "su_wheel_tractor_rear": (0.640, 0.440, 0.290, 0.230, 22, "#4d563c", "#393e30", "tractor_rear",
                              "Large driven agricultural tractor wheel with strakes and heavy lugs (STZ-1, Universal U-2)"),
}

for wid, (R, r, w, rw, lugs, paint, hub_col, style, subject) in WHEELS.items():
    k = r / 0.21
    P = []
    # Tread lugs / ribs
    if style == "tractor_front":
        for i in range(lugs):
            a = 360.0 * i / lugs
            P.append({"name": f"tread_rib_{i}", "from": [-0.020, R - 0.006, -0.045],
                      "to": [0.020, R + 0.022, 0.045], "parent": "tread",
                      "rotation": [round(a, 3), 0, 0], "origin": [0, 0, 0]})
    else:
        lug_h = 0.022 if style in ("offroad", "tractor_rear") else 0.010
        for i in range(lugs):
            a = 360.0 * i / lugs
            off = (0.032 if style == "tractor_rear" else 0.022) * (1 if i % 2 else -1)
            P.append({"name": f"tread_lug_{i}", "from": [off - w * 0.34, R - 0.012, -0.022],
                      "to": [off + w * 0.34, R + lug_h, 0.022], "parent": "tread",
                      "rotation": [round(a, 3), 0, 0], "origin": [0, 0, 0]})

    if style == "spoked":
        n_spokes = 12
        for i in range(n_spokes):
            a = 360.0 * i / n_spokes
            tilt = 7.0 if i % 2 == 0 else -7.0
            P.append({"name": f"wire_spoke_{i}", "from": [-0.006, 0.045 * k, -0.006],
                      "to": [0.006, r - 0.015, 0.006], "parent": "wheel",
                      "rotation": [round(a, 3), 0, tilt], "origin": [0, 0, 0]})
        P.append({"name": "hub_core", "from": [-0.030, -0.024 * k, -0.024 * k],
                  "to": [0.056, 0.024 * k, 0.024 * k], "parent": "wheel"})
    else:
        if style not in ("chrome_cap", "whitewall"):
            n_nuts = 6 if style in ("truck", "tractor_rear") else 5
            for i in range(n_nuts):
                a = math.radians(360.0 * i / n_nuts)
                y, z = 0.064 * k * math.cos(a), 0.064 * k * math.sin(a)
                P.append({"name": f"wheel_nut_{i}", "from": [rw / 2 + 0.012, y - 0.010, z - 0.010],
                          "to": [rw / 2 + 0.028, y + 0.010, z + 0.010], "parent": "wheel"})
        for i in range(6 if style == "truck" else 8):
            a = math.radians(360.0 * i / (6 if style == "truck" else 8) + 22.5)
            y, z = 0.145 * k * math.cos(a), 0.145 * k * math.sin(a)
            P.append({"name": f"disc_rib_{i}", "from": [rw / 2 - 0.022, y - 0.016, z - 0.016],
                      "to": [rw / 2 - 0.004, y + 0.016, z + 0.016], "parent": "wheel"})
        P.append({"name": "hub_core", "from": [rw / 2 - 0.014, -0.022 * k, -0.022 * k],
                  "to": [rw / 2 + 0.038, 0.022 * k, 0.022 * k], "parent": "wheel"})

    P.append({"name": "valve_stem", "from": [rw / 2 - 0.008, r - 0.032, -0.006],
              "to": [rw / 2 + 0.014, r - 0.014, 0.006], "parent": "wheel"})

    cap_r = (0.092 if style in ("chrome_cap", "whitewall") else 0.048) * k
    cyl = [
        {"name": "tyre", "center": [0, 0, 0], "radius": R - 0.008, "inner_radius": r, "length": w, "axis": "x",
         "sides": 24, "parent": "wheel"},
        {"name": "tyre_sidewall_left", "center": [w / 2 - 0.003, 0, 0], "radius": R - 0.028,
         "inner_radius": r + 0.014, "length": 0.010, "axis": "x", "sides": 24, "parent": "wheel"},
        {"name": "tyre_sidewall_right", "center": [-w / 2 + 0.003, 0, 0], "radius": R - 0.028,
         "inner_radius": r + 0.014, "length": 0.010, "axis": "x", "sides": 24, "parent": "wheel"},
        {"name": "rim", "center": [0, 0, 0], "radius": r, "inner_radius": r - 0.028, "length": rw, "axis": "x",
         "sides": 24, "parent": "wheel"},
        {"name": "rim_flange_left", "center": [rw / 2, 0, 0], "radius": r + 0.011, "inner_radius": r - 0.011,
         "length": 0.010, "axis": "x", "sides": 24, "parent": "wheel"},
        {"name": "hub", "center": [0.006 if style == "spoked" else rw / 2 + 0.004, 0, 0], "radius": 0.082 * k,
         "inner_radius": 0.022 * k, "length": 0.072 if style == "spoked" else 0.028, "axis": "x", "sides": 16,
         "parent": "wheel"},
        {"name": "hub_cap", "center": [(0.048 if style == "spoked" else rw / 2 + 0.028), 0, 0],
         "radius": cap_r, "inner_radius": 0.016 * k,
         "length": 0.016, "axis": "x", "sides": 16, "parent": "wheel"},
        {"name": "brake_drum", "center": [-0.024, 0, 0], "radius": 0.132 * k, "inner_radius": 0.032 * k,
         "length": 0.064, "axis": "x", "sides": 16, "parent": "wheel"},
    ]
    if style != "spoked":
        cyl.append({"name": "disc", "center": [rw / 2 - 0.018, 0, 0], "radius": r - 0.026,
                    "inner_radius": 0.078 * k, "length": 0.012, "axis": "x", "sides": 24, "parent": "wheel"})
    if style == "whitewall":
        cyl.append({"name": "whitewall_band", "center": [w / 2 + 0.004, 0, 0], "radius": r + 0.095,
                    "inner_radius": r + 0.016, "length": 0.006, "axis": "x", "sides": 24, "parent": "wheel"})

    rules = [
        {"match": "whitewall", "material": "rubber", "color": "#eae6d8"},
        {"match": "tyre|tread", "material": "rubber", "color": "#252626"},
        {"match": "hub_cap|nut|valve|wire_spoke", "material": "metal", "color": hub_col},
        {"match": "brake", "material": "metal", "color": "#343736"},
        {"match": ".*", "material": "metal", "color": paint},
    ]
    spec = {
        "id": wid, "pack": "hna_su", "type": "parts", "subject": subject, "kind": "prop", "detail": "standard",
        "materials": {"tyre": "#252626", "paint": paint, "hub": hub_col, "dark": "#343736"},
        "motifs": ["radial tread lugs", "authentic hub and rim profile"],
        "groups": [{"name": "wheel", "origin": [0, 0, 0]}, {"name": "tread", "origin": [0, 0, 0], "parent": "wheel"}],
        "passes": [P], "cylinders": cyl,
        "paint": {"materials": rules},
    }
    (HERE / f"{wid}.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
    print(f"{wid}: {len(P)} cubes, {len(cyl)} cylinders")
