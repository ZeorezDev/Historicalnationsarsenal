"""Package the live MCP exports in the existing HNA registry and freeze recipe pairs."""
import base64,json,re
from pathlib import Path
from models import rows
here=Path(__file__).parent
res=Path('src/main/resources')
ns='historical_nations_arsenal'
a=res/'assets'/ns
h=res/'hna'
def read(p):return json.loads(p.read_text('utf8'))
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n','utf8')
def lines(name):return (here/(name+'.txt')).read_text('utf8').splitlines()
refs=read(here/'references.json')
langs={l:read(a/'lang'/f'{l}.json') for l in ['en_us','tr_tr']}
def key(k,en,tr):
    langs['en_us'][k]=en
    langs['tr_tr'][k]=tr
profiles={
'uk':('united_kingdom','United Kingdom','Birleşik Krallık','British service patterns. Regional production needs separate rights.','Britanya hizmet modelleri. Bölgesel üretim için ayrı haklar gerekir.'),
'ca':('canada','Canada','Kanada','Dominion of Canada, including Long Branch and Inglis production.','Kanada Dominyonu, Long Branch ve Inglis üretimi.'),
'au':('australia','Australia','Avustralya','Australian Dominion patterns including Lithgow, Austen and Owen.','Avustralya Dominyonu, Lithgow, Austen ve Owen modelleri.'),
'nz':('new_zealand','New Zealand','Yeni Zelanda','New Zealand Dominion dress and shared issue.','Yeni Zelanda Dominyonu giysileri ve ortak teçhizat.'),
'in':('india','India','Hindistan','British India to 14 August 1947, then independent India. Equipment only.','14 Ağustos 1947’ye kadar Britanya Hindistanı, ardından bağımsız Hindistan. Yalnızca teçhizat.'),
'za':('south_africa','Union of South Africa','Güney Afrika Birliği','Dominion service clothing for southern and eastern Africa.','Güney ve Doğu Afrika için dominyon hizmet giysileri.'),
'wa':('british_west_africa','British West Africa','Britanya Batı Afrikası','Regional colonial forces. This profile represents several territories.','Bölgesel sömürge birlikleri. Birden çok bölgeyi temsil eder.')}
dates=[('prewar','1936-01-01','1939-09-02','Prewar stocks','Savaş öncesi stoklar'),('wartime','1939-09-03','1945-09-02','Wartime issue','Savaş dönemi'),('early_postwar','1945-09-03','1947-08-14','Early postwar','Savaşın hemen sonrası'),('postwar','1947-08-15','1950-12-31','Postwar','Savaş sonrası')]
for code,(country,en,tr,de,dt) in profiles.items():
    key('hna.country.'+country,en,tr)
    key('hna.country.'+country+'.desc',de,dt)
    periods=[]
    for pid,start,end,en,tr in dates:
        periods.append({'id':pid,'from':start,'to':end})
        if code=='in' and pid=='postwar': en,tr='Independent India','Bağımsız Hindistan'
        key('hna.period.'+country+'.'+pid,en,tr)
    save(h/'countries'/f'{country}.json',dict(id=country,code=code.upper(),periods=periods))
for tab,en,tr in [('weapons','British Weapons','Britanya Silahları'),('uniforms','British Military Uniforms','Britanya Askerî Üniformaları'),('equipment','British Military Equipment','Britanya Askerî Teçhizatı'),('civilian','British Civilian Clothing','Britanya Sivil Giysileri'),('commonwealth','Commonwealth Equipment','İngiliz Milletler Topluluğu Teçhizatı')]:
    key('itemGroup.'+ns+'.gb_'+tab,en,tr)
