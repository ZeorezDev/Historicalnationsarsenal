// Live Blockbench MCP execute_script body for the 1939-1945 German tanks after the Tiger I.
// params: {spec: <entry of src/main/resources/hna/armour/tanks.json>}. Run on a new, empty free project named spec.id.
// Frame: metres, +z forward, +x the vehicle's left, y up from the ground (MTS). v() converts to Blockbench units.
// Groups follow the MTS animation contract of vehicles/tanks.py: $hull, $turret, $cannon, $recoil, $secondary,
// $hatch, $loader, $wheel_<l|r><i> (road wheels, then sprocket, then idler), $track_<side> (top run), $lower_<side>.
const S=params.spec, M=S.model
if(Project.name!==S.id||Outliner.elements.length) throw Error('Select the new empty project '+S.id)
Project.texture_width=Project.texture_height=256
const canvas=document.createElement('canvas'); canvas.width=canvas.height=256
const ctx=canvas.getContext('2d')
let seed=S.id.length*977+13
function rng(){return (seed=seed*16807%2147483647)/2147483647}
// 0-2 base paint, 3 dark base, 4-5 camouflage, 6 track steel, 7 rubber, 8 bare metal, 9 vision glass,
// 10 wood, 11 canvas, 12 cross white, 13 black, 14 rust/exhaust, 15 interior
const schemes={
  yellow:['b59f6a','c2ad79','a38f5c','7d6d48','56603f','6c4a35','4a4643','262626','8a8781','2a3436','7a5a3a','8a8258','e8e6dc','151515','6e4430','c8c0a8'],
  grey:['5a5f61','666b6d','4f5456','3e4244','4b5048','545049','4a4643','262626','8a8781','2a3436','7a5a3a','6b6a5c','e8e6dc','151515','6e4430','c8c0a8']}
const colors=schemes[M.scheme]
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
const v=(x,y,z)=>[-16*x,16*y,-16*z],pi=Math.PI,cos=Math.cos,sin=Math.sin,deg=180/pi
const groups={}
let group,n=0
function bone(name,x=0,y=0,z=0){group=groups[name]||(groups[name]=new Group({name,origin:v(x,y,z)}).init())}
function into(name){group=groups[name]}
function box(name,c,x,y,z,w,h,d,rx=0,ry=0,rz=0){
  const o=new Cube({name:name+'_'+(++n),from:v(x+w/2,y-h/2,z+d/2),to:v(x-w/2,y+h/2,z-d/2),origin:v(x,y,z),rotation:[-rx,ry,-rz],autouv:0,box_uv:false}).addTo(group).init()
  for(const f of Object.values(o.faces)){
    let a=c%4*64,b=(c>>2)*64
    f.uv=[a+1,b+1,a+63,b+63];f.texture=tex.uuid
  }
  return o
}
// Closed polygonal cylinder (or cone when r2 differs), faces wound outwards.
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
  return o
}
// Plate between two points in the (z,y) plane: an armour plate of width w and thickness t, centred at x.
function plate(name,c,x,z1,y1,z2,y2,w,t){
  const dz=z2-z1,dy=y2-y1,l=Math.hypot(dz,dy)
  return box(name,c,x,(y1+y2)/2,(z1+z2)/2,w,t,l,-Math.atan2(dy,dz)*deg)
}
const bolts=(name,c,x,y,z,count,r,size,axis='x')=>{for(let k=0;k<count;k++){const t=2*pi*k/count
  axis==='x'?drum(name,c,x,y+r*cos(t),z+r*sin(t),size,.025,'x',6):drum(name,c,x+r*cos(t),y+r*sin(t),z,size,.025,'z',6)}}

// ---------------------------------------------------------------- running gear
function wheelSet(X,side){
  const out=X*M.trackX
  const all=[...M.wheels,M.sprocket,M.idler]
  all.forEach((w,i)=>{
    const sprocket=i===M.wheels.length, idler=i===M.wheels.length+1
    bone('$wheel_'+side+i,out,w.y,w.z)
    const sg=M.trackW*.28
    if(sprocket){
      drum('sprocket_hub',3,out-X*.02,w.y,w.z,w.r*.62,.28,'x',20)
      for(const dx of [-sg,sg]){
        drum('sprocket_ring',6,out+dx,w.y,w.z,w.r*.92,.05,'x',24)
        for(let k=0;k<18;k++){const t=2*pi*k/18
          box('tooth',6,out+dx,w.y+w.r*cos(t),w.z+w.r*sin(t),.05,.09,.06,-t*deg)}
      }
      drum('sprocket_cap',8,out+X*.17,w.y,w.z,w.r*.3,.05,'x',12)
      bolts('sprocket_bolt',8,out+X*.2,w.y,w.z,8,w.r*.22,.022)
    } else if(idler){
      for(const dx of [-sg,sg]){
        drum('idler_rim',6,out+dx,w.y,w.z,w.r,.06,'x',24)
        for(let k=0;k<6;k++){const t=pi*k/3
          box('idler_spoke',3,out+dx,w.y+w.r*.55*cos(t),w.z+w.r*.55*sin(t),.04,w.r*.8,.05,-t*deg)}
      }
      drum('idler_hub',8,out+X*.16,w.y,w.z,w.r*.25,.1,'x',12)
    } else {
      // w.dx shifts interleaved wheels in or out; M.wheelGap and M.tyreW set the paired tyres.
      const o=out+X*(w.dx||0),g=M.wheelGap??.1,tw=M.tyreW??.085,face=g+tw/2
      for(const dx of [-g,g]){
        drum('tyre',7,o+dx,w.y,w.z,w.r,tw,'x',20)
        drum('rim',i%2?0:1,o+dx+(dx>0?1:-1)*(tw/2+.004),w.y,w.z,w.r*.78,.015,'x',20)
      }
      drum('hub',3,o+X*(face+.02),w.y,w.z,w.r*.3,.09,'x',12)
      drum('hub_cap',8,o+X*(face+.07),w.y,w.z,w.r*.18,.03,'x',10)
      bolts('wheel_bolt',8,o+X*(face+.06),w.y,w.z,6,w.r*.24,.016)
    }
  })
}
// Tangent from circle A to circle B with the track on the outside, normal angle on the given side (+1 top, -1 bottom).
function tangent(A,B,R1,R2,below){
  const dz=B.z-A.z,dy=B.y-A.y,L=Math.hypot(dz,dy),phi=Math.atan2(dy,dz),off=Math.acos((R1-R2)/L)
  const options=[phi+off,phi-off].map(t=>Math.atan2(sin(t),cos(t)))
  return options.sort((p,q)=>below?sin(p)-sin(q):sin(q)-sin(p))[0]
}
function arc(points,C,R,a0,a1,steps){for(let i=0;i<=steps;i++){const a=a0+(a1-a0)*i/steps;points.push({z:C.z+R*cos(a),y:C.y+R*sin(a)})}}
function trackLoop(X,side){
  const t=M.linkT,x=X*M.trackX,sp=M.sprocket,id=M.idler,wf=M.wheels[0],wr=M.wheels[M.wheels.length-1]
  const Rs=sp.r+t/2,Ri=id.r+t/2,Rw=wf.r+t/2
  const sLow=tangent(sp,wf,Rs,Rw,true), iLow=tangent(id,wr,Ri,Rw,true)
  // Clockwise in (z,y): top run rear to front, round the sprocket, bottom run front to rear, round the idler.
  const pts=[]
  arc(pts,sp,Rs,pi/2,sLow,24)
  arc(pts,wf,Rw,sLow,-pi/2,6)
  // Angles keep decreasing: rear wheel bottom to the lower tangent, then round the rear of the idler (-pi) to its top (-3pi/2).
  const iL=iLow>-pi/2?iLow-2*pi:iLow
  arc(pts,wr,Rw,-pi/2,iL,6)
  arc(pts,id,Ri,iL,-3*pi/2,24)
  pts.push(pts[0])
  // Walk the closed path, dropping a link every step.
  const step=S.tracks.step
  let carry=0,links=0
  bone('$track_'+side); bone('$lower_'+side); into('$hull')
  const topY=Math.min(sp.y+Rs,id.y+Ri)-.01, botY=wf.y-Rw+.01
  for(let i=0;i+1<pts.length;i++){
    const a=pts[i],b=pts[i+1],dz=b.z-a.z,dy=b.y-a.y,l=Math.hypot(dz,dy)
    if(l<1e-6) continue
    for(let s=carry;s<l;s+=step){
      const z=a.z+dz*s/l,y=a.y+dy*s/l,rx=-Math.atan2(dy,dz)*deg,nz=-dy/l,ny=dz/l
      const top=Math.abs(rx)<4 && y>topY, low=Math.abs(Math.abs(rx)-180)<4 && y<botY+.05
      into(top?'$track_'+side:low?'$lower_'+side:'$hull')
      box('track',6,x,y,z,M.trackW-(links++%2)*.012,t,step*1.03,rx)
      box('cleat',13,x,y+nz*0+ny*t*.55,z+nz*t*.55,M.trackW*.98,t*.4,step*.28,rx)
      box('guide',8,x-X*0,y-ny*t*.9,z-nz*t*.9,.05,t*.9,step*.5,rx)
    }
    carry=((carry-l)%step+step)%step
  }
}

