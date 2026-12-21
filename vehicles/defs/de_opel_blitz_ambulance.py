from common import *

VEHICLE = {
    "id": "de_opel_blitz_ambulance",
    "kind": "vehicles",
    "name": ("Opel Blitz 3.6-36 S ambulance", "Opel Blitz 3.6-36 S ambulans"),
    "historical_name": "Opel Blitz 3,6-36 S Krankenkraftwagen (Kfz. 305)",
    "desc": ("Closed box-body ambulance on the Opel Blitz 3.6-36 S chassis, with two stretcher places, an "
             "attendant seat and rear doors.",
             "Opel Blitz 3.6-36 S şasisi üzerine kapalı kasalı ambulans. İki sedye yeri, bir refakatçi koltuğu ve "
             "arka kapıları vardır."),
    "introduced": "1937", "periods": ["prewar", "wartime", "occupation", "two_states"],
    "note": "Box bodies (Kofferaufbau) on the 3.6 chassis are documented; no dimensions of the ambulance body were "
            "found, so the body uses the cargo truck's envelope. Source pending.",
    "sector": "TRANSPORT", "size": (6.05, 2.24, 2.68), "seats": 5,
    "refs": [
        ref("Opel Blitz 3,6", "Wikipedia (de)", "https://de.wikipedia.org/wiki/Opel_Blitz_3,6",
            "Chassis dimensions; body types listed as cargo, box body (Kofferwagen) and bus. PENDING: no ambulance "
            "body dimensions in the source"),
        ref("Kfz. 305 Blitz", "WW2DB", "https://ww2db.com/vehicle_spec.php?q=R298",
            "Names the Kfz. 305 designation on the Blitz; secondary, no body data"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 5.7, "emptyMass": 2900, "fuelCapacity": 82000,
                      "defaultFuelQty": 0, "hasHeadlights": True, "hasRunningLights": True, "brakingFactor": 1.0},
        "parts": wheels((0.77, 0.81), 0.435, [1.80, -1.80], "de_wheel_190x20", 0.80, 0.95) + [
            engine([0, 0.90, 1.65], "de_engine_opel_36"),
            seat([0.42, 1.18, 0.02], True, [1.6, 0.3, 0.40]),
            seat([-0.42, 1.18, 0.02], False, [-1.6, 0.3, 0.40]),
            seat([0, 1.46, -0.65], False, [0, 0.3, -4.0]),
            seat([0.72, 1.62, -2.10], False, [0.5, 0.3, -4.0]),
            seat([-0.72, 1.62, -2.10], False, [-0.5, 0.3, -4.0]),
            crate([0, 1.40, -3.00]),
        ],
        "collisionGroups": [
            body([(x, 1.85, z, 1.1, 1.5) for x in (0.55, -0.55) for z in (-2.80, -1.75, -0.95)]
                 + [(x, 1.40, 0.35, 1.0, 1.2) for x in (0.5, -0.5)]
                 + [(0, 1.05, z, 1.0, 0.8) for z in (1.45, 2.20)]),
            door_box("door_l", [1.02, 1.30, 0.55]), door_box("door_r", [-1.02, 1.30, 0.55]),
            door_box("door_rear_left", [0.5, 1.80, -3.42], 0.4, 1.0),
            door_box("door_rear_right", [-0.5, 1.80, -3.42], 0.4, 1.0),
        ],
        "rendering": {
            "animatedObjects": [
                steering([0.42, 1.62, 0.70], [0, -3.86, 4.60]),
                door("$door_l", [0.99, 1.30, 0.98], -1), door("$door_r", [-0.99, 1.30, 0.98], 1),
                door("$door_rear_left", [0.98, 1.70, -3.34], -1, angle=100),
                door("$door_rear_right", [-0.98, 1.70, -3.34], 1, angle=100),
            ],
            "lightObjects": headlights((("l", 0.78), ("r", -0.78)), 1.38, 2.40) + taillights(),
        },
    },
}
