"""Dedicated Forge restart test on a copy of the completed sea trial. Never opens a launcher save."""
import gzip,os,shutil,subprocess,sys,time
from pathlib import Path
root=Path.cwd()
key=sys.argv[1]
assert key.isalnum()
source=root/'build'/('trial-'+key)
assert 'PASS actual return and warehouse conservation' in (source/'test.log').read_text(errors='ignore')
dest=root/'build'/('crew-restart-'+key+str(int(time.time())))
port=25853+sum(map(ord,key))%40
print(dest,flush=True)
(dest/'mods').mkdir(parents=True)
shutil.copy(root/'run-server/eula.txt',dest)
shutil.copytree(root/'run-server/libraries',dest/'libraries')
shutil.copytree(source/'saves/hna_render_test',dest/'water')
for f in (root/'build/naval-dedicated/mods').glob('*.jar'):
    if not f.name.startswith(('historical_nations_arsenal-','hna_','historical_nations-')):
        shutil.copy(f,dest/'mods')
shutil.copy(root/'libs/historical_nations-14.2.1.jar',dest/'mods')
for f in (root/'build/libs').glob('*-0.12.0.jar'):shutil.copy(f,dest/'mods')
(dest/'server.properties').write_text('server-ip=127.0.0.1\nserver-port=%d\nonline-mode=false\nenforce-secure-profile=false\nlevel-name=water\nview-distance=5\nsimulation-distance=5\n'%port)
def snapshot():
    nbt=gzip.open(dest/'water/data/hna_fleet.dat','rb').read()
    assert b'Nordsee 11' in nbt and b'Crew 0' in nbt and b'Crew 1' in nbt
    return nbt
start=snapshot()
active='active' in sys.argv[2:]
if active:
    # Re-arm a completed order in the isolated copy. Worker IDs, cargo and the destination stay untouched.
    trigger=b'\x08\x00\x04mode\x00\x04IDLE'
    assert start.count(trigger)==1
    with gzip.open(dest/'water/data/hna_fleet.dat','wb') as out:
        out.write(start.replace(trigger,b'\x08\x00\x04mode\x00\x05ROUTE'))
for run in range(2):
    logfile=dest/('server%d.log'%run)
    log=lambda:logfile.read_text(errors='replace')
    with logfile.open('wb') as out:
        p=subprocess.Popen([str(Path(os.environ['JAVA_HOME'])/'bin/java.exe'),'-Xmx3G','-XX:ActiveProcessorCount=6','@libraries/net/minecraftforge/forge/1.20.1-47.4.28/win_args.txt','nogui'],cwd=dest,stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
        def send(s):
            p.stdin.write((s+'\n').encode())
            p.stdin.flush()
        try:
            for i in range(130):
                if p.poll()!=None:raise RuntimeError(log()[-1600:])
                if 'Done (' in log():break
                time.sleep(1)
            else:raise TimeoutError()
            send('forceload add 0 0')
            if active:
                send('forceload add -16 -16 31 47')
                for i in range(3 if run==0 else 11):
                    time.sleep(5)
                    send('data get entity @e[type=historical_nations_arsenal:naval_vessel,limit=1] Pos')
                    send('forge tps')
            else:time.sleep(5)
            send('data get entity @e[type=historical_nations_arsenal:naval_vessel,limit=1] Passengers')
            send('data get entity @e[type=historical_nations_arsenal:naval_vessel,limit=1] CrewSeats')
            send('data get entity @e[type=historical_nations_arsenal:naval_vessel,limit=1] Cargo')
            send('data get block 3 60 0 Items')
            send('forge tps')
            send('save-all flush')
            time.sleep(4)
        finally:
            if p.poll()==None:
                send('stop')
                p.wait(timeout=55)
    lines=[s for s in log().splitlines() if 'following' in s or 'Overall:' in s or 'Crew route' in s]
    for s in lines:print(s[:210],flush=True)
    assert any(s.count('HncCitizen')==2 for s in lines), 'two citizens not restored'
    assert any('minecraft:cod' in s or 'minecraft:salmon' in s for s in lines)
    if active:
        import re
        state=snapshot()
        completed=int.from_bytes(state.split(b'\x03\x00\x04runs')[1][:4],'big')
        print('Runs',completed,'state',state.split(b'\x08\x00\x04mode')[1][:9])
        assert completed==1+run
        if run:
            storage=next(x for x in lines if 'block data:' in x)
            assert sum(map(int,re.findall(r'Count: (\d+)b',storage)))==6
    else:assert start==snapshot(), 'fleet save changed' 
    print('PASS restart',run,flush=True)

