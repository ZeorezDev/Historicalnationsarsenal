"""Run a loopback two-client ferry test against the built HNA JAR on Windows.
First prepare the dev launch via gradle -I tools/naval-mp.gradle runClient -PhnaNavalTest -PhnaNavalPhase=6.
Run with 'stage' to save client classes before a normal gradle build, then run without arguments.
Only uses the dedicated test folders in build and the pre-existing local Forge libraries and EULA.
"""
import sys
# Separate staged classes, mods and worlds from the earlier 0.10.0 runs.
crew = '--crew' in sys.argv
if crew: sys.argv.remove('--crew')
prefix='crew' if crew else 'naval'
port=25851 if crew else 25849
version='0.11.0' if crew else '0.10.0'
if sys.argv[1:]==['stage']:
    import shutil
    shutil.copytree('build/classes/java/main',f'build/{prefix}-client-classes',dirs_exist_ok=True)
    sys.exit(0)
from pathlib import Path
import subprocess,os,shutil,time
root=Path.cwd()
d=root/f'build/{prefix}-network-test'
(d/'mods').mkdir(exist_ok=True,parents=True)
shutil.copy(root/'run-server/eula.txt',d)
shutil.copy(root/f'build/libs/historical_nations_arsenal-{version}.jar',d/'mods')
if not (d/'libraries').exists():shutil.copytree(root/'run-server/libraries',d/'libraries')
(d/'server.properties').write_text('server-ip=127.0.0.1\nserver-port=%s\nonline-mode=false\nenforce-secure-profile=false\nlevel-type=minecraft:flat\ngenerator-settings={"layers":[{"block":"minecraft:bedrock","height":1},{"block":"minecraft:dirt","height":2},{"block":"minecraft:water","height":32}],"biome":"minecraft:plains"}\nlevel-name=network-%s\nview-distance=5\nsimulation-distance=6\n'%(port,int(time.time())))
import json
details=json.loads((root/'build/naval-dev.json').read_text())
for src in ('classes/java/main','resources/main'):
    origin=root/'build'/src
    dest=d/src
    shutil.copytree(root/f'build/{prefix}-client-classes' if 'classes' in src else origin,dest,dirs_exist_ok=True)
    details['mods']=details['mods'].replace(str(origin),str(dest))
    details['classpath']=details['classpath'].replace(str(origin),str(dest))
java=str(Path(os.environ['JAVA_HOME'])/'bin/java.exe')
def quote(s):
    return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
def launch(name):
    client=d/name
    client.mkdir(exist_ok=True)
    (client/'options.txt').write_text('onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:4\nnarrator:0\nskipMultiplayerWarning:true\nhideGui:false\nmaxFps:40\n')
    params=details['arguments']
    args=params[:params.index('--quickPlaySingleplayer')]+['--quickPlayMultiplayer',f'127.0.0.1:{port}','--username',name,'--width','854','--height','480']
    vm=[v for v in details['vm'] if not v.startswith('-Xmx') and v!='-version']+['-Xmx2304M','-XX:ActiveProcessorCount=4']
    lines=[*vm,'-classpath',details['classpath'],details['main'],*args]
    (client/'launch.args').write_text('\n'.join(map(quote,lines)))
    env=os.environ.copy()
    env['MOD_CLASSES']=details['mods']
    env['ALSOFT_DRIVERS']='null'
    return subprocess.Popen([java,'@launch.args'],cwd=client,stdout=(client/'console.log').open('wb'),stderr=subprocess.STDOUT,env=env,creationflags=subprocess.CREATE_NO_WINDOW)

log=d/'console.log'
p=subprocess.Popen([java,'-Xmx2G','@libraries/net/minecraftforge/forge/1.20.1-47.4.28/win_args.txt','nogui'],cwd=d,stdout=log.open('wb'),stderr=subprocess.STDOUT,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
def send(command):
    p.stdin.write((command+'\n').encode())
    p.stdin.flush()
def wait_for(condition,timeout=120):
    for _ in range(timeout):
        if p.poll()!=None:raise RuntimeError('Server exited')
        if condition(): return
        time.sleep(1)
    raise RuntimeError('timeout')
clients={}
names=['HelmTest','DeckTest']
try:
    wait_for(lambda:'Done (' in log.read_text(errors='ignore'))
    send('forceload add 0 0')
    send('defaultgamemode creative')
    send('gamerule doMobSpawning false')
    send('time set day')
    send('weather clear')
    send('kill @e[type=historical_nations_arsenal:naval_vessel,tag=ferrytest]')
    for name in names:
        clients[name]=launch(name)
        time.sleep(6)
    wait_for(lambda:all(name+' joined the game' in log.read_text(errors='ignore') for name in names) or any(c.poll()!=None for c in clients.values()))
    if any(c.poll()!=None for c in clients.values()):raise RuntimeError('client exited')
    send('op HelmTest')
    send('gamemode creative @a')
    send('summon historical_nations_arsenal:naval_vessel 0.5 -29.11 0.5 {Tags:["ferrytest"],Hull:"de_ferry",Fuel:20000f}')
    time.sleep(3)
    send('tp HelmTest 0.5 -25.82 3.5')
    send('tp DeckTest -0.8 -28.09 -2.9')
    time.sleep(5)
    send('list')
    send('forge tps')
    send('data get entity @e[type=historical_nations_arsenal:naval_vessel,limit=1]')
    wait_for(lambda: all('[naval] PASS multiplayer' in (d/name/'console.log').read_text(errors='ignore') for name in names),35)
    print('Two-client network test passed')
    time.sleep(3)
finally:
    if p.poll()==None:
        send('stop')
        p.wait(60)
    for c in clients.values():
        try:c.wait(timeout=7)
        except subprocess.TimeoutExpired:c.terminate()
