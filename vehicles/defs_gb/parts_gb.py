"""Wheels, seats, holds, tanks and implements of the hna_gb pack. Wheel sizes come from the models."""
import json, pathlib

SPECS = pathlib.Path(__file__).resolve().parent.parent / "specs_gb"

SURFACE = {   # share of hard-road grip kept on each surface
    "road": {"dirt": .90, "dirt_wet": .62, "grass": .84, "gravel": .86, "sand": .58, "sand_wet": .52, "snow": .55, "ice": .30, "clay": .65},
    "truck": {"dirt": .96, "dirt_wet": .78, "grass": .92, "gravel": .94, "sand": .74, "sand_wet": .68, "snow": .72, "ice": .38, "clay": .80},
    "field": {"dirt": 1.05, "dirt_wet": .95, "grass": 1.02, "gravel": 1.0, "sand": .92, "sand_wet": .88, "snow": .90, "ice": .48, "clay": .96},
    "farm": {"dirt": 1.15, "dirt_wet": 1.08, "grass": 1.12, "gravel": 1.05, "sand": 1.0, "sand_wet": .98, "snow": 1.02, "ice": .56, "clay": 1.1},
    "roll": {"dirt": 1.0, "dirt_wet": .70, "grass": .90, "gravel": 1.0, "sand": .80, "sand_wet": .74, "snow": .50, "ice": .25, "clay": .74},
}
# id: surface class, climb, motive grip, lateral grip, name EN, name TR
WHEELS = {
    "small14": ("road", .56, .92, .92, "14-inch disc wheel (Morris Minor)", "14 inç disk tekerlek (Morris Minor)"),
    "easi16": ("road", .56, .91, .88, "16-inch disc wheel", "16 inç disk tekerlek"),
    "easi17": ("road", .56, .89, .86, "17-inch Easiclean wheel", "17 inç Easiclean tekerlek"),
    "easi17_cream": ("road", .56, .89, .86, "17-inch Easiclean wheel, cream", "17 inç Easiclean tekerlek, krem"),
    "easi17_wd": ("truck", .66, .93, .87, "17-inch WD light utility wheel", "17 inç askerî hafif araç tekerleği"),
    "wire19": ("road", .56, .87, .82, "19-inch wire wheel", "19 inç telli tekerlek"),
    "large16": ("road", .56, .93, .89, "16-inch large saloon wheel", "16 inç büyük sedan tekerleği"),
    "large16_wd": ("field", .78, 1.0, .89, "9.00-16 WD staff car wheel", "9.00-16 askerî makam aracı tekerleği"),
    "rolls18": ("road", .56, .95, .91, "18-inch wheel with polished disc", "18 inç parlak kapaklı tekerlek"),
    "landrover": ("field", .84, 1.04, .90, "6.00-16 Land Rover wheel", "6.00-16 Land Rover tekerleği"),
    "ndt16": ("field", .84, 1.03, .90, "6.00-16 non-directional jeep wheel", "6.00-16 çift yönlü cip tekerleği"),
    "wd16": ("truck", .74, .96, .87, "16-inch WD truck wheel", "16 inç askerî kamyon tekerleği"),
    "truck16": ("field", .78, .99, .88, "9.00-16 run-flat truck wheel", "9.00-16 patlamaya dayanıklı kamyon tekerleği"),
    "cmp16": ("field", .80, 1.0, .88, "9.00-16 CMP wheel", "9.00-16 CMP tekerleği"),
    "cmp20": ("field", .86, 1.03, .88, "10.50-20 CMP wheel", "10.50-20 CMP tekerleği"),
    "wd20": ("field", .84, 1.01, .88, "10.50-20 cross-country wheel", "10.50-20 arazi tekerleği"),
    "truck20": ("truck", .72, .95, .87, "32x6 lorry wheel", "32x6 kamyon tekerleği"),
    "truck20_dual": ("truck", .72, 1.0, .92, "32x6 twin lorry wheels", "32x6 çift kamyon tekerleği"),
    "truck20_civ": ("truck", .70, .95, .87, "32x6 lorry wheel, painted", "32x6 kamyon tekerleği, boyalı"),
    "truck20_civ_dual": ("truck", .70, 1.0, .92, "32x6 twin lorry wheels, painted", "32x6 çift kamyon tekerleği, boyalı"),
    "heavy20": ("field", .84, 1.0, .88, "10.50-22 heavy lorry wheel", "10.50-22 ağır kamyon tekerleği"),
    "heavy20_dual": ("truck", .80, 1.04, .93, "10.50-22 twin heavy lorry wheels", "10.50-22 çift ağır kamyon tekerleği"),
    "heavy20_civ": ("truck", .72, .97, .88, "36x8 haulage wheel", "36x8 nakliye tekerleği"),
    "heavy20_civ_dual": ("truck", .72, 1.02, .93, "36x8 twin haulage wheels", "36x8 çift nakliye tekerleği"),
    "scammell": ("field", 1.02, 1.12, .92, "13.50-20 Scammell balloon wheel", "13.50-20 Scammell balon tekerleği"),
    "bus": ("road", .60, .94, .88, "36x8 bus wheel", "36x8 otobüs tekerleği"),
    "bus_dual": ("road", .60, 1.0, .93, "36x8 twin bus wheels", "36x8 çift otobüs tekerleği"),
    "moto19": ("truck", .64, .93, .88, "3.25-19 motorcycle wheel", "3.25-19 motosiklet tekerleği"),
    "moto_flea": ("road", .56, .86, .80, "2.50-19 lightweight wheel", "2.50-19 hafif motosiklet tekerleği"),
    "tractor_front": ("farm", .80, .80, .94, "Tractor front wheel", "Traktör ön tekerleği"),
    "tractor_rear": ("farm", .92, 1.24, .96, "11-36 tractor driving wheel", "11-36 traktör çeki tekerleği"),
    "te20_front": ("farm", .76, .80, .94, "4.00-19 Ferguson front wheel", "4.00-19 Ferguson ön tekerleği"),
    "te20_rear": ("farm", .88, 1.20, .96, "10-28 Ferguson driving wheel", "10-28 Ferguson çeki tekerleği"),
    "db_front": ("farm", .78, .80, .94, "David Brown front wheel", "David Brown ön tekerleği"),
    "db_rear": ("farm", .90, 1.22, .96, "David Brown driving wheel", "David Brown çeki tekerleği"),
    "fm_front": ("farm", .80, .80, .94, "Field Marshall front wheel", "Field Marshall ön tekerleği"),
    "fm_rear": ("farm", .94, 1.26, .97, "Field Marshall driving wheel", "Field Marshall çeki tekerleği"),
    "steel_front": ("farm", .78, .74, .96, "Steel front wheel with ribs", "Kaburgalı çelik ön tekerlek"),
    "steel_rear": ("farm", .90, 1.30, .98, "Spudded steel driving wheel", "Tırnaklı çelik çeki tekerleği"),
    "fork_front": ("road", .40, 1.0, .95, "Fork lift driving wheel", "Forklift çeki tekerleği"),
    "fork_rear": ("road", .40, .80, .90, "Fork lift steering wheel", "Forklift dümen tekerleği"),
    "roll_front": ("roll", .60, .86, .92, "Steel steering roll", "Çelik dümen silindiri"),
    "roll_rear": ("roll", .66, 1.12, .94, "Steel driving roll", "Çelik çeki silindiri"),
    "farm_trailer": ("farm", .74, .80, .88, "Farm trailer wheel", "Tarım römorku tekerleği"),
    "trailer": ("field", .72, .84, .88, "Light trailer wheel", "Hafif römork tekerleği"),
}
STEEL = {"steel_front", "steel_rear", "roll_front", "roll_rear", "fork_front", "fork_rear"}


