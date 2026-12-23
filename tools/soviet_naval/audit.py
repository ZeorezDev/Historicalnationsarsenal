"""Geometry audit of the raw Blockbench exports: isolated parts (by true surface distance to other parts), hull shell boundary edges, NaNs.
python tools/soviet_naval/audit.py [ids]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np


def load(id):
    V, parts, cur = [], {}, None
    for l in open(f'build/naval/{id}.raw.obj'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append([float(a) for a in p[1:4]])
        elif p[0] == 'o': cur = p[1]; parts[cur] = []
        elif p[0] == 'f': parts[cur].append([int(q.split('/')[0]) - 1 for q in p[1:]])
    return np.array(V), parts


def samples(V, F):
    out = [V[f] for f in F]
    pts = [np.concatenate(out)]
    for q in out:                                            # face grids at <= .12 block spacing
        a, b, c, d = q[0], q[1], q[2], q[3] if len(q) > 3 else q[2]
        n = min(60, int(max(np.linalg.norm(b - a), np.linalg.norm(c - d)) / .12) + 2); m = min(60, int(max(np.linalg.norm(d - a), np.linalg.norm(c - b)) / .12) + 2)
        u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); u, v = u.reshape(-1, 1), v.reshape(-1, 1)
        pts.append((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v)
    return np.concatenate(pts)


def audit(id):
    V, parts = load(id); bad = []
    if not np.isfinite(V).all(): bad.append('non-finite vertices')
    names = [n for n in parts if parts[n]]
    S = {n: samples(V, parts[n]) for n in names}
    lo = {n: S[n].min(0) for n in names}; hi = {n: S[n].max(0) for n in names}
    L, H = np.array([lo[n] for n in names]), np.array([hi[n] for n in names])
    grid = {}
    for k, n in enumerate(names):
        for c in set(map(tuple, np.floor(S[n] / .12).astype(int))): grid.setdefault(c, set()).add(k)
    parent = list(range(len(names)))
    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for (x, y, z), ks in grid.items():
        near = set(ks)
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1), (1, -1, 0), (0, 1, -1), (1, 0, -1)): near |= grid.get((x + d[0], y + d[1], z + d[2]), set())
        near = list(near)
        for a in near[1:]: parent[find(a)] = find(near[0])
    groups = {}
    for k in range(len(names)): groups.setdefault(find(k), []).append(names[k])
    main = max(groups.values(), key=len)
    for g in groups.values():
        if g is main: continue
        k = [names.index(n) for n in g]; a, b = L[k].min(0), H[k].max(0)
        inside = any(np.all(L[j] <= a) and np.all(H[j] >= b) for j in range(len(names)) if j not in k and not names[j].startswith(('hull_', 'pressure')))
        bad.append(f"floating {g[:4]}{'...' if len(g) > 4 else ''} at {np.round((a + b) / 2, 2).tolist()}" + (' (enclosed)' if inside else ''))
    for n in names:                                          # closed shells: every edge of a lofted hull is shared (positions welded)
        if n.startswith(('hull_shell', 'pressure_hull', 'hull_aft', 'hull_fwd')) and not any(q.startswith('side_deck') for q in names):
            e = {}
            for f in parts[n]:
                key = [tuple(np.round(V[i], 3)) for i in f]; key = [q for i, q in enumerate(key) if q != key[i - 1]]
                for i in range(len(key)): s = tuple(sorted((key[i - 1], key[i]))); e[s] = e.get(s, 0) + 1
            open_ = [s for s, c in e.items() if c == 1]
            if open_: bad.append(f'{n}: {len(open_)} open edges, first {open_[0]}')
    return bad


if __name__ == '__main__':
    ids = sys.argv[1:] or sorted(p.name[:-8] for p in Path('build/naval').glob('su_*.raw.obj'))
    n = 0
    with ProcessPoolExecutor(6) as pool:
        for id, b in zip(ids, pool.map(audit, ids)):
            n += len(b); print(id, 'OK' if not b else ''); [print('   ', x) for x in b[:14]]; print('    ...', len(b) - 14, 'more') if len(b) > 14 else None
    print('findings', n)