// ---------------------------------------------------------------- gun, mantlet and turret common parts
function gun(o){
  // o: {mantlet:[w,h,d], brake:'double'|'single'|'none', barrelR, tipR, sleeve, coaxR}
  const gy=S.gun.y, gz=S.gun.z, tip=gz+S.gun.muzzle
  bone('$cannon',0,gy,gz)
  const [mw,mh,md]=o.mantlet
  box('mantlet',2,0,gy,gz+md/2,mw,mh,md)
  box('mantlet_face',0,0,gy,gz+md+.02,mw*.92,mh*.9,.04)
  for(const x of [-mw*.38,mw*.38])for(const y of [gy-mh*.32,gy+mh*.32])drum('mantlet_bolt',3,x,y,gz+md+.05,.03,.03,'z',8)
  drum('sight_port',9,S.seats.gunner[0]>0?.24:-.24,gy+.05,gz+md+.04,.04,.03,'z',10)
  if(S.coax){bone('$secondary',S.coax.x,gy,gz)
    drum('coax',13,S.coax.x,gy,gz+md+.14,o.coaxR||.035,.28,'z',10)}
  if(o.twin){into('$cannon'); drum('twin_mg',13,o.twin,gy,gz+md+(S.gun.muzzle-md)/2,o.barrelR,S.gun.muzzle-md,'z',12)  // second MG of a twin mount
    drum('twin_jacket',3,o.twin,gy,gz+md+.18,o.barrelR*1.8,.36,'z',12)}
  bone('$recoil',0,gy,gz)
  const len=tip-(gz+md)
  drum('sleeve',3,0,gy,gz+md+o.sleeve/2,o.barrelR*1.45,o.sleeve,'z',20)
  drum('barrel',1,0,gy,gz+md+o.sleeve+(len-o.sleeve)/2,o.barrelR,len-o.sleeve,'z',20,o.tipR)
  if(o.brake==='double'){
    drum('brake',3,0,gy,tip-.13,o.barrelR*1.55,.26,'z',16)
    for(const z of [tip-.2,tip-.07]){box('baffle',2,0,gy,z,o.barrelR*4.2,o.barrelR*2.7,.05)
      box('baffle_side',13,0,gy,z+.035,o.barrelR*4.25,o.barrelR*1.3,.02)}
  } else if(o.brake==='single') drum('brake',3,0,gy,tip-.08,o.barrelR*1.5,.16,'z',16)
  drum('bore',13,0,gy,tip+.002,o.tipR*.75,.006,'z',16)
  const [bw,bh,bl]=o.breech||[.36,.34,.92]
  into('$cannon'); box('breech',8,0,gy,gz-bl/2+.01,bw,bh,bl); box('recoil_guard',3,0,gy-bh/2-.07,gz-bl/2-.04,bw*1.4,.03,bl*.85)
}
function cupola(x,y,z,r,h){
  drum('cupola',2,x,y+h/2,z,r,h,'y',20)
  for(let k=0;k<5;k++){const t=2*pi*k/5+pi/5
    box('vision_block',9,x+(r+.005)*sin(t),y+h*.55,z+(r+.005)*cos(t),.11,.05,.03,0,t*deg)}
  drum('cupola_rim',1,x,y+h+.012,z,r*1.04,.025,'y',20)
  bone('$hatch',x,y+h+.04,z-r)  // hinge on the rear edge
  drum('cupola_hatch',0,x,y+h+.04,z,r*.92,.04,'y',20)
  box('hatch_grip',3,x,y+h+.07,z,.14,.02,.03)
}

