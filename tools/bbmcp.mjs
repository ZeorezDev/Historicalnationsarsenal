// Minimal command-line client for the real Blockbench MCP server (sosadly/blockbench-mcp).
// Usage: node tools/bbmcp.mjs <tool> [json-args | @file.json]   |   node tools/bbmcp.mjs --list [filter]
//        node tools/bbmcp.mjs --schema <tool>
// Image results are written to build/bbmcp/<tool>-<n>.png and their paths printed.
import { Client } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js";
import { StdioClientTransport } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js";
import fs from "node:fs";
import path from "node:path";

const [, , tool, rawArgs] = process.argv;
const server = process.env.BBMCP_SERVER || "C:/tools/blockbench-mcp/dist/index.js";
const t = new StdioClientTransport({ command: "node", args: [server], stderr: "ignore" });
const c = new Client({ name: "hna-bbmcp-cli", version: "1" });
await c.connect(t);
try {
  if (tool === "--list" || tool === "--schema") {
    const { tools } = await c.listTools();
    for (const x of tools) {
      if (tool === "--list" && (!rawArgs || x.name.includes(rawArgs))) console.log(`${x.name}: ${(x.description || "").split("\n")[0].slice(0, 160)}`);
      if (tool === "--schema" && x.name === rawArgs) console.log(x.description + "\n" + JSON.stringify(x.inputSchema, null, 1));
    }
  } else {
    let args = {};
    if (rawArgs) args = JSON.parse(rawArgs.startsWith("@") ? fs.readFileSync(rawArgs.slice(1), "utf8") : rawArgs);
    const r = await c.callTool({ name: tool, arguments: args }, undefined, { timeout: 600000 });
    const outDir = path.resolve("build/bbmcp");
    fs.mkdirSync(outDir, { recursive: true });
    let n = 0;
    for (const part of r.content || []) {
      if (part.type === "text") console.log(part.text);
      else if (part.type === "image") {
        const f = path.join(outDir, `${tool}-${Date.now()}-${n++}.png`);
        fs.writeFileSync(f, Buffer.from(part.data, "base64"));
        console.log(`[image] ${f}`);
      } else console.log(JSON.stringify(part).slice(0, 2000));
    }
    if (r.isError) process.exitCode = 1;
  }
} finally { await c.close(); }
