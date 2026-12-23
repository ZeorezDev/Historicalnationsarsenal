from pathlib import Path
import subprocess,os,shutil,time
root=Path.cwd()
d=root/f'build/naval-dedicated-{int(time.time())}'
(d/'mods').mkdir(exist_ok=True,parents=True)
shutil.copy(root/'run-server/eula.txt',d)
for f in [*root.glob('build/libs/*-0.12.0.jar'),root/'libs/mts-23.0.0.jar',root/'libs/immersive_aircraft-1.4.1.jar',*root.glob('build/recheck06/all/mods/*.jar')]:
    if 'arsenal' in f.name and '0.12.0' not in f.name:continue
    if '0.6.0-dev' not in f.name:shutil.copy(f,d/'mods')
if not (d/'libraries').exists():shutil.copytree(root/'run-server/libraries',d/'libraries')
(d/'server.properties').write_text('server-ip=127.0.0.1\nserver-port=25839\nonline-mode=false\ngenerate-structures=false\nenforce-secure-profile=false\nlevel-type=minecraft:flat\ngenerator-settings={"layers":[{"block":"minecraft:bedrock","height":1},{"block":"minecraft:dirt","height":2},{"block":"minecraft:water","height":32}],"biome":"minecraft:plains"}\nlevel-name=fleet\nview-distance=5\nsimulation-distance=6\n')
import json
hulls=json.loads((root/'src/main/resources/hna/naval/hulls.json').read_text(encoding='utf8'))['hulls']
assert len(hulls)==93
import re
identity=None
for run in (1,2):
    log=d/f'console{run}.log'
    with log.open('wb') as out:
        p=subprocess.Popen([str(Path(os.environ['JAVA_HOME'])/'bin/java.exe'),'-Xmx3G','@libraries/net/minecraftforge/forge/1.20.1-47.4.28/win_args.txt','nogui'],cwd=d,stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
        def send(command):
            p.stdin.write((command+'\n').encode())
            p.stdin.flush()
        try:
            for i in range(180):
                if p.poll()!=None: raise SystemExit('Server exited')
                if 'Done (' in log.read_text(errors='ignore'): break
                time.sleep(1)
            else:raise RuntimeError('timeout')
            send('hna compat')
            for z in range(-384,384,192): send(f'forceload add -144 {z} 143 {z+191}')
            time.sleep(7)
            if run==1:
                send('kill @e[type=historical_nations_arsenal:naval_vessel,tag=navaltest]')
                time.sleep(1)
                for i,h in enumerate(hulls):
                    x,z=(i%12)*23-127,(i//12)*92-330
                    deep=h.get('submarine',False)
                    y=-37.11 if deep else -29.11
                    nbt='{Tags:["navaltest","'+h['id']+'"],Hull:"'+h['id']+'",Fuel:1234f,Anchored:1b,Cargo:[{Slot:1b,id:"minecraft:diamond",Count:7b}]'
                    if deep:nbt+=',Depth:8f,DepthOrder:8f,Oxygen:0.85f'
                    send(f'summon historical_nations_arsenal:naval_vessel {x} {y} {z} '+nbt+'}')
            time.sleep(9)
            send('hna naval list')
            send('data get entity @e[tag=de_uboot_viic,limit=1]')
            send('forge tps')
            time.sleep(2)
            # Sample the working set only of this test's own local Java process.
            import ctypes as c
            class Counters(c.Structure):
                _fields_=[('cb',c.c_uint32),('faults',c.c_uint32),('peak',c.c_size_t),
                          ('working',c.c_size_t),('other',c.c_size_t*6)]
            counters=Counters()
            counters.cb=c.sizeof(counters)
            if c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(int(p._handle)), c.byref(counters), counters.cb):
                (d/f'memory{run}.txt').write_text(f'working set {counters.working/1048576:.1f} MiB, peak {counters.peak/1048576:.1f} MiB')
            send('save-all flush')
            time.sleep(4)
        finally:
            if p.poll()==None:
                send('stop')
                p.wait(90)
    text=log.read_text(errors='ignore')
    print(run,[line for line in text.splitlines() if 'Overall' in line or 'de_uboot_viic' in line][:3])
    assert all(' - '+h['id']+' @' in text for h in hulls) and 'Count: 7b' in text and 'Depth: 8.0f' in text
    match=re.search(r'UUID: (\[I;[^\]]+\])',next(line for line in text.splitlines() if 'Hull: "de_uboot_viic"' in line))
    assert match and (identity is None or identity==match[1])
    identity=match[1]
    print('Verified all 93 hulls, sample cargo, depth and submarine UUID',identity)