// ---------------------------------------------------------------- per-tank hull and turret
const build={}
build.de_pz_iv_h=()=>{
  bone('$hull')
  const L=M.hullLength,F=L/2-.05,R=-L/2+.05
  // lower hull between the tracks
  box('belly',3,0,.5,-.05,1.98,.1,5.1)
  box('lower_side',0,1.0,.8,-.05,.06,.68,5.25); box('lower_side',0,-1.0,.8,-.05,.06,.68,5.25)
  plate('lower_nose',1,0,2.4,.45,2.86,.86,2.0,.08)
  plate('nose',0,0,2.86,.86,2.98,1.13,2.05,.06)
  plate('lower_rear',2,0,-2.62,.52,-2.9,.95,2.0,.06)
  // superstructure overhanging the tracks
  box('sponson_floor',3,1.22,1.235,-.05,.5,.03,4.9); box('sponson_floor',3,-1.22,1.235,-.05,.5,.03,4.9)
  box('upper_side',0,1.43,1.44,-.08,.06,.5,4.65); box('upper_side',0,-1.43,1.44,-.08,.06,.5,4.65)
  box('upper_side_appl',1,1.47,1.46,1.45,.04,.42,1.4)
  box('upper_side_appl',1,-1.47,1.46,1.45,.04,.42,1.4)
  plate('driver_plate',0,0,2.3,1.26,2.35,1.72,2.9,.09)
  plate('driver_plate_low',0,0,2.31,1.0,2.32,1.27,2.0,.09)
  plate('glacis',2,0,2.98,1.13,2.32,1.24,2.04,.07)
  box('front_deck',1,0,1.72,1.85,2.9,.05,1.0)
  box('turret_deck',0,0,1.72,.32,2.9,.05,2.08)
  box('engine_deck',1,0,1.6,-1.78,2.9,.05,2.25)
  plate('deck_step',2,0,-.72,1.72,-.66,1.6,2.9,.05)
  plate('rear_plate',0,0,-2.9,.95,-2.93,1.58,2.04,.06)
  box('rear_side',0,1.43,1.4,-2.5,.06,.4,.8); box('rear_side',0,-1.43,1.4,-2.5,.06,.4,.8)
  // driver's visor and the radio operator's ball mount
  box('visor',3,.5,1.52,2.39,.42,.18,.07); box('visor_glass',9,.5,1.53,2.43,.24,.05,.02)
  drum('ball_mount',3,-.55,1.5,2.4,.13,.1,'z',16); drum('bow_mg',13,-.55,1.5,2.55,.03,.3,'z',10)
  // hatches on the hull roof
  for(const x of [.55,-.55]){box('hull_hatch',2,x,1.76,1.85,.55,.03,.48); box('hatch_hinge',3,x,1.78,2.08,.5,.03,.04)}
  // engine deck: two large hatches, air intakes
  for(const x of [.48,-.48]){box('engine_hatch',2,x,1.64,-1.3,.8,.03,.75)
    for(let k=0;k<6;k++)box('intake_slat',3,x,1.632,-2.05+k*.1,.7,.02,.04)}
  // fenders with stowage
  for(const X of [1,-1]){
    box('fender',1,X*1.24,1.29,2.6,.5,.03,.75,-12)
    box('fender_rear',1,X*1.24,1.1,-2.78,.5,.03,.35)
    box('track_guard_lip',3,X*1.485,1.21,-.05,.03,.08,4.86)
    for(let k=0;k<3;k++){const y=.93+k*.075;box('spare_link',6,X*.55,y,2.86+(y-.86)*.444+.035,.36-k*.01,.035,.11,-66)}
    // turret and hull side skirts (Schürzen) on rails
    for(let k=0;k<5;k++){box('schurze',k%2?0:2,X*1.6,1.05,1.75-k*.98,.025,.95,.96)
      box('schurze_hanger',3,X*1.55,1.55,1.75-k*.98,.1,.05,.06)}
    box('schurze_rail',3,X*1.495,1.58,-.2,.09,.04,4.9)
    drum('headlight',3,X*1.05,1.82,2.45,.08,.12,'z',12); drum('headlight_lens',9,X*1.05,1.82,2.52,.065,.01,'z',12)
    box('tool_shovel',10,X*1.15,1.265,-1.4,.12,.03,1.0); box('tool_pick',10,X*1.3,1.262,.2,.08,.03,.9)
    drum('jack',13,X*1.15,1.31,-2.3,.06,.35,'z',10)
  }
  // exhaust muffler and the auxiliary generator exhaust across the rear
  drum('muffler',14,0,1.05,-3.02,.15,1.3,'x',16)
  drum('exhaust_pipe',14,.62,1.3,-3.0,.04,.35,'y',10); drum('aux_exhaust',14,-.62,1.2,-3.02,.05,.2,'y',10)
  box('tow_bracket',3,.75,.7,-2.98,.1,.12,.12); box('tow_bracket',3,-.75,.7,-2.98,.1,.12,.12)
  box('tow_hook',3,.75,.8,2.94,.1,.12,.14); box('tow_hook',3,-.75,.8,2.94,.1,.12,.14)
  drum('antenna_base',13,-1.2,1.65,-1.35,.04,.08,'y',8); drum('antenna',13,-1.2,2.6,-1.35,.008,1.9,'y',6)
  drum('cable_drum',8,1.2,1.66,-.9,.08,.16,'z',12)
  // seats inside the hull
  for(const x of [.5,-.5]){box('seat',15,x,.64,1.85,.38,.08,.36); box('seat_back',15,x,.86,1.64,.36,.4,.06,-8); box('seat_post',8,x,.575,1.85,.08,.06,.08)}
  // turret: faceted plates, rear stowage bin, cupola, side doors, skirt
  const ty=S.turret.y, tz=S.turret.z
  bone('$turret',0,ty,tz)
  drum('turret_race',3,0,ty+.02,tz,.86,.06,'y',32)
  const top=ty+.62, roofZ1=tz+.88, roofZ0=tz-.85
  plate('turret_front',0,0,tz+.93,ty+.04,tz+.82,top,1.36,.08)
  for(const X of [1,-1]){
    box('turret_side',0,X*.83,ty+.31,tz-.02,.07,.62,1.68,0,0,X*-10)
    box('turret_side_front',2,X*.68,ty+.31,tz+.84,.36,.6,.07,0,X*-28)
    bone(X<0?'$loader':'$hull',X*.92,ty+.57,tz-.05)  // hinge along the top edge
    if(X<0){box('side_door',2,X*.89,ty+.36,tz-.05,.05,.42,.42,0,0,X*-10)
      box('door_vision',9,X*.92,ty+.42,tz-.05,.02,.04,.16)}
    into('$turret')
    if(X>0){box('side_door',2,X*.89,ty+.36,tz-.05,.05,.42,.42,0,0,X*-10)
      box('door_vision',9,X*.92,ty+.42,tz-.05,.02,.04,.16)}
    box('pistol_port',3,X*.85,ty+.28,tz+.45,.03,.07,.07)
    // turret Schürzen on brackets
    box('turret_skirt',2,X*1.1,ty+.33,tz-.05,.02,.6,1.5)
    box('skirt_arm',3,X*.99,ty+.55,tz+.5,.22,.03,.03); box('skirt_arm',3,X*.99,ty+.55,tz-.6,.22,.03,.03)
    box('smoke_discharger',3,X*.7,ty+.55,tz+.62,.1,.12,.18)
  }
  box('turret_rear',0,0,ty+.31,tz-.87,1.45,.62,.07)
  box('rear_skirt',2,0,ty+.33,tz-1.14,2.2,.6,.02)
  box('roof',1,0,top,tz,1.5,.05,1.75)
  box('roof_front',0,0,top-.02,tz+.78,1.25,.05,.22,12)
  box('stowage_bin',2,0,ty+.36,tz-1.0,1.2,.42,.26); box('bin_lid',1,0,ty+.58,tz-1.0,1.24,.04,.28)
  drum('fan_hood',3,0,top+.06,tz+.45,.12,.1,'y',12)
  box('signal_port',3,-.3,top+.03,tz+.1,.12,.04,.12)
  box('loader_periscope',9,-.45,top+.04,tz+.55,.1,.06,.06)
  for(const x of [.4,-.4]){box('turret_seat',15,x,.95,tz+.1,.32,.06,.3); box('seat_hanger',8,x,1.34,tz+.1,.04,.8,.04)}
  box('commander_seat',15,0,1.1,tz-.6,.34,.06,.3); box('seat_hanger',8,0,1.43,tz-.6,.04,.62,.04)
  drum('ready_round',14,-.6,1.2,tz-.3,.05,.6,'y',10)
  cupola(0,top,tz-.55,.32,.22)
  gun({mantlet:[.7,.48,.24],brake:'double',barrelR:.058,tipR:.052,sleeve:.5,coaxR:.03})
  for(const [X,side] of [[1,'l'],[-1,'r']]){ wheelSet(X,side); into('$hull')
    for(const w of M.wheels.filter((w,i)=>i%2===0)){const z=w.z-.26
      box('bogie',3,X*(M.trackX-.27),w.y+.1,z,.1,.18,.62)
      box('leaf_spring',8,X*(M.trackX-.3),w.y+.3,z,.08,.06,.6)
      box('bogie_arm',3,X*(M.trackX-.2),w.y+.03,z+.26,.06,.06,.2,30); box('bogie_arm',3,X*(M.trackX-.2),w.y+.03,z-.26,.06,.06,.2,-30)}
    for(const r of M.rollers){drum('return_roller',7,X*M.trackX,r.y,r.z,r.r,.3,'x',14); box('roller_bracket',3,X*(M.trackX-.25),r.y,r.z,.14,.06,.06)}
    box('final_drive',3,X*(M.trackX-.22),M.sprocket.y,M.sprocket.z,.2,.36,.36)
    box('idler_mount',3,X*(M.trackX-.22),M.idler.y,M.idler.z,.18,.26,.26)
    trackLoop(X,side)
  }
}

