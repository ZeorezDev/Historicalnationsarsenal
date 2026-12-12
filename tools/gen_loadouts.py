"""Generates hna/content/germany/loadouts.json and its EN/TR language keys.

Loadouts are combinations of existing catalog items, so their references are the museum records of their main garment
and weapon (copied from those definitions). Only 1936-1945 military periods: Germany had no armed forces 1945-1950.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "src/main/resources/hna/content/germany"
LANG = ROOT / "src/main/resources/assets/historical_nations_arsenal/lang"

defs = {}
for f in CONTENT.glob("*.json"):
    if f.name == "loadouts.json": continue
    for it in json.load(open(f, encoding="utf-8"))["items"]:
        defs[it["id"]] = it

PW = ["prewar", "wartime"]; W = ["wartime"]
L = [
 # id, introduced, periods, role, slots, supplies, historical name, EN name, TR name, EN desc, TR desc
 ("de_rifleman_1936", "1936", PW, "rifleman",
  dict(head="de_m35_steel_helmet", chest="de_m36_field_tunic", legs="de_m36_field_trousers", feet="de_marching_boots", mainhand="de_kar98k"),
  [("de_rifle_ammo", 40), ("de_cartridge_pouches", 1), ("de_bread_bag", 1), ("de_canteen", 1), ("de_field_spade", 1)],
  "Schütze (Heer), 1936", "Army Rifleman (1936)", "Kara Ordusu Tüfekçisi (1936)",
  "Prewar infantry field dress with the service rifle and standard field equipment.",
  "Standart saha teçhizatı ve hizmet tüfeğiyle savaş öncesi piyade sahra kıyafeti."),
 ("de_machine_gunner_1936", "1936", PW, "machine_gunner",
  dict(head="de_m35_steel_helmet", chest="de_m36_field_tunic", legs="de_m36_field_trousers", feet="de_marching_boots", mainhand="de_mg34", offhand=None),
  [("de_rifle_ammo", 150), ("de_luger_p08", 1), ("de_pistol_ammo", 16), ("de_weapon_toolkit", 1), ("de_canteen", 1)],
  "MG-Schütze (MG 34)", "Machine Gunner, MG 34 (1936)", "Makineli Tüfekçi, MG 34 (1936)",
  "Squad machine gunner with a sidearm and a cleaning kit for the weapon.",
  "Yan silahı ve silah temizlik takımıyla manga makineli tüfekçisi."),
 ("de_officer_1937", "1937-11", PW, "officer",
  dict(head="de_officer_visor_cap", chest="de_officer_field_tunic", legs="de_officer_breeches", feet="de_riding_boots", mainhand="de_luger_p08"),
  [("de_pistol_ammo", 24), ("de_binoculars", 1), ("de_pistol_holster", 1), ("de_field_telephone", 1)],
  "Offizier (Feldanzug)", "Army Officer (1937)", "Kara Ordusu Subayı (1937)",
  "Officer's field dress with sidearm, binoculars and a field telephone. Wearing it grants no rank or command.",
  "Yan silah, dürbün ve sahra telefonuyla subay sahra kıyafeti. Giymek rütbe ya da komuta yetkisi vermez."),
 ("de_medic_1936", "1936", PW, "medic",
  dict(head="de_m35_steel_helmet", chest="de_medic_tunic", legs="de_m36_field_trousers", feet="de_marching_boots"),
  [("de_medical_bag", 3), ("de_canteen", 2), ("de_bread_bag", 1)],
  "Sanitäter", "Army Medic (1936)", "Kara Ordusu Sıhhiyecisi (1936)",
  "Unarmed medical orderly; treats badly wounded comrades of the same owner with medical pouches.",
  "Silahsız sıhhiye eri; aynı sahibin ağır yaralı askerlerini sıhhiye çantalarıyla tedavi eder."),
 ("de_panzer_crew_1936", "1936", PW, "crew",
  dict(head="de_m34_side_cap", chest="de_panzer_wrap_jacket", legs="de_panzer_trousers", feet="de_marching_boots", mainhand="de_luger_p08"),
  [("de_pistol_ammo", 24), ("de_weapon_toolkit", 1), ("de_pistol_holster", 1)],
  "Panzerbesatzung", "Armoured Vehicle Crewman (1936)", "Zırhlı Araç Mürettebatı (1936)",
  "Black armoured crew uniform with a sidearm, for crews outside their vehicle.",
  "Araç dışındaki mürettebat için yan silahlı siyah zırhlı birlik üniforması."),
 ("de_luftwaffe_ground_1936", "1936", PW, "rifleman",
  dict(head="de_m35_steel_helmet", chest="de_lw_service_tunic", legs="de_lw_trousers", feet="de_marching_boots", mainhand="de_kar98k"),
  [("de_rifle_ammo", 30), ("de_cartridge_pouches", 1), ("de_canteen", 1)],
  "Luftwaffe-Bodenpersonal", "Air Force Ground Personnel (1936)", "Hava Kuvvetleri Yer Personeli (1936)",
  "Blue-grey air force service dress with the service rifle, for airfield guard duty.",
  "Havaalanı nöbeti için hizmet tüfekli mavi-gri hava kuvvetleri hizmet kıyafeti."),
 ("de_sailor_1936", "1936", PW, "rifleman",
  dict(head="de_km_sailor_cap", chest="de_km_sailor_jumper", legs="de_km_sailor_trousers", mainhand="de_kar98k"),
  [("de_rifle_ammo", 30), ("de_canteen", 1)],
  "Matrose (Landdienst)", "Navy Sailor, Shore Duty (1936)", "Donanma Eri, Kara Görevi (1936)",
  "Naval blue jumper and cap with the service rifle for shore guard duty.",
  "Kara nöbeti için hizmet tüfekli lacivert denizci bluzu ve kepi."),
 ("de_squad_leader_1940", "1940", W, "squad_leader",
  dict(head="de_m40_steel_helmet", chest="de_m36_field_tunic", legs="de_m36_field_trousers", feet="de_marching_boots", mainhand="de_mp40"),
  [("de_pistol_ammo", 96), ("de_binoculars", 1), ("de_bread_bag", 1), ("de_canteen", 1)],
  "Gruppenführer", "Squad Leader (1940)", "Manga Komutanı (1940)",
  "Squad leader with a submachine gun and binoculars. Wearing it grants no rank or command.",
  "Hafif makineli tüfek ve dürbünlü manga komutanı. Giymek rütbe ya da komuta yetkisi vermez."),
 ("de_mountain_rifleman_1940", "1940", W, "rifleman",
  dict(head="de_mountain_cap", chest="de_m36_field_tunic", legs="de_m36_field_trousers", feet="de_mountain_boots", mainhand="de_kar98k"),
  [("de_rifle_ammo", 40), ("de_tornister", 1), ("de_canteen", 1)],
  "Gebirgsjäger", "Mountain Rifleman (1940)", "Dağ Piyadesi (1940)",
  "Mountain infantry with the peaked mountain cap, nailed mountain boots and a pack.",
  "Siperlikli dağ kepi, çivili dağ botları ve sırt çantasıyla dağ piyadesi."),
 ("de_afrika_rifleman_1941", "1941", W, "rifleman",
  dict(head="de_dak_field_cap", chest="de_dak_tropical_tunic", legs="de_dak_trousers", feet="de_marching_boots", mainhand="de_kar98k"),
  [("de_rifle_ammo", 40), ("de_canteen", 2)],
  "Schütze (Tropenanzug)", "Tropical Rifleman (1941)", "Tropik Tüfekçi (1941)",
  "Olive tropical field dress for North Africa, with an extra canteen.",
  "Kuzey Afrika için zeytin rengi tropik sahra kıyafeti, fazladan bir mataraya birlikte."),
 ("de_machine_gunner_1942", "1942", W, "machine_gunner",
  dict(head="de_m42_steel_helmet", chest="de_m36_field_tunic", legs="de_m36_field_trousers", feet="de_marching_boots", mainhand="de_mg42"),
  [("de_rifle_ammo", 200), ("de_weapon_toolkit", 1), ("de_canteen", 1)],
  "MG-Schütze (MG 42)", "Machine Gunner, MG 42 (1942)", "Makineli Tüfekçi, MG 42 (1942)",
  "Squad machine gunner with the later general-purpose machine gun.",
  "Sonraki dönem genel amaçlı makineli tüfekle manga makineli tüfekçisi."),
 ("de_winter_rifleman_1942", "1942", W, "rifleman",
  dict(head="de_winter_hood", chest="de_winter_parka", legs="de_winter_trousers", feet="de_marching_boots", mainhand="de_kar98k"),
  [("de_rifle_ammo", 40), ("de_canteen", 1), ("de_bread_bag", 1)],
  "Schütze (Winteranzug)", "Winter Rifleman (1942)", "Kış Tüfekçisi (1942)",
  "Padded reversible winter suit and hood over field dress.",
  "Sahra kıyafeti üzerine dolgulu, iki yüzlü kış takımı ve başlık."),
 ("de_rifleman_1943", "1943", W, "rifleman",
  dict(head="de_m42_steel_helmet", chest="de_m43_field_tunic", legs="de_m36_field_trousers", feet="de_ankle_boots_gaiters", mainhand="de_gewehr43"),
  [("de_rifle_ammo", 50), ("de_cartridge_pouches", 1), ("de_canteen", 1)],
  "Schütze (Selbstladegewehr)", "Rifleman, Self-Loading Rifle (1943)", "Tüfekçi, Yarı Otomatik Tüfek (1943)",
  "Mid-war simplified field dress, ankle boots with gaiters and the self-loading rifle.",
  "Savaş ortası sadeleştirilmiş sahra kıyafeti, tozluklu bilek botları ve yarı otomatik tüfek."),
 ("de_anti_tank_1943", "1943", W, "anti_tank",
  dict(head="de_m42_steel_helmet", chest="de_m43_field_tunic", legs="de_m36_field_trousers", feet="de_ankle_boots_gaiters", mainhand="de_panzerfaust"),
  [("de_kar98k", 1), ("de_rifle_ammo", 30), ("de_canteen", 1)],
  "Panzernahbekämpfung", "Anti-Tank Infantryman (1943)", "Tanksavar Piyadesi (1943)",
  "Fires the single-shot launcher first, then switches to the rifle carried in the pack.",
  "Önce tek atımlık roketatarı ateşler, sonra çantadaki tüfeğe geçer."),
 ("de_assault_rifleman_1944", "1944", W, "assault",
  dict(head="de_m42_steel_helmet", chest="de_m44_field_tunic", legs="de_m36_field_trousers", feet="de_ankle_boots_gaiters", mainhand="de_stg44"),
  [("de_short_rifle_ammo", 90), ("de_stick_grenade", 2), ("de_canteen", 1)],
  "Sturmgewehrschütze", "Assault Rifleman (1944)", "Taarruz Tüfekçisi (1944)",
  "Late-war field blouse with the intermediate-cartridge rifle. Grenades are carried, not thrown, by soldiers.",
  "Ara fişekli tüfekle geç dönem sahra bluzu. El bombaları askerlerce taşınır, atılmaz."),
]
ROLES = {"rifleman": ("Rifleman", "Tüfekçi"), "machine_gunner": ("Machine gunner", "Makineli tüfekçi"),
         "officer": ("Officer", "Subay"), "medic": ("Medic", "Sıhhiyeci"), "crew": ("Vehicle crew", "Araç mürettebatı"),
         "squad_leader": ("Squad leader", "Manga komutanı"), "anti_tank": ("Anti-tank", "Tanksavar"), "assault": ("Assault", "Taarruz")}

items, en, tr = [], {}, {}
for (lid, intro, periods, role, slots, supplies, hname, ename, tname, edesc, tdesc) in L:
    slots = {k: v for k, v in slots.items() if v}
    for v in list(slots.values()) + [s for s, _ in supplies]:
        if v not in defs: sys.exit(f"{lid}: unknown item {v}")
    refs = []
    for key in ("chest", "mainhand"):
        if key in slots:
            r = dict(defs[slots[key]]["references"][0])
            r["note"] = ("Component (" + defs[slots[key]]["historical_name"] + "). " + r.get("note", "")).strip()
            refs.append(r)
    g = {"role": role, **slots}
    if supplies: g["supplies"] = [{"id": s, "count": c} for s, c in supplies]
    items.append({"id": lid, "category": "military_loadout", "behavior": "loadout", "historical_name": hname,
                  "availability": {"introduced": intro, "periods": periods,
                                   "note": "Combination of catalog items; dated by its latest item."},
                  "gameplay": g, "references": refs, "integrations": ["recruits", "hnc_calendar"], "country": "germany"})
    en[f"hna.loadout.{lid}"] = ename; tr[f"hna.loadout.{lid}"] = tname
    en[f"hna.loadout.{lid}.desc"] = edesc; tr[f"hna.loadout.{lid}.desc"] = tdesc
for k, (e, t) in ROLES.items():
    en[f"hna.loadout.role.{k}"] = e; tr[f"hna.loadout.role.{k}"] = t

json.dump({"items": items}, open(CONTENT / "loadouts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for lang, add in (("en_us", en), ("tr_tr", tr)):
    p = LANG / f"{lang}.json"
    d = json.load(open(p, encoding="utf-8")); d.update(add)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(len(items), "loadouts")
