"""Prepare a second launch with the same entities and no placement or reset commands."""
from pathlib import Path
import shutil
from roster import roster
src=Path('build/su_armor/gallery')
out=src.parent/'restart'
assert (src.parent/'gallery.log').read_text(encoding='utf8',errors='ignore').count('-> SUCCESS')>=47
assert not (out/'saves').exists(), 'Use a fresh destination for a new restart test'
shutil.copytree(src/'saves',out/'saves',ignore=shutil.ignore_patterns('session.lock'))
shutil.copytree(src/'config',out/'config')
shutil.copyfile(src/'options.txt',out/'options.txt')
(out/'vehicles.txt').write_text('')
folder=out/'saves/hna_render_test/datapacks/hna_render_test/data/hna_test/functions'
(folder/'setup.mcfunction').write_text('scoreboard players operation @s hna = #run hna\nschedule function hna_test:armor_0 915t\n')
for i,s in enumerate(roster()):
    x,z=(i%7-3)*12,(i//7-3)*14
    d=max(3.15,.598*s['L'])
    lines=['gamemode spectator @p'] if i==0 else []
    lines.append(f'tp @p {x+.5+d:.3f} {-60+s["H"]*.81:.3f} {z+.5-d*.835:.3f} 50 17')
    if i<46:lines.append(f'schedule function hna_test:armor_{i+1} 26t')
    (folder/f'armor_{i}.mcfunction').write_text('\n'.join(lines)+'\n')
