from common import *

VEHICLE = {
    "id": "de_opel_olympia",
    "kind": "vehicles",
    "name": ("Opel Olympia OL 38", "Opel Olympia OL 38"),
    "historical_name": "Opel Olympia OL 38 Limousine",
    "desc": ("Two-door saloon with an all-steel unitary body, the first German series car built that way.",
             "Tamamen çelik, şasisiz gövdeli iki kapılı sedan. Bu şekilde üretilen ilk Alman seri otomobili."),
    "introduced": "1937", "periods": ["prewar", "wartime", "occupation", "two_states"],
    "note": "The Olympia appeared in 1935; the OL 38 version with the 1.5 l engine was built from late 1937 until "
            "civilian production stopped in 1940. The Olympia returned from 1947.",
    "sector": "TRANSPORT", "size": (3.95, 1.50, 1.50), "seats": 4,
    "refs": [
        ref("Opel Olympia", "Wikipedia (de)", "https://de.wikipedia.org/wiki/Opel_Olympia",
            "Unitary body from 1935, OL 38 wheelbase 2.43 m; length and width of the OL 38 not confirmed "
            "(secondary source)"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 3.8, "emptyMass": 900, "fuelCapacity": 35000,
                      "defaultFuelQty": 0, "hasHeadlights": True, "hasRunningLights": True, "brakingFactor": 1.0},
        "parts": wheels(0.60, 0.335, [1.215, -1.215], "de_wheel_525x16_road", 0.6, 0.75) + [
            engine([0, 0.58, 1.05], "de_engine_opel_15"),
            seat([0.35, 0.60, -0.25], True, [1.3, 0.3, -0.25]),
            seat([-0.35, 0.60, -0.25], False, [-1.3, 0.3, -0.25]),
            seat([0.32, 0.60, -0.83], False, [1.3, 0.3, -0.25]),
            seat([-0.32, 0.60, -0.83], False, [-1.3, 0.3, -0.25]),
            crate([0, 0.80, -1.60], "de_storage_boot"),
        ],
        "collisionGroups": [
            body([(0, 0.90, z, 1.3, 1.1) for z in (-1.30, -0.20)] + [(0, 0.65, z, 1.0, 0.7) for z in (0.70, 1.30)]),
            door_box("door_l", [0.68, 0.72, -0.10]), door_box("door_r", [-0.68, 0.72, -0.10]),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.35, 0.96, 0.15], [0, -3.44, 4.91]),
                door("$door_l", [0.66, 0.61, 0.45], -1), door("$door_r", [-0.66, 0.61, 0.45], 1),
            ],
            "lightObjects": headlights((("l", 0.62), ("r", -0.62)), 0.84, 1.59) + taillights(),
        },
    },
}

ENGINES = {
    "de_engine_opel_15": {
        "name": ("Opel 1.5 l four-cylinder engine", "Opel 1,5 l dört silindirli motor"),
        "desc": ("Overhead-valve petrol engine of the Olympia OL 38.", "Olympia OL 38'in üstten supaplı benzinli motoru."),
        "engine": {"type": "normal", "isAutomatic": True, "starterPower": 45, "shiftSpeed": 22, "maxRPM": 3800,
                   "idleRPM": 650, "startRPM": 500, "stallRPM": 400, "fuelConsumption": 0.7, "fuelType": "gasoline",
                   "gearRatios": [-4.2, 0, 4.2, 2.4, 1.5, 1.0], "clutchTime": 10},
        "materials": ["minecraft:iron_ingot:0:7", "create:precision_mechanism:0:1"],
        "icon": "art/icons/vehicles/de_engine_opel_15.txt",
    },
}
