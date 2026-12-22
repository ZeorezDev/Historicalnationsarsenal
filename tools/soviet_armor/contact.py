"""Broad phase screening of the original per-part OBJ before merging.
A separated AABB proves a gap. Intersecting boxes still require visual inspection."""
from pathlib import Path
import sys,numpy as np
from roster import roster
from collections import Counter
totals=Counter()
for record in roster():
    key=record['id']
    if len(sys.argv)>1 and key not in sys.argv:continue
    parts={}
    for l in Path(f'build/su_armor/{key}.raw.obj').read_text().splitlines():
        if l.startswith('o '):
            part=parts[l[2:]]=[]
        if l.startswith('v '):
            part.append([float(x) for x in l.split()[1:]])
    bounds=np.array([(np.min(v,axis=0),np.max(v,axis=0)) for v in parts.values()])
    lo,hi=bounds[:,0,:],bounds[:,1,:]
    gaps=np.maximum(lo[:,None,:]-hi[None,:,:],lo[None,:,:]-hi[:,None,:]).max(axis=-1)
    seen=set()
    todo=[0]
    while todo:
        p=todo.pop()
        if p in seen:continue
        seen.add(p)
        todo.extend(i for i in np.flatnonzero(gaps[p]<.00015) if i not in seen)
    miss=Counter(name.rsplit('_',1)[0] for i,name in enumerate(parts) if i not in seen)
    totals.update(miss)
    if miss:print(key,dict(miss))
print('Unconnected groups:',dict(totals))
