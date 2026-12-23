"""Run the opt-in Forge QA client in a fresh directory using a prepared local launch descriptor.
Prepare build/crew-launch.json with tools/crew-launch.gradle. Only copies the flat test level metadata.
"""
from pathlib import Path
import os,sys,shutil,json,subprocess,time
root=Path.cwd()
mode=sys.argv[1]
nation='su' if mode.endswith('-su') else 'gb' if mode.endswith('-gb') else 'de'   # sea-su, recruit-su, public-su: the same trials with Soviet hulls
mode=mode.removesuffix('-su').removesuffix('-gb')
soviet=mode=='sutransport'   # 0.12.0: the same road trial with a civilian Soviet GAZ-51 from the hna_su pack
if soviet:mode='transport'
vehicle=mode in ('transport','public')
name=sys.argv[2]
assert name.isalnum()
folder=root/'build'/('trial-'+name)
folder.mkdir()
world=folder/'saves/hna_render_test'
(world/'serverconfig').mkdir(parents=True)
shutil.copy(root/'build/naval-test/saves/hna_render_test/level.dat',world)
(world/'serverconfig/historical_nations_arsenal-crew-server.toml').write_text('catchPercent=100\nnetCycleTicks=100\nexpeditionTicks=500\nfishLimit=3\nboardingAssistSeconds=0\n')
(folder/'options.txt').write_text('onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:7\nnarrator:0\nlang:tr_tr\nmaxFps:40\n')
(folder/'mods').mkdir()
version=next(l.split('=')[1].strip() for l in (root/'gradle.properties').read_text().splitlines() if l.startswith('mod_version='))
shutil.copy(root/f'build/libs/hna_german_vehicles-{version}.jar',folder/'mods')
british=nation=='gb'         # 0.13.0: transport-gb drives a civilian Bedford O (Workers staff may not crew military lorries), public-gb an AEC Regal
if british:shutil.copy(root/f'build/libs/hna_british_vehicles-{version}.jar',folder/'mods')
if soviet:shutil.copy(root/f'build/libs/hna_soviet_vehicles-{version}.jar',folder/'mods')
(folder/'config').mkdir()
shutil.copy(root/'build/armor-test/config/mtsconfig.json',folder/'config')
details=json.loads((root/'build/crew-launch.json').read_text())
vm=[v for v in details['vm'] if v!='-version' and (mode=='transport' or not v.startswith(('-Dhna.crewTransport','-Dhna.vehicletest')))]
if soviet:vm=[v for v in vm if not v.startswith('-Dhna.vehicletest')]+['-Dhna.vehicletest=hna_su.su_gaz_51@-12,0,0']
if british and mode=='transport':vm=[v for v in vm if not v.startswith('-Dhna.vehicletest')]+['-Dhna.vehicletest=hna_gb.gb_bedford_o@-12,0,0']
vm.append('-Dhna.trialNation='+nation)
if mode=='fleet':vm.append('-Dhna.fishingFleet=true')
if len(sys.argv)>3:vm.append('-Dhna.trialPlane='+sys.argv[3])
if mode=='recruit':vm.append('-Dhna.recruitTrial=true')
if mode=='public':vm+=['-Dhna.publicTrial=true','-Dhna.vehicletest='+('hna_gb.gb_aec_regal' if british else 'hna_de.de_opel_blitz_bus')+'@-10,4,0;hna_de.de_tiger_i@-16,4,0']
args=vm+['-XX:ActiveProcessorCount=6','-classpath',details['classpath'],details['main']]+details['arguments']
def quote(x):return '"'+x.replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')+'"'
(folder/'game.args').write_text('\n'.join(map(quote,args)))
env=os.environ.copy()
env.update(MOD_CLASSES=details['mods'],ALSOFT_DRIVERS='null')
log=folder/'test.log'
with log.open('wb') as out:
    result=subprocess.run([str(Path(os.environ['JAVA_HOME'])/'bin/java.exe'),'@game.args'],env=env,cwd=folder,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW,timeout=320)
lines=log.read_text(errors='replace').splitlines()
for x in lines:
    if '[naval] PASS' in x or '[naval] FAIL' in x or '[naval] HELM client' in x or 'CREW FINISHED' in x:print(x)
assert not result.returncode and not any('[naval] FAIL' in x for x in lines)
if mode=='recruit':
    assert any('PASS recruit command revoked' in x for x in lines)
    assert any('PASS client helm rider inside bridge' in x for x in lines)
    assert any('PASS submarine recruit crew transit and dive' in x for x in lines)
    sys.exit(0)
if mode=='fleet':
    print(*[x for x in lines if 'FLEET BENCH' in x],sep='\n')
    assert any('CREW FINISHED' in x for x in lines)
    sys.exit(0)
if mode=='public':
    assert any('PASS cross-town municipal ferry ticket' in x for x in lines)
    assert any('PASS paid MTS bus passenger ticket' in x for x in lines)
    assert any('PASS paid state aircraft passenger ticket' in x for x in lines)
    assert any('PASS HNC world map route planning' in x for x in lines)
    sys.exit(0)
assert any(('PASS truck delivery' if mode=='transport' else 'PASS actual return') in x for x in lines)
assert any(('PASS air return' if mode=='transport' else 'PASS physical return') in x for x in lines)