key('hna.equipment.function.bayonet','Bayonet • melee','Süngü • yakın dövüş')
ledger=read(h/'id_ledger.json')
defs={};groups={};plans={}
review=Path('build/gb-review')
def add(i,c,gate,group,category,behavior,g,en,tr,de,dt,ref,base=None):
    uid='gb_'+i
    assert uid not in defs
    until='1947-08-14' if c=='in' else '1944-12-03' if i in ('home','home_guard') else '1949-01-31' if i.startswith('waaf') or i.startswith('ats') or i=='territorial' else None
    availability=dict(introduced=gate,periods=[pid for pid,start,end,*_ in dates if end>=gate and (not until or until>=start)],note=de)
    if until:availability['retired']=until
    if c=='uk' and (group!='loadouts' or i in ['line36','line39','line44','line49','winter','tank_crew','air_crew','sea_crew','med','desert_patrol']):
        g['shared_issue']=True
        if group=='civilian' or i in 'trousers boots shoes battle_legs gaiters shorts webbing flask pack pouches medical light_ammo rifle_ammo support_ammo'.split():
            g['shared_production']=True
    d=dict(id=uid,country=profiles[c][0],category=category,behavior=behavior,historical_name=en,availability=availability,gameplay=g,
        references=[refs[ref]],integrations=['hnc_calendar','workers' if group=='civilian' else 'recruits'])
    defs[uid]=d;groups.setdefault(group,[]).append(d)
    k=('hna.loadout.' if group=='loadouts' else 'item.'+ns+'.')+uid
    key(k,en,tr);key(k+'.desc',de,dt)
    if group=='loadouts':return
    g['british_tab']='commonwealth' if c!='uk' else 'equipment' if i in ('mask','chute','mae_west','navy_vest','goggles','flight_helmet','type_c') else group
    if uid not in ledger['ids']:ledger['ids'].append(uid)
    wear=behavior=='clothing'
    model=d['model']=dict(model=('geo/armor/' if wear else 'geo/item/')+uid+'.geo.json',texture=('textures/models/armor/' if wear else 'textures/item/model/')+uid+'.png',blockbench=f'art/blockbench/british/{uid}.bbmodel')
    bb=read(Path(model['blockbench']))
    assert bb['name']==uid
    (a/model['texture']).write_bytes(base64.b64decode(bb['textures'][0]['source'].split(',')[1]))
    if wear:
        icon=review/(uid+'.icon')
        if icon.exists():(a/f'textures/item/{uid}.png').write_bytes(base64.b64decode(icon.read_text().split(',')[1]))
        assert (a/f'textures/item/{uid}.png').is_file()
        view=dict(parent='minecraft:item/generated',textures={'layer0':ns+':item/'+uid})
    else:
        model['animation']='animations/item/'+uid+'.animation.json'
        view=read(a/f'models/item/de_{base}.json')
        assert view['parent']=='builtin/entity'
        if group=='weapons':
            scale={'pistol':1.34,'rifle':.62,'smg':.79,'mg':.59,'launcher':.64,'grenade':1.65}[g['type']]
            view['display']['gui']['scale']=[scale]*3
        for hand in ('righthand','lefthand'):
            first=view['display']['firstperson_'+hand]
            if group=='weapons' and g['type']!='grenade':
                small=g['type']=='pistol'
                if not small:
                    # Bring the long arm's wrist down to the hand and move the stock off the shoulder.
                    view['display']['thirdperson_'+hand]['translation']=[0,-.53,-1.75 if g['type']=='rifle' else -.69]
                first['translation']=[-3.3,5.25 if small else 5.0,-1.1]
                first['rotation']=[0,77,-2]
                first['scale']=[.85 if small else .94]*3
            else:
                first['translation']=[-3.2,5.25,-1.35]
                first['scale']=[.74 if group=='weapons' else .6]*3
                if group=='equipment':
                    first['rotation']=[0,158,0]
            # ItemTransform mirrors y and z rotations when rendering in the left hand.
            view['display']['thirdperson_'+hand]['rotation']=view['display']['thirdperson_righthand']['rotation']
    save(a/f'models/item/{uid}.json',view)
    if i not in ['patchett','thompson','p14']:plans[uid]='TEXTILE' if wear else 'MILITARY'
