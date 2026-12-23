"""Dedicated server checks on loopback, in disposable folders under build/su_aviation.

Stage first (needs build/flight-launch.json):  gradle --offline build -PhnaFlightTest, then: server_trial.py stage
  war  NAME PORT FIGHTER TARGET   HNC war fixture on a real Forge server, then a restart of the same world
  peer NAME PORT PLANE            pilot and observer clients in one plane on a dedicated server
  tabs NAME                       creative tab check in a single client
Uses the local Forge libraries, EULA and mod jars. Never touches run-server or a real world.
"""
import json, os, shutil, subprocess as sp, sys, time
from pathlib import Path
root = Path.cwd(); base = root/'build/su_aviation'; stage = base/'stage'
java = str(Path(os.environ['JAVA_HOME'])/'bin/java.exe')
mode, *rest = sys.argv[1:]
if mode == 'stage':
    if stage.exists(): shutil.rmtree(stage)
    for part in ('classes/java/main', 'classes/java/aviation', 'resources/main', 'resources/aviation'):
        shutil.copytree(root/'build'/part, stage/part)
    for name in ('historical_nations_arsenal', 'hna_aviation'): shutil.copy(root/f'build/libs/{name}-0.12.0.jar', stage)
    sys.exit()
d = base/f'{mode}-{rest[0]}'; d.mkdir()
text = lambda p: p.read_text(errors='replace') if p.exists() else ''
def client(name, extra, args):
    folder = d/name; (folder/'mods').mkdir(parents=True)
    (folder/'options.txt').write_text('onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:8\nnarrator:0\nlang:tr_tr\nskipMultiplayerWarning:true\nmaxFps:40\n')
    c = json.loads((root/'build/flight-launch.json').read_text())
    def moved(s):
        for part in ('classes/java/main', 'classes/java/aviation', 'resources/main', 'resources/aviation'):
            s = s.replace(str(root/'build'/part), str(stage/part))
        return s
    vm = [v for v in c['vm'] if v != '-version' and not v.startswith('-Xmx') and 'hna.flightTest' not in v]+['-Xmx2200M', '-XX:ActiveProcessorCount=4', *extra]
    a = c['arguments']; k = a.index('--quickPlaySingleplayer')
    a = a[:k]+args+a[k+2:]; a[a.index('--username')+1] = name
    (folder/'game.args').write_text('\n'.join('"'+x.replace('\\', '\\\\').replace('"', '\\"')+'"' for x in vm+['-cp', moved(c['classpath']), c['main']]+a))
    return folder, sp.Popen([java, '@game.args'], cwd=folder, env=dict(os.environ, MOD_CLASSES=moved(c['mods']), ALSOFT_DRIVERS='null'),
                            stdout=(d/(name+'.log')).open('wb'), stderr=sp.STDOUT, creationflags=sp.CREATE_NO_WINDOW)
def server(port, mods, log, vm=()):
    if not (d/'mods').exists():
        (d/'mods').mkdir(); shutil.copy(root/'run-server/eula.txt', d); shutil.copytree(root/'run-server/libraries', d/'libraries')
        for m in mods: shutil.copy(m, d/'mods')
        (d/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={port}\nonline-mode=false\nenforce-secure-profile=false\nlevel-type=minecraft:flat\n'
            'generator-settings={"layers":[{"block":"minecraft:bedrock","height":1},{"block":"minecraft:dirt","height":2},{"block":"minecraft:grass_block","height":1}],"biome":"minecraft:plains"}\n'
            'level-name=trial\nview-distance=8\nsimulation-distance=6\ngamemode=creative\nforce-gamemode=true\nallow-flight=true\nspawn-protection=0\n')
    p = sp.Popen([java, '-Xmx2500M', *vm, '@libraries/net/minecraftforge/forge/1.20.1-47.4.28/win_args.txt', 'nogui'], cwd=d,
                 stdout=(d/log).open('wb'), stderr=sp.STDOUT, stdin=sp.PIPE, creationflags=sp.CREATE_NO_WINDOW)
    for _ in range(170):
        if 'Done (' in text(d/log): return p
        if p.poll() is not None: break
        time.sleep(1)
    p.kill(); raise SystemExit('Server did not start: '+str(d/log))
def send(p, *lines):
    p.stdin.write(('\n'.join(lines)+'\n').encode()); p.stdin.flush()
def stop(p):
    send(p, 'stop')
    try: p.wait(50)
    except sp.TimeoutExpired: p.kill()
ours = [stage/'historical_nations_arsenal-0.12.0.jar', stage/'hna_aviation-0.12.0.jar', root/'libs/immersive_aircraft-1.4.1.jar']
if mode == 'war':
    _, port, fighter, target = rest
    mods = ours+[root/'libs/mts-23.0.0.jar']+[m for m in (root/'build/recheck06/all/mods').glob('*.jar') if 'arsenal' not in m.name]
    for log in ('first.log', 'restart.log'):
        p = server(port, mods, log, ('-Dhna.airwar=true', '-Dhna.airwar.fighter='+fighter, '-Dhna.airwar.target='+target))
        send(p, 'hna compat', 'forceload add 0 0'); time.sleep(8); stop(p)
    logs = [text(d/x) for x in ('first.log', 'restart.log')]
    want = (11, 2)
elif mode == 'peer':
    _, port, plane = rest
    p = server(port, ours, 'server.log')
    names = ['HnaPilot', 'HnaObserver']
    peers = []
    try:
        send(p, 'gamerule doMobSpawning false', 'time set day', 'weather clear')
        for n in names:                       # one login at a time
            peers.append(client(n, ['-Dhna.peerTest=true'], ['--quickPlayMultiplayer', '127.0.0.1:'+port]))
            for _ in range(75):
                if n+' joined the game' in text(d/'server.log'): break
                time.sleep(1)
            else: raise SystemExit(n+' did not join')
        time.sleep(4); send(p, 'tp @a 0 -60 0 0 0', f'summon hna_aviation:{plane} 0 -60 0'); time.sleep(2)
        for n in names: send(p, f'ride {n} mount @e[type=hna_aviation:{plane},limit=1]'); time.sleep(1)
        for _ in range(50):
            if all(c.poll() is not None for _, c in peers): break
            time.sleep(1)
    finally:
        stop(p)
        for _, c in peers:
            if c.poll() is None: c.kill()
    logs = [text(d/(n+'.log')) for n in names]; want = (1, 1)
else:
    folder, c = client('HnaTester', ['-Dhna.tabTest=true'], ['--quickPlaySingleplayer', 'hna_render_test'])
    world = folder/'saves/hna_render_test'; world.mkdir(parents=True); shutil.copy(root/'build/naval-test/saves/hna_render_test/level.dat', world)
    try: c.wait(150)
    except sp.TimeoutExpired: c.kill()
    logs = [text(d/'HnaTester.log')]; want = (1,)
bad = False
for log, n in zip(logs, want):
    lines = [l.split(']: ', 1)[-1] for l in log.splitlines() if any(t in l for t in ('[flight]', '[peer]', '[aviation-tab]', 'AssertionError'))]
    print('\n'.join(lines[-14:])); print('--')
    bad |= any('FAIL' in l or 'AssertionError' in l for l in lines) or sum('PASS' in l for l in lines) < n
print('FAILED' if bad else 'OK'); sys.exit(bad)
