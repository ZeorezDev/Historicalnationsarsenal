"""Adds an engineer and a cargo operator post to every hull: the reachable standing place nearest the bunker and the hold station.
Appended after the existing stations, so saved seat numbers stay valid. Idempotent.   python tools/soviet_naval/crew_posts.py"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from walk import check


def posts(h):
    h = dict(h); base = [s for s in h['stations'] if s['kind'] not in ('engineer', 'cargohand')]; h['stations'] = base
    P = check(h, True); out = []
    taken = [s['to'] for s in base if 'to' in s]
    for kind, near in (('engineer', 'fuel'), ('cargohand', 'cargo')):
        at = next((s['at'] for s in base if s['kind'] == near), None)
        if at is None or not len(P): continue
        d = np.hypot(P[:, 0] - at[0], P[:, 2] - at[2]); dy = at[1] - P[:, 1]
        ok = (d < 2.4) & (d > .3) & (dy > -.2) & (dy < 2.2)
        wet = P[:, 1] + .5 < .2                      # below the waterline only inside a dry compartment
        dry = np.zeros(len(P), bool)
        for r in h['rooms']: dry |= (P[:, 0] > r[0] + .3) & (P[:, 0] < r[3] - .3) & (P[:, 2] > r[2] + .3) & (P[:, 2] < r[5] - .3) & (P[:, 1] + .5 > r[1]) & (P[:, 1] < r[4])
        ok &= ~wet | dry
        for t in taken: ok &= (np.hypot(P[:, 0] - t[0], P[:, 2] - t[2]) > .7) | (np.abs(P[:, 1] - t[1]) > 1.5)
        if not ok.any(): continue
        q = P[ok][np.argmin(d[ok])].round(3).tolist(); taken.append(q)
        out.append(dict(kind=kind, at=[q[0], round(q[1] + 1, 3), q[2]], to=q))
    return base + out


if __name__ == '__main__':
    p = Path(__file__).resolve().parents[2] / 'src/main/resources/hna/naval/hulls.json'
    d = json.loads(p.read_text(encoding='utf8')); n = {}
    with ProcessPoolExecutor(6) as pool:
        for h, st in zip(d['hulls'], pool.map(posts, d['hulls'])):
            h['stations'] = st; k = [s['kind'] for s in st]
            for q in ('engineer', 'cargohand'):
                if q in k: n[q] = n.get(q, 0) + 1
                else: print(h['id'], 'has no reachable place for', q)
    p.write_text(json.dumps(d, indent=1) + '\n', encoding='utf8', newline='\n'); print(n)
