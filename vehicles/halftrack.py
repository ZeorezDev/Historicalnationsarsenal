"""Sd.Kfz. 251/8. Front wheels are the existing MTS 190x20 parts. Run after armor.py."""
from pathlib import Path
from subprocess import run
import sys,json,shutil
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'vehicles'),str(root/'vehicles/defs')]
from bb_vehicle import merge_export,paths
from gen_pack import A, HA, HNA, RES, write, item_model, render_icon, kit, link_engines,obj
from common import seat,engine,body,wheels,crate,ref,door,door_strip,steering
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

name='de_251_8'
p=paths(dict(id=name))
raw=root/'build/vehicles'/name
if raw.with_suffix('.raw.obj').exists():
    merge_export(p,raw.with_suffix('.raw.obj'),dict(id=name))
    shutil.copyfile(raw.with_suffix('.png'),p['png'])
title=['Sd.Kfz. 251/8 Ausf. D armoured ambulance','Sd.Kfz. 251/8 Ausf. D zırhlı ambulans']
desc=['Unarmed half-track. Two crew seats, four stretcher racks, rear doors and a medical locker.',
      'Silahsız yarı paletli araç. İki mürettebat koltuğu, dört sedye, arka kapılar ve tıbbi malzeme dolabı.']
part='de_halftrack_contact'
contact=read(A/'jsondefs/parts/de_track_contact.json')
contact['ground'].update(height=.7,width=.34,flatHeight=.69)
contact['general'].update(name='Half-track bogie')
write(A/f'jsondefs/parts/{part}.json',contact)
item_model(part,'parts')
shutil.copyfile(A/'textures/item/parts/de_track_contact.png',A/f'textures/item/parts/{part}.png')
front='de_wheel_190x20'
parts=wheels(.886,.435,[2.112],front,.8,.95)
rear=wheels(.899,.35,[-.12,-1.17,-2.388],part,.65,.75,steer_axles=())
for r in rear:r.update(isPermanent=True)
parts+=rear+[engine([0,1.08,2.12],'de_engine_opel_36'),seat([.399,.92,.679],True,[1.7,.1,.62]),
             seat([-.399,.92,.679],False,[-1.7,.1,.62]),crate([.72,1.05,-1.22],'de_storage_boot')]
collision=body([(0,1.08,z,1.92,1.26) for z in [-1.96,-.04]]+[(0,.99,1.6,1.3,.86),(0,.92,2.32,1.24,.8)])
collision['collisionTypes'].remove('click')
groups=[collision]
animations=[steering([.399,1.22,.956],[0,0,4])]
for side,x in [('l',1),('r',-1)]:
    var='door_'+side
    animations.append(door('$'+var,[x*.773,1.231,-2.89],-x,var,104))
    groups.append(door_strip(var,'$'+var,[.003 if x>0 else -.765,.707,-2.939],
                                        [.765 if x>0 else -.003,1.755,-2.861]))
    for i in range(7):
        animations.append(dict(objectName='$wheel_'+side+str(i),animations=[dict(animationType='rotation',
            variable='hna_spin'+side,axis=[1,0,0],centerPoint=[.9*x,.474 if i==6 else .37,round(-2.433+i*.446,3)])]))
    for objid,step in [('track',.127),('lower',-.127)]:
        animations.append(dict(objectName='$'+objid+'_'+side,animations=[dict(animationType='translation',
            variable='hna_phase'+side,axis=[0,0,step])]))
vehicle=dict(definitions=[dict(subName='',name=title[0],extraMaterialLists=[[]])],
    general=dict(description=desc[0],materialLists=[kit(name)],stackSize=1,health=72),
    motorized=dict(isRearWheelDrive=True,axleRatio=7.5,emptyMass=3200,fuelCapacity=85000,defaultFuelQty=0,brakingFactor=1.2,hasOpenTop=True),
    parts=parts,collisionGroups=groups,rendering=dict(animatedObjects=animations))
link_engines(vehicle)
write(A/f'jsondefs/vehicles/{name}.json',vehicle)
item_model(name,'vehicles')
models=obj('vehicles',name)
for r in parts[:2]:
    models+=obj('parts',front)+list(map(str,r['pos']))+['1' if r.get('isMirrored') else '0']
render_icon(HA/f'textures/item/{name}.png',models)
shutil.copyfile(HA/f'textures/item/{name}.png',A/f'textures/item/vehicles/{name}.png')
write(HA/f'models/item/{name}.json',dict(parent='minecraft:item/generated',textures=dict(layer0=HNA+':item/'+name)))
row=dict(id=name,category='armored_vehicle',behavior='mts_vehicle',historical_name='Mittlerer Krankenpanzerwagen Ausf. D',
    availability=dict(introduced='1943',periods=['wartime'],note='Ausf. D. Open body with elevated stretcher cover bows. Fictional teal service marks.'),
    gameplay=dict(mts_item='hna_de.'+name,sector='MILITARY',length_m=5.98,width_m=2.1,height_m=2.15,seats=2),
    references=[ref('Sd.Kfz. 251/8 mittlere Krankenpanzerwagen Ausf. D','Wehrmacht History',
      'https://www.wehrmacht-history.com/heer/sd-kfz-251/sd-kfz-251-8-mittlere-krankenpanzerwagen-ausf-d.html')],
    model=dict(model=f'models/item/{name}.json',texture=f'textures/item/{name}.png',blockbench=f'art/blockbench/vehicles/{name}.bbmodel'),
    integrations=['mts','hnc_calendar'],country='germany')
write(RES/'hna/content/germany/halftrack.json',dict(items=[row]))
ledger=RES/'hna/id_ledger.json'
db=read(ledger)
if name not in db['ids']:db['ids'].append(name)
write(ledger,db,indent=2)
for i,lang in enumerate(['en_us','tr_tr']):
    path=A/f'language/{lang}.json'
    db=read(path)
    db['entries'].update({f'hna_de.{name}.name':title[i],f'hna_de.{name}.description':desc[i],
        f'hna_de.{part}.name':['Half-track bogie','Yarı paletli araç bogisi'][i],
        f'hna_de.{part}.description':['Suspension contact','Süspansiyon temas noktası'][i]})
    write(path,db)
    path=HA/f'lang/{lang}.json'
    db=read(path)
    db[f'item.{HNA}.{name}']=title[i]+[' assembly kit',' montaj kiti'][i]
    db[f'item.{HNA}.{name}.desc']=desc[i]
    write(path,db,indent=2)
