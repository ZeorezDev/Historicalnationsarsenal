"""Engines of the hna_gb pack. One row per real power unit; figures are rounded period data.
id | sound family | maker and layout | capacity l | bhp | rpm at full power | idle rpm | fuel | gearbox | starter
"""
ROWS = """
austin_7 | small4 | Austin side-valve four | 0.75 | 17 | 3800 | 700 | p | car4 | 34
austin_8 | small4 | Austin side-valve four | 0.90 | 27 | 4400 | 680 | p | car4 | 36
austin_10 | small4 | Austin side-valve four | 1.13 | 32 | 4000 | 650 | p | car4 | 38
austin_12 | mid4 | Austin side-valve four | 1.54 | 42 | 4000 | 620 | p | car4 | 42
austin_a40 | ohv4 | Austin overhead-valve four | 1.20 | 40 | 4300 | 640 | p | car4 | 42
austin_fx3 | ohv4 | Austin overhead-valve four | 2.20 | 52 | 3800 | 560 | p | car4 | 46
austin_k | six | Austin overhead-valve six | 3.46 | 60 | 3000 | 540 | p | lorry4 | 52
austin_k5 | six | Austin overhead-valve six | 4.00 | 85 | 3000 | 520 | p | lorry4 | 54
morris_8 | small4 | Morris side-valve four | 0.92 | 29 | 4400 | 700 | p | car4 | 36
morris_10 | ohv4 | Morris overhead-valve four | 1.14 | 37 | 4600 | 680 | p | car4 | 38
morris_cs8 | six | Morris Commercial side-valve six | 3.48 | 60 | 2800 | 540 | p | lorry4 | 50
morris_c4 | mid4 | Morris Commercial four | 3.52 | 70 | 3000 | 540 | p | lorry4 | 50
ford_8 | small4 | Ford side-valve four | 0.93 | 23 | 4000 | 680 | p | car3 | 34
ford_10 | small4 | Ford side-valve four | 1.17 | 32 | 4000 | 650 | p | car3 | 36
ford_v8 | v8 | Ford side-valve V8 | 3.62 | 85 | 3800 | 520 | p | lorry4 | 54
ford_v8_ca | v8 | Ford of Canada side-valve V8 | 3.92 | 95 | 3600 | 520 | p | lorry4 | 54
minx | small4 | Hillman side-valve four | 1.19 | 35 | 4100 | 650 | p | car4 | 38
humber_six | six | Humber side-valve six | 4.09 | 85 | 3400 | 520 | p | car4 | 54
standard_8 | small4 | Standard side-valve four | 1.02 | 31 | 4000 | 680 | p | car4 | 36
standard_12 | mid4 | Standard side-valve four | 1.61 | 44 | 3800 | 620 | p | car4 | 42
vanguard | ohv4 | Standard wet-liner overhead-valve four | 2.09 | 68 | 4200 | 600 | p | car3 | 46
rover_10 | ohv4 | Rover overhead-valve four | 1.39 | 48 | 4200 | 640 | p | car4 | 42
rover_75 | six | Rover inlet-over-exhaust six | 2.10 | 72 | 4000 | 580 | p | car4 | 48
land_rover | ohv4 | Rover inlet-over-exhaust four | 1.60 | 50 | 4000 | 620 | p | jeep | 44
vauxhall_10 | ohv4 | Vauxhall overhead-valve four | 1.20 | 35 | 3800 | 640 | p | car3 | 38
wolseley_18 | six | Wolseley overhead-valve six | 2.32 | 85 | 4000 | 580 | p | car4 | 50
phantom_v12 | v12 | Rolls-Royce overhead-valve V12 | 7.34 | 165 | 3000 | 420 | p | car4 | 66
bentley_six | six | Rolls-Royce B-series inlet-over-exhaust six | 4.26 | 130 | 4000 | 480 | p | car4 | 58
willys | mid4 | Willys Go-Devil side-valve four | 2.20 | 60 | 4000 | 600 | p | jeep3 | 48
dodge | six | Dodge T-214 side-valve six | 3.77 | 92 | 3200 | 560 | p | lorry4 | 54
bedford | six | Bedford overhead-valve six | 3.52 | 72 | 3000 | 540 | p | lorry4 | 52
leyland_petrol | mid4 | Leyland overhead-camshaft four | 6.00 | 73 | 2100 | 460 | p | lorry4 | 58
leyland_diesel | aec | Leyland direct-injection diesel six | 7.40 | 100 | 1800 | 420 | d | heavy5 | 66
aec_77 | aec | AEC diesel six | 7.70 | 95 | 1800 | 420 | d | heavy4 | 66
aec_96 | aec | AEC diesel six | 9.60 | 115 | 1800 | 400 | d | heavy4 | 70
aec_petrol | six | AEC petrol six | 5.10 | 80 | 2600 | 480 | p | lorry4 | 58
gardner_5 | gardner | Gardner 5LW direct-injection diesel five | 7.00 | 85 | 1700 | 420 | d | heavy4 | 64
gardner_6 | gardner | Gardner 6LW direct-injection diesel six | 8.40 | 102 | 1700 | 420 | d | heavy6 | 68
albion | six | Albion petrol six | 4.00 | 80 | 2800 | 500 | p | lorry4 | 56
crossley | mid4 | Crossley overhead-valve four | 5.27 | 91 | 2600 | 480 | p | lorry4 | 58
dennis | mid4 | Dennis side-valve four | 3.77 | 70 | 2800 | 520 | p | lorry4 | 52
chevrolet | six | Chevrolet overhead-valve 216 six | 3.54 | 85 | 3400 | 540 | p | lorry4 | 54
bsa_m20 | single | BSA side-valve single | 0.50 | 13 | 4200 | 700 | p | bike4 | 24
bsa_m21 | single | BSA side-valve single | 0.59 | 15 | 4000 | 680 | p | bike4 | 25
norton_16h | single | Norton side-valve single | 0.49 | 14 | 4500 | 700 | p | bike4 | 24
norton_big4 | single | Norton side-valve single | 0.63 | 15 | 4000 | 650 | p | bike4 | 26
matchless | single_ohv | Matchless overhead-valve single | 0.35 | 16 | 5600 | 780 | p | bike4 | 24
triumph_3hw | single_ohv | Triumph overhead-valve single | 0.34 | 17 | 5200 | 780 | p | bike4 | 24
enfield_co | single_ohv | Royal Enfield overhead-valve single | 0.35 | 16 | 5200 | 780 | p | bike4 | 24
enfield_re | stroke2 | Royal Enfield two-stroke single | 0.13 | 4 | 4500 | 1000 | p | bike3 | 20
speed_twin | twin | Triumph overhead-valve parallel twin | 0.50 | 27 | 6300 | 800 | p | bike4 | 26
bsa_a7 | twin | BSA overhead-valve parallel twin | 0.50 | 26 | 6000 | 800 | p | bike4 | 26
fordson | tvo | Fordson vaporising-oil four | 4.38 | 27 | 1100 | 420 | p | tractor3 | 40
te20 | ohv4 | Continental / Standard overhead-valve four | 1.97 | 24 | 2000 | 480 | p | tractor4 | 40
david_brown | tvo | David Brown overhead-valve four | 2.52 | 35 | 2000 | 480 | p | tractor4 | 42
marshall | marshall | Marshall single-cylinder two-stroke diesel | 6.00 | 40 | 750 | 320 | d | tractor3 | 56
fowler_vf | crawler | Marshall single-cylinder two-stroke diesel, crawler tune | 6.00 | 40 | 750 | 320 | d | crawler | 58
roller | roller | Aveling-Barford diesel four | 3.40 | 30 | 1500 | 420 | d | roller | 50
""".strip().splitlines()

