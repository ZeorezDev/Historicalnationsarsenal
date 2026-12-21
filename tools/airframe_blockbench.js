// Blockbench MCP execute_script, one Free model per airframe. Geometry in metres, nose +Z in IA.
const {id,n,index}=params
const [W,L,H,B,Y,N,P,A,C,T,S,E,D,Q,R,pitch]=n
const key=id.slice(3), is=(...ids)=>ids.includes(key)
const transport=index>=18&&index<=22, twin=is('bf110','he162','do17','do217','ju90','si204','fw189')
const tail=N-L, jet=!D, open=is('hs126','bu131'), boat=is('fw189'), big=is('me323'), rear=boat?-2.4:tail
const fixed=is('ju52','ju87','bu131','hs126','me323'),axis=Y+A
const {sin,cos,PI:pi,max,min}=Math, sides=[-1,1],v=(x,y,z)=>[-16*x,16*y,-16*z]
newProject(Formats.free)
Project.name=id
Project.texture_width=Project.texture_height=512
const cv=document.createElement('canvas');cv.width=cv.height=512;let ctx=cv.getContext('2d')
let seed=457+index*7919
const rand=()=> (seed=seed*16807%2147483647)/2147483647
const camo=transport?['#859088','#a2aaa1','#445353']:index<4?['#606954','#76816a','#39483e']:index<10?['#5b6968','#79817a','#3d4b4e']:['#495541','#657356','#323f34']
const colors=[...camo,'#b7c6c8','#222629','#4c5353','#141b1d','#81949b','#a6b4b2','#e9b337','#754e36','#ae4234','#759baf70','#eeeadd','#314149','#282f30',camo[0],camo[1],camo[2],camo[0],camo[1],camo[2],'#353e40','#879290','#273134']
for(let [i,color] of colors.entries()){
 let x=(i%5)*100,y=Math.floor(i/5)*100
 ctx.save();ctx.translate(x,y);ctx.beginPath();ctx.rect(0,0,100,100);ctx.clip()
 ctx.fillStyle=color;ctx.fillRect(0,0,100,100)
 if(i==12){ctx.fillStyle='#d2eeff44';ctx.fillRect(4,5,5,90);ctx.restore();continue}
 if(i>=16&&i<=21&&!is('bf109_e')){
  ctx.fillStyle=camo[(i+1)%3];ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(97,0);ctx.lineTo(100,28+rand()*36);ctx.lineTo(0,18+rand()*40);ctx.fill()
 }
 for(let j=0;j<950;j++){ctx.fillStyle=rand()<.5?'#e8ebcb12':'#16141616';ctx.fillRect(rand()*100,rand()*100,1+rand()*3,1.7)}
 if(![4,6,10,13].includes(i)){
  ctx.strokeStyle='#0c171a77';ctx.strokeRect(2,2,96,96)
  for(let a=6;a<99;a+=9)for(let b of [5,94]){ctx.fillStyle='#10130f95';ctx.fillRect(a,b,2,2);ctx.fillRect(b,a,2,2);ctx.fillStyle='#fffffb55';ctx.fillRect(a,b+1,2,1)}
  if(is('ju52')||i==22)for(let j=4;j<99;j+=5){ctx.fillStyle='#20252445';ctx.fillRect(0,j,100,2)}
 }
 if(i===23){ctx.fillStyle='#ece8d5';ctx.font='bold 67px sans-serif';ctx.textAlign='center';ctx.fillText(String(index+11),50,74)}
 if(i===24){for(let j=0;j<12;j++){ctx.fillStyle='#f3efe2';ctx.fillRect(49+39*cos(j*pi/6),49+39*sin(j*pi/6),3,4)}ctx.fillStyle='#f5c35b';ctx.fillRect(48,16,4,36)}
 ctx.restore()
}
const tex=new Texture({name:id+'.png',width:512,height:512}).fromDataURL(cv.toDataURL()).add(false)
let g,count=0
function bone(name,x=0,y=0,z=0){g=new Group({name,origin:v(x,y,z)}).init()}
function paint(f,i){let u=i%5*100,w=Math.floor(i/5)*100;f.uv=[u+1,w+1,u+99,w+99];f.texture=tex.uuid}
function box(name,i,x,y,z,w,h,d,rot=[0,0,0]){
 let a=new Cube({name:name+'_'+ ++count,from:v(x+w/2,y-h/2,z+d/2),to:v(x-w/2,y+h/2,z-d/2),origin:v(x,y,z),rotation:rot,autouv:0,box_uv:false}).addTo(g).init()
 for(let f of Object.values(a.faces))paint(f,i)
 return a
}
function link(label,i,a,b,r,d=r){
 const p=new THREE.Vector3(...v(...a)),q=new THREE.Vector3(...v(...b)).sub(p),rot=new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),q.clone().normalize()),'ZYX')
 box(label,i,...a.map((t,j)=>(b[j]+t)/2),r,q.length()/16,d,[rot.x,rot.y,rot.z].map(t=>t*180/pi))
}
// Continuous elliptical sections. X stations use negated chord coordinates, Y stations put the chord along Z.
function hull(label,ax,stations,col=0,m=12){
 let mesh=new Mesh({name:label+'_'+ ++count,vertices:{}}).addTo(g).init()
 function face(keys,i){let f=new MeshFace(mesh,{vertices:keys,texture:tex.uuid}),u=i%5*100+1,w=Math.floor(i/5)*100+1
 keys.forEach((key,j)=>f.uv[key]=[u+((j===1||j===2)?98:0),w+(j>1?98:0)]);mesh.addFaces(f)}
 let old
 for(let [t,a,b,r,h,c=col] of stations.sort((a,b)=>a[0]-b[0])){
  let ring=[]
  for(let j=0;j<m;j++){
   let theta=(2*j+1)*pi/m,u=a+r*cos(theta)/cos(pi/m),w=b+h*sin(theta)/cos(pi/m)
   // Drop the upper nose line below the seated eye while retaining the belly contour.
   if(label==='forebody' && w>cy+.38) w=cy+.38+(w-cy-.38)*.09
   ring.push(mesh.addVertices(ax==='z'?v(u,w,t):ax==='x'?v(t,w,-u):v(w,t,u))[0])
  }
  for(let j=0;j<m;j++){let k=(j+1)%m
   if(ax==="z" && c>=16 && c<=21)c=Math.abs(index+Math.round(t*7)+30)%3
   if(old)face([old[j],old[k],ring[k],ring[j]],ax!=='y'&&j>=m/2&&j<m-1&&(c<=2||c>=16&&c<22)?3:c)
   else if(j>0&&k)face([ring[0],ring[k],ring[j]],c)
  }
  old=ring
 }
 for(let j=1;j<m-1;j++)face([old[0],old[j],old[j+1]],col)
}
function drum(label,c,x,y,z,r,d,ax='z',r2=r){
 let [t,a,b]=ax==='z'?[z,x,y]:[x,-z,y]
 hull(label,ax,[[t-d/2,a,b,r,r],[t+d/2,a,b,r2,r2]],c,16)
}
const wide=Q>1&&B>=1.5,cy=big?Y+1.83:Y, step=transport?1.13:.93
const floor=cy-(wide?.46:.49),cab=big?2.22:wide?B*.84:B*.96
let end=P-(Math.ceil(Q/(wide?2:1))-1)*step-.53,front=min(N-.18,P+.82)
const windowNose=is('ju88','he111','do17','do217','he177','ar234','si204','fw189')
const seats=[]
bone('body')
const radius=B*.52
let empY=boat?Y+.19:Y+B*.23
if(!boat)hull('tapered_rear','z',[[tail+.18,0,empY,.08,.11],[tail+.14*L,0,empY,.16*B,.22*B],[tail+.26*L,0,Y+.1*B,.245*B,.32*B,2],[tail+.28*L,0,Y+.095*B,.26*B,.33*B,index<10?9:1],[end-.28,0,Y,B*.46,radius,16],[end+.03,0,Y,B*.5,radius,1]])
else hull('observation_cone','z',[[rear,0,Y+.15,.11,.13],[end,0,Y,.68,.71]],12)
const noseMotor=D&&E%2, cap=noseMotor?N-.39:N
hull('forebody','z',[[front-.04,0,Y,B*.49,radius],[(front+cap)/2,0,Y,B*.47,radius*.96,windowNose?12:17],[cap,0,Y,noseMotor?B*(is('bf109_e','bf109_f','bf109_g','bf109_k','ar96','bu131')?.29:.47):.07,noseMotor?B*.4:.1,windowNose?12:is('bf109_e')?9:2]])
const belly=Y-radius
box('lower_deck',3,0,(belly+floor)/2,(front+end)/2,B*.86,max(.08,floor-belly),front-end-.032)
if(big){
 box('cargo_floor',5,0,.84,.36,4.65,.17,16)
 for(let s of sides){box('cargo_side',16,2.34*s,2.8,.36,.16,4.12,16);for(let j=-7;j<8;j++)box('deck_rib',7,s*2.19,2.72,j,.13,3.76,.09)}
 box('hold_ceiling',0,0,4.7,.36,4.62,.16,16)
}
box('cabin_floor',15,0,floor,(front+end)/2,cab,.09,front-end-.01)
const top=floor+(transport?1.86:1.58)
for(let s of sides){
 let x=s*cab*.49
 box('sill',1,x,floor+.26,(front+end)/2,.071,.53,front-end+.028)
 box('rail',5,x,floor+.54,(front+end)/2,.081,.055,front-end+.015)
 if(!open){
  let frames=is('bf109_f','bf109_k','fw190_d','ta152','me262','he162')?1:max(2,Math.round((front-end)/.72))
  for(let j=0;j<=frames;j++){
   let z=end+(front-end)*j/frames
   link('arch',2,[x,floor+.54,z],[x*.77,top,z+(j===frames?-.31:j===0?.14:0)],.045)
   if(s>0)box('roof_bar',2,0,top,z+(j===frames?-.31:j===0?.14:0),cab*.79,.047,.043)
  }
  link('canopy_rail',2,[x*.77,top,end+.14],[x*.77,top,front-.31],.047)
 }
}
bone('glass')
if(!open){
 let z0=end,z1=front
 for(let s of sides)link('glazing',12,[s*cab*.49,floor+.54,(z0+z1)/2],[s*cab*.377,top,(z0+z1)/2],.012,z1-z0-.03)
 box('skylight',transport?1:12,0,top-.014,(z0+z1-.17)/2,cab*.74,.017,z1-z0-.45)
 link('windscreen',12,[0,floor+.52,z1],[0,top,z1-.31],cab*.91,.014)
 link('rear_light',12,[0,floor+.52,z0],[0,top,z0+.14],cab*.88,.018)
}else for(let i=0;i<Q;i++)box('wind_deflector',12,0,floor+.81,P+.48-i*step,.67,.45,.024,[-14,0,0])
bone('cockpit')
for(let j=0;j<Q;j++){
 let z=P-Math.floor(j/(wide?2:1))*step,x=wide?(j%2?-1:1)*cab*.24:0
 seats.push([x,floor+.07,z])
 box('cushion',10,x,floor+.16,z,.56,.18,.48)
 box('back',10,x,floor+.44,z-.27,.55,.68,.092,[6,0,0])
 for(let s of sides)box('harness',7,x+s*.155,floor+.48,z-.21,.055,.58,.024,[6,0,0])
 if(j>=(wide?2:1))continue
 box('dashboard',4,x,floor+.68,z+.59,.69,.4,.115)
 for(let a=-2;a<=2;a++)for(let b=0;b<2;b++){
  let u=x+a*.129,h=floor+.602+b*.155
  drum('bezel',7,u,h,z+.52,.058,.035)
  box('dial',24,u,h,z+.499,.093,.093,.009)
  box('pointer',13,u,h,z+.491,.008,.057,.006,[0,0,a*35+b*20])
 }
 box('stick',5,x,floor+.38,z+.29,.038,.67,.043)
 box('grip',4,x,floor+.71,z+.29,.215,.042,.045)
 for(let s of sides)box('pedal',7,x+s*.148,floor+.14,z+.5,.18,.07,.1)
}

