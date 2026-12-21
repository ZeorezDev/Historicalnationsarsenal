from common import *

VEHICLE = {
    "id": "de_mb_770",
    "kind": "vehicles",
    "name": ("Mercedes-Benz 770 open tourer", "Mercedes-Benz 770 açık tur otomobili"),
    "historical_name": "Mercedes-Benz 770 (W 150) Offener Tourenwagen",
    "desc": ("Very large eight-cylinder state and representation car, built in small numbers.",
             "Az sayıda üretilmiş, çok büyük, sekiz silindirli devlet ve temsil otomobili."),
    "introduced": "1938", "periods": ["prewar", "wartime"],
    "note": "The W 150 replaced the first 770 (W 07) in 1938; production ended in 1943. Used for state and "
            "representation duties only.",
    "sector": "TRANSPORT", "size": (6.00, 2.07, 1.75), "seats": 5,
    "refs": [
        ref("Mercedes-Benz 770", "Wikipedia (de)", "https://de.wikipedia.org/wiki/Mercedes-Benz_770",
            "W 150 from 1938, wheelbase 3.88 m, length about 6.0 m, width about 2.07 m (secondary source)"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 3.6, "emptyMass": 3400, "fuelCapacity": 150000,
                      "defaultFuelQty": 0, "hasOpenTop": True, "hasHeadlights": True, "hasRunningLights": True,
                      "brakingFactor": 1.0},
        "parts": wheels(0.78, 0.385, [1.94, -1.94], "de_wheel_700x17", 0.70, 0.85) + [
            engine([0, 0.75, 1.80], "de_engine_mb_77"),
            seat([0.48, 0.72, 0.0], True, [1.6, 0.3, 0.0]),
            seat([-0.48, 0.72, 0.0], False, [-1.6, 0.3, 0.0]),
            seat([0.50, 0.72, -1.35], False, [1.6, 0.3, -1.0]),
            seat([0.0, 0.72, -1.35], False, [-1.6, 0.3, -1.0]),
            seat([-0.50, 0.72, -1.35], False, [-1.6, 0.3, -1.0]),
            crate([0, 1.10, -2.60], "de_storage_boot"),
        ],
        "collisionGroups": [
            body([(0, 1.00, z, 1.8, 1.2) for z in (-2.40, -1.00, 0.40)] + [(0, 0.90, z, 1.0, 0.9) for z in (1.80, 2.40)]),
            door_box("door_fl", [0.92, 0.95, -0.15]), door_box("door_fr", [-0.92, 0.95, -0.15]),
            door_box("door_rl", [0.92, 0.95, -1.05]), door_box("door_rr", [-0.92, 0.95, -1.05]),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.48, 1.24, 0.40], [0, -3.44, 4.91]),
                door("$door_fl", [0.90, 0.81, 0.30], -1), door("$door_rl", [0.90, 0.81, -0.68], -1),
                door("$door_fr", [-0.90, 0.81, 0.30], 1), door("$door_rr", [-0.90, 0.81, -0.68], 1),
            ],
            "lightObjects": headlights((("l", 0.62), ("r", -0.62)), 1.20, 2.615, beam=18.0) + taillights(),
        },
    },
}

ENGINES = {
    "de_engine_mb_77": {
        "name": ("Mercedes-Benz 7.7 l eight-cylinder engine", "Mercedes-Benz 7,7 l sekiz silindirli motor"),
        "desc": ("Large straight-eight petrol engine of the 770.", "770'in büyük sıra sekiz benzinli motoru."),
        "engine": {"type": "normal", "isAutomatic": True, "starterPower": 70, "shiftSpeed": 26, "maxRPM": 3200,
                   "idleRPM": 550, "startRPM": 450, "stallRPM": 350, "fuelConsumption": 2.2, "fuelType": "gasoline",
                   "gearRatios": [-4.0, 0, 4.0, 2.4, 1.5, 1.0, 0.75], "clutchTime": 12},
        "materials": ["minecraft:iron_ingot:0:16", "create:precision_mechanism:0:3"],
        "icon": "art/icons/vehicles/de_engine_mb_77.txt",
    },
}

WHEELS = {
    "de_wheel_700x17": {
        "name": ("7.00-17 road wheel", "7.00-17 yol tekerleği"),
        "desc": ("Large disc wheel with a road tyre and a chrome hub cap.", "Yol lastikli, krom jant kapaklı büyük disk tekerlek."),
        "ground": {"isWheel": True, "width": 0.175, "height": 0.77, "motiveFriction": 0.95, "lateralFriction": 0.9,
                   "flatHeight": 0.68},
        "materials": ["minecraft:black_dye:0:3", "create:iron_sheet:0:3"],
    },
}
