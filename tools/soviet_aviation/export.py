"""Package the Blockbench Soviet fleet: OBJ, texture, icon, handling, airframe, catalogue, recipes and language.

Run from the repository root after build_models.mjs, contact.py and audit_geometry.py. Safe to repeat.
"""
from __future__ import annotations
import base64, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse
import numpy as np
sys.path[:0] = ['tools', 'tools/soviet_aviation']
from bb_vehicle import merge_export
from roster import roster

MAIN, AIR = Path('src/main/resources'), Path('src/aviation/resources')
ART = AIR/'assets/hna_aviation'
ASSETS = MAIN/'assets/historical_nations_arsenal'
DATA = AIR/'data/hna_aviation/aircraft'
PLAN = Path('src/main/java/dev/zeorez/historicalnationsarsenal/industry/ProductionPlan.java')
BUILD = Path('build/su_aviation')
read = lambda p: json.loads(p.read_text(encoding='utf8'))
tuned = json.loads(Path('tools/soviet_aviation/seats.json').read_text())
def save(p, d): p.write_text(json.dumps(d, indent=2, ensure_ascii=False)+'\n', encoding='utf8', newline='\n')

SLOTS = read(DATA/'de_bf109_e.json')['inventorySlots']
def slots(s):
    """Hold size follows the airframe: fighters 12, bombers and the An-2 16, large freighters 32 cargo slots."""
    out = json.loads(json.dumps(SLOTS))
    hold = next(x for x in out if x['type'] == 'inventory')
    if s['subtab'] == 'transport':
        hold.update(rows=4)
        if s['span'] > 20: out.append(dict(type='inventory', x=186, y=18, cols=4, rows=4, boxed=True))
    elif s['span'] > 18: hold.update(cols=4, rows=4)
    return out


def handling(s, k):
    W, E, jet = s['span'], s['engines'], s['jet']
    speed = .063 if jet else .052 if s['subtab'] == 'fighters' else .044 if W < 19 else .041
    if s['id'] in ('su_mig15', 'su_mig15bis', 'su_la15'): speed += .003
    if s['arch'] in ('gull_biplane', 'parasol_biplane', 'open_mono_trainer'): speed -= .007
    drag = 1 if not s['seaplane'] else 1.12
    return dict(fuel=round(.89+.058*W+.15*E+(.35 if jet else 0), 3), yawSpeed=round(5.7-.078*W-.006*k, 3),
        pitchSpeed=round(4.7-.05*W-.007*k, 3), engineSpeed=round(speed*drag-W*.00029+k*.00004, 5), pushSpeed=.024,
        glideFactor=.053, driftDrag=.015, lift=round(.117+W*.001+(.012 if 'biplane' in s['arch'] else 0), 4),
        rollFactor=round(47-W*.56, 2), groundPitch=s['pitch'], wind=round(max(.006, .03-W*.0006), 4),
        mass=round(1.23+W*.071+E*.12, 3))


def shapes(s):
    W, L, B, Y, N, A, C, T, S = (s[a] for a in ('span','length','body','y','nose','wing_y','root_chord','tip_chord','sweep'))
    out = []
    def add(*v): out.append(dict(zip(('x','y','z','width','height'), [round(float(a), 4) for a in v])))
    for z in np.arange(N-L+.65, N-.3, min(1.0, B)):
        add(0, Y+B*.10*max(0, -z/L), z, min(B, 2.8), min(B*1.02, 3))
    root = .85 if s['arch'] == 'swept_jet' else .35 if s['jet'] else .45 if s['subtab'] == 'transport' else -.32
    bi = s['arch'] in ('gull_biplane', 'parasol_biplane')
    for x in np.arange(.5, W/2, .99):
        u = x*2/W
        y = Y+A+(-u*W*.036 if s['id'] == 'su_la15' else u*W*.026)
        if bi: y = Y-B*.32+u*.18
        for side in (-1, 1):
            if not bi or u < .8: add(x*side, y, root-S*u, 1.04, max(.19, .125*(C+(T-C)*u)))
            if bi: add(x*side, y+(1.95 if s['id'] == 'su_an2' else 1.6), root+.34-S*u, 1.04, .19)
    return out


