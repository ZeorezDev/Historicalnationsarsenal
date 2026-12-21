"""Bundle Phase I from the live MCP exports. Run at repository root after blockbench.js."""
from pathlib import Path
import json,base64
here=Path(__file__).parent
ns='historical_nations_arsenal'
res=Path('src/main/resources')
a=res/'assets'/ns
h=res/'hna'
j=Path('src/main/java/dev/zeorez/historicalnationsarsenal')
country='soviet_union'
def read(p):return json.loads(p.read_text('utf8'))
def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
lang=[read(a/'lang'/f'{l}.json') for l in ('en_us','tr_tr')]
def key(k,en,tr):
    for d,v in zip(lang,[en,tr]):d[k]=v
key('hna.country.'+country,'Soviet Union','Sovyetler Birliği')
key('hna.country.'+country+'.desc','Red Army and Soviet Army equipment, 1936–1950. Independent of government.','Kızıl Ordu ve Sovyet Ordusu teçhizatı, 1936–1950. Yönetim biçiminden bağımsızdır.')
periods=[dict(id=i,**{'from':f,'to':t}) for i,f,t in [('prewar','1936-01-01','1941-06-21'),('wartime','1941-06-22','1945-09-02'),('postwar','1945-09-03','1950-12-31')]]
for p,en,tr in zip(periods,['Before June 1941','Eastern Front and Far East','Postwar'],['Haziran 1941 öncesi','Doğu Cephesi ve Uzak Doğu','Savaş sonrası']):
    key('hna.period.'+country+'.'+p['id'],en,tr)
save(h/'countries/soviet_union.json',dict(id=country,code='SU',periods=periods))
for k,en,tr in [('weapons','Weapons','Silahları'),('uniforms','Uniforms','Üniformaları'),('equipment','Military Equipment','Askerî Teçhizatı'),('civilian','Civilian Clothing','Sivil Giyimi')]:
    key('itemGroup.'+ns+'.su_'+k,'Soviet '+en,'Sovyet '+tr)
key('hna.su.work.changed','Issued %s to %s.','%2$s adlı çalışana %1$s verildi.')
key('hna.su.work.denied','Check worker ownership, employment, national profile, supply and date.','Çalışanın sahibini, istihdamını, ulusal profili, malzemeyi ve tarihi kontrol edin.')
key('hna.su.crew.denied','No suitable crew uniform or insufficient supplies.','Uygun mürettebat üniforması veya yeterli malzeme yok.')
refs=read(here/'references.json')
ledger=read(h/'id_ledger.json')
defs={}
groups={}
plans=[]
review=Path('build/su-review')
def add(group,i,date,cat,behavior,g,en,tr,desc,desc_tr,ref,sector='MILITARY',base='kar98k'):
    uid='su_'+i
    d=dict(id=uid,country=country,category=cat,behavior=behavior,historical_name=en,
      availability=dict(introduced=date,periods=[p['id'] for p in periods if p['to']>=date],note=desc),
      gameplay=g,references=[refs[x] for x in ref.split()],integrations=['hnc_calendar','workers' if cat in ['civilian_clothing','industrial_clothing'] else 'recruits'])
    assert uid not in defs
    defs[uid]=d
    groups.setdefault(group,[]).append(d)
    k=('hna.loadout.' if behavior=='loadout' else 'item.'+ns+'.')+uid
    key(k,en,tr)
    key(k+'.desc',desc,desc_tr)
    if behavior=='loadout':return
    if uid not in ledger['ids']:ledger['ids'].append(uid)
    armor=behavior=='clothing'
    model=d['model']=dict(model=('geo/armor/' if armor else 'geo/item/')+uid+'.geo.json',
        texture=('textures/models/armor/' if armor else 'textures/item/model/')+uid+'.png',blockbench='art/blockbench/soviet/'+uid+'.bbmodel')
    bb=read(Path(model['blockbench']))
    assert bb['name']==uid
    def png(s):return base64.b64decode((review/(uid+'.'+s)).read_text().split(',')[1])
    texture=base64.b64decode(bb['textures'][0]['source'].split(',')[1])
    if (review/(uid+'.texture')).exists():assert png('texture')==texture
    (a/model['texture']).write_bytes(texture)
    if armor:
        if (review/(uid+'.icon')).exists():(a/f'textures/item/{uid}.png').write_bytes(png('icon'))
        assert (a/f'textures/item/{uid}.png').exists()
        view=dict(parent='minecraft:item/generated',textures={'layer0':ns+':item/'+uid})
    else:
        model['animation']='animations/item/'+uid+'.animation.json'
        view=read(a/f'models/item/de_{base}.json')
        assert view['parent']=='builtin/entity'
        if behavior=='firearm':
            scale=1.16 if g['type']=='pistol' else .57 if g['type']=='mg' else .81 if g['type']=='smg' else .65
            view['display']['gui']['scale']=[scale]*3
    save(a/f'models/item/{uid}.json',view)
    plans.append((uid,sector))
