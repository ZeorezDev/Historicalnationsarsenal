"""Check the shipped Forge fleet after gradlew build, optionally against a full flight log."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import argparse
import json
import re
import sys

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--log', type=Path, nargs='+', help='Complete -PhnaFlightTest log, or every shard log of flight_trial.py')
args = parser.parse_args()
version = re.search(r'^mod_version\s*=\s*(\S+)', (root/'gradle.properties').read_text(), re.M)[1]
jars = root/'build/libs'
art = root/'art/blockbench/vehicles'
known = {f['id']: f for f in json.loads((root/'tools/airframes.json').read_bytes())}
sys.path.insert(0, str(root/'tools/soviet_aviation'))
from roster import roster
soviet = {f['id']: f for f in roster()}
base = 'assets/hna_aviation/'
lang = 'assets/historical_nations_arsenal/lang/'
with (ZipFile(jars/f'hna_aviation-{version}.jar') as air,
      ZipFile(jars/f'historical_nations_arsenal-{version}.jar') as main):
    assert air.testzip() is None and main.testzip() is None
    assert not any(s.endswith(('FlightTest.class','AirWarTest.class','FlightPeer.class','FlightClient.class','AviationTabTest.class')) for s in air.namelist())
    en, tr = [json.loads(main.read(lang + loc + '.json')) for loc in ['en_us', 'tr_tr']]
    assert en.keys() == tr.keys(), en.keys() ^ tr.keys()
    items = json.loads(main.read('hna/content/germany/aircraft.json'))['items'] + json.loads(main.read('hna/content/soviet_union/aircraft.json'))['items']
    index = {row['id']: row for row in items}
    frames = json.loads(air.read('airframes.json'))
    ids = set(index)
    assert len(frames) == len(ids) == len(items) == 82
    assert ids == known.keys() | {'de_fi156'} | soviet.keys() == {f['id'] for f in frames}
    sounds = json.loads(air.read(base+'sounds.json'))
    unique = {k: set() for k in ['audio', 'model', 'texture', 'handling']}
    for f in frames:
        key = f['id']
        kit = index[key]
        assert kit['references'] and kit['gameplay']['seats'] == f['seats'], key
        if key in soviet:
            assert int(kit['availability']['introduced'][:4]) == int(str(soviet[key]['introduced'])[:4]), key
            assert 'item.historical_nations_arsenal.'+key in en, key
        if key in known:
            assert int(kit['availability']['introduced']) == known[key]['year'], key
        project = json.loads((art/(key+'.bbmodel')).read_bytes())
        assert project['elements'] and project['textures'], key
        obj = air.read(base+'models/entity/'+key+'.obj')
        groups = set(re.findall(r'^o (\S+)', obj.decode(), re.M))
        assert set(f['pivots']) <= groups, (key, set(f['pivots']) - groups)
        points = [tuple(map(float, s.split()[1:])) for s in obj.splitlines() if s.startswith(b'v ')]
        for axis, target in [(0, 'span'), (2, 'length')]:
            coords = [p[axis] for p in points]
            size = max(coords) - min(coords)
            assert abs(size - f[target]) < (max(.2, .025*f[target]) if key in soviet else .2), (key, target, size, f[target])
            if abs(size - f[target]) >= .2: print(f'  {key} {target}: model {size:.2f} m, real {f[target]} m')
        data = json.loads(air.read('data/hna_aviation/aircraft/'+key+'.json'))
        seats = data['passengerPositions']
        assert len(seats) == f['seats'] and len(data['boundingBoxes']) >= 8, key
        for count, layout in enumerate(seats, start=1):
            assert len(layout) == count and layout == seats[-1][:count], (key, count)
            assert len({tuple(p[x] for x in 'xyz') for p in layout}) == count, (key, count)
        tex = air.read(base+'textures/entity/'+key+'.png')
        audio = air.read(base+'sounds/'+key+'.ogg')
        assert key in sounds and tex.startswith(b'\x89PNG') and audio.startswith(b'OggS'), key
        for name, blob in [('audio', audio), ('model', obj), ('texture', tex),
                           ('handling', json.dumps(data['properties'], sort_keys=True).encode())]:
            digest = sha256(blob).hexdigest()
            assert digest not in unique[name], (key, name)
            unique[name].add(digest)
    print(f"Verified {len(ids)} airframes, {sum(f['seats'] for f in frames)} seats, {len(en)} matching EN/TR keys.")
if args.log:
    log = '\n'.join(p.read_text(errors='replace') for p in args.log)
    # The sharded trial covers the Soviet fleet, the older single client run the German one.
    flown = soviet.keys() if '[flight] PASS crew stations su_' in log else ids
    water = {f['id'] for f in frames if f.get('seaplane')} & flown
    wheels = flown - {f['id'] for f in frames if f.get('seaplane') and not f.get('amphibian')}
    for step, want in [('render', flown), ('parked shapes and seats', flown), ('pilot', flown), ('ammo and cooldown', flown),
                       ('flight', wheels), ('landing', wheels), ('water flight', water), ('water landing', water)]:
        done = set(re.findall(r'\[flight\] PASS '+step+r' (\w+)', log))
        assert done >= want, (step, want - done)
    assert '[flight] FAIL' not in log
    print(f'Flight logs passed: {len(flown)} aircraft, {len(water)} from water.')
