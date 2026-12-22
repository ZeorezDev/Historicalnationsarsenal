"""Naval engine phases 1-4 in disposable clients: python tools/naval_phases.py RUN [1 3 4]. 1 then 2 share a world (restart); 3 and 4 run beside them.
Uses build/fleet-launch.json (see tools/soviet_naval/fleet_trial.py)."""
import json,os,re,shutil,subprocess,sys,threading
from pathlib import Path
root=Path(__file__).resolve().parents[1]; run=sys.argv[1]; want=sys.argv[2:] or ['1','3','4']; d=json.loads((root/'build/fleet-launch.json').read_text()); res={}
def client(folder,phase,extra=()):
    if not folder.exists():
        world=folder/'saves/hna_render_test'; world.mkdir(parents=True); shutil.copy(root/'build/naval-test/saves/hna_render_test/level.dat',world); (folder/'mods').mkdir()
        (folder/'options.txt').write_text('onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:10\nnarrator:0\nlang:tr_tr\nmaxFps:40\n')
    vm=[v for v in d['vm'] if v!='-version' and not v.startswith('-Xmx') and 'navalPhase' not in v]+['-Xmx1800M',f'-Dhna.navalPhase={phase}','-XX:ActiveProcessorCount=5',*extra]
    q=lambda x:'"'+x.replace('\\','\\\\').replace('"','\\"')+'"'
    (folder/'game.args').write_text('\n'.join(map(q,vm+['-classpath',d['classpath'],d['main']]+d['arguments'])))
    log=folder/f'phase{phase}.log'
    with log.open('wb') as out:
        p=subprocess.Popen([str(Path(os.environ['JAVA_HOME'])/'bin/java.exe'),'@game.args'],env=dict(os.environ,MOD_CLASSES=d['mods'],ALSOFT_DRIVERS='null'),cwd=folder,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        try:p.wait(230)
        except subprocess.TimeoutExpired:p.kill()
    t=log.read_text(errors='replace'); res[phase]=(len(re.findall(r'\[naval\] PASS',t)),re.findall(r'\[naval\] FAIL (.*)',t),'SUMMARY' in t)
def chain(): client(root/f'build/su_naval/phase-{run}-12',1); client(root/f'build/su_naval/phase-{run}-12',2)
jobs=[threading.Thread(target=chain),threading.Thread(target=client,args=(root/f'build/su_naval/phase-{run}-3',3)),
      threading.Thread(target=client,args=(root/f'build/su_naval/phase-{run}-4',4,['-Dhna.fleet=de_trawler,su_marat']))]
jobs=[j for j,k in zip(jobs,'134') if k in want]
for j in jobs:j.start()
for j in jobs:j.join()
for k,(ok,bad,done) in sorted(res.items()): print('phase',k,'finished' if done else 'NOT FINISHED','pass',ok,'fail',len(bad),*bad,sep=' ')
sys.exit(any(b or not dn for _,b,dn in res.values()))