// Common running gear: wheels, suspension arms, return rollers, drive housings and the track loop on both sides.
function runningGear(arm){
  for(const [X,side] of [[1,'l'],[-1,'r']]){ wheelSet(X,side); into('$hull')
    const inner=M.trackX-M.trackW/2-.1
    M.wheels.forEach((w,i)=>{
      if(arm==='torsion'){ // torsion-bar swing arm from the hull side to the hub
        box('swing_arm',3,X*inner,w.y+w.r*.28,w.z+w.r*.38,.08,.07,w.r*.85,-30)
        drum('arm_boss',3,X*(inner-.04),w.y+w.r*.52,w.z+w.r*.7,.07,.1,'x',10)
      } else if(arm==='bogie' && i%2===0 && M.wheels[i+1]){ // leaf-spring bogie carrying a pair of wheels
        const n=M.wheels[i+1],z=(w.z+n.z)/2,span=Math.abs(w.z-n.z)
        box('bogie',3,X*inner,w.y+w.r*.35,z,.1,w.r*.7,span*.75)
        box('leaf_spring',8,X*(inner-.03),w.y+w.r*.7+.02,z,.08,.06,span*.9)
        box('bogie_arm',3,X*(inner+.05),w.y+.02,w.z-span*.2,.06,.06,span*.42,25); box('bogie_arm',3,X*(inner+.05),w.y+.02,n.z+span*.2,.06,.06,span*.42,-25)
      } else if(arm==='leaf'){ // quarter-elliptic spring per wheel
        box('swing_arm',3,X*inner,w.y+w.r*.3,w.z-w.r*.4,.07,.06,w.r*.9,25)
        box('leaf_spring',8,X*(inner-.03),w.y+w.r*.85,w.z-w.r*.55,.07,.05,w.r*1.3,-8)
      } else if(arm==='girder'){ // Krupp suspension: an outer girder over the rear wheels
        box('swing_arm',3,X*inner,w.y+w.r*.3,w.z+w.r*.3,.07,.06,w.r*.8,-25)
      }
    })
    if(arm==='girder'){const a=M.wheels[1],b=M.wheels[M.wheels.length-1]
      box('girder',3,X*(M.trackX+M.trackW/2+.08),a.y+.02,(a.z+b.z)/2,.06,.12,Math.abs(a.z-b.z)+.2)
      for(const w of M.wheels.slice(1))box('girder_hub',8,X*(M.trackX+M.trackW/2+.04),w.y,w.z,.06,.08,.08)}
    for(const r of M.rollers){drum('return_roller',7,X*M.trackX,r.y,r.z,r.r,M.trackW*.7,'x',14); box('roller_bracket',3,X*(M.trackX-M.trackW*.45),r.y,r.z,.14,.06,.06)}
    box('final_drive',3,X*(M.trackX-M.trackW*.5),M.sprocket.y,M.sprocket.z,.2,M.sprocket.r*1.1,M.sprocket.r*1.1)
    box('idler_mount',3,X*(M.trackX-M.trackW*.5),M.idler.y,M.idler.z,.18,M.idler.r*.8,M.idler.r*.8)
    trackLoop(X,side)
  }
}
function seats(z,y,x=.55){for(const s of [x,-x]){into('$hull');box('seat',15,s,y,z,.38,.08,.36); box('seat_back',15,s,y+.22,z-.21,.36,.4,.06,-8); box('seat_post',8,s,(y-.04+.55)/2,z,.08,Math.max(.02,y-.04-.55),.08)}}

