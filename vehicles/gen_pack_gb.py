"""Generates the British and Commonwealth ground vehicle pack (hna_gb) for Immersive Vehicles 1.20.1, plus the matching
assembly kits, item models, icons, localization and ledger entries of the main mod.

Usage: python vehicles/gen_pack_gb.py [--no-icons] [vehicle ids whose icons must be redrawn]
"""
import concurrent.futures as cf, json, os, pathlib, sys
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "vehicles/defs_gb"))
sys.path.insert(0, str(ROOT / "vehicles"))
import data_gb, engines_gb, fleet_gb, parts_gb, ride                                  # noqa: E402

PACK = "hna_gb"
BASE = ROOT / "vehicles" / PACK
A = BASE / "assets" / PACK
RES = ROOT / "src/main/resources"
HNA = "historical_nations_arsenal"
HA = RES / "assets" / HNA
PERIODS = [("prewar", 1936, 1939), ("wartime", 1939, 1945), ("early_postwar", 1945, 1947), ("postwar", 1948, 1950)]
SUBTAB = {"farm": "industrial"}
# what the vehicle does in play, shown in the item description
HINT = {
    "ambulance": ("Treats wounded riders with supplies from its medical locker.", "Sıhhiye dolabındaki malzemeyle yaralı yolcuları tedavi eder."),
    "fuel": ("Refuels vehicles standing within a few metres while parked.", "Park halindeyken birkaç metre içindeki araçlara yakıt verir."),
    "fire": ("Fill the tank with water and switch on 'pump' to fight fires nearby.", "Tankı suyla doldurun, yakındaki yangınlar için 'pump' anahtarını açın."),
    "recovery": ("Back up to a vehicle's front and use 'Recovery tow' to haul it away.", "Aracın önüne geri yanaşın ve çekmek için 'Recovery tow' bağlantısını kullanın."),
    "workshop": ("Uses up iron from its locker to repair damaged vehicles nearby.", "Dolabındaki demiri harcayarak yakındaki hasarlı araçları onarır."),
    "tipper": ("Use the 'tip' switch to raise the body and unload.", "Kasayı kaldırıp boşaltmak için 'tip' anahtarını kullanın."),
    "dumper": ("Use the 'tip' switch to empty the skip.", "Kovayı boşaltmak için 'tip' anahtarını kullanın."),
    "tractor": ("Takes a plough, seed drill or mower. Lower it with 'implement_down' and drive.", "Pulluk, mibzer veya biçme makinesi takılır. 'implement_down' ile indirip sürün."),
    "roller": ("Switch on 'roll' to compact dirt and gravel into a path while driving.", "Sürerken toprağı ve çakılı yola dönüştürmek için 'roll' anahtarını açın."),
    "forklift": ("'lift' and 'lift_high' raise the pallet in two stages.", "'lift' ve 'lift_high' paleti iki kademede kaldırır."),
    "plant": ("'Load vehicle' takes a vehicle standing behind it on board.", "'Load vehicle' arkasında duran aracı üzerine alır."),
    "bus": ("Carries passengers and can be driven on a timetable by an NPC crew.", "Yolcu taşır, NPC mürettebatla tarifeli sefer yapabilir."),
    "towing": ("Built to pull trailers and guns.", "Römork ve top çekmek için yapılmıştır."),
    "farm": ("Tow it with a tractor or lorry.", "Traktör veya kamyonla çekilir."),
    "water": ("Holds water for camps, fields and fire parties.", "Kamp, tarla ve yangın ekipleri için su taşır."),
}
HINT["crawler"] = HINT["tractor"]


def write(path, data, indent=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=indent, ensure_ascii=False) + "\n"
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def item_model(system, kind):
    write(BASE / "assets/mts/models/item" / f"{PACK}.{system}.json", {"parent": "mts:item/basic", "textures": {"layer0": f"{PACK}:item/{kind}/{system}"}})


def draw_icon(job):
    out, models = job
    sys.path.insert(0, str(ROOT / "tools"))
    import subprocess
    r = subprocess.run([sys.executable, "-I", str(ROOT / "tools/obj_icon.py"), str(out)] + models, capture_output=True, text=True)
    return out if r.returncode == 0 else f"FAILED {out}: {r.stderr[-300:]}"