for line in lines('weapons'):
    name,tr,de,dt=line.split('|')
    i,c,gate,t,ref,en=name.split(' ',5)
    if t=='grenade':
        g=dict(type=t,stack=4,sound='grenade.throw',power=1.25 if i=='mills' else .9,fuse=56,interval=34)
    else:
        cap,damage,delay,reach,reload,kick={'pistol':(7,6,9,42,28,1.1),'rifle':(8,12,20,91,48,3.7),'smg':(24,5,3,52,38,1.2),'mg':(36,7,4,78,78,2.7),'launcher':(1,9,32,46,65,4.3)}[t]
        ammo='support' if i in ('boys','piat') else 'light' if t in ('pistol','smg') else 'rifle'
        g=dict(type=t,ammo='gb_'+ammo+'_ammo',magazine=cap,damage=damage,interval=delay,range=reach,reload_ticks=reload,recoil=kick,trail=True,durability=850,
            sound='shot.gb_'+t,reload_sound='reload.'+dict(pistol='pistol',rifle='bolt',mg='belt').get(t,'magazine'),spread=4,aim_spread=.38 if t=='rifle' else 1.09,automatic=t in ('smg','mg'))
        if i.startswith('hp_'):g.update(magazine=12,reload_ticks=24)
        if i=='no4t':g.update(zoom=.39,aim_spread=.17,interval=25)
        if i=='boys':g.update(damage=16,magazine=4,interval=32,recoil=5)
        if i=='piat':g.update(power=1.65)
        if i=='patchett':g.update(production_status='prototype')
        if i in ('p14','thompson','hp_uk'):g.update(imported=True,origin_country='canada' if i=='hp_uk' else 'united_states')
    add(i,c,gate,'weapons','weapon','firearm',g,en,tr,de,dt,ref,'luger_p08' if t=='pistol' else 'stick_grenade' if t=='grenade' else 'kar98k')
gear={d['id'][3:]:d['gameplay'] for d in read(h/'content/germany/equipment.json')['items']}
functions={'storage':('Canvas storage for carried supplies.','Malzeme taşımak için kanvas bölme.'),'ammunition':('Abstract inventory supply for the British collection.','Britanya koleksiyonu için kurgusal mühimmat.'),'medical_kit':('Field dressings for first aid.','İlk yardım için sahra sargısı.'),'field_telephone':('Portable wireless on the national field network.','Ulusal saha ağına bağlı taşınabilir telsiz.'),'shovel':('General Service pattern for digging.','Kazı işleri için hizmet tipi alet.'),'binoculars':('Optical aid for observation.','Gözlem için optik araç.'),'canteen':('Water bottle with felt cover.','Keçe kılıflı su matarası.'),'bayonet':('Separate melee item, carried with the infantry kit.','Piyade setinde taşınan ayrı yakın dövüş eşyası.')}
for line in lines('equipment'):
    name,tr=line.split('|')
    i,gate,base,ref,en=name.split(' ',4)
    g=dict(function='ammunition',stack=64) if base=='ammo' else dict(function='bayonet',durability=230,attack_bonus=2,attack_speed=-2.3) if base=='bayonet' else gear[base].copy()
    add(i,'uk',gate,'equipment','equipment','equipment',g,en,tr,*functions[g['function']],ref,base if base in gear else 'field_spade' if base=='bayonet' else 'canteen')
