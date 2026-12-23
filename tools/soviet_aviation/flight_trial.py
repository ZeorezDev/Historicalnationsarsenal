"""Fly the fleet in disposable Forge clients, one shard per process.

Prepare build/flight-launch.json first:
  gradle --offline runClient -PhnaFlightTest -I tools/crew-launch.gradle, then copy build/crew-launch.json.
Usage: python tools/soviet_aviation/flight_trial.py RUN SHARDS [ids...]   (HNA_FILM=1 keeps a frame every second tick)
"""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, 'tools/soviet_aviation')
from roster import roster
root = Path.cwd()
run, shards, ids = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
fleet = [s['id'] for s in roster() if not ids or s['id'] in ids] or ids
d = json.loads((root/'build/flight-launch.json').read_text())
jobs = []
for n in range(shards):
    mine = fleet[n::shards]
    folder = root/f'build/su_aviation/trial-{run}-{n}'
    world = folder/'saves/hna_render_test'; world.mkdir(parents=True)
    shutil.copy(root/'build/naval-test/saves/hna_render_test/level.dat', world)
    (folder/'mods').mkdir()
    (folder/'options.txt').write_text('onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:10\nnarrator:0\nlang:tr_tr\nmaxFps:40\n')
    vm = [v for v in d['vm'] if v != '-version' and not v.startswith('-Xmx')]+['-Xmx2G', '-Dhna.fleet='+','.join(mine), '-XX:ActiveProcessorCount=4']+(['-Dhna.film=true'] if os.environ.get('HNA_FILM') else [])
    q = lambda x: '"'+x.replace('\\', '\\\\').replace('"', '\\"')+'"'
    (folder/'game.args').write_text('\n'.join(map(q, vm+['-classpath', d['classpath'], d['main']]+d['arguments'])))
    env = dict(os.environ, MOD_CLASSES=d['mods'], ALSOFT_DRIVERS='null')
    log = (folder/'test.log').open('wb')
    jobs.append((folder, mine, subprocess.Popen([str(Path(os.environ['JAVA_HOME'])/'bin/java.exe'), '@game.args'], env=env, cwd=folder,
                 stdout=log, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)))
    time.sleep(2)
end = time.time()+100+max(len(j[1]) for j in jobs)*45
bad = 0
for folder, mine, proc in jobs:
    try: proc.wait(max(5, end-time.time()))
    except subprocess.TimeoutExpired: proc.kill(); print(folder.name, 'TIMED OUT'); bad += 1
    text = (folder/'test.log').read_text(errors='replace')
    fails = re.findall(r'\[flight\] FAIL (.*)', text); passed = len(re.findall(r'\[flight\] PASS', text))
    landed = set(re.findall(r'PASS (?:water )?landing (\w+)', text))
    print(folder.name, 'exit', proc.returncode, 'pass', passed, 'fail', len(fails), 'not landed', sorted(set(mine)-landed))
    for f in fails: print('   FAIL', f)
    bad += len(fails) or proc.returncode != 0
sys.exit(bool(bad))
