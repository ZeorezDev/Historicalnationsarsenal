"""Checks which Wikipedia article titles exist and stores their opening text as research notes (not shipped)."""
import json, sys, time, urllib.parse, urllib.request
titles = [t.strip() for t in open(sys.argv[1], encoding="utf-8") if t.strip()]
out = {}
for i in range(0, len(titles), 20):
    q = urllib.parse.urlencode(dict(action="query", format="json", redirects=1, prop="extracts", explaintext=1, exintro=1,
                                    exlimit=20, titles="|".join(titles[i:i + 20])))
    req = urllib.request.Request("https://en.wikipedia.org/w/api.php?" + q, headers={"User-Agent": "Mozilla/5.0 (reference check)"})
    d = json.load(urllib.request.urlopen(req, timeout=30))["query"]
    back = {}
    for k in ("normalized", "redirects"):
        for r in d.get(k, []):
            back[r["to"]] = back.get(r["from"], r["from"])
    for p in d["pages"].values():
        out[back.get(p["title"], p["title"])] = None if "missing" in p else dict(title=p["title"], text=p.get("extract", ""))
    time.sleep(.5)
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
