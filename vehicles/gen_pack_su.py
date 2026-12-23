"""Generates the Historical Nations Arsenal Soviet ground vehicle content pack for Immersive Vehicles (MTS) 1.20.1,
plus the matching assembly-kit definitions, item models, icons, localization, and stable-ID ledger entries.

Writes:
  vehicles/hna_su/: pack.mcmeta, META-INF/mods.toml, assets/hna_su/packdefinition.json,
      jsondefs/{vehicles,parts}/*.json, language/{en_us,tr_tr}.json, textures/item/**, assets/mts/models/item/*
  src/main/resources/: hna/content/soviet_union/vehicles.json, kit item models, icons, language keys,
      and appends new kit ids to hna/id_ledger.json.

Usage: python -I vehicles/gen_pack_su.py [pack version]
"""
import importlib.util, json, pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "vehicles" / "defs_su"), str(ROOT / "vehicles")]
from common_su import PACK, finalize  # noqa: E402

BASE = ROOT / "vehicles" / PACK
A = BASE / "assets" / PACK
RES = ROOT / "src/main/resources"
HNA = "historical_nations_arsenal"
HA = RES / "assets" / HNA
VERSION = sys.argv[1] if len(sys.argv) > 1 else next(
    line.split("=", 1)[1].strip() for line in (ROOT / "gradle.properties").read_text(encoding="utf-8").splitlines()
    if line.startswith("mod_version="))

SEATS = {
    "su_seat_builtin": {
        "name": ("Built-in Soviet vehicle seat", "Yerleşik Sovyet araç koltuğu"),
        "desc": ("Seat modelled into the Soviet vehicle body.", "Sovyet araç gövdesine modellenmiş koltuk."),
    },
    "su_seat_compact": {
        "name": ("Built-in Soviet transit bench seat", "Yerleşik Sovyet otobüs koltuğu"),
        "desc": ("Compact passenger seat modelled into Soviet buses.", "Sovyet otobüslerine modellenmiş yolcu koltuğu."),
        "size": (0.36, 0.5),
    },
}

CRATES = {
    "su_storage_boot": (1, 0.6, 0.4,
                        ("Built-in luggage trunk", "Yerleşik bagaj bölmesi"),
                        ("Luggage compartment built into the automobile.", "Otomobile yerleşik bagaj bölmesi.")),
    "su_storage_utility": (3, 0.8, 0.55,
                           ("Built-in utility compartment", "Yerleşik hizmet bölmesi"),
                           ("Field equipment and supply compartment.", "Sahra donanımı ve ikmal bölmesi.")),
    "su_storage_truck": (6, 1.2, 0.8,
                         ("Built-in cargo bed", "Yerleşik yük kasası"),
                         ("Cargo bed of a Soviet truck or trailer. Click the rear of the bed to open.",
                          "Sovyet kamyon veya römork yük kasası. Açmak için kasanın arka kısmına tıklayın.")),
    "su_storage_medical": (3, 0.9, 0.65,
                           ("Ambulance medical cabinet", "Ambulans sıhhiye dolabı"),
                           ("Stores medical satchels and dressings used by the ambulance to treat wounded riders.",
                            "Ambulansın yaralı yolcuları tedavi etmek için kullandığı sıhhiye çantalarını barındırır.")),
    "su_storage_workshop": (3, 1.0, 0.75,
                            ("Mobile repair workshop locker", "Seyyar tamir atölyesi dolabı"),
                            ("Stores iron sheets, ingots and field toolkits used to repair nearby vehicles.",
                             "Yakındaki araçları onarmak için kullanılan demir levha, külçe ve bakım takımlarını tutar.")),
    "su_storage_agri": (3, 0.75, 0.5,
                        ("Agricultural implement & crop box", "Tarım alet ve ürün sandığı"),
                        ("Holds hoes/spades for plowing, seeds for planting, and harvested crops.",
                         "Sürmek için çapa/kürek, ekim için tohum ve hasat edilen ürünleri barındırır.")),
}

BARRELS = {
    "su_barrel_fuel": (160000, 1.2, 0.9,
                       ("Fuel tanker cistern (160 B)", "Akaryakıt tankeri sarnıcı (160 kova)"),
                       ("3,200 l-class aviation and motor fuel cistern. Supplies nearby vehicles with stored fuel.",
                        "Depolanan gerçek yakıtla yakındaki uyumlu araçlara ikmal sağlayan tanker sarnıcı.")),
    "su_barrel_water": (80000, 1.0, 0.75,
                        ("Fire pumper water tank (80 B)", "İtfaiye su tankı (80 kova)"),
                        ("Pressurized water tank for the PMZ-2 centrifugal fire pump.",
                         "PMZ-2 santrifüj yangın pompası için basınçlı su tankı.")),
}


