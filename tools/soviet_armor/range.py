"""Prepare only the disposable 1:1 render-test copy. Invoke before -PhnaSovietRange."""
from pathlib import Path
import shutil,sys
from roster import roster

base=Path('build/su_armor/drive' if len(sys.argv)>1 else 'build/su_armor/gallery')
world=base/'saves/hna_render_test'
if not world.exists():
    shutil.copytree('run/saves/hna_render_test',world,ignore=shutil.ignore_patterns('session.lock','entities'))
    shutil.copytree('run/config',base/'config')
    shutil.copyfile('run/options.txt',base/'options.txt')
folder=world/'datapacks/hna_render_test/data/hna_test/functions'
drive=len(sys.argv)>1
setup=['gamerule doDaylightCycle false','gamerule doMobSpawning false','time set 3400','weather clear','difficulty peaceful',
       'kill @e[type=!player]','gamemode creative @p','tp @p 0 -60 0 0 0','forceload add -48 -48 48 48',
       'scoreboard players operation @s hna = #run hna','schedule function hna_test:pave 20t']
pave=['kill @e[type=!player]','fill -48 -61 -48 48 -61 48 grass_block']
for z in range(-48,49,16):
    pave.append(f'fill -48 -60 {z} 48 -49 {z+15} air')
places=[]
cams=[]
for i,s in enumerate(roster()):
    if drive and sys.argv[1]!=s['id']:continue
    x,z=(0,8) if drive else ((i%7-3)*12,(i//7-3)*14)
    pave.append(f'fill {x-3} -61 {z-6} {x+3} -61 {z+6} gray_concrete')
    places.append(f"hna_su.{s['id']}@{x},{z},0")
    distance=max(4.3,.827*s['L'])
    cams.append(f'tp @p {x+.5+distance:.2f} {-60+s["H"]*.98:.2f} {z+.5+distance*.83:.2f} 129 21')
if not drive:
    pave+=['schedule function hna_test:armor_0 70t']
    for i,cmd in enumerate(cams):
        lines=(['gamemode spectator @p'] if i==0 else [])+[cmd]
        if i+1<len(cams):lines.append(f'schedule function hna_test:armor_{i+1} 26t')
        (folder/f'armor_{i}.mcfunction').write_text('\n'.join(lines)+'\n')
else:
    pave+=['tp @p 1.6 -60 8 90 10','fill -4 -61 8 4 -61 113 gray_concrete']
for name,lines in [('setup',setup),('pave',pave)]:
    (folder/f'{name}.mcfunction').write_text('\n'.join(lines)+'\n')
(base/'vehicles.txt').write_text(';'.join(places))
print('Placed on test grid:',len(places))
