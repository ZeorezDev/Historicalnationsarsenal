"""Run from repository root after export.py. Preserve previous packs, IDs and language entries."""
import sys,json,shutil
from pathlib import Path
from types import SimpleNamespace
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'vehicles'),str(Path(__file__).parent)]
from roster import roster
from gen_pack_su import A,HA,HNA,RES,write,kit,item_model,link_engines
from common_su import wheels,seat,crate,body,engine,exhaust_smoke,vehicle_sounds,headlights,ref

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def labels(s):
    # Display dates with the model. Creative inventory is independent of factory access.
    profile={
        'float':('Amphibious scout design','Amfibi keşif tasarımı'),
        'open':('Open rear compartment','Üstü açık arka bölme'),
        'rear':('Enclosed rear compartment','Kapalı arka bölme'),
        'pike':('Pike nose and low turret','Sivri burun ve alçak kule'),
        'tower':('Tall box turret','Yüksek kutu biçimli kule'),
        'five':('Five turrets','Beş kule'),
        'dual':('Twin turrets','Çift kule'),
        'multi':('Three turrets','Üç kule'),
        'carrier':('Open personnel carrier','Üstü açık personel taşıyıcı'),
        'bonnet':('Armoured car','Zırhlı otomobil'),
        'diamond':('Light scout car','Hafif keşif otomobili'),
        'fast':('Christie suspension','Christie süspansiyonu'),
        'cone':('Conical turret','Konik kule'),
        'hex':('Faceted turret','Köşeli kule'),
        'box':('Fixed casemate','Sabit üst yapı'),
        'bunker':('Heavy assault gun','Ağır taarruz topu'),
        'cast':('Cast turret profile','Döküm kule profili'),
        'wedge':('Sloped hull','Eğimli gövde'),
        'scout':('Offset turret','Yana kaydırılmış kule'),
        'rivet':('Single turret','Tek kule'),
        'slab':('Heavy slab-sided turret','Düz yan plakalı ağır kule')
    }.get(s.shape,('Low rounded turret','Alçak yuvarlak kule'))
    result=[]
    for i in range(2):
        note=('Prototype only. No factory recipe.','Prototip. Fabrika tarifi yok.')[i] if s.tab=='experimental' else ('Postwar.','Savaş sonrası.')[i] if s.date>'1945' and not s.date.startswith('1945') else ('','')[i]
        ammo=('Soviet tank supply','Sovyet tank mühimmatı') if s.B>=1 else ('Rifle supply','Tüfek mühimmatı')
        control=('W/S drive','W/S sürüş')[i]
        if s.B:
            control+=(' · gunner V',' · nişancı V')[i]+(' / B' if s.B>1 and not s.spg else '')+' · '+ammo[i]
        result.append(f"{s.date} · {profile[i]} · {s.C} "+('seats','koltuk')[i]+'. '+note+' '+control)
    return result

tabs=dict(light=('Light Tanks','Hafif Tankları'),medium=('Medium Tanks','Orta Tankları'),heavy=('Heavy Tanks','Ağır Tankları'),
          spg=('Self-Propelled Vehicles','Kundağı Motorlu Araçları'),cars=('Armored Cars','Zırhlı Otomobilleri'),experimental=('Experimental Vehicles','Deneysel Araçları'))
langs=['en_us','tr_tr']
base=[read(HA/f'lang/{lang}.json') for lang in langs]
mts=[read(A/f'language/{lang}.json') for lang in langs]
def localize(key,names,descriptions,part=False):
    for i in range(2):
        mts[i]['entries'][f'hna_su.{key}.name']=names[i]
        mts[i]['entries'][f'hna_su.{key}.description']=descriptions[i]
        if not part:
            base[i][f'item.{HNA}.{key}']=names[i]+(' assembly kit',' montaj kiti')[i]
            base[i][f'item.{HNA}.{key}.desc']=descriptions[i]
for i in range(2):
    for tab,labels_pair in tabs.items():
        base[i][f'itemGroup.{HNA}.su_vehicles_{tab}']='Soviet '+labels_pair[i] if i==0 else 'Sovyet '+labels_pair[i]
    base[i]['hna.crew.crewman']=('Crew member','Mürettebat üyesi')[i]
    base[i]['hna.tooltip.vehicle_kit.soviet']=('Requires the HNA Soviet vehicle pack.','HNA Sovyet araç paketi gerekir.')[i]
    base[i]['hna.tooltip.vehicle_kit.experimental']=('Experimental display kit. Creative only.','Deneysel sergi kiti. Yalnızca yaratıcı mod.')[i]
    base[i][f'item.{HNA}.su_tank_shell']=('Soviet tank supply','Sovyet tank mühimmatı')[i]
    base[i][f'item.{HNA}.su_tank_shell.desc']=('Store in the vehicle supply rack.','Aracın ikmal bölmesine yerleştirin.')[i]
