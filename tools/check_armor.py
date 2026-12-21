"""Read-only contract checks between live Blockbench exports, MTS, content and built JARs."""
from pathlib import Path
from zipfile import ZipFile
import json, math, sys

ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'vehicles/hna_de/assets/hna_de'
NS='historical_nations_arsenal'
H=ROOT/'src/main/resources/assets'/NS
def data(p):
    return json.loads(p.read_text(encoding='utf-8'))
def group_vertices(p):
    groups={}
    vertices=[]
    for line in p.read_text(encoding='utf-8').splitlines():
        if line.startswith('o '):
            name=line.split()[1]
            groups[name]=[]
        elif line.startswith('v '):
            vertices.append(tuple(map(float,line.split()[1:])))
        elif line.startswith('f '):
            groups[name].extend(vertices[int(k.split('/')[0])-1] for k in line.split()[1:])
    return groups

tank=data(A/'jsondefs/vehicles/de_tiger_i.json')
objects=group_vertices(A/'objmodels/vehicles/de_tiger_i.obj')
rig={o['objectName']:o for o in tank['rendering']['animatedObjects']}
assert objects.keys()==rig.keys() and len(rig)==31
for name in rig:
    seen=set()
    while name:
        assert name not in seen
        seen.add(name)
        name=rig[name].get('applyAfter')
all_v=sum(objects.values(),[])
extent=[round(max(axis)-min(axis),3) for axis in zip(*all_v)]
print('XYZ extents in blocks',extent)
for actual,goal in zip(extent,[3.56,3,8.45]):
    assert abs(actual-goal)<.1
for obj,tip in [('$recoil',5.292),('$secondary',1.996)]:
    z=max(pt[2] for pt in objects[obj])
    assert math.isclose(z,tip,abs_tol=.001)
    assert rig[obj]['applyAfter']=='$cannon'
assert rig['$cannon']['animations'][0]['centerPoint']==[0,2.21,1.325]
assert rig['$turret']['animations'][0]['centerPoint']==[0,1.81,.22]
assert tank['general']['materialLists']==[[NS+':de_tiger_i:0:1']]
assert sum('seat' in p['types'] for p in tank['parts'])==5
assert sum('interactable_crate' in p['types'] for p in tank['parts'])==1
assert data(A/'language/en_us.json')['entries'].keys()==data(A/'language/tr_tr.json')['entries'].keys()
assert data(H/'lang/en_us.json').keys()==data(H/'lang/tr_tr.json').keys()
assert group_vertices(H/'models/entity/shell.obj').keys()=={'projectile'}
ambulance=data(A/'jsondefs/vehicles/de_251_8.json')
segments=group_vertices(A/'objmodels/vehicles/de_251_8.obj')
moving={o['objectName'] for o in ambulance['rendering']['animatedObjects']}
assert moving==segments.keys()-{'hull','end_l','end_r'}
assert sum('seat' in p['types'] for p in ambulance['parts'])==2
assert sum('interactable_crate' in p['types'] for p in ambulance['parts'])==1
assert ambulance['general']['materialLists']==[[NS+':de_251_8:0:1']]
size=[round(max(axis)-min(axis),3) for axis in zip(*sum(segments.values(),[]))]
print('Half-track XYZ extents including fittings',size)
for actual,goal in zip(size,[2.261,2.151,5.982]):
    assert abs(actual-goal)<.01
for version in sys.argv[1:]:
    with ZipFile(ROOT/f'build/libs/{NS}-{version}.jar') as main, ZipFile(ROOT/f'build/libs/hna_german_vehicles-{version}.jar') as pack:
        assert not any('RangeTest' in k or 'RangeClient' in k or 'WarRange' in k or k.startswith('minecrafttransportsimulator/') for k in main.namelist())
        for entry in ['sounds/shot/tank.ogg','models/entity/shell.obj','textures/entity/shell.png','lang/en_us.json','lang/tr_tr.json']:
            assert main.read(f'assets/{NS}/'+entry)==(H/entry).read_bytes()
        for entry in [f'{kind}/vehicles/{model}.{ext}' for model in ('de_tiger_i','de_251_8')
                      for kind,ext in [('jsondefs','json'),('objmodels','obj'),('textures','png')]]:
            assert pack.read('assets/hna_de/'+entry)==(A/entry).read_bytes()
print('Armour checks passed')
