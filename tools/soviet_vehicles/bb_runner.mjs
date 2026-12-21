// Persistent Blockbench MCP builder & auditor for Soviet ground vehicles (sosadly/blockbench-mcp).
// Usage: node tools/soviet_vehicles/bb_runner.mjs vehicles/specs_su/<id>.json [more.json ...]
import { Client } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js";
import { StdioClientTransport } from "file:///C:/tools/blockbench-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js";
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(".");
const U = 16.0;
const turn = (v) => [-v[0], v[1], -v[2]];
const turnRot = (r) => [-r[0], r[1], -r[2]];
const units = (v) => v.map((x) => Math.round(x * U * 10000) / 10000);

function toCube(c) {
  const a = turn(c.from), b = turn(c.to);
  const d = {
    name: c.name,
    from: units([Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.min(a[2], b[2])]),
    to: units([Math.max(a[0], b[0]), Math.max(a[1], b[1]), Math.max(a[2], b[2])]),
    parent: c.parent,
  };
  if (c.rotation) {
    d.rotation = turnRot(c.rotation);
    const orig = c.origin || [(c.from[0] + c.to[0]) / 2, (c.from[1] + c.to[1]) / 2, (c.from[2] + c.to[2]) / 2];
    d.origin = units(turn(orig));
  }
  return d;
}

function mergeExport(bbPath, rawPath, objPath, id) {
  const bb = JSON.parse(fs.readFileSync(bbPath, "utf8"));
  const names = {};
  for (const e of bb.elements || []) names[e.uuid] = e.name;
  const gnames = {};
  for (const g of bb.groups || []) if (g && typeof g === "object") gnames[g.uuid] = g.name;
  const gname = (n) => n.name || gnames[n.uuid] || "body";
  const owner = {};
  function walk(node, top) {
    for (const ch of node.children || []) {
      if (typeof ch === "string") owner[names[ch] || ch] = top;
      else walk(ch, top || gname(ch));
    }
  }
  for (const top of bb.outliner || []) {
    if (typeof top === "string") owner[names[top] || top] = "body";
    else walk(top, gname(top));
  }
  const v = [], vt = [], vn = [], objs = {};
  let cur = null;
  for (const line of fs.readFileSync(rawPath, "utf8").split(/\r?\n/)) {
    if (line.startsWith("o ")) {
      const rawName = line.slice(2).trim();
      cur = owner[rawName] || "body";
      if (!objs[cur]) objs[cur] = [];
    } else if (line.startsWith("v ")) {
      const [x, y, z] = line.trim().split(/\s+/).slice(1, 4).map(Number);
      v.push(`v ${(-x).toFixed(6)} ${y.toFixed(6)} ${(-z).toFixed(6)}`);
    } else if (line.startsWith("vt ")) {
      vt.push(line);
    } else if (line.startsWith("vn ")) {
      const [x, y, z] = line.trim().split(/\s+/).slice(1, 4).map(Number);
      vn.push(`vn ${(-x).toFixed(6)} ${y.toFixed(6)} ${(-z).toFixed(6)}`);
    } else if (line.startsWith("f ") && cur) {
      objs[cur].push(line);
    }
  }
  const lines = [`# ${id} - Historical Nations Arsenal v0.12.0, built in Blockbench through Blockbench MCP`, ""];
  lines.push(...v, ...vt, ...vn);
  const nonEmpty = [];
  for (const [name, faces] of Object.entries(objs)) {
    if (faces.length === 0) continue;
    nonEmpty.push(name);
    lines.push(`o ${name}`, ...faces);
  }
  fs.mkdirSync(path.dirname(objPath), { recursive: true });
  fs.writeFileSync(objPath, lines.join("\n") + "\n", "utf8");
  return { objects: nonEmpty, elements: (bb.elements || []).length };
}

const server = process.env.BBMCP_SERVER || "C:/tools/blockbench-mcp/dist/index.js";
const transport = new StdioClientTransport({ command: "node", args: [server], stderr: "ignore" });
const client = new Client({ name: "hna-su-vehicles", version: "0.12.0" });
await client.connect(transport);

async function call(name, args = {}, saveImagesDir = null, prefix = name) {
  const r = await client.callTool({ name, arguments: args }, undefined, { timeout: 600000 });
  let text = "";
  const imgs = [];
  let idx = 0;
  for (const part of r.content || []) {
    if (part.type === "text") text += part.text + "\n";
    else if (part.type === "image" && saveImagesDir) {
      fs.mkdirSync(saveImagesDir, { recursive: true });
      const p = path.join(saveImagesDir, `${prefix}_${idx++}.png`);
      fs.writeFileSync(p, Buffer.from(part.data, "base64"));
      imgs.push(p);
    }
  }
  if (r.isError) throw new Error(`${name} failed:\n${text.slice(0, 2000)}`);
  return { text: text.trim(), imgs };
}