// Wing stations and moving surfaces share the hinge line.
const rootZ=jet?.54:-.43
const zAt=u=>rootZ-S*u, yAt=u=>axis+(is('ju87')?(u<.34?-2.15*u:-.73+(u-.34)*1.38):u*W*.028)+(is('he162')&&u>.91?-(u-.91)*2.7:0)
const chord=u=>(C+(T-C)*u)*(is('bf109_e','ju52','ju90','bu131')||u<.89?1:u>.98?.46:.87)
for(let s of sides){
 bone('wing'+(s>0?'L':'R'))
 for(let upper of is('bu131')?[0,1]:[0]){
 let lift=upper*1.34,offset=upper*.42
 hull('airfoil','x',[0,.18,.34,.53,.72,.89,.96,1].map((u,i)=>[s*max(.001,u*W/2),-zAt(u)-offset-(u>.52?.032:0),yAt(u)+lift,chord(u)*.5,chord(u)*.069,[0,17,2,16,0,18,1,index===0?9:2][i]]))
 let u=.7,z=zAt(u)+offset,y=yAt(u)+lift+chord(u)*.069+.021,sz=chord(u)*.56
 if(!transport){
  for(let h of [0,1]){
   box('outline',13,s*u*W/2,y+.002*h,z,sz*(h?.32:1),.022,sz*(h?1:.32),[0,0,-s*3.2])
   box('cross',6,s*u*W/2,y+.017+.002*h,z,sz*(h?.17:1),.014,sz*(h?1:.17),[0,0,-s*3.2])
  }
 }
 }
 let hinge=zAt(.74)-chord(.74)*.46
 bone(s===1?'aileronL':'aileronR',s*.37*W,yAt(.74),hinge)
 hull('aileron','x',[.54,.74,.9,.96].map(u=>[s*u*W/2,-zAt(u)+chord(u)*.53,yAt(u),chord(u)*.097,chord(u)*.027]),1,8)
 bone('details'+(s>0?'L':'R'))
 box('nav',s>0?11:1,s*(W/2-.05),yAt(1),zAt(1),.106,.081,.13)
 if(is('bu131','hs126')){
  for(let a of [-1,1]){
   let top=[s*W*.31,yAt(.62)+(open&&is('bu131')?1.34:0),zAt(.62)+a*.41+(is('bu131')?.42:0)]
   link('strut',2,top,is('bu131')?[s*W*.31,yAt(.62),zAt(.62)+a*.41]:[s*.38,Y-.33,a*.47],.074)
   link('brace',5,[s*.34,Y+.21,a*.41],top,.024)
   link('cabane',2,[s*.32,Y+.36,a*.53],[s*.63,yAt(.14)+(is('bu131')?1.34:0),a*.45],.055)
  }
 }
 if(axis>Y+.3&&!open)link('wing_root',1,[s*B*.37,Y,rootZ],[s*B*.37,axis,rootZ],B*.26,C*.66)
 if(boat)hull('boom','z',[[tail+.19,s*2.46,empY,.19,.18],[tail*.38,s*2.46,Y,.33,.29],[.46,s*2.46,Y,.49,.45]],1)
 if(is('bf109_e'))link('tail_strut',2,[0,empY-.18,tail+1],[s*1.15,empY+.085,tail+1.14],.056)
 if(is('bf109_g','bf109_k'))hull('cowling_fairing','z',[[front,s*.32,Y+.39,.06,.055],[front+.44,s*.32,Y+.44,.164,.135],[front+1.14,s*.31,Y+.32,.042,.045]],1)
 if(key.startsWith('bf109')||is('fw190_d','ta152','ju87')){
  for(let j=0;j<6;j++)box('exhaust',4,s*B*.413,Y+.086,N-.94-j*.13,.173,.1,.094,[0,17*s,0])
  box('radiator',22,s*1.54,axis-.117,-.85,.74,.23,.68)
 }
 if(is('fw190_a','fw190_d','ta152'))for(let j=0;j<5;j++)box('gill',4,s*B*.474,Y,N-1.32-j*.087,.061,.53,.042,[9,0,0])
 if(is('ju87'))box('spat',1,s*1.56,.8,0,.37,.77,.88)
 box('serial',23,s*(cab*.49+.037),floor+.29,(front+end)/2,.012,.42,.54)
}
const stab=boat?2.84:is('ta152')?2.02:W*(twin?.186:.184),hz=tail+L*.111
bone('tail')
hull('stabilizer','x',[-1,-.84,0,.84,1].map(u=>[stab*u,-hz+Math.abs(u)*L*.025,empY+.08,L*(.081-Math.abs(u)*.047),B*.083]),1)
bone('elevator',0,empY+.08,tail+L*.04)
hull('elevator','x',[-.92,0,.92].map(u=>[stab*u,-tail-L*.019,empY+.08,L*.019,B*.044]),2)
for(let s of twin?sides:[0]){
 let x=boat?s*2.46:s*stab*.91,h=max(.62,H-empY)*(twin?.86:1),f=key==='bf109_k'?1.12:1
 bone('fin'+(s+1))
 hull('vertical','y',[[empY-(twin?.49:.03),hz,x,L*.084,.094],[empY+h*.59,tail+L*.08,x,L*.053,.071],[empY+h*f,tail+L*.053,x,L*.032,.04]],2)
 bone('rudder'+(s+1),x,empY,tail+.044*L)
 hull('rudder','y',[[empY,tail+.028*L,x,L*.028,.06],[empY+h*.85,tail+.018*L,x,L*.018,.052],[empY+h*f,tail+.018*L,x,L*.012,.039]],index===0?9:1)
}
const motorX=boat?2.46:E>=4?W*.118:W*(is('me262')?.216:.173)
let motors=E%2?[0]:[]
for(let i=0;i<Math.floor(E/2);i++)for(let s of sides)motors.push(s*(motorX+i*W*(E===6?.117:.137)))
for(let [i,x] of motors.entries()){
 let u=Math.abs(x)*2/W, y=!x?(jet?Y+1.02:Y):yAt(u)+(jet?-.62:big?-.51:is('do17','do217')?-.46:.12)
 let z=!x?N-.35:zAt(u)+chord(u)*.5+R*.36,r=jet?R*.5:min(.88,R*.185)
 bone('engine'+i)
 if(jet){
  z=is('he162')?1.69:zAt(u)+1.91
  hull('turbine','z',[[z-3.94,x,y,r*.61,r*.61],[z-3.37,x,y,r*.89,r*.89],[z-2,x,y,r,r,16],[z-.16,x,y,r*.93,r*.93],[z,x,y,r*.89,r*.89,7]])
  drum('intake',6,x,y,z+.008,r*.82,.024)
  drum('cone',7,x,y,z+.052,r*.28,.115,'z',.039)
  drum('nozzle',4,x,y,z-3.96,r*.57,.082)
  if(x)box('pylon',1,x,y+.42,z-1.92,.31,.58,1.75)
  else box('spine',1,0,Y+.56,-.54,.6,.33,2.59)
  for(let j=0;j<12;j++){let a=j*pi/6;link('fan',5,[x,y,z+.03],[x+r*.74*cos(a),y+r*.74*sin(a),z+.03],.028)}
  continue
 }
 if(x)hull('nacelle','z',[[z-R*1.36,x,y,.12,.14],[z-R*.83,x,y,r*.82,r*.8],[z-.75,x,y,r,r,17],[z-.135,x,y,r,r,2]])
 if(x||is('fw190_a','fw190_d','ta152','hs126','ju52')){
  drum('ring',index===4?9:7,x,y,z-.24,r*1.015,.26)
  drum('cooling',22,x,y,z-.103,r*.88,.021)
  for(let j=0;j<10;j++){let a=j*pi/5;link('rib',5,[x,y,z-.085],[x+r*.83*cos(a),y+r*.83*sin(a),z-.085],.048)}
 }
 bone('prop'+i,x,y,z)
 drum('spinner',index%3===0?9:2,x,y,z+.081,R*.087,.528,'z',.043)
 for(let j=0;j<D;j++){
  let a=j*pi*2/D,pt=t=>[x+R*t*sin(a),y+R*t*cos(a),z]
  link('blade',4,pt(.038),pt(.46),R*.052,.054)
  link('tip',9,pt(.46),pt(.5),R*.051,.054)
 }
}
bone('equipment')
if(transport){
 for(let side of sides){
  for(let j=1;j<Q/2;j++){
   let z=P-j*step
   let x=side*cab*.487
   box('window_surround',1,x,floor+.69,z,.065,.29,step-.01)
   box('upper_skin',0,x*.856,top-.13,z,.13,.28,step-.01)
   box('post',1,x*.92,top-.68,z-.47,.131,1.31,.23,[0,0,side*5])
  }
  box('door_sill',7,side*(cab*.49+.069),floor+.03,end+.59,.18,.064,1.16)
  box('handle',9,side*(cab*.49+.061),floor+.59,end+.92,.078,.057,.19)
 }
}
if(big){
 box('loading_gate',22,0,2.32,8.39,4.68,3.36,.13)
 for(let j=-2;j<=2;j++)box('gate_rib',1,j,2.32,8.49,.1,3.36,.11)
}
if(is('ju87'))for(let s of sides){
 link('siren',5,[s*1.56,.78,.15],[s*1.56,.82,.58],.09)
 drum('siren_hub',7,s*1.56,.82,.58,.067,.13)
 box('windmill',4,s*1.56,.82,.637,.34,.042,.025,[0,0,s*39])
}
if(is('bf109_f','bf109_g','bf109_k','ta152','fw190_d')){
 let sx=key.startsWith('bf109')?1:-1
 drum('air_intake',1,sx*B*.51,Y+.17,N-1.5,.107,.84)
 drum('opening',6,sx*B*.51,Y+.17,N-1.073,.082,.021)
}
if(is('hs129')){drum('belly_pod',2,0,Y-.56,1.15,.185,2.49);drum('fairing',4,0,Y-.56,2.71,.061,.77)}
if(is('he111','ju88','do17','do217','he177')){
 hull('ventral','z',[[P-2.51,0,Y-radius+.04,B*.16,.19],[P-1.55,0,Y-radius,B*.26,.34],[P+.49,0,Y-radius+.08,B*.23,.3,12]],1)
 for(let j=0;j<3;j++)box('nose_frame',5,0,Y+(j-1)*.25,front+.027,B*.83,.032,.042)
}
if(boat)link('tailwheel_beam',2,[-2.46,empY,hz],[2.46,empY,hz],.16)
if(is('bu131'))for(let s of sides)link('top_wire',4,[s*W*.31,yAt(.62),-.36],[s*.54,yAt(.14)+1.34,.33],.021)

