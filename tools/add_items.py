"""Adds or updates item-backed definitions from a spec file.
Spec: {"file": "uniforms.json", "items": [{ <definition fields>, "en": [name, desc], "tr": [name, desc] }]}
Writes hna/content/germany/<file>, item model JSON, en_us/tr_tr keys and the stable-ID ledger."""
import json, sys, collections, pathlib
R = pathlib.Path("src/main/resources"); NS = "historical_nations_arsenal"
spec = json.load(open(sys.argv[1], encoding="utf-8"))
target = R / "hna/content/germany" / spec["file"]
data = json.load(open(target, encoding="utf-8")) if target.exists() else {"items": []}
by_id = {i["id"]: i for i in data["items"]}
langs = {c: json.load(open(R / f"assets/{NS}/lang/{c}.json", encoding="utf-8"), object_pairs_hook=collections.OrderedDict) for c in ("en_us", "tr_tr")}
ledger_p = R / "hna/id_ledger.json"; ledger = json.load(open(ledger_p, encoding="utf-8"))
for it in spec["items"]:
    en, tr = it.pop("en"), it.pop("tr")
    iid = it["id"]
    it.setdefault("country", "germany"); it.setdefault("behavior", "clothing")
    it.setdefault("model", {"model": f"geo/armor/{iid}.geo.json", "texture": f"textures/models/armor/{iid}.png",
                            "blockbench": f"art/blockbench/clothing/{iid}.bbmodel"})
    it.setdefault("integrations", ["recruits", "workers"])
    if iid in by_id: data["items"][data["items"].index(by_id[iid])] = it
    else: data["items"].append(it)
    by_id[iid] = it
    for code, (n, d) in (("en_us", en), ("tr_tr", tr)):
        langs[code][f"item.{NS}.{iid}"] = n; langs[code][f"item.{NS}.{iid}.desc"] = d
    if iid not in ledger["ids"]: ledger["ids"].append(iid)
    mp = R / f"assets/{NS}/models/item/{iid}.json"
    if mp.exists() and 'builtin/entity' in mp.read_text(encoding="utf-8"): continue
    mp.write_text(
        json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{iid}"}}) + "\n", encoding="utf-8")
json.dump(data, open(target, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
for code, d in langs.items(): json.dump(d, open(R / f"assets/{NS}/lang/{code}.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
json.dump(ledger, open(ledger_p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("updated", target, "->", len(data["items"]), "items; ledger", len(ledger["ids"]))
