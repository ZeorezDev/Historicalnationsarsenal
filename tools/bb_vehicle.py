"""Builds one MTS vehicle model (body, wheel or other part) through the real Blockbench MCP.

Usage:
  python -I tools/bb_vehicle.py vehicles/specs/<id>.json build    # plan, geometry passes, review screenshots
  python -I tools/bb_vehicle.py vehicles/specs/<id>.json finish   # UV, texture, paint, save .bbmodel, export OBJ+PNG
  python -I tools/bb_vehicle.py vehicles/specs/<id>.json all

Spec (JSON). All positions are in METRES at real 1:1 scale (1 block = 1 m); the script converts to
Blockbench units (16 per metre). MTS axes are used directly: +Z = front of the vehicle, +Y = up,
+X = the vehicle's LEFT side, origin on the ground midway between the axles.
  id, pack ("hna_de"), type ("vehicles" | "parts"), subject, kind ("mechanism"),
  materials: {name: "#hex"}  (palette, 4-7 colours), motifs: [..],
  groups: [{name, origin:[m,m,m]}]     one OBJ object per group; MTS animated/light objects start with $ or &
  passes: [[{name, from, to, parent, rotation?, origin?}, ...], ...]   at most 60 cubes per pass
  paint: detail_cubes arguments (rules matched on cube names)
  marks: optional paint_faces "faces" list (crisp markings, numbers, glass edges)
Every step goes through tools/bbmcp.mjs (Blockbench MCP); geometry is never written by hand.
"""
import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NODE = ["node", str(ROOT / "tools/bbmcp.mjs")]
U = 16.0


