"""Drive the fleet in disposable Forge clients, one shard per process (phase 5 of the naval test).

Prepare: gradle --offline runClient -PhnaNavalTest -PhnaNavalPhase=5 -I tools/crew-launch.gradle -x downloadAssets, then copy build/crew-launch.json to build/fleet-launch.json
Usage: python tools/soviet_naval/fleet_trial.py RUN SHARDS [ids | de | su]
"""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[2]
run, shards, ids = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
hulls = [h['id'] for h in json.loads((root/'src/main/resources/hna/naval/hulls.json').read_text(encoding='utf8'))['hulls']]
fleet = [h for h in hulls if not ids or h in ids or h[:2] in ids]
if ids and set(ids) <= set(hulls): fleet = ids   # explicit list: keep its order, repeats allowed
d = json.loads((root/'build/fleet-launch.json').read_text()); jobs = []
for n in range(shards):
    mine = fleet[n::shards]; folder = root/f'build/su_naval/trial-{run}-{n}'
    world = folder/'saves/hna_render_test'; world.mkdir(parents=True)
    shutil.copy(root/'build/naval-test/saves/hna_render_test/level.dat', world); (folder/'mods').mkdir()
    (folder/'options.txt').write_text('onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:10\nnarrator:0\nlang:tr_tr\nmaxFps:40\n')
    vm = [v for v in d['vm'] if v != '-version' and not v.startswith('-Xmx') and 'navalPhase' not in v]+['-Xmx1600M', '-Dhna.navalPhase=5', '-Dhna.fleet='+','.join(mine), '-XX:ActiveProcessorCount=5']
    q = lambda x: '"'+x.replace('\\', '\\\\').replace('"', '\\"')+'"'
    (folder/'game.args').write_text('\n'.join(map(q, vm+['-classpath', d['classpath'], d['main']]+d['arguments'])))
    log = (folder/'test.log').open('wb')
    jobs.append((folder, mine, subprocess.Popen([str(Path(os.environ['JAVA_HOME'])/'bin/java.exe'), '@game.args'], env=dict(os.environ, MOD_CLASSES=d['mods'], ALSOFT_DRIVERS='null'), cwd=folder,
                 stdout=log, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)))
    time.sleep(2)
end = time.time()+120+max(len(j[1]) for j in jobs)*32; bad = 0
for folder, mine, proc in jobs:
    while proc.poll() is None and time.time() < end and '[naval] phase done' not in (folder/'test.log').read_text(errors='replace'): time.sleep(2)
    try: proc.wait(12)
    except subprocess.TimeoutExpired: proc.kill()
    text = (folder/'test.log').read_text(errors='replace')
    fails = re.findall(r'\[naval\] FAIL (.*)', text); done = '[naval] phase done' in text
    print(folder.name, 'finished' if done else 'NOT FINISHED', 'ships', len(mine), 'pass', len(re.findall(r'\[naval\] PASS', text)), 'fail', len(fails), 'fps', sorted(map(int, re.findall(r'fps (\d+)', text)))[:3], 'mspt', max(map(float, re.findall(r' ms ([\d.]+)', text)), default=0))
    for f in fails: print('   FAIL', f)
    bad += len(fails) or not done
sys.exit(bool(bad))
