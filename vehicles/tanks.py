"""German tanks after the Tiger I. Run after armor.py and halftrack.py.

Shared numbers (turret, gun, seats, armour, tracks) come from src/main/resources/hna/armour/tanks.json, which TankSpecs.java
reads too, so the gun line and the seats the combat code looks for always match the MTS definition. Animation pivots of
the hatch, the loader door and every wheel come from the Blockbench MCP project itself. Usage: python vehicles/tanks.py [id ...]
"""
import json, shutil, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / 'tools'), str(root / 'vehicles'), str(root / 'vehicles/defs')]
from bb_vehicle import merge_export, paths
from gen_pack import A, HA, HNA, RES, write, item_model, render_icon, kit, link_engines
from common import seat, engine, body, wheels, crate, ref


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


SPECS = {t['id']: t for t in read(RES / 'hna/armour/tanks.json')['tanks']}
CONTACT = 'de_track_contact'   # written by armor.py: an invisible ground wheel 0.9 m high

# Per-tank MTS and catalogue data that the combat code does not need.
META = {
    'de_pz_iv_h': dict(
        title=['Panzer IV Ausf. H medium tank', 'Panzer IV Ausf. H orta tankı'],
        desc=['Five seats. Long 7.5 cm gun, side skirts. Gunner left of the gun, loader right, commander under the cupola. '
              'Load shells and rifle rounds into the engine-deck rack.',
              'Beş kişilik. Uzun 7,5 cm top ve yan zırh plakaları. Nişancı topun solunda, doldurucu sağında, komutan kupolanın '
              'altında. Top ve tüfek mühimmatını motor güvertesindeki bölmeye koyun.'],
        historical='Panzerkampfwagen IV Ausf. H (Sd.Kfz. 161/2)', introduced='1943-04',
        note='Ausf. H with Schürzen and Dunkelgelb factory finish. Fictional gameplay armour values.',
        size=(7.36, 3.23, 2.68), mass=3700, axle=11, fuel=90000,
        engine=('Maybach HL 120 power unit', 'Maybach HL 120 motoru', dict(starterPower=60, maxRPM=3000, fuelConsumption=2.0)),
        driver=[(.5, 1.85), (-.5, 1.85)], seatY=.62, turretSeatY=.95, crate=[0, 1.45, -1.25], enginePos=[0, 1.1, -1.95],
        contact=dict(x=1.24, axles=[1.9, .62, -.62, -1.8]),
        hull=[(0, 1.05, z, 1.96, 1.3) for z in (-1.95, 0, 1.95)] + [(x, 1.42, z, .6, .48) for x in (-1.3, 1.3) for z in (-2.1, -1.05, 0, 1.05, 2.1)],
        turretBox=(1.7, .66), recoil=.26,
        refs=[('Panzerkampfwagen IV', 'Wikipedia (de)', 'https://de.wikipedia.org/wiki/Panzerkampfwagen_IV'),
              ('Panzer IV', 'Wikipedia', 'https://en.wikipedia.org/wiki/Panzer_IV')]),
    'de_panther_g': dict(
        title=['Panther Ausf. G medium tank', 'Panther Ausf. G orta tankı'],
        desc=['Five seats. Long 7.5 cm KwK 42, sloped armour and interleaved road wheels. Gunner left of the gun, loader right, '
              'commander under the cupola. Load shells and rifle rounds into the engine-deck rack.',
              'Beş kişilik. Uzun 7,5 cm KwK 42 top, eğimli zırh ve iç içe geçen yol tekerlekleri. Nişancı topun solunda, '
              'doldurucu sağında, komutan kupolanın altında. Top ve tüfek mühimmatını motor güvertesindeki bölmeye koyun.'],
        historical='Panzerkampfwagen V Panther Ausf. G (Sd.Kfz. 171)', introduced='1944-03',
        note='Ausf. G with chin mantlet and side skirts. Fictional gameplay armour values.',
        size=(8.66, 3.44, 2.98), mass=4700, axle=11.5, fuel=110000,
        engine=('Maybach HL 230 power unit', 'Maybach HL 230 motoru', dict(starterPower=75, maxRPM=3000, fuelConsumption=2.6)),
        driver=[(.6, 2.2), (-.6, 2.2)], seatY=.62, turretSeatY=.95, crate=[0, 1.7, -2.0], enginePos=[0, 1.2, -2.0],
        contact=dict(x=1.33, axles=[2.3, .8, -.8, -2.3]),
        hull=[(0, 1.2, z, 2.0, 1.4) for z in (-2.4, -.8, .8, 2.4)] + [(x, 1.58, z, .62, .56) for x in (-1.38, 1.38) for z in (-2.5, -1.25, 0, 1.25, 2.5)],
        turretBox=(1.9, .82), recoil=.3,
        refs=[('Panzerkampfwagen V Panther', 'Wikipedia (de)', 'https://de.wikipedia.org/wiki/Panzerkampfwagen_V_Panther'),
              ('Panther tank', 'Wikipedia', 'https://en.wikipedia.org/wiki/Panther_tank')]),
    'de_tiger_ii': dict(
        title=['Tiger II heavy tank', 'Tiger II ağır tankı'],
        desc=['Five seats. 8.8 cm KwK 43 and the Henschel turret: the heaviest armour, the slowest traverse. Gunner left of the gun, '
              'loader right, commander under the cupola. Load shells and rifle rounds into the engine-deck rack.',
              'Beş kişilik. 8,8 cm KwK 43 ve Henschel tareti: en kalın zırh, en yavaş taret dönüşü. Nişancı topun solunda, doldurucu '
              'sağında, komutan kupolanın altında. Top ve tüfek mühimmatını motor güvertesindeki bölmeye koyun.'],
        historical='Panzerkampfwagen VI Tiger Ausf. B (Sd.Kfz. 182)', introduced='1944-06',
        note='Production (Henschel) turret. Fictional gameplay armour values.',
        size=(10.5, 3.77, 3.09), mass=6000, axle=12.5, fuel=120000,
        engine=('Maybach HL 230 power unit', 'Maybach HL 230 motoru', dict(starterPower=80, maxRPM=3000, fuelConsumption=3.0)),
        driver=[(.62, 2.35), (-.62, 2.35)], seatY=.62, turretSeatY=1.05, crate=[0, 1.85, -2.2], enginePos=[0, 1.3, -2.2],
        contact=dict(x=1.47, axles=[2.7, .9, -.9, -2.7]),
        hull=[(0, 1.25, z, 2.1, 1.5) for z in (-2.7, -.9, .9, 2.7)] + [(x, 1.7, z, .7, .6) for x in (-1.5, 1.5) for z in (-2.8, -1.4, 0, 1.4, 2.8)],
        turretBox=(2.1, .82), recoil=.34,
        refs=[('Tiger II', 'Wikipedia (de)', 'https://de.wikipedia.org/wiki/Tiger_II'),
              ('Tiger II', 'Wikipedia', 'https://en.wikipedia.org/wiki/Tiger_II')]),
    'de_pz_iii_m': dict(
        title=['Panzer III Ausf. M medium tank', 'Panzer III Ausf. M orta tankı'],
        desc=['Five seats. 5 cm KwK 39 L/60, side skirts and a deep-wading hull. Gunner left of the gun, loader right, commander under '
              'the cupola. Load shells and rifle rounds into the engine-deck rack.',
              'Beş kişilik. 5 cm KwK 39 L/60 top, yan zırh plakaları ve derin su geçiş gövdesi. Nişancı topun solunda, doldurucu '
              'sağında, komutan kupolanın altında. Top ve tüfek mühimmatını motor güvertesindeki bölmeye koyun.'],
        historical='Panzerkampfwagen III Ausf. M (Sd.Kfz. 141/1)', introduced='1942-10',
        note='Ausf. M with Schürzen. Fictional gameplay armour values.',
        size=(6.73, 3.19, 2.5), mass=2900, axle=10, fuel=80000,
        engine=('Maybach HL 120 power unit', 'Maybach HL 120 motoru', dict(starterPower=60, maxRPM=3000, fuelConsumption=1.9)),
        driver=[(.45, 1.6), (-.45, 1.6)], seatY=.62, turretSeatY=.9, crate=[0, 1.4, -1.5], enginePos=[0, 1.0, -1.7],
        contact=dict(x=1.25, axles=[1.7, .55, -.55, -1.7]),
        hull=[(0, 1.0, z, 1.9, 1.2) for z in (-1.7, 0, 1.7)] + [(x, 1.36, z, .45, .55) for x in (-1.25, 1.25) for z in (-2.1, -1.05, 0, 1.05, 2.1)],
        turretBox=(1.6, .6), recoil=.2,
        refs=[('Panzerkampfwagen III', 'Wikipedia (de)', 'https://de.wikipedia.org/wiki/Panzerkampfwagen_III'),
              ('Panzer III', 'Wikipedia', 'https://en.wikipedia.org/wiki/Panzer_III')]),
    'de_stug_iii_g': dict(
        title=['StuG III Ausf. G assault gun', 'StuG III Ausf. G taarruz topu'],
        desc=['Four seats. 7.5 cm StuK 40 in a fixed casemate: the gun traverses only 10 degrees each side, turn the hull to aim. '
              'Gunner left of the gun, loader right, commander under the cupola. Load shells and rifle rounds into the engine-deck rack.',
              'Dört kişilik. Sabit kazamat içinde 7,5 cm StuK 40: top her iki yana yalnızca 10 derece döner, nişan için gövdeyi çevirin. '
              'Nişancı topun solunda, doldurucu sağında, komutan kupolanın altında. Top ve tüfek mühimmatını motor güvertesindeki bölmeye koyun.'],
        historical='Sturmgeschütz III Ausf. G (Sd.Kfz. 142/1)', introduced='1942-12',
        note='Welded casemate with commander cupola and Schürzen. Fictional gameplay armour values.',
        size=(7.08, 3.19, 2.16), mass=2850, axle=10, fuel=80000, casemate=True,
        engine=('Maybach HL 120 power unit', 'Maybach HL 120 motoru', dict(starterPower=60, maxRPM=3000, fuelConsumption=1.9)),
        driver=[(.45, 1.45)], seatY=.62, turretSeatY=.95, crate=[0, 1.4, -1.5], enginePos=[0, 1.0, -1.7],
        contact=dict(x=1.25, axles=[1.7, .55, -.55, -1.7]),
        hull=[(0, 1.0, z, 1.9, 1.2) for z in (-1.7, 0, 1.7)] + [(x, 1.36, z, .45, .55) for x in (-1.25, 1.25) for z in (-2.1, -1.05, 0, 1.05, 2.1)]
             + [(x, 1.75, z, 1.25, .7) for x in (-.62, .62) for z in (-.3, .9)],
        turretBox=(.9, .5), recoil=.18,
        refs=[('Sturmgeschütz III', 'Wikipedia (de)', 'https://de.wikipedia.org/wiki/Sturmgesch%C3%BCtz_III'),
              ('Sturmgeschütz III', 'Wikipedia', 'https://en.wikipedia.org/wiki/Sturmgesch%C3%BCtz_III')]),
    'de_pz_38t': dict(
        title=['Panzer 38(t) light tank', 'Panzer 38(t) hafif tankı'],
        desc=['Five seats. Riveted Czech-built light tank with a 3.7 cm gun and a fast reload. Gunner left of the gun, loader right, '
              'commander under the cupola. Load shells and rifle rounds into the engine-deck rack.',
              'Beş kişilik. 3,7 cm toplu, hızlı dolduran, perçinli Çek yapımı hafif tank. Nişancı topun solunda, doldurucu sağında, '
              'komutan kupolanın altında. Top ve tüfek mühimmatını motor güvertesindeki bölmeye koyun.'],
        historical='Panzerkampfwagen 38(t) Ausf. E/F', introduced='1939-03',
        note='Riveted hull, leaf-spring bogies. Fictional gameplay armour values.',
        size=(5.14, 2.15, 2.4), mass=1000, axle=8, fuel=50000,
        engine=('Praga EPA power unit', 'Praga EPA motoru', dict(starterPower=40, maxRPM=2600, fuelConsumption=1.1)),
        driver=[(.4, 1.25), (-.4, 1.25)], seatY=.62, turretSeatY=.9, crate=[0, 1.2, -1.45], enginePos=[0, .9, -1.4],
        contact=dict(x=.86, axles=[1.2, .4, -.4, -1.2]),
        hull=[(0, .95, z, 1.3, 1.1) for z in (-1.4, 0, 1.4)] + [(x, 1.25, z, .38, .6) for x in (-.85, .85) for z in (-1.6, -.55, .55, 1.6)],
        turretBox=(1.24, .55), recoil=.15,
        refs=[('Panzer 38(t)', 'Wikipedia (de)', 'https://de.wikipedia.org/wiki/Panzerkampfwagen_38(t)'),
              ('Panzer 38(t)', 'Wikipedia', 'https://en.wikipedia.org/wiki/Panzer_38(t)')]),
    'de_pz_ii_f': dict(
        title=['Panzer II Ausf. F light tank', 'Panzer II Ausf. F hafif tankı'],
        desc=['Four seats. 2 cm KwK 30 autocannon with a very short reload and a coaxial machine gun. Gunner left of the gun, '
              'loader right. Load shells and rifle rounds into the engine-deck rack.',
              'Dört kişilik. Çok kısa dolum süreli 2 cm KwK 30 otomatik top ve eş eksenli makineli tüfek. Nişancı topun solunda, '
              'doldurucu sağında. Top ve tüfek mühimmatını motor güvertesindeki bölmeye koyun.'],
        historical='Panzerkampfwagen II Ausf. F (Sd.Kfz. 121)', introduced='1941-03',
        note='Ausf. F with the flat front plate and cupola. Fictional gameplay armour values.',
        size=(5.35, 2.28, 2.15), mass=950, axle=8, fuel=50000,
        engine=('Maybach HL 62 power unit', 'Maybach HL 62 motoru', dict(starterPower=40, maxRPM=2600, fuelConsumption=1.0)),
        driver=[(.25, 1.3)], seatY=.6, turretSeatY=.85, crate=[0, 1.1, -1.5], enginePos=[0, .85, -1.5],
        contact=dict(x=.9, axles=[1.36, .45, -.45, -1.36]),
        hull=[(0, .9, z, 1.35, 1.05) for z in (-1.45, 0, 1.45)] + [(x, 1.15, z, .38, .55) for x in (-.9, .9) for z in (-1.7, -.57, .57, 1.7)],
        turretBox=(1.16, .5), recoil=.08,
        refs=[('Panzerkampfwagen II', 'Wikipedia (de)', 'https://de.wikipedia.org/wiki/Panzerkampfwagen_II'),
              ('Panzer II', 'Wikipedia', 'https://en.wikipedia.org/wiki/Panzer_II')]),
    'de_pz_i_b': dict(
        title=['Panzer I Ausf. B light tank', 'Panzer I Ausf. B hafif tankı'],
        desc=['Two seats. Twin MG 13 machine guns in a small turret: they fire rifle rounds, not shells. Thin armour all round. '
              'Load rifle rounds into the engine-deck rack.',
              'İki kişilik. Küçük taretinde çift MG 13 makineli tüfek: top mermisi değil tüfek mermisi atar. Her yerde ince zırh. '
              'Tüfek mühimmatını motor güvertesindeki bölmeye koyun.'],
        historical='Panzerkampfwagen I Ausf. B (Sd.Kfz. 101)', introduced='1936-08',
        note='Used in Poland and France 1939-1940, training and conversion afterwards. Fictional gameplay armour values.',
        size=(4.95, 2.16, 1.72), mass=600, axle=7, fuel=40000,
        engine=('Maybach NL 38 power unit', 'Maybach NL 38 motoru', dict(starterPower=30, maxRPM=3000, fuelConsumption=.8)),
        driver=[(.25, 1.1)], seatY=.6, turretSeatY=.8, crate=[0, 1.0, -1.4], enginePos=[0, .8, -1.3],
        contact=dict(x=.83, axles=[1.25, .3, -.4, -1.35]),
        hull=[(0, .8, z, 1.3, .9) for z in (-1.35, 0, 1.35)] + [(x, 1.04, z, .37, .42) for x in (-.85, .85) for z in (-1.6, -.53, .53, 1.6)],
        turretBox=(.96, .45), recoil=.03,
        refs=[('Panzerkampfwagen I', 'Wikipedia (de)', 'https://de.wikipedia.org/wiki/Panzerkampfwagen_I'),
              ('Panzer I', 'Wikipedia', 'https://en.wikipedia.org/wiki/Panzer_I')]),
}


