"""Check packed UV bounds, animation targets and single-component rest geometry on all items."""
from pathlib import Path
import json,numpy as np
from PIL import Image
a=Path('src/main/resources/assets/historical_nations_arsenal')
def read(p):return json.loads(p.read_text('utf8'))
count=cubes=0
for path in sorted(Path('src/main/resources/hna/content/soviet_union').glob('*.json')):
 for d in read(path)['items']:
    if 'model' not in d:continue
    model=d['model']
    geo=read(a/model['model'])['minecraft:geometry'][0]
    bones=geo['bones']
    names={b['name'] for b in bones}
    bb=read(Path(model['blockbench']))
    assert len(bb['elements'])==sum(len(b['cubes']) for b in bones)
    assert geo['description']['identifier']=='geometry.'+d['id']
    assert all(len(e['faces'])==6 for e in bb['elements'])
    assert Image.open(a/model['texture']).size==(256,256)
    if 'animation' in model:
        for clip in read(a/model['animation'])['animations'].values():
            assert set(clip['bones'])<=names
    bounds=[]
    for bone in bones:
        for c in bone['cubes']:
            x,y,z=c['size']
            u,v=c['uv']
            assert min(x,y,z)>0 and min(u,v)>=0 and u+2*(x+z)<=128 and v+y+z<=128
            mid=np.array(c['origin'])+np.array(c['size'])/2
            angles=np.radians(c.get('rotation',[0,0,0]))
            half=np.array(c['size'])/2
            for k,ang in enumerate(angles):
                i,j=(k+1)%3,(k+2)%3
                half[i],half[j]=np.abs([[np.cos(ang),np.sin(ang)],[np.sin(ang),np.cos(ang)]])@half[[i,j]]
            bounds.append((mid-half,mid+half))
    cubes+=len(bounds);count+=1
    assert all(e.get('texture') is not None for cube in bb['elements'] for e in cube['faces'].values())
    lo,hi=np.array(bounds).transpose(1,0,2)
    gaps=np.maximum(lo[:,None]-hi[None,:],lo[None,:]-hi[:,None]).max(axis=-1)
    seen={0}
    while True:
        nearby=set(np.where(gaps[list(seen)].min(axis=0)<.011)[0])
        if nearby==seen:break
        seen=nearby
    if len(seen)<len(bounds):
        raise AssertionError(d['id'],[(i,round(float(gaps[i,list(seen)].min()),3)) for i in range(len(bounds)) if i not in seen][:10])
print(count,'models',cubes,'cubes')
