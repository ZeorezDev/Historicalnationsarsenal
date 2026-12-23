from common import *

VEHICLE = {
    "id": "de_vw_type82",
    "kind": "vehicles",
    "name": ("VW Type 82 Kübelwagen (Kfz. 1)", "VW Type 82 Kübelwagen (Kfz. 1)"),
    "historical_name": "Kübelwagen Typ 82 (Kfz. 1)",
    "desc": ("Light four-seat military utility car. Production from 1940; dark grey (RAL 7021) finish used until 1943.",
             "Hafif dört kişilik askerî hizmet aracı. 1940'tan itibaren üretildi. 1943'e kadar koyu gri (RAL 7021) boya."),
    "introduced": "1940", "periods": ["wartime", "occupation"],
    "note": "Series production 1940-1945; a few were assembled under British control in 1945-46.",
    "sector": "MILITARY", "size": (3.74, 1.60, 1.65), "seats": 4,
    "refs": [
        ref("Volkswagen Kübelwagen", "Wikipedia", "https://en.wikipedia.org/wiki/Volkswagen_K%C3%BCbelwagen",
            "Production dates, length 3.74 m, width 1.60 m, height 1.65 m, wheelbase 2.40 m"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 6.7, "emptyMass": 725, "fuelCapacity": 12000,
                      "defaultFuelQty": 0, "hasOpenTop": True, "hasHeadlights": True, "hasRunningLights": True,
                      "brakingFactor": 1.0},
        "parts": wheels(0.678, 0.345, [1.20, -1.20], "de_wheel_525x16", 0.6, 0.75) + [
            engine([0, 0.55, -1.42], "de_engine_vw_flat4"),
            seat([0.34, 0.56, 0.12], True, [1.2, 0.3, 0.30]),
            seat([-0.34, 0.56, 0.12], False, [-1.2, 0.3, 0.30]),
            seat([0.30, 0.56, -0.68], False, [1.2, 0.3, -0.30]),
            seat([-0.30, 0.56, -0.68], False, [-1.2, 0.3, -0.30]),
            crate([0, 0.85, 1.25], "de_storage_boot"),
        ],
        "collisionGroups": [
            body([(0, 0.68, z, 1.5, 0.6) for z in (-1.15, 0.0, 1.15)]),
            door_box("door_fl", [0.78, 0.75, 0.35]), door_box("door_fr", [-0.78, 0.75, 0.35]),
            door_box("door_rl", [0.78, 0.75, -0.30]), door_box("door_rr", [-0.78, 0.75, -0.30]),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.33, 1.0, 0.40], [0, -3.18, 5.09]),
                door("$door_fl", [0.74, 0.70, 0.62], -1), door("$door_rl", [0.74, 0.70, 0.02], -1),
                door("$door_fr", [-0.74, 0.70, 0.62], 1), door("$door_rr", [-0.74, 0.70, 0.02], 1),
            ],
            "lightObjects": headlights((("l", 0.68), ("r", -0.68)), 0.81, 1.55) + taillights(),
        },
    },
}

ENGINES = {
    "de_engine_vw_flat4": {
        "name": ("VW air-cooled flat-four engine (985 cm³)", "VW hava soğutmalı boxer motor (985 cm³)"),
        "desc": ("Rear-mounted engine of the Type 82 and Type 11 family.",
                 "Type 82 ve Type 11 ailesinin arkaya yerleştirilmiş motoru."),
        "engine": {"type": "normal", "isAutomatic": True, "starterPower": 60, "shiftSpeed": 20, "maxRPM": 3600, "idleRPM": 800, "startRPM": 500, "stallRPM": 400,
                   "fuelConsumption": 0.6, "fuelType": "gasoline", "gearRatios": [-3.6, 0, 3.6, 2.1, 1.25, 0.8],
                   "clutchTime": 10},
        "materials": ["minecraft:iron_ingot:0:6", "create:precision_mechanism:0:1"],
        "icon": "art/icons/vehicles/de_engine_vw_flat4.txt",
    },
}

WHEELS = {
    "de_wheel_525x16": {
        "name": ("5.25-16 cross-country wheel", "5.25-16 arazi tekerleği"),
        "desc": ("Pressed-steel disc wheel with a cross-country tyre.", "Arazi lastikli pres çelik disk tekerlek."),
        "ground": {"isWheel": True, "width": 0.14, "height": 0.69, "motiveFriction": 0.8, "lateralFriction": 0.75,
                   "flatHeight": 0.6},
        "materials": ["minecraft:black_dye:0:2", "create:iron_sheet:0:2"],
    },
}