build.de_panther_g=()=>{
  bone('$hull')
  // lower hull and nose
  box('belly',3,0,.6,-.1,1.94,.1,6.2)
  for(const X of [1,-1]) box('lower_side',0,X*.98,.95,-.1,.06,.8,6.3)
  plate('lower_nose',1,0,2.95,.58,3.43,1.0,1.96,.08)
  plate('glacis',0,0,3.43,1.0,2.2,1.87,3.0,.08)
  box('glacis_lip',2,0,1.0,3.42,3.0,.06,.06)
  // superstructure: sponsons over the tracks and sides sloped inwards
  for(const X of [1,-1]){
    box('sponson_floor',3,X*1.32,1.29,-.25,.66,.03,5.8)
    box('upper_side',0,X*1.52,1.58,-.45,.07,.66,5.5,0,0,X*-25)
    box('upper_side_rear',2,X*1.47,1.55,-3.05,.06,.58,.6,0,0,X*-25)
    // Schürzen of thin plate on a rail along the sponson edge
    box('schurze_rail',3,X*1.67,1.27,-.25,.08,.04,5.9)
    for(let k=0;k<6;k++){box('schurze',k%2?0:2,X*1.72,1.0,2.45-k*.98,.025,.56,.96)
      box('schurze_hanger',3,X*1.695,1.25,2.45-k*.98,.05,.06,.08)}
    box('fender',1,X*1.33,1.36,3.12,.66,.03,.62,-22)
    box('fender_rear',1,X*1.33,1.3,-3.18,.66,.03,.4)
    // tools stowed on the hull sides
    box('tool_shovel',10,X*1.3,1.91,.9,.11,.03,1.0); box('tool_axe',10,X*1.18,1.91,-.4,.07,.03,.85)
    drum('cleaning_rods',8,X*1.12,1.92,-1.6,.035,1.6,'z',10)
    box('tow_cable',13,X*1.4,1.62,-.4,.05,.05,4.6,0,0,X*-25)
    drum('exhaust',14,X*.42,1.7,-3.33,.075,1.05,'y',12)
    drum('flame_guard',14,X*.42,2.27,-3.33,.1,.14,'y',12)
    box('exhaust_mount',3,X*.42,1.25,-3.24,.18,.16,.12)
    box('stowage_box',2,X*1.0,1.28,-3.3,.42,.34,.24)
    box('tow_hook',3,X*.72,.78,3.0,.12,.16,.16)
    box('tow_shackle',3,X*.72,.66,-3.2,.1,.14,.14)
  }
  // deck, rear plate, engine deck grilles and fans
  box('front_deck',1,0,1.88,1.65,2.95,.05,1.2)
  box('turret_deck',0,0,1.88,.1,2.95,.05,1.9)
  box('engine_deck',1,0,1.86,-1.95,2.95,.05,2.1)
  plate('rear_plate',0,0,-3.25,.62,-2.95,1.87,2.0,.06)
  for(const X of [1,-1]){
    drum('fan_cover',2,X*.65,1.91,-1.95,.33,.05,'y',20)
    for(let k=0;k<5;k++)box('fan_rib',3,X*.65,1.94,-2.23+k*.14,.58,.02,.03)
    box('grille',3,X*.65,1.9,-1.25,.7,.04,.42); box('grille',3,X*.65,1.9,-2.65,.7,.04,.32)
    for(let k=0;k<6;k++)box('grille_bar',13,X*.65,1.925,-1.43+k*.07,.66,.02,.02)
  }
  box('engine_hatch',2,0,1.9,-1.95,.62,.04,.85)
  // driver and radio operator positions; the G has periscopes and a ball-mounted MG
  for(const x of [.6,-.6]){box('hull_hatch',2,x,1.915,1.7,.56,.03,.52); box('hatch_hinge',3,x,1.935,1.45,.5,.03,.04)
    box('periscope',9,x,1.93,2.1,.16,.06,.08)}
  drum('ball_mount',3,-.6,1.38,2.98,.13,.16,'z',16)
  drum('bow_mg',13,-.6,1.38,3.16,.03,.3,'z',10)
  drum('headlight',3,.95,1.96,2.15,.08,.12,'z',12); drum('headlight_lens',9,.95,1.96,2.22,.065,.01,'z',12)
  drum('antenna_base',13,-1.15,1.92,-2.6,.04,.08,'y',8); drum('antenna',13,-1.15,2.9,-2.6,.008,1.9,'y',6)
  drum('jack',13,0,1.2,-3.32,.08,.5,'x',10)
  seats(2.2,.64,.6)
  // turret
  const ty=S.turret.y,tz=S.turret.z,top=ty+.82
  bone('$turret',0,ty,tz)
  drum('turret_race',3,0,ty+.02,tz,.95,.06,'y',32)
  for(const X of [1,-1]){
    box('turret_side',0,X*.88,ty+.41,tz-.15,.08,.88,2.2,0,0,X*-25)
    box('turret_side_front',2,X*.72,ty+.41,tz+.93,.4,.84,.08,0,X*-30)
    box('vision_port',3,X*.8,ty+.5,tz+.3,.04,.08,.12)
    box('lifting_eye',3,X*.6,top+.04,tz+.7,.06,.1,.06)
    box('turret_seat',15,X*.4,.95,X>0?S.seats.gunner[1]:S.seats.loader[1],.32,.06,.3)
    box('seat_hanger',8,X*.4,(.98+ty)/2,X>0?S.seats.gunner[1]:S.seats.loader[1],.04,ty-.98,.04)
  }
  plate('turret_front',0,0,tz+1.0,ty+.02,tz+.9,top,1.5,.1)
  plate('turret_rear',0,0,tz-1.33,ty+.02,tz-1.22,top,1.62,.08)
  box('roof',1,0,top,tz-.15,1.42,.05,2.16)
  box('roof_front',0,0,top-.03,tz+.82,1.3,.05,.22,10)
  bone('$loader',0,ty+.68,tz-1.32)
  drum('escape_hatch',2,0,ty+.4,tz-1.33,.27,.05,'z',20)
  box('escape_grip',3,0,ty+.4,tz-1.37,.16,.02,.03)
  into('$turret')
  drum('close_defence',3,-.32,top+.05,tz-.55,.1,.08,'y',12)
  box('loader_periscope',9,-.42,top+.04,tz+.4,.1,.06,.06)
  drum('ventilator',3,0,top+.05,tz+.45,.1,.08,'y',12)
  box('commander_seat',15,S.seats.commander[0],1.2,S.seats.commander[1],.34,.06,.3)
  box('seat_hanger',8,S.seats.commander[0],(1.23+ty)/2,S.seats.commander[1],.04,ty-1.23,.04)
  cupola(S.seats.commander[0],top,S.seats.commander[1],.33,.25)
  gun({mantlet:[1.05,.56,.22],brake:'double',barrelR:.06,tipR:.052,sleeve:.45,coaxR:.03})
  into('$cannon')
  drum('mantlet_curve',2,0,S.gun.y,S.gun.z+.02,.3,1.02,'x',20)
  box('mantlet_chin',0,0,S.gun.y-.3,S.gun.z+.1,.98,.12,.26,-25)
  runningGear('torsion')
}

