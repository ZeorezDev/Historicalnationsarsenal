// Builds original armour in a running Blockbench via the same MCP server as tools/bbmcp.mjs.
// Run from the repository root with PYTHON set to the Python executable. Optional arguments are IDs.
import {Client} from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js"
import {StdioClientTransport} from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js"
import {execFileSync} from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'

const fleet=JSON.parse(execFileSync(process.env.PYTHON||'python',['tools/soviet_armor/roster.py'],{encoding:'utf8'}))
const src=fs.readFileSync('tools/tank_blockbench.js','utf8')
const shared=src.slice(src.indexOf('const tex=new Texture'),src.indexOf('const bolts='))
if(!shared.includes('function drum('))throw Error('Missing shared mesh helpers')
const code=fs.readFileSync('tools/soviet_armor/model.js','utf8').replace('// @primitives',()=>shared)
const server=process.env.BBMCP_SERVER||'C:/tools/blockbench-mcp/dist/index.js'
const client=new Client({name:'hna-soviet-armour',version:'0.12.0'})
await client.connect(new StdioClientTransport({command:'node',args:[server]}))
async function call(name,args={}){
    const result=await client.callTool({name,arguments:args},undefined,{timeout:120000})
    if(result.isError)throw Error(result.content[0].text)
    return result.content[0].text
}
const dest=file=>path.resolve(file).replaceAll('\\','/')
fs.mkdirSync('build/su_armor',{recursive:true})
try{
    for(const spec of fleet){
        const name=spec.id
        if(process.argv.length>2 && !process.argv.slice(2).includes(name))continue
        await call('new_project',{name,format:'free',texture_width:256,texture_height:256})
        console.log(await call('execute_script',{code,params:{spec}}))
        const check=await call('check_model')
        fs.writeFileSync('build/su_armor/'+name+'.check.txt',check)
        await call('save_project',{path:dest('art/blockbench/vehicles/'+name+'.bbmodel')})
        await call('export_model',{codec:'obj',path:dest('build/su_armor/'+name+'.raw.obj')})
        const status=await call('get_status')          // newer servers append hints after the JSON
        if(!status.includes(`"name": "${name}"`))throw Error('Active project changed')
        await call('close_project')
    }
} finally {await client.close()}
