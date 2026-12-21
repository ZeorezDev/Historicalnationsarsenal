"""Package real Blockbench projects and raw MCP OBJ exports for IA. Run from repository root."""
from pathlib import Path
import json, math, base64, subprocess, sys, copy
from urllib.parse import urlparse
import numpy as np, soundfile as sf
from bb_vehicle import merge_export

main=Path('src/main/resources')
air=Path('src/aviation/resources')
art=air/'assets/hna_aviation'
assets=main/'assets/historical_nations_arsenal'
data=air/'data/hna_aviation/aircraft'
java=Path('src/main/java/dev/zeorez/historicalnationsarsenal')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
specs=read(Path('tools/airframes.json'))
cat=main/'hna/content/germany/aircraft.json'
ledger=main/'hna/id_ledger.json'
records=read(ledger)
items=read(cat)['items'][:1]
plan=java/'industry/ProductionPlan.java'
recipes=[]
lang=[read(assets/'lang'/f'{c}.json') for c in ('en_us','tr_tr')]
storch=data/'de_fi156.json'
old=read(storch)
old['passengerPositions'][1]=old['passengerPositions'][0]+[old['passengerPositions'][1][-1]]
save(storch,old)
frames=[dict(id='de_fi156',span=14.25,length=9.93,height=3.5,body=1.32,y=2.017,nose=2.15,pitch=10.6,seats=2,fixed=True,armed=False,jet=False,pivots={})]
events={}
(art/'sounds').mkdir(exist_ok=True)
def engine(id,k,jet):
    rate=22050
    t=np.arange(rate*2)/rate
    freq=32+k%12+(.5*k)
    phase=2*np.pi*(freq*t+.04*np.sin(2*np.pi*t*3))
    noise=np.random.default_rng(k+52).standard_normal(len(t))
    wash=np.convolve(noise,np.ones(19)/4.36,'same')
    if jet: y=.24*wash+.06*noise+.15*np.sin(phase*8)+.061*np.sin(phase*17)
    else: y=(.28*np.sin(phase)+.19*np.sin(phase*2)+.1*np.sin(phase*5)+.17*wash)*(.72+.24*np.sin(phase/2))
    y*=np.minimum(1,np.minimum(t,2-t)*125)
    sf.write(art/'sounds'/f'{id}.ogg',y,rate,format='OGG',subtype='VORBIS')
    events[id]=dict(sounds=['hna_aviation:'+id],subtitle='entity.hna_aviation.'+id)
