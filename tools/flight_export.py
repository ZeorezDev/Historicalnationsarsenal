"""Export the live Free-project MCP OBJ to IA vehicle coordinates and create the matching kit icon."""
import pathlib,sys,shutil,subprocess
root=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from bb_vehicle import merge_export
base=root/'src/aviation/resources/assets/hna_aviation'
p={'bb':root/'art/blockbench/vehicles/de_fi156.bbmodel','obj':base/'models/entity/de_fi156.obj'}
groups=merge_export(p,root/'build/vehicles/de_fi156.raw.obj',{'id':'de_fi156'})
assert set(groups)=={'body','left','right','rudder','elevator','aileronL','aileronR','propeller'}
tex=base/'textures/entity/de_fi156.png'
tex.parent.mkdir(exist_ok=True,parents=True)
shutil.copyfile(root/'build/vehicles/de_fi156.png',tex)
icon=root/'src/main/resources/assets/historical_nations_arsenal/textures/item/de_fi156.png'
subprocess.run([sys.executable,'-I',str(root/'tools/obj_icon.py'),str(icon),str(p['obj']),str(tex)],check=True)
vertices=[tuple(map(float,l.split()[1:])) for l in p['obj'].read_text().splitlines() if l.startswith('v ')]
size=[max(a)-min(a) for a in zip(*vertices)]
print(groups,size)
assert abs(size[0]-14.25)<.08 and abs(size[2]-9.9)<.1