def load_defs():
    defs = []
    for f in sorted((ROOT / "vehicles/defs_su").glob("su_*.py")):
        spec = importlib.util.spec_from_file_location(f.stem, f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        if (A / f"objmodels/{m.VEHICLE['kind']}/{m.VEHICLE['id']}.obj").exists():
            defs.append(m)
        else:
            print("skipped (no exported model yet):", f.stem)
    return defs


def write(path, data, indent=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=indent, ensure_ascii=False) + "\n", encoding="utf-8")


def kit(system):
    return [f"{HNA}:{system}:0:1"]


def obj(kind, name):
    return [str(A / f"objmodels/{kind}/{name}.obj"), str(A / f"textures/{kind}/{name}.png")]


def render_icon(out, models):
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/obj_icon.py"), str(out)] + models, check=True,
                   capture_output=True)


def pixel_icon(src, out_dir):
    pathlib.Path(out_dir).mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/pixelart.py"), str(out_dir), str(src)], check=True,
                   capture_output=True)


def item_model(system, kind):
    write(BASE / "assets/mts/models/item" / f"{PACK}.{system}.json",
          {"parent": "mts:item/basic", "textures": {"layer0": f"{PACK}:item/{kind}/{system}"}})


def link_engines(j):
    mot = j.get("motorized", {})
    parts = j.get("parts", [])
    for p in parts:
        if "engine_car" not in p["types"] or "linkedParts" in p:
            continue
        idx = []
        for i, w in enumerate(parts, start=1):
            if "ground_wheel" not in w["types"]:
                continue
            z = w["pos"][2]
            if (mot.get("isRearWheelDrive") and z <= 0.05) or (mot.get("isFrontWheelDrive") and z >= -0.05):
                idx.append(i)
        if not idx:
            raise SystemExit(f"{j['definitions'][0]['name']}: engine has no driven wheels")
        p["linkedParts"] = idx


