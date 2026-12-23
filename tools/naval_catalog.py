"""Keep the HNC industrial catalog and stable registry IDs in sync with the hull library."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HNA=ROOT/'src/main/resources/hna'
names={
    'harbour_tug':('Steam harbour tug','Buharlı liman römorkörü'),
    'z1_1934':('Z1 Leberecht Maass','Z1 Leberecht Maass'),
    'z17_1936':('Z17 Diether von Roeder','Z17 Diether von Roeder'),
    'z23_1936a':('Z23 Type 1936A','Z23 Tip 1936A'),
    't22_1939':('T22 fleet torpedo boat','T22 filo torpido botu'),
    's100':('S-100 Schnellboot','S-100 hücumbotu'),
    'm1935':('Type 1935 minesweeper','Tip 1935 mayın tarama gemisi'),
    'vorpostenboot':('Coastal patrol trawler','Kıyı devriye trol gemisi'),
    'trawler':('Fishing trawler','Balıkçı trol teknesi'),
    'ferry':('Passenger ferry','Yolcu vapuru'),
    'cargo_steamer':('Cargo steamer','Buharlı yük gemisi'),
    'tanker':('Oil tanker','Petrol tankeri'),
    'transport':('Transport lighter','Nakliye mavnası'),
    'hansa_a':('Hansa A freighter','Hansa A yük gemisi'),
    'coaster':('Postwar coaster','Savaş sonrası koster'),
}
for name in ['Bismarck','Tirpitz','Scharnhorst','Gneisenau','Prinz Eugen','Admiral Hipper','Admiral Graf Spee',
             'Deutschland','Nürnberg','Leipzig','SS Bremen','SS Europa']:
    names[name.lower().replace('ss ','').replace('ü','ue').replace(' ','_')]=(name,name)
for variant in ('IIB','VIIC','IXC','XXI','XXIII'):
    names['uboot_'+variant.lower()]=('Type '+variant+' U-boat','Tip '+variant+' denizaltı')

def source(key,civil):
    if key.startswith('uboot_'):
        return ('U-boat types','https://uboat.net/types/'+key[6:]+'.htm')
    if key in ('bremen','europa'):
        return ('Royal Museums Greenwich','https://www.rmg.co.uk/collections/objects/rmgc-object-68739')
    if key=='hansa_a':
        return ('Hansa Bauprogramm','https://codenames.info/operation/hansa-bauprogramm/')
    if civil:
        return ('Maritime collection, general context','https://www.dsm.museum/')
    sub={'z17_1936':'destroyer/zerstorer1936','z23_1936a':'destroyer/zerstorer1936a/z23',
         't22_1939':'torpedoboats/flottentorpedoboot1939/t22','s100':'fastattack/schnellboot1940',
         'm1935':'minehunter/mboot35','vorpostenboot':'misc/vorpostenboot','z1_1934':'destroyer',
         'admiral_hipper':'heavycruiser','prinz_eugen':'heavycruiser','admiral_graf_spee':'panzerschiffe',
         'deutschland':'panzerschiffe','leipzig':'lightcruiser','nuernberg':'lightcruiser'}
    return ('German Naval History','https://www.german-navy.de/kriegsmarine/ships/'+sub.get(key,'battleships/'+key)+'/index.html')

def generate():
    items=[]
    ledger=HNA/'id_ledger.json'
    ids=json.loads(ledger.read_text())
    for h in json.loads((HNA/'naval/hulls.json').read_text())['hulls']:
        ship=h['id']
        if not ship.startswith('de_'): continue        # the Soviet fleet has its own register: tools/soviet_naval/roster.py
        key=ship[3:]
        kit=ship+'_kit'
        civil=h['category']=='civilian'
        y=h['year']
        end={'bremen':'1941','europa':'1945','bismarck':'1941','tirpitz':'1944','scharnhorst':'1943',
             'admiral_graf_spee':'1939','z1_1934':'1940','z17_1936':'1940','t22_1939':'1944'}.get(key,'1950' if civil else '1945-05-08')
        periods=[k for k,start,stop in [('prewar',1936,1939),('wartime',1939,1945),('occupation',1945,1949),('two_states',1949,1950)]
                 if y<=stop and int(end[:4])>=start and (start<1945 or end=='1950')]
        ref,url=source(key,civil)
        items.append(dict(id=kit,country='germany',category='naval_vehicle',behavior='naval',historical_name=names[key][0],
             availability=dict(introduced=str(y),retired=end,periods=periods,note='Scenario production window. Pre-1936 designs begin at scenario start. Generic merchant hulls represent period roles.'),
             gameplay=dict(sector='TRANSPORT' if civil else 'MILITARY'),integrations=['hnc_calendar'],
             references=[dict(title=ref,url=url)],model=dict(model=f'models/item/{kit}.json',
             texture=f'textures/item/{kit}.png',blockbench=f'art/blockbench/naval/{ship}.bbmodel')))
        if kit not in ids['ids']: ids['ids'].append(kit)
    for p,data in [(ledger,ids),(HNA/'content/germany/naval.json',dict(items=items))]:
        p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

if __name__=='__main__': generate()