# every box needs a reverse: MTS crashes the server when a gearbox without one is shifted down from neutral. On a
# motorcycle it stands for the rider walking the machine backwards.
GEARS = {
    "car4": ([-4.0, 0, 3.9, 2.4, 1.5, 1.0], 18, 9), "car3": ([-3.9, 0, 3.1, 1.8, 1.0], 20, 10),
    "jeep": ([-5.6, 0, 5.6, 3.0, 1.6, 1.0], 18, 9), "jeep3": ([-4.6, 0, 4.4, 2.0, 1.0], 18, 9),
    "lorry4": ([-6.4, 0, 6.2, 3.2, 1.7, 1.0], 24, 12), "heavy4": ([-6.0, 0, 5.6, 3.1, 1.7, 1.0], 28, 14),
    "heavy5": ([-6.6, 0, 6.8, 4.2, 2.6, 1.6, 1.0], 28, 14), "heavy6": ([-7.2, 0, 7.4, 4.9, 3.3, 2.2, 1.5, 1.0], 30, 15),
    "bike4": ([-6.0, 0, 3.2, 1.9, 1.3, 1.0], 12, 6), "bike3": ([-6.0, 0, 3.1, 1.7, 1.0], 14, 7),
    "tractor3": ([-3.0, 0, 3.4, 1.9, 1.0], 26, 13), "tractor4": ([-3.6, 0, 4.6, 2.9, 1.8, 1.0], 22, 11),
    "crawler": ([-3.4, 0, 4.0, 2.4, 1.5, 1.0], 26, 13), "roller": ([-1.0, 0, 2.0, 1.0], 26, 13),
}

