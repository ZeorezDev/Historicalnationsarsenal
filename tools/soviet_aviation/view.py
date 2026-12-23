"""Measure the first-person view of every Soviet pilot and tune the seat for it.

Casts rays from the pilot's eye through the finished OBJ. Writes seats.json: seat shift [up, forward] in blocks per aircraft,
applied by export.py. A closed cockpit must stay above the pilot's head. Usage: view.py [ids...]   (no ids: write seats.json)
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
EYE = 1.27        # 1.62 standing eye height minus the player's 0.35 riding offset
out = Path('build/su_aviation')
yaw, pitch = [a.ravel() for a in np.meshgrid(np.radians(np.arange(-32, 33, 8)), np.radians(np.arange(-10, 21, 5)))]
RAYS = np.stack([np.sin(yaw)*np.cos(pitch), np.sin(pitch), np.cos(yaw)*np.cos(pitch)], 1)
WEIGHT = np.where((abs(yaw) < .2) & (pitch > -.1) & (pitch < .22), 4., 1.)
def load(i):
    v, tris, glass, g = [], [], [], ''
    for l in (Path('src/aviation/resources/assets/hna_aviation/models/entity')/(i+'.obj')).read_text().splitlines():
        p = l.split()
        if not p: continue
        if p[0] == 'v': v.append([float(x) for x in p[1:4]])
        elif p[0] == 'o': g = p[1]
        elif p[0] == 'f' and not g.startswith('prop') and g not in ('stick', 'throttle'):
            q = [int(x.split('/')[0])-1 for x in p[1:]]
            for k in range(1, len(q)-1): (glass if g == 'glass' else tris).append([q[0], q[k], q[k+1]])
    v = np.array(v, np.float32); return v[tris], v[glass] if glass else np.zeros((0, 3, 3))
def cast(eye, rays, t):
    a = t[:, 0]; e1 = t[:, 1]-a; e2 = t[:, 2]-a; s = eye-a; q = np.cross(s, e1)
    h = np.cross(rays[:, None], e2[None]); det = (h*e1).sum(2); det[abs(det) < 1e-9] = 1e-9
    u = (h*s).sum(2)/det; w = (rays[:, None]*q).sum(2)/det; d = (e2*q).sum(1)/det
    return np.where((u >= 0) & (w >= 0) & (u+w <= 1) & (d > .05), d, 1e9).min(1)
def run(i):
    solid, glass = load(i); every = np.concatenate([solid, glass])
    x, y, z = json.loads((out/(i+'.meta.json')).read_text())['seats'][0]
    near = lambda t: t[(abs(t[:, :, 0].min(1)-x) < 4) & (t[:, :, 2].max(1) > z-.5) & (t[:, :, 1].max(1) > y+.2)]
    ahead = near(solid); up = np.array([[0, 1., 0]])
    def look(dy, dz):
        eye = np.array([x, y+dy+EYE, z+dz])
        clear = cast(eye, RAYS, ahead) > 40
        return (clear*WEIGHT).sum()/WEIGHT.sum(), cast(eye, up, every)[0]
    base, roof = look(0, 0)
    closed = max(cast(np.array([x, y+k, z]), up, glass)[0] < 5 if len(glass) else False for k in (.3, .8))
    best = (base if not closed or .1 < roof < 5 else -1, 0, 0, roof)
    def search(points):
        nonlocal best
        for dy, dz in points:
            if not closed and abs(dy) > .2: continue      # an open cockpit keeps the head below the upper wing
            c, r = look(dy, dz)
            if closed and not .1 < r < 5: continue
            score = c-.12*abs(dy)-.12*abs(dz)
            if score > best[0]+1e-6: best = (score, dy, dz, r)
    search([(dy, dz) for dy in np.arange(-.9, .91, .1) for dz in (-.3, 0, .3)])
    search([(best[1]+dy, best[2]+dz) for dy in (-.05, 0, .05) for dz in (-.1, 0, .1)])
    c, r = look(best[1], best[2])
    return i, bool(closed), round(base, 2), round(float(min(roof, 99)), 2), round(best[1], 2)+0., round(best[2], 2)+0., round(c, 2), round(float(min(r, 99)), 2)
if __name__ == '__main__':
    ids = sys.argv[1:] or sorted(p.name[:-10] for p in out.glob('su_*.meta.json'))
    with ProcessPoolExecutor(8) as ex: rows = list(ex.map(run, ids))
    print('id closed view roof -> up fwd view roof')
    for r in rows: print(*r)
    if not sys.argv[1:]:
        Path('tools/soviet_aviation/seats.json').write_text(json.dumps({r[0]: [r[4], r[5]] for r in rows if r[4] or r[5]}, indent=1)+'\n')