for line in lines('clothing'):
    if ' ' not in line:
        civil=line.startswith('civil_');slot=line.removeprefix('civil_');continue
    name,tr=line.split('|')
    i,c,gate,m,t,p,ref,en=name.split(' ',7)
    helmet=p in ['dish','para','turtle','phones','flying','lamp']
    cat=('industrial_clothing' if i in 'factory miner miner_cap worker_cap builder work_boots work_legs dock railway rail_cap fisher'.split() else 'civilian_clothing') if civil else ('helmet' if helmet else 'hat') if slot=='head' else 'uniform'
    g=dict(slot=slot,protection=0 if civil else 2 if helmet or slot=='chest' else 1,durability=215,equip_sound='leather',repair_item='minecraft:leather')
    if civil:de,dt='Work and everyday wear. Does not alter employment.','İş ve günlük giyim. Mesleği değiştirmez.'
    elif c!='uk':de,dt=profiles[c][3:]
    elif i in ('mask','mae_west','navy_vest','chute','goggles'):de,dt='Worn as clothing. No special survival effect.','Giysi olarak takılır. Özel hayatta kalma etkisi yoktur.'
    elif p in ('denison','smock','battle','austerity','engineer','artillery','marine','commando'):de,dt='Field blouse with Pattern 1937 braces and basic pouches.','1937 tipi askı ve keseli sahra ceketi.'
    elif i in ('home','ats','ats_cap','ats_skirt','waaf','waaf_skirt'):de,dt='Wartime auxiliary issue with a limited service period.','Sınırlı hizmet dönemine ait yardımcı birlik giysisi.'
    else:de,dt='British service dress. Insignia confer no authority.','Britanya hizmet giysisi. Rütbe işaretleri yetki vermez.'
    add(i,c,gate,'civilian' if civil else 'uniforms',cat,'clothing',g,en,tr,de,dt,ref)
for line in lines('loadouts'):
    spec,en,tr=line.split('|')
    i,c,role,head,chest,legs,feet,weapon,*extra=spec.split()
    g=dict(role=role,head='gb_'+head,chest='gb_'+chest,legs='gb_'+legs,feet='gb_'+feet)
    supplies=[dict(id='gb_'+x,count=1) for x in extra]
    if weapon!='-':
        g['mainhand']='gb_'+weapon
        gun=defs[g['mainhand']]['gameplay']
        supplies.append(dict(id=gun['ammo'],count=min(64,gun['magazine']*2)))
    gate=max(defs[x]['availability']['introduced'] for x in list(g.values())[1:]+[s['id'] for s in supplies])
    g['supplies']=supplies
    add(i,c,gate,'loadouts','military_loadout','loadout',g,en,tr,'Supplied from inventory.','Envanterden verilir.',next(k for k,v in refs.items() if v==defs[g['chest']]['references'][0]))
assert len(plans)+3==len(list(rows()))
for group,items in groups.items():save(h/f'content/united_kingdom/{group}.json',dict(items=items))
for code,data in langs.items():save(a/f'lang/{code}.json',data)
save(h/'id_ledger.json',ledger)
recipe=here/'production.json'
if not recipe.exists():
    pairs={}
    fittings='iron_sheet copper_sheet precision_mechanism sturdy_sheet electron_tube shaft brass_sheet golden_sheet cogwheel large_cogwheel'.split()
    textiles='magenta_carpet pink_carpet light_blue_carpet white_banner gray_banner green_banner blue_banner brown_banner black_banner yellow_banner red_banner'.split()
    military='iron_bars iron_trapdoor oak_planks spruce_planks dark_oak_planks'.split()
    for sector,bases in [('MILITARY',military),('TEXTILE',textiles)]:
        for n,uid in enumerate(k for k,v in plans.items() if v==sector):
            pairs[uid]=[bases[n//len(fittings)],fittings[n%len(fittings)],sector]
    save(recipe,pairs)
pairs=read(recipe)
assert set(pairs)==set(plans)
java=Path('src/main/java/dev/zeorez/historicalnationsarsenal/industry/ProductionPlan.java')
src=java.read_text('utf8')
start='        // British and Commonwealth issue\n'
end='        // End British issue\n'
if start in src:src=src.split(start)[0]+src.split(end)[1]
block=start+''.join(f'        register("minecraft:{b}", "create:{f}", "{uid}", "{s}");\n' for uid,(b,f,s) in pairs.items())+end
anchor='        ALL = List.copyOf'
src=src.replace(anchor,block+anchor)
java.write_text(re.sub('int EXPECTED = [0-9]+;',f'int EXPECTED = {451+len(pairs)};',src),'utf8')
print({k:len(v) for k,v in groups.items()})
