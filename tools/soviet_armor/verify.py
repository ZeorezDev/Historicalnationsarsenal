"""Cross-check the MTS release against the actual Blockbench bones and the common combat catalogue."""
from pathlib import Path
import json,zipfile,math,re
from collections import Counter
from roster import roster
base=Path('vehicles/hna_su/assets/hna_su')
def read(p):
    return json.loads(p.read_text(encoding='utf8'))
def close(a,b):
    assert math.isclose(a,b,abs_tol=.0002),(a,b)
catalog=read(Path('src/main/resources/hna/content/soviet_union/armor.json'))['items']
specs={s['id']:s for s in read(Path('src/main/resources/hna/armour/soviet.json'))['tanks']}
prod=Path('src/main/java/dev/zeorez/historicalnationsarsenal/industry/ProductionPlan.java').read_text()
jar=zipfile.ZipFile('build/libs/hna_soviet_vehicles-0.12.0.jar')
main=zipfile.ZipFile('build/libs/historical_nations_arsenal-0.12.0.jar')
assert len(specs)==47 and len(catalog)==48
assert len([k for k in jar.namelist() if k.startswith("assets/hna_su/jsondefs/vehicles/") and k.endswith(".json")])==96
assert json.loads(main.read("hna/armour/soviet.json"))["tanks"]==list(specs.values())
assert not any(n.endswith(("SovietInspection.class","SovietTabTest.class")) for n in main.namelist())
assert len(list(base.glob('jsondefs/vehicles/*.json')))==96
def packed(path):
    assert jar.read(path.relative_to('vehicles/hna_su').as_posix())==path.read_bytes(),path
for loc in ['tr_tr','en_us']:
    lang=read(base/f'language/{loc}.json')['entries']
    for k in specs:
        for field in ['name','description']:
            assert lang[f'hna_su.{k}.{field}']
count=Counter()
for s in roster():
    k=s['id']
    b=read(Path(f'art/blockbench/vehicles/{k}.bbmodel'))
    count['elements']+=len(b['elements'])
    count['seats']+=s['C']
    count[s['tab']]+=1
    assert len(b['textures'])==1
    for e in b['elements']:
        if e['type']=='cube':
            assert all(x<y for x,y in zip(e['from'],e['to'])),(k,e['name'])
        for face in e['faces'].values():
            assert face['texture']==0
            uv=face['uv']
            if isinstance(uv,dict):uv=sum(uv.values(),[])
            assert all(0<=v<=256 for v in uv)
    spec=specs[k]
    v=read(base/f'jsondefs/vehicles/{k}.json')
    for path in [f'jsondefs/vehicles/{k}.json',f'objmodels/vehicles/{k}.obj',f'textures/vehicles/{k}.png',f'textures/item/vehicles/{k}.png']:
        packed(base/path)
    groups={g['name'] for g in b['groups']}
    anim={a['objectName']:a for a in v['rendering']['animatedObjects']}
    assert groups==set(anim)|{a['objectName'] for a in v['rendering']['lightObjects']}
    obj=(base/f'objmodels/vehicles/{k}.obj').read_text()
    assert groups==set(re.findall(r'^o (.+)$',obj,re.M))
    for name in anim:
        seen=set()
        while name:
            assert name not in seen
            seen.add(name)
            name=anim[name].get('applyAfter')
    for sound in v['rendering']['sounds']:
        packed(base/('sounds/'+sound['name'].split(':')[1]+'.ogg'))
    for part in v['parts']:
        packed(base/('jsondefs/parts/'+part['defaultPart'].split(':')[1]+'.json'))
    seats=[p for p in v['parts'] if 'seat' in p['types']]
    assert len(seats)==s['C'] and seats[0]['isController'] and sum(bool(p.get('isController')) for p in seats)==1
    assert len({tuple(p['pos']) for p in seats})==len(seats)
    for role,pos in spec['seats'].items():assert [p['pos'][::2] for p in seats].count(pos)==1
    assert ('"'+k+'", "MILITARY"') in prod if s['tab']!='experimental' else ('"'+k+'"') not in prod
    if s['B']:
        assert anim['$recoil']['applyAfter']=='$cannon'
        if s['spg']:
            assert anim['$turret']['animations'][0]['axis']==[0,0,0]
            assert anim['$cannon']['animations'][0]['variable']=='hna_yaw'
        x,y,z=anim['$cannon']['animations'][0]['centerPoint']
        close(x,spec['turret']['x']);close(y,spec['gun']['y']);close(z,spec['gun']['z'])
    if not s['car']:
        for side in 'lr':
            for name,sign in [('track_',1),('lower_',-1)]:
                close(anim['$'+name+side]['animations'][0]['axis'][2],sign*spec['tracks']['step'])
    assert 'assets/historical_nations_arsenal/textures/item/'+k+'.png' in main.namelist()
print('Verified',len(specs),'Soviet armour models and 96 Soviet MTS entries.',dict(count))
