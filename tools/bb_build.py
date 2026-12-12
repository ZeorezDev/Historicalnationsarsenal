"""Builds one clothing model through the real Blockbench MCP from a spec file.

Usage:
  python -I tools/bb_build.py art/blockbench/specs/<id>.json build      # geometry pass + review screenshots
  python -I tools/bb_build.py art/blockbench/specs/<id>.json finish     # thicken, box UV, paint, save, export
  python -I tools/bb_build.py art/blockbench/specs/<id>.json all        # both, stopping for nothing

Spec (JSON):
  id, subject, texture: [w, h], fill: "#rrggbb",
  bones: [{name, origin}]         Blockbench coordinates: model faces -Z, its right side is +X
  cubes: [{name, from, to, parent, inflate?, rotation?, origin?, mirror?}]   at most 60 per pass
  passes: optional list of cube lists for further passes (each reviewed separately in 'build')
  thicken: regex of detail cubes to give a whole-unit depth
  paint: detail_cubes arguments with literal colours (also written to art/blockbench/clothing/<id>.paint.json)

Every step is a call to the Blockbench MCP server through tools/bbmcp.mjs; nothing writes model files directly.
"""
import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src/main/resources/assets/historical_nations_arsenal"
NODE = ["node", str(ROOT / "tools/bbmcp.mjs")]


def mcp(tool, args):
    tmp = ROOT / "build/bb_build_args.json"
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_text(json.dumps(args), encoding="utf-8")
    r = subprocess.run(NODE + [tool, "@" + str(tmp)], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0 or out.lstrip().startswith("Error"):
        raise SystemExit(f"{tool} failed:\n{out[:1500]}")
    return out


def images(out):
    return [l.split("] ", 1)[1].strip() for l in out.splitlines() if l.startswith("[image]")]


def plan_parts(cubes):
    names = []
    for c in cubes:
        base = re.sub(r"_(right|left|front|back|\d+)$", "", c["name"])
        if base not in names:
            names.append(base)
    return names


def build(spec):
    i = spec["id"]
    mcp("close_project", {})
    w, h = spec["texture"]
    mcp("new_project", {"format": "bedrock", "name": i, "geometry_name": i, "texture_width": w, "texture_height": h})
    all_cubes = spec["cubes"] + [c for p in spec.get("passes", []) for c in p]
    parts = plan_parts(all_cubes)
    mcp("plan_model", {"subject": spec["subject"], "kind": "prop", "detail": "simple",
                       "parts": [{"name": p, "layer": "shell"} for p in parts],
                       "materials": {"main": spec["fill"]}})
    mcp("add_groups", {"groups": spec["bones"]})
    shots = []
    for n, batch in enumerate([spec["cubes"]] + spec.get("passes", [])):
        out = mcp("add_cubes", {"cubes": batch})
        prog = [l for l in out.splitlines() if l.startswith("PROGRESS") or "MISMATCH" in l]
        print(f"pass {n + 1}:", " | ".join(prog))
        shots += images(mcp("screenshot_views", {"views": spec.get("views", ["front", "right", "three_quarter"])}))
    print("review:", *shots, sep="\n  ")


def finish(spec):
    i = spec["id"]
    if spec.get("thicken"):
        code = (ROOT / "tools/thicken_details.js").read_text(encoding="utf-8")
        mcp("execute_script", {"code": code, "params": {"pattern": spec["thicken"]}})
    out = mcp("fix_z_fighting", {})
    print("z-fighting:", " ".join(out.split())[:160])
    mcp("pack_uv", {"mode": "box", "padding": 0})
    mcp("screenshot", {"view": "front"})
    w, h = spec["texture"]
    out = mcp("execute_script", {"code": "return [Project.texture_width, Project.texture_height]"})
    tw, th = json.loads(out[out.index("["):out.index("]") + 1])
    if (tw, th) != (w, h):
        print(f"note: box UV needs {tw}x{th} (spec said {w}x{h})")
    mcp("create_texture", {"name": i, "width": tw, "height": th, "fill": spec["fill"]})
    kind = spec.get("kind", "clothing")
    paint_path = ROOT / f"art/blockbench/{kind}/{i}.paint.json"
    paint_path.parent.mkdir(parents=True, exist_ok=True)
    paint_path.write_text(json.dumps(spec["paint"], indent=1), encoding="utf-8")
    out = mcp("detail_cubes", spec["paint"])
    print([l.strip() for l in out.splitlines() if '"pixels"' in l])
    bb = ROOT / f"art/blockbench/{kind}/{i}.bbmodel"
    geo = ASSETS / (f"geo/armor/{i}.geo.json" if kind == "clothing" else f"geo/item/{i}.geo.json")
    geo.parent.mkdir(parents=True, exist_ok=True)
    mcp("save_project", {"path": str(bb).replace("\\", "/")})
    mcp("export_project", {"path": str(geo).replace("\\", "/")})
    tex = images(mcp("get_texture", {"texture": i}))
    if not tex:
        out = sorted((ROOT / "build/bbmcp").glob("get_texture-*.png"), key=os.path.getmtime)
        tex = [str(out[-1])]
    dst = ASSETS / (f"textures/models/armor/{i}.png" if kind == "clothing" else f"textures/item/model/{i}.png")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(pathlib.Path(tex[-1]).read_bytes())
    if spec.get("display"):
        model = {"parent": "builtin/entity", "gui_light": "side", "display": spec["display"]}
        (ASSETS / f"models/item/{i}.json").write_text(json.dumps(model, indent=1), encoding="utf-8")
    shots = images(mcp("screenshot_views", {"views": ["front", "three_quarter"]}))
    print("exported", i, "\nreview:", *shots, sep="\n  ")


if __name__ == "__main__":
    spec = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    mode = sys.argv[2] if len(sys.argv) > 2 else "all"
    if mode in ("build", "all"):
        build(spec)
    if mode in ("finish", "all"):
        finish(spec)
