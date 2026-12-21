"""Package only armour. Run after exporting the two MCP projects to build/vehicles/<project>.raw.obj and .png."""
import json, sys, shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'vehicles'),str(root/'vehicles/defs')]
from bb_vehicle import merge_export,paths
from gen_pack import A, HA, HNA, RES, write, item_model, render_icon, kit, link_engines
from common import seat,engine,body,wheels,crate,ref
from subprocess import run
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

tank='de_tiger_i'
shell='de_tank_shell'
for name, ident in [(tank,tank),('hna_shell',shell)]:
    p=paths(dict(id=name))
    if name!=tank:
        p.update(obj=HA/'models/entity/shell.obj',png=HA/'textures/entity/shell.png')
    raw=root/'build/vehicles'/name
    if raw.with_suffix('.raw.obj').exists():
        objs=merge_export(p,raw.with_suffix('.raw.obj'),dict(id=name))
        p['png'].parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(raw.with_suffix('.png'),p['png'])
        print(ident,objs)
    render_icon(HA/f'textures/item/{ident}.png',[str(p['obj']),str(p['png'])])
    write(HA/f'models/item/{ident}.json',dict(parent='minecraft:item/generated',textures=dict(layer0=HNA+':item/'+ident)))
item_model(tank,'vehicles')
shutil.copyfile(HA/f'textures/item/{tank}.png',A/f'textures/item/vehicles/{tank}.png')

# The contact parts supply collision and torque. The visible running gear is in the vehicle mesh.
contact='de_track_contact'
part=read(A/'jsondefs/parts/de_wheel_190x20.json')
part.update(generic=dict(type='ground_wheel'),rendering=dict(modelType='none'))
part['ground'].update(height=.9,width=.62,flatHeight=.89,motiveFriction=1.5,lateralFriction=1.1)
part['general'].update(name='Track bogie',description='Suspension contact',hideOnCreativeTab=True)
write(A/f'jsondefs/parts/{contact}.json',part)
item_model(contact,'parts')
shutil.copyfile(A/'textures/item/parts/de_wheel_190x20.png',A/f'textures/item/parts/{contact}.png')
parts=wheels(1.4,.45,[2.05,.71,-.71,-2.05],contact,.85,.95,steer_axles=())
for p in parts:p.update(isPermanent=True)
power='de_tiger_powerpack'
motor=read(A/'jsondefs/parts/de_engine_opel_36.json')
motor['general'].update(name='Tiger petrol power unit',description='Integral tank power unit',hideOnCreativeTab=True)
motor['engine'].update(starterPower=78,maxRPM=3400,fuelConsumption=2.8,gearRatios=[-5.2,0,6.5,4.3,2.9,1.95,1.32,1.0])
write(A/f'jsondefs/parts/{power}.json',motor)
item_model(power,'parts')
shutil.copyfile(A/'textures/item/parts/de_engine_opel_36.png',A/f'textures/item/parts/{power}.png')
parts+=[dict(engine([0,1.14,-2.08],power),isPermanent=True),crate([0,1.39,-1.39],'de_storage_boot')]
for i,(x,z) in enumerate([(.59,1.6),(-.59,1.6),(.59,.42),(-.59,.42),(.59,-.45)]):
    s=seat([x,.91,z],i==0,[2.35 if x>0 else -2.35,.3,z])
    parts.append(s)
boxes=body([(0,1.11,z,1.94,1.36) for z in [-1.95,0,1.95]]+[(0,2.17,.22,2.18,.78)]+
           [(x,1.56,z,.77,.42) for x in [-1.32,1.32] for z in [-2.4,-1.6,-.8,0,.8,1.6]])
boxes['collisionTypes'].remove('click')
anim=[]
def add(name,parent,var,axis,pivot=None):
    a=dict(animationType='rotation' if pivot else 'translation',variable='hna_'+var,axis=axis)
    if pivot:a['centerPoint']=pivot
    o=dict(objectName='$'+name,animations=[a])
    if parent:o.update(applyAfter='$'+parent)
    anim.append(o)
add('hull',None,'kick',[0,-.045,0])
add('turret','hull','yaw',[0,1,0],[0,1.81,.22])
add('cannon','turret','pitch',[1,0,0],[0,2.21,1.325])
add('recoil','cannon','kick',[0,0,-.32])
add('secondary','cannon','mg',[0,0,-.045])
add('hatch','turret','hatch',[-99,0,0],[.439,2.94,-.51])
add('loader','turret','reload',[0,0,55],[-.8,2.61,.1])
for side,x in [('l',1.44),('r',-1.44)]:
    for i in range(10):
        add('wheel_'+side+str(i),None,'spin'+side,[1,0,0],[x,.493 if i<8 else .811,round(i*.583-2.04,3) if i<8 else (2.672 if i==8 else -2.662)])
    add('track_'+side,None,'phase'+side,[0,0,.168])
    add('lower_'+side,None,'phase'+side,[0,0,-.165])
title=['Tiger I heavy tank','Tiger I ağır tankı']
desc=['Five seats. Gunner behind driver, loader opposite. Load shells and rifle rounds into the rear rack.',
      'Beş kişilik. Nişancı sürücünün arkasında, doldurucu karşısında. Arka bölmeye top ve tüfek mühimmatı koyun.']