build.de_tiger_ii=()=>{
  bone('$hull')
  box('belly',3,0,.55,-.1,2.1,.1,6.7)
  for(const X of [1,-1]) box('lower_side',0,X*1.06,.95,-.1,.06,.8,7.0)
  plate('lower_nose',1,0,3.2,.53,3.69,1.05,2.12,.1)
  plate('glacis',0,0,3.69,1.05,2.45,2.03,3.3,.1)
  box('glacis_lip',2,0,1.05,3.68,3.3,.07,.07)
  for(const X of [1,-1]){
    box('sponson_floor',3,X*1.44,1.37,-.25,.8,.03,6.4)
    box('upper_side',0,X*1.66,1.7,-.5,.08,.7,6.1,0,0,X*-25)
    box('upper_side_rear',2,X*1.6,1.66,-3.5,.07,.62,.5,0,0,X*-25)
    box('schurze_rail',3,X*1.82,1.36,-.25,.08,.04,6.5)
    for(let k=0;k<7;k++){box('schurze',k%2?0:2,X*1.87,1.08,2.85-k*.98,.025,.56,.96)
      box('schurze_hanger',3,X*1.845,1.33,2.85-k*.98,.05,.06,.08)}
    box('fender',1,X*1.44,1.46,3.42,.8,.03,.6,-22)
    box('fender_rear',1,X*1.44,1.38,-3.62,.8,.03,.4)
    box('tool_shovel',10,X*1.42,2.07,1.1,.11,.03,1.0); box('tool_axe',10,X*1.3,2.07,-.3,.07,.03,.85)
    drum('cleaning_rods',8,X*1.25,2.08,-1.7,.035,1.8,'z',10)
    box('tow_cable',13,X*1.55,1.74,-.5,.05,.05,5.2,0,0,X*-25)
    drum('exhaust',14,X*.45,1.82,-3.8,.08,1.05,'y',12)
    drum('flame_guard',14,X*.45,2.4,-3.8,.11,.14,'y',12)
    box('exhaust_mount',3,X*.45,1.3,-3.72,.2,.16,.14)
    box('stowage_box',2,X*1.1,1.36,-3.78,.46,.36,.26)
    box('tow_hook',3,X*.78,.8,3.26,.13,.18,.18)
    box('tow_shackle',3,X*.78,.7,-3.68,.11,.15,.15)
  }
  box('front_deck',1,0,2.04,1.85,3.25,.05,1.2)
  box('turret_deck',0,0,2.04,.2,3.25,.05,2.1)
  box('engine_deck',1,0,2.02,-2.1,3.25,.05,2.5)
  plate('rear_plate',0,0,-3.72,.65,-3.35,2.03,2.15,.07)
  for(const X of [1,-1]){
    drum('fan_cover',2,X*.7,2.07,-2.2,.36,.05,'y',20)
    for(let k=0;k<5;k++)box('fan_rib',3,X*.7,2.1,-2.5+k*.15,.62,.02,.03)
    box('grille',3,X*.7,2.06,-1.45,.76,.04,.44); box('grille',3,X*.7,2.06,-2.95,.76,.04,.34)
    for(let k=0;k<6;k++)box('grille_bar',13,X*.7,2.085,-1.64+k*.075,.72,.02,.02)
  }
  box('engine_hatch',2,0,2.06,-2.2,.66,.04,.9)
  for(const x of [.65,-.65]){box('hull_hatch',2,x,2.075,1.95,.58,.03,.54); box('hatch_hinge',3,x,2.095,1.68,.52,.03,.04)
    box('periscope',9,x,2.09,2.32,.16,.06,.08)}
  drum('ball_mount',3,-.62,1.45,3.22,.14,.16,'z',16)
  drum('bow_mg',13,-.62,1.45,3.4,.03,.3,'z',10)
  drum('headlight',3,1.0,2.12,2.35,.08,.12,'z',12); drum('headlight_lens',9,1.0,2.12,2.42,.065,.01,'z',12)
  drum('antenna_base',13,-1.25,2.08,-3.0,.04,.08,'y',8); drum('antenna',13,-1.25,3.06,-3.0,.008,1.9,'y',6)
  drum('jack',13,0,1.25,-3.8,.09,.55,'x',10)
  seats(2.35,.64,.62)
  // Henschel turret: flat front plate, sides sloped 21 degrees, long bustle with the loader's escape hatch
  const ty=S.turret.y,tz=S.turret.z,top=ty+.82
  bone('$turret',0,ty,tz)
  drum('turret_race',3,0,ty+.02,tz,1.05,.06,'y',32)
  for(const X of [1,-1]){
    box('turret_side',0,X*.98,ty+.41,tz-.4,.09,.88,2.95,0,0,X*-21)
    box('vision_port',3,X*.9,ty+.5,tz+.4,.04,.08,.12)
    box('lifting_eye',3,X*.68,top+.04,tz+.8,.06,.1,.06)
    for(let k=0;k<3;k++)box('spare_link',6,X*1.05,ty+.45,tz-.25-k*.2,.04,.42,.17,0,0,X*-21)
    box('link_rail',3,X*1.04,ty+.66,tz-.45,.04,.04,.72,0,0,X*-21)
    box('turret_seat',15,X*.42,1.05,X>0?S.seats.gunner[1]:S.seats.loader[1],.32,.06,.3)
    box('seat_hanger',8,X*.42,(1.08+ty)/2,X>0?S.seats.gunner[1]:S.seats.loader[1],.04,ty-1.08,.04)
  }
  plate('turret_front',0,0,tz+1.1,ty+.02,tz+1.0,top,1.75,.12)
  plate('turret_rear',0,0,tz-1.93,ty+.02,tz-1.85,top,1.78,.08)
  box('roof',1,0,top,tz-.42,1.56,.05,2.92)
  box('roof_front',0,0,top-.03,tz+.9,1.5,.05,.24,9)
  bone('$loader',0,ty+.68,tz-1.92)
  drum('escape_hatch',2,0,ty+.4,tz-1.93,.29,.05,'z',20)
  box('escape_grip',3,0,ty+.4,tz-1.97,.16,.02,.03)
  into('$turret')
  drum('close_defence',3,-.35,top+.05,tz-.7,.1,.08,'y',12)
  box('loader_hatch',2,-.45,top+.03,tz-.9,.5,.03,.55)
  box('loader_periscope',9,-.45,top+.04,tz+.45,.1,.06,.06)
  drum('ventilator',3,0,top+.05,tz+.5,.1,.08,'y',12)
  box('commander_seat',15,S.seats.commander[0],1.3,S.seats.commander[1],.34,.06,.3)
  box('seat_hanger',8,S.seats.commander[0],(1.33+ty)/2,S.seats.commander[1],.04,ty-1.33,.04)
  cupola(S.seats.commander[0],top,S.seats.commander[1],.33,.24)
  gun({mantlet:[.66,.66,.2],brake:'double',barrelR:.068,tipR:.058,sleeve:.6,coaxR:.03})
  into('$cannon')
  drum('mantlet_pot',2,0,S.gun.y,S.gun.z+.42,.34,.46,'z',20,.2)
  runningGear('torsion')
}

