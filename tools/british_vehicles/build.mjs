// Builds the British vehicle fleet in a running Blockbench through the Blockbench MCP server.
// Input: build/gb_vehicles/models/<id>.json|png written by vehicles/specs_gb/make.py. Optional arguments are IDs;
// without arguments every model whose .bbmodel is older than its geometry is rebuilt.
import {Client} from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js"
import {StdioClientTransport} from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js"
import fs from 'node:fs'
import path from 'node:path'

const SRC='build/gb_vehicles/models/',ART='art/blockbench/vehicles/',RAW='build/gb_vehicles/raw/'
fs.mkdirSync(RAW,{recursive:true})
const stamp=f=>fs.existsSync(f)?fs.statSync(f).mtimeMs:0
let ids=process.argv.slice(2).filter(a=>!a.startsWith('--'))
if(!ids.length)ids=fs.readdirSync(SRC).filter(f=>f.endsWith('.json')).map(f=>f.slice(0,-5)).filter(i=>stamp(RAW+i+'.obj')<stamp(SRC+i+'.json'))
let client
async function connect(){
    client=new Client({name:'hna-british-vehicles',version:'0.13.0'})
    await client.connect(new StdioClientTransport({command:'node',args:[process.env.BBMCP_SERVER||'C:/tools/blockbench-mcp/dist/index.js'],stderr:'inherit'}))
}
await connect()
async function call(name,args={}){
    const r=await client.callTool({name,arguments:args},undefined,{timeout:180000})
    if(r.isError)throw Error(name+': '+r.content[0].text.slice(0,1500))
    return r.content[0].text
}
const dest=f=>path.resolve(f).replaceAll('\\','/')

// Runs inside Blockbench. Metres, +z forward, +x vehicle left -> Blockbench units facing -z.
const code=`
const M=params.model
if(Project.name!==M.id||Outliner.elements.length)throw Error('Select the new empty project '+M.id)
Project.texture_width=Project.texture_height=512
const tex=new Texture({name:M.id+'.png',width:512,height:512}).fromDataURL(params.png).add(false)
const v=p=>[-16*p[0],16*p[1],-16*p[2]]
const groups={}
for(const g of M.groups)groups[g.name]=new Group({name:g.name,origin:v(g.origin)}).init()
// source corner index = x*4+y*2+z; [cube face, source face, corner of TL, TR, BR, BL as seen from outside]
const Q=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
const MAP=[['east',0,2,3,1,0],['west',1,7,6,4,5],['down',2,4,0,1,5],['up',3,7,3,2,6],['south',4,6,2,0,4],['north',5,3,7,5,1]]
let n=0
for(const e of M.elements){
  const name=e.n+'_'+(++n)
  if(e.c){
    const a=v(e.c[0]),b=v(e.c[1])
    const o=new Cube({name,from:[b[0],a[1],b[2]],to:[a[0],b[1],a[2]],origin:[(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2],autouv:0,box_uv:false}).addTo(groups[e.g]).init()
    for(const [dir,s,tl,tr,br] of MAP){
      const at=c=>{const k=Q[s].indexOf(c)*2;return [e.uv[s][k],e.uv[s][k+1]]}
      const L=at(tl),T=at(tr),R=at(br),f=o.faces[dir]
      if(Math.abs(L[1]-T[1])<1e-6){f.uv=[L[0],L[1],R[0],R[1]];f.rotation=0}
      else{f.uv=[L[0],R[1],R[0],L[1]];f.rotation=90}
      f.texture=tex.uuid
    }
  }else{
    const o=new Mesh({name,origin:[0,0,0],vertices:{}}).addTo(groups[e.g]).init()
    const keys=o.addVertices(...e.v.map(v))
    const faces=e.f.map((f,i)=>{const u=e.uv[i],q=new MeshFace(o,{vertices:f.map(j=>keys[j]),texture:tex.uuid});f.forEach((j,k)=>q.uv[keys[j]]=[u[2*k],u[2*k+1]]);return q})
    o.addFaces(...faces)
  }
}
Canvas.updateAll()
return {elements:Outliner.elements.length,groups:Object.keys(groups).length}
`
let failed=0
const t0=Date.now()
try{
    const tries={}
    for(let i=0;i<ids.length;i++){
        const id=ids[i]
        try{
            const model=JSON.parse(fs.readFileSync(SRC+id+'.json','utf8'))
            const png='data:image/png;base64,'+fs.readFileSync(SRC+id+'.png').toString('base64')
            await call('new_project',{name:id,format:'free',texture_width:512,texture_height:512})
            const out=await call('execute_script',{code,params:{model,png}})
            const m=out.match(/"elements":\s*(\d+)/)
            if(!m||+m[1]!==model.elements.length)throw Error('element count '+out.slice(0,300))
            if(process.argv.includes('--check'))fs.writeFileSync(RAW+id+'.check.txt',await call('check_model'))
            await call('save_project',{path:dest(ART+id+'.bbmodel')})
            await call('export_model',{codec:'obj',path:dest(RAW+id+'.obj')})
            if(!(await call('get_status')).includes('"'+id+'"'))throw Error('Active project changed')
            if(!process.argv.includes('--keep'))await call('close_project')
            console.log(id,model.elements.length,((Date.now()-t0)/1000).toFixed(1)+'s')
        }catch(e){
            // the stdio server can drop out on a long run: reconnect and repeat the model once
            if(/Connection closed|not connected/i.test(e.message)&&!tries[id]){
                tries[id]=1;console.log('reconnecting at',id);await connect()
                const st=await call('get_status');if(st.includes('"'+id+'"'))await call('close_project')
                i--;continue
            }
            failed++;console.log('FAILED',id,e.message.slice(0,600));break}
    }
}finally{await client.close()}
console.log(ids.length,'requested,',failed,'failed')
process.exit(failed?1:0)