try {
  const files = process.argv.slice(2);
  if (!files.length) throw new Error("Pass one or more spec JSON files");
  const report = [];
  for (const f of files) {
    const spec = JSON.parse(fs.readFileSync(f, "utf8"));
    const pack = spec.pack || "hna_su";
    const kind = spec.type || "vehicles";
    const id = spec.id;
    const reviewDir = path.join(ROOT, "build", "su_vehicle_reviews", id);
    fs.mkdirSync(reviewDir, { recursive: true });
    const bbPath = path.join(ROOT, "art", "blockbench", "vehicles", `${id}.bbmodel`);
    const rawPath = path.join(ROOT, "build", "vehicles", `${id}.raw.obj`);
    const objPath = path.join(ROOT, "vehicles", pack, "assets", pack, "objmodels", kind, `${id}.obj`);
    const pngPath = path.join(ROOT, "vehicles", pack, "assets", pack, "textures", kind, `${id}.png`);
    fs.mkdirSync(path.dirname(bbPath), { recursive: true });
    fs.mkdirSync(path.dirname(rawPath), { recursive: true });
    fs.mkdirSync(path.dirname(pngPath), { recursive: true });

    try { await call("close_project", {}); } catch (_) {}
    await call("new_project", { format: "free", name: id, texture_width: 64, texture_height: 64 });

    if (spec.script) {
      // Custom script mode (tracked crawlers with mesh sprockets/idlers/wheels & tangent track loops)
      const scriptCode = fs.readFileSync(path.resolve(ROOT, spec.script.file), "utf8");
      await call("execute_script", { code: scriptCode, params: spec.script.params });
    } else {
      const groups = spec.groups.map((g) => {
        const d = { name: g.name, origin: units(turn(g.origin)) };
        if (g.parent) d.parent = g.parent;
        if (g.rotation) d.rotation = turnRot(g.rotation);
        return d;
      });
      await call("add_groups", { groups });
      for (const batch of spec.passes || []) {
        if (batch.length) {
          await call("add_cubes", { cubes: batch.map(toCube) });
          await call("screenshot_views", { views: ["three_quarter"] });
        }
      }
      let cylCount = 0;
      for (const cy of spec.cylinders || []) {
        if (cylCount > 0 && cylCount % 2 === 0) {
          await call("screenshot_views", { views: ["three_quarter"] });
        }
        cylCount++;
        const a = {
          name: cy.name,
          axis: cy.axis,
          sides: cy.sides || 14,
          parent: cy.parent || "body",
          center: units(turn(cy.center)),
          radius: Math.round(cy.radius * U * 10000) / 10000,
          length: Math.round(cy.length * U * 10000) / 10000,
        };
        if (cy.phase !== undefined) a.phase = cy.phase;
        if (cy.inner_radius) a.inner_radius = Math.round(cy.inner_radius * U * 10000) / 10000;
        await call("add_cylinder", a);
      }
      await call("screenshot_views", { views: ["three_quarter"] });
      await call("fix_z_fighting", {});
      await call("fix_z_fighting", {});
      await call("pack_uv", { mode: spec.uv || "auto", padding: 0 });
      const szRes = await call("execute_script", { code: "return [Project.texture_width, Project.texture_height]" });
      const m = szRes.text.match(/\[\s*(\d+)\s*,\s*(\d+)\s*\]/);
      const [tw, th] = m ? [Number(m[1]), Number(m[2])] : [256, 256];
      const fill = Object.values(spec.materials || { base: "#4d563c" })[0];
      await call("create_texture", { name: id, width: tw, height: th, fill });
      await call("detail_cubes", spec.paint);
      if (spec.marks && spec.marks.length) {
        await call("paint_faces", { faces: spec.marks });
      }
    }

    const chk = await call("check_model", {});
    fs.writeFileSync(path.join(reviewDir, "check_model.txt"), chk.text, "utf8");
    await call("save_project", { path: bbPath.replace(/\\/g, "/") });
    await call("export_model", { path: rawPath.replace(/\\/g, "/"), codec: "obj" });

    // Extract embedded texture PNG
    const texRes = await call("get_texture", { texture: spec.script ? `${id}.png` : id }, reviewDir, "tex");
    if (texRes.imgs.length) {
      fs.copyFileSync(texRes.imgs[texRes.imgs.length - 1], pngPath);
    } else {
      const bbData = JSON.parse(fs.readFileSync(bbPath, "utf8"));
      const src = bbData.textures?.[0]?.source || "";
      if (src.startsWith("data:image/png;base64,")) {
        fs.writeFileSync(pngPath, Buffer.from(src.slice("data:image/png;base64,".length), "base64"));
      }
    }

    // Multi-angle exterior, underside, and interior cabin inspection screenshots
    await call("screenshot_views", { views: ["front", "right", "back", "three_quarter"] }, reviewDir, "views");
    if (kind === "vehicles") {
      await call("set_camera_angle", { angle: "perspective", position: [34, -20, -38], target: [0, 14, 0] });
      await call("screenshot", {}, reviewDir, "underside");
      const cam = spec.cabin_cam || [[0.0, 1.45, -0.15], [0.0, 1.25, 0.85]];
      await call("set_camera_angle", {
        angle: "perspective",
        position: units(turn(cam[0])),
        target: units(turn(cam[1])),
      });
      await call("screenshot", {}, reviewDir, "cabin");
    }

    const merged = mergeExport(bbPath, rawPath, objPath, id);
    const zfMatch = chk.text.match(/"coplanar_overlap":\s*\d+/);
    console.log(
      `[OK] ${id}: ${merged.elements} elements, objects=[${merged.objects.join(",")}]` +
        (zfMatch ? ` WARN: ${zfMatch[0]}` : " (0 coplanar overlaps)")
    );
    report.push({ id, elements: merged.elements, objects: merged.objects });
  }
  fs.writeFileSync(path.join(ROOT, "build", "su_vehicle_reviews", "last_batch.json"), JSON.stringify(report, null, 2));
} finally {
  await client.close();
}