engine('de_fi156',27,False)
rows=[]
for k,s in enumerate(specs):
    id=s['id'];name=s['name'];year=s['year']
    W,L,H,B,Y,N,P,A,C,T,S,E,D,Q,R,pitch=s['n']
    source=Path('art/blockbench/vehicles')/(id+'.bbmodel')
    raw=Path('build/vehicles')/(id+'.raw.obj')
    obj=art/'models/entity'/(id+'.obj')
    bb=read(source)
    groups=merge_export(dict(bb=source,obj=obj),raw,s)
    assert {'gearL','gearR','aileronL','aileronR','elevator','glass'}<=set(groups),(id,groups)
    assert len([g for g in groups if g.startswith('prop')])==(E if D else 0)
    tex=art/'textures/entity'/(id+'.png')
    tex.write_bytes(base64.b64decode(bb['textures'][0]['source'].split(',')[1]))
    icon=assets/'textures/item'/(id+'.png')
    subprocess.run([sys.executable,'-I','tools/obj_icon.py',icon,obj,tex],check=True)
    (assets/'models/item'/(id+'.json')).write_text((assets/'models/item/de_fi156.json').read_text().replace('de_fi156',id))
    points=np.array([list(map(float,l.split()[1:])) for l in obj.read_text().splitlines() if l.startswith('v ')])
    sizes=np.ptp(points,axis=0)
    assert abs(sizes[0]-W)<.1 and abs(sizes[2]-L)<.12,(id,sizes)
    rows.append(f'| {name} | {len(bb["elements"])} | {sizes[0]:.2f} × {sizes[2]:.2f} | {Q} | {id}.bbmodel |')
    pivots={g['name']:[round(a*b/16,5) for a,b in zip(g['origin'],[-1,1,-1])] for g in bb['groups'] if any(g['origin'])}
    fixed=id in ['de_ju52','de_ju87','de_bu131','de_hs126','de_me323']
    frames.append(dict(id=id,span=W,length=L,height=H,body=B,y=Y,nose=N,pitch=pitch,seats=Q,fixed=fixed,armed=k<18,jet=D==0,pivots=pivots))
    transport=18<=k<=22
    sector='MILITARY' if k<18 or k in (23,24) else 'TRANSPORT'
    pair=['industrial_iron_block','brass_block','zinc_block'][k//9]
    fitting='propeller precision_mechanism mechanical_arm steam_engine mechanical_press fluid_tank electron_tube gearbox sturdy_sheet'.split()[k%9]
    recipes.append(f'        register("create:{pair}", "create:{fitting}", "{id}", "{sector}");')
    if id not in records['ids']:records['ids'].append(id)
    item=copy.deepcopy(items[0])
    item.update(id=id,historical_name=name,availability=dict(introduced=str(year),periods=(['prewar'] if year<1940 else [])+['wartime']),
                gameplay=dict(sector=sector,width_m=W,length_m=L,height_m=H,seats=Q,air_damage=3+k%3,air_reload=4+k%4),
                references=[dict(title=name,institution=urlparse(u).netloc,url=u) for u in dict.fromkeys(s['urls'])])
    item['model']={a:b.replace('de_fi156',id) for a,b in item['model'].items()}
    items.append(item)
    for tr,d in enumerate(lang):
        key='item.historical_nations_arsenal.'+id
        d[key]=name+(' montaj kiti' if tr else ' assembly kit')
        d[key+'.desc']=(f'{Q} koltuk • {W:g} m kanat açıklığı' if tr else f'{Q} seat{"s" if Q>1 else ""} • {W:g} m wingspan')
        d['entity.hna_aviation.'+id]=name
    plane=copy.deepcopy(old)
    plane['properties'].update(fuel=round(.89+.058*W+.15*E,3),yawSpeed=round(5.7-.078*W-.021*k,3),
            pitchSpeed=round(4.7-.05*W-.026*k,3),engineSpeed=round((.063 if not D else .052 if k<10 else .041)-W*.00029+k*.0001,4),
            pushSpeed=.024,glideFactor=.053,driftDrag=.015,lift=round(.117+W*.001,4),rollFactor=round(47-W*.56,2),
            groundPitch=pitch,mass=round(1.23+W*.071+E*.12,3))
    seats=[dict(x=round(-e['origin'][0]/16,4),y=round(e['origin'][1]/16-.09,4),z=round(-e['origin'][2]/16,4)) for e in bb['elements'] if e['name'].startswith('cushion_')]
    assert len(seats)==Q
    plane['passengerPositions']=[seats[:j+1] for j in range(Q)]
    boxes=[]
    def add(x,y,z,w,h): boxes.append(dict(zip(['x','y','z','width','height'],[round(float(a),4) for a in (x,y,z,w,h)])))
    for z in np.arange(-2 if id=='de_fw189' else N-L+.65,N-.3,min(1,B)):
        add(0,Y+B*.16*max(0,-z/L),z,min(B,2.8),min(B*1.02,3))
    for x in np.arange(.5,W/2,.99):
        u=x*2/W
        y=Y+A+(min(-2.15*u,0) if id=='de_ju87' and u<.34 else -.73+(u-.34)*1.38 if id=='de_ju87' else u*W*.028)
        for sign in [-1,1]:
            add(x*sign,y,(.54 if not D else -.43)-S*u,1.04,max(.19,.125*(C+(T-C)*u)))
            if id=='de_bu131':add(x*sign,y+1.34,-.01-S*u,1.04,.19)
    if id=='de_fw189':
        for x in [-2.46,2.46]:
            for z in range(-7,2):add(x,Y,z,1,.55)
    plane['boundingBoxes']=boxes
    save(data/(id+'.json'),plane)
    engine(id,k,not D)
    print(id,len(groups),len(seats))
save(art/'sounds.json',events)
save(air/'airframes.json',frames)
save(cat,dict(items=items))
save(ledger,records)
for i,code in enumerate(['en_us','tr_tr']):
    d=lang[i]
    d['hna.flight.space']=['Clear hangar %s × %s, roof at %s, iron corner posts and iron centre. Exit south.','%s × %s boş hangar, çatı yüksekliği %s, köşelerde demir direkler ve zeminin ortasında demir blok. Çıkış güneyde.'][i]
    d['hna.flight.service']=['Ground service completed','Yer hizmeti tamamlandı'][i]
    d['hna.flight.service_missing']=['Check the apron, permissions, supply barrel and aircraft capacity.','Apronu, izinleri, ikmal varilini ve uçak kapasitesini kontrol edin.'][i]
    save(assets/'lang'/(code+'.json'),d)
src=plan.read_text(encoding='utf8')
start=src.split('        // Fleet recipes')[0].split('        ALL = List.copyOf')[0]
plan.write_text(start+'        // Fleet recipes\n'+'\n'.join(recipes)+'\n        ALL = List.copyOf'+src.split('        ALL = List.copyOf')[1].replace('EXPECTED = 100','EXPECTED = 127'),encoding='utf8')
Path('build/flight-models.md').write_text('\n'.join(rows),encoding='utf8')