for tier in range(3):
    power=f'su_armor_motor_{tier}'
    motor=read(A/'jsondefs/parts/su_engine_tractor_diesel.json')
    titles=[('Light','Hafif'),('Medium','Orta'),('Heavy','Ağır')][tier]
    names=[titles[0]+' vehicle power unit',titles[1]+' araç motoru']
    descriptions=['Integral armoured vehicle engine','Yerleşik zırhlı araç motoru']
    motor['general'].update(name=names[0],description=descriptions[0],hideOnCreativeTab=True)
    motor['engine'].update(starterPower=[48,65,76][tier],fuelConsumption=[1.25,2.1,2.7][tier],maxRPM=3000,gearRatios=[-5.2,0,6.5,4.3,2.9,1.95,1.32,1.0])
    write(A/f'jsondefs/parts/{power}.json',motor)
    item_model(power,'parts')
    shutil.copyfile(A/'textures/item/parts/su_engine_tractor_diesel.png',A/f'textures/item/parts/{power}.png')
    localize(power,names,descriptions,True)

def loop(key,var,pitch=0):
    sound=dict(name='hna_su:'+key,looping=True,activeAnimations=[dict(animationType='visibility',variable=var,clampMin=.02,clampMax=1000)])
    if pitch:sound['pitchAnimations']=[dict(animationType='translation',variable=var,axis=[0,pitch,0],offset=.74,clampMax=1.8)]
    return sound

