"""Original harbour portal crane for Blockbench MCP. Local +Z looks over the quay."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from naval_build import Layout,ROOT
from fleet.common import standard_naval_palette
L=Layout("harbour_crane")
standard_naval_palette(L,hull_col='#a3552e',super_col='#e0a747',steel_col='#49535a')
def bar(name,mat,a,b,w=.09,group='frame'):
    import math
    x,y,z=a
    dx,dy,dz=[n-m for n,m in zip(b,a)]
    dist=math.sqrt(dx*dx+dy*dy+dz*dz)
    assert not dx or not dz
    rot=(math.degrees(math.atan2(dz,dy)),0,0) if not dx else (0,0,-math.degrees(math.atan2(dx,dy)))
    L.box(group,name,mat,x-w,y-.02,z-w,x+w,y+dist+.02,z+w,rot=rot,origin=a)
for s in (-1,1):
    for t in (-1,1):
        x,z=s*1.76,t*1.32
        L.box('frame','shoe','metal',x-.36,0,z-.36,x+.36,.35,z+.36)
        bar('leg','hull',(x,.31,z),(x,5,z),.175)
        for i in range(3):
            bar('cross','super',(x,.36+1.52*i,z),(x,1.88+1.52*i,-z),.056)
        bar('knee','hull',(x,3.12,z),(s*.45,4.89,z),.1)
    L.box('frame','girder','hull',-2,4.71,1.32*s-.21,2,5.08,1.32*s+.21)
L.box('frame','deck','grating',-2.12,5,-1.82,2.12,5.19,1.82)
L.cyl('frame','slew','metal',0,5.43,0,1.34,.5,sides=20)
L.box('frame','cab','super',-1.54,5.66,-1.49,1.54,6.56,1.49)
L.box('frame','glass','window',-1.51,6.56,-1.45,1.51,7.48,1.45)
L.box('frame','roof','steeldeck',-1.66,7.48,-1.63,1.66,7.69,1.63)
for s in (-1,1):
    x=s*.46
    bar('kingpost','hull',(x,7.66,-.92),(x,10.81,-.92),.105)
    bar('stay','metal',(x,10.78,-.92),(x,9.56,6.9),.035)
    bar('stay','metal',(x,10.78,-.92),(x,7.72,-3.2),.035)
    for y in [7.72,8.43]:
        bar('boom','super',(x,y,-3.22),(x,y+1.14,6.9),.083)
    for i in range(12):
        y,z=7.72+i*.095,i*.84-3.2
        bar('web','hull',(x,y+.71*(i%2),z),(x,y+.095+.71*(1-i%2),z+.84),.052)
    for z in [-1.4,0,1.4]:
        bar('mullion','super',(1.51*s,6.54,z),(1.51*s,7.49,z),.046)
    bar('rope','metal',(s*.16,9.1,6.8),(s*.16,3.5,6.8),.027,'cable')
L.box('frame','ballast','steeldeck',-1.23,6.32,-3.36,1.23,7.77,-1.8)
L.cyl('frame','sheave','metal',0,9.15,6.8,.42,1.18,axis='x')
L.box('hook','block','super',-.41,3.22,6.52,.41,3.73,7.08)
for a,b in [((0,3.28,6.8),(0,2.72,6.8)),((0,2.73,6.8),(.33,2.73,6.8)),((.33,2.73,6.8),(.41,3,6.8))]:
    bar('hook','metal',a,b,.066,'hook')
(ROOT/'build/naval/harbour_crane.args.json').write_text(json.dumps(L.args()))