// Early box-hull tanks (Pz I, II, III, 38(t), StuG III). o: hull and turret dimensions in metres, see each call below.
function classic(o){
  const L=M.hullLength,F=L/2,R=-L/2,sx=o.sx,lw=o.lw,ys=o.ys,yd=o.yd,ye=o.ye,yb=o.yb,zd=o.zd,ze=o.ze
  bone('$hull')
  box('belly',3,0,yb,-.05,2*lw-.04,.1,L-.9)
  for(const X of [1,-1]) box('lower_side',0,X*lw,(yb+ys)/2,-.05,.06,ys-yb,L-.5)
  plate('lower_nose',1,0,F-.42,yb-.02,F,ys-.32,2*lw,.07)
  plate('nose',0,0,F,ys-.32,F-.04,ys,2*lw+.04,.06)
  plate('glacis',2,0,F-.04,ys,zd,ys+.06,2*lw+.04,.06)
  for(const X of [1,-1]){
    box('sponson_floor',3,X*(lw+(sx-lw)/2),ys+.015,(zd+R)/2,sx-lw,.03,zd-R-.1)
    box('upper_side',0,X*(sx-.03),(ys+yd)/2,(zd+R)/2,.06,yd-ys,zd-R-.08)
    box('front_fender',1,X*(lw+(sx-lw)/2),ys+.03,(F+zd)/2+.08,sx-lw+.04,.03,F-zd+.3,-10)
    box('rear_fender',1,X*(lw+(sx-lw)/2),ys,R-.12,sx-lw,.03,.35)
    drum('headlight',3,X*(lw-.12),ys+.15,F-.12,.07,.11,'z',12); drum('headlight_lens',9,X*(lw-.12),ys+.15,F-.06,.055,.01,'z',12)
    box('tow_hook',3,X*(lw-.3),ys-.36,F+.03,.1,.12,.12)
    box('tow_bracket',3,X*(lw-.3),yb+.25,R-.05,.1,.12,.12)
    if(o.sideHatch) box('escape_hatch',2,X*(sx+.005),(ys+yd)/2,.1,.03,(yd-ys)*.7,.7)
    if(o.rivets) for(let k=0;k<Math.floor((zd-R)/.25);k++)drum('rivet',8,X*(sx+.002),yd-.06,R+.15+k*.25,.016,.02,'x',6)
    if(o.skirts){
      box('schurze_rail',3,X*(sx+.04),yd-.08,(zd+R)/2,.09,.04,zd-R-.2)
      const n=Math.floor((zd-R-.2)/.98)
      for(let k=0;k<n;k++){const z=zd-.6-k*.98
        box('schurze',k%2?0:2,X*(sx+.13),yd-.52,z,.025,.86,.96); box('schurze_hanger',3,X*(sx+.105),yd-.1,z,.07,.05,.06)}
    }
  }
  plate('driver_plate',0,0,zd,ys,zd-.04,yd,2*sx,.08)
  box('front_deck',1,0,yd,(zd+ze)/2,2*sx,.05,zd-ze)
  box('engine_deck',1,0,ye,(ze+R)/2+.02,2*sx,.05,ze-R+.04)
  if(yd-ye>.02) plate('deck_step',2,0,ze,yd,ze-.04,ye,2*sx,.05)
  plate('rear_plate',0,0,R,yb+.08,R-.02,ye,2*sx-.1,.06)
  box('visor',3,o.drv,ys+(yd-ys)*.62,zd+.03,.34,.15,.06); box('visor_glass',9,o.drv,ys+(yd-ys)*.63,zd+.065,.2,.04,.02)
  if(o.bow){drum('ball_mount',3,-o.drv,ys+(yd-ys)*.55,zd+.04,.11,.1,'z',14); drum('bow_mg',13,-o.drv,ys+(yd-ys)*.55,zd+.18,.025,.26,'z',8)}
  for(const x of o.hatches||[]){box('hull_hatch',2,x,yd+.03,zd-.35,.48,.03,.42); box('hatch_hinge',3,x,yd+.05,zd-.15,.42,.03,.04)}
  for(const X of [1,-1]){
    box('engine_hatch',2,X*sx*.33,ye+.03,R+(ze-R)*.55,sx*.55,.03,(ze-R)*.42)
    for(let k=0;k<5;k++)box('intake_slat',3,X*sx*.33,ye+.03,R+.12+k*.07,sx*.5,.02,.03)
    box('tool_shovel',10,X*(sx-.16),yd+.04,(zd+ze)/2,.11,.03,Math.min(1,zd-ze-.1))
    box('tool_pick',10,X*(sx-.12),ye+.04,R+(ze-R)*.5,.08,.03,Math.min(.85,ze-R-.2))
  }
  drum('muffler',14,0,yb+.32,R-.15,.13,2*lw*.6,'x',14)
  drum('exhaust_pipe',14,lw*.55,ye-.2,R-.12,.035,.3,'y',8)
  drum('jack',13,-sx*.5,ye+.07,R+.25,.06,.4,'x',10)
  drum('antenna_base',13,-(sx-.12),yd+.05,ze+.2,.035,.08,'y',8); drum('antenna',13,-(sx-.12),yd+.9,ze+.2,.007,1.6,'y',6)
  drum('spare_wheel',7,sx*.55,ye+.06,R+.3,M.wheels[0].r*.8,.08,'y',16)
  for(const [x,z] of o.crew){box('seat',15,x,yb+.24,z,.36,.08,.34); box('seat_back',15,x,yb+.46,z-.2,.34,.38,.06,-8); box('seat_post',8,x,yb+.12,z,.08,.16,.08)}
  if(o.casemate) casemate(o); else turret(o)
  runningGear(o.suspension)
}
function turret(o){
  const t=o.t,ty=S.turret.y,tz=S.turret.z,top=ty+t.h
  bone('$turret',0,ty,tz)
  drum('turret_race',3,0,ty+.02,tz,t.w*.92,.05,'y',28)
  for(const X of [1,-1]){
    box('turret_side',0,X*t.w,ty+t.h/2,tz+(t.f-t.r)/2,.06,t.h,t.f+t.r,0,0,X*-t.lean)
    box('pistol_port',3,X*(t.w+.01),ty+t.h*.45,tz+t.f*.4,.03,.06,.06)
    if(t.doors && X>0){box('side_door',2,X*(t.w+.015),ty+t.h*.55,tz-.05,.04,t.h*.65,.38,0,0,X*-t.lean)
      box('door_vision',9,X*(t.w+.04),ty+t.h*.65,tz-.05,.02,.04,.14)}
    if(t.skirt){box('turret_skirt',2,X*(t.w+.3),ty+t.h*.5,tz-.05,.02,t.h*.95,t.f+t.r-.2)
      box('skirt_arm',3,X*(t.w+.15),ty+t.h*.8,tz+.35,.3,.03,.03); box('skirt_arm',3,X*(t.w+.15),ty+t.h*.8,tz-.45,.3,.03,.03)}
    const st=o.seatsT&&o.seatsT[X>0?0:1]
    if(st){box('turret_seat',15,st[0],ty-.75,st[1],.3,.06,.28); box('seat_hanger',8,st[0],ty-.36,st[1],.04,.72,.04)}
  }
  plate('turret_front',0,0,tz+t.f,ty,tz+t.f-t.h*Math.tan(t.face/deg),top,2*t.w*.9,.07)
  box('turret_rear',0,0,ty+t.h/2,tz-t.r,2*t.w-.08,t.h,.06)
  box('roof',1,0,top,tz+(t.f-t.r)/2,2*t.w-.1*t.h,.05,t.f+t.r)
  if(t.bin){box('stowage_bin',2,0,ty+t.h*.55,tz-t.r-.13,2*t.w*.8,t.h*.65,.24); box('bin_lid',1,0,ty+t.h*.9,tz-t.r-.13,2*t.w*.82,.04,.26)}
  // loader door on the right side, or a roof flap when the turret has no side doors
  if(t.doors){bone('$loader',-(t.w-.02),ty+t.h*.88,tz-.05)
    box('side_door',2,-(t.w+.015),ty+t.h*.55,tz-.05,.04,t.h*.65,.38,0,0,t.lean); box('door_vision',9,-(t.w+.04),ty+t.h*.65,tz-.05,.02,.04,.14)}
  else {bone('$loader',-t.w*.45,top+.03,tz-t.r*.2); box('roof_flap',2,-t.w*.45,top+.035,tz-t.r*.2+.16,.32,.03,.32)}
  into('$turret')
  drum('ventilator',3,t.w*.3,top+.04,tz+t.f*.5,.07,.06,'y',10)
  if(t.cupola) cupola(t.cupola[0],top,t.cupola[1],t.cupola[2],t.cupola[3])
  else {bone('$hatch',t.hatch[0],top+.04,t.hatch[1]-.22); box('turret_hatch',2,t.hatch[0],top+.045,t.hatch[1],.4,.03,.44); box('hatch_grip',3,t.hatch[0],top+.07,t.hatch[1],.12,.02,.03)}
  gun(o.g)
}
// StuG: fixed casemate in the hull, only the gun mount turns (limited traverse in tanks.json).
function casemate(o){
  const c=o.c,ty=S.turret.y,tz=S.turret.z,top=c.top,front=c.front,back=c.back,w=c.w
  into('$hull')
  for(const X of [1,-1]){
    box('casemate_side',0,X*w,(o.yd+top)/2,(front+back)/2-.1,.06,top-o.yd,front-back-.2,0,0,X*-10)
    box('side_plate',2,X*(w+.06),(o.yd+top)/2-.04,(front+back)/2,.03,top-o.yd-.1,front-back-.5,0,0,X*-10)
  }
  plate('casemate_front',0,0,front,o.yd,front-.3,top-.06,2*w-.1,.09)
  plate('casemate_roof_front',1,0,front-.3,top-.06,front-.75,top,2*w-.1,.05)
  box('casemate_roof',1,0,top,(front-.75+back)/2,2*w-.1,.05,front-.75-back)
  box('casemate_rear',0,0,(o.yd+top)/2,back,2*w-.08,top-o.yd,.06)
  box('gun_opening',13,0,S.gun.y,front-.17,.5,.36,.2)
  box('loader_hatch',2,-w*.45,top+.03,back+.45,.55,.03,.5)
  box('mg_shield',2,-w*.45,top+.2,back+.85,.5,.32,.03,-8)
  drum('roof_mg',13,-w*.45,top+.3,back+.95,.025,.4,'z',8)
  drum('sight_hood',3,w*.42,top+.05,front-.95,.08,.1,'y',10)
  bone('$hatch',c.cupola[0],top+.27,c.cupola[1]-c.cupola[2])
  into('$hull'); cupolaFixed(c.cupola[0],top,c.cupola[1],c.cupola[2],c.cupola[3])
  bone('$loader',-w*.45,top+.03,back+.2); box('loader_flap',2,-w*.45,top+.035,back+.32,.5,.03,.25)
  into('$hull')
  for(const [x,z,y] of o.seatsT) {box('crew_seat',15,x,y,z,.3,.06,.28); box('seat_post',8,x,(y-.03+o.yb+.05)/2,z,.06,y-.03-o.yb-.05,.06)}
  bone('$turret',0,ty,tz)
  box('gun_cradle',8,0,S.gun.y,S.gun.z-.35,.42,.36,.7)
  box('elevation_arc',3,.25,S.gun.y-.2,S.gun.z-.3,.04,.3,.5)
  box('cradle_pivot',3,0,ty+.04,tz,.5,.08,.5)
  gun(o.g)
  into('$cannon'); drum('mantlet_pot',2,0,S.gun.y,S.gun.z+.25,.26,.34,'z',18,.15)
}
// Cupola fixed to the hull (StuG): ring and vision blocks in $hull, the lid in $hatch.
function cupolaFixed(x,y,z,r,h){
  drum('cupola',2,x,y+h/2,z,r,h,'y',20)
  for(let k=0;k<5;k++){const t=2*pi*k/5+pi/5; box('vision_block',9,x+(r+.005)*sin(t),y+h*.55,z+(r+.005)*cos(t),.11,.05,.03,0,t*deg)}
  drum('cupola_rim',1,x,y+h+.012,z,r*1.04,.025,'y',20)
  into('$hatch'); drum('cupola_hatch',0,x,y+h+.04,z,r*.92,.04,'y',20); box('hatch_grip',3,x,y+h+.07,z,.14,.02,.03)
}