def part_icon(path, kind, tint):
    """Small pixel icons drawn from shapes: engines by layout, holds, tanks and seats."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)
    dark, metal, brass = "#1b1d1e", "#8d9396", "#b48a40"
    lit = "#%02x%02x%02x" % tuple(min(255, int(int(tint[i:i + 2], 16) * 1.35) + 12) for i in (1, 3, 5))

    def box(x0, y0, x1, y1, c):
        d.rectangle((x0, y0, x1, y1), fill=c, outline=dark)
    if kind in ("four", "six", "diesel", "v", "tractor"):
        n = {"four": 4, "six": 6, "diesel": 6, "v": 4, "tractor": 4}[kind]
        x0, x1 = 6, 26
        box(x0, 14, x1, 23, tint)
        d.line((x0 + 1, 15, x1 - 1, 15), fill=lit)
        box(x0 + 1, 24, x1 - 2, 27, "#3a3e40")
        box(x0 + 1, 9, x1 - 1, 13, metal if kind != "diesel" else "#5c6468")
        step = (x1 - x0 - 2) / n
        for i in range(n):
            x = int(x0 + 2 + i * step)
            d.rectangle((x, 6, x + 1, 8), fill="#d8d4c4" if kind != "diesel" else brass)
            d.line((x, 17, x, 21), fill=dark)
        if kind == "v":
            d.polygon([(6, 13), (2, 6), (8, 4), (13, 13)], fill=lit, outline=dark)
            d.polygon([(26, 13), (30, 6), (24, 4), (19, 13)], fill=tint, outline=dark)
        d.ellipse((1, 14, 8, 24), fill="#54595c", outline=dark)
        d.point((4, 19), fill="#cfd4d6")
        if kind == "tractor":
            box(20, 3, 23, 9, "#5e4232")
        if kind == "diesel":
            box(10, 17, 18, 21, brass)
        d.line((27, 17, 30, 17), fill=metal, width=2)
    elif kind == "bike":
        box(9, 18, 23, 27, tint)
        d.ellipse((11, 19, 19, 27), fill=metal, outline=dark)
        for y in range(6, 18, 2):
            d.line((11 - (y % 4 == 0), y, 20 + (y % 4 == 0), y), fill=metal)
            d.line((12, y + 1, 19, y + 1), fill=dark)
        box(12, 3, 19, 6, lit)
        d.line((20, 8, 26, 8, 26, 14), fill="#a9adaf", width=2)
    elif kind == "barrel":
        d.rounded_rectangle((3, 9, 28, 24), 6, fill=tint, outline=dark)
        d.line((6, 12, 25, 12), fill=lit, width=2)
        for x in (10, 21):
            d.line((x, 9, x, 24), fill=dark)
        box(13, 5, 18, 9, metal)
        d.rectangle((7, 25, 9, 28), fill=dark)
        d.rectangle((22, 25, 24, 28), fill=dark)
    elif kind == "seat":
        box(8, 4, 23, 18, tint)
        for x in (12, 16, 20):
            d.line((x, 6, x, 16), fill=lit)
        box(6, 18, 25, 24, tint)
        d.line((7, 19, 24, 19), fill=lit)
        for x in (8, 22):
            d.rectangle((x, 25, x + 1, 28), fill=dark)
    else:
        box(3, 9, 28, 25, tint)
        d.line((4, 10, 27, 10), fill=lit)
        for y in (14, 19):
            d.line((4, y, 27, y), fill=dark)
        for x in (4, 26):
            d.rectangle((x, 9, x + 1, 25), fill=metal)
        if kind == "medical":
            d.rectangle((14, 12, 17, 23), fill="#b0241c")
            d.rectangle((10, 16, 21, 19), fill="#b0241c")
        if kind == "tool":
            box(11, 5, 20, 9, metal)
        if kind == "cold":
            d.line((16, 11, 16, 23), fill="#5f9fc0")
            d.line((10, 17, 22, 17), fill="#5f9fc0")
            d.line((12, 13, 20, 21), fill="#5f9fc0")
            d.line((12, 21, 20, 13), fill="#5f9fc0")
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def reference(src, d):
    if src.startswith("wiki:"):
        t = src[5:]
        return {"title": t, "institution": "Wikipedia (en)", "url": "https://en.wikipedia.org/wiki/" + quote(t.replace(" ", "_"), safe="_()-.,"),
                "note": "Secondary source for type and service dates; figures rounded for play."}
    url, inst = src.split(" ", 1)
    return {"title": d["hist"], "institution": inst, "url": url, "note": "Secondary source; figures rounded for play."}


def main():
    icons = "--no-icons" not in sys.argv
    redraw = {a for a in sys.argv[1:] if not a.startswith("--")}
    data, engines, wheels = data_gb.load(), engines_gb.table(), parts_gb.wheels()
    en, tr, hna_en, hna_tr, content, jobs, stats = {}, {}, {}, {}, [], [], []

    write(BASE / "pack.mcmeta", {"pack": {"description": "Historical Nations Arsenal - British Ground Vehicles", "pack_format": 15}})
    write(A / "packdefinition.json", {"packID": PACK, "packName": "Historical Nations Arsenal - British & Commonwealth Vehicles", "packItem": "gb_bedford_mw", "fileStructure": 0})
    toml = f'''modLoader="javafml"
loaderVersion="[47,)"
license="GPL-3.0"

[[mods]]
modId="{PACK}"
version="${{version}}"
displayName="Historical Nations Arsenal - British & Commonwealth Vehicles"
description=\'\'\'Immersive Vehicles (MTS) content pack: British, Commonwealth and Lend-Lease ground vehicles, 1936-1950, at 1:1 scale.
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
    versionRange="[0.13.0,)"
    ordering="NONE"
    side="BOTH"
'''
    (BASE / "META-INF").mkdir(parents=True, exist_ok=True)
    (BASE / "META-INF/mods.toml").write_text(toml, encoding="utf-8")

    def names(system, nm, ds):
        en[f"{PACK}.{system}.name"], tr[f"{PACK}.{system}.name"] = nm
        en[f"{PACK}.{system}.description"], tr[f"{PACK}.{system}.description"] = ds

    def obj(kind, name):
        return [str(A / f"objmodels/{kind}/{name}.obj"), str(A / f"textures/{kind}/{name}.png")]

    def icon(out, models, force=False):
        srcs = [pathlib.Path(m) for m in models if m.endswith((".obj", ".png"))]
        if icons and (force or not out.exists() or out.stat().st_mtime < max(s.stat().st_mtime for s in srcs)):
            out.parent.mkdir(parents=True, exist_ok=True)
            jobs.append((out, models))

    tint = {"bike": "#6d7276", "tractor": "#3f5a78", "diesel": "#4c5a4a", "six": "#50604c", "four": "#5a6652", "v": "#3e566e"}
    P = A / "textures/item/parts"
    for system, e in sorted(engines.items()):
        f = e["family"]
        idle = e["engine"]["idleRPM"] / e["engine"]["maxRPM"]
        far = 80 if f in ("marshall", "crawler") else 64 if e["diesel"] else 44 if f in ("small4", "stroke2") else 54

        def snd(name, act, vol, pitch=None, loop=False, dist=far):
            s = {"name": f"{PACK}:{f}_{name}", "maxDistance": dist, "activeAnimations": act, "volumeAnimations": [vol]}
            if loop:
                s["looping"] = True
            if pitch:
                s["pitchAnimations"] = [pitch]
            return s
        t = lambda var, k, off, **kw: {"animationType": "translation", "variable": var, "axis": [0, round(k, 3), 0], "offset": round(off, 3), **kw}
        run = fleet_gb.vis("engine_running")
        write(A / f"jsondefs/parts/{system}.json", {
            "general": {"name": e["name"][0], "description": e["desc"][0], "type": "engine_car", "stackSize": 1, "materialLists": [e["materials"]]},
            "engine": e["engine"],
            "rendering": {"modelType": "none", "sounds": [
                snd("start", [fleet_gb.vis("engine_starter")], t("engine_starter", .9, 0), dist=40),
                snd("idle", [run], t("engine_rpm_percent", -1.35, .80 + 1.35 * idle, clampMin=0, clampMax=.8), t("engine_rpm_percent", .55 / idle, .45, clampMin=.6, clampMax=1.7), True, 32),
                snd("rev", [run], t("engine_rpm_percent", 1.25, -1.0 * idle, clampMin=0, clampMax=1), t("engine_rpm_percent", 1.3, .22, clampMin=.4, clampMax=1.6), True),
                snd("stop", [fleet_gb.vis("engine_running", 0, 0)], t("engine_rpm_percent", 0, .8), dist=36),
                {"name": f"{PACK}:gear" + ("_heavy" if e["hp"] > 58 and e["icon"] != "bike" else ""), "maxDistance": 16, "activeAnimations": [fleet_gb.vis("engine_clutch_upshift")],
                 "volumeAnimations": [t("engine_rpm_percent", 0, .6)]},
                {"name": f"{PACK}:gear" + ("_heavy" if e["hp"] > 58 and e["icon"] != "bike" else ""), "maxDistance": 16, "activeAnimations": [fleet_gb.vis("engine_clutch_downshift")],
                 "volumeAnimations": [t("engine_rpm_percent", 0, .6)]}]}})
        names(system, e["name"], e["desc"])
        item_model(system, "parts")
        part_icon(P / f"{system}.png", e["icon"], tint[e["icon"]])

    for system, w in sorted(wheels.items()):
        j = {"general": {"name": w["name"][0], "description": w["desc"][0], "stackSize": 4, "materialLists": [w["materials"]]},
             "generic": {"type": "ground_wheel"}, "ground": w["ground"]}
        if w.get("invisible"):
            j["general"]["hideOnCreativeTab"] = True
            j["rendering"] = {"modelType": "none"}
            part_icon(P / f"{system}.png", "tool", "#54595c")
        else:
            j["generic"]["movementAnimations"] = [{"animationType": "rotation", "centerPoint": [0, 0, 0], "axis": [1, 0, 0], "variable": "ground_rotation"}]
            icon(P / f"{system}.png", obj("parts", system))
        ride.tyre_haze(j)
        write(A / f"jsondefs/parts/{system}.json", j)
        names(system, w["name"], w["desc"])
        item_model(system, "parts")

    for system, ((w, h), nm, ds) in parts_gb.SEATS.items():
        write(A / f"jsondefs/parts/{system}.json", {
            "general": {"name": nm[0], "description": ds[0], "type": "seat", "hideOnCreativeTab": True, "materialLists": [["minecraft:oak_planks:0:1"]]},
            "generic": {"type": "seat", "width": w, "height": h}, "rendering": {"modelType": "none"}})
        names(system, nm, ds)
        item_model(system, "parts")
        part_icon(P / f"{system}.png", "seat", "#5a3626")
    for system, (rows, w, h, feeds, nm, ds) in parts_gb.CRATES.items():
        it = {"interactionType": "crate", "inventoryUnits": rows}
        if feeds:
            it["feedsVehicles"] = True
        write(A / f"jsondefs/parts/{system}.json", {
            "general": {"name": nm[0], "description": ds[0], "hideOnCreativeTab": True, "materialLists": [["minecraft:chest:0:1"]]},
            "generic": {"type": "interactable_crate", "width": w, "height": h}, "interactable": it, "rendering": {"modelType": "none"}})
        names(system, nm, ds)
        item_model(system, "parts")
        k = system.split("_")[-1]
        part_icon(P / f"{system}.png", {"medical": "medical", "workshop": "tool", "toolbox": "tool", "cold": "cold"}.get(k, "crate"),
                  {"medical": "#dcdad0", "cold": "#d6dde0", "workshop": "#54607a", "toolbox": "#7a2f28", "boot": "#4a4038", "luggage": "#7a5636"}.get(k, "#7d6a44"))
    for system, (cap, w, h, nm, ds) in parts_gb.BARRELS.items():
        write(A / f"jsondefs/parts/{system}.json", {
            "general": {"name": nm[0], "description": ds[0], "hideOnCreativeTab": True, "materialLists": [["create:fluid_tank:0:2"]]},
            "generic": {"type": "interactable_barrel", "width": w, "height": h},
            "interactable": {"interactionType": "barrel", "inventoryUnits": cap / 10000.0}, "rendering": {"modelType": "none"}})
        names(system, nm, ds)
        item_model(system, "parts")
        part_icon(P / f"{system}.png", "barrel", {"gb_barrel_water": "#3f6a86", "gb_barrel_jerrycan": "#5a6238"}.get(system, "#8c3a2c"))
    for system, (typ, xs, y, z, delay, nm, ds) in parts_gb.IMPLEMENTS.items():
        j = {"general": {"name": nm[0], "description": ds[0], "stackSize": 1, "health": 0, "materialLists": [["create:iron_sheet:0:8", "minecraft:iron_ingot:0:6"]]},
             "generic": {"type": "effector_gb_implement", "width": .6, "height": .6},
             "effector": {"type": typ, "operationDelay": delay},
             "collisionGroups": [{"collisionTypes": ["effector"], "collisions": [{"pos": [x, y, z], "width": .25, "height": .25} for x in xs]}],
             "rendering": {}}
        if typ == "harvester":
            j["rendering"]["animatedObjects"] = [{"objectName": "$knife", "animations": [
                {"animationType": "inhibitor", "variable": "implement_down", "clampMin": 0, "clampMax": 0},
                fleet_gb.anim("translation", "2_2_0_cycle", (.05, 0, 0))]}]
        write(A / f"jsondefs/parts/{system}.json", j)
        names(system, nm, ds)
        item_model(system, "parts")
        icon(P / f"{system}.png", obj("parts", system))

    for system, d in data.items():
        v = fleet_gb.make(system, d, engines, wheels)
        ride.raise_body(v["mts"])
        ride.crash(v["mts"])
        t_en, t_tr, note = d["text"]
        hint = HINT.get(d["role"])
        desc = (t_en + (" " + hint[0] if hint else ""), t_tr + (" " + hint[1] if hint else ""))
        j = {"definitions": [{"subName": "", "name": d["name"][0], "extraMaterialLists": [[]]}],
             "general": {"description": desc[0], "materialLists": [[f"{HNA}:{system}:0:1"]], "stackSize": 1, "health": v["health"]}, **v["mts"]}
        write(A / f"jsondefs/vehicles/{system}.json", j)
        names(system, d["name"], desc)
        item_model(system, "vehicles")
        models = obj("vehicles", system)
        for p in v["mts"]["parts"]:
            if p["types"] == ["ground_wheel"] and not p["defaultPart"].endswith("track_contact"):
                models += obj("parts", p["defaultPart"].split(":")[1]) + [str(q) for q in p["pos"]] + ["1" if p.get("isMirrored") else "0"]
        icon(A / f"textures/item/vehicles/{system}.png", models, system in redraw)
        write(HA / f"models/item/{system}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{HNA}:item/{system}"}}, indent=2)
        a, b = d["years"]
        periods = [n for n, p0, p1 in PERIODS if a <= p1 and b >= p0]
        L, W, H = v["size"]
        mil = "mil" in d["flags"]
        gp = {"mts_item": f"{PACK}.{system}", "sector": "MILITARY" if mil else "TRANSPORT", "subtab": SUBTAB.get(d["tab"], "military" if mil else "civilian"),
              "british_tab": "vehicles_" + d["tab"], "length_m": round(max(L, .5), 2), "width_m": round(W, 2), "height_m": round(H, 2), "seats": v["seats"], "role": d["role"]}
        if d["origin"]:
            gp["imported"], gp["origin_country"] = True, d["origin"]
        content.append({"id": system, "category": "ground_vehicle", "behavior": "mts_vehicle", "historical_name": d["hist"],
                        "availability": {"introduced": str(a), "periods": periods, "note": note}, "gameplay": gp, "references": [reference(d["src"], d)],
                        "model": {"model": f"models/item/{system}.json", "texture": f"textures/item/{system}.png", "blockbench": f"art/blockbench/vehicles/{system}.bbmodel"},
                        "integrations": ["mts", "hnc_calendar"], "country": d["country"]})
        hna_en[f"item.{HNA}.{system}"], hna_tr[f"item.{HNA}.{system}"] = f"{d['name'][0]} - assembly kit", f"{d['name'][1]} - montaj kiti"
        hna_en[f"item.{HNA}.{system}.desc"], hna_tr[f"item.{HNA}.{system}.desc"] = desc
        m = v["mts"]["motorized"]
        stats.append((system, v["cls"], d["kg"], m.get("axleRatio"), v["seats"], ",".join(v["switches"])))

    if jobs:
        with cf.ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as ex:
            for res in ex.map(draw_icon, jobs):
                if str(res).startswith("FAILED"):
                    raise SystemExit(res)
    for system in data:
        src = A / f"textures/item/vehicles/{system}.png"
        if src.exists():
            (HA / f"textures/item/{system}.png").write_bytes(src.read_bytes())
    write(A / "language/en_us.json", {"entries": en})
    write(A / "language/tr_tr.json", {"entries": tr})
    write(RES / "hna/content/united_kingdom/vehicles.json", {"items": content})
    for lang, keys in (("en_us", hna_en), ("tr_tr", hna_tr)):
        p = HA / f"lang/{lang}.json"
        doc = json.loads(p.read_text(encoding="utf-8"))
        doc.update(keys)
        p.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    led = RES / "hna/id_ledger.json"
    ledger = json.loads(led.read_text(encoding="utf-8"))
    ledger["ids"] += [c["id"] for c in content if c["id"] not in ledger["ids"]]
    led.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if "--stats" in sys.argv:
        for s in stats:
            print(*s)
    print(f"pack {PACK}: {len(data)} vehicles, {len(engines)} engines, {len(wheels)} wheels, {len(en)} pack keys, {len(hna_en)} kit keys, {len(jobs)} icons drawn")


if __name__ == "__main__":
    main()
