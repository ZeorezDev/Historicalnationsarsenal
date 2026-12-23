// Body for Blockbench MCP execute_script. One Bedrock project per item, in HNA coordinates.
return (async()=>{
const root='D:/Historicalnationsarsenal/', assets=root+'src/main/resources/assets/historical_nations_arsenal/';
const palette={khaki:'847553',web:'ad995e',steel:'41464a',brass:'c7a35f',navy:'243047',tan:'a18a5e',brown:'67452f',scarlet:'b33029',red:'a73130',drab:'716644',rim:'474734',darkolive:'444e36',olive:'6c7044',ink:'202327',green:'36583e',maroon:'672537',blue:'4f667c',slate:'405367',white:'e9e8da',cream:'e0d6b7',fleece:'dcc69b',moss:'706941',sand:'c9b57d',rubber:'373735',wine:'733743',camel:'bd9f67',orange:'ec7634',brush:'ae995c',gold:'eabd59',denim:'50647a',sky:'80a7bf',cork:'c48b55',yellow:'e2b23e',coal:'3d4140',grey:'656c6d',teal:'356264',glass:'41949e',walnut:'814425',oak:'aa6b3a',blueing:'2c323b',edge:'75828a',silver:'c0c9c5'};
const put=(path,body)=>Blockbench.writeFile(path,{content:typeof body==='string'?body:JSON.stringify(body,null,1)});
let report=[];
for(const [id,kind,m,t,p] of params.rows){
 const name='gb_'+id, gun=kind==='gun', held=gun||kind==='gear', is=(...a)=>a.includes(id), style=(...a)=>a.includes(p);
 newProject(Formats.bedrock);
 const project=Project; project.name=project.geometry_name=name;
 project.box_uv=true;project.texture_width=project.texture_height=160;
 const sheet=document.createElement('canvas');sheet.width=sheet.height=320;
 const ctx=sheet.getContext('2d'), pixels=ctx.createImageData(320,320);
 let seed=[...name].reduce((n,c)=>(n*37+c.charCodeAt(0))|0,12);
 const rng=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 let u=0,v=0,row=0;
 function uv(mat,w,h,d){
   const width=Math.ceil(2*w+2*d)+3,height=Math.ceil(h+d)+3;
   if(u+width>160){u=0;v+=row;row=0}
   if(v+height>160)throw Error('Atlas overflow '+name);
   const rgb=s=>palette[s].match(/../g).map(x=>parseInt(x,16)),base=rgb(mat);
   const metal=['steel','blueing','edge','brass','silver','gold','glass'].includes(mat);
   for(let y=0;y<2*height;y++)for(let x=0;x<2*width;x++){
     let color=base, light=(rng()-.48)*(metal?9:17);
     if(mat==='brush'){
       const a=Math.sin(x*.35+y*.51)+Math.cos(y*.43-x*.11)+.4*Math.cos(x*1.4+y*.8);
       if(Math.abs(a)>.66)color=rgb(a>0?'darkolive':'brown');
     }
     if(['walnut','oak'].includes(mat))light+=Math.sin(y*2.9+.6*Math.sin(x*.34)+x*.06)*17;
     else if(metal)light+=y%7===2?19:y%7===3?6:-3;
     else light+=((x+2*y)%4===0?7:-2);
     if(y===2+Math.floor(2*d))light+=20;
     if(y===1+Math.ceil(2*d+2*h))light-=21;
     const o=4*((2*v+y)*320+2*u+x);
     for(let c=0;c<3;c++)pixels.data[o+c]=color[c]+light;
     pixels.data[o+3]=255;
   }
   const result=[u+1,v+1];u+=width;row=Math.max(row,height);return result
 }
 let parent,bones={};
 function bone(label,x,y,z=0){
   parent=new Group({name:label,origin:[-x,y,z]});
   if(held&&label!=='hold')parent.addTo(bones.hold);
   bones[label]=parent.init()
 }
 function b(label,mat,x,y,z,w,h,d,rz=0,rx=0,ry=0){
   if(!(Math.min(w,h,d)>0)||!palette[mat])throw Error(name+' '+label+' '+mat);
   const c=new Cube({name:label,from:[-x-w/2,y-h/2,z-d/2],to:[-x+w/2,y+h/2,z+d/2],origin:[-x,y,z],rotation:[-rx,ry,rz],uv_offset:uv(mat,w,h,d),box_uv:true,autouv:0});
   c.addTo(parent).init()
 }
 const both=f=>[-1,1].forEach(f);
 // Stepped, bevelled circular profiles without empty corners.
 function round(label,mat,x,y,z,r,th,axis='z',steps=5){
   let step=2*r/steps;
   for(let j=0;j<steps;j++){
     let a=(j-(steps-1)/2)*step,l=2*Math.sqrt(r*r-a*a);
     if(axis==='x')b(label,mat,x,y+a,z,th,step,l);
     if(axis==='y')b(label,mat,x+a,y,z,step,th,l);
     if(axis==='z')b(label,mat,x,y+a,z,l,step,th);
   }
 }
 Undo.initEdit({elements:[],textures:[],outliner:true});
 if(held)bone('hold',0,8);
 const cloth='khaki';
 if(kind==='head'){
   bone('head',0,24);
   function badge(x,y,z){
     b('cap badge','brass',x,y,z,.76,.84,.23);
     b('garter','ink',x,y,z-.12,.38,.44,.1);
     b('crown','gold',x,y+.53,z,.97,.34,.19);
     b('scroll','gold',x,y-.51,z,1.31,.26,.18)
   }
   if(style('dish','turtle','para','lamp','police')){
     const wide=style('dish'), deep=style('turtle'),high=style('police');
     b('pressed bowl',m,0,31.56,0,9.08,2.83,9.16);
     for(let i=0;i<(high?6:3);i++)b('crown course',m,0,33.22+i*.46,0,8.64-i*1.32,.48,8.78-i*1.29);
     if(!style('para')) {
       let r=wide?6.12:deep?5.56:5;
       round('bound brim',t,0,30.16,0,r,.29,'y',11);
       round('brim',m,0,30.35,0,r-.14,.27,'y',11)
     }
     if(deep||style('para')){
       b('nape',m,0,29.64,4.35,9.06,1.92,.91);
       both(s=>{
         b('ear skirt',m,s*4.35,29.61,.74,.85,1.81,7.83);
         b('edge',t,s*4.37,28.76,.78,.94,.23,7.96);
         if(!deep)for(let n=-2;n<3;n++)b('scrim',n%2?'tan':'moss',s*4.62,31.44,n*1.5,.3,2.09,.46,0,18*s)
       })
     }
     b('bolt',t,0,high?35.89:34.42,0,.52,.3,.51);
     both(s=>{
       b('chin strap','brown',s*4.24,28.25,-.44,.42,4.85,.6,0,s*4);
       b('rivet','brass',s*4.55,31.13,0,.28,.41,.45);
       if(is('sa_mk1'))b('neck shade hole','ink',s*.93,30.51,5.26,.38,.19,.41)
     });
     if(high||is('fire_hat'))badge(0,31.7,-4.6);
     if(style('lamp')){b('lamp housing','steel',0,31.72,-4.98,2.42,2.22,1.28);round('reflector','cream',0,31.72,-5.71,.96,.36)}
   }else if(style('flying','phones','goggles','mask')){
     const mask=style('mask'),y=mask?28.2:30.45;
     if(!style('goggles')){
       b('crown',m,0,31.42,0,8.79,2.5,8.78);
       for(let j=-1;j<2;j++)b('padded panel',m,2.68*j,32.79,0,2.68,.47,8.18);
       b('nape',m,0,28.38,4.12,8.75,5,.81);
       both(s=>{
         b('ear flap',m,s*4.22,28.34,.42,.89,5.62,6.4);
         round('earphone',t,s*4.87,28.66,.3,1.66,1.03,'x');
         round('pad','coal',s*5.45,28.66,.3,1.14,.31,'x');
         b('strap',t,s*4.28,25.8,-.46,.53,2.69,.68)
       })
     }
     b('band',t,0,y,0,9.11,1.27,9.13);
     both(s=>{
       round('eyepiece','ink',s*2.07,y,-4.74,1.65,.88);
       round('glass','glass',s*2.07,y,-5.23,1.25,.29);
       b('reflection','sky',s*2.07-.33,y+.48,-5.42,.72,.24,.11,21);
     });
     b('bridge','steel',0,y,-4.9,1.23,.48,.54);
     if(mask){
       b('facepiece',m,0,27.77,-4.1,8.46,6.89,1.23);
       round('valve','steel',0,25.69,-5.22,1.13,1.36);
       round('canister',t,-3.01,25.45,-5.3,1.41,2.15);
       for(let i=-2;i<3;i++)b('grill','ink',-3.01+i*.34,25.45,-6.4,.14,1.55,.11)
     }
   }else{
     b('sweatband',style('beret')?'ink':t,0,31.24,0,8.69,1.54,8.76);
     if(style('turban')){
       for(let i=0;i<6;i++){
         b('wrap',m,0,31.55+.53*i,0,9.44-.21*i,.81,9.53-.17*i,(i%2?1:-1)*6);
         b('fold',i===1?t:m,0,31.65+.53*i,-4.78+.081*i,9.24-.21*i,.31,.21,(i%2?1:-1)*6)
       }
       badge(0,32.5,-4.72)
     }else if(style('slouch','lemon')){
       round('broad brim',m,0,30.7,0,6.29,.39,'y',11);
       if(style('slouch'))b('turned up side',m,5.69,32.38,0,.38,3.52,7.1,12);
       for(let i=0;i<5;i++)b('pinched crown',m,0,32.15+.58*i,0,8.31-i*(style('lemon')?1.49:.6),.67,8.47-i*.79);
       for(let i=-1;i<2;i++)b('puggaree',i?m:t,0,31.43+i*.39,0,8.84,.39,8.89);
       badge(0,31.68,-4.49)
     }else if(style('beret','flat','side','nurse','fez')){
       if(style('side')){
         both(s=>{b('fold',m,s*1.97,32.56,0,4.11,1.55,8.49,s*9);b('piping',t,s*1.15,33.24,0,2.2,.35,7.76,s*9)});
         b('turn up',m,0,31.55,-4.42,8.32,1.26,.33);badge(2.38,31.94,-4.66)
       }else if(style('fez')){
         for(let i=0;i<4;i++)b('felt',m,0,31.98+i*.85,0,8.8-i*.45,.88,8.9-i*.45);
         b('tassel',t,2.1,35,.14,4.66,.36,.53);b('fringe',t,4.38,33.41,.14,.58,3.19,.65,-6);
         badge(0,32.49,-4.47)
       }else{
         b('soft crown',m,-.47,32.31,-.02,9.86,1.59,9.02,style('beret')?-10:0);
         b('top panel',m,-.35,33.06,0,8.66,.61,8.04,style('beret')?-10:0);
         both(s=>{
           b('band edge',style('nurse')?'white':'ink',s*4.34,30.61,0,.24,.27,8.79);
           b('front seam',m,2.15*s,31.48,-4.52,.24,1.59,.28,11*s);
           if(style('beret'))for(let i=0;i<2;i++)b('vent','steel',s*(s<0?5.18:4.08),32.53,-.64+i*.85,.31,.26,.28);
           if(style('nurse'))b('wing','white',s*4.21,32.56,.18,.74,1.97,8.95,s*11)
         });
         if(style('flat')){b('top button','coal',-.35,33.49,0,.55,.35,.55);both(s=>b('panel seam','grey',s*2.31,33.36,0,.13,.12,7.91))}
         if(style('beret'))badge(2.51,31.81,-4.62);
         if(style('flat'))b('bill',m,0,30.72,-4.53,7.48,.39,3.28,0,-8);
         if(style('nurse'))b('veil','white',0,29.67,4.49,9.13,6.13,.55)
       }
     }else{
       b('crown',m,0,32.59,-.19,9.41,1.45,9.39,0,4);
       b('piping',m,0,33.22,-.21,9.49,.23,9.45,0,4);
       if(style('tally')){
         for(let i=-4;i<=4;i++)b('tally embroidery','gold',i*.44,31.26,-4.4,.27,.44,.11);
         both(s=>b('tail',t,s*1.33,29.53,4.48,.98,4.92,.39,11*s))
       }else{
         if(style('tricorn'))both(s=>b('turned brim',m,s*4.69,32.07,0,.43,2.98,9.05,14*s));
         else b('peak','ink',0,30.81,-4.89,7.92,.45,3.23,0,-9);
         b('chin strap',style('oak')?'gold':'brown',0,31.22,-4.43,8.34,.38,.21);
         both(s=>b('button','brass',s*3.88,31.29,-4.57,.46,.48,.19));
         badge(0,32.11,-4.95)
       }
     }
   }
 }
 if(kind==='chest'){
   bone('body',0,24);
   const long=style('coat','doctor','apron','dress','rain','smock','tropical','indian','jungle','service','australia','nz','general','officer','commander','wrns');
   const field=style('battle','austerity','smock','commando','engineer','artillery','marine','canada','desert','south','jungle','indian');
   const life=style('west','cork'), pilot=style('irvin','pilot','pixie'), over=style('bib','apron','harness');
   const naval=style('sailor','commander','wrns','merchant'),double=style('coat','commander','wrns','merchant','fire');
   const officer=style('general','officer','ats','raf','waaf','open','rail','police','canada');
   const dress=style('official','suitcoat','farm','dress','doctor','waaf','ats','raf','open','officer','general')||double;
   const stud=naval?'gold':style('austerity','guard','pit','dock')?'brown':'brass';
   b('back and chest',life?'blue':m,0,18.4,0,8.57,11.83,4.64);
   b('hem',m,0,long?11.54:12.65,0,8.78,long?3.42:1.26,4.83);
   b('collar',pilot?t:m,0,23.44,0,7.14,pilot?1.92:1.33,4.9);
   if(dress||style('sailor')){
     b('shirt','cream',0,21.67,-2.33,2.52,4.39,.21);
     b('tie',style('sailor')?'ink':t,0,21.12,-2.48,.65,3.69,.16);
     b('knot',style('sailor')?'ink':t,0,22.89,-2.5,.95,.79,.23);
   }
   if(style('sailor')){
     b('square collar','blue',0,21.82,2.41,7.85,4.64,.32);
     for(let i=0;i<3;i++)b('tape','white',0,19.74+.36*i,2.61,7.64,.14,.14)
   }else if(life){
     b('buoyant collar',m,0,22.94,2.54,8.17,2.66,1.61);
     both(s=>{
       b('float',m,s*2.14,19.49,-2.96,3.87,8.91,1.87);
       b('yoke',m,s*2.19,23.84,-.23,3.76,1.73,6.89);
       for(let j=0;j<3;j++)b('channel',t,s*2.14,17.22+j*1.69,-3.91,3.68,.16,.23);
     });
     for(let j=0;j<2;j++)b('tie tape','cream',0,17.46+j*3.1,-3.88,2.27,.49,.33)
   }else if(over){
     if(style('harness')){
       b('canopy pack','web',0,18.35,3.06,7.55,9.84,2.47);
       b('back flap','tan',0,20.46,4.39,7.23,4.86,.51);
       b('release','steel',0,17.25,-2.74,2.18,2,.91);
       round('dial','edge',0,17.25,-3.22,.76,.23)
     }else b('bib',t,0,16.22,-2.43,6.16,8.94,.39);
     both(s=>{
       b('brace',t,s*2.04,19.32,-2.67,.9,10.54,.47,style('harness')?s*25:s*8);
       b('shoulder loop',t,s*3.07,24.18,0,1.02,.53,5.68);
       b('rear brace',t,s*2.54,19.42,style('harness')?4.59:2.4,1,9.51,.41,5*s);
       b('slider','steel',s*(style('harness')?1.23:2.53),21.16,-2.92,1.24,.79,.21)
     })
   }else{
     if(!double)b('placket',pilot||style('suit','smock','rain')?'brown':m,0,dress?16.82:18.72,-2.39,.58,dress?5.34:9.59,.23);
     if(!style('battle','smock','canada','suit','irvin','pixie','pilot')){
       for(let i=0;i<(dress?3:5);i++)for(let x of double?[-1.46,1.46]:[0])
         b('button',stud,x,(dress?19.4:22.55)-1.72*i,double?-2.4:-2.57,.38,.38,.22)
     }
   }
   both(s=>{
     if(!life&&!over){
       b('lapel',pilot||style('sailor','dress','general')?t:m,s*(dress?1.51:1.82),dress?21.94:22.92,-2.56,1.23,dress?4.22:2.35,.35,32*s);
       if(!naval&&!double&&!style('suitcoat','official','dress','irvin','pilot','parade','farm')){
         b('patch pocket',m,s*2.43,19.36,-2.48,2.77,3.01,.43);
         if(!style('austerity','pit','guard'))b('box pleat',m,s*2.43,19.2,-2.72,.69,2.54,.14);
         b('flap',m,s*2.43,20.52,-2.81,2.86,1.02,.28);
         b('fastener',stud,s*2.43,20.39,-3,.32,.35,.18)
       }
       if(long&&!style('smock','dress','rain'))b('skirt flap',m,s*2.34,13.31,-2.51,3,.81,.33)
     }
     if(field){
       b('brace','web',s*2.72,20.27,-3.03,.9,8.17,.32,-6*s);
       b('shoulder','web',s*2.34,24.24,0,.98,.48,6.19);
       b('cross strap','web',s*.28,19.82,2.47,.99,10.22,.28,29*s);
       b('basic pouch','web',s*2.96,16.49,-3.46,2.23,4.33,1.51);
       b('lid','tan',s*2.96,18.12,-3.59,2.39,1.24,1.71);
       b('tab','web',s*2.96,17.74,-4.52,.59,1.14,.27);
       b('press stud','brass',s*2.96,17.61,-4.71,.32,.34,.16)
     }
   });
   if(!naval&&!style('official','suitcoat','dress','doctor','pit','dock','farm','rail')){
     b('waistband',field?'web':over?t:'brown',0,15.14,0,8.99,1.22,5.51);
     b('frame',stud,0,15.13,-2.86,1.83,1.18,.34);
     b('tongue',field?'tan':'brown',0,15.15,-3.06,1.15,.68,.16);
     b('bar',stud,0,15.15,-3.18,.16,.89,.13)
   }
   if(style('officer','general','police','fire')){
     b('Sam Browne','brown',.07,19.74,-3.02,.91,11.43,.71,35);
     b('keeper','brass',-.72,20.84,-3.36,1.06,.44,.22,35)
   }
   if(style('general','officer','raf','waaf','commander','wrns','parade'))for(let i=0;i<3;i++)
     b('ribbon',['red','sky','gold'][i],1.49+i*.69,21.48,-2.72,.68,.43,.26);
   both(s=>{
     bone(s<0?'right_arm':'left_arm',s*5,22);
     const x=6*s,short=style('tropical','desert','south','jungle','indian');
     b('sleeve',life?'blue':m,x,short?21.16:18.98,0,4.65,short?6.29:10.62,4.71);
     b('turnback',pilot||style('parade','dress','apron','rain')?t:life?'blue':m,x,short?18.01:13.94,0,4.79,1.08,4.85);
     b('seam',life?'slate':m,s*8.32,short?21:18.91,.13,.14,short?5.56:9.97,.36);
     if(officer||field||style('parade')){
       b('shoulder strap',style('parade')?'gold':m,x,24.38,0,3.84,.31,1.48);
       b('button',stud,s*4.59,24.59,0,.46,.19,.46);
       if(style('officer','general','ats','police'))for(let j=0;j<(style('officer')?3:2);j++)b('pip','gold',s*(5.69+j*.84),24.64,0,.49,.23,.49,0,0,45);
       if(style('general'))both(q=>b('crossed baton','brass',s*7.36,24.64+q*.02,0,.19,.26,1.63,0,0,q*40))
     }
     if(naval||style('raf','waaf','rail','parade','pilot')){
       for(let i=0;i<(style('commander')?3:style('merchant','raf','wrns','pilot')?2:1);i++)
        b('braid',style('wrns','raf','waaf')?'sky':style('sailor')?'white':'gold',x,14.88+i*.61,0,4.75,.32,4.81)
     }
     if(field||style('australia','nz','guard','ats','service','police')){
       b('shoulder title',t,s*8.31,22.81,0,.25,.82,3.45);
       for(let i=-2;i<=2;i++)b('letter','cream',s*8.49,22.81,i*.5,.12,.38,.24);
       b('formation sign',style('artillery','canada','marine')?'scarlet':style('engineer')?'blue':t,s*8.31,21.19,0,.28,1.46,1.88);
       if(style('commando','smock','marine'))both(q=>b('wing','cream',s*8.51,21.32,q*.69,.16,.28,1.32,0,15*q))
     }
     if(s>0&&style('medic','apron','guard')){
       b('armlet','white',6,19.72,0,4.86,2.94,4.91);
       if(style('guard'))for(let j=-1;j<2;j++)b('marking','ink',8.49,19.72,j*.7,.21,1.11,.36);
       else{b('upright','red',8.47,19.72,0,.21,2.22,.77);b('bar','red',8.49,19.72,0,.24,.79,2.22)}
     }
   })
 }
 if(kind==='feet'||kind==='legs')both(s=>{
   bone(s<0?'right_leg':'left_leg',s*1.9,12);
   // The player's 4.5-wide outer skin follows a pivot at +/-1.9. Each
   // garment must cross the centre plane to cover its own moving inner face.
   // Stagger the overlapping faces slightly so they never coincide at rest.
   const x=1.9*s;
   function wrap(label,mat,y,z,w,h,d){
     const pad=s*.015;
     b(label,mat,x,y,z,w+pad,h+pad,d+pad)
   }
   if(kind==='legs'){
     wrap('leg',style('shorts')?'khaki':m,7.09,0,4.60,10.84,4.60);
     wrap('seat',m,10.28,0,4.66,4.32,4.68);
     if(style('shorts','skirt')){
       wrap('panel',m,9.02,0,4.71,6.14,4.74);
       wrap('facing',t,6.07,0,4.76,.42,4.80);
       if(style('skirt'))for(let i=-1;i<=1;i++)b('pleat',m,x+i*1.28,9.04,-2.44,.85,5.99,.21)
     }
     b('outer seam',t,s*4.27,8.18,0,.19,8.26,.32);
     wrap('hem',m,2.34,0,4.65,1.4,style('flare')?5.37:4.72);
     if(style('map')||s<0&&style('wool','zip')){
       b('pocket',m,x,8.04,-2.4,3.49,3.98,.68);
       b('flap',t,x,9.46,-2.77,3.62,1.04,.25);
       b('stud','brass',x,9.36,-2.97,.41,.39,.19)
     }
   }else{
     const h=style('shoes')?2.12:style('boot')?6.4:4.9;
     wrap('upper',m,h/2,0,4.70,h,4.81);
     wrap('vamp',m,1.03,-1.98,4.72,1.87,2.59);
     wrap('toe cap',m,.97,-2.97,4.74,1.56,1.42);
     wrap('welt','coal',.31,-.56,4.79,.34,6.41);
     wrap('sole','ink',-.07,-.54,4.77,.5,6.32);
     wrap('heel','rubber',-.28,1.46,4.72,.34,1.94);
     for(let j=0;j<4;j++)b('lacing','brown',x,1.97,-2.22-j*.19,2.56,.12,.13,j%2?2:-2);
     if(!style('shoes')){
       wrap('cuff',t,h-.49,0,4.79,1.08,4.99);
       for(let j=0;j<3;j++)wrap('wrap',style('boot')?m:t,2.59+j*.61,0,4.75,.57,4.88);
       if(style('gaiter'))for(let j=0;j<2;j++)b('buckle','brass',s*4.32,3.2+j*1.09,0,.22,.63,1.31)
     }
   }
 });
 if(gun){
   const wood=is('lithgow','hp_ca','no5','bren3','inglis_bren','sten5')?'oak':'walnut';
   const long=m==='rifle',mg=m==='mg',smg=m==='smg',bren=id.includes('bren'),pan=is('lewis','vickers_k'),sten=id.startsWith('sten');
   const L=({no5:10.95,smle:13.5,lithgow:13.57,ishapore:13.68,p14:15.42,boys:16.22,bren1:14.62,bren3:12.7,lewis:14.33,vickers:13.25,vickers_k:11.95,lanchester:10.27,sten1:9.15,sten3:8.37,thompson:9.71,owen:9.84,piat:13.28})[id]||(smg?8.52:14.15);
   function bar(n,c,x0,x1,y,h,d,z=0){b(n,c,(x0+x1)/2,y,z,x1-x0,h,d)}
   function grip(x,y,mat,angle=12){
     b('grip',mat,x,y,0,1.39,2.97,1.18,angle);
     b('heel','steel',x+.28,y-1.38,0,1.51,.32,1.28,angle);
     both(s=>{
       b('cheek',mat,x,y,s*.61,1.19,2.58,.14,angle);
       for(let j=-2;j<=2;j++)b('chequer',mat==='ink'?'steel':'brown',x+j*.18,y+.06*j,s*.69,.063,1.68,.045,angle);
       b('screw','edge',x+.18,y-.86,s*.72,.25,.25,.09)
     })
   }
   function guard(x,y){
     b('bow','blueing',x,y-.96,0,1.44,.19,.36);
     both(s=>b('guard','steel',x+s*.69,y-.45,0,.17,1.14,.39,8*s));
     b('trigger','edge',x+.09,y-.29,0,.18,.73,.26,-16)
   }
   function butt(end){
     b('wrist',wood,3.49,7.85,0,4.16,1.24,1.17,14);
     bar('comb',wood,4.65,end,7.57,2.01,1.46);
     b('belly',wood,(end+5)/2,6.69,0,end-4.93,1.13,1.34,7);
     b('butt plate',is('no5')?'rubber':'brass',end,7.27,0,.35,3.38,1.53,3);
     both(s=>{b('oiler','brown',end-.79,7.76,.74*s,.34,.37,.08);b('sling eye','steel',end-1.47,6.11,.54*s,.51,.53,.29)})
   }
   function ears(x,y){
     b('block','steel',x,y,0,.72,.84,1.07);
     both(s=>b('ear','blueing',x,y+.42,s*.58,.53,.84,.19,0,10*s));
     b('blade','edge',x,y+.5,0,.23,.65,.17)
   }
   if(m==='pistol'){
     const rev=!id.startsWith('hp_'),len=is('webley6')?6.61:is('enfield2')?5.79:5.34;
     grip(1.09,6.66,rev?'ink':wood,rev?17:12);guard(-.51,7.87);
     bar('frame','steel',-2.96,1.78,8.25,.95,1.25);
     b('hammer','blueing',1.6,9.16,0,.63,.98,.57,-22);
     if(rev){
       bar('top strap','blueing',-2.44,1.33,9.98,.37,1.05);
       bar('rib','steel',-len+.025,-1.94,9.55,.38,.53);
       bar('barrel','blueing',-len,-1.83,9.08,.82,.86);
       bar('lug','steel',-len+.31,-2.23,8.57,.39,.42);
       b('hinge','blueing',-2.36,8.14,0,.85,.84,1.56);
       b('front sight','edge',-len+.42,9.88,0,.49,.49,.2);
       b('catch','edge',.77,9.35,-.63,.55,1.21,.29,-12);
       both(s=>round('hinge pin','edge',-2.36,8.15,s*.79,.27,.11));
       b('lanyard loop','steel',1.6,4.96,0,.63,.56,.44);
       bone('action',.7,9);b('shield','steel',.43,9.08,0,.74,1.66,1.78);
       bone('feed',-1.08,9);round('fluted cylinder','steel',-1.03,9.04,0,1.06,2.34,'x',9);
       both(s=>{for(let j=-1;j<=1;j++)b('recess','blueing',-1.31,9.04+j*.59,s*(1.049-.17*Math.abs(j)),1.43,.24,.11)})
     }else{
       b('spur','steel',1.79,8.61,0,.98,.37,1.12);
       b('safety','blueing',.74,8.48,-.72,.66,.34,.25,-8);
       bone('action',0,9);
       bar('slide','blueing',-4.94,1.46,9.11,1.22,1.38);
       bar('nose','steel',-5.27,-3.54,8.94,1.11,1.15);
       b('front sight','edge',-4.77,9.83,0,.32,.36,.26);
       b('notch','steel',1.12,9.84,0,.57,.37,.83);
       for(let j=0;j<8;j++)both(s=>b('serration','edge',1.27-j*.18,9.08,s*.71,.074,.92,.09,7));
       b('port','edge',-1.88,9.29,.69,1.44,.55,.11);
       bone('feed',1.42,5);b('magazine floor','blueing',1.32,5.03,0,1.49,.42,1.19,12);
       if(is('hp_uk'))b('lanyard','steel',1.96,4.74,0,.52,.57,.34)
     }
   }else if(m==='grenade'){
     if(is('mills')){
       for(let j=-2;j<=2;j++){
         const r=1.71-.15*j*j;
         round('body','olive',0,8+.81*j,0,r,.83,'y',7);
         for(let i=-1;i<=1;i++)both(s=>b('segment','drab',i*r*.65,8+.81*j,s*(r-i*i*.35),r*.61,.67,.22))
       }
     }else{
       round('bakelite','ink',0,8,0,1.6,3.79,'y',9);
       for(let j=-2;j<=2;j++)round('rib','coal',0,7.84+j*.64,0,1.68,.21,'y')
     }
     bone('feed',0,6);round('base','steel',0,6.04,0,1.29,.42,'y');
     bone('action',0,10);round('cap',is('mills')?'steel':'ink',0,10.26,0,1.13,.94,'y');
     if(is('mills')){b('lever','edge',-.81,10.74,0,2.21,.21,.73);b('lever return','edge',-1.74,8.91,0,.25,3.87,.69,8)}
     else round('hood','coal',0,11.16,0,.96,1.06,'y');
     b('stripe',is('mills')?'scarlet':'yellow',0,10.38,-1.07,1.41,.26,.19)
   }else if(is('piat')){
     round('tube','olive',-1.56,8.72,0,1.44,16.47,'x',9);
     for(let x of [-9.5,-6.7,-2.3,4.4,6.37])round('reinforcing ring','darkolive',x,8.72,0,1.51,.48,'x',7);
     bar('trough','olive',-L,-9.32,7.87,.43,2.52);
     both(s=>bar('lip','darkolive',-L+.03,-9.27,8.36,1.08,.26,s*1.15));
     b('shoulder cushion','brown',6.97,8.22,0,.91,4.58,3.05);
     b('support','steel',-7.74,6.12,0,.62,3.43,.65);b('shoe','olive',-7.74,4.52,0,1.37,.47,3.79);
     grip(1.21,6.36,'brown');guard(-.49,7.39);ears(-6.4,10.15);
     bone('action',-3,9);b('sight','steel',-.78,10.52,0,.49,1.41,.56);
     bone('feed',-10,9);round('game projectile','khaki',-11.67,9.03,0,1.04,4.43,'x',7);round('nose','tan',-13.98,9.03,0,.71,.91,'x')
   }else{
     const heavy=is('vickers','vickers_k'), top=bren||is('owen','boys'), side=sten||is('patchett','lanchester','austen');
     const steel=is('owen')?'darkolive':'steel';
     bar('barrel','blueing',-L,-2.54,8.91,mg?.82:.66,mg?.83:.65);
     bar('body',steel,-3.84,heavy?3.75:2.12,8.64,heavy?2.23:1.45,heavy?2.14:1.49);
     bar('spine','blueing',-3.66,1.91,9.32,.44,1.26);
     if(!heavy)guard(.01,8.04);
     if(long&&!is('boys')){
       butt(is('p14')?10.4:9.87);
       const short=is('smle','lithgow','ishapore'),fore=L-(short?.48:is('no5')?2.96:1.99);
       bar('fore-end',wood,-fore,2.13,8.06,1.19,1.57);
       bar('front handguard',wood,-fore+.2,-3.38,8.98,.82,1.38);
       bar('wrist socket','blueing',1.75,2.43,8.26,1.77,1.68);
       for(let x of [-fore+.41,-fore*.61])b('band','steel',x,8.51,0,.44,2.06,1.67);
       both(s=>{
         bar('finger recess','brown',-fore*.61+.46,-3.1,8.19,.25,.11,s*.79);
         b('sling stud','edge',-fore*.61,8.14,s*.87,.26,.34,.15);
       });
       b('sling loop','steel',-fore*.61,7.34,0,.37,.62,1.13);
       if(is('ishapore','long_branch','lithgow','p14'))both(s=>{
         const x=is('ishapore')?-5.74:is('p14')?-7.23:-4.32;
         b('stock reinforcement','steel',x,8.19,s*.79,.72,.61,.14);
         b('pin','brass',x,8.19,s*.89,.26,.26,.11)
       });
       if(is('p14'))both(s=>b('rear sight wing','blueing',1.55,9.94,s*.75,1.37,1.33,.29));
       if(short){b('nose cap','steel',-L+.64,8.54,0,.96,2.11,1.73);b('boss','blueing',-L+.26,8.04,0,.84,.76,.62)}
       if(is('no5'))for(let q=0;q<4;q++)b('cone','blueing',-L+.34*q,8.91,0,.35,1.36-q*.2,1.36-q*.2);
       ears(-L+(short?.69:is('no5')?1.72:.89),9.28);
       ears(short?-4.61:1.54,9.5);
       if(is('no4t')){
         bar('cheek rest',wood,5.39,9.33,8.81,.86,1.22);
         for(let x of [-2.86,.72]){b('scope bracket','steel',x,9.98,-.62,.48,2.24,.49);round('ring','blueing',x,11.05,0,.69,.4,'x')}
         bar('No 32','blueing',-4.78,2.96,11.04,.93,.95);
         for(let x of [-4.81,2.99])round('bell','steel',x,11.05,0,.84,1.51,'x');
         b('dial','steel',-.98,11.74,0,.89,.81,.9)
       }
     }else if(is('boys')){
       grip(1.28,6.81,'ink');bar('rail','steel',1.79,7.6,8.46,.84,1.02);
       b('pad','rubber',7.66,8.02,0,.96,3.69,1.94);bar('cheek',wood,3.52,7.18,9.17,.77,1.21);
       round('brake','steel',-L+.52,8.91,0,1.34,.84,'x');ears(-L+2,9.43);
       b('rest','steel',-6.52,6.88,0,.59,4.41,.73);b('cross foot','blueing',-6.52,4.67,0,1.11,.49,4.32);
       for(let i=0;i<8;i++)b('rib','steel',-4.16-i*.38,8.93,0,.15,1.19,1.22)
     }else if(mg){
       if(heavy){
         both(s=>{b('back plate','blueing',4.01,8.59,s*.84,.8,1.91,.81);b('spade grip',wood,4.52,8.62,s*.95,.66,3.86,.73)});
         bar('jacket',is('vickers')?'olive':'steel',-L+1.07,-3.57,8.93,2.13,2.17);
         for(let j=-2;j<=2;j++)both(s=>bar('flute','blueing',-L+1.47,-4.02,8.91+j*.41,.14,.12,s*1.09));
         b('trunnion','steel',-.6,7.23,0,2.28,1.05,2.75);
         if(is('vickers')){b('crank','edge',1.02,8.74,-1.13,2.54,.27,.29,-14);round('booster','blueing',-L+.63,8.91,0,.89,1.29,'x')}
       }else{
         butt(9.19);grip(1.29,6.64,wood);
         if(bren){
           bar('gas tube','steel',-L+3.18,-3.4,8.23,.65,.64);
           b('carry arm','blueing',-5.19,9.95,.31,.38,2.71,.49,18);
           b('carry handle',wood,-4.15,11.14,.31,2.98,.61,.72,4);
           if(is('inglis_bren'))b('carry pad','brown',-4.25,11.17,.31,1.78,.74,.79,4);
           if(is('bren1'))round('drum sight','blueing',.86,9.19,-.84,.93,.58);
           else b('leaf sight','blueing',.89,9.72,-.42,1.09,.73,.67)
         }else{round('Lewis shroud','steel',-8.48,8.93,0,1.09,10.61,'x',9);round('end band','blueing',-13.52,8.93,0,1.21,.65,'x')}
         b('collar','blueing',-L+3.49,8.51,0,.89,1.94,2.06);
         both(s=>{b('folded leg','steel',-L+6.49,7.71,s*.99,6.34,.41,.43,4);b('toe','blueing',-L+9.47,7.52,s*.99,.71,.54,.77)});
         ears(-L+2.81,9.65);
         for(let i=0;i<3;i++)b('muzzle','blueing',-L+i*.37,8.91,0,.38,1.25-i*.17,1.25-i*.17)
       }
     }else{
       const timber=is('lanchester','thompson','sten5','owen');
       if(timber)butt(is('sten5')?8.19:8.84);
       else{
         bar('stock socket','blueing',1.59,2.58,8.69,1.62,1.66);
         both(s=>bar('stock rail','steel',2.14,8.19,8.49,.43,.32,s*.5));
         b('butt','blueing',8.24,7.72,0,.44,2.68,1.56,6);
         if(is('sten1','austen','patchett'))b('lower strut','steel',5.19,7.41,0,6.47,.36,.41,18)
       }
       if(is('owen','thompson','austen','sten5','patchett'))grip(1.36,6.89,is('austen','patchett')?'ink':wood);
       if(is('owen','austen','sten5','sten1'))grip(-5.24,7.09,is('austen')?'ink':wood,-7);
       if(is('thompson')){
         bar('forestock',wood,-8.14,-3.82,8.45,1.22,1.61);
         for(let i=0;i<11;i++)b('fin','steel',-4.02-i*.31,8.99,0,.14,1.07,1.08)
       }else{
         let end=is('sten2','sten5','owen')?6.45:L-.34;
         bar('jacket',steel,-end,-3.58,8.86,1.41,1.36);
         if(is('sten3'))bar('pressed seam','edge',-end+.09,1.47,9.57,.18,.22);
         else for(let i=0;i<Math.floor((end-3.62)/.61);i++){
           const x=-end+.32+i*.61;
           both(s=>b('perforation','ink',x,8.91,.69*s,.32,.47,.08));
           b('top slot','ink',x,9.58,0,.36,.06,.48)
         }
         if(is('sten1','lanchester'))bar('wood guard',wood,-5.91,2.48,8.04,1.07,1.58);
         if(is('owen'))for(let i=0;i<6;i++)both(s=>b('paint',i%2?'sand':'green',-3.54+i*.92,8.72,s*.76,.57,1.19,.07,12))
       }
       ears(-L+(is('sten2','sten5','owen')?2.38:.74),9.33);
       b('backsight','blueing',1.44,9.69,0,.46,.67,.79)
     }
     bone('action',.27,8.97);
     b('handle','edge',.27,9.02,-.98,.46,.36,1.23);
     b('knob','blueing',.29,long?8.71:9.02,-1.59,.49,long?1.16:.51,.58);
     bone('feed',-1.94,8.68);
     if(pan){
       round('pan','blueing',-1.44,10.23,0,3.09,1.26,'y',11);
       round('lid','steel',-1.44,10.94,0,2.64,.29,'y',9);
       round('boss','brass',-1.44,11.28,0,.68,.51,'y');
       for(let i=0;i<8;i++)b('rib','blueing',-1.44+1.66*Math.cos(i*Math.PI/4),11.12,1.66*Math.sin(i*Math.PI/4),1.49,.13,.17,0,0,-45*i)
     }else if(is('vickers')){
       b('belt','web',-1,8.87,2.54,1.63,.33,3.34);
       for(let j=0;j<6;j++)b('link','brass',-1,8.88,1.31+.48*j,1.84,.48,.23)
     }else if(side){
       const len=is('lanchester')?5.66:4.32;
       b('side socket',is('lanchester')?'brass':'blueing',-2.52,8.72,1.07,1.61,1.34,1.67);
       b('magazine','steel',-2.52,8.71,1.76+len/2,1.24,.94,len);
       both(s=>b('ridge','edge',-2.52,8.72+s*.48,1.77+len/2,.23,.09,len-.19));
       b('base','blueing',-2.52,8.71,1.82+len,1.42,1.06,.23)
     }else{
       const height=bren?4.49:long&&!top?1.26:is('boys')?2.54:4.72,w=is('owen','thompson')?1.25:2.09;
       for(let i=0;i<6;i++){
         const x=-1.94-(bren?.049*i*i:long&&!top?.043*i:0),y=(top?9.38:8.01)+(top?1:-1)*height*(i+.5)/6;
         b('magazine','blueing',x,y,0,w,height/6,1.14);
         both(s=>b('rib',steel,x+.33,y,s*.58,.21,height/6-.018,.09))
       }
       b('floor','steel',-1.94-(bren?1.22:0),top?9.38+height:8.01-height,0,w+.06,.24,1.23)
     }
   }
 }
 if(kind==='gear'){
   if(is('bayonet07','spike')){
     const spike=is('spike');
     b('grip',spike?'steel':'walnut',0,5.3,0,1.33,4.48,1.13);
     b('pommel','blueing',0,3.27,0,1.56,.93,1.32);
     if(spike){
       round('socket','steel',0,5.31,0,1.06,4.38,'y',7);
       b('catch','edge',.92,4.22,0,.54,1.32,.89);
       b('offset','steel',-.41,7.48,0,2.58,.82,1.23);
       for(let i=0;i<7;i++)b('taper','edge',-1.11,8.13+i*.85,0,.74-i*.09,.86,.69-i*.08)
     }else{
       b('guard','steel',-.43,7.43,0,3.48,.42,1.12);
       round('ring','blueing',-2.08,7.49,0,.84,.41,'y');
       for(let j=0;j<3;j++)both(s=>round('rivet','brass',0,4.39+j*1.04,s*.57,.2,.14));
       b('blade','edge',0,11.73,0,1.36,8.49,.44);
       b('edge','silver',-.62,11.78,0,.25,8.52,.47);
       both(s=>b('fuller','steel',.18,11.62,s*.23,.49,6.52,.07));
       for(let i=0;i<5;i++)b('point','edge',i*.09,16.08+i*.3,0,1.33-.24*i,.3,.39)
     }
   }else if(is('spade')){
     b('helve','oak',0,9.42,0,1.09,10.67,1.06);
     for(let i=0;i<3;i++)b('ferrule','steel',0,14.36-i*.46,0,1.21,.36,1.22);
     b('socket','blueing',0,4.47,0,2.16,1.84,2.13);
     for(let i=0;i<6;i++){
       b('pick','steel',1.23+i*.62,4.34-i*.17,0,.64,1.19-i*.15,1.52-i*.21);
       b('blade','olive',-1.27-i*.57,4.23-i*.18,0,.6,.93-i*.09,2.06+i*.61)
     }
     b('lip','edge',-4.52,3.27,0,.41,.33,5.13)
   }else if(is('binoculars')){
     b('bridge','steel',0,7.98,0,5.43,2.23,1.17);
     round('focus','ink',0,9.44,0,.81,1.57,'y');
     both(s=>{
       let x=2.21*s;
       b('prism housing','ink',x,8,0,3.24,3.52,3.29);
       for(let j=0;j<3;j++)round('objective',j===1?'coal':'steel',x,6.11-j*.71,0,1.63+j*.17,.73,'y',7);
       round('lens','glass',x,4.32,0,1.62,.16,'y');
       round('ocular','steel',x*.86,10.34,0,1.04,1.83,'y');
       round('cup','ink',x*.86,11.23,0,1.23,.63,'y');
       b('hinge','brass',x,8.93,-1.71,.51,.51,.22)
     })
   }else if(is('flask')){
     b('felt jacket','moss',0,7.87,0,5.64,6.11,3.15);
     for(let i=0;i<3;i++)b('shoulder','moss',0,11.06+i*.31,0,5.17-i*.98,.33,3.03-i*.39);
     b('neck','blueing',0,12.19,0,1.76,1.19,1.69);
     b('cork','cork',0,12.99,0,1.63,.71,1.64);
     both(s=>{
       b('carrier','web',s*1.73,8.19,0,.78,7.17,3.43);
       b('sling','web',s*1.61,12.49,0,.59,3.91,.96,s*13);
       b('brass end','brass',s*1.73,9.39,-1.85,.65,.69,.35)
     });
     b('strap','tan',0,8.35,0,6.03,.81,3.66);
     b('closure','brass',0,8.35,-1.93,1.18,.96,.31)
   }else if(is('radio')){
     b('case','olive',0,8,0,6.25,8.17,4.34);
     b('lid','darkolive',0,10.27,-2.21,5.89,3.12,.61);
     b('scale','cream',0,10.94,-2.56,3.67,.81,.23);
     for(let j=-3;j<=3;j++)b('tick','ink',j*.49,10.87,-2.71,.13,.33,.11);
     for(let i=-1;i<=1;i++){
       round('knob','ink',i*1.77,9.33,-2.82,.63,.89);
       b('index','white',i*1.77,9.33,-3.29,.15,.71,.14,32*i)
     }
     b('arial base','steel',-2.33,12.64,0,.88,1.34,.92);
     b('aerial','edge',-2.33,16.41,0,.23,6.43,.27);
     for(let i=0;i<5;i++)b('louvre','ink',0,4.88+i*.57,-2.24,4.68,.25,.26);
     both(s=>{b('clip','brass',s*3.18,8.37,0,.44,1.27,1.25);b('strap','web',s*2.06,8,2.39,1.07,8.61,.69)})
   }else{
     const ammo=id.endsWith('ammo'),pack=is('pack'),belt=is('webbing'),med=is('medical'),dual=is('pouches','webbing');
     const mat=med?'tan':is('support_ammo')?'steel':ammo?'olive':'web',w=dual?3.31:pack?7.89:6.8,h=pack?8.96:ammo?3.78:5.65,d=pack?4.94:dual?2.98:3.7;
     if(dual)b('belt','tan',0,7.15,1.34,8.54,1.62,1.36);
     for(let x of dual?[-2.02,2.02]:[0]){
       b('body',mat,x,8,0,w,h,d);
       b('lid',ammo?'darkolive':mat,x,8+.39*h,0,w+.31,h*.29,d+.39);
       both(s=>{
         let q=x+.34*w*s;
         b('binding',ammo?'steel':'tan',q,8,0,.47,h+.61,d+.68);
         b('buckle','brass',q,8.45,-d/2-.46,.75,.69,.31);
         b('tongue','brown',q,8.43,-d/2-.64,.32,.33,.16);
         b('seam','khaki',x+s*.48*w,7.51,-d/2-.06,.12,.66*h,.19)
       });
       if(dual)b('stud','brass',x,9.54,-1.79,.43,.44,.31);
       if(ammo){
         b('label','cream',0,7.95,-2.13,3.69,1.86,.66);
         for(let j=0;j<(is('light_ammo')?1:is('rifle_ammo')?2:3);j++)b('stamp','ink',-.89+j*.84,7.96,-2.51,.45,1.09,.16)
       }
     }
     if(pack||belt)both(s=>{
       b('brace','web',s*2.41,belt?11.2:8,2.49,.98,belt?8.64:9.72,1.09,9*s);
       b('adjuster','brass',s*2.28,belt?12:9,3.01,1.28,.83,.39,9*s);
       b('strap end','khaki',s*2.34,belt?12:9,3.28,.73,.44,.17,9*s)
     });
     if(pack){b('valise','khaki',0,6.66,-2.73,4.89,3.81,1.57);b('flap','web',0,8.11,-3.45,5.09,1.31,.61);b('tab','brass',0,7.73,-3.82,.52,.62,.23)}
     if(med){b('patch','white',0,8,-2.08,3.48,3.47,.51);b('mark','red',0,8,-2.36,.87,2.78,.17);b('mark','red',0,8,-2.38,2.73,.86,.19)}
   }
 }
 ctx.putImageData(pixels,0,0);
 const texture=new Texture({name:name+'.png',width:320,height:320,uv_width:160,uv_height:160}).fromDataURL(sheet.toDataURL()).add(false);
 for(const cube of Cube.all)cube.applyTexture(texture,true);
 Undo.finishEdit('British equipment '+name);Canvas.updateAll();
 await new Promise(done=>setTimeout(done,95));
 if(held){
   let animations={};
   function clip(key,seconds,tracks){
     const a=new Animation({name:'animation.'+name+'.'+key,length:seconds,loop:key==='idle'?'loop':'once'}).add(false);
     for(const [target,channel,keys] of tracks){
       const animator=a.getBoneAnimator(bones[target]);
       for(const [time,x,y,z] of keys)animator.addKeyframe({channel,time,data_points:[{x,y,z}],interpolation:'linear'})
     }
     animations[a.name]=a.compileBedrockAnimation()
   }
   clip('idle',3,[['hold','position',[[0,0,0,0],[1.5,0,.08,0],[3,0,0,0]]]]);
   if(gun){
     const side=is('lanchester','austen','patchett')||id.startsWith('sten'),up=m==='mg'||is('boys','owen','piat');
     clip('fire',.25,[['hold','rotation',[[0,0,0,0],[.05,0,0,m==='mg'?3:5],[.25,0,0,0]]],['action','position',[[0,0,0,0],[.09,-.38,0,0],[.2,0,0,0]]]]);
     clip('reload',2,[['hold','rotation',[[0,0,0,0],[.44,13,0,-19],[1.5,16,0,-21],[2,0,0,0]]],['feed','position',[[0,0,0,0],[.4,0,0,0],[.85,0,side?0:up?2.1:-2.12,side?2.6:0],[1.32,0,0,0]]],['action','position',[[1.3,0,0,0],[1.5,-.7,0,0],[1.75,0,0,0]]]])
   }
   put(assets+'animations/item/'+name+'.animation.json',{format_version:'1.8.0',animations})
 }
 const geo=Codecs.bedrock.compile({}),editable=Codecs.project.compile({});
 if(!JSON.parse(editable).textures[0].source||texture.width!==320||!Cube.all.length)throw Error('Invalid project '+name);
 put(root+'art/blockbench/british/'+name+'.bbmodel',editable);
 put(assets+'geo/'+(held?'item/':'armor/')+name+'.geo.json',geo);
 const pv=Preview.selected,box=new THREE.Box3(),scene=new THREE.Scene();
 pv.render();scene.add(new THREE.AmbientLight(0xffffff,1.16));
 const light=new THREE.DirectionalLight(0xffffff,1.2);light.position.set(-15,35,-32);scene.add(light);
 for(const c of Cube.all){
   box.expandByObject(c.mesh);
   let mesh=c.mesh.clone();mesh.matrixAutoUpdate=false;mesh.matrix.copy(c.mesh.matrixWorld);scene.add(mesh)
 }
 const dim=box.getSize(new THREE.Vector3()),mid=box.getCenter(new THREE.Vector3());
 function capture(key,size,angle){
   const r=Math.max(dim.x,dim.y,dim.z)*(gun?.57:.74),aspect=pv.canvas.width/pv.canvas.height;
   const cam=new THREE.OrthographicCamera(-r*aspect,r*aspect,r,-r,.1,500);
   cam.position.copy(mid).add(new THREE.Vector3(...angle));cam.lookAt(mid);
   pv.renderer.render(scene,cam);
   const img=document.createElement('canvas');img.width=img.height=size;
   const s=pv.canvas.height;
   img.getContext('2d').drawImage(pv.canvas,(pv.canvas.width-s)/2,0,s,s,0,0,size,size);
   put(root+'build/gb-review/'+name+'.'+key,img.toDataURL())
 }
 capture('preview',288,gun?[-13,15,-67]:[-29,21,-64]);
 if(!held)capture('icon',64,[-20,16,-67]);
 report.push([name,Cube.all.length,Animation.all.length,v+row]);
 project.saved=true;await project.close(true)
}
return report
})()
