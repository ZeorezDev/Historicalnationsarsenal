// Builds the Soviet fleet in a running Blockbench 5.2.4 through the Blockbench MCP server.
// python -I tools/naval_build.py soviet && node tools/soviet_naval/build_models.mjs [ids...]     (VIEWS=1 also saves review captures)
import { Client } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js";
import { StdioClientTransport } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js";
import fs from "node:fs";
import path from "node:path";

const all = JSON.parse(fs.readFileSync("src/main/resources/hna/naval/hulls.json", "utf8")).hulls.map(h => h.id).filter(i => i.startsWith("su_"));
const ids = process.argv.slice(2).length ? process.argv.slice(2) : all;
const out = "build/su_naval"; fs.mkdirSync(out + "/reviews", { recursive: true });
const dest = f => path.resolve(f).replaceAll("\\", "/");
let client;
async function connect() {
  try { await client?.close(); } catch {}
  client = new Client({ name: "hna-soviet-naval", version: "0.12.0" });
  await client.connect(new StdioClientTransport({ command: "node", args: ["C:/tools/blockbench-mcp/dist/index.js"] }));
}
async function call(name, args = {}) {
  const r = await client.callTool({ name, arguments: args }, undefined, { timeout: 180000 });
  if (r.isError) throw Error(name + ": " + (r.content?.[0]?.text || "failed"));
  return r;
}
const text = r => r.content?.find(c => c.type === "text")?.text || "";
const t0 = Date.now();
async function one(id) {
  const args = JSON.parse(fs.readFileSync(`build/naval/${id}.args.json`, "utf8"));
  const built = text(await call("execute_script", args));
  await call("fix_z_fighting", {});
  fs.writeFileSync(`${out}/${id}.check.txt`, text(await call("check_model", {})));
  if (process.env.VIEWS) {
    const views = ["front_right", "right", "top", "bottom"];
    const shots = (await call("screenshot_views", { views, inspect: false, width: 1280, height: 800 })).content.filter(c => c.type === "image");
    shots.forEach((s, k) => fs.writeFileSync(`${out}/reviews/${id}_${views[k] || k}.png`, Buffer.from(s.data, "base64")));
  }
  await call("save_project", { path: dest(`art/blockbench/naval/${id}.bbmodel`) });
  await call("export_model", { codec: "obj", path: dest(`build/naval/${id}.raw.obj`) });
  const st = text(await call("get_status", {}));
  if (!st.includes(id)) throw Error("active project mismatch for " + id + ": " + st.slice(0, 200));
  console.log(`${((Date.now() - t0) / 1000).toFixed(0)}s ${id} ${built.replace(/\s+/g, " ").slice(0, 110)}`);
  await call("close_project", {});
}
await connect();
try {
  for (const id of ids) for (let attempt = 1; ; attempt++) {
    try { await one(id); break; } catch (e) {
      if (attempt === 4 || !/Connection closed|Not connected/.test(String(e.message))) { console.log("FAILED", id, e.message); process.exitCode = 1; break; }
      await connect(); try { await call("close_project", {}); } catch {}
    }
  }
} finally { await client.close(); }
