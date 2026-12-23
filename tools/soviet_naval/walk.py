"""Static walk-through of a hull: can a 0.6 x 1.8 player really get from the side ladder to every station?

Flood-fills standing places over the collision solids (steps up to 0.6, jumps to 1.2, drops to 3 blocks) and follows ladder stations.
Also rejects ladder/seat targets inside solids or in mid-air.   python tools/soviet_naval/walk.py [id...]"""
import json, sys, math
from collections import deque
from pathlib import Path
import numpy as np

C, HALF, TALL, REACH = .2, .3, 1.8, 2.6


def check(h, cells=False):
    S = np.array(h['solids']); bad = []
    x0, z0 = S[:, 0].min() - .4, S[:, 2].min() - .4
    nx, nz = int((S[:, 3].max() + .4 - x0) / C) + 1, int((S[:, 5].max() + .4 - z0) / C) + 1

    def near(x, z, half=HALF - .02):
        return S[(S[:, 0] < x + half) & (S[:, 3] > x - half) & (S[:, 2] < z + half) & (S[:, 5] > z - half)]

    def clear(near_s, y): return not np.any((near_s[:, 1] < y + TALL) & (near_s[:, 4] > y + .02))

    def floor(x, y, z):
        n = near(x, z)
        tops = [t for t in n[:, 4] if t <= y + .12]
        return max(tops) if tops else None
    cols = {}
    def surf(i, k):
        if (i, k) not in cols:
            n = near(x0 + i * C, z0 + k * C)
            cols[i, k] = [t for t in sorted(set(np.round(n[:, 4], 3))) if clear(n, t)] if len(n) else []
        return cols[i, k]
    ladders = [s for s in h['stations'] if s['kind'] == 'ladder']
    for s in h['stations']:
        if s['kind'] == 'ladder' or s['kind'] == 'deckhand':
            x, y, z = s['to']; n = near(x, z)
            f = floor(x, y, z)
            if f is None or y - f > .75: bad.append(f"{s['kind']} {s['at']} -> {s['to']} has no floor ({f})")
            elif not clear(n, max(y, f)): bad.append(f"{s['kind']} {s['at']} -> {s['to']} is inside a solid")
    seen, q, seeds = set(), deque(), [s for s in ladders if s['at'][1] < .9 and abs(s['at'][0]) > h['beam'] * .33]
    if not seeds: bad.append('no boarding ladder')
    def land(p):
        x, y, z = p; i, k = round((x - x0) / C), round((z - z0) / C)
        best = None
        for di in (0, 1, -1):
            for dk in (0, 1, -1):
                for t in surf(i + di, k + dk):
                    if abs(t - y) < .8 and (best is None or abs(t - y) + .1 * (abs(di) + abs(dk)) < best[0]): best = (abs(t - y) + .1 * (abs(di) + abs(dk)), (i + di, k + dk, t))
        if best and best[1] not in seen: seen.add(best[1]); q.append(best[1])
    for s in seeds: land(s['to'])
    used = set()
    while q:
        while q:
            i, k, y = q.popleft()
            for di, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for t in surf(i + di, k + dk):
                    if -3.05 <= t - y <= 1.2 and (i + di, k + dk, t) not in seen:
                        n = near(x0 + (i + di) * C, z0 + (k + dk) * C)
                        if t < y and not clear(n, y): continue          # must step off before falling
                        seen.add((i + di, k + dk, t)); q.append((i + di, k + dk, t))
        P = np.array(list(seen)) if seen else np.zeros((0, 3))
        X, Z, Y = x0 + P[:, 0] * C, z0 + P[:, 1] * C, P[:, 2]
        def reach(at): return len(P) and np.min((X - at[0]) ** 2 + (Z - at[2]) ** 2 + np.maximum(0, np.abs(Y + 1.2 - at[1]) - .6) ** 2) < REACH ** 2 / 2
        for n, s in enumerate(ladders):
            if n not in used and reach(s['at']): used.add(n); land(s['to'])
    if cells: return np.stack([X, Y, Z], 1) if len(P) else np.zeros((0, 3))
    miss = {}
    for s in h['stations']:
        if s in seeds: continue
        if not reach(s['at']): miss.setdefault(s['kind'], []).append(s['at'])
    for k, v in miss.items(): bad.append(f'{k} unreachable: {v}')
    # every dry room must be enterable
    for r in h['rooms']:
        if not np.any((X > r[0]) & (X < r[3]) & (Z > r[2]) & (Z < r[5]) & (Y > r[1] - .1) & (Y < r[4] - 1.5)): bad.append(f'room cannot be entered: {r}')
    return bad


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    hulls = json.loads((root / 'src/main/resources/hna/naval/hulls.json').read_text(encoding='utf8'))['hulls']
    want = sys.argv[1:] or [h['id'] for h in hulls if h['id'].startswith('su_')]
    from concurrent.futures import ProcessPoolExecutor
    n, todo = 0, [h for h in hulls if h['id'] in want or any(w.endswith('*') and h['id'].startswith(w[:-1]) for w in want)]
    with ProcessPoolExecutor(6) as pool:
        for h, b in zip(todo, pool.map(check, todo)):
            n += bool(b); print(h['id'], 'OK' if not b else ''); [print('   ', x) for x in b]
    print('failed:', n); sys.exit(n > 0)
