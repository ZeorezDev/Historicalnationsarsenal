from common import *


def _wheel(pos, steer=False, mirrored=False):
    s = {"pos": pos, "types": ["ground_wheel"], "defaultPart": f"{PACK}:de_wheel_450x16", "minValue": 0.6,
         "maxValue": 0.7}
    if steer:
        s["turnsWithSteer"] = True
    if mirrored:
        s["rot"], s["isMirrored"] = [0, 180, 0], True
    return s


VEHICLE = {
    "id": "de_bmw_r75",
    "kind": "vehicles",
    "name": ("BMW R 75 with sidecar", "Sepetli BMW R 75"),
    "historical_name": "BMW R 75 Wehrmachtsgespann",
    "desc": ("Heavy military motorcycle with a sidecar whose wheel is also driven. Seats a rider, a pillion "
             "passenger and one person in the sidecar.",
             "Sepet tekerleği de çekişli ağır askerî motosiklet. Sürücü, arka yolcu ve sepette bir kişi taşır."),
    "introduced": "1941", "periods": ["wartime"],
    "note": "Built from 1941 to 1944. Modelled as a three-wheeled vehicle so it stands and steers like the real "
            "outfit.",
    "sector": "MILITARY", "size": (2.40, 1.73, 1.00), "seats": 3,
    "refs": [
        ref("BMW R 75", "Wikipedia (de)", "https://de.wikipedia.org/wiki/BMW_R_75",
            "Length 2.40 m, width 1.73 m, height 1.00 m, wheelbase 1.444 m, about 420 kg, 4.50-16 tyres, "
            "driven sidecar wheel, from 1941 (secondary source)"),
    ],
    "mts": {
        "motorized": {"isRearWheelDrive": True, "axleRatio": 5.3, "emptyMass": 420, "fuelCapacity": 24000,
                      "defaultFuelQty": 0, "hasOpenTop": True, "hasHeadlights": True, "hasRunningLights": True,
                      "brakingFactor": 1.0},
        "parts": [_wheel([0, 0.33, 0.722], steer=True), _wheel([0, 0.33, -0.722]),
                  _wheel([-1.25, 0.33, -0.522], mirrored=True),
                  engine([0, 0.42, 0.22], "de_engine_bmw_r75"),
                  seat([0, 0.88, -0.25], True, [0.9, 0.3, -0.25]),
                  seat([0, 0.90, -0.70], False, [0.9, 0.3, -0.70]),
                  seat([-0.85, 0.55, -0.45], False, [-1.7, 0.3, -0.45]),
                  crate([-0.85, 0.75, -0.95], "de_storage_boot")],
        "collisionGroups": [
            body([(0, 0.60, z, 0.8, 1.0) for z in (-0.60, 0.20, 0.80)]
                 + [(-0.85, 0.55, z, 0.7, 0.6) for z in (-0.60, 0.10, 0.60)]),
        ],
        "rendering": {
            "animatedObjects": [steering([0, 0.98, 0.419], [0, -0.906, 0.423]),
                                {"objectName": "&headlight_c", "applyAfter": "$steering_wheel", "animations": []}],
            "lightObjects": headlights((("c", 0.0),), 0.90, 0.797, beam=12.0) + taillights(("c",)),
        },
    },
}

ENGINES = {
    "de_engine_bmw_r75": {
        "name": ("BMW 750 cm³ flat-twin engine", "BMW 750 cm³ boxer motor"),
        "desc": ("Air-cooled flat-twin engine of the R 75.", "R 75'in hava soğutmalı boxer motoru."),
        "engine": {"type": "normal", "isAutomatic": True, "starterPower": 40, "shiftSpeed": 18, "maxRPM": 4400,
                   "idleRPM": 800, "startRPM": 500, "stallRPM": 400, "fuelConsumption": 0.5, "fuelType": "gasoline",
                   "gearRatios": [-4.0, 0, 3.6, 2.3, 1.5, 1.1], "clutchTime": 8},
        "materials": ["minecraft:iron_ingot:0:6", "create:precision_mechanism:0:1"],
        "icon": "art/icons/vehicles/de_engine_bmw_r75.txt",
    },
}

WHEELS = {
    "de_wheel_450x16": {
        "name": ("4.50-16 motorcycle wheel", "4.50-16 motosiklet tekerleği"),
        "desc": ("Spoked motorcycle wheel with a cross-country tyre.", "Arazi lastikli telli motosiklet tekerleği."),
        "ground": {"isWheel": True, "width": 0.11, "height": 0.66, "motiveFriction": 0.85, "lateralFriction": 0.8,
                   "flatHeight": 0.56},
        "materials": ["minecraft:black_dye:0:1", "create:iron_sheet:0:1"],
    },
}
