// Free project via Blockbench MCP, 16 units per block.
if(Project.name!=='de_fi156'||Outliner.elements.length)throw Error("Select empty de_fi156")
Project.texture_width=Project.texture_height=256
const canvas=document.createElement('canvas'); canvas.width=canvas.height=256
const ctx=canvas.getContext('2d')
let seed=156
function rng(){return (seed=seed*16807%2147483647)/2147483647}
const colors=['546048','687355','3d493d','8a9481','353431','565754','242526','131c1e','afc0c1','e3ae42','654932','a9412d','c2cbc6','e9e8d8','567d89','34413b']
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


// Connected elliptical cross-sections, coordinates in blocks.
function loft(label,c,axis,stations) {
 let o=new Mesh({name:label+'_'+(++n),vertices:{}}).addTo(group).init()
 function quad(keys,col) {
  let f=new MeshFace(o,{vertices:keys,texture:tex.uuid}),x=col%4*64+2,y=(col>>2)*64+2
  keys.forEach((key,i)=>f.uv[key]=[x+((i==1||i==2)?60:0),y+(i>1?60:0)])
  o.addFaces(f)
 }
 let prev=null
 for (let [t,u,h,w,r,paint] of stations) {
  let ring=[]
  for(let k=0;k<12;k++){
   let a=(k+.5)*pi/6,U=u+w*cos(a)*1.03528,V=h+r*sin(a)*1.03528
   ring.push(o.addVertices(axis==='z'?v(U,V,t):v(t,V,-U))[0])
  }
  for(let k=0;k<12;k++){
   let j=(k+1)%12
   if(prev)quad([prev[k],prev[j],ring[j],ring[k]],k>=6&&k<11?8:(paint??c))
   else if(k>0&&k<11)quad([ring[0],ring[j],ring[k]],c)
  }
  prev=ring
 }
 for(let k=1;k<11;k++)quad([prev[0],prev[k],prev[k+1]],c)
}
bone('body')
loft('fabric',0,'z',[[-7.79,0,2.34,.06,.08],[-6.8,0,2.29,.145,.19],[-5.55,0,2.18,.2,.27],[-5.24,0,2.15,.228,.294,9],[-3.8,0,2.04,.31,.415],[-2.42,0,1.9,.46,.578,2],[-2.16,0,1.82,.47,.56]])
loft('bonnet',2,'z',[[.46,0,1.92,.498,.53],[.9,0,1.91,.49,.48],[1.51,0,1.91,.44,.42,0],[1.745,0,1.94,.401,.353],[1.823,0,1.95,.33,.31]])
box('keel',8,0,1.24,-.84,.83,.15,2.68)
box('cockpit_roof',0,0,2.87,-.94,1.07,.077,2.24)
box('bulkhead',15,0,1.926,-2.16,.896,1.28,.067)
box('console',4,0,1.977,.394,.895,.61,.136)
for(let i=-2;i<=2;i++) {
 drum('bezel',5,i*.158,2.145,.302,.07,.063,'z',12)
 drum('instrument',7,i*.158,2.145,.263,.057,.026,'z',12)
 box('needle',13,i*.158,2.145,.246,.009,.075,.009,0,0,i*32)
}
for(let z of [-.47,-1.47]){
 box('seat',10,0,1.48,z,.614,.12,.525)
 box('backrest',10,0,1.786,z-.27,.61,.632,.115,9)
 box('column',4,0,1.55,z+.36,.047,.58,.046,-7)
 box('grip',6,0,1.84,z+.335,.245,.052,.059)
 for(let s of [-1,1]){
  box('seat_leg',5,s*.245,1.37,z,.043,.179,.39)
  box('harness',3,s*.165,1.802,z-.215,.056,.624,.042,9)
  box('pedal',5,s*.152,1.366,z+.422,.178,.06,.11)
 }
}
for(let s of [-1,1]) {
 box('lower_panel',0,s*.448,1.528,-.803,.072,.527,2.645)
 box('door_sill',2,s*.502,1.794,-.839,.124,.05,2.595)
 for(let z of [-2.077,-1.059,-.12])box('canopy',2,s*.542,2.331,z,.043,1.052,.046)
 box('windshield',2,s*.514,2.47,.213,.044,1.046,.039,-35)
 box('side_brace',0,s*.568,2.343,-1.57,.025,1.426,.032,44)
 box('latch',5,s*.584,1.829,-.861,.026,.029,.177)
 for(let k=0;k<12;k++)box('rivet',3,s*.487,1.7,.365-k*.215,.015,.022,.022)
 for(let k=0;k<6;k++)box('vent',6,s*(.49-k*.006),1.878,.803+k*.116,.04,.21,.034,18)
 for(let k=0;k<4;k++)drum('exhaust',4,s*.32,1.546,.858+k*.164,.052,.211,'x',10)
 let stations=[[.53,.752,2.77,.8,.152],[2.46,.752,2.78,.8,.148],[4.7,.752,2.79,.8,.13,2],[6.64,.752,2.796,.79,.106],[6.988,.749,2.794,.713,.087],[7.125,.745,2.796,.486,.046,9]]
 if(s<0)stations=stations.reverse().map(a=>[-a[0],...a.slice(1)])
 loft('wing',0,'x',stations)
 box('fixed_slat',1,s*3.78,2.764,.128,6.234,.087,.179,-8)
 box('root_flap',2,s*2.34,2.709,-1.728,3.19,.106,.38,8)
 for(let i=0;i<20;i++) {
  let x=.736+i*.303
  box('rib',1,s*x,2.933-.004*x,-.719,.015,.019,.844)
  if(i%3==0)box('slat_arm',5,s*x,2.719,.016,.04,.04,.217)
  if(i%4==0)box('hinge',5,s*x,2.664,-1.552,.061,.059,.265)
 }
 box('forward_strut',3,s*1.973,2.017,-.124,.067,3.414,.09,0,0,-s*65.5)
 box('aft_strut',3,s*1.973,2.02,-1.174,.063,3.42,.09,0,0,-s*65.5)
 box('gear_leg',2,s*1.13,1.56,-.163,.091,2.857,.102,-8,0,s*24)
 box('oleo',8,s*.892,2.071,-.246,.125,1.357,.141,-8,0,s*24)
 box('axle_truss',5,s*1.079,.848,.011,.062,1.643,.06,0,0,s*51)
 box('axle_rear',5,s*1.079,.848,-.615,.047,2.046,.055,49,0,s*51)
 drum('lamp',s>0?11:14,s*7.103,2.804,-.732,.047,.035)
 box('tailplane',0,s*1.055,2.398,-6.628,1.91,.086,.654)
 box('tail_brace',3,s*.818,2.252,-6.56,.042,1.457,.049,0,0,-s*79)
 for(let i=0;i<5;i++) box('tail_rib',1,s*(.336+i*.363),2.443,-6.632,.022,.013,.547)
}
box('center_post',2,0,2.49,.212,.033,1.04,.046,-35)
box('cowling_intake',7,0,1.81,1.83,.37,.173,.048)
for(let x=-2;x<=2;x++)box('grille',4,x*.063,1.813,1.865,.012,.154,.033)
box('fin',2,0,2.774,-6.824,.132,.887,.763)
box('fin_sweep',0,0,2.766,-6.369,.115,1.056,.293,-24)
box('tail_fork',5,0,1.616,-6.844,.061,1.13,.088,16)
drum('tailwheel',6,0,1.41,-6.958,.158,.098)
drum('hub',5,0,1.41,-6.958,.075,.119)
bone('rudder',0,2.46,-7.21)
for(let i=0;i<7;i++)box('rudder_rib',i==4?9:0,0,2.246+i*.153,-7.525+i*.014,.126,.153,.606-i*.025)
bone('elevator',0,2.396,-6.954)
for(let s of [-1,1])for(let i=0;i<9;i++)box('elevator_frame',i%2?0:2,s*(.232+i*.226),2.388,-7.19,.226,.085,.57-.007*i*i)
for(let s of [-1,1]){
 bone(s<0?'left':'right',s*1.723,.314,0)
 drum('tyre',6,s*1.723,.314,0,.319,.194,'x',24)
 drum('rim',4,s*1.723,.314,0,.183,.214)
 drum('bearing',8,s*1.723,.314,0,.107,.237)
 for(let i=0;i<8;i++)drum('lug',5,s*1.845,.314+.14*cos(i*pi/4),.14*sin(i*pi/4),.019,.039,'x',6)
 bone(s<0?'aileronL':'aileronR',0,2.745,-1.538)
 box('aileron',0,s*5.358,2.745,-1.755,2.794,.085,.436)
 for(let i=0;i<9;i++)box('aileron_seam',1,s*(4.095+i*.313),2.79,-1.756,.013,.009,.399)
}
bone('propeller',0,2.017,1.972)
drum('spinner',5,0,2.017,1.968,.184,.262,'z',18,.041)
for(let s of [-1,1]){
 box('blade',4,0,2.017+s*.74,1.97,.163,1.189,.057,0,15)
 box('safety_tip',9,0,2.017+s*1.395,1.97,.157,.121,.054,0,15)
}