def lines(group):return (here/(group+'.txt')).read_text('utf8').splitlines()
for n,line in enumerate(lines('weapons')):
    name,desc,tr=line.split('|')
    i,date,t,ref,en=name.split(' ',4)
    if i=='svt38':date='1939-02-26';ref+=' adopt9'
    if i=='ak47':ref+=' adopt0'
    if i in ('ak47','sks','rpd'):ref+=' post'
    ammo='service' if i in ['sks','rpd','ak47'] else 'pistol' if t in ('pistol','smg') else 'rifle'
    cap,dmg,delay,distance,reload,kick=[(8,6,9,42,28,1.1),(6,13,22,96,50,4),(24,5,3,52,38,1.3),(36,7,4,78,78,2.7),(18,8,5,72,44,2.1)][['pistol','rifle','smg','mg','assault'].index(t)]
    if i in ('svt38','svt40','sks'):cap,dmg,delay=10,10,10
    g=dict(type=t,trail=True,ammo='su_'+ammo+'_ammo',magazine=cap+n%3,damage=dmg,range=distance,interval=delay,reload_ticks=reload+n%4,
      spread=4,aim_spread=.36 if t=='rifle' else 1.1,recoil=kick,durability=870+n*7,automatic=t in ('mg','assault','smg'),
      sound='shot.su_'+t,reload_sound='reload.'+{'mg':'belt','pistol':'pistol','rifle':'bolt'}.get(t,'magazine'))
    add('weapons',i,date,'weapon','firearm',g,en,en,desc+'.',tr+'.',ref,base='luger_p08' if t=='pistol' else 'kar98k')
gear={d['id'][3:]:d['gameplay'] for f in ('equipment','weapons') for d in read(h/f'content/germany/{f}.json')['items']}
for line in lines('equipment'):
    left,tr=line.split('|')
    i,date,base,en=left.split(' ',3)
    g=gear[base].copy()
    if i.endswith('_ammo'):g=dict(function='ammunition',stack=64)
    desc,dt={'storage':('Field storage for personal supplies','Kişisel malzeme için saha çantası'),'ammunition':('Abstract ammunition for Soviet equipment','Sovyet teçhizatı için oyun mühimmatı'),'medical_kit':('Field care for wounded personnel','Yaralı personele ilk yardım'),'field_telephone':('Wartime radio using the national field call network','Ulusal saha çağrı ağını kullanan savaş dönemi telsizi'),'shovel':('Short field tool carried with the infantry kit','Piyade setiyle taşınan kısa siper aleti'),'binoculars':('Optical aid for observers','Gözetleyiciler için optik araç'),'canteen':('Water ration in a canvas cover','Kanvas kılıfta taşınan su tayını'),'toolkit':('Maintenance supplies for field repairs','Sahra onarımı için bakım takımı')}[g['function']]
    add('equipment',i,date,'equipment','equipment',g,en,tr,desc+'.',dt+'.','un0 un3',base='canteen' if i.endswith('_ammo') else base)