def package(s):
    key=s.id
    bb=read(root/f'art/blockbench/vehicles/{key}.bbmodel')
    piv={g['name']:[round(v*d/16,5) for v,d in zip(g['origin'],(-1,1,-1))] for g in bb['groups']}
    tier=2 if s.tab=='heavy' or s.shape in ('dual','pike','bunker') else 0 if s.tab in ('cars','light') or s.shape in ('open','rear') else 1
    L,W,D,X=s.L,s.W,s.D,s.X
    hp=[66,98,127][tier]
    axles=[piv[f'$wheel_l{i}'][2] for i in range(s.N)] if s.car else [L*k for k in (.307,.105,-.105,-.307)]
    parts=wheels(X,.44,axles,'su_track_contact',.79,.98,(0,) if s.car else ())
    for part in parts:part.update(isPermanent=True)
    parts.extend([engine([0,.88,L*(.32 if s.car else -.31)],f'su_armor_motor_{tier}',True),crate([0,D-.08,-L*.411],'su_storage_boot')])
    seats={}
    for role,x,z in s.seats:
        y=(.79 if s.car else .51) if role in ('driver','crew','passenger') else max(.52,D-.53)
        parts.append(seat([x,y,z],role=='driver',[(W/2+.65)*(1 if x>=0 else -1),.25,z],True))
        if role in ('gunner','commander','loader'):seats[role]=[x,z]
    span=W*.72
    count=max(3,round(L/span+.5))
    collision=body([(0,(D+.34)/2,(L*.934-span)*(i/(count-1)-.5),span,D-.34) for i in range(count)]
                   +([(s.tx,(s.H+D)/2,s.Z,s.T*.76,s.H-D-.1)] if s.B else []))
    collision['collisionTypes'].remove('click')
    anim=[]
    def motion(name,parent,var,axis,pivot=False):
        a=dict(animationType='rotation' if pivot else 'translation',variable='hna_'+var,axis=axis)
        if pivot:a.update(centerPoint=piv['$'+name])
        o=dict(objectName='$'+name,animations=[a])
        if parent:o.update(applyAfter='$'+parent)
        anim.append(o)
    motion('hull',None,'kick',[0,-.038,0])
    if s.B:
        # Fixed casemates traverse only the mantlet, around the gun trunnion.
        motion('turret','hull','yaw',[0,0 if s.spg else 1,0],True)
        motion('cannon','turret','pitch',[1,0,0],True)
        if s.spg:
            anim[-1]['animations'].insert(0,dict(animationType='rotation',variable='hna_yaw',axis=[0,1,0],centerPoint=piv['$cannon']))
        motion('recoil','cannon','kick',[0,0,-min(.29,s.B*.139)])
        if '$secondary' in piv:motion('secondary','cannon','mg',[0,0,-.044])
        if '$hatch' in piv:
            motion('hatch','turret','hatch',[-93,0,0],True)
            motion('loader','turret','reload',[-64,0,0],True)
    for side in 'lr':
        for i in range(s.N+(0 if s.car else 2)):
            name=f'wheel_{side}{i}'
            motion(name,None,'spin'+side,[1,0,0],True)
            if i<s.N:
                a=anim[-1]['animations']
                if s.car and not i:a.insert(0,dict(animationType='rotation',variable='rudder',axis=[0,-.65,0],centerPoint=piv['$'+name]))
                a.insert(0,dict(animationType='translation',variable='hna_suspension',axis=[0,.052*piv['$'+name][2]/L,0]))
        if not s.car:
            motion('track_'+side,None,'phase'+side,[0,0,s.step])
            motion('lower_'+side,None,'phase'+side,[0,0,-s.step])
    gun=piv.get('$cannon',[0,D,0])
    spec=dict(id=key,health=hp,turret=dict(x=s.tx,y=D,z=gun[2] if s.spg else s.Z,traverse=[2.3,1.63,1.14][tier],limit=9 if s.spg else 180),
              gun=dict(y=gun[1],z=gun[2],muzzle=s.B,elevation=[-17,6],reloadScale=.12 if s.B<1 else [.72,.97,1.28][tier],
                       penetration=6 if s.B<1 else [54,97,117][tier],damage=2 if s.B<1 else [13,20,26][tier],
                       round='shell' if s.B>=1 else 'rifle',speedScale=1,kick=.038),
              seats=seats,armour=dict(front=[34,71,97][tier],frontSlope=26,side=[20,49,72][tier],sideSlope=9,rear=[12,34,57][tier],roof=16),
              tracks=dict(radius=.44 if s.car else round(piv['$wheel_l0'][1]-.086,5),step=s.step,half=X),optic=dict(forward=.52,up=.29))
    if '$secondary' in piv:spec.update(coax=dict(x=-.223,length=.434))
    mot=dict(isRearWheelDrive=True,isFrontWheelDrive=True,emptyMass=[2050,3670,5150][tier]+int((L-4)*205),
             axleRatio=[8.4,10.1,12.4][tier],fuelCapacity=[52000,94000,124000][tier],defaultFuelQty=0,brakingFactor=1.26,hasHeadlights=True)
    if not s.car:mot.update(hasPermanentSkidSteer=True)
    sounds=vehicle_sounds('armor','horn_truck')
    if not s.car:sounds.append(loop('armor_tracks','hna_travel',2.1))
    if s.B:sounds.append(loop('armor_traverse','hna_turn'))
    sounds.append(loop('armor_spring','hna_bump'))
    if '$hatch' in piv:sounds.append(dict(name='hna_su:armor_hatch',activeAnimations=[dict(animationType='visibility',variable='hna_hatch',clampMin=1,clampMax=1)]))
    mid=.83 if s.car else min(D*.28,L*.072)*2+.109
    light=headlights([('l',X*.94),('r',-X*.94)],D*.754 if s.car else mid+.087,L*(.461 if s.car else .441)+.1)
    render=dict(animatedObjects=anim,lightObjects=light,sounds=sounds,particles=exhaust_smoke([W*.223,mid+.066,-L*.463-.18],diesel=True))
    desc=labels(s)
    j=dict(definitions=[dict(subName='',name=s.name,extraMaterialLists=[[]])],general=dict(description=desc[0],materialLists=[kit(key)],stackSize=1,health=hp),
           motorized=mot,parts=parts,collisionGroups=[collision],rendering=render)
    link_engines(j)
    write(A/f'jsondefs/vehicles/{key}.json',j)
    item_model(key,'vehicles')
    write(HA/f'models/item/{key}.json',dict(parent='minecraft:item/generated',textures=dict(layer0=HNA+':item/'+key)))
    localize(key,[s.name]*2,desc)
    year=int(s.date[:4])
    periods=(['prewar'] if year<=1941 else [])+(['wartime'] if year<=1945 else [])+(['postwar'] if year>=1943 else [])
    era='coldwar' if year>=1946 else 'ww2'
    sources=[ref('Soviet vehicles','Tank Encyclopedia',f'https://tanks-encyclopedia.com/{era}/ussr/')]
    if key.startswith('su_t34'):sources.append(ref('T-34','The Tank Museum','https://tankmuseum.org/tank-nuts/tank-collection/t-34-'+('85' if key.endswith('85') else '76')))
    status='prototype' if s.tab=='experimental' else 'postwar' if year>=1946 else 'production'
    row=dict(id=key,category='armored_vehicle',behavior='mts_vehicle',historical_name=s.name,country='soviet_union',
             availability=dict(introduced=s.date,periods=periods,note=status),
             gameplay=dict(mts_item='hna_su.'+key,sector='MILITARY',subtab=s.tab,length_m=L,width_m=W,height_m=s.H,seats=s.C,role=s.shape,production_status=status),
             references=sources,model=dict(model=f'models/item/{key}.json',texture=f'textures/item/{key}.png',blockbench=f'art/blockbench/vehicles/{key}.bbmodel'),
             integrations=['mts','hnc_calendar'])
    return row,spec

items,specs=map(list,zip(*(package(SimpleNamespace(**s)) for s in roster())))
shell=read(RES/'hna/content/soviet_union/equipment.json')['items'][9]
assert shell['id']=='su_rifle_ammo'
shell.update(id='su_tank_shell',historical_name='Soviet vehicle supply crate',gameplay=dict(function='ammunition',stack=16))
shutil.copyfile(HA/'models/item/su_rifle_ammo.json',HA/'models/item/su_tank_shell.json')
items.append(shell)
write(RES/'hna/content/soviet_union/armor.json',dict(items=items))
write(RES/'hna/armour/soviet.json',dict(tanks=specs))
ledger=RES/'hna/id_ledger.json'
db=read(ledger)
for item in items:
    if item['id'] not in db['ids']:db['ids'].append(item['id'])
write(ledger,db,2)
for i,lang in enumerate(langs):
    write(HA/f'lang/{lang}.json',base[i],2)
    write(A/f'language/{lang}.json',mts[i])
print(len(items),'items,',len(specs),'armoured vehicles')