j=dict(definitions=[dict(subName='',name=title[0],extraMaterialLists=[[]])],
       general=dict(description=desc[0],materialLists=[kit(tank)],stackSize=1,health=120),
       motorized=dict(isRearWheelDrive=True,isFrontWheelDrive=True,hasPermanentSkidSteer=True,emptyMass=5200,axleRatio=12,
                      fuelCapacity=120000,defaultFuelQty=0,brakingFactor=1.3),
       parts=parts,collisionGroups=[boxes],rendering=dict(animatedObjects=anim))
link_engines(j)
write(A/f'jsondefs/vehicles/{tank}.json',j)
rows=[]
for ident,project in [(tank,tank),(shell,'hna_shell')]:
    arm=ident==tank
    rows.append(dict(id=ident,category='armored_vehicle' if arm else 'equipment',behavior='mts_vehicle' if arm else 'equipment',
        historical_name='Panzerkampfwagen VI Tiger Ausf. E' if arm else 'Turmpatrone (Spielmodell)',
        availability=dict(introduced='1942-08',periods=['wartime'],note='Early Tiger I. Fictional gameplay ammunition.'),
        gameplay=dict(mts_item='hna_de.'+tank,sector='MILITARY',length_m=8.45,width_m=3.56,height_m=3,seats=5) if arm else dict(function='ammunition',stack=16),
        references=[ref('Tiger I early production','WWII48','https://wwii48.su/MyFiles/Kevin/07_kevin_townsend_tiger_i.pdf'),
                    ref('Tiger I early production dates','Wardrawings','https://www.wardrawings.be/WW2/Files/1-Vehicles/Axis/1-Germany/03-sPanzers/Pz.Kpfw6-Tiger1/Tiger1-early.htm')],
        model=dict(model=f'models/item/{ident}.json',texture=f'textures/item/{ident}.png',blockbench=f'art/blockbench/vehicles/{project}.bbmodel'),
        integrations=['mts','hnc_calendar'],country='germany'))
write(RES/'hna/content/germany/armor.json',dict(items=rows))
ledger=RES/'hna/id_ledger.json'
obj=read(ledger)
for ident in [tank,shell]:
    if ident not in obj['ids']:obj['ids'].append(ident)
write(ledger,obj,indent=2)
for i,lang in enumerate(['en_us','tr_tr']):
    path=A/f'language/{lang}.json'
    obj=read(path)
    for name,labels in [(tank,(title[i],desc[i])),(power,('Tiger benzinli motoru','Yerleşik tank motoru') if i else ('Tiger petrol power unit','Integral tank power unit')),(contact,('Palet bogisi','Süspansiyon temas noktası') if i else ('Track bogie','Suspension contact'))]:
        for key,val in zip(['name','description'],labels):obj['entries'][f'hna_de.{name}.{key}']=val
    write(path,obj)
    path=HA/f'lang/{lang}.json'
    obj=read(path)
    for key,en,tr in [
        ('item.'+HNA+'.'+tank,title[0]+' assembly kit',title[1]+' montaj kiti'),
        ('item.'+HNA+'.'+tank+'.desc',*desc),
        ('item.'+HNA+'.'+shell,'Tank shell','Tank mermisi'),
        ('item.'+HNA+'.'+shell+'.desc','One fictional cannon round. Store in the rear ammunition rack.','Bir atımlık oyun mühimmatı. Arka mühimmat bölmesine yerleştirin.'),
        ('hna.vehicle.help.armour.title','Tank gunnery','Tank nişancılığı'),
        ('hna.vehicle.help.armour','Load tank shells and rifle ammunition into the rear rack. Sit behind the driver, look to traverse and use V for the cannon or hold B for the coaxial gun. A loader opposite the gunner shortens the reload. Live fire requires military authority, an active HNC war window and unclaimed ground. Without HNC the guns are for practice only.',
         'Arka bölmeye tank mermisi ve tüfek mühimmatı koyun. Sürücünün arkasına oturun. Bakışınızla tareti çevirin. Top için V tuşuna basın, eş eksenli silah için B tuşunu basılı tutun. Karşı koltuktaki doldurucu süreyi kısaltır. Gerçek hasar için askerî yetki, HNC savaş saati ve sahipsiz arazi gerekir. HNC yoksa yalnızca talim yapılabilir.'),
        ('key.hna.main','Fire tank cannon','Tank topunu ateşle'),
        ('key.hna.coax','Fire coaxial gun','Eş eksenli silahı ateşle'),
        ('hna.tank.denied','Gunner seat and combat authorization required','Nişancı koltuğu ve savaş yetkisi gerekli'),
        ('hna.tank.empty','No matching ammunition in the rack','Bölmede uygun mühimmat yok'),
        ('hna.tank.busy','Reloading…','Yeniden dolduruluyor…'),
        ('hna.tank.blocked','Barrel obstructed','Namlu önü kapalı'),
        ('hna.tank.ready','Cannon ready','Top hazır'),
        ('subtitles.'+HNA+'.shot.tank','Tank cannon fires','Tank topu ateşlendi')]:
        obj[key]=(en,tr)[i]
    write(path,obj,indent=2)