def wheels():
    out = {}
    for k, (surf, climb, motive, lat, en, tr) in WHEELS.items():
        sz = json.loads((SPECS / f"gb_wheel_{k}.json").read_text(encoding="utf-8"))["layout"]["size"]
        h, w = round(sz[0], 3), round(sz[1], 3)
        climb = max(climb, round(1.12 - h / 2, 3))      # lift of one full block, however small the wheel
        solid = k in STEEL
        g = {"isWheel": True, "width": w, "height": h, "climbHeight": climb, "motiveFriction": motive, "lateralFriction": lat,
             "frictionModifiers": SURFACE[surf]}
        if solid:
            g["flatHeight"], g["canGoFlat"] = h, False
        else:
            g["flatHeight"] = round(h * .87, 3)
        n = max(1, round(h * w * 14))
        out["gb_wheel_" + k] = dict(
            name=(en, tr), ground=g,
            desc=(("Solid wheel; it cannot be punctured." if solid else "Pneumatic tyre on a steel wheel.") + f" Diameter {h:.2f} m.",
                  ("Dolgu tekerlek; patlamaz." if solid else "Çelik jant üzerinde havalı lastik.") + f" Çap {h:.2f} m.".replace(".", ",", 1)),
            materials=[f"create:iron_sheet:0:{n + 1}"] + ([] if solid else [f"minecraft:black_dye:0:{n}"]))
    out["gb_track_contact"] = dict(
        name=("Crawler track contact roller", "Palet zemin temas makarası"), invisible=True,
        desc=("Internal ground contact of the Fowler VF tracks.", "Fowler VF paletlerinin yerleşik zemin teması."),
        ground={"isWheel": True, "width": .36, "height": .88, "flatHeight": .88, "canGoFlat": False, "climbHeight": .90,
                "motiveFriction": 1.30, "lateralFriction": 1.05, "frictionModifiers": SURFACE["farm"]},
        materials=["create:iron_sheet:0:4"])
    return out