civil=False
for line in lines('clothing'):
    left,tr=line.split('|')
    i,date,slot,m,t,p,en=left.split(' ',6)
    if i=='worker_cap':civil=True
    helmet=i.startswith('ssh') or i in ('tank_helmet','flight_helmet')
    cat=('industrial_clothing' if i in 'factory miner miner_cap worker_cap builder work_boots work_legs railway rail_cap fisher'.split() else 'civilian_clothing') if civil else ('helmet' if helmet else 'hat') if slot=='head' else 'uniform'
    g=dict(slot=slot,protection=0 if civil else 5 if i=='sn42' else 2 if helmet or slot=='chest' else 1,durability=200,equip_sound='leather',repair_item='minecraft:leather')
    if civil:desc,dt='Civilian work and everyday dress. Employment stays unchanged.','Sivil iş ve günlük giysi. Meslek değişmez.'
    elif p in ['post','boards','captain','parade']:desc,dt='Shoulder boards reflect the 1943 uniform reform.','Omuz apoletleri 1943 üniforma reformunu yansıtır.'
    elif p in ['officer','star','tabs','engineer','medic']:desc,dt='Pre-1943 collar patches indicate branch or rank.','1943 öncesi yaka işaretleri sınıfı veya rütbeyi gösterir.'
    elif p in ['quilt','coat','felt','fur','spike']:desc,dt='Cold-weather field dress for winter service.','Kış hizmetinde kullanılan soğuk hava giysisi.'
    else:desc,dt='Soviet service equipment. Gives no rank or authority.','Sovyet hizmet teçhizatı. Rütbe veya yetki vermez.'
    ref={'sn42':'gear0','ssh36':'gear4','ssh40':'gear2','gas_mask':'dress4','rail_cap':'dress0','railway':'dress0'}.get(i,('mine' if i.startswith('miner') else 'civil') if civil else 'un3 dates1' if date>='1943' else 'un0 un5')
    add('civilian' if civil else 'uniforms',i,date,cat,'clothing',g,en,tr,desc,dt,ref,'TEXTILE')
for line in (here/'loadouts.txt').read_text('utf8').splitlines():
    spec,en,tr=line.split('|')
    i,role,head,chest,legs,feet,weapon,*extras=spec.split()
    g=dict(role=role,head='su_'+head,chest='su_'+chest,legs='su_'+legs,feet='su_'+feet)
    supplies=[dict(id='su_'+x,count=1) for x in extras]
    if weapon!='-':
        g['mainhand']='su_'+weapon
        w=defs[g['mainhand']]['gameplay']
        supplies.append(dict(id=w['ammo'],count=min(64,w['magazine']*2)))
    date=max(['1936']+[defs[x]['availability']['introduced'] for x in list(g.values())[1:]+[s['id'] for s in supplies]])
    g['supplies']=supplies
    add('loadouts',i, date,'military_loadout','loadout',g,en,tr,'Issued from inventory, including '+defs[g['chest']]['historical_name']+'.','Envanterden verilir. '+lang[1]['item.'+ns+'.'+g['chest']]+' içerir.','un0 un3')
for group,items in groups.items():save(h/f'content/{country}/{group}.json',dict(items=items))
for code,data in zip(['en_us','tr_tr'],lang):save(a/f'lang/{code}.json',data)
save(h/'id_ledger.json',ledger)
# Explicitly freeze each recipe pair. No runtime index allocation.
recipe=here/'production.json'
if not recipe.exists():
    pairs={}
    for sector,bases in [('MILITARY','iron_ingot copper_ingot gold_ingot iron_nugget gold_nugget chain heavy_weighted_pressure_plate'),('TEXTILE','green brown lime blue cyan red gray black white yellow light_gray purple orange')]:
        outputs=[uid for uid,s in plans if s==sector]
        bases=[b+('_carpet' if sector=='TEXTILE' else '') for b in bases.split()]
        fittings='iron_sheet copper_sheet precision_mechanism sturdy_sheet electron_tube shaft'.split()
        for n,uid in enumerate(outputs):
            pairs[uid]=[bases[n//6],fittings[n%6],sector]
    save(recipe,pairs)
pairs=read(recipe)
assert set(pairs)=={x[0] for x in plans}
p=j/'industry/ProductionPlan.java'
src=p.read_text('utf8')
start='        // Soviet issue\n'
src=src.split(start)[0].split('        ALL = List.copyOf')[0]+start+''.join(f'        register("minecraft:{b}", "create:{f}", "{uid}", "{s}");\n' for uid,(b,f,s) in pairs.items())+'        ALL = List.copyOf'+src.split('        ALL = List.copyOf')[1]
import re
p.write_text(re.sub('int EXPECTED = [0-9]+;',f'int EXPECTED = {159+len(plans)};',src),'utf8')
print({k:len(v) for k,v in groups.items()})

