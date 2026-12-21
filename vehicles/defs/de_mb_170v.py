from common import *

VEHICLE = {
    "id": "de_mb_170v",
    "kind": "vehicles",
    "name": ("Mercedes-Benz 170 V saloon", "Mercedes-Benz 170 V sedan"),
    "historical_name": "Mercedes-Benz 170 V (W 136) Limousine",
    "desc": ("Four-door, five-seat saloon. The most-built German car of the late 1930s; production started again "
             "in 1946.",
             "Dört kapılı, beş kişilik sedan. 1930'ların sonunda en çok üretilen Alman otomobili. Üretimi 1946'da "
             "yeniden başladı."),
    "introduced": "1936", "periods": ["prewar", "wartime", "occupation", "two_states"],
    "note": "Presented February 1936; civilian production stopped in 1942 and resumed in 1946.",
    "sector": "TRANSPORT", "size": (4.27, 1.57, 1.56), "seats": 4,
    "refs": [
        ref("Mercedes-Benz W 136", "Wikipedia (de)", "https://de.wikipedia.org/wiki/Mercedes-Benz_W_136",
            "Wheelbase 2.845 m, length 4.27 m, width 1.57 m, height about 1.56 m, 5.25-16 tyres, 38 PS, "
            "108 km/h, production dates (secondary source)"),
    ],
    "variants": [
        {"sub": "_taxi", "name": ("Mercedes-Benz 170 V taxi", "Mercedes-Benz 170 V taksi"),
         "desc": ("The 170 V saloon as a taxi, with a roof sign and a yellow side band.",
                  "Tavan tabelalı ve sarı yan şeritli taksi olarak 170 V sedan."),
         "extra": ["minecraft:yellow_dye:0:1"]},
        {"sub": "_police", "name": ("Mercedes-Benz 170 V police car", "Mercedes-Benz 170 V polis aracı"),
         "desc": ("The 170 V saloon in police service, dark green with a roof sign. Source for the livery pending.",
                  "Polis hizmetinde, koyu yeşil ve tavan tabelalı 170 V sedan. Boya şeması için kaynak bekleniyor."),
         "extra": ["minecraft:green_dye:0:1"]},
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 3.9, "emptyMass": 1150, "fuelCapacity": 43000,
                      "defaultFuelQty": 0, "hasHeadlights": True, "hasRunningLights": True, "brakingFactor": 1.0},
        "parts": wheels(0.66, 0.335, [1.4225, -1.4225], "de_wheel_525x16_road", 0.6, 0.75) + [
            engine([0, 0.60, 1.20], "de_engine_mb_17"),
            seat([0.36, 0.62, -0.32], True, [1.3, 0.3, -0.32]),
            seat([-0.36, 0.62, -0.32], False, [-1.3, 0.3, -0.32]),
            seat([0.36, 0.62, -1.02], False, [1.3, 0.3, -1.02]),
            seat([-0.36, 0.62, -1.02], False, [-1.3, 0.3, -1.02]),
            crate([0, 0.85, -1.70], "de_storage_boot"),
        ],
        "collisionGroups": [
            body([(0, 0.95, z, 1.3, 1.2) for z in (-1.40, -0.30)] + [(0, 0.70, z, 1.1, 0.8) for z in (0.70, 1.40)]),
            door_box("door_fl", [0.70, 0.75, -0.10]), door_box("door_fr", [-0.70, 0.75, -0.10]),
            door_box("door_rl", [0.70, 0.75, -0.80]), door_box("door_rr", [-0.70, 0.75, -0.80]),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.36, 1.02, 0.08], [0, -3.44, 4.91]),
                door("$door_fl", [0.68, 0.65, 0.38], -1), door("$door_rl", [0.68, 0.65, -0.56], -1),
                door("$door_fr", [-0.68, 0.65, 0.38], 1), door("$door_rr", [-0.68, 0.65, -0.56], 1),
            ],
            "lightObjects": headlights((("l", 0.50), ("r", -0.50)), 0.94, 1.845) + taillights(),
        },
    },
}

ENGINES = {
    "de_engine_mb_17": {
        "name": ("Mercedes-Benz 1.7 l four-cylinder engine", "Mercedes-Benz 1,7 l dört silindirli motor"),
        "desc": ("Side-valve petrol engine of the 170 V.", "170 V'nin yandan supaplı benzinli motoru."),
        "engine": {"type": "normal", "isAutomatic": True, "starterPower": 50, "shiftSpeed": 22, "maxRPM": 3800,
                   "idleRPM": 650, "startRPM": 500, "stallRPM": 400, "fuelConsumption": 0.8, "fuelType": "gasoline",
                   "gearRatios": [-4.6, 0, 4.6, 2.6, 1.6, 1.0], "clutchTime": 10},
        "materials": ["minecraft:iron_ingot:0:8", "create:precision_mechanism:0:1"],
        "icon": "art/icons/vehicles/de_engine_mb_17.txt",
    },
}

WHEELS = {
    "de_wheel_525x16_road": {
        "name": ("5.25-16 road wheel", "5.25-16 yol tekerleği"),
        "desc": ("Pressed-steel wheel with a road tyre and a hub cap.", "Yol lastikli, jant kapaklı pres çelik tekerlek."),
        "ground": {"isWheel": True, "width": 0.135, "height": 0.67, "motiveFriction": 0.9, "lateralFriction": 0.85,
                   "flatHeight": 0.58},
        "materials": ["minecraft:black_dye:0:2", "create:iron_sheet:0:2"],
    },
}
