"""Local opt-in QA only. Requires the crew launch descriptor and an existing disposable flat level."""
import json,os,shutil,subprocess,time
from pathlib import Path
root=Path.cwd()
folder=root/'build'/('gb-test-'+str(int(time.time())))
folder.mkdir()
print(folder,flush=True)
world=folder/'saves/hna_render_test'
world.mkdir(parents=True)
shutil.copy(root/'build/naval-test/saves/hna_render_test/level.dat',world)
(folder/'options.txt').write_text('onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:5\nnarrator:0\nlang:en_us\nmaxFps:30\n')
(folder/'mods').mkdir()
shutil.copy(root/'build/libs/hna_german_vehicles-0.13.0.jar',folder/'mods')
cache=root/'build/gradle-local/caches'
for glob in ['create-1.20.1-6.0.8-289*slim.jar','flywheel-forge-1.20.1-1.0.5*.jar','Ponder-Forge-1.20.1-1.0.91*.jar','Registrate-MC1.20-1.3.3*.jar']:
    shutil.copy(next((cache/'forge_gradle/deobf_dependencies').rglob(glob)),folder/'mods')
if 'mixinextras-forge' not in (root/'build/crew-launch.w2.json').read_text():
    shutil.copy(next((cache/'modules-2').rglob('mixinextras-forge-0.4.1.jar')),folder/'mods')
(folder/'config').mkdir()
shutil.copy(root/'build/armor-test/config/mtsconfig.json',folder/'config')
d=json.loads((root/'build/crew-launch.w2.json').read_text())
d['arguments'][d['arguments'].index('--assetsDir')+1]=str(cache/'forge_gradle/assets')
vm=[v for v in d['vm'] if v!='-version' and not v.startswith('-Dhna.')]
qa=folder/'classes'
qa.mkdir()
cp=d['classpath']+';'+str(qa)+';'+os.pathsep.join(map(str,(folder/'mods').glob('*.jar')))
# Reuse the original OPaC / HNC industrial fixture and exercise an actual British cap cycle.
fixture=(root/'src/industryTest/java/FactorySmoke.java').read_text('utf8')
factory=fixture[:fixture.index('@Mod.EventBusSubscriber')]+'''public final class BritishFactory {
    private static void check(boolean pass,String msg){if(!pass)throw new AssertionError(msg);}
    private static Object field(Object owner,String key)throws Exception{
        var f=owner.getClass().getDeclaredField(key);f.setAccessible(true);return f.get(owner);
    }
    public static void run(net.minecraft.server.MinecraftServer s)throws Exception{
''' +fixture[fixture.index('            var level = s.overworld();'):fixture.index('            var basinPos')]
factory=factory.replace('BROWN_WOOL','MAGENTA_CARPET').replace('BLUE_WOOL','WHITE_BANNER').replace('de_farm_smock','gb_service_cap').replace('"germany"','"united_kingdom"')
factory+='''            f.sector=FactoryRegistry.Sector.GENERAL;
            int tested=0;
            for(var plan:ProductionPlan.ALL){
                if(!plan.product().startsWith("gb_") || !HnaItems.all().containsKey(plan.product())) continue;
                var base=ForgeRegistries.ITEMS.getValue(ResourceLocation.parse(plan.base()));
                var fit=ForgeRegistries.ITEMS.getValue(ResourceLocation.parse(plan.fitting()));
                d.getPlayer().setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(fit));
                var recipe=d.getRecipe(new ItemStack(base));
                if(dev.zeorez.historicalnationsarsenal.technology.Technology.production(s,nation.id(),plan.product()).allowed())
                    check(recipe!=null && recipe.getResultItem(level.registryAccess()).is(HnaItems.all().get(plan.product()).get()),plan.product());
                else check(recipe==null,"early "+plan.product());
                tested++;
            }
            check(tested==270 && f.total()==1,"lookups "+tested);
            dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER.info("GB-FACTORY PASS {}",tested);
    }
}'''
(folder/'BritishFactory.java').write_text(factory,'utf8')
def run(tool,args,timeout=320):
    path=folder/(tool+'.args')
    path.write_text('\n'.join('"'+x.replace(chr(92),'/')+'"' for x in args))
    subprocess.run([str(Path(os.environ['JAVA_HOME'])/'bin'/(tool+'.exe')),'@'+path.name],env=env,cwd=folder,creationflags=subprocess.CREATE_NO_WINDOW,timeout=timeout,check=True)
env=os.environ.copy()
env.update(MOD_CLASSES=d['mods']+';historical_nations_arsenal%%'+str(qa),ALSOFT_DRIVERS='null')
if env.get('HNA_TRIAL_WAVE')=='1':
    conf=folder/'alsoft.ini'
    conf.write_text('[general]\nchannels=stereo\nfrequency=44100\n[wave]\nfile='+(folder/'trial.wav').as_posix()+'\n')
    env.update(ALSOFT_CONF=str(conf),ALSOFT_DRIVERS='wave,null')
    with (folder/'options.txt').open('a') as options:options.write('soundCategory_music:0.0\n')
walk=env.get('HNA_WALK_TRIAL')=='1'
tests=[root/'tools/british/WalkTrial.java'] if walk else [root/'tools/british/BritishTrial.java',folder/'BritishFactory.java']
run('javac',['-proc:none','-encoding','UTF-8','-classpath',cp,'-d',str(qa),*map(str,tests)])
run('java',vm+['-XX:ActiveProcessorCount=6','-classpath',cp,d['main']]+d['arguments'])
s=(folder/'logs/latest.log').read_text(errors='replace')
if walk:
    from PIL import Image
    import numpy as np
    assert 'GB-WALK rendered all 148 frames' in s
    leaks=[]
    for n in range(88):
        rgb=np.asarray(Image.open(folder/f'screenshots/marker_{n}.png').convert('RGB'))
        marked=(rgb[:,:,0]>55)&(rgb[:,:,1]<20)&(rgb[:,:,2]>55)
        leaks.append(int(marked.sum()))
    print('Walking skin pixels per garment:',[sum(leaks[n:n+8]) for n in range(0,88,8)])
    assert not any(leaks),'Lower layer visible'
    raise SystemExit(0)
assert s.count('GB-HAND ')==46 and s.count('GB-CREW PASS')==3
assert 'GB-LIVE PASS' in s and len(list((folder/'screenshots').glob('kit_*.png')))==6
assert 'GB-FACTORY PASS ' in s and 'GB-CLIENT PASS' in s and 'GB-SERVER PASS' in s and 'GB-NPC PASS' in s and 'GB-FAIL' not in s and 'GB-PROFILES PASS 7' in s and s.count('GB-GEAR PASS')==13
