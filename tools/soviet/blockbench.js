// Blockbench MCP execute_script body. params.rows = [ [id, kind, primary, secondary, detail], ... ]
return (async()=>{
const root='D:/Historicalnationsarsenal/',assets=root+'src/main/resources/assets/historical_nations_arsenal/';
const pal={steel:'414953',edge:'69727a',dark:'252b31',ebony:'302c2a',walnut:'844628',birch:'aa6738',leather:'613923',brass:'bd9149',web:'a19368',green:'525a38',olive:'77784e',khaki:'948657',sand:'b39d70',felt:'6c6559',fur:'8e8a80',blue:'3d5770',navy:'242f42',denim:'435567',white:'dedbcb',red:'923339',wine:'692935',air:'6190a9',glass:'49949e',black:'21252b',gold:'dbac55',pine:'346344',cream:'eadfc2',rust:'784637',coal:'414142'};
const wait=t=>new Promise(r=>setTimeout(r,t)),write=(p,obj)=>Blockbench.writeFile(p,{content:typeof obj=='string'?obj:JSON.stringify(obj,null,1)});
const results=[];
for(const [id,kind,primary,trim,detail] of params.rows){
const name='su_'+id,gun=kind==='gun',armor=!gun&&kind!=='gear';
newProject(Formats.bedrock); Project.name=Project.geometry_name=name;
const project=Project;Project.box_uv=true;Project.texture_width=Project.texture_height=128;
const canvas=document.createElement('canvas');canvas.width=canvas.height=256;
const ctx=canvas.getContext('2d');let seed=[...id].reduce((s,c)=>s*31+c.charCodeAt(0)|0,512);
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
let u=0,v=0,row=0,parts={},active;
function part(label,x=0,y=8,z=0,parent=null){
 let g=new Group({name:label,origin:[-x,y,z]});if(parent)g.addTo(parts[parent]);g.init();parts[label]=g;active=g;
}
function paint(mat,w,h,d){
 const W=Math.ceil(2*(w+d))+2,H=Math.ceil(h+d)+2;
 if(u+W>128){v+=row;u=row=0} if(v+H>128)throw Error(name+' atlas overflow');
 const rgb=pal[mat].match(/../g).map(c=>parseInt(c,16)),grain=['walnut','birch'].includes(mat),metal=['steel','dark','edge','brass','gold','glass'].includes(mat);
 for(let j=0;j<H*2;j++)for(let i=0;i<W*2;i++){
  let q=(rand()-.5)*(metal?9:17)+ (grain?Math.sin(j*2.1+Math.sin(i*.32)*.8)*13:metal?(j%5===2?14:-4):((i^j)&1)*4);
  if(j===2+Math.floor(2*d))q+=14;if(j===Math.ceil(2*(d+h))+1)q-=16;
  ctx.fillStyle='rgb('+rgb.map(x=>Math.round(x+q)).join(',')+')';ctx.fillRect(2*u+i,2*v+j,1,1)
 }
 let uv=[u+1,v+1];u+=W;row=Math.max(row,H);return uv
}
function b(label,mat,x,y,z,w,h,d,r=0,rx=0,ry=0){
 let c=new Cube({name:label,from:[-x-w/2,y-h/2,z-d/2],to:[-x+w/2,y+h/2,z+d/2],origin:[-x,y,z],rotation:[-rx,ry,r],box_uv:true,uv_offset:paint(mat,w,h,d),autouv:0});
 c.addTo(active).init();return c
}
const pair=fn=>[-1,1].forEach(fn);
function disc(label,m,x,y,z,r,t,axis='z'){
 for(let i=-3;i<=3;i++){let step=2*r/7,len=2*Math.sqrt(r*r-(i*step)**2);
 if(axis==='z')b(label,m,x,y+i*step,z,len,step,t);
 else if(axis==='y')b(label,m,x+i*step,y,z,step,t,len);
 else b(label,m,x,y+i*step,z,t,step,len)}
}
Undo.initEdit({outliner:true,elements:[],textures:[]});
if(gun){
part('hold',1,8);
const is=(...ids)=>ids.includes(id),wood=is('mosin38','sks','ppd34','avs36','rpd','dpm')?'birch':'walnut';
const mos=id.startsWith('mosin'),pistol=primary==='pistol',pps=id.startsWith('pps')&&id!=='ppsh41',mg=primary==='mg',heavy=is('sg43','maxim','ds39','dshk'),pan=detail==='pan',smg=primary==='smg',ak=id==='ak47';
const L={nagant:6,tt33:5,mosin30:14,mosin38:10.6,mosin44:11.1,avs36:13.3,svt38:13.7,svt40:13,sks:11,ppd34:7.3,ppd40:7,ppsh41:8.3,pps42:8.5,pps43:7.45,dp27:14,dpm:14.1,dt29:12,maxim:12,ds39:13,sg43:14,dshk:15,rp46:14.8,rpd:12.5,ak47:9.8}[id];
function rail(n,m,start,end,y,h,d,z=0){b(n,m,(start+end)/2,y,z,end-start,h,d)}
function grip(x,y,m){
 b('grip',m,x,y,0,1.42,3.1,1.18,14);b('heel','dark',x+.34,y-1.43,0,1.55,.25,1.25,12);
 pair(s=>{b('grip panel',m==='dark'?'ebony':wood,x,y,s*.6,1.22,2.57,.13,14);
 for(let i=-3;i<=3;i++)b('grip flute','leather',x+i*.13,y-i*.07,s*.67,.054,1.56,.04,14);
 b('pin','edge',x+.2,y-.82,s*.69,.2,.2,.07)})
}
function guard(x,y){
 b('guard bow','dark',x,y-.8,0,1.38,.16,.35);pair(s=>b('guard','steel',x+.65*s,y-.41,0,.17,.93,.36,9*s));
 b('trigger','edge',x+.15,y-.28,0,.16,.62,.23,-14)
}
if(pistol){
 const rev=id==='nagant';grip(1.2,6.68,'dark');guard(-.53,7.88);
 b('frame','steel',-.56,8.3,0,4.5,1.09,1.19);
 b('hammer','dark',1.45,9.23,0,.58,.8,.6,-22);
 b('rear sight','dark',.82,9.66,0,.49,.36,.69);
 b('front blade','edge',-L+.4,9.68,0,.34,.42,.31);
 if(rev){
 rail('barrel','steel',-L,-1.8,9.04,.93,.84);rail('rod','dark',-5.42,-2,8.42,.37,.39);
 disc('drum','steel',-1,9,0,1.03,2.18,'x');
 pair(s=>{for(let i=-1;i<2;i++)b('flute','dark',-1.22,9+.51*i,s*(1-.14*Math.abs(i)),1.33,.25,.12)});
 b('bridge','dark',-.55,10,0,3.22,.22,1.12);
 }else{
 for(let i=0;i<7;i++)pair(s=>b('slide serration','edge',1.17-i*.2,9.06,s*.67,.09,.82,.08,6));
 b('slide stop','edge',-.37,8.45,-.65,1.45,.23,.21);b('muzzle','dark',-4.89,9.11,0,.42,.65,.71)
 }
 part('action',0,9,0,'hold');b(rev?'latch':'slide','steel',rev?.49:-1.7,9.08,0,rev?.9:6.48,rev?1:1.08,rev?1.2:1.32);
 part('feed',1.5,5,0,'hold');b(rev?'loading gate':'floor plate','dark',rev?.35:1.56,rev?8.87:5.08,rev?.69:0,1.18,.49,rev?.24:1.13)
}else{
 const y=8.8;
 rail('barrel','steel',-L,-1.9,y,heavy?.95:.61,heavy?.95:.61);
 rail('receiver','dark',heavy?-4:-3.7,heavy?4:2.1,8.55,heavy?2.25:1.39,heavy?2.18:1.47);
 rail('top cover','steel',-3.53,1.83,9.24,.48,1.25);
 for(let i=0;i<3;i++)pair(s=>b('rivet','edge',1.48-i*2.29,8.58,s*(heavy?1.1:.75),.19,.19,.09));
 b('rear leaf','edge',-2.85,9.58,0,1.12,.32,.58,6);
 b('sight base','dark',-L+.93,9.15,0,.54,1.23,.68);
 pair(s=>b('front ear','steel',-L+.93,9.94,s*.29,.44,.54,.135));
 b('post','edge',-L+.93,9.93,0,.18,.5,.1);
 if(heavy){
 if(id==='sg43')b('shield brace','green',-4,7,0,1.3,.74,1.85);
 pair(s=>{b('spade handle','walnut',4.41,8.5,s*.93,.68,2.6,.65);b('yoke','steel',3.97,8.33,s*.93,.84,.6,.66)});
 b('cradle','green',-.5,6.72,0,5.9,1.48,2.07);
 if(id==='ds39'){
 b('tripod','green',0,5.4,0,1.8,1.8,1.8);
 b('front stay','green',-2.7,3.74,0,6.8,.52,.64,-32);
 pair(s=>b('rear stay','green',2.45,3.76,s*1.25,6.5,.64,.57,34,0,s*26))
 }else{
 b('axle','green',-.55,4.96,0,1.15,2.7,6.26);
 pair(s=>{
 disc('tyre','dark',-.55,4.42,3.1*s,2.57,.84);
 disc('wheel','green',-.55,4.42,3.52*s,2.15,.18);
 disc('hub','steel',-.55,4.42,3.67*s,.78,.32);
 for(let n=0;n<4;n++)b('spoke','olive',-.55,4.42,s*(3.62+n*.015),4.1,.21,.09,45*n);
 b('trail','green',3.71,4.33,s*.7,9.64,.55,.6,24);
 });
 b('foot','steel',8,2.45,0,1.2,.6,2.8);
 if(id!=='dshk'){pair(s=>b('shield','green',-4.3,8.41,s*2.66,.42,6,3.04));
 b('shield sill','green',-4.3,6.51,0,.43,2.24,2.46)}
 }
 if(id==='maxim'){disc('cooling jacket','green',-7.59,y,0,1.27,7.76,'x');for(let x of [-11.27,-4.94])disc('jacket ring','steel',x,y,0,1.38,.39,'x')}
 else if(id==='sg43'){rail('heat cover','steel',-9,-4,8.78,1.24,1.23);b('carry','walnut',-5.7,9.9,0,.58,2.87,.7,30)}
 else{for(let i=0;i<17;i++)b('fin','edge',-4.28-i*.34,y,0,.14,1.53,1.52);
 if(id==='dshk')disc('brake','dark',-14.5,y,0,1.17,1.48,'x')}
 }else{
 if(pps||id==='dt29'){
 const end=id==='pps42'?10:8.75;
 pair(s=>b('stock rail','steel',(end+1)/2,8.13,s*.7,end-1,.39,.29,pps?9:0));
 b('shoulder rest','dark',end,pps?7.43:8,0,.46,2.79,1.88,6);
 b('hinge','edge',1.68,8.67,0,.78,1.34,1.88)
 }else{
 const end=ak?8.5:smg?9.3:10;
 rail('comb',wood,4.54,end,7.53,2.2,1.39);
 b('toe',wood,end-1.94,6.65,0,3.99,1.08,1.31,8);
 b('buttplate','steel',end,7.25,0,.32,3.13,1.49,3);
 b('wrist',wood,3.22,7.88,0,4.18,1.59,1.25,14);
 pair(s=>{b('sling inset','dark',end-1.33,7.74,s*.71,.87,.3,.1);
 b('keeper','brass',end-1.33,7.74,s*.77,.59,.12,.05)})
 }
 if(pps||ak||(mg&&id!=='dp27'))grip(1.75,6.69,pps?'dark':wood);
 guard(.27,7.93);
 if(mos||id.startsWith('svt')||is('sks','avs36','ak47','rpd')){
 const tail=mos?L-2.05:ak?6.9:id==='sks'?7.94:id==='svt38'?10.7:8.85;
 rail('lower stock',wood,-tail,ak||id==='rpd'?-3.28:2.52,8.1,1.12,1.52);
 rail('handguard',wood,-tail+.26,-3.59,9,.71,1.31);
 for(let x of [-tail+.21,-tail*.57])b('band','dark',x,8.51,0,.39,1.88,1.61);
 pair(s=>rail('finger groove','leather',-tail+.72,-tail*.57+.19,8.31,.24,.09,s*.747));
 if(is('mosin44','sks')){rail('folded bayonet','edge',-L+1,-L+6.5,id==='sks'?7.48:8.21,.28,.24,id==='sks'?0:.85);b('pivot','steel',-L+1.4,8.26,.34,.67,1.69,1.29)}
 if(ak||id==='sks')rail('upper tube','dark',-tail-1.2,-3.55,9.35,.52,.59);
 if(id.startsWith('svt')||id==='avs36'){
 rail('vent shroud','steel',-L+1,-tail+.54,8.9,1.28,1.29);
 for(let n=0;n<5;n++)pair(s=>b('vent','dark',-tail+.09-n*.43,9.15,s*.65,.19,.3,.06));
 for(let n=0;n<(id==='avs36'?3:5);n++)b('brake','dark',-L+.18*n,8.79,0,.11,.88,.9)
 }
 }else if(smg||mg){
 const front=mg?L-4:L-.36;
 rail('perforated jacket','steel',-front,-2.9,8.83,1.31,1.24);
 for(let i=0;i<Math.floor((front-3.2)/.58);i++){
 let x=-front+.36+i*.58;pair(s=>b('port','black',x,8.87,.626*s,.33,.59,.05,pps?12:0));b('top port','black',x,9.49,0,.33,.05,.55)}
 if(id==='ppsh41'||pps)b('cut shroud','dark',-L+.25,8.76,0,.45,1.45,1.32,-19);
 if(id.startsWith('ppd'))rail('forestock',wood,-5.43,-2.6,8.04,.9,1.47);
 if(!pps&&!mg)rail('stock',wood,-2.21,2.62,8,1.08,1.55);
 }
 if(mg){
 b('bipod collar','dark',-L+4.12,8.57,0,.61,1.64,1.71);
 pair(s=>{b('folded leg','steel',-L+6.87,7.71,s*.8,5.89,.34,.33,4);b('foot','dark',-L+9.64,7.5,s*.8,.61,.44,.6)});
 rail('flash cone','dark',-L-.12,-L+.72,y,1,1);
 if(id==='rp46')b('adapter','steel',-1.35,9.66,0,2.88,1.03,2.3);
 }
 }
 if(pps||ak)b('magazine well','dark',-1.74,7.83,0,ak?2.46:1.76,.49,1.36);
 part('action',0,9,0,'hold');b('bolt','edge',.14,9.11,-.95,.59,.39,1.54);b('knob','dark',.18,mos?8.74:9.09,-1.65,.52,mos?1.13:.52,.55);
 part('feed',-1.7,8,0,'hold');
 if(pan){let r=id==='dt29'?2.36:3.42;disc('pan','dark',-1,10.01,0,r,id==='dt29'?1.48:.95,'y');disc('lid','steel',-1,10.55,0,r*.85,.27,'y');disc('boss','edge',-1,10.89,0,.58,.52,'y')}
 else if(is('ppsh41','ppd40','rpd')){let r=id==='rpd'?1.99:1.81;disc('drum','dark',-2.09,6.56,0,r,2.11);pair(s=>{disc('face','steel',-2.09,6.56,s*1.06,r*.81,.14);disc('hub','edge',-2.09,6.56,s*1.16,.49,.14)})}
 else if(heavy||id==='rp46'){b('belt','leather',-1,8.62,1.97,1.52,.41,2.88);for(let i=0;i<6;i++)b('link','brass',-1,8.71,1.12+.43*i,1.72,.4,.28)}
 else{
 const depth=mos?.86:id==='sks'?1.37:smg?3.94:ak?4.18:2.74,w=smg?1.26:2;
 for(let n=0;n<4;n++){let x=-1.71-(ak||pps||id==='avs36'?.08*n*n:.07*n);
 b('magazine','steel',x,7.71-depth*(n+.5)/4,0,w,depth/4,1.09);
 pair(s=>b('rib','edge',x+.22,7.71-depth*(n+.5)/4,s*.56,.17,depth/4,.09))}
 b('floor','dark',-1.71-(ak||pps||id==='avs36'?.72:.21),7.66-depth,0,w+.11,.18,1.18)
 }
}
}
if(armor){
const m=primary,t=trim,p=detail,is=(...a)=>a.includes(p),badge=(y,z,c='red')=>{
 b('cockade',c, y*0,y,z,1.12,.42,.23);b('badge',c,0,y,z-.02,.47,1.08,.24);b('pin','gold',0,y,z-.16,.32,.32,.12)
};
if(kind==='head'){
 part('head',0,24);
 if(is('six','three','ridge','lamp')){
 b('shell',m,0,31.47,0,9.13,2.98,9.24);
 b('dome',m,0,33.27,0,8.47,1.12,8.66);
 b('crown',m,0,33.97,0,6.7,.56,6.96);
 b('visor',m,0,30.08,-4.42,8.98,.44,1.65,0,-9);
 b('neck',m,0,29.39,4.18,8.88,1.79,1);
 pair(s=>{
 b('skirt',m,s*4.34,29.65,.71,1,1.61,7.84,is('ridge')?s*23:s*7);
 b('rolled rim',t,s*(is('ridge')?4.65:4.45),28.91,.71,1,.23,7.98);
 for(let i of is('six')?[-2.7,2.69]:[0])b('rivet',t,s*4.59,30.57,i,.21,.34,.34);
 });
 if(is('ridge')){b('comb',m,0,34.32,0,1,.49,6.16);badge(31.47,-4.63)}
 if(is('lamp')){b('lamp','steel',0,31.5,-5,2.1,1.98,1.22);disc('lens','cream',0,31.5,-5.66,.8,.31)}
 }else if(is('mask')){
 b('rubber hood',m,0,28,0,8.58,8.55,8.61);pair(s=>{disc('rim','dark',s*2,27.69,-4.55,1.38,.78);disc('lens','glass',s*2,27.69,-5,1.08,.32)});
 b('valve','steel',0,25.62,-4.85,2.4,1.93,1.75);disc('filter',t,0,25,-6.22,1.29,1.85)
 }else if(is('pads','goggles','fur','spike')){
 b('liner',m,0,31.47,0,8.65,2.5,8.66);b('top',m,0,32.87,0,8.18,.82,8.2);
 b('nape',m,0,28.63,4.15,8.62,4.48,.76);
 pair(s=>{b('ear flap',is('fur')?t:m,s*4.28,29.27,.66,.85,4.71,6.88);
 if(is('pads','goggles')){disc('ear cup','dark',s*4.7,28.72,.18,1.69,1.18,'x');disc('pad',m,s*5.22,28.72,.18,1.35,.53,'x')}
 });
 if(is('spike')){for(let i=0;i<4;i++)b('pinnacle',m,0,33.49+i*.55,0,7-i*1.9,.57,7-i*1.9);b('flap',m,0,31,-4.32,8.43,1.8,.56);badge(31.85,-4.64,t)}
 if(is('fur')){b('fur panel',t,0,31.56,-4.26,8.9,3,1.33);b('tie',m,0,33.34,0,1.21,.36,5);badge(31.5,-4.99)}
 if(is('pads'))for(let i=-2;i<=2;i++){b('impact roll',t,i*1.65,33.36,0,1.05,1.03,8.59);b('brow roll',t,i*1.65,31.94,-4.18,1,2.67,.99)}
 if(is('goggles')){b('strap','leather',0,31,0,8.99,1.25,9.19);pair(s=>{disc('goggle rim','ebony',s*2,31,-4.89,1.68,1);disc('lens','glass',s*2,31,-5.4,1.28,.4)})}
 }else{
 b('band',is('fold','nurse')?m:t,0,31.72,0,8.61,1.59,8.63);
 if(is('fold')){b('fold',m,0,32.63,0,7.88,1.3,8.27);pair(s=>b('peak',m,s*1.46,33.31,0,2.82,.86,7.25,9*s));badge(31.97,-4.36)}
 else{
 b('crown',m,0,32.88,-.28,9.46,1.22,9.52,0,is('flat')?-7:5);
 b('welt',is('general')?'gold':m,0,33.46,-.29,9.57,.24,9.56,0,is('flat')?-7:5);
 if(!is('nurse','ribbon')){b('visor',is('flat')?m:'black',0,30.98,-4.59,7.89,.43,3.45,0,-8);
 b('chin cord',is('general')?'gold':'ebony',0,31.49,-4.36,8.7,.33,.24);
 pair(s=>b('button','brass',s*3.88,31.5,-4.51,.43,.44,.19))}
 if(is('ribbon'))pair(s=>b('ribbon',t,s*1.27,29.36,4.4,1,5.75,.32,12*s));
 if(!is('flat'))badge(32.3,-4.92,is('ribbon','general')?'gold':'red')
 }
 }
}
if(kind==='chest'){
 part('body',0,24);
 const metal=is('parade','star','captain','marine','rail')?'gold':'brass',long=is('coat','rain','marine'),high=is('boards','captain','post','parade'),civ=['factory','miner','farmer','railway','builder','fisher','merchant','official','doctor','nurse','citizen','civil_winter'].includes(id);
 b('torso',m,0,18.23,0,8.61,12.05,4.63); b('skirt',m,0,long?10.89:12.06,0,8.78,long?3.68:1.88,4.79);
 if(is('quilt'))for(let i=-4;i<=4;i++)b('batting',m,i*.91,18.12,0,.74,11.69,4.84);
 if(is('stripe')){b('bib','white',0,21.57,-2.34,4.06,4.93,.18);for(let i=0;i<5;i++)b('breton stripe','navy',0,23.43-i*.87,-2.49,4.09,.36,.18);b('sailor flap','blue',0,21.73,2.39,7,5,.23)}
 if(is('overall','nurse')){b('bib',t,0,16.61,-2.46,6.17,8.01,.42);pair(s=>b('strap',t,s*2.47,22.19,0,.83,4.42,4.99))}
 if(is('camo'))for(let i=0;i<24;i++)b('leaf',i%3?'olive':'sand',rand()*6.58-3.29,13+rand()*10.42,i%2?-2.35:2.35,1.18,.74,.12,rand()*60);
 b('collar',is('pilot','coat','quilt')?t:m,0,23.61,0,6.94,high?1.59:1.18,4.92);
 if(!is('stripe','overall','nurse','camo')){
 let off=is('blouse')?1.17:0;
 b('placket',m,off,19.1,-2.46,.8,9.77,.29);
 for(let i=0;i<(is('tabs','blouse','medic','boards','engineer')?3:5);i++){
 let x=is('marine','parade','coat')?1.36:0;
 b('button',metal,x+off,22.81-i*1.78,x?-2.4:-2.65,.36,.36,x?.32:.19);
 if(x)b('button',metal,-x,22.81-i*1.78,x?-2.4:-2.65,.36,.36,x?.32:.19)
 }}
 pair(s=>{
 if(!high&&!is('overall','nurse','quilt','camo')){b('lapel',is('stripe')?'blue':t,s*1.63,22.63,-2.53,1.21,2.69,.36,31*s);
 if(is('officer','star','engineer','rail'))for(let i=0;i<2;i++)b('rank',metal,s*(1.48+i*.38),22.39+i*.51,-2.74,.47,.38,.17,32*s)}
 if(high){b('shoulder board',t,s*4.96,24.36,0,4.47,.26,1.74);for(let i=0;i<(is('captain')?4:is('parade')?3:1);i++)b('rank',is('parade','captain')?'wine':'brass',s*(3.55+i*.79),24.54,0,.34,.14,.43)}
 if(!is('stripe','quilt','blouse','coat','marine','parade','nurse','camo','armor')){
 b('pocket',m,s*2.42,19.36,-2.47,2.76,3.17,.42);b('flap',m,s*2.42,20.67,-2.73,2.84,.94,.23);b('stud',metal,s*2.42,20.46,-2.89,.33,.32,.17)}
 });
 if(!civ||is('blouse','rain')){b('belt',is('parade')?'gold':'leather',0,15.07,0,9.05,1.25,5.36);b('buckle',metal,0,15.1,-2.81,1.79,1.21,.36);b('clasp','leather',0,15.1,-3.04,1.11,.61,.11)}
 if(is('officer','captain','engineer','medic')){b('cross strap','leather',.18,19.79,-2.98,1,10.97,.29,36);b('fastener','brass',-.8,21,-3.18,1.23,.39,.15,36)}
 if(is('armor')){b('upper plate',m,0,20,-2.74,7.99,6.77,.74);b('lower plate',m,0,14.66,-3,7.52,4.32,.77);pair(s=>b('rivet',t,s*3,17,-3.39,.48,.48,.21))}
 pair(s=>{part(s<0?'right_arm':'left_arm',s*5,22);
 b('sleeve',m,6*s,18.96,0,4.57,10.63,4.61);
 b('cuff',is('pilot','parade','stripe','rain')?t:m,s*6,13.92,0,4.75,1.12,4.76);
 if(is('quilt'))for(let i=-1;i<=1;i++)b('batting',m,s*8.29,19,1.31*i,.28,8.99,1.09);
 if(is('parade','rail','stripe'))for(let i=0;i<2;i++)b('braid',metal,s*6,14.77+.55*i,0,4.69,.24,4.71);
 if(s>0&&is('medic','nurse')){b('armband','white',6,20,0,4.89,3.25,4.91);b('cross','red',8.48,20,0,.16,2.38,.81);b('cross','red',8.49,20,0,.19,.82,2.34)}
 })
}
if(kind==='legs'||kind==='feet')pair(s=>{
 part(s<0?'right_leg':'left_leg',s*1.9,12);
 let x=s*2.06;
 if(kind==='legs'){
 b('leg',m,x,7.19,0,4.15,10.81,4.4);
 b('seat',m,x+s*.12,10.49,0,4.42,4,4.57);
 b('hem',m,x,2.33,0,is('flare')?4.87:4.27,1.37,4.56);
 b('seam',t,s*4.19,7.55,0,.22,9.84,.36);
 if(is('work'))b('pocket',t,s*4.31,9,0,.42,3.1,2.89);
 if(is('quilt'))for(let i=-1;i<=1;i++)b('batting',t,x+i*1.19,7,0,.94,9.66,4.62)
 }else{
 let h=is('low')?2.5:is('felt')?6.56:5.78;
 b('shaft',m,x,h/2,0,4.57,h,4.85);b('rim',t,x,h-.29,0,4.75,.67,4.99);
 b('toe',m,x,.95,-1.96,4.62,1.91,2.52);b('sole','black',x,.09,-.42,4.73,.51,5.99);
 b('heel','dark',x,-.13,1.52,4.62,.35,1.87);
 if(is('low'))for(let i=0;i<3;i++)b('lace',t,x,1.94,-2.25-i*.33,2.59,.13,.14)
 }
})
}
if(kind==='gear'){
part('hold',0,8);
if(id==='binoculars'){
 pair(s=>{disc('barrel','black',s*1.66,8,0,1.43,4.48);disc('objective','steel',s*1.66,8,-2,1.64,1.27);disc('glass','glass',s*1.66,8,-2.69,1.24,.26);disc('ocular','dark',s*1.38,8,2.64,1,1.34);disc('eyecup','coal',s*1.38,8,3.37,1.19,.47)});
 b('bridge','steel',0,8,0,2.42,.77,2.4);disc('focus','ebony',0,8,.64,.57,2.28)
}else if(id==='spade'){
 b('ash handle','birch',0,10,0,.92,8.7,.89);b('knob','walnut',0,14.46,0,1.16,.87,1.13);
 b('blade','steel',0,4.9,0,4.98,4.29,.38);
 for(let i=0;i<4;i++)b('edge','edge',0,2.63-.31*i,0,4.61-i,.31,.39);
 b('socket','dark',0,6.63,0,1.25,3.45,1.21);pair(s=>b('ridge','edge',s*1.96,5.01,0,.4,3.95,.68));
 b('rivet','brass',0,7.56,-.68,.36,.36,.21)
}else if(id==='flask'){
 disc('bottle','olive',0,7.79,0,3.11,3.14);
 b('neck','steel',0,11,0,1.46,1.35,1.45);b('stopper','edge',0,11.91,0,1.96,.93,1.94);
 pair(s=>b('strap','web',s*1.43,7.81,0,.69,5.92,3.44));
 b('flap','khaki',0,9.04,-1.64,4.96,1.57,.33);b('stud','brass',0,8.75,-1.88,.49,.49,.14)
}else if(id==='radio'){
 b('housing','green',0,8,0,6.89,8.43,4.05);b('panel','steel',0,9.67,-2.08,6.23,4.15,.42);
 for(let i=0;i<3;i++){disc('dial','dark',i*1.88-1.88,8.9,-2.46,.69,.64);b('index','white',i*1.88-1.88,9,-2.82,.19,.57,.12,30*i)}
 b('scale','cream',0,10.71,-2.36,4.25,.8,.18);b('aerial','dark',-2.41,16.11,0,.22,8.14,.23);
 for(let i=0;i<4;i++)b('grille','black',0,4.63+i*.69,-2.06,4.79,.31,.15);
 b('handset','black',3.65,8,0,.81,5.41,1.47); pair(s=>b('cap','dark',3.75,8+s*2.57,0,1.78,1.58,2.16))
}else{
 let ammo=id.endsWith('ammo'),pack=id==='meshok',pouch=id==='pouches',med=id==='medical',map=id==='field_bag',tool=id==='tools';
 let m=map||pouch?'leather':med?'sand':id==='service_ammo'?'coal':id==='pistol_ammo'?'rust':tool?'web':'olive',w=pouch?3.37:map?5.57:pack?7.82:6.56,h=pack?8.4:map?7.54:ammo?3.54:4.68,d=map?1.84:pack?4.67:3.34;
 if(pouch)b('belt loop','ebony',0,8,.99,6.41,1.34,1.63);
 for(let x of pouch?[-1.82,1.82]:[0]){
 b('body',m,x,8,0,w,h,d);b('flap',ammo?'green':m,x,8+h*.37,0,w+.19,h*.32,d+.34);
 pair(s=>{let x1=x+s*w*.31;b('binding',ammo?'web':'walnut',x1,8.06,0,.52,h+.37,d+.58);
 b('buckle','brass',x1,8,-d/2-.38,.74,.8,.21);b('tab','leather',x1,8,-d/2-.52,.38,.41,.14)});
 if(med){b('patch','white',0,8,-1.95,3.03,3.14,.42);pair(s=>b('mark','red',0,8,-2.18+s*.016,.79,2.58,.16,s*45+45))}
 if(ammo){b('label','cream',0,7.84,-1.73,2.61,1.4,.24);for(let i=0;i<(id==='pistol_ammo'?1:id==='rifle_ammo'?2:3);i++)b('stamp','dark',-.77+i*.69,7.84,-1.89,.35,.87,.12)}
 if(pack){b('roll','khaki',0,12.78,0,8.94,1.91,3.74);pair(s=>{b('tie','leather',s*2.51,12.81,0,.58,2.19,3.97);b('strap','web',s*2.12,8,2.84,.96,7.4,1.44,6*s)});b('outer pocket','green',0,6.77,-2.64,5.22,3.48,1.05)}
 if(map||tool){b('clasp','brass',0,8.7,-d/2-.19,.77,.81,.49);b('strap','ebony',0,8,d/2+.21,.82,h+.65,.54,22)}
 }
}
}
const texture=new Texture({name:name+'.png',width:256,height:256,uv_width:128,uv_height:128}).fromDataURL(canvas.toDataURL()).add(false);
Cube.all.forEach(c=>c.applyTexture(texture,true));Undo.finishEdit('Soviet collection '+name);Canvas.updateAll();
await wait(65);
const anims={};
if(!armor){
 function motion(label,length,tracks){
 const anim=new Animation({name:'animation.'+name+'.'+label,loop:label==='idle'?'loop':'once',length}).add(false);
 for(const [bone,channel,keys] of tracks){let a=anim.getBoneAnimator(parts[bone]);for(let [time,x,y,z] of keys)a.addKeyframe({channel,time,data_points:[{x,y,z}],interpolation:'linear'})}
 anims[anim.name]=anim.compileBedrockAnimation();
 }
 motion('idle',3,[['hold','position',[[0,0,0,0],[1.5,0,.09,0],[3,0,0,0]]]]);
 if(gun){
 motion('fire',.25,[['hold','rotation',[[0,0,0,0],[.042,0,0,primary==='mg'?3:6],[.25,0,0,0]]],['action','position',[[0,0,0,0],[.08,-.55,0,0],[.21,0,0,0]]]]);
 motion('reload',2,[['hold','rotation',[[0,0,0,0],[.4,14,0,-24],[1.55,14,0,-24],[2,0,0,0]]],['feed','position',[[0,0,0,0],[.35,0,0,0],[.8,0,detail==='pan'?2.4:-2.7,id==='nagant'?1.3:0],[1.3,0,0,0]]],['action','position',[[1.25,0,0,0],[1.52,-1.05,0,0],[1.8,0,0,0]]]]);
 }
 write(assets+'animations/item/'+name+'.animation.json',{format_version:'1.8.0',animations:anims})
}
const geo=Codecs.bedrock.compile({}),bb=Codecs.project.compile({});
const model=JSON.parse(geo)['minecraft:geometry'][0];if(!JSON.parse(bb).textures[0].source||texture.width!==256)throw Error(name+' texture');
write(root+'art/blockbench/soviet/'+name+'.bbmodel',bb);
write(assets+'geo/'+(armor?'armor/':'item/')+name+'.geo.json',geo);
write(root+'build/su-review/'+name+'.texture',canvas.toDataURL());
let pv=Preview.selected;
let bounds=new THREE.Box3();for(let c of Cube.all)bounds.expandByObject(c.mesh);
let mid=bounds.getCenter(new THREE.Vector3()),dim=bounds.getSize(new THREE.Vector3());
pv.setProjectionMode(false);pv.controls.target.copy(mid);
pv.camera.position.copy(mid).add(new THREE.Vector3(gun?-0.28:-.55,.37,-1).normalize().multiplyScalar(Math.max(dim.x,dim.y,dim.z)*1.85));pv.controls.update();pv.render();
const frame=document.createElement('canvas');frame.width=256;frame.height=192;
frame.getContext('2d').drawImage(pv.canvas,0,0,256,192);
write(root+'build/su-review/'+name+'.preview',frame.toDataURL());
if(armor){
 const scene=new THREE.Scene();scene.add(new THREE.AmbientLight(0xffffff,1));let light=new THREE.DirectionalLight(0xffffff,1);light.position.set(-20,40,-40);scene.add(light);
 for(let c of Cube.all){let mesh=c.mesh.clone();mesh.matrixAutoUpdate=false;mesh.matrix.copy(c.mesh.matrixWorld);scene.add(mesh)}
 let radius=Math.max(dim.x,dim.y,dim.z)*.69,aspect=pv.canvas.width/pv.canvas.height;
 let cam=new THREE.OrthographicCamera(-radius*aspect,radius*aspect,radius,-radius,.1,500);
 cam.position.copy(mid).add(new THREE.Vector3(-19,17,-60));cam.lookAt(mid);pv.renderer.render(scene,cam);
 let thumb=document.createElement('canvas');thumb.width=thumb.height=64;let sz=pv.canvas.height;
 thumb.getContext('2d').drawImage(pv.canvas,(pv.canvas.width-sz)/2,0,sz,sz,0,0,64,64);
 write(root+'build/su-review/'+name+'.icon',thumb.toDataURL())
}
results.push([name,Cube.all.length,model.bones.length,Animation.all.length,v+row]);
project.saved=true;await project.close(true);
}
return results;
})()
