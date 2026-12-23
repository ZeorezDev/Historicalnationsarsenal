"""Audit every live Blockbench export, including contact after rotation (oriented boxes)."""
from models import rows
from pathlib import Path
from io import BytesIO
from base64 import b64decode
from PIL import Image,ImageDraw
import numpy as np,json,itertools
a=Path('src/main/resources/assets/historical_nations_arsenal')
out=Path('build/gb-review')
def read(p):return json.loads(p.read_text('utf8'))
def check_leg_coverage(name,kind,bone):
    # Check each moving limb independently. The other leg can hide a gap at rest.
    x={'left_leg':1.9,'right_leg':-1.9}[bone['name']]
    assert bone['pivot']==[x,12,0],(name,bone['name'],'leg pivot')
    start,end=(1.85,12.27) if kind=='legs' else (-.27,1.95)
    spans=[]
    for cube in bone['cubes']:
        if any(cube.get('rotation',[])):continue
        a,b,c=cube['origin']
        w,h,d=cube['size']
        # Cover the player's 4.5-wide outer layer with clearance on all sides.
        if a<=x-2.27 and a+w>=x+2.27 and c<=-2.27 and c+d>=2.27:
            spans.append((b,b+h))
    for lower,upper in sorted(spans):
        if lower<=start:start=max(start,upper)
    assert start>=end,(name,bone['name'],'skin exposed at',start)
def shape(c):
    s=np.array(c['size'])
    x,y,z=np.radians(c.get('rotation',[0,0,0]))
    def rot(ang,k):
        i,j=(k+1)%3,(k+2)%3
        a=np.eye(3)
        a[i,i]=a[j,j]=np.cos(ang)
        a[i,j]=-np.sin(ang)
        a[j,i]=np.sin(ang)
        return a
    axes=rot(z,2)@rot(y,1)@rot(x,0)
    return np.array(c['origin'])+s/2,axes,(s/2)[:,None]*axes.T
def connected(boxes):
    centers,axes,edges=map(np.array,zip(*boxes))
    extents=abs(edges).sum(axis=1)
    adj=[set() for _ in boxes]
    for i,j in zip(*np.where(np.triu((abs(centers[:,None]-centers)<=extents[:,None]+extents+.011).all(axis=2),1))):
        dirs=np.vstack([axes[i].T,axes[j].T,np.cross(axes[i].T[:,None],axes[j].T).reshape(-1,3)])
        if np.all(abs(dirs@(centers[i]-centers[j]))<=abs(dirs@edges[i].T).sum(axis=1)+abs(dirs@edges[j].T).sum(axis=1)+.012):
            adj[i].add(j);adj[j].add(i)
    left=set(range(len(boxes)))
    while left:
        group={left.pop()}
        while True:
            nxt=set.union(group,*(adj[n] for n in group))
            if nxt==group:break
            group=nxt
        left-=group
        yield group
n=0
issues=[]
out.mkdir(exist_ok=True,parents=True)
for kind in ['gun','gear','head','chest','legs','feet']:
    ids=['gb_'+r[0] for r in rows() if r[1]==kind]
    sheet=Image.new('RGB',(1020,156*((len(ids)+5)//6)),'#abb7c1')
    for index,name in enumerate(ids):
        held=kind in ('gun','gear')
        model=read(a/'geo'/('item' if held else 'armor')/(name+'.geo.json'))['minecraft:geometry'][0]
        src=read(Path('art/blockbench/british')/(name+'.bbmodel'))
        assert model['description']['identifier']=='geometry.'+name and len(src['elements'])==sum(len(b['cubes']) for b in model['bones'])
        assert all(len(c['faces'])==6 and all(f.get('texture') is not None for f in c['faces'].values()) for c in src['elements'])
        for c,d in itertools.combinations((e for e in src['elements'] if not any(e.get('rotation',[]))),2):
            overlap=min(min(c['to'][k],d['to'][k])-max(c['from'][k],d['from'][k]) for k in range(3))
            if overlap>.001 and any(abs(c[f][k]-d[f][k])<.0005 for k in range(3) for f in ['from','to']):
                issues.append((name,'coplanar',c['name'],d['name']))
        if held:
            clips=read(a/'animations/item'/(name+'.animation.json'))['animations']
            assert len(clips)==(3 if kind=='gun' else 1) and all(set(c['bones'])<={b['name'] for b in model['bones']} for c in clips.values())
        boxes=[];names=[]
        if kind in ('legs','feet'):
            assert {b['name'] for b in model['bones']}=={'left_leg','right_leg'}
            for bone in model['bones']:check_leg_coverage(name,kind,bone)
        for bone in model['bones']:
            for c in bone['cubes']:
                x,y,z=c['size'];u,v=c['uv']
                assert min(x,y,z)>0 and min(u,v)>=0 and u+2*(x+z)<=160 and v+y+z<=160
                boxes.append(shape(c));names.append(bone['name']);n+=1
        groups=sorted(connected(boxes),key=len,reverse=True)
        for g in groups[1:]:
            if kind in ('feet','legs') and names[min(g)]!=names[min(groups[0])] and len(g)>3:continue
            issues.append((name,'loose',[(k,np.round(boxes[k][0],2).tolist()) for k in sorted(g)[:3]]))
        if not (out/(name+'.preview')).exists():continue
        im=Image.open(BytesIO(b64decode((out/(name+'.preview')).read_text().split(',')[1]))).convert('RGBA')
        im.thumbnail((150,137))
        x=index%6*170;y=index//6*156
        sheet.paste(im,(x+14,y),im)
        ImageDraw.Draw(sheet).text((x+14,y+137),name,fill='#102030')
    if all((out/(name+'.preview')).exists() for name in ids):sheet.save(out/(kind+'.png'))
assert not issues,issues
print(len(list(rows())),'models',n,'cubes')
