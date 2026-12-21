"""Writes wheel part specs (MTS ground_wheel models) at 1:1 scale.

Each wheel is modelled around the origin, axle along X, outer face towards +X (MTS mirrors right-side wheels).
Sizes follow the period tyre designations (overall diameter from section width and rim diameter).
"""
import json, math, pathlib

HERE = pathlib.Path(__file__).parent

WHEELS = {
    # id: (tyre outer radius, rim radius, tyre width, rim width, lugs, paint, subject)
    "de_wheel_525x16": (0.345, 0.205, 0.140, 0.100, 18, "#4b504d",
                        "5.25-16 cross-country tyre on a pressed-steel disc wheel with five studs (VW Type 82)"),
    "de_wheel_190x20": (0.435, 0.254, 0.190, 0.150, 22, "#4a4f4c",
                        "190-20 truck tyre on a pressed-steel disc wheel (Opel Blitz 3.6), about 0.87 m overall"),
    "de_wheel_525x16_road": (0.335, 0.205, 0.135, 0.100, 30, "#1d1f22",
                             "5.25-16 road tyre on a painted pressed-steel wheel with a chrome hub cap (1930s cars)"),
    "de_wheel_700x17": (0.385, 0.225, 0.175, 0.130, 32, "#161b25",
                        "7.00-17 road tyre on a large disc wheel with a chrome hub cap (Mercedes-Benz 770)"),
    "de_wheel_600x18": (0.375, 0.235, 0.155, 0.115, 20, "#4a4f4c",
                        "6.00-18 cross-country tyre on a pressed-steel disc wheel (Horch 901)"),
    "de_wheel_tractor_front": (0.40, 0.25, 0.14, 0.10, 20, "#9a2b22",
                               "tractor front wheel with a ribbed tyre on a red steel disc (Lanz Bulldog)"),
    "de_wheel_tractor_rear": (0.65, 0.42, 0.28, 0.22, 24, "#9a2b22",
                              "large tractor rear wheel with a lugged tyre on a red steel disc (Lanz Bulldog)"),
    "de_wheel_450x16": (0.33, 0.205, 0.11, 0.08, 18, "#4a4f4c",
                        "4.50-16 motorcycle tyre on a spoked steel rim (BMW R 75 and its sidecar)"),
}

for wid, (R, r, w, rw, lugs, paint, subject) in WHEELS.items():
    k = r / 0.205                  # hub, studs and dimples scale with the rim
    P = []
    for i in range(lugs):          # tread lugs: alternate offset bars, chevron-like cross-country pattern
        a = 360.0 * i / lugs
        off = 0.025 if i % 2 else -0.025
        P.append({"name": f"tread_lug_{i}", "from": [off - w * 0.32, R - 0.012, -0.022],
                  "to": [off + w * 0.32, R + 0.010, 0.022], "parent": "tread",
                  "rotation": [round(a, 3), 0, 0], "origin": [0, 0, 0]})
    for i in range(5):             # wheel studs / nuts on the outer face
        a = math.radians(72 * i)
        y, z = 0.055 * k * math.cos(a), 0.055 * k * math.sin(a)
        P.append({"name": f"wheel_nut_{i}", "from": [rw / 2 + 0.010, y - 0.009, z - 0.009],
                  "to": [rw / 2 + 0.024, y + 0.009, z + 0.009], "parent": "wheel"})
    for i in range(8):             # pressed stiffening dimples on the disc
        a = math.radians(45 * i + 22.5)
        y, z = 0.14 * k * math.cos(a), 0.14 * k * math.sin(a)
        P.append({"name": f"disc_dimple_{i}", "from": [rw / 2 - 0.004, y - 0.016, z - 0.016],
                  "to": [rw / 2 + 0.006, y + 0.016, z + 0.016], "parent": "wheel"})
    P.append({"name": "valve_stem", "from": [rw / 2 - 0.01, r - 0.03, -0.006], "to": [rw / 2 + 0.012, r - 0.012, 0.006],
              "parent": "wheel"})
    cyl = [
        {"name": "tyre", "center": [0, 0, 0], "radius": R - 0.008, "inner_radius": r, "length": w, "axis": "x",
         "sides": 24, "parent": "wheel"},
        {"name": "tyre_sidewall_l", "center": [w / 2 - 0.004, 0, 0], "radius": R - 0.03, "inner_radius": r + 0.012,
         "length": 0.012, "axis": "x", "sides": 24, "parent": "wheel"},
        {"name": "tyre_sidewall_r", "center": [-w / 2 + 0.004, 0, 0], "radius": R - 0.03, "inner_radius": r + 0.012,
         "length": 0.012, "axis": "x", "sides": 24, "parent": "wheel"},
        {"name": "rim", "center": [0, 0, 0], "radius": r, "inner_radius": r - 0.03, "length": rw, "axis": "x",
         "sides": 24, "parent": "wheel"},
        {"name": "rim_flange_l", "center": [rw / 2, 0, 0], "radius": r + 0.012, "inner_radius": r - 0.01,
         "length": 0.01, "axis": "x", "sides": 24, "parent": "wheel"},
        {"name": "disc", "center": [rw / 2 - 0.02, 0, 0], "radius": r - 0.028, "length": 0.012, "axis": "x",
         "sides": 24, "parent": "wheel"},
        {"name": "hub", "center": [rw / 2, 0, 0], "radius": 0.085 * k, "length": 0.03, "axis": "x", "sides": 12,
         "parent": "wheel"},
        {"name": "hub_cap", "center": [rw / 2 + 0.02, 0, 0], "radius": 0.045 * k, "length": 0.03, "axis": "x", "sides": 12,
         "parent": "wheel"},
        {"name": "brake_drum", "center": [-0.01, 0, 0], "radius": 0.13 * k, "length": 0.07, "axis": "x", "sides": 16,
         "parent": "wheel"},
    ]
    spec = {
        "id": wid, "pack": "hna_de", "type": "parts", "subject": subject, "kind": "prop", "detail": "standard",
        "materials": {"tyre": "#262626", "paint": paint, "metal": "#7a7c78", "dark": "#353836"},
        "motifs": ["tread lugs repeated around the tyre", "radial disc dimples"],
        "layers": {"tyre": "mass", "rim": "mass", "disc": "mass", "tread_lug": "shell", "wheel_nut": "detail",
                   "disc_dimple": "detail", "valve_stem": "detail", "hub_cap": "detail"},
        "groups": [{"name": "wheel", "origin": [0, 0, 0]}, {"name": "tread", "origin": [0, 0, 0], "parent": "wheel"}],
        "passes": [P], "cylinders": cyl, "views": ["right", "front", "three_quarter"],
        "paint": {"materials": [
            {"match": "tyre|tread", "material": "rubber", "color": "#262626"},
            {"match": "nut|valve|hub_cap", "material": "metal", "color": "#7a7c78"},
            {"match": "brake", "material": "metal", "color": "#353836"},
            {"match": ".*", "material": "metal", "color": paint},
        ]},
    }
    (HERE / f"{wid}.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
    print(wid, "cubes:", len(P), "cylinders:", len(cyl))