if(is('ju87','bf109_e','hs129'))box('chin',22,0,Y-B*.429,N-.93,B*.63,.42,.71)
if(!open&&!jet&&!big){link('mast',4,[0,top,end+.16],[0,top+.44,end+.17],.041);if(!twin)link("wire",4,[0,top+.44,end+.17],[0,H-.18,tail+.06*L],.013)}
const track=big?2.5:is('ju87')?1.56:jet?1.12:E>1?motorX:W*(key.startsWith('bf109')?.104:.142)
for(let s of sides){
 let attach=big?2.24:E>1&&!jet?track:track*.63,h=big?1.6:open?Y-.19:yAt(attach*2/W),r=min(.61,max(.23,Y*.184))
 bone('gear'+(s>0?'L':'R'),s*attach,h,0)
 for(let j of big?[-4,-2,0,2,4]:[0]){
  let a=[s*track,r,j],b=[s*attach,h,j]
  link('leg',5,a,b,.123);link('oleo',7,a,[s*(track+attach)/2,(r+h)/2,j],.15)
  link('stay',2,a,[s*(open?.31:attach),h,j-.68],.064)
  if(!fixed)link('cover',8,[s*track+.122*s,r+.12,j],[s*attach+.122*s,h,j],.058,.39)
  drum('tire',4,...a,r,r*.59,'x')
  drum('rim',7,...a,r*.62,r*.63,'x')
  drum('hub',5,...a,r*.3,r*.71,'x')
 }
}
if(!big){
 let z=jet?N*.64:tail+L*.114,h=jet?Y:empY,r=jet?.26:.17,y=r-z*Math.tan(pitch*pi/180)
 if(boat){z=hz;h=empY;y=r-z*Math.tan(pitch*pi/180)}
 bone('gearC',0,h,z)
 link('fork',5,[0,h,z],[0,y,z],.113)
 drum('wheel',4,0,y,z,r,.155,'x');drum('hub',7,0,y,z,r*.54,.167,'x')
}
// Separate coplanar borders at the sub-millimetre scale.
for(let [j,c] of Cube.all.entries()) {let e=.00012*(1+j%43);for(let k=0;k<3;k++){c.from[k]-=e;c.to[k]+=e}}
Canvas.updateAll()
return {id,count,seats,groups:Group.all.length}