build.de_pz_iii_m=()=>classic({sx:1.45,lw:.98,yb:.42,ys:1.06,yd:1.64,ye:1.6,zd:1.95,ze:-.75,drv:.45,bow:true,hatches:[.45,-.45],
  sideHatch:true,skirts:true,suspension:'torsion',crew:[[.45,1.6],[-.45,1.6]],seatsT:[[.38,.35],[-.38,.35]],
  t:{w:.82,f:.85,r:.95,h:.6,lean:12,face:12,doors:true,bin:true,skirt:true,cupola:[0,-.55,.3,.24]},
  g:{mantlet:[.62,.42,.2],brake:'none',barrelR:.042,tipR:.038,sleeve:.38,coaxR:.028}})

build.de_stug_iii_g=()=>classic({sx:1.45,lw:.98,yb:.42,ys:1.06,yd:1.38,ye:1.36,zd:1.95,ze:-.75,drv:.45,bow:false,hatches:[],
  skirts:true,suspension:'torsion',crew:[[.45,1.45]],seatsT:[[.45,.75,.9],[-.45,.6,.9],[.45,.05,1.2]],casemate:true,
  c:{front:1.95,back:-.7,w:1.3,top:2.1,cupola:[.45,.05,.26,.22]},
  g:{mantlet:[.5,.4,.12],brake:'double',barrelR:.05,tipR:.045,sleeve:.3,coaxR:.025}})

build.de_pz_38t=()=>classic({sx:1.05,lw:.66,yb:.36,ys:.95,yd:1.55,ye:1.5,zd:1.55,ze:-.6,drv:.4,bow:true,hatches:[],
  rivets:true,suspension:'bogie',crew:[[.4,1.25],[-.4,1.25]],seatsT:[[.28,.2],[-.28,.2]],
  t:{w:.62,f:.6,r:.7,h:.55,lean:8,face:5,cupola:[.2,-.35,.22,.18]},
  g:{mantlet:[.4,.32,.14],brake:'none',barrelR:.03,tipR:.028,sleeve:.3,coaxR:.022,breech:[.2,.2,.5]}})
build.de_pz_ii_f=()=>classic({sx:1.1,lw:.7,yb:.32,ys:.86,yd:1.42,ye:1.38,zd:1.6,ze:-.55,drv:.25,bow:false,hatches:[],
  suspension:'leaf',crew:[[.25,1.3]],seatsT:[[.25,.15],[-.25,.15]],
  t:{w:.58,f:.55,r:.6,h:.5,lean:10,face:8,cupola:[0,-.25,.24,.17]},
  g:{mantlet:[.36,.28,.12],brake:'none',barrelR:.022,tipR:.02,sleeve:.25,coaxR:.018,breech:[.16,.16,.42]}})
build.de_pz_i_b=()=>classic({sx:1.03,lw:.66,yb:.32,ys:.84,yd:1.25,ye:1.22,zd:1.35,ze:-.45,drv:.25,bow:false,hatches:[],
  suspension:'girder',crew:[[.25,1.1]],seatsT:[[0,.05]],
  t:{w:.48,f:.45,r:.5,h:.45,lean:8,face:6,hatch:[0,-.15]},
  g:{mantlet:[.36,.26,.1],brake:'none',barrelR:.018,tipR:.02,sleeve:.25,twin:.14,breech:[.3,.12,.3]}})

build[S.id]()
Canvas.updateAll()
return [Project.name,Outliner.elements.length,Object.keys(groups).length]
