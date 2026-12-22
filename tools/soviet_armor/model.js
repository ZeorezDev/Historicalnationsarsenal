// Blockbench MCP execute_script body. Art in MTS coordinates, +Z forward.
// Shared mesh, box, bone and plate primitives inserted from tank_blockbench.js by build_models.
const S=params.spec
if(Project.name!==S.id||Outliner.elements.length) throw Error('Expected empty '+S.id)
const {key,L,W,H,N,shape,Z,B,T,D,X,R,step,car,spg,tx}=S
Undo.initEdit({elements:[],outliner:true,textures:[]})
Project.texture_width=Project.texture_height=256
const canvas=document.createElement('canvas');canvas.width=canvas.height=256
const ctx=canvas.getContext('2d')
let seed=[...S.id].reduce((a,b)=>a*31%65431+b.charCodeAt(0),38)
function rand(){return (seed=seed*16807%2147483647)/2147483647}
const base=['556343','51603f','525d40','596447'][seed%4]
const colors=[base,'67744f','465439','333d2a','7a8562','955c42','4f4940','242726','909183','263f46','775435','81795a','eae5c9','151a16','543b2e','adbd9d']
colors.forEach((col,i)=>{
 const x=i%4*64,y=(i>>2)*64
 ctx.fillStyle='#'+col;ctx.fillRect(x,y,64,64)
 for(let k=0;k<420;k++){
  ctx.fillStyle=rand()<.6?'#171a1619':'#eadeb915'
  ctx.fillRect(x+1+Math.floor(rand()*58),y+1+Math.floor(rand()*60),1+k%4,1+k%3)
 }
 for(let j=0;j<5;j++){ctx.fillStyle='#261e1030';ctx.fillRect(x+3+~~(rand()*57),y+43+~~(rand()*10),1,6+j)}
 ctx.fillStyle='#f1e7b746';ctx.fillRect(x+1,y+1,62,1)
 ctx.fillStyle='#0d100c60';ctx.fillRect(x+1,y+62,62,1)
})
// Number stencils painted on the turret side panels.
ctx.fillStyle='#'+base;ctx.fillRect(0,192,64,64)
ctx.fillStyle='#e5e2d1';ctx.textAlign='center';ctx.font='bold 25px sans-serif'
ctx.fillText(String(10+seed%89),32,233)
// @primitives
// Rings in X/Z, clockwise seen from above. Each band shares vertices at its seams.
// Hollow panels carry separate interior surfaces with reverse winding.
function shell(name,c,levels,sides=8,power=.33,open=false,offset=0){
 const obj=new Mesh({name:name+'_'+(++n),origin:[0,0,0],vertices:{}}).addTo(group).init()
 function face(keys,idx,uv){
   let f=new MeshFace(obj,{vertices:keys,texture:tex.uuid})
   keys.forEach((k,i)=>f.uv[k]=[idx%4*64+2+uv[i][0]*60,(idx>>2)*64+2+uv[i][1]*60])
   obj.addFaces(f)
 }
 const add=(...a)=>obj.addVertices(v(...a))[0]
 const p=a=>Math.sign(a)*Math.pow(Math.abs(a),power)
 let rings=levels.map(([y,w,d,z=0,x=0])=>Array.from({length:sides},(_,i)=>{
   let a=2*pi*(i+.5)/sides
   return add(x+w*p(cos(a))/p(cos(pi/sides)),y,z+d*p(sin(a))/p(cos(pi/sides))+(offset?offset*(1-Math.abs(cos(a)))*Math.max(0,sin(a)):0))
 }))
 const quad=[[0,1],[0,0],[1,0],[1,1]]
 for(let i=0;i<sides;i++){
  let k=(i+1)%sides
  for(let j=1;j<rings.length;j++){
   let a=rings[j-1],b=rings[j],q=[a[i],b[i],b[k],a[k]]
      const mark=name==='fighting_compartment' && !carrier && !open && S.tab!=='experimental' && (i===sides-1||i===sides/2-1) && j===2
   face(q,mark?12:c,mark?[[1,1],[1,0],[0,0],[0,1]]:quad)
   if(open)face(q.slice().reverse(),2,quad)
  }
 }
 for(let j of open?[0]:[0,rings.length-1]){
  let [y,w,d,z=0,x=0]=levels[j],center=add(x,y,z),ring=rings[j]
  for(let i=0;i<sides;i++){
   let k=(i+1)%sides,uv=a=>[.5+.49*cos(2*pi*a/sides),.5+.49*sin(2*pi*a/sides)]
   face([center,ring[j?k:i],ring[j?i:k]],c,[[.5,.5],uv(j?k:i),uv(j?i:k)])
  }
 }
}
const carrier=shape==='carrier',open=shape==='open',flat=['rivet','slab','tower','multi','five','dual'].includes(shape)
const e=.4*L,trackW=W*.165,rr=car?R:Math.min(D*.28,L*.072),cy=rr+.054,top=2*rr+.054
const sx=car?W*.381:W*.34,mid=car?.83:top+.055
const nose=L*(flat?.423:car?.14:.315),back=-L*.421
bone('$hull')
shell('belly',3,[[.29,sx*.91,L*.387],[mid,sx,L*.493]],12,.22)
if(!car){
 shell('upper_hull',0,[[mid-.068,W*.465,L*.49],[D,W*(flat?.394:.349),(nose-back)/2,(nose+back)/2]],12,.19,false,shape==='pike'?.34:0)
}else{
 shell('hood',0,[[.74,W*.336,L*.18,L*.301],[D*.85,W*.29,L*.154,L*.307]],8,.28)
 shell('cabin',0,[[.76,W*.424,L*.331,-.152*L],[D,W*(carrier?.403:.334),L*.28,-.174*L]],8,.23,carrier)
 for(let i=-4;i<=4;i++)box('radiator',3,i*W*.049,D*.7,L*.469,.048,D*.26,.051)
 for(let s of [-1,1]){
  box('windscreen',9,s*W*.157,D*.917,L*.122,W*.24,.14,.07,12)
  box('visor',1,s*W*.157,D*.971,L*.132,W*.27,.044,.13,16)
 }
}
for(const [role,x,z] of S.seats){
 const y=seatY(role)
 box('pedestal',3,x,(.33+y)/2,z,.12,y-.285,.12)
 box('cushion',7,x,y,z,.36,.09,.36)
 box('backrest',10,x,y+.207,z-.163,.345,.4,.075,-6)
 if(role==='driver'){
  box('dashboard',2,x,y+.418,z+.335,.47,.25,.1)
  for(let i=-1;i<=1;i++)drum('gauge',9,x+i*.134,y+.44,z+.273,.049,.033,'z',10)
  for(let s of [-1,1])box('lever',8,x+s*.197,y+.216,z+.23,.028,.45,.028,12)
 }
}
function seatY(role){return role==='driver'||role==='crew'||role==='passenger'?car?.79:.51:Math.max(.52,D-.53)}
for(const [s,side] of [[1,'l'],[-1,'r']]){
 let x=s*X
 bone('$hull')
 if(!car){
  box('fender',1,x,mid-.021,0,trackW+.047,.046,L*.935)
  for(let k of [-1,1])plate('mudguard',0,x,k*L*.462,mid-.018,k*L*.501,mid-.191,trackW+.039,.041)
  for(let a of [-1,1]){
   for(let i=0;i<12;i++){
    let angle=pi*(i+.5)/12,u=cy+rr*cos(angle),z=a*(e+rr*sin(angle))
    plate('track_curve',6,x,a*(e+rr*sin(i*pi/12)),cy+rr*cos(i*pi/12),a*(e+rr*sin((i+1)*pi/12)),cy+rr*cos((i+1)*pi/12),trackW-.013-.008*(i%2),.074)
    box('cleat',8,x,u+.043*cos(angle),z+a*.043*sin(angle),trackW-.037,.03,.035,a*angle*deg)
   }
  }
  for(let k of [1,-1]){
   bone((k>0?'$track_':'$lower_')+side)
   for(let i=0;i<Math.round(2*e/step);i++){
    const z=-e+step*(i+.5),y=k>0?top:.054
    box('shoe',6,x,y,z,trackW-.008*(i%2),.072-.008*(i%2),step+.002)
    box('rib',8,x,y+k*.043,z,trackW-.036,.031,.033)
   }
   bone('$hull')
   for(let a of [-1,1])box('shoe_joint',6,x,(k>0?top:.054)+.004,a*e,trackW-.061,.049,step*1.16)
  }
 }
 const axles=car?(N===3?[.32,-.133,-.346]:[.317,-.319]).map(z=>z*L):Array.from({length:N},(_,i)=>(i-(N-1)/2)*(2*e-2*rr-2*R)/(N-1))
 if(!car)axles.push(-e,e)
 axles.forEach((z,i)=>{
  const end=i>=N,r=end?rr-.038:car?R:Math.min(R,(e-rr-.018)/N),y=end?cy:car?r:r+.086
  bone('$hull')
  drum('axle',3,s*(X-.143),y,z,.077,.405,'x',8)
  if(!car)plate('bogie_arm',2,s*(X-trackW*(["t38","t40","t60","t70"].includes(key)?.21:.262)),z,y,z+.18,y+.22,.075,.082)
  else{
   box('wheel_arch',0,x,y+r+.052,z,.36,.06,2*r+.09)
   for(let a of [-1,1])plate('arch_lip',2,x,z+a*r,y+r+.049,z+a*(r+.135),y+.238,.332-.017*i,.044)
  }
  bone('$wheel_'+side+i,x,y,z)
  const w=car?.274:trackW*.77
  drum(end?'rim':'tyre',end?2:7,x,y,z,r,w,'x',16)
  drum('wheel',0,x+s*w*.457,y,z,r*.802,w*.14,'x',16)
  drum('recess',3,x+s*w*.53,y,z,r*.64,.024,'x',12)
  drum('hub',1,x+s*w*.56,y,z,r*.313,.068,'x',12)
  for(let k=0;k<(end?12:6);k++){
   let a=2*pi*k/(end?12:6)
   if(end)box('tooth',6,x,y+r*.985*cos(a),z+r*.985*sin(a),w*.94,.066,.054,a*deg)
   else drum('lug',key==='t34_42'?13:8,x+s*(w*.53+.013),y+r*.48*cos(a),z+r*.48*sin(a),r*.068,.022,'x',5)
  }
 })
 bone('$hull')
 const lightZ=car?L*.461:L*.441,lightY=car?D*.754:mid+.087
 if(car)box('lamp_crossmember',2,s*W*.298,lightY-.116,lightZ-.114,W*.188,.058,.082)
 box('lamp_bracket',3,x*.94,lightY-.083,lightZ-.08,.094,.226,.227)
 drum('headlamp',2,x*.94,lightY,lightZ,.096,.162,'z',12)
 bone('&headlight_'+side)
 drum('lens',15,x*.94,lightY,lightZ+.084,.078,.018,'z',12)
 bone('$hull')
 if(!car){
  box('locker',2,x,mid+.109,L*.01,trackW*.78,.238,L*.222)
  box('lid',1,x,mid+.237,L*.01,trackW*.806,.043,L*.225)
  for(let a of [-1,1])box('latch',8,x+s*trackW*.393,mid+.187,L*(.01+a*.07),.028,.097,.05)
  if((W>=3||key==='bt7m')&&!['five','dual'].includes(shape)){
   drum('external_drum',0,x,mid+.185,-L*.273,.177,L*.239,'z',16)
   for(let a of [-1,1])drum('strap',3,x,mid+.185,L*(-.273+a*.081),.183,.043,'z',16)
  }
  for(let i=0;i<7;i++)box('louvre',3,s*W*.165,D+.012,back+.13+i*.069,W*.207,.04,.04)
  drum('exhaust',14,s*W*.223,mid+.066,-L*.463,.092,.37,'z',12)
  drum('soot',13,s*W*.223,mid+.066,-L*.463-.183,.069,.024,'z',12)
  if(shape==='float')for(let i=0;i<3;i++)box('propeller',8,s*.226,.446,-L*.421,.056,.324,.069+.014*i,0,0,i*60)
 }
}
if(!car){
 const dz=L*.49-nose,dy=D-mid+.068,angle=Math.atan2(dy,dz)*deg
 let z=nose+.47*dz,y=D-.47*dy
 box('driver_port',2,.341,y+.037,z+.022,.534,.089,.436,angle)
 box('vision_block',1,.341,y+.12,z+.046,.36,.128,.132,angle)
 box('glass',9,.341,y+((key==="t80"||key==="is7")?.151:.133),z+.113,.268,.047,.058,angle)
 drum('bow_mount',2,-.46,y,z,.142,.244,'z',12)
 drum('bow_port',13,-.46,y,z+.145,.054,.096,'z',10)
}
if(!carrier){
 const a=T/2,h=H-D-.132,b=T*(spg?.57:shape==='tower'?.661:.524),roof=D+h
 const rounded=['round','pike','dome','cast'].includes(shape)
 const count=rounded?20:shape==='hex'?6:shape==='cone'||shape==='rivet'?16:8
 const power=rounded?.87:shape==='rivet'||shape==='cone'?1:shape==='hex'?.64:.264
 const taper=shape==='tower'?.95:rounded?.72:flat?.906:.809
 const gz=Z+b*.885,gy=D+h*.536
 if(spg)box('casemate_base',2,tx,D,Z,T*.855,.126,b*1.735)
 bone('$turret',tx,D,Z)
 drum('turret_ring',3,tx,D+.015,Z,a*.904,.109,'y',24)
 const levels=[[D+.023,a*.958,b*.944,Z,tx],[D+.15*h,a,b,Z,tx]]
 if(rounded)levels.push([D+h*.604,a*.954,b*.968,Z-.036,tx])
 levels.push([roof,a*taper,b*taper,Z-.043,tx])
 shell('fighting_compartment',0,levels,count,power,open)
 if(open){
  for(let s of [-1,1])box('rail',1,s*a*.802,roof,Z,.053,.071,b*1.43)
  box('breech',2,0,gy,Z+.42,.42,.38,1.1)
 }
 if(shape==='tower')box('rear_door',2,0,gy,Z-b*.987,.98,.944,.111)
 for(let s of [-1,1]){
  const x=tx+s*a*(rounded?.953:1-(1-taper)*.466)
  for(let i of [-1,1])box('handle_leg',3,x-s*.033,gy,Z+i*b*.245,.18,.055,.031)
  box('grab_rail',1,x+s*.049,gy,Z,.031,.032,b*.49+.061)
 }
 if(!open){
  const hx=tx+a*.338,hz=Z-b*.29,r=Math.min(.257,a*.33)
  drum('cupola',2,hx,roof+.035,hz,r,.112,'y',16)
  for(let i=0;i<6;i++)box('periscope',9,hx+r*.98*cos(i*pi/3),roof+.046,hz+r*.98*sin(i*pi/3),.035,.052,.093,0,-60*i)
  bone('$hatch',hx,roof+.1,hz-r)
  drum('hatch',1,hx,roof+.106,hz,r+.012,.043,'y',16)
  box('handle',3,hx,roof+.137,hz,.133,.037,.031)
  bone('$loader',tx-a*.362,roof,Z+.043-r)
  drum('lid',1,tx-a*.362,roof+.023,Z+.043,r*.915,.055,'y',16)
  box('sight',3,tx-a*.362,roof+.083,Z+.082,.13,.096,.1)
  bone('$turret')
  drum('antenna',3,tx+a*.365,roof+.504,Z-b*.455,.013,1.074,'y',6)
 }
 bone('$cannon',tx,gy,gz)
 const rad=B<1?.032:B<2?.051:B<4?.082:.094
 drum('mantlet',2,tx,gy,gz,Math.min(.39,h*.45),.443,'z',16,Math.min(.29,h*.31))
 drum('collar',1,tx,gy,gz+.219,rad*1.72,.136,'z',16)
 bone('$recoil',tx,gy,gz)
 drum('barrel',0,tx,gy,gz+B/2,rad*1.29,B,'z',14,rad)
 drum('bore',13,tx,gy,gz+B,.7*rad,.012,'z',14)
 if(['is2','is3','is4','is7','su152','isu152'].includes(key)){
  drum('brake',2,tx,gy,gz+B-.153,rad*1.56,.313,'z',12)
  for(let i=0;i<2;i++)drum('baffle',13,tx,gy,gz+B-.084-.134*i,.045,rad*3.21,'x',8)
  drum('opening',13,tx,gy,gz+B+.009,rad*.834,.021,'z',12)
 }
 if(!spg&&B>1){
  bone('$secondary',tx,gy,gz)
  drum('coax',7,tx-.223,gy,gz+.131,.026,.606,'z',10)
 }
 bone('$hull')
 if(['dual','multi','five'].includes(shape)){
  const mounts=shape==='dual'?[[0,L*.223,.743]]:[[.697,L*.29,.452],[-.697,L*.29,.452]]
  if(shape==='five')mounts.push([-.697,-L*.29,.488],[.697,-L*.29,.461])
  for(const [x,z,r] of mounts){
    drum('sub_turret',2,x,D+.262,z,r,.56,'y',16,r*.89)
    drum('auxiliary',3,x,D+.314,z+Math.sign(z)*r,.054,1.04,'z',10)
    drum('aux_hatch',1,x,D+.561,z,.241,.053,'y',12)
  }
 }
}else{
 box('floor',2,0,.74,-L*.17,W*.767,.107,L*.59)
 for(let i=0;i<7;i++)box('slat',10,(i-3)*W*(key==="btr152"?.094:.099),.805,-L*.183,W*.078,.033,L*.547)
}
Undo.finishEdit('Build '+S.name)
Canvas.updateAll()
return [Project.name,n,Object.keys(groups).length]
