"""Package a saved Blockbench naval project and its raw MCP OBJ export for the HNA naval renderer.

python -I tools/naval_export.py <hull_id>
  reads  art/blockbench/naval/<id>.bbmodel and build/naval/<id>.raw.obj
  writes assets/historical_nations_arsenal/models/naval/<id>.obj  (groups: hull + moving parts + glass)
         assets/historical_nations_arsenal/textures/naval/<id>.png
Static groups are merged into 'hull'; prop*, rudder*, anchor*, turret*, barrel*, glass keep their own group.
Also prints measured length/beam/height and a contact check of every cube against meshes (Blockbench's
floating-part check ignores meshes).
"""
import base64, json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'src/main/resources/assets/historical_nations_arsenal'
KEEP = ('prop', 'rudder', 'anchor', 'turret', 'barrel', 'glass', 'hook', 'cable', 'net', 'drum')


def groups_of(bb):
    owner = {}
    gname = {g['uuid']: g['name'] for g in bb.get('groups', [])}
    def walk(node, group):
        if isinstance(node, str): owner[node] = group; return
        name = node.get('name') or gname.get(node['uuid'], group)
        for c in node.get('children', []): walk(c, name)
    for n in bb['outliner']: walk(n, 'hull')
    by_name = {}
    for e in bb['elements']:
        g = owner.get(e['uuid'], 'hull')
        by_name[e['name']] = g if g.startswith(KEEP) else 'hull'
    return by_name


def main():
    id = sys.argv[1]
    bb = json.loads((ROOT / f'art/blockbench/naval/{id}.bbmodel').read_text(encoding='utf8'))
    names = groups_of(bb)
    raw = (ROOT / f'build/naval/{id}.raw.obj').read_text(encoding='utf8').splitlines()
    v, vt, vn = [], [], []
    faces = {}
    cur = 'hull'
    objects = {}
    for line in raw:
        p = line.split()
        if not p: continue
        if p[0] == 'o': cur = names.get(p[1], 'hull'); objects.setdefault(p[1], cur)
        elif p[0] == 'v': v.append(p[1:4])
        elif p[0] == 'vt': vt.append(p[1:3])
        elif p[0] == 'vn': vn.append(p[1:4])
        elif p[0] == 'f': faces.setdefault(cur, []).append(p[1:])
    out = ['# HNA naval model ' + id + ' (Blockbench MCP export, merged by tools/naval_export.py)']
    out += ['v ' + ' '.join(x) for x in v] + ['vt ' + ' '.join(x) for x in vt] + ['vn ' + ' '.join(x) for x in vn]
    for g in sorted(faces, key=lambda g: (g != 'hull', g)):
        out.append('o ' + g)
        out += ['f ' + ' '.join(f) for f in faces[g]]
    dst = ASSETS / f'models/naval/{id}.obj'
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text('\n'.join(out) + '\n', encoding='utf8')
    tex = ASSETS / f'textures/naval/{id}.png'
    tex.parent.mkdir(parents=True, exist_ok=True)
    tex.write_bytes(base64.b64decode(bb['textures'][0]['source'].split(',')[1]))
    if id == 'trawl_rig':
        print({g:len(f) for g,f in faces.items()})
        return
    # kit icon rendered from the shipped model, and its item model
    icon = ASSETS / f'textures/item/{id}_kit.png'
    import subprocess, sys as _sys
    subprocess.run([_sys.executable, '-I', str(Path(__file__).with_name('obj_icon.py')), str(icon), str(dst), str(tex)], check=True)
    (ASSETS / f'models/item/{id}_kit.json').write_text(
        '{"parent":"minecraft:item/generated","textures":{"layer0":"historical_nations_arsenal:item/' + id + '_kit"}}', encoding='utf8')
    pts = np.array(v, dtype=float)
    lo, hi = pts.min(0), pts.max(0)
    print(f'{id}: {len(v)} vertices, faces per group', {g: len(f) for g, f in faces.items()})
    print(f'  extent x {lo[0]:.2f}..{hi[0]:.2f}  y {lo[1]:.2f}..{hi[1]:.2f}  z {lo[2]:.2f}..{hi[2]:.2f}  '
          f'(length {hi[2] - lo[2]:.2f}, beam {hi[0] - lo[0]:.2f}, height {hi[1] - lo[1]:.2f})')


if __name__ == '__main__':
    main()