def main():
    defs = load_defs()
    en, tr = {}, {}
    hna_en, hna_tr, content = {}, {}, []

    write(BASE / "pack.mcmeta", {"pack": {"description": "Historical Nations Arsenal - Soviet Ground Vehicles", "pack_format": 15}})
    write(A / "packdefinition.json", {
        "packID": PACK,
        "packName": "Historical Nations Arsenal - Soviet Vehicles",
        "packItem": "su_zis_5",
        "fileStructure": 0,
    })
    (BASE / "META-INF").mkdir(parents=True, exist_ok=True)
    (BASE / "META-INF/mods.toml").write_text(f'''modLoader="javafml"
loaderVersion="[47,)"
license="GPL-3.0"

[[mods]]
modId="{PACK}"
version="${{version}}"
displayName="Historical Nations Arsenal - Soviet Vehicles"
description=\'\'\'Immersive Vehicles (MTS) content pack: historical Soviet Union and Lend-Lease ground vehicles, 1936-1950, modelled at 1:1 scale.
Requires Immersive Vehicles 1.20.1 and Historical Nations Arsenal (assembly kits). Models were built in Blockbench through Blockbench MCP.\'\'\'

[[dependencies.{PACK}]]
    modId="mts"
    mandatory=true
    versionRange="[23.0.0,)"
    ordering="AFTER"
    side="BOTH"

[[dependencies.{PACK}]]
    modId="{HNA}"
    mandatory=true
    versionRange="[0.12.0,)"
    ordering="NONE"
    side="BOTH"
''', encoding="utf-8")

    def names(system, nm, ds):
        key = f"{PACK}.{system}"
        en[key + ".name"], tr[key + ".name"] = nm
        en[key + ".description"], tr[key + ".description"] = ds

    engines, wheels_ = {}, {}
    for m in defs:
        engines.update(getattr(m, "ENGINES", {}))
        wheels_.update(getattr(m, "WHEELS", {}))

    for system, e in sorted(engines.items()):
        write(A / f"jsondefs/parts/{system}.json", {
            "general": {"name": e["name"][0], "description": e["desc"][0], "type": "engine_car", "stackSize": 1,
                        "hideOnCreativeTab": e.get("hidden", False), "materialLists": [e["materials"]]},
            "engine": e["engine"],
            "rendering": {"modelType": "none"},
        })
        names(system, e["name"], e["desc"])
        item_model(system, "parts")
        icon_src = ROOT / e["icon"]
        pixel_icon(icon_src, A / "textures/item/parts")
        rendered_png = A / f"textures/item/parts/{icon_src.stem}.png"
        target_png = A / f"textures/item/parts/{system}.png"
        if rendered_png != target_png and rendered_png.exists():
            shutil.copyfile(rendered_png, target_png)

    for system, w in sorted(wheels_.items()):
        if w.get("invisible"):
            write(A / f"jsondefs/parts/{system}.json", {
                "general": {"name": w["name"][0], "description": w["desc"][0], "stackSize": 8,
                            "hideOnCreativeTab": True, "materialLists": [w["materials"]]},
                "generic": {"type": "ground_wheel"},
                "ground": w["ground"],
                "rendering": {"modelType": "none"},
            })
            names(system, w["name"], w["desc"])
            item_model(system, "parts")
            pixel_icon(ROOT / "art/icons/vehicles/su_storage_utility.txt", A / "textures/item/parts")
            shutil.copyfile(A / "textures/item/parts/su_storage_utility.png", A / f"textures/item/parts/{system}.png")
        else:
            write(A / f"jsondefs/parts/{system}.json", {
                "general": {"name": w["name"][0], "description": w["desc"][0], "stackSize": 4,
                            "materialLists": [w["materials"]]},
                "generic": {"type": "ground_wheel", "movementAnimations": [
                    {"animationType": "rotation", "centerPoint": [0, 0, 0], "axis": [1, 0, 0], "variable": "ground_rotation"}]},
                "ground": w["ground"],
            })
            names(system, w["name"], w["desc"])
            item_model(system, "parts")
            render_icon(A / f"textures/item/parts/{system}.png", obj("parts", system))

    for system, s in SEATS.items():
        jd = {
            "general": {"name": s["name"][0], "description": s["desc"][0], "type": "seat", "hideOnCreativeTab": True,
                        "materialLists": [["minecraft:oak_planks:0:1"]]},
            "rendering": {"modelType": "none"},
        }
        if "size" in s:
            jd["generic"] = {"type": "seat", "width": s["size"][0], "height": s["size"][1]}
        write(A / f"jsondefs/parts/{system}.json", jd)
        names(system, s["name"], s["desc"])
        item_model(system, "parts")
        pixel_icon(ROOT / f"art/icons/vehicles/{system}.txt", A / "textures/item/parts")

    for system, (rows, w, h, nm, ds) in CRATES.items():
        write(A / f"jsondefs/parts/{system}.json", {
            "general": {"name": nm[0], "description": ds[0], "hideOnCreativeTab": True,
                        "materialLists": [["minecraft:chest:0:1"]]},
            "generic": {"type": "interactable_crate", "width": w, "height": h},
            "interactable": {"interactionType": "crate", "inventoryUnits": rows},
            "rendering": {"modelType": "none"},
        })
        names(system, nm, ds)
        item_model(system, "parts")
        pixel_icon(ROOT / f"art/icons/vehicles/{system}.txt", A / "textures/item/parts")

    for system, (cap_mb, w, h, nm, ds) in BARRELS.items():
        write(A / f"jsondefs/parts/{system}.json", {
            "general": {"name": nm[0], "description": ds[0], "hideOnCreativeTab": True,
                        "materialLists": [["create:fluid_tank:0:2"]]},
            "generic": {"type": "interactable_barrel", "width": w, "height": h},
            "interactable": {"interactionType": "barrel", "inventoryUnits": cap_mb / 10000.0},
            "rendering": {"modelType": "none"},
        })
        names(system, nm, ds)
        item_model(system, "parts")
        pixel_icon(ROOT / f"art/icons/vehicles/{system}.txt", A / "textures/item/parts")

    for m in defs:
        v = m.VEHICLE
        system, kind = v["id"], v["kind"]
        j = {
            "definitions": [{"subName": "", "name": v["name"][0], "extraMaterialLists": [[]]}],
            "general": {"description": v["desc"][0], "materialLists": [kit(system)], "stackSize": 1,
                        "health": v.get("health", 80)},
        }
        for var in v.get("variants", []):
            sub = var["sub"]
            if not (A / f"objmodels/{kind}/{system}{sub}.obj").exists():
                print("skipped variant without a model:", system + sub)
                continue
            j["definitions"].append({"subName": sub, "name": var["name"][0], "modelName": system + sub,
                                     "extraMaterialLists": [var.get("extra", [])]})
            names(system + sub, var["name"], var.get("desc", v["desc"]))
            item_model(system + sub, kind)
            vm = obj(kind, system + sub)
            for p in v["mts"].get("parts", []):
                if "ground_wheel" in p["types"]:
                    wn = p["defaultPart"].split(":")[1]
                    if not wheels_.get(wn, {}).get("invisible"):
                        vm += obj("parts", wn) + [str(p["pos"][0]), str(p["pos"][1]), str(p["pos"][2]),
                                                  "1" if p.get("isMirrored") else "0"]
            render_icon(A / f"textures/item/{kind}/{system}{sub}.png", vm)

        finalize(v)
        j.update({k: val for k, val in v["mts"].items()})
        if not j.get("motorized", {}).get("isTrailer"):
            link_engines(j)
        write(A / f"jsondefs/{kind}/{system}.json", j)
        names(system, v["name"], v["desc"])
        item_model(system, kind)
        models = obj(kind, system)
        for p in v["mts"].get("parts", []):
            if "ground_wheel" in p["types"]:
                wname = p["defaultPart"].split(":")[1]
                if not wheels_.get(wname, {}).get("invisible"):
                    models += obj("parts", wname) + [str(p["pos"][0]), str(p["pos"][1]), str(p["pos"][2]),
                                                     "1" if p.get("isMirrored") else "0"]
        icon = A / f"textures/item/{kind}/{system}.png"
        render_icon(icon, models)

        (HA / "textures/item").mkdir(parents=True, exist_ok=True)
        (HA / f"textures/item/{system}.png").write_bytes(icon.read_bytes())
        write(HA / f"models/item/{system}.json",
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{HNA}:item/{system}"}}, indent=2)

        L, W, H = v["size"]
        gp = {
            "mts_item": f"{PACK}.{system}",
            "sector": v["sector"],
            "subtab": v.get("subtab", "military" if v["sector"] == "MILITARY" else "civilian"),
            "length_m": L,
            "width_m": W,
            "height_m": H,
            "seats": v["seats"],
        }
        if v.get("role"):
            gp["role"] = v["role"]
        if v.get("imported"):
            gp["imported"] = True
            gp["origin_country"] = v["origin_country"]

        content.append({
            "id": system,
            "category": "ground_vehicle",
            "behavior": "mts_vehicle",
            "historical_name": v["historical_name"],
            "availability": {"introduced": v["introduced"], "periods": v["periods"], "note": v["note"]},
            "gameplay": gp,
            "references": v["refs"],
            "model": {
                "model": f"models/item/{system}.json",
                "texture": f"textures/item/{system}.png",
                "blockbench": f"art/blockbench/vehicles/{system}.bbmodel",
            },
            "integrations": ["mts", "hnc_calendar"],
            "country": "soviet_union",
        })
        hna_en[f"item.{HNA}.{system}"] = f"{v['name'][0]} - assembly kit"
        hna_tr[f"item.{HNA}.{system}"] = f"{v['name'][1]} - montaj kiti"
        hna_en[f"item.{HNA}.{system}.desc"] = v["desc"][0]
        hna_tr[f"item.{HNA}.{system}.desc"] = v["desc"][1]

    write(A / "language/en_us.json", {"entries": en})
    write(A / "language/tr_tr.json", {"entries": tr})
    write(RES / "hna/content/soviet_union/vehicles.json", {"items": content}, indent=1)
    for lang, keys in (("en_us", hna_en), ("tr_tr", hna_tr)):
        p = HA / f"lang/{lang}.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d.update(keys)
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    led = RES / "hna/id_ledger.json"
    ledger = json.loads(led.read_text(encoding="utf-8"))
    for c in content:
        if c["id"] not in ledger["ids"]:
            ledger["ids"].append(c["id"])
    led.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    import ride
    ride.apply(PACK)
    print(f"pack {PACK} {VERSION}: {len(defs)} vehicles, {len(engines)} engines, {len(wheels_)} wheels, "
          f"{len(en)} pack language keys, {len(hna_en)} kit language keys")


if __name__ == "__main__":
    main()