LAYOUT_TR = [
    ("overhead-valve parallel twin", "üstten supaplı paralel iki silindirli"), ("overhead-valve single", "üstten supaplı tek silindirli"),
    ("side-valve single", "yandan supaplı tek silindirli"), ("two-stroke single", "iki zamanlı tek silindirli"),
    ("single-cylinder two-stroke diesel", "tek silindirli iki zamanlı dizel"), (", crawler tune", ", paletli ayarı"),
    ("direct-injection diesel five", "direkt püskürtmeli beş silindirli dizel"), ("direct-injection diesel six", "direkt püskürtmeli altı silindirli dizel"),
    ("wet-liner overhead-valve four", "ıslak gömlekli üstten supaplı dört silindirli"), ("inlet-over-exhaust six", "emme üstte altı silindirli"),
    ("inlet-over-exhaust four", "emme üstte dört silindirli"), ("overhead-valve V12", "üstten supaplı V12"),
    ("overhead-valve 216 six", "üstten supaplı 216 altı silindirli"), ("overhead-camshaft four", "üstten eksantrikli dört silindirli"),
    ("overhead-valve four", "üstten supaplı dört silindirli"), ("overhead-valve six", "üstten supaplı altı silindirli"),
    ("side-valve four", "yandan supaplı dört silindirli"), ("side-valve six", "yandan supaplı altı silindirli"),
    ("side-valve V8", "yandan supaplı V8"), ("vaporising-oil four", "gaz yağlı dört silindirli"), ("diesel four", "dört silindirli dizel"),
    ("diesel six", "altı silindirli dizel"), ("petrol six", "altı silindirli benzinli"), ("Ford of Canada", "Ford Kanada"),
    ("Morris Commercial four", "Morris Commercial dört silindirli"),
]


def table():
    out = {}
    for row in ROWS:
        id_, fam, label, cap, hp, rpm, idle, fuel, box, starter = [c.strip() for c in row.split("|")]
        rpm, idle, hp, cap = int(rpm), int(idle), int(hp), float(cap)
        tr = label
        for a, b in LAYOUT_TR:
            if a in tr:
                tr = tr.replace(a, b)
        gears, shift, clutch = GEARS[box]
        kind = "bike" if box.startswith("bike") else "diesel" if fuel == "d" else "tractor" if box.startswith("tractor") else "v" if fam in ("v8", "v12") else "six" if fam == "six" else "four"
        iron = max(4, min(18, round(4 + cap * 1.6)))
        out["gb_engine_" + id_] = dict(
            name=(f"{label} engine ({cap:.2g} l, {hp} bhp)", f"{tr} motor ({f'{cap:.2g}'.replace('.', ',')} l, {hp} bg)"),
            desc=(f"British vehicle power unit. Full power at {rpm} rpm; runs on {'diesel oil' if fuel == 'd' else 'petrol'}.",
                  f"Britanya araç güç ünitesi. Tam gücünü {rpm} d/d'de verir; {'motorin' if fuel == 'd' else 'benzin'} ile çalışır."),
            family=fam, icon=kind, hp=hp, top_gear=gears[-1], rpm=rpm, diesel=fuel == "d",
            engine={"type": "normal", "isAutomatic": True, "starterPower": int(starter), "shiftSpeed": shift, "maxRPM": round(rpm * 1.12),
                    "maxSafeRPM": rpm, "idleRPM": idle, "startRPM": round(idle * .72), "stallRPM": round(idle * .55),
                    "fuelConsumption": round(.22 + hp / 62, 2), "fuelType": "diesel" if fuel == "d" else "gasoline",
                    "gearRatios": gears, "clutchTime": clutch, "coolingCoefficient": 6.0},
            materials=[f"minecraft:iron_ingot:0:{iron}", f"create:precision_mechanism:0:{1 + (hp > 55) + (hp > 110)}"])
    return out