// Rebuild the gear as end-to-end tubes so both struts terminate at the axle.
for(let c of Cube.all.slice()){
 if(c.name.startsWith("axle_rear")||c.name.startsWith("gear_leg")||c.name.startsWith("oleo"))c.remove()
 if(c.name.startsWith("cockpit_roof")){c.from[0]-=.19;c.to[0]+=.19}
 if(c.name.startsWith("door_sill")){c.from[0]-=.14;c.to[0]+=.14}
}
function tube(name,c,a,b,r) {
 let A=new THREE.Vector3(...v(...a)),B=new THREE.Vector3(...v(...b)),L=B.clone().sub(A)
 let q=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),L.clone().normalize())
 let angles=new THREE.Euler().setFromQuaternion(q,'ZYX')
 let o=new Cube({name:name+'_'+(++n),origin:A.clone().lerp(B,.5).toArray(),autouv:0,box_uv:false}).addTo(group).init()
 o.from=o.origin.map((x,i)=>x-(i===1?L.length()/2:8*r));o.to=o.origin.map((x,i)=>2*x-o.from[i])
 o.rotation=[angles.x,angles.y,angles.z].map(a=>a*180/pi)
 for(const f of Object.values(o.faces)){let u=c%4*64,w=(c>>2)*64;f.uv=[u+1,w+1,u+63,w+63];f.texture=tex.uuid}
}
group=Group.all.find(g=>g.name==='body')
for(let s of [-1,1]){
 let axle=[1.723*s,.314,0],top=[.54*s,2.777,-.29]
 tube('gear_leg',2,axle,top,.095)
 tube('piston',8,[1.09*s,1.63,-.155],top,.139)
 tube('axle_rear',5,axle,[.391*s,1.278,-1.289],.054)
 tube('jury',3,[1.98*s,2.003,-1.174],[1.98*s,2.698,-.12],.031)
 tube('jury_forward',3,[1.98*s,2.003,-.124],[1.98*s,2.698,-.12],.031)
}
for (let c of Cube.all) {
 if (c.name.startsWith('gear_leg')) c.to[1]-=.37
 if (c.name.startsWith('jury_forward')) {c.from[0]-=.09;c.to[0]+=.09}
}
Canvas.updateAll()
return [Project.name,Outliner.elements.length,Group.all.length]
