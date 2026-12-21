// Blockbench MCP execute_script on an empty free de_251_8 project. MTS mounts the front wheel parts.
const shell=Project.name==='hna_shell'
if((!shell && Project.name!=='de_251_8') || Outliner.elements.length) throw Error('Select the new empty project')
Project.texture_width=Project.texture_height=256
const canvas=document.createElement('canvas'); canvas.width=canvas.height=256
const ctx=canvas.getContext('2d')
let seed=131
function rng(){return (seed=seed*16807%2147483647)/2147483647}
const colors=['777960','969682','5f624d','625541','363335','514d49','272627','181a1c','7e7b70','b79454','624c38','7a513a','aeb5a0','e6e5d7','28897f','494332']
colors.forEach((hex,i)=>{
  const x=i%4*64,y=(i>>2)*64
  ctx.fillStyle='#'+hex;ctx.fillRect(x,y,64,64)
  for(let k=0;k<1150;k++){
    ctx.fillStyle=rng()<.53?'#1e191415':'#ffefc412'
    ctx.fillRect(x+1+Math.floor(rng()*59),y+1+Math.floor(rng()*59),k%3+1,k%2+1)
  }
  ctx.strokeStyle='#110e0a40';ctx.strokeRect(x+1,y+1,62,62)
  ctx.fillStyle='#ffe7b465';ctx.fillRect(x+1,y+1,61,1)
})
const tex=new Texture({name:Project.name+'.png',width:256,height:256}).fromDataURL(canvas.toDataURL()).add(false)
const v=(x,y,z)=>[-16*x,16*y,-16*z],pi=Math.PI,cos=Math.cos,sin=Math.sin
let group,n=0
function bone(name,x=0,y=0,z=0){group=new Group({name,origin:v(x,y,z)}).init()}
function box(name,c,x,y,z,w,h,d,rx=0,ry=0,rz=0){
  const o=new Cube({name:name+'_'+(++n),from:v(x+w/2,y-h/2,z+d/2),to:v(x-w/2,y+h/2,z-d/2),origin:v(x,y,z),rotation:[-rx,ry,-rz],autouv:0,box_uv:false}).addTo(group).init()
  for(const f of Object.values(o.faces)){
    let a=c%4*64,b=(c>>2)*64
    f.uv=[a+1,b+1,a+63,b+63];f.texture=tex.uuid
  }
}
// Each rim is a closed polygonal mesh. Quad and triangle winding faces outwards.
function drum(name,c,x,y,z,r,l,axis='x',s=16,r2=r){
  let o=new Mesh({name:name+'_'+(++n),origin:v(x,y,z),vertices:{}}).addTo(group).init()
  let a=c%4*64,b=(c>>2)*64
  function face(keys,uv){
    let f=new MeshFace(o,{vertices:keys,texture:tex.uuid})
    keys.forEach((k,i)=>f.uv[k]=[a+2+60*uv[i][0],b+2+60*uv[i][1]])
    o.addFaces(f)
  }
  const add=(u,q,t)=>o.addVertices(axis==='x'?v(t,u,q):axis==='y'?v(q,t,u):v(u,q,t))[0]
  let rings=[]
  for(let j=0;j<2;j++){
    const t=(j-.5)*l,rad=j?r2:r,center=add(0,0,t),ring=[]
    for(let i=0;i<s;i++)ring.push(add(rad*cos(i*2*pi/s),rad*sin(i*2*pi/s),t))
    rings.push(ring)
    for(let i=0;i<s;i++){
      let k=(i+1)%s,uv=u=>[.5+.49*cos(u*2*pi/s),.5+.49*sin(u*2*pi/s)]
      face([center,ring[j?i:k],ring[j?k:i]],[[.5,.5],uv(j?i:k),uv(j?k:i)])
    }
  }
  for(let i=0;i<s;i++){
    let k=(i+1)%s
    face([rings[0][i],rings[0][k],rings[1][k],rings[1][i]],[[0,0],[1,0],[1,1],[0,1]])
  }
}
bone('hull')
box('floor',3,0,.67,-.33,1.38,.15,5.15)
box('sump',4,0,.561,1.92,1.08,.32,1.918)
box('grille',2,0,.87,2.82,1.21,.84,.125,15)
box('hood',0,0,1.344,2.013,1.164,.11,1.62,7)
box('hood_seam',2,0,1.402,2.013,.041,.024,1.624,7)
box('dash',2,0,1.232,1.191,1.594,.406,.116)
box('windscreen',0,0,1.534,1.123,1.624,.469,.109,22)
box('roof',1,0,1.761,.646,1.53,.069,.859)
box('bumper',5,0,.508,2.862,1.94,.131,.141)
for(let i=0;i<8;i++)box('louvre',4,0,.77+.058*i,2.93-.015*i,.92,.029,.059,15)
for(let i=0;i<10;i++)box('plank',10,0,.756,-2.71+i*.32,1.253,.042,.309)
for(let s of [-1,1]){
 let side=s>0?'l':'r'
 box('sill',3,s*.607,.87,-.883,.124,.46,3.954)
 box('lower_plate',2,s*.842,1.192,-.866,.077,.677,4.083,0,0,-s*34)
 box('upper_plate',0,s*.9,1.583,-.877,.083,.444,4.066,0,0,s*34)
 box('rim',1,.801*s,1.759,-.896,.117,.053,4.053)
 box('hood_side',0,.616*s,1.029,2,.082,.665,1.612,0,0,s*9)
 box('shoulder',2,.765*s,1.214,1.324,.304,.378,.461,0,s*26)
 box('slit',7,s*.41,1.578,1.176,.468,.101,.065,22)
 box('visor',1,s*.41,1.663,1.21,.563,.07,.17,14)
 box('locker_base',2,s*.911,.851,-1.172,.38,.067,3.533)
 for(let i=0;i<4;i++){
  let z=-2.496+.871*i
  box('locker',i%2?2:0,s*.956,1.046,z,.277,.314,.857)
  box('handle',4,s*1.102,1.146,z,.037,.055,.195)
  for(let u of [-.307,.307])box('hinge',5,s*1.106,.923,z+u,.03,.068,.107)
 }
 for(let i=0;i<2;i++){
   let z=-.436-i*1.716
   drum('marker',13,s*1.069,1.419,z,.216,.076,'x',20)
   box('medic',14,s*1.111,1.419,z,.023,.314,.093)
   box('medic',14,s*1.114,1.419,z,.022,.093,.314)
 }
 box('lamp_support',3,s*.842,1.064,2.469,.073,.312,.074)
 drum('headlight',2,s*.842,1.217,2.469,.112,.179,'z')
 drum('lamp',13,s*.842,1.217,2.568,.095,.022,'z')
 box('guard',1,s*.857,.947,2.112,.451,.064,1.027)
 box('guard_slope',2,s*.857,.83,2.806,.448,.064,.419,37)
 box('step',2,s*.857,.812,1.299,.426,.064,.688,-23)
 drum('guide',5,s*1.033,1.225,2.6,.017,.583,'y',8)
 drum('marker_ball',13,s*1.033,1.537,2.6,.032,.048,'y',8)
 box('seat',10,s*.399,.899,.679,.492,.121,.545)
 box('seat_back',10,s*.399,1.122,.404,.479,.52,.079,-6)
 box('seat_frame',5,s*.399,.791,.68,.301,.131,.324)
 box('control',5,s*.396,.978,.98,.052,.408,.058)
 drum('dial',6,s*.396,1.307,1.124,.094,.053,'z')
 for(let y of [.941,1.367]){
    box('stretcher',12,.421*s,y,-1.434,.484,.066,2.107)
    box('pillow',13,.421*s,y+.07,-.62,.398,.094,.381)
    for(let b of [-1,1]){
      drum('stretcher_handle',10,s*.421+b*.246,y,-1.439,.027,2.516,'z',8)
      box('strap',3,.421*s,y+.037,-1.44+b*.469,.488,.025,.074)
    }
 }
 for(let z of [-2.402,-.46]){
    box('stand',5,.625*s,1.217,z,.053,.982,.054)
    box('crossbar',5,.41*s,.892,z,.49,.067,.073)
    box('crossbar',5,.41*s,1.32,z,.49,.067,.073)
 }
 for(let z of [-2.68,-1.42,-.14]){
    box('bow_leg',5,.764*s,1.868,z,.035,.258,.046)
    box('bow_bend',5,.66*s,2.055,z,.038,.271,.046,0,0,s*53)
    box('bow_roof',5,.28*s,2.13,z,.559,.033,.046)
 }
 drum('tail',11,s*.895,1.291,-2.931,.069,.085,'z')
 for(let i=0;i<7;i++){
   let z=-2.433+i*.446, y=.37+(i==6?.104:0), x=s*(i%2?.838:.925)
   bone('$wheel_'+side+i,x,y,z)
   drum('tyre',6,x,y,z,.314,.166,'x')
   drum('disc',0,x+s*.092,y,z,.275,.044,'x')
   drum('axle',2,x+s*.136,y,z,.092,.052,'x')
   for(let k=0;k<8;k++)drum('hole',4,x+s*.118,y+.191*cos(pi*k/4),z+.191*sin(pi*k/4),.043,.017,'x',8)
 }
 for(let j of [-1,1]){
   bone(j>0?'$track_'+side:'$lower_'+side)
   for(let k=0;k<22;k++){
     let z=-2.448+.127*k
     box('pad',4,s*.899,j>0?.742:.044,z,.39,.062,.121)
     box('rib',5,s*.899,j>0?.779:.013,z,.379,.025,.041)
   }
 }
 bone('end_'+side)
 for(let j of [-1,1])for(let k=0;k<9;k++){
   let t=(k+.5)*pi/9
   box('link',4,s*.899,.393+.348*cos(t),(j>0?.219:-2.449)+j*.349*sin(t),.385+.008*(k%2),.064,.121,j*t*180/pi)
 }
 bone('$door_'+side,s*.773,1.231,-2.89)
 box('door',0,s*.384,1.231,-2.9,.761,1.048,.077)
 box('rail',2,s*.384,1.696,-2.95,.742,.073,.041)
 box('catch',4,s*.104,1.326,-2.962,.143,.041,.046)
 for(let y of [.837,1.581])box('hinge',3,s*.703,y,-2.957,.176,.073,.065)
}
bone('$steering_wheel',.399,1.22,.956)
drum('hub',4,.399,1.22,.956,.046,.18,'z')
for(let i=0;i<12;i++){
 let t=i*pi/6
 box('steering',4,.399+.17*cos(t),1.22+.17*sin(t),.956,.027,.092,.027,0,0,i*30)
 if(i%3==0)box('spoke',5,.399+.085*cos(t),1.22+.085*sin(t),.956,.169,.019,.019,0,0,i*30)
}
Canvas.updateAll()
if(Project.name!=='de_251_8')throw Error()
for(let c of Cube.all){
 if(c.name.startsWith("bow_bend_")){c.from[2]-=.12;c.to[2]+=.12}
 if(c.name.startsWith("hinge_")){c.from[1]+=.105;c.to[1]+=.105}
 if(c.name.startsWith("locker_base"))c.to[2]-=.28
 if(c.name.startsWith("medic_")&&c.to[1]-c.from[1]>3){c.from[0]-=.13;c.to[0]+=.13}
}
Canvas.updateAll()
let alt=0
for(let c of Cube.all){
 if(c.name.startsWith("steering_")||c.name.startsWith("spoke_")){
   let z=c.name.startsWith("steering_")?(alt++%2?.06:0):(c.rotation[2]%180?.1:0)
   c.from[2]-=z;c.to[2]+=z
 }
}
Canvas.updateAll()
return [Project.name,Outliner.elements.length,Group.all.length]
