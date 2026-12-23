from common import *

VEHICLE = {
    "id": "de_lanz_bulldog",
    "kind": "vehicles",
    "name": ("Lanz Bulldog D 9506 tractor", "Lanz Bulldog D 9506 traktör"),
    "historical_name": "Lanz Bulldog D 9506 (HR 8)",
    "desc": ("Single-cylinder hot-bulb farm tractor. Slow, but pulls heavy trailers; has a tow hitch.",
             "Tek silindirli kızgın başlı tarım traktörü. Yavaştır ama ağır römorkları çeker; çeki kancası vardır."),
    "introduced": "1937", "periods": ["prewar", "wartime", "occupation", "two_states"],
    "note": "HR 8 series from 1937, built on after the war; production dates to be confirmed with a museum source. "
            "In-game engine revs are scaled for the vehicle physics; top speed is about 20 km/h.",
    "sector": "TRANSPORT", "size": (3.445, 1.78, 2.185), "seats": 1,
    "refs": [
        ref("Lanz Bulldog D 9506", "Wikibooks Traktorenlexikon", "https://de.wikibooks.org/wiki/Traktorenlexikon:_Lanz_Bulldog_D_9506",
            "Length 3.445 m, width 1.78 m, height 2.185 m, wheelbase 2.035 m"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 32.0, "emptyMass": 3100, "fuelCapacity": 100000,
                      "defaultFuelQty": 0, "hasOpenTop": True, "hasHeadlights": True, "hasRunningLights": True,
                      "brakingFactor": 1.2},
        "parts": wheels(0.67, 0.40, [1.0175], "de_wheel_tractor_front", 0.7, 0.9)
                 + wheels(0.64, 0.65, [-1.0175], "de_wheel_tractor_rear", 1.2, 1.4, steer_axles=()) + [
            engine([0, 0.90, 0.80], "de_engine_lanz_hr8"),
            seat([0, 1.24, -1.38], True, [1.2, 0.3, -1.0]),
        ],
        "connectionGroups": [hitch([0, 0.55, -1.68])],
        "collisionGroups": [
            body([(0, 0.95, z, 1.0, 1.0) for z in (0.0, 1.0)] + [(0, 1.00, -1.00, 1.7, 1.3)]),
        ],
        "rendering": {
            "animatedObjects": [steering([0, 1.62, -0.55], [0, -3.44, 4.91])],
            "lightObjects": headlights((("l", 0.40), ("r", -0.40)), 1.30, 1.615, beam=10.0) + taillights(),
        },
    },
}

ENGINES = {
    "de_engine_lanz_hr8": {
        "name": ("Lanz single-cylinder hot-bulb engine", "Lanz tek silindirli kızgın başlı motor"),
        "desc": ("Slow-running two-stroke engine that burns cheap heavy fuel.", "Ucuz ağır yakıt yakan, düşük devirli iki zamanlı motor."),
        "engine": {"type": "normal", "isAutomatic": True, "starterPower": 30, "shiftSpeed": 20, "maxRPM": 2800,
                   "idleRPM": 500, "startRPM": 400, "stallRPM": 300, "fuelConsumption": 0.9, "fuelType": "diesel",
                   "gearRatios": [-6.0, 0, 7.0, 4.6, 3.2, 2.2, 1.5, 1.0], "clutchTime": 12},
        "materials": ["minecraft:iron_ingot:0:14", "create:precision_mechanism:0:1"],
        "icon": "art/icons/vehicles/de_engine_lanz_hr8.txt",
    },
}

WHEELS = {
    "de_wheel_tractor_front": {
        "name": ("Tractor front wheel", "Traktör ön tekerleği"),
        "desc": ("Steering wheel of a farm tractor with a ribbed tyre.", "Nervürlü lastikli tarım traktörü ön tekerleği."),
        "ground": {"isWheel": True, "width": 0.14, "height": 0.80, "motiveFriction": 0.7, "lateralFriction": 0.9,
                   "flatHeight": 0.70},
        "materials": ["minecraft:black_dye:0:2", "create:iron_sheet:0:2"],
    },
    "de_wheel_tractor_rear": {
        "name": ("Tractor rear wheel", "Traktör arka tekerleği"),
        "desc": ("Large driven tractor wheel with a lugged tyre.", "Tırnaklı lastikli büyük, çekişli traktör tekerleği."),
        "ground": {"isWheel": True, "width": 0.28, "height": 1.30, "motiveFriction": 1.2, "lateralFriction": 0.9,
                   "flatHeight": 1.15},
        "materials": ["minecraft:black_dye:0:4", "create:iron_sheet:0:4"],
    },
}
