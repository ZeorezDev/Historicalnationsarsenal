"""True surface-contact audit: every element must touch the airframe (about 6 cm), using sampled triangles, not boxes.

python tools/soviet_aviation/contact.py [ids...]   (runs across processes, reads build/su_aviation/*.raw.obj)
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
CELL = .06


def check(path):
    verts, tris, names, cur = [], [], [], -1
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if line.startswith('o '):
            names.append(line[2:].strip()); cur += 1
        elif line.startswith('v '):
            verts.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('f '):
            i = [int(t.split('/')[0])-1 for t in line.split()[1:]]
            tris += [(i[0], i[k], i[k+1], cur) for k in range(1, len(i)-1)]
    V, T = np.array(verts), np.array(tris)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    edge = np.maximum(np.linalg.norm(b-a, axis=1), np.linalg.norm(c-a, axis=1))
    P, E = [], []
    steps = np.clip(np.ceil(edge/(CELL*.7)).astype(int), 1, 260)
    for n in np.unique(steps):
        m = steps == n
        i, j = np.meshgrid(np.arange(n+1), np.arange(n+1)); keep = i+j <= n
        u, w = i[keep]/n, j[keep]/n
        q = a[m][:, None]+u[None, :, None]*(b-a)[m][:, None]+w[None, :, None]*(c-a)[m][:, None]
        P.append(q.reshape(-1, 3).astype(np.float32)); E.append(np.repeat(T[m, 3], len(u)))
    P, E = np.concatenate(P), np.concatenate(E)
    root = list(range(len(names)))
    def find(x):
        while root[x] != x:
            root[x] = root[root[x]]; x = root[x]
        return x
    for off in (0, CELL/2):
        k = np.floor((P+off+200)/CELL).astype(np.int64)
        key = (k[:, 0]*16384+k[:, 1])*16384+k[:, 2]
        pair = np.unique(np.stack([key, E], 1), axis=0)
        same = pair[1:, 0] == pair[:-1, 0]
        for x, y in np.unique(np.stack([pair[1:, 1][same], pair[:-1, 1][same]], 1), axis=0):
            root[find(int(x))] = find(int(y))
    used = sorted(set(T[:, 3]))
    groups = {}
    for i in used:
        groups.setdefault(find(int(i)), []).append(names[i])
    main = max(groups.values(), key=len)
    return Path(path).name[:-8], [g for g in groups.values() if g is not main]


if __name__ == '__main__':
    R = Path('build/su_aviation')
    files = [R/f'{i}.raw.obj' for i in sys.argv[1:]] or sorted(R.glob('su_*.raw.obj'))
    bad = 0
    with ProcessPoolExecutor(10) as ex:
        for name, loose in ex.map(check, files):
            if loose:
                bad += 1
                print(name, [g if len(g) < 5 else g[:4]+[f'+{len(g)-4}'] for g in loose])
    print(f'{len(files)-bad}/{len(files)} aircraft have every element in surface contact')
