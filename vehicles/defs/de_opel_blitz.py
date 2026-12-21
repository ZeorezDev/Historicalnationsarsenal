from common import *

VEHICLE = {
    "id": "de_opel_blitz",
    "kind": "vehicles",
    "name": ("Opel Blitz 3.6-36 S cargo truck", "Opel Blitz 3.6-36 S kamyon"),
    "historical_name": "Opel Blitz 3,6-36 S",
    "desc": ("Three-ton 4x2 cargo truck with drop-side bed and canvas cover. Presented in 1936; Wehrmacht procurement "
             "from 1937. Up to two in the cab and six on the bed benches.",
             "Yan kapakları açılır kasalı ve brandalı üç tonluk 4x2 yük kamyonu. 1936'da tanıtıldı; Wehrmacht alımları "
             "1937'de başladı. Kabinde iki, kasadaki sıralarda altı kişi taşır."),
    "introduced": "1937", "periods": ["prewar", "wartime", "occupation", "two_states"],
    "note": "Presented in May 1936; Wehrmacht procurement from mid-1937. Brandenburg production ended after the "
            "air raid of 6 August 1944. Surviving trucks stayed in civilian use after 1945.",
    "sector": "TRANSPORT", "size": (6.05, 2.26, 2.56), "seats": 8,
    "refs": [
        ref("Opel Blitz 3,6", "Wikipedia (de)", "https://de.wikipedia.org/wiki/Opel_Blitz_3,6",
            "Wheelbase 3.60 m, length 6.05 m, width 2.26 m, height 2.02 m (2.56 m with canvas), track 1.54/1.62 m, "
            "kerb weight 2.48 t, payload 3.31 t, 68 PS six-cylinder, 5-speed, 85 km/h, 82 l fuel, 190-20 tyres; "
            "production history"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 5.7, "emptyMass": 2480, "fuelCapacity": 82000,
                      "defaultFuelQty": 0, "hasHeadlights": True, "hasRunningLights": True, "brakingFactor": 1.0},
        "parts": wheels((0.77, 0.81), 0.435, [1.80, -1.80], "de_wheel_190x20", 0.80, 0.95) + [
            engine([0, 0.90, 1.65], "de_engine_opel_36"),
            seat([0.42, 1.18, 0.02], True, [1.6, 0.3, 0.40]),
            seat([-0.42, 1.18, 0.02], False, [-1.6, 0.3, 0.40]),
        ] + [seat([sx * 0.88, 1.40, z], False, [sx * 0.6, 0.3, -4.0])
             for z in (-1.00, -1.85, -2.70) for sx in (1, -1)] + [
            crate([0, 1.45, -2.95]),
        ],
        "connectionGroups": [hitch([0, 0.72, -3.42])],
        "collisionGroups": [
            body([(x, 1.65, z, 1.1, 1.5) for x in (0.55, -0.55) for z in (-2.80, -1.75, -0.95)]
                 + [(x, 1.40, 0.35, 1.0, 1.2) for x in (0.5, -0.5)]
                 + [(0, 1.05, z, 1.0, 0.8) for z in (1.45, 2.20)]),
            door_box("door_l", [1.02, 1.30, 0.55]), door_box("door_r", [-1.02, 1.30, 0.55]),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.42, 1.62, 0.70], [0, -3.86, 4.60]),
                door("$door_l", [0.99, 1.30, 0.98], -1), door("$door_r", [-0.99, 1.30, 0.98], 1),
            ],
            "lightObjects": headlights((("l", 0.78), ("r", -0.78)), 1.38, 2.40) + taillights(),
        },
    },
}

ENGINES = {
    "de_engine_opel_36": {
        "name": ("Opel 3.6 l six-cylinder engine (68 PS)", "Opel 3,6 l altı silindirli motor (68 PS)"),
        "desc": ("Water-cooled petrol engine of the Opel Blitz 3.6, derived from the Admiral car engine.",
                 "Admiral otomobil motorundan türetilen, Opel Blitz 3.6'nın su soğutmalı benzinli motoru."),
        "engine": {"type": "normal", "isAutomatic": True, "starterPower": 50, "shiftSpeed": 24, "maxRPM": 3300,
                   "idleRPM": 600, "startRPM": 450, "stallRPM": 350, "fuelConsumption": 1.4, "fuelType": "gasoline",
                   "gearRatios": [-6.0, 0, 6.0, 3.6, 2.2, 1.4, 1.0], "clutchTime": 12},
        "materials": ["minecraft:iron_ingot:0:12", "create:precision_mechanism:0:2"],
        "icon": "art/icons/vehicles/de_engine_opel_36.txt",
    },
}

WHEELS = {
    "de_wheel_190x20": {
        "name": ("190-20 truck wheel", "190-20 kamyon tekerleği"),
        "desc": ("Pressed-steel disc wheel with a 190-20 truck tyre.", "190-20 kamyon lastikli pres çelik disk tekerlek."),
        "ground": {"isWheel": True, "width": 0.19, "height": 0.87, "motiveFriction": 0.9, "lateralFriction": 0.8,
                   "flatHeight": 0.75},
        "materials": ["minecraft:black_dye:0:3", "create:iron_sheet:0:3"],
    },
}