SEATS = {
    "gb_seat": ((.75, .75), ("Built-in vehicle seat", "Yerleşik araç koltuğu"),
                ("Seat modelled into the vehicle body.", "Araç gövdesine modellenmiş koltuk.")),
    "gb_seat_compact": ((.36, .50), ("Built-in saddle or bench seat", "Yerleşik sele veya sıra koltuğu"),
                        ("Narrow saddle or bus seat modelled into the vehicle.", "Araca modellenmiş dar sele veya otobüs koltuğu.")),
}
# rows of nine, width, height, usable by implements, names, descriptions
CRATES = {
    "boot": (1, .6, .4, 0, ("Luggage boot", "Bagaj"), ("Boot of a saloon car.", "Sedan otomobilin bagajı.")),
    "luggage": (2, .9, .6, 0, ("Luggage hold", "Bagaj ambarı"), ("Passengers' luggage space.", "Yolcu eşyası için bagaj alanı.")),
    "pannier": (1, .4, .4, 0, ("Panniers", "Heybe"), ("Pannier bags or sidecar locker.", "Yan çantalar veya sepet dolabı.")),
    "toolbox": (1, .5, .4, 1, ("Toolbox and seed box", "Takım ve tohum kutusu"),
                ("Tools and crops. A seed drill sows from this box and a mower fills it.", "Takım ve ürün kutusu. Mibzer tohumu buradan alır, biçme makinesi ürünü buraya koyar.")),
    "utility": (3, .9, .6, 0, ("Stores compartment", "Malzeme bölmesi"), ("Stores and kit behind the seats.", "Koltukların arkasında malzeme ve teçhizat bölmesi.")),
    "light": (4, 1.1, .7, 0, ("Light truck bed", "Hafif kamyonet kasası"), ("Cargo bed of a light truck.", "Hafif kamyonun yük kasası.")),
    "truck": (6, 1.2, .8, 0, ("Cargo bed", "Yük kasası"), ("Cargo bed. Right-click it to load or unload.", "Yük kasası. Yüklemek veya boşaltmak için sağ tıklayın.")),
    "tipper": (5, 1.2, .8, 0, ("Tipping body", "Damper kasası"), ("Bulk load. Raise the body to unload it behind.", "Dökme yük kasası. Boşaltmak için damperi kaldırın.")),
    "skip": (3, 1.0, .7, 0, ("Dumper skip", "Şantiye damper kovası"), ("Spoil skip. Tip it to unload in front.", "Hafriyat kovası. Öne boşaltmak için devirin.")),
    "farm": (4, 1.2, .8, 0, ("Farm trailer bed", "Tarım römorku kasası"), ("Bed for hay, roots and grain.", "Ot, kök bitki ve tahıl kasası.")),
    "cold": (5, 1.2, .9, 0, ("Insulated hold", "Yalıtımlı ambar"), ("Insulated hold for meat, fish and produce.", "Et, balık ve taze ürün için yalıtımlı ambar.")),
    "medical": (3, .9, .65, 0, ("Medical locker", "Sıhhiye dolabı"), ("Medical supplies used to treat wounded riders.", "Yaralı yolcuları tedavi etmek için kullanılan sıhhiye malzemesi.")),
    "workshop": (3, 1.0, .75, 0, ("Workshop locker", "Atölye dolabı"), ("Iron used up to repair vehicles nearby.", "Yakındaki araçların onarımında harcanan demir.")),
    "pallet": (3, 1.0, .8, 0, ("Pallet on the forks", "Çatallardaki palet"), ("Loaded pallet carried by the forks.", "Çatalların taşıdığı yüklü palet.")),
}
CRATES = {"gb_storage_" + k: v for k, v in CRATES.items()}
# millibuckets, width, height
BARRELS = {
    "fuel": (160000, 1.2, .9, ("Fuel tank (160 B)", "Yakıt tankı (160 kova)"), ("Bulk petrol or diesel. Refuels vehicles standing beside it.", "Dökme benzin veya motorin. Yanında duran araçlara yakıt verir.")),
    "fuel_big": (480000, 1.4, 1.1, ("Aviation fuel tank (480 B)", "Uçak yakıtı tankı (480 kova)"), ("Bulk fuel for aircraft and vehicles.", "Uçaklar ve araçlar için dökme yakıt.")),
    "water": (80000, 1.0, .75, ("Water tank (80 B)", "Su tankı (80 kova)"), ("Water for fire pumps, farms and camps.", "Yangın pompası, çiftlik ve kamp suyu.")),
    "jerrycan": (4000, .4, .5, ("Jerrycan (4 B)", "Bidon (4 kova)"), ("Spare fuel can.", "Yedek yakıt bidonu.")),
}
BARRELS = {"gb_barrel_" + k: v for k, v in BARRELS.items()}
# effector type, x of each working box, y, z, delay, names, descriptions
IMPLEMENTS = {
    "gb_implement_plough": ("plow", (-.45, .45), -.80, -.85, 3, ("Two-furrow mounted plough", "İki gövdeli askılı pulluk"),
                            ("Turns grass and dirt into farmland while lowered. Fits any British tractor.", "İndirildiğinde çimi ve toprağı tarla toprağına çevirir. Bütün İngiliz traktörlerine takılır.")),
    "gb_implement_drill": ("planter", (-.9, -.3, .3, .9), -.80, -.70, 3, ("Seed drill", "Mibzer (ekim makinesi)"),
                           ("Sows seed from the tractor's toolbox into farmland while lowered.", "İndirildiğinde traktörün kutusundaki tohumu tarla toprağına eker.")),
    "gb_implement_mower": ("harvester", (-.9, -.3, .3, .9), -.22, -.60, 3, ("Mounted mower", "Askılı biçme makinesi"),
                           ("Cuts ripe crops and tall grass while lowered. The crop goes into the tractor's toolbox.", "İndirildiğinde olgun ekini ve uzun otu biçer. Ürün traktörün kutusuna girer.")),
}
