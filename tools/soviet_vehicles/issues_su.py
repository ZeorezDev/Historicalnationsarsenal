"""Summarise floating parts and coplanar overlaps from the Blockbench check_model reports of the given vehicle ids."""
import json, sys, pathlib
dec = json.JSONDecoder()
for vid in sys.argv[1:]:
    t = (pathlib.Path("build/su_vehicle_reviews") / vid / "check_model.txt").read_text(encoding="utf-8")
    d, _ = dec.raw_decode(t)
    bad = [(i["issue"], i["cubes"][:4], i.get("gap")) for i in d["issues"] if i["issue"] in ("floating_part", "coplanar_overlap")]
    print(vid, "OK" if not bad else bad)
