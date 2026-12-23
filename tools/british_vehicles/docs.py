"""Writes the 0.13.0 Phase II tables of CONTENT_CATALOG, MODEL_INVENTORY and HISTORICAL_REFERENCES from the pack data.

Each section sits between two marker comments, so the script can be run again after a change.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "vehicles/defs_gb"))
import data_gb
D = data_gb.load()
ITEMS = {i["id"]: i for i in json.loads((ROOT / "src/main/resources/hna/content/united_kingdom/vehicles.json").read_text(encoding="utf-8"))["items"]}
EN = json.loads((ROOT / "src/main/resources/assets/historical_nations_arsenal/lang/en_us.json").read_text(encoding="utf-8"))
PLAN = {m[2]: (m[0], m[1], m[3]) for m in re.findall(r'register\("([^"]+)", "([^"]+)", "(gb_[a-z0-9_]+)", "([A-Z]+)"\)',
        (ROOT / "src/main/java/dev/zeorez/historicalnationsarsenal/industry/ProductionPlan.java").read_text(encoding="utf-8"))}
TITLE = "## 0.13.0 — British Empire Phase II: ground vehicles · 23 December 2026"
COUNTRY = {"united_kingdom": "United Kingdom", "canada": "Canada", "australia": "Australia", "india": "India", "united_states": "United States"}
TABS = ("cars", "utility", "trucks", "dominion", "buses", "bikes", "farm", "emergency", "trailers")


def put(name, body):
    p = ROOT / name
    s = p.read_text(encoding="utf-8")
    a, b = "<!-- gb-vehicles:begin -->", "<!-- gb-vehicles:end -->"
    block = f"{a}\n{TITLE}\n\n{body.strip()}\n{b}\n\n"
    if a in s:
        s = s[:s.index(a)] + block + s[s.index(b) + len(b):].lstrip("\n")
    else:
        i = s.index("\n## ") + 1
        s = s[:i] + block + s[i:]
    p.write_text(s, encoding="utf-8", newline="\n")
    print(name, len(block), "characters")


def origin(i):
    v = D[i]
    made = COUNTRY[v["origin"] or v["country"]]
    return made + (" (imported, no local production right)" if v["origin"] else "")


def catalog():
    out = [f"{len(D)} Immersive Vehicles definitions in the separate `hna_british_vehicles` pack (`hna_gb`), each with an Arsenal assembly kit. "
           "Kit and finished vehicle appear side by side in nine creative tabs. A kit is made by a Create deployer pair in a factory of the listed sector, "
           "once the calendar and the profile allow it. Imported types have no domestic pair right: they need a foreign licence.", ""]
    for t in TABS:
        rows = [i for i, v in D.items() if v["tab"] == t]
        out += [f"### {EN['itemGroup.historical_nations_arsenal.gb_vehicles_' + t]} ({len(rows)})", "",
                "| id | name | made in | years | role | seats | sector | deployer pair |", "|---|---|---|---|---|---|---|---|"]
        for i in rows:
            v = D[i]; g = ITEMS[i]["gameplay"]; p = PLAN.get(i)
            out.append(f"| {i} | {v['name'][0]} | {origin(i)} | {v['years'][0]}-{v['years'][1]} | {g['role']} | {g['seats']} | {g['sector']} | {p[0] + ' + ' + p[1] if p else 'none'} |")
        out.append("")
    put("CONTENT_CATALOG.md", "\n".join(out))


def inventory():
    d = ROOT / "art/blockbench/vehicles"
    rows, cubes = [], 0
    for f in sorted(d.glob("gb_*.bbmodel")):
        b = json.loads(f.read_text(encoding="utf-8"))
        n = len(b["elements"]); cubes += n
        s = ITEMS.get(f.stem)
        size = f"{s['gameplay']['length_m']} × {s['gameplay']['width_m']} × {s['gameplay']['height_m']} m" if s else "part"
        rows.append((s is None, f"| {f.stem} | {n} | {b['resolution']['width']}×{b['resolution']['height']} | {len(b['groups'])} | {size} |"))
    rows.sort()
    v = sum(not r[0] for r in rows)
    put("MODEL_INVENTORY.md", "\n".join([
        f"{len(rows)} models ({v} vehicles and trailers, {len(rows) - v} wheels, tracks and implements; {cubes:,} elements) were built in a live Blockbench through Blockbench MCP "
        "by `tools/british_vehicles/build.mjs` from the specs in `vehicles/specs_gb`. No paid or generative model service was used. The editable sources are in `art/blockbench/vehicles`. "
        "`export.py` checks every exported face against the project. Vehicles are right-hand drive at 1:1 scale, except the left-hand-drive American imports.", "",
        "| id | elements | texture | groups | size |", "|---|---|---|---|---|"] + [r[1] for r in rows]))


def references():
    out = ["Secondary sources for type, build years and general layout. Dimensions, masses and engine figures are rounded for play. "
           "Where no reliable figure was found, the value is an estimate from comparable vehicles: David Brown VIG, Fowler VF and Field Marshall dimensions, "
           "the Aveling-Barford roller, the Muir-Hill dumper, the trailers and some engine capacities. The museum entries without a deep link name the collection "
           "used for the type and are not a citation for a single figure.", "",
           "**Left out on purpose:** the Vickers Vigor and its VR180 forerunner belong to 1951-1958 and fall outside the 1936-1950 scope.", ""]
    for i, v in D.items():
        r = ITEMS[i]["references"][0]
        out.append(f"- **{v['name'][0]}** (`{i}`, {v['years'][0]}-{v['years'][1]}, {origin(i)}): [{r['title']}]({r['url']}), {r['institution']}. {v['text'][2]}")
    put("HISTORICAL_REFERENCES.md", "\n".join(out))


catalog(); inventory(); references()
missing = [i for i in D if i not in PLAN]
print("no production pair:", missing)
