from common import *

VEHICLE = {
    "id": "de_cargo_trailer",
    "kind": "vehicles",
    "name": ("Tandem-axle cargo trailer", "Çift dingilli yük römorku"),
    "historical_name": "Zweiachsiger Lastanhänger",
    "desc": ("Wooden drop-side cargo trailer with a canvas cover. Hooks onto the tow hitch of the Opel Blitz, "
             "the Horch 901 or the Lanz Bulldog.",
             "Branda örtülü, ahşap kapaklı yük römorku. Opel Blitz, Horch 901 veya Lanz Bulldog'un çeki kancasına "
             "takılır."),
    "introduced": "1936", "periods": ["prewar", "wartime", "occupation", "two_states"],
    "note": "Representative of light cargo trailers of the period, not one documented type; dimensions are typical "
            "values, not taken from a single source.",
    "sector": "TRANSPORT", "size": (4.0, 1.86, 2.0), "seats": 0,
    "refs": [
        ref("Opel Blitz 3,6", "Wikipedia (de)", "https://de.wikipedia.org/wiki/Opel_Blitz_3,6",
            "Body proportions follow the Blitz drop-side bed; no single trailer type is modelled"),
    ],
    "mts": {
        "motorized": {"isTrailer": True, "emptyMass": 900, "hasRunningLights": True, "brakingFactor": 1.0},
        "parts": wheels(0.82, 0.375, [0.45, -0.45], "de_wheel_600x18", 0.70, 0.80, steer_axles=()) + [
            crate([0, 1.10, 0.0], "de_storage_truck"),
        ],
        "connectionGroups": [hookup([0, 0.56, 2.42])],
        "collisionGroups": [body([(0, 1.40, z, 1.7, 1.2) for z in (-0.85, 0.85)])],
        "rendering": {"lightObjects": taillights()},
    },
}
