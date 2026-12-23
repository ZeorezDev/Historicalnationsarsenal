// Review captures of saved projects: node tools/soviet_aviation/shots.mjs view,view id...
import { Client } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js";
import { StdioClientTransport } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js";
import fs from "node:fs"; import path from "node:path";
const [vs, ...ids] = process.argv.slice(2); const views = vs.split(',');
const c = new Client({ name: "hna-shots", version: "1" });
await c.connect(new StdioClientTransport({ command: "node", args: ["C:/tools/blockbench-mcp/dist/index.js"] }));
const call = async (name, args = {}) => { const r = await c.callTool({ name, arguments: args }, undefined, { timeout: 120000 }); if (r.isError) throw Error(r.content?.[0]?.text); return r; };
fs.mkdirSync('build/su_aviation/reviews', { recursive: true });
for (const id of ids) {
  await call('load_project', { path: path.resolve(`art/blockbench/vehicles/${id}.bbmodel`).replaceAll('\\', '/') });
  const r = await call('screenshot_views', { views, inspect: false, width: 1400, height: 940 });
  let k = 0; for (const x of r.content) if (x.type === 'image') fs.writeFileSync(`build/su_aviation/reviews/${id}_${views[k++]}.png`, Buffer.from(x.data, 'base64'));
  await call('close_project');
}
await c.close();
