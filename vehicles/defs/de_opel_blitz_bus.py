from common import *

ZF = 1.445                                    # windscreen plane of the bus (front end shifted 0.525 m)
ROWS = [ZF - 1.40 - i * 0.80 for i in range(5)]

VEHICLE = {
    "id": "de_opel_blitz_bus",
    "kind": "vehicles",
    "name": ("Opel Blitz 3.6-47 bus", "Opel Blitz 3.6-47 otobüs"),
    "historical_name": "Opel Blitz 3,6-47 Omnibus (Ludewig W39)",
    "desc": ("Bus on the extra-long Opel Blitz 3.6-47 chassis with a Ludewig W39-type body. Seats the driver and "
             "24 passengers.",
             "Uzatılmış Opel Blitz 3.6-47 şasisi üzerinde Ludewig W39 tipi gövdeli otobüs. Sürücü ve 24 yolcu "
             "taşır."),
    "introduced": "1939", "periods": ["wartime", "occupation", "two_states"],
    "note": "Ludewig built Blitz buses from 1939 to 1944; about 100 more were finished at Rüsselsheim after the war. "
            "The real body had 28-30 seats; the game model seats 25 including the driver.",
    "sector": "TRANSPORT", "size": (7.45, 2.04, 2.83), "seats": 25,
    "refs": [
        ref("Opel Blitz 3,6", "Wikipedia (de)", "https://de.wikipedia.org/wiki/Opel_Blitz_3,6",
            "3.6-47: extra-long chassis 4,650 mm, length 7.45 m, width 2.04 m, 28-30 seats, body makers incl. "
            "Ludewig (W39 standard body), Ludewig production 1939-1944, 8,336 type 47 chassis"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 6.2, "emptyMass": 3500, "fuelCapacity": 86000,
                      "defaultFuelQty": 0, "hasHeadlights": True, "hasRunningLights": True, "brakingFactor": 1.0},
        "parts": wheels((0.77, 0.81), 0.435, [2.325, -2.325], "de_wheel_190x20", 0.80, 0.95) + [
            engine([0, 0.90, 2.175], "de_engine_opel_36"),
            seat([0.42, 1.18, 0.545], True, [1.6, 0.3, 0.90]),
            seat([-0.42, 1.18, 0.545], False, [-1.6, 0.3, 0.90]),
        ] + [seat([x, 1.28, z], False, [-1.6, 0.3, 0.90], compact=True) for z in ROWS for x in (0.74, 0.38, -0.38, -0.74)]
          + [seat([x, 1.28, -3.755], False, [-1.6, 0.3, 0.90], compact=True) for x in (0.5, 0.0, -0.5)] + [
            crate([0, 2.80, -3.20], "de_storage_truck"),
        ],
        "collisionGroups": [
            body([(x, 1.75, z, 1.0, 1.7) for x in (0.5, -0.5) for z in (-3.70, -2.70, -1.70, -0.70, 0.30, 0.95)]
                 + [(0, 1.05, z, 1.0, 0.8) for z in (1.975, 2.725)]),
            door_box("door_l", [1.02, 1.30, 1.075]), door_box("door_r", [-1.02, 1.30, 1.075]),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.42, 1.62, 1.225], [0, -3.86, 4.60]),
                door("$door_l", [0.99, 1.30, 1.505], -1), door("$door_r", [-0.99, 1.30, 1.505], 1),
            ],
            "lightObjects": headlights((("l", 0.78), ("r", -0.78)), 1.38, 2.925) + taillights(),
        },
    },
}
