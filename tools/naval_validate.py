"""Validate the packaged naval ID, texture, station and animation contracts."""
import json,re,zipfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
assets='assets/historical_nations_arsenal/'
version=re.search(r'mod_version=(\S+)',(root/'gradle.properties').read_text())[1]
with zipfile.ZipFile(root/f'build/libs/historical_nations_arsenal-{version}.jar') as z:
    def read(path):
        return z.read(path).decode('utf8').replace('\r\n','\n')
    def data(path):
        return json.loads(read(path))
    assert not any('/navaltest/' in f or 'PortChecks.class' in f for f in z.namelist())
    assert len(data('historical_nations_arsenal.refmap.json')['mappings'])>=3
    hulls=data('hna/naval/hulls.json')['hulls']
    german=data('hna/content/germany/naval.json')['items']
    soviet=data('hna/content/soviet_union/naval.json')['items']
    catalog=german+soviet
    assert len(german)==32 and len(soviet)==61 and len(hulls)==len(catalog)
    for i in soviet:
        g=i['gameplay']; src=g['origin']
        assert (src=='unfinished')==(g['production_status']=='prototype')==(g['subtab']=='experimental'),i['id']
        assert (src in ('imported','leased','transferred'))==bool(g.get('origin_country'))==bool(g.get('imported')),i['id']
    assert {h['id']+'_kit' for h in hulls}=={i['id'] for i in catalog}
    lang=[data(assets+'lang/'+l+'.json') for l in ('en_us','tr_tr')]
    mounts=0
    for h in hulls:
        k=h['id']
        groups=set(re.findall(r'^o (.+)$',read(assets+'models/naval/'+k+'.obj'),re.M))
        assert set(h['pivots'])<=groups,k
        assert {'helm','cargo','anchor','repair','fuel','ladder','info'}<={s['kind'] for s in h['stations']},k
        assert len(h['rooms']) and len(h['solids']) and 0<h['cargoRows']<=6,k
        assert all(all(a<b for a,b in zip(box,box[3:])) for box in h['solids']),k
        guns=h.get('guns',[])
        assert sorted(s['ref'] for s in h['stations'] if s['kind']=='gun')==list(range(len(guns))),k
        for i,g in enumerate(guns):
            assert {f'barrel_{i}',f'turret_{i}'}<=groups,k
            assert g['kind'] in ('SECONDARY','LIGHT','MEDIUM','HEAVY'),k
            mounts+=1
        for key in ['vessel.historical_nations_arsenal.'+k,'item.historical_nations_arsenal.'+k+'_kit']:
            assert all(d.get(key) for d in lang),key
        for texture in ('naval/'+k,'item/'+k+'_kit'):
            assert z.read(assets+'textures/'+texture+'.png').startswith(b'\x89PNG')
        assert (root/f'art/blockbench/naval/{k}.bbmodel').is_file()
        assert (root/f'docs/naval/naval_fleet_{k}.png').is_file() or (root/f'docs/soviet/naval/{k}.jpg').is_file(),k
    for key,text in lang[0].items():
        if key.startswith(('naval.','vessel.')): assert lang[1].get(key) and text.count('%s')==lang[1][key].count('%s'),key
    assert {'hook','cable'}<=set(re.findall(r'^o (.+)$',read(assets+'models/naval/harbour_crane.obj'),re.M))
    print(f'{len(hulls)} hulls, {mounts} turret and barrel pairs, bilingual labels, crane, refmap and fixture exclusion OK')
