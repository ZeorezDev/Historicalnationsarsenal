from common import *

VEHICLE = {
    "id": "de_horch_901",
    "kind": "vehicles",
    "name": ("Horch 901 (Kfz. 15)", "Horch 901 (Kfz. 15)"),
    "historical_name": "Horch 901, mittlerer geländegängiger Personenkraftwagen (Kfz. 15)",
    "desc": ("Medium four-wheel-drive military car with an open body and a canvas hood, for staff and "
             "communications units.",
             "Kurmay ve muhabere birlikleri için açık gövdeli, branda tenteli, dört tekerden çekişli orta boy askerî otomobil."),
    "introduced": "1937", "periods": ["prewar", "wartime"],
    "note": "Built by Horch and other makers from 1937 to 1943 (dates and figures from a single secondary source).",
    "sector": "MILITARY", "size": (4.70, 1.86, 2.07), "seats": 5,
    "refs": [
        ref("Horch 901", "Wikipedia (de)", "https://de.wikipedia.org/wiki/Horch_901",
            "Length 4.70 m, width 1.86 m, height 2.07 m, wheelbase 3.10 m; single secondary source, to be checked"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "isFrontWheelDrive": True, "axleRatio": 5.0, "emptyMass": 2400,
                      "fuelCapacity": 120000, "defaultFuelQty": 0, "hasOpenTop": True, "hasHeadlights": True,
                      "hasRunningLights": True, "brakingFactor": 1.0},
        "parts": wheels(0.73, 0.375, [1.55, -1.55], "de_wheel_600x18", 0.70, 0.80) + [
            engine([0, 0.85, 1.45], "de_engine_horch_v8"),
            seat([0.45, 0.80, 0.05], True, [1.5, 0.3, 0.05]),
            seat([-0.45, 0.80, 0.05], False, [-1.5, 0.3, 0.05]),
            seat([0.45, 0.80, -0.95], False, [1.5, 0.3, -0.85]),
            seat([0.0, 0.80, -0.95], False, [-1.5, 0.3, -0.85]),
            seat([-0.45, 0.80, -0.95], False, [-1.5, 0.3, -0.85]),
            crate([0, 1.30, -2.00], "de_storage_truck"),
        ],
        "connectionGroups": [hitch([0, 0.55, -2.46])],
        "collisionGroups": [
            body([(0, 1.15, z, 1.6, 1.3) for z in (-1.70, -0.50)] + [(0, 1.00, z, 1.0, 0.9) for z in (0.90, 1.70)]),
            door_box("door_fl", [0.87, 1.00, -0.10]), door_box("door_fr", [-0.87, 1.00, -0.10]),
            door_box("door_rl", [0.87, 1.00, -0.80]), door_box("door_rr", [-0.87, 1.00, -0.80]),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.45, 1.30, 0.45], [0, -3.44, 4.91]),
                door("$door_fl", [0.85, 0.88, 0.28], -1), door("$door_rl", [0.85, 0.88, -0.57], -1),
                door("$door_fr", [-0.85, 0.88, 0.28], 1), door("$door_rr", [-0.85, 0.88, -0.57], 1),
            ],
            "lightObjects": headlights((("l", 0.56), ("r", -0.56)), 1.20, 2.125) + taillights(),
        },
    },
}

ENGINES = {
    "de_engine_horch_v8": {
        "name": ("Horch 3.5 l V8 engine", "Horch 3,5 l V8 motor"),
        "desc": ("V8 petrol engine of the Horch 901.", "Horch 901'in V8 benzinli motoru."),
        "engine": {"type": "normal", "isAutomatic": True, "starterPower": 60, "shiftSpeed": 24, "maxRPM": 3600,
                   "idleRPM": 600, "startRPM": 500, "stallRPM": 400, "fuelConsumption": 1.6, "fuelType": "gasoline",
                   "gearRatios": [-5.0, 0, 5.0, 3.0, 2.0, 1.4, 1.0], "clutchTime": 10},
        "materials": ["minecraft:iron_ingot:0:12", "create:precision_mechanism:0:2"],
        "icon": "art/icons/vehicles/de_engine_horch_v8.txt",
    },
}

WHEELS = {
    "de_wheel_600x18": {
        "name": ("6.00-18 cross-country wheel", "6.00-18 arazi tekerleği"),
        "desc": ("Pressed-steel disc wheel with a cross-country tyre.", "Arazi lastikli pres çelik disk tekerlek."),
        "ground": {"isWheel": True, "width": 0.155, "height": 0.75, "motiveFriction": 0.85, "lateralFriction": 0.8,
                   "flatHeight": 0.66},
        "materials": ["minecraft:black_dye:0:2", "create:iron_sheet:0:3"],
    },
}