EXTRA = {
 'hna.flight.hull': ('Boat hull', 'Tekne gövde'),
 'hna.flight.controls_tip': ('Space/Shift throttle · W/S pitch · A/D turn · fire key: guns', 'Boşluk/Shift gaz · W/S yunuslama · A/D dönüş · ateş tuşu: silahlar'),
 'hna.flight.seaplane_space': ('Assemble in a clear hangar, or on an iron block at the quay facing deep open water: %s × %s, %s blocks of clear air.',
                               'Boş bir hangarda veya rıhtımda derin açık suya bakan demir blok üzerinde kurun: %s × %s, üstte %s blok açıklık.'),
 'hna.flight.status.prototype': ('Experimental prototype · no serial production before 1951', 'Deneysel prototip · 1951 öncesinde seri üretim yok'),
 'hna.flight.status.imported': ('Lend-Lease import · domestic production needs a licence', 'Ödünç Verme-Kiralama ithalatı · yerli üretim lisans ister'),
 'hna.flight.status.postwar': ('Postwar aircraft', 'Savaş sonrası uçak'),
 'hna.flight.sub.cockpit': ('Cockpit control clicks', 'Kokpit kumandası tıklar'),
 'hna.flight.sub.fire': ('Aircraft guns fire', 'Uçak silahları ateşlenir'),
 'hna.flight.sub.gear': ('Landing gear moves', 'İniş takımı hareket eder'),
 'hna.flight.sub.splash': ('Hull meets the water', 'Tekne suya oturur'),
 'hna.flight.sub.start': ('Aircraft engine starts', 'Uçak motoru çalışır'),
 'hna.flight.sub.stop': ('Aircraft engine stops', 'Uçak motoru durur'),
 'hna.flight.sub.touchdown': ('Wheels touch down', 'Tekerlekler piste değer'),
 'hna.flight.sub.wind': ('Wind rushes past', 'Rüzgâr uğuldar'),
}
TABS = dict(fighters=('Soviet Fighters', 'Sovyet Avcı Uçakları'), bombers=('Soviet Bombers & Attack Aircraft', 'Sovyet Bombardıman ve Taarruz Uçakları'),
            transport=('Soviet Transport & Civilian Aircraft', 'Sovyet Nakliye ve Sivil Uçakları'),
            training=('Soviet Training & Reconnaissance Aircraft', 'Sovyet Eğitim ve Keşif Uçakları'),
            maritime=('Soviet Maritime Aircraft', 'Sovyet Deniz Uçakları'), jets=('Soviet Jet Aircraft', 'Sovyet Jet Uçakları'))