def group_origins(bb):
    """Blockbench group pivots, turned into the MTS frame (metres, +z forward, +x left)."""
    out = {}
    for g in json.loads(bb.read_text(encoding='utf-8')).get('groups', []):
        x, y, z = g['origin']
        out[g['name']] = [round(-x / 16, 3), round(y / 16, 3), round(-z / 16, 3)]
    return out


def package(ident):
    s, m = SPECS[ident], META[ident]
    p = paths(dict(id=ident))
    raw = root / 'build/vehicles' / ident
    if raw.with_suffix('.raw.obj').exists():
        objs = merge_export(p, raw.with_suffix('.raw.obj'), dict(id=ident))
        p['png'].parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(raw.with_suffix('.png'), p['png'])
        print(ident, len(objs), 'objects')
    pivots = group_origins(p['bb'])

    # power unit
    power = ident.replace('de_', 'de_', 1) + '_powerpack'
    motor = read(A / 'jsondefs/parts/de_engine_opel_36.json')
    motor['general'].update(name=m['engine'][0], description='Integral tank power unit', hideOnCreativeTab=True)
    motor['engine'].update(gearRatios=[-5.2, 0, 6.5, 4.3, 2.9, 1.95, 1.32, 1.0], **m['engine'][2])
    write(A / f'jsondefs/parts/{power}.json', motor)
    item_model(power, 'parts')
    shutil.copyfile(A / 'textures/item/parts/de_engine_opel_36.png', A / f'textures/item/parts/{power}.png')

    parts = wheels(m['contact']['x'], .45, m['contact']['axles'], CONTACT, .85, .95, steer_axles=())
    for w in parts:
        w.update(isPermanent=True)
    parts += [dict(engine(m['enginePos'], power), isPermanent=True), crate(m['crate'], 'de_storage_boot')]
    # Driver first (controller), radio operator, then the turret crew exactly where TankSpecs expects them.
    crew = [(x, m['seatY'], z) for x, z in m['driver']]
    crew += [(*s['seats'][k][:1], m['turretSeatY'], s['seats'][k][1]) for k in ('gunner', 'loader', 'commander') if s['seats'].get(k)]
    for i, (x, y, z) in enumerate(crew):
        side = 1 if x >= 0 else -1
        parts.append(seat([x, y, z], i == 0, [side * (m['size'][1] / 2 + .5), .3, z]))
    tw, th = m['turretBox']
    collision = body(m['hull'] + [(0, s['turret']['y'] + th / 2, s['turret']['z'], tw, th)])
    collision['collisionTypes'].remove('click')

    anim = []

    def add(name, parent, var, axis, pivot=None):
        a = dict(animationType='rotation' if pivot else 'translation', variable='hna_' + var, axis=axis)
        if pivot:
            a['centerPoint'] = pivot
        o = dict(objectName='$' + name, animations=[a])
        if parent:
            o.update(applyAfter='$' + parent)
        anim.append(o)
    gun, tur = s['gun'], s['turret']
    add('hull', None, 'kick', [0, -gun['kick'], 0])
    add('turret', 'hull', 'yaw', [0, 1, 0], [0, tur['y'], tur['z']])
    add('cannon', 'turret', 'pitch', [1, 0, 0], [0, gun['y'], gun['z']])
    add('recoil', 'cannon', 'kick', [0, 0, -m['recoil']])
    if s.get('coax'):
        add('secondary', 'cannon', 'mg', [0, 0, -.045])
    hatches = 'hull' if m.get('casemate') else 'turret'  # StuG: hatches sit on the fixed casemate
    add('hatch', hatches, 'hatch', [-99, 0, 0], pivots['$hatch'])
    add('loader', hatches, 'reload', [0, 0, 55] if hatches == 'turret' else [-80, 0, 0], pivots['$loader'])
    n = len(s['model']['wheels']) + 2
    for side in 'lr':
        for i in range(n):
            add(f'wheel_{side}{i}', None, 'spin' + side, [1, 0, 0], pivots[f'$wheel_{side}{i}'])
        add('track_' + side, None, 'phase' + side, [0, 0, s['tracks']['step']])
        add('lower_' + side, None, 'phase' + side, [0, 0, -s['tracks']['step']])

    title, desc = m['title'], m['desc']
    j = dict(definitions=[dict(subName='', name=title[0], extraMaterialLists=[[]])],
             general=dict(description=desc[0], materialLists=[kit(ident)], stackSize=1, health=s['health']),
             motorized=dict(isRearWheelDrive=True, isFrontWheelDrive=True, hasPermanentSkidSteer=True, emptyMass=m['mass'],
                            axleRatio=m['axle'], fuelCapacity=m['fuel'], defaultFuelQty=0, brakingFactor=1.3),
             parts=parts, collisionGroups=[collision], rendering=dict(animatedObjects=anim))
    link_engines(j)
    write(A / f'jsondefs/vehicles/{ident}.json', j)
    item_model(ident, 'vehicles')
    render_icon(HA / f'textures/item/{ident}.png', [str(p['obj']), str(p['png'])])
    shutil.copyfile(HA / f'textures/item/{ident}.png', A / f'textures/item/vehicles/{ident}.png')
    write(HA / f'models/item/{ident}.json', dict(parent='minecraft:item/generated', textures=dict(layer0=HNA + ':item/' + ident)))

    length, width, height = m['size']
    row = dict(id=ident, category='armored_vehicle', behavior='mts_vehicle', historical_name=m['historical'],
               availability=dict(introduced=m['introduced'], periods=['wartime'], note=m['note']),
               gameplay=dict(mts_item='hna_de.' + ident, sector='MILITARY', length_m=length, width_m=width, height_m=height, seats=len(crew)),
               references=[ref(*r) for r in m['refs']],
               model=dict(model=f'models/item/{ident}.json', texture=f'textures/item/{ident}.png', blockbench=f'art/blockbench/vehicles/{ident}.bbmodel'),
               integrations=['mts', 'hnc_calendar'], country='germany')

    for i, lang in enumerate(['en_us', 'tr_tr']):
        path = A / f'language/{lang}.json'
        db = read(path)
        db['entries'].update({f'hna_de.{ident}.name': title[i], f'hna_de.{ident}.description': desc[i],
                              f'hna_de.{power}.name': m['engine'][i],
                              f'hna_de.{power}.description': ['Integral tank power unit', 'Yerleşik tank motoru'][i]})
        write(path, db)
        path = HA / f'lang/{lang}.json'
        db = read(path)
        db[f'item.{HNA}.{ident}'] = title[i] + [' assembly kit', ' montaj kiti'][i]
        db[f'item.{HNA}.{ident}.desc'] = desc[i]
        write(path, db, indent=2)
    return row


if __name__ == '__main__':
    ids = sys.argv[1:] or list(META)
    out = RES / 'hna/content/germany/tanks.json'
    rows = {r['id']: r for r in (read(out)['items'] if out.exists() else [])}
    for ident in ids:
        rows[ident] = package(ident)
    ordered = [rows[i] for i in META if i in rows]
    write(out, dict(items=ordered))
    ledger = RES / 'hna/id_ledger.json'
    db = read(ledger)
    for r in ordered:
        if r['id'] not in db['ids']:
            db['ids'].append(r['id'])
    write(ledger, db, indent=2)
