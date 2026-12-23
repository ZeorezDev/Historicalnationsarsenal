from common import *

VEHICLE = {
    "id": "de_vw_type11",
    "kind": "vehicles",
    "name": ("Volkswagen Type 11 saloon", "Volkswagen Type 11 sedan"),
    "historical_name": "Volkswagen Typ 11 Limousine",
    "desc": ("Rear-engined two-door saloon. Series production began under British control at the end of 1945.",
             "Motoru arkada, iki kapılı sedan. Seri üretimi 1945 sonunda İngiliz denetiminde başladı."),
    "introduced": "1945", "periods": ["occupation", "two_states"],
    "note": "Series production from 27 December 1945 at Wolfsburg under the British military government. Earlier "
            "pre-war cars were prototypes and small batches and are not represented here.",
    "sector": "TRANSPORT", "size": (4.07, 1.54, 1.55), "seats": 4,
    "refs": [
        ref("Volkswagen Type 11 history", "Volkswagen newsroom", "https://www.volkswagen-newsroom.com/",
            "Length 4.07 m, width 1.54 m, height 1.55 m, wheelbase 2.40 m, start of series production 27 Dec 1945"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 5.0, "emptyMass": 730, "fuelCapacity": 40000,
                      "defaultFuelQty": 0, "hasHeadlights": True, "hasRunningLights": True, "brakingFactor": 1.0},
        "parts": wheels(0.645, 0.335, [1.20, -1.20], "de_wheel_525x16_road", 0.6, 0.75) + [
            engine([0, 0.55, -1.60], "de_engine_vw_flat4"),
            seat([0.34, 0.62, 0.17], True, [1.2, 0.3, 0.17]),
            seat([-0.34, 0.62, 0.17], False, [-1.2, 0.3, 0.17]),
            seat([0.30, 0.62, -0.72], False, [1.2, 0.3, 0.17]),
            seat([-0.30, 0.62, -0.72], False, [-1.2, 0.3, 0.17]),
            crate([0, 0.75, 1.55], "de_storage_boot"),
        ],
        "collisionGroups": [
            body([(0, 0.90, z, 1.3, 1.1) for z in (-1.35, -0.25, 0.85)] + [(0, 0.60, 1.60, 1.0, 0.6)]),
            door_box("door_l", [0.70, 0.75, 0.25]), door_box("door_r", [-0.70, 0.75, 0.25]),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.35, 1.00, 0.40], [0, -3.00, 5.20]),
                door("$door_l", [0.68, 0.70, 0.76], -1), door("$door_r", [-0.68, 0.70, 0.76], 1),
            ],
            "lightObjects": headlights((("l", 0.665), ("r", -0.665)), 0.74, 1.645) + taillights(),
        },
    },
}
