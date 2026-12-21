// Live Blockbench MCP execute_script body. Open a new empty free project named de_tiger_i or hna_shell.
const shell=Project.name==='hna_shell'
if((!shell && Project.name!=='de_tiger_i') || Outliner.elements.length) throw Error('Select the new empty project')
Project.texture_width=Project.texture_height=256
const canvas=document.createElement('canvas'); canvas.width=canvas.height=256
const ctx=canvas.getContext('2d')
let seed=131
function rng(){return (seed=seed*16807%2147483647)/2147483647}
const colors=['af9567','c4ac7b','89754f','625541','363335','514d49','272627','181a1c','7e7b70','b79454','624c38','7a513a','aeb5a0','e2c58b','975a42','494332']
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
if(shell){
  bone('projectile')
  drum('casing',5,0,0,-.045,.064,.23,'z',12)
  drum('driving_band',9,0,0,-.12,.067,.032,'z',12)
  drum('cap',8,0,0,.115,.064,.09,'z',12,.022)
  drum('nose',4,0,0,.175,.022,.03,'z',12,.003)
  drum('tracer',13,0,0,-.163,.032,.006,'z',12)
}else{
bone('$hull')
box('belly',3,0,.5,0,2.08,.16,5.22)
box('rear_bulkhead',2,0,1,-2.67,2.13,1.06,.22,-10)
box('bow',2,0,.84,2.75,2.12,.83,.18,-31)
box('glacis',0,0,1.24,2.57,2.2,.17,.95,14)
box('driver_plate',0,0,1.56,2.15,3.1,.52,.18,-8)
box('firewall',3,0,1.16,-1.42,2.04,1.23,.14)
box('engine_deck',0,0,1.56,-2.07,3.12,.45,1.61)
box('front_deck',1,0,1.77,1.71,3.12,.085,.98)
box('deck',0,0,1.755,-.055,3.13,.085,2.62)
box('driver_visor',3,.72,1.59,2.29,.54,.24,.13)
box('armoured_glass',7,.72,1.62,2.365,.38,.07,.027)
box('brow',1,.72,1.73,2.36,.55,.045,.17)
drum('ball_mount',2,-.72,1.55,2.31,.186,.18,'z')
drum('bow_mg',5,-.72,1.55,2.57,.044,.48,'z',10)
for(const sign of [-1,1]){
  let X=sign
  box('lower_wall',3,X,1,0,.11,.94,5.38)
  box('sponson',0,1.32*X,1.554,-.33,.48,.4,4.94)
  box('rail',2,1.56*X,1.45,-.34,.055,.086,4.98)
  box('rear_guard',0,X*1.44,1.31,-2.94,.68,.08,.39,-17)
  box('front_guard',1,X*1.44,1.32,2.82,.68,.08,.62,16)
  for(let i=0;i<5;i++){
    box('skirt',i%2?0:2,1.666*X,1.38,i*1.09-2.345,.29,.06,1.074,0,0,-X*19)
    for(let z of [-.4,.4])box('skirt_bolt',1,1.798*X,1.35,i*1.09-2.345+z,.04,.035,.037)
  }
  for(let i=0;i<2;i++){
    box('radiator',4,1.04*X,1.8,-1.7-i*.78,.8,.046,.67)
    for(let k=0;k<10;k++)box('louvre',3,1.04*X,1.84,-1.99-i*.78+k*.064,.77,.047,.031,18)
  }
  drum('exhaust',11,.65*X,1.27,-2.954,.145,1.04,'y')
  drum('shield',2,.65*X,1.21,-2.954,.201,.85,'y')
  drum('stack',4,.65*X,1.806,-2.954,.124,.075,'y')
  drum('cap',3,.65*X,1.859,-2.954,.17,.042,'y')
  box('toolbox',2,1.24*X,1.6,-2.94,.44,.39,.3)
  box('lid',1,1.24*X,1.82,-2.94,.46,.055,.31)
  for(let i=0;i<3;i++)box('latch',3,X*(1.11+i*.124),1.72,-3.099,.034,.14,.025)
  box('headlamp_bracket',2,X*1.36,1.56,2.39,.086,.34,.09)
  drum('headlamp',3,X*1.36,1.73,2.42,.111,.155,'z')
  drum('lens',12,X*1.36,1.73,2.5,.092,.014,'z')
  for(let z of [1.6,.42,-.45]){
    box('seat',10,X*.59,.86,z,.5,.14,.45)
    box('back',10,X*.59,1.11,z-.234,.49,.48,.085,-7)
    drum('post',5,X*.59,.71,z,.062,.28,'y',8)
  }
  for(let i=0;i<2;i++)box('control_lever',4,X*.56+.167*(i?1:-1),1.05,1.91,.037,.46,.044,12)
  drum('cable',5,X*1.425,1.838,.09,.034,3.29,'z',8)
  for(let z of [-1.33,-.4,.8,1.5])box('clamp',2,X*1.425,1.841,z,.097,.079,.045)
  drum('roof_hatch',0,X*.73,1.836,1.71,.323,.059,'y')
  box('periscope',3,X*.73,1.892,1.85,.227,.09,.1)
  for(let i=0;i<5;i++)box('spare_link',5,X*(.11+i*.22),1.216,2.765,.209,.103,.323,14)
}
bone('$turret',0,1.81,.22)
drum('race',4,0,1.839,.22,1.092,.105,'y',32)
drum('turret',0,0,2.214,.22,1.144,.683,'y',32,1.106)
drum('roof',1,0,2.573,.22,1.116,.062,'y',32)
box('rear_bin',0,0,2.281,-1.003,1.527,.465,.52)
box('bin_lid',2,0,2.531,-1.003,1.554,.055,.553)
for(let x of [-.612,-.3,.3,.612])box('strap',3,x,2.306,-1.27,.052,.46,.031)
for(let x of [-1,1]){
  box('port',2,x*1.121,2.3,.23,.075,.247,.39)
  box('slit',7,x*1.165,2.32,.23,.032,.061,.26)
  for(let i=0;i<3;i++)drum('smoke_pod',3,x*(1.011-.048*i),2.519,.8+i*.114,.065,.265,'y',10)
}
drum('cupola',2,.439,2.75,-.17,.367,.294,'y',20)
for(let k=0;k<6;k++){
  let t=pi*k/3
  box('viewport',7,.439+.356*sin(t),2.775,-.17+.356*cos(t),.186,.081,.048,0,60*k)
}
drum('rim',1,.439,2.905,-.17,.386,.05,'y',20)
drum('fan',2,0,2.656,.716,.165,.12,'y')
drum('vent',1,0,2.732,.716,.18,.044,'y')
bone('$hatch',.439,2.94,-.51)
drum('hatch',0,.439,2.953,-.17,.35,.051,'y',20)
box('handle',3,.439,2.987,-.1,.16,.026,.038)
bone('$loader',-.8,2.61,.1)
box('loader_door',0,-.54,2.638,.1,.54,.07,.58)
box('hinge',3,-.8,2.69,.1,.068,.06,.37)
bone('$cannon',0,2.21,1.325)
box('mantlet',2,0,2.221,1.27,1.57,.59,.353)
box('mantlet_face',0,0,2.221,1.456,1.483,.502,.082)
for(let x of [-.673,.673])for(let y of [2.052,2.388])drum('bolt',3,x,y,1.51,.041,.042,'z',8)
drum('sight',7,.479,2.27,1.506,.059,.036,'z')
drum('collar',2,0,2.21,1.642,.234,.346,'z',20,.157)
bone('$secondary',-.45,2.21,1.49)
drum('coax',5,-.45,2.21,1.728,.045,.48,'z',12)
drum('coax_tip',7,-.45,2.21,1.972,.049,.048,'z',12)
bone('$recoil',0,2.21,1.325)
drum('sleeve',0,0,2.21,2.393,.128,1.386,'z',20,.109)
drum('barrel',1,0,2.21,3.955,.09,1.842,'z',20,.078)
for(let z of [1.9,3.065,4.819])drum('ring',2,0,2.21,z,z<4?.134:.1,.071,'z',20)
drum('brake',3,0,2.21,5.04,.127,.41,'z')
for(let z of [4.9,5.085,5.25])drum('brake_ring',2,0,2.21,z,.153,.069,'z')
drum('bore',7,0,2.21,5.288,.094,.008,'z')
for(let X of [-1,1]){
 const side=X>0?'l':'r'
 for(let i=0;i<10;i++){
   const end=i>=8,y=end?.811:.493,z=end?(i===8?2.672:-2.662):i*.583-2.04
   const x=X*(end?1.444:i%2?1.539:1.295),r=end?.426:.413
   bone('$wheel_'+side+i,x,y,z)
   drum('rim',end?5:6,x,y,z,r,end?.427:.229,'x',20)
   drum('disc',i%2?0:2,x+X*(end?.21:.119),y,z,r-.037,.04,'x',20)
   drum('inset',3,x+X*(end?.24:.147),y,z,.273,.026,'x')
   drum('hub',1,x+X*(end?.27:.17),y,z,.143,.084,'x')
   for(let k=0;k<8;k++){
     let t=k*pi/4
     drum('stud',end?4:2,x+X*(end?.256:.163),y+.215*cos(t),z+.215*sin(t),end?.052:.026,.031,'x',6)
   }
 }
 bone('$track_'+side)
 function link(y,z,angle){
   box('track',4,X*1.423,y,z,.704,.077,.164,angle)
   box('cleat',5,X*1.423,y+.048*cos(angle*pi/180),z+.048*sin(angle*pi/180),.71,.035,.052,angle)
 }
 for(let i=0;i<32;i++)link(1.28,-2.604+i*.168,0)
 for(let i=0;i<26;i++)link(.055,-2.0625+i*.165,180)
 for(let s of [-1,1]){
   for(let i=0;i<8;i++){
     let t=(i+.5)*.318
     link(.811+.469*cos(t),s*(2.672+.469*sin(t)),s*t*180/pi)
   }
   for(let i=0;i<5;i++)link(.097+i*.095,s*(2.212+i*.16),s*149)
 }
}
}
if(!shell){
if(Project.name!=='de_tiger_i')throw Error()
for(const c of Cube.all){
 if(c.name.startsWith('spare_link')){c.from[1]+=1.88;c.to[1]+=1.88;c.origin[1]+=1.88}
 if(c.name.startsWith('track_')||c.name.startsWith('cleat_')){
  let side=c.parent.name.slice(-1),z=Math.abs(c.origin[2]/16)
  if(c.rotation[0]==-180){
    let name='$lower_'+side
    c.addTo(Group.all.find(g=>g.name==name)||new Group({name}).init())
  } else if(c.rotation[0]!=0)c.addTo(Group.all.find(g=>g.name=='$hull'))
 }
}

let j=0
for(let c of Cube.all){
 c.inflate=0
 if(c.name.startsWith('track_')||c.name.startsWith('cleat_')){
   let z=.052*(j++%5)
   c.from[0]+=z;c.to[0]-=z
 }
 if(c.name.startsWith('sponson_')){c.from[0]+=.12;c.to[0]-=.12}
}

{
if(Project.name!=='de_tiger_i')throw Error()
let j=0
for(let c of Cube.all){
 if(c.name.startsWith('track_')||c.name.startsWith('cleat_')){
   let x=c.origin[0], w=c.name.startsWith('track_')?5.54+.085*(j++%3):5.28
   c.from[0]=x-w;c.to[0]=x+w
 }
}

}
for(let c of Cube.all)if(c.name.startsWith("front_guard_")){c.from[0]-=.34;c.to[0]+=.34}
Canvas.updateAll()
}
Canvas.updateAll()
if(!shell){if(Project.name!=='de_tiger_i')throw Error()
for(let c of Cube.all){
 if(c.name.startsWith('control_lever_'))c.from[1]=8.8
 if(c.name.startsWith('headlamp_bracket_'))c.from[1]=19.8
 if(c.name.startsWith('clamp_'))c.from[1]=28
}
Canvas.updateAll()}
return [Project.name,Outliner.elements.length,Group.all.length,tex.width,tex.height]