def mcp(tool, args):
    tmp = ROOT / "build/bb_vehicle_args.json"
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_text(json.dumps(args), encoding="utf-8")
    r = subprocess.run(NODE + [tool, "@" + str(tmp)], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0 or out.lstrip().startswith("Error"):
        raise SystemExit(f"{tool} failed:\n{out[:2500]}")
    return out


def images(out):
    return [l.split("] ", 1)[1].strip() for l in out.splitlines() if l.startswith("[image]")]


def units(v):
    return [round(x * U, 4) for x in v]


def turn(v):
    """MTS axes (front +Z, left +X) -> Blockbench's convention (faces -Z, own right +X): 180 deg about Y."""
    return [-v[0], v[1], -v[2]]


def turn_rot(r):
    return [-r[0], r[1], -r[2]]


def cube(c):
    a, b = turn(c["from"]), turn(c["to"])
    d = {"name": c["name"], "from": units([min(x, y) for x, y in zip(a, b)]),
         "to": units([max(x, y) for x, y in zip(a, b)]), "parent": c["parent"]}
    if "rotation" in c:
        d["rotation"] = turn_rot(c["rotation"])
        d["origin"] = units(turn(c.get("origin", [(x + y) / 2 for x, y in zip(c["from"], c["to"])])))
    return d


def part_of(name):
    return re.sub(r"_(l|r|fl|fr|rl|rr|front|rear|left|right|\d+)$", "", name)


def paths(spec):
    i, pack, kind = spec["id"], spec.get("pack", "hna_de"), spec.get("type", "vehicles")
    a = ROOT / "vehicles" / pack / "assets" / pack
    return {
        "bb": ROOT / f"art/blockbench/vehicles/{i}.bbmodel",
        "obj": a / f"objmodels/{kind}/{i}.obj",
        "png": a / f"textures/{kind}/{i}.png",
        "paint": ROOT / f"art/blockbench/vehicles/{i}.paint.json",
    }


def build(spec):
    mcp("close_project", {})
    mcp("new_project", {"format": "free", "name": spec["id"], "texture_width": 64, "texture_height": 64})
    cubes = [c for p in spec["passes"] for c in p] + spec.get("cylinders", [])
    parts, layers = [], spec.get("layers", {})
    for c in cubes:
        p = part_of(c["name"])
        if p not in parts:
            parts.append(p)
    out = mcp("plan_model", {"subject": spec["subject"], "kind": spec.get("kind", "mechanism"),
                             "detail": spec.get("detail", "standard"),
                             "parts": [{"name": p, "layer": layers.get(p, "shell")} for p in parts],
                             "materials": spec["materials"], "motifs": spec.get("motifs", [])})
    print("plan:", " ".join(out.split())[:600])
    groups = []
    for g in spec["groups"]:
        d = {k: g[k] for k in ("name", "parent") if k in g}
        d["origin"] = units(turn(g["origin"]))
        if "rotation" in g:
            d["rotation"] = turn_rot(g["rotation"])
        groups.append(d)
    mcp("add_groups", {"groups": groups})
    shots = []
    for n, batch in enumerate(spec["passes"]):
        out = mcp("add_cubes", {"cubes": [cube(c) for c in batch]})
        prog = [l for l in out.splitlines() if l.startswith(("PROGRESS", "NEXT")) or "MISMATCH" in l]
        print(f"pass {n + 1} ({len(batch)} cubes):", " | ".join(prog)[:400])
        shots += images(mcp("screenshot_views", {"views": ["three_quarter", "right"]}))
    for k, cy in enumerate(spec.get("cylinders", [])):
        if k % 3 == 0:
            mcp("screenshot_views", {"views": ["three_quarter"]})
        a = {k: cy[k] for k in ("name", "axis", "sides", "parent", "phase") if k in cy}
        a.update(center=units(turn(cy["center"])), radius=cy["radius"] * U, length=cy["length"] * U)
        if "inner_radius" in cy:
            a["inner_radius"] = cy["inner_radius"] * U
        mcp("add_cylinder", a)
    print(f"cylinders: {len(spec.get('cylinders', []))}")
    shots += images(mcp("screenshot_views", {"views": spec.get("views", ["front", "right", "back", "three_quarter"])}))
    out = mcp("check_model", {})
    print("check:", " ".join(out.split())[:700])
    print("review:", *shots, sep="\n  ")


def export_obj(spec, p):
    """Export through Blockbench's OBJ codec, then merge cubes into one object per top-level group."""
    raw = ROOT / f"build/vehicles/{spec['id']}.raw.obj"
    raw.parent.mkdir(parents=True, exist_ok=True)
    mcp("export_model", {"path": str(raw).replace("\\", "/"), "codec": "obj"})
    return merge_export(p, raw, spec)


def merge_export(p, raw, spec):
    bb = json.loads(p["bb"].read_text(encoding="utf-8"))
    names = {e["uuid"]: e["name"] for e in bb["elements"]}
    gnames = {g["uuid"]: g["name"] for g in bb.get("groups", []) if isinstance(g, dict)}

    def gname(n):
        return n.get("name") or gnames.get(n.get("uuid"), "body")
    owner = {}

    def walk(node, top):
        for ch in node.get("children", []):
            if isinstance(ch, str):
                owner[names.get(ch, ch)] = top
            else:
                walk(ch, top or gname(ch))

    for top in bb["outliner"]:
        if isinstance(top, str):
            owner[names.get(top, top)] = "body"
        else:
            walk(top, gname(top))
    v, vt, vn, objs, cur = [], [], [], {}, None
    for line in raw.read_text(encoding="utf-8").splitlines():
        if line.startswith("o "):
            cur = owner.get(line[2:].strip(), "body")
            objs.setdefault(cur, [])
        elif line.startswith("v "):  # turn back to MTS axes
            x, y, z = map(float, line.split()[1:4])
            v.append(f"v {-x:.6f} {y:.6f} {-z:.6f}")
        elif line.startswith("vt "):
            vt.append(line)
        elif line.startswith("vn "):
            x, y, z = map(float, line.split()[1:4])
            vn.append(f"vn {-x:.6f} {y:.6f} {-z:.6f}")
        elif line.startswith("f ") and cur:
            objs[cur].append(line)
    lines = [f"# {spec['id']} - Historical Nations Arsenal, built in Blockbench through Blockbench MCP", ""]
    lines += v + vt + vn
    for name, faces in objs.items():
        lines += [f"o {name}"] + faces
    p["obj"].parent.mkdir(parents=True, exist_ok=True)
    p["obj"].write_text("\n".join(lines) + "\n", encoding="utf-8")
    return list(objs)


def finish(spec):
    p = paths(spec)
    out = mcp("fix_z_fighting", {})
    print("z-fighting:", " ".join(out.split())[:200])
    mcp("pack_uv", {"mode": spec.get("uv", "auto"), "padding": 0})
    out = mcp("execute_script", {"code": "return [Project.texture_width, Project.texture_height]"})
    tw, th = json.loads(out[out.index("["):out.index("]") + 1])
    mcp("create_texture", {"name": spec["id"], "width": tw, "height": th, "fill": list(spec["materials"].values())[0]})
    p["paint"].parent.mkdir(parents=True, exist_ok=True)
    p["paint"].write_text(json.dumps({"paint": spec["paint"], "marks": spec.get("marks", [])}, indent=1), encoding="utf-8")
    out = mcp("detail_cubes", spec["paint"])
    um = re.search(r'"unmatched_cubes"[^\]]*\]', out)
    print("paint:", um.group(0)[:300] if um else "all cubes matched", f"texture {tw}x{th}")
    if spec.get("marks"):
        mcp("paint_faces", {"faces": spec["marks"]})
    mcp("save_project", {"path": str(p["bb"]).replace("\\", "/")})
    objects = export_obj(spec, p)
    tex = images(mcp("get_texture", {"texture": spec["id"]}))
    if not tex:
        got = sorted((ROOT / "build/bbmcp").glob("get_texture-*.png"), key=os.path.getmtime)
        tex = [str(got[-1])]
    p["png"].parent.mkdir(parents=True, exist_ok=True)
    p["png"].write_bytes(pathlib.Path(tex[-1]).read_bytes())
    shots = images(mcp("screenshot_views", {"views": ["three_quarter", "right", "back"]}))
    print("objects:", objects)
    print("saved", p["bb"].name, "->", p["obj"].relative_to(ROOT), "+", p["png"].relative_to(ROOT))
    print("review:", *shots, sep="\n  ")


if __name__ == "__main__":
    spec = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    mode = sys.argv[2] if len(sys.argv) > 2 else "all"
    if mode in ("build", "all"):
        build(spec)
    if mode in ("finish", "all"):
        finish(spec)
