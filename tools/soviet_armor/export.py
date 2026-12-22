"""Merge the native Blockbench OBJ export by animation bone. Bake inventory icons."""
import base64,json,shutil,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'tools'),str(root/'vehicles'),str(Path(__file__).parent)]
from roster import roster
from bb_vehicle import merge_export
from gen_pack_su import A,HA,render_icon,obj

def export(s):
    key=s['id']
    bb=root/f'art/blockbench/vehicles/{key}.bbmodel'
    raw=root/f'build/su_armor/{key}.raw.obj'
    target=A/f'objmodels/vehicles/{key}.obj'
    data=json.loads(bb.read_text(encoding='utf8'))
    groups=merge_export(dict(bb=bb,obj=target),raw,s)
    assert set(groups)=={g['name'] for g in data['groups']},(key,groups)
    tex=A/f'textures/vehicles/{key}.png'
    tex.write_bytes(base64.b64decode(data['textures'][0]['source'].split(',')[1]))
    icon=HA/f'textures/item/{key}.png'
    render_icon(icon,obj('vehicles',key))
    shutil.copyfile(icon,A/f'textures/item/vehicles/{key}.png')
    return key,len(data['elements']),len(groups)

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        for result in pool.map(export,[s for s in roster() if len(sys.argv)==1 or s['id'] in sys.argv]):
            print(*result,flush=True)
