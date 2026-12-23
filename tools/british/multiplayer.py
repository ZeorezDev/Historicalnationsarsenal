"""Isolated localhost Forge test with two observing clients. Reuses naval-dev.json and existing server libraries."""
from pathlib import Path
import subprocess,os,shutil,time,json
root=Path.cwd()
port=25979
version='0.13.0'
d=root/'build'/('gb-sync-'+str(int(time.time())))
print(d,flush=True)
(d/'mods').mkdir(exist_ok=True,parents=True)
shutil.copy(root/'run-server/eula.txt',d)
shutil.copy(root/f'build/libs/historical_nations_arsenal-{version}.jar',d/'mods')
if not (d/'libraries').exists():shutil.copytree(root/'run-server/libraries',d/'libraries')
(d/'server.properties').write_text('server-ip=127.0.0.1\nserver-port=%s\nnetwork-compression-threshold=-1\nonline-mode=false\nenforce-secure-profile=false\nlevel-type=minecraft:flat\ngenerator-settings={"layers":[{"block":"minecraft:bedrock","height":1},{"block":"minecraft:dirt","height":2},{"block":"minecraft:grass_block","height":32}],"biome":"minecraft:plains"}\nlevel-name=network-%s\nview-distance=5\nsimulation-distance=6\n'%(port,int(time.time())))
details=json.loads((root/'build/naval-dev.json').read_text())
details['arguments'][details['arguments'].index('--assetsDir')+1]=str(root/'build/gradle-local/caches/forge_gradle/assets')
legacy=d/'legacy.txt'
legacy.write_text(chr(10).join(p for p in details['classpath'].split(';') if p.endswith('.jar')))
details['vm']=['-DlegacyClassPath.file='+str(legacy) if v.startswith('-DlegacyClassPath.file=') else v for v in details['vm']]
java=str(Path(os.environ['JAVA_HOME'])/'bin/java.exe')
def quote(s):
    return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'

qa=d/'qa'
qa.mkdir()
(d/'compile.args').write_text('\n'.join(map(quote,['-proc:none','-classpath',details['classpath'],'-d',str(qa),str(root/'tools/british/SyncTrial.java')])))
subprocess.run([str(Path(os.environ['JAVA_HOME'])/'bin/javac.exe'),'@compile.args'],cwd=d,check=True)
details['mods']+=';historical_nations_arsenal%%'+str(qa)
details['classpath']+=';'+str(qa)
def launch(name):
    client=d/name
    client.mkdir(exist_ok=True)
    (client/'options.txt').write_text('onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:4\nnarrator:0\nskipMultiplayerWarning:true\nhideGui:false\nmaxFps:24\n')
    params=details['arguments']
    args=params[:params.index('--quickPlaySingleplayer')]+['--quickPlayMultiplayer',f'127.0.0.1:{port}','--username',name,'--width','854','--height','480']
    vm=[v for v in details['vm'] if not v.startswith(('-Xmx','-Dhna.')) and v!='-version']+['-Xmx1500M','-XX:ActiveProcessorCount=4']
    lines=[*vm,'-classpath',details['classpath'],details['main'],*args]
    (client/'launch.args').write_text('\n'.join(map(quote,lines)))
    env=os.environ.copy()
    env['MOD_CLASSES']=details['mods']
    env['ALSOFT_DRIVERS']='null'
    return subprocess.Popen([java,'@launch.args'],cwd=client,stdout=(client/'console.log').open('wb'),stderr=subprocess.STDOUT,env=env,creationflags=subprocess.CREATE_NO_WINDOW)

log=d/'console.log'
p=subprocess.Popen([java,'-Xmx1300M','-XX:ActiveProcessorCount=4','@libraries/net/minecraftforge/forge/1.20.1-47.4.28/win_args.txt','nogui'],cwd=d,stdout=log.open('wb'),stderr=subprocess.STDOUT,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
def send(command):
    p.stdin.write((command+'\n').encode())
    p.stdin.flush()
def wait_for(condition,timeout=120):
    for _ in range(timeout):
        if p.poll()!=None:raise RuntimeError('Server exited')
        if any(c.poll()!=None for c in clients.values()):raise RuntimeError('Client exited')
        if condition(): return
        time.sleep(1)
    raise RuntimeError('timeout')
clients={}
names=['DeckTest','HelmTest']
try:
    wait_for(lambda:'Done (' in log.read_text(errors='ignore'))
    send('forceload add 0 0')
    send('defaultgamemode creative')
    send('gamerule doMobSpawning false')
    send('time set day')
    send('weather clear')

    time.sleep(5)
    for name in names:
        for attempt in range(3):
            clients[name]=launch(name)
            try:
                wait_for(lambda: name+" joined the game" in log.read_text(errors="ignore"),115)
                break
            except RuntimeError:
                if clients[name].poll() is None:clients[name].terminate()
                clients[name].wait(timeout=10)
                if attempt==2:raise
                time.sleep(1)
        time.sleep(3)
    wait_for(lambda:all(name+' joined the game' in log.read_text(errors='ignore') for name in names))
    send('tp DeckTest 0 -28 0 0 0')
    send('tp HelmTest 0 -28 4 180 0')
    time.sleep(2)
    for i,(gun,ammo,shirt) in enumerate([('smle',3,'service'),('sten2',9,'austerity')]):
        send('item replace entity @a armor.chest with historical_nations_arsenal:gb_'+shirt)
        send('item replace entity @a weapon.mainhand with historical_nations_arsenal:gb_'+gun+'{HnaAmmo:'+str(ammo)+'}')
        wait_for(lambda:all('GB-SYNC PASS '+str(i) in (d/name/'logs/latest.log').read_text(errors='ignore') for name in names),35)
        print('Synced',gun,ammo,shirt,flush=True)
    time.sleep(2)
finally:
    if p.poll()==None:
        send('stop')
        p.wait(60)
    for c in clients.values():
        try:c.wait(timeout=7)
        except subprocess.TimeoutExpired:c.terminate()
