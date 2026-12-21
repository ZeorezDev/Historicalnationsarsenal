"""Report isolated bounding boxes in raw per-part Blockbench exports, including meshes."""
from pathlib import Path
import numpy as np
def contacts(name):
 data=Path('build/naval/'+name+'.raw.obj').read_text()
 boxes={}
 for raw in data.split('\no ')[1:]:
  points=np.array([list(map(float,v.split()[1:4])) for v in raw.splitlines() if v.startswith('v ')])
  if len(points):boxes[raw.splitlines()[0]]=(points.min(0),points.max(0))
 lo=np.array([v[0] for v in boxes.values()]);hi=np.array([v[1] for v in boxes.values()])
 return {k:v for k,v in boxes.items() if np.all((lo<=v[1]+.035)&(hi>=v[0]-.035),axis=1).sum()<2}
if __name__=='__main__':
 for path in Path('art/blockbench/naval').glob('*.bbmodel'):
  if Path('build/naval/'+path.stem+'.raw.obj').exists():
   parts=contacts(path.stem)
   if parts:print(path.stem,len(parts),list(parts)[:18])
