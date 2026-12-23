// Builds all 54 original Soviet aircraft in a running Blockbench 5.2.4 session via Blockbench MCP.
// Run from the repository root: node tools/soviet_aviation/build_models.mjs [optional_ids...]
import { Client } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js";
import { StdioClientTransport } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const python = process.env.PYTHON || "python";
const fleet = JSON.parse(execFileSync(python, ["tools/soviet_aviation/roster.py"], { encoding: "utf8" }));
const code = fs.readFileSync("tools/soviet_aviation/model.js", "utf8");
const server = process.env.BBMCP_SERVER || "C:/tools/blockbench-mcp/dist/index.js";

let client;
async function connect() {
  try { await client?.close(); } catch {}
  client = new Client({ name: "hna-soviet-aviation", version: "0.12.0" });
  await client.connect(new StdioClientTransport({ command: "node", args: [server] }));
}
await connect();

async function call(name, args = {}) {
  const result = await client.callTool({ name, arguments: args }, undefined, { timeout: 120000 });
  if (result.isError) throw Error(result.content?.[0]?.text || `${name} failed`);
  return result;
}
const firstText = res => res.content?.find(c => c.type === "text")?.text || "";
const extractJson = s => {
  const txt = s.split("\nPROGRESS:")[0].split("\nNEXT:")[0].trim();
  return txt;
};
const dest = file => path.resolve(file).replaceAll("\\", "/");

fs.mkdirSync("build/su_aviation/reviews", { recursive: true });
const filter = process.argv.slice(2);
const captureViews = process.env.CAPTURE_VIEWS === "1";

const t0 = Date.now();
async function buildOne(spec, i, name) {
  await call("new_project", { name, format: "free", texture_width: 512, texture_height: 512 });
  const builtRaw = extractJson(firstText(await call("execute_script", { code, params: { spec, index: i } })));
  fs.writeFileSync(`build/su_aviation/${name}.meta.json`, builtRaw);

  await call("fix_z_fighting", {});
  const check = firstText(await call("check_model", {}));
  fs.writeFileSync(`build/su_aviation/${name}.check.txt`, check);

  if (captureViews) {
    const views = await call("screenshot_views", {
      views: ["front_right", "right", "top", "bottom"],
      inspect: false,
      width: 960,
      height: 640
    });
    let shotIdx = 0;
    for (const item of views.content || []) {
      if (item.type === "image" && item.data) {
        fs.writeFileSync(`build/su_aviation/reviews/${name}_${shotIdx++}.png`, Buffer.from(item.data, "base64"));
      }
    }
  }

  await call("save_project", { path: dest(`art/blockbench/vehicles/${name}.bbmodel`) });
  await call("export_model", { codec: "obj", path: dest(`build/su_aviation/${name}.raw.obj`) });

  const status = JSON.parse(extractJson(firstText(await call("get_status", {}))));
  if (status.project?.name !== name) throw Error("Active project mismatch: " + status.project?.name);
  console.log(((Date.now()-t0)/1000).toFixed(1)+`s [${i + 1}/${fleet.length}] Built ${name}:`, builtRaw.slice(0, 140));
  await call("close_project", {});
}

try {
  // Ensure clean start
  try { await call("close_project", {}); } catch {}

  for (let i = 0; i < fleet.length; i++) {
    const spec = fleet[i];
    const name = spec.id;
    if (filter.length > 0 && !filter.includes(name)) continue;

    // The stdio server occasionally exits mid-run: drop stale output, reconnect and rebuild that aircraft.
    for (const ext of ["raw.obj", "meta.json", "check.txt"]) fs.rmSync(`build/su_aviation/${name}.${ext}`, { force: true });
    for (let attempt = 1; ; attempt++) {
      try {
        await buildOne(spec, i, name);
        break;
      } catch (e) {
        if (attempt === 4 || !/Connection closed|Not connected/.test(String(e.message))) throw e;
        console.log(`reconnecting for ${name} (attempt ${attempt})`);
        await connect();
        try { await call("close_project", {}); } catch {}
      }
    }
  }
} finally {
  await client.close();
}