def main():
    fleet = roster()
    frames = [f for f in read(AIR/'airframes.json') if f['id'].startswith('de_')]
    ledger = read(MAIN/'hna/id_ledger.json')
    lang = [read(ASSETS/f'lang/{c}.json') for c in ('en_us', 'tr_tr')]
    items, recipes, icons, rows = [], [], [], []
    for k, s in enumerate(fleet):
        i = s['id']
        source, raw = Path(f'art/blockbench/vehicles/{i}.bbmodel'), BUILD/f'{i}.raw.obj'
        bb, meta = read(source), read(BUILD/f'{i}.meta.json')
        obj, tex = ART/f'models/entity/{i}.obj', ART/f'textures/entity/{i}.png'
        merge_export(dict(bb=source, obj=obj), raw, s)
        # Glazing is drawn last so the cockpit and cabin stay visible through it.
        head, *parts = re.split(r'(?m)^(?=o )', obj.read_text(encoding='utf8'))
        parts.sort(key=lambda t: t.startswith('o glass\n'))
        obj.write_text(head+''.join(parts), encoding='utf8', newline='\n')
        groups = [t[2:t.index('\n')] for t in parts]
        need = {'aileronL', 'aileronR', 'elevator', 'glass', 'stick', 'throttle'}
        if not s['seaplane'] or s['amphibian']: need |= {'gearL', 'gearR', 'gearC'}
        assert need <= set(groups) and groups[-1] == 'glass', (i, need-set(groups), groups)
        assert sum(g.startswith('prop') for g in groups) == (s['engines'] if s['blades'] else 0), i
        tex.write_bytes(base64.b64decode(bb['textures'][0]['source'].split(',')[1]))
        icons.append([sys.executable, '-I', 'tools/obj_icon.py', str(ASSETS/f'textures/item/{i}.png'), str(obj), str(tex)])
        (ASSETS/f'models/item/{i}.json').write_text((ASSETS/'models/item/de_fi156.json').read_text().replace('de_fi156', i), newline='\n')
        P = np.array([list(map(float, l.split()[1:])) for l in head.splitlines() if l.startswith('v ')])
        size = np.ptp(P, axis=0)
        rows.append(f"| {s['name']} | {len(bb['elements'])} | {size[0]:.2f} × {size[2]:.2f} | {s['seats']} | {i}.bbmodel |")
        pivots = {g['name']: [round(a*b/16, 5) for a, b in zip(g['origin'], (-1, 1, -1))] for g in bb['groups'] if any(g['origin'])}
        assert set(pivots) <= set(groups), (i, set(pivots)-set(groups))
        frames.append(dict(id=i, span=s['span'], length=s['length'], height=s['height'], body=s['body'], y=s['y'], nose=s['nose'],
            pitch=s['pitch'], seats=s['seats'], fixed=s['fixed'], armed=s['armed'], jet=s['jet'], seaplane=s['seaplane'],
            amphibian=s['amphibian'], engines=s['engines'], crewRoles=s['roles'], muzzles=meta['muzzles'],
            exhausts=[[round(a, 3) for a in e] for e in meta['exhausts']], gunSound=s['gun_sound'] or None, pivots=pivots))
        # view.py measures the shift that clears the pilot's view. The copilot sits beside the pilot and moves along.
        up, ahead = tuned.get(i, (0, 0)); first = meta['seats'][0]
        seats = [dict(x=p[0], y=round(p[1]+up, 4), z=round(p[2]+ahead, 4)) if abs(p[1]-first[1]) < .1 and abs(p[2]-first[2]) < .2 else dict(zip('xyz', p)) for p in meta['seats']]
        save(DATA/f'{i}.json', dict(properties=handling(s, k), inventorySlots=slots(s), weaponMounts=[],
            passengerPositions=[seats[:j+1] for j in range(len(seats))], boundingBoxes=shapes(s)))
        play = dict(sector=s['sector'], subtab=s['subtab'], production_status=s['status'], length_m=s['length'], width_m=s['span'],
                    height_m=s['height'], seats=s['seats'])
        if s['armed']: play.update(air_damage=s['air_damage'], air_reload=s['air_reload'])
        if s['seaplane']: play['seaplane'] = True
        if s.get('imported'): play.update(imported=True, origin_country=s['origin_country'])
        items.append(dict(id=i, country='soviet_union', category='aircraft', behavior='ia_aircraft', historical_name=s['historical_name'],
            availability=dict(introduced=s['introduced'], periods=s['periods']), gameplay=play,
            integrations=['immersive_aircraft', 'hnc_calendar'],
            references=[dict(title=s['name'], institution=urlparse(u).netloc, url=u) for u in dict.fromkeys(s['urls'])],
            model=dict(model=f'models/item/{i}.json', texture=f'textures/item/{i}.png', blockbench=str(source).replace('\\', '/'))))
        if s['recipe']: recipes.append('        register("%s", "%s", "%s", "%s");' % (*s['recipe'], i, s['sector']))
        if i not in ledger['ids']: ledger['ids'].append(i)
        for tr, d in enumerate(lang):
            name, key = s['tr_name' if tr else 'name'], 'item.historical_nations_arsenal.'+i
            d[key] = name+(' montaj kiti' if tr else ' assembly kit')
            d[key+'.desc'] = s['tr_desc' if tr else 'en_desc']+((f" {s['seats']} koltuk, "+f"{s['span']:g}".replace('.', ',')+' m kanat açıklığı.') if tr else f" {s['seats']} seat{'s' if s['seats'] > 1 else ''}, {s['span']:g} m wingspan.")
            d['entity.hna_aviation.'+i] = name
    for tr, d in enumerate(lang):
        for key, v in EXTRA.items(): d[key] = v[tr]
        for t, v in TABS.items(): d['itemGroup.historical_nations_arsenal.su_aviation_'+t] = v[tr]
        save(ASSETS/f"lang/{('en_us', 'tr_tr')[tr]}.json", d)
    save(AIR/'airframes.json', frames)
    save(MAIN/'hna/content/soviet_union/aircraft.json', dict(items=items))
    save(MAIN/'hna/id_ledger.json', ledger)
    src = PLAN.read_bytes().decode('utf8'); nl = '\r\n' if '\r\n' in src else '\n'; src = src.replace('\r\n', '\n')
    src = re.sub(r'        // Soviet aviation \(0\.12\.0 Phase IV\)\n(        register\(.*\n)+', '', src)
    src = src.replace('        ALL = List.copyOf', '        // Soviet aviation (0.12.0 Phase IV)\n'+'\n'.join(recipes)+'\n        ALL = List.copyOf')
    src = re.sub(r'EXPECTED = \d+', f'EXPECTED = {349+len(recipes)}', src)
    PLAN.write_bytes(src.replace('\n', nl).encode('utf8'))
    (BUILD/'inventory.md').write_text('\n'.join(rows)+'\n', encoding='utf8')
    if '--no-icons' not in sys.argv:
        with ThreadPoolExecutor(10) as ex: list(ex.map(lambda c: subprocess.run(c, check=True), icons))
    print(len(fleet), 'aircraft,', len(recipes), 'recipes,', len(lang[0]), 'keys', set(lang[0]) ^ set(lang[1]) or '')


if __name__ == '__main__':
    main()
