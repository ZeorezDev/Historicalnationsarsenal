"""Rigs, repaints, animates and exports one weapon through the real Blockbench MCP.

Usage: python -I tools/bb_weapon.py <id> [<id> ...]      (ids from art/blockbench/specs/weapons.py)

For each weapon: load the starting .bbmodel -> convert to Bedrock entity -> group cubes into animation bones ->
box UV -> new texture -> detail_cubes paint -> fire/reload animations -> save .bbmodel, export geometry,
animations, texture and a held-item model that keeps the source's display transforms.
"""
import importlib.util, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from bb_build import mcp, images, ROOT, ASSETS

spec_path = ROOT / "art/blockbench/specs/weapons.py"
_s = importlib.util.spec_from_file_location("weapons", spec_path); W = importlib.util.module_from_spec(_s); _s.loader.exec_module(W)

# Recoil axis: muzzles point along +X in these models, so pitch is rotation about Z.
PITCH = 1.0

RIG_JS = r"""
Formats.bedrock.convertTo();
Undo.initEdit({outliner: true, elements: Cube.all});
var all = Cube.all.slice();
function centre(cs){ var a=[0,0,0]; cs.forEach(function(c){ for(var i=0;i<3;i++) a[i]+=(c.from[i]+c.to[i])/2; }); return a.map(function(v){return Math.round(v/Math.max(cs.length,1)*4)/4;}); }
var root = new Group({name: params.id.replace(/^de_/, ''), origin: centre(all)}).init();
var made = {};
Object.keys(params.bones).forEach(function(n){
  var re = new RegExp(params.bones[n]);
  var cs = all.filter(function(c){ return re.test(c.name); });
  var g = new Group({name: n, origin: centre(cs)}).addTo(root).init();
  cs.forEach(function(c){ c.addTo(g); });
  made[n] = cs.length;
});
all.forEach(function(c){ if (!(c.parent instanceof Group)) c.addTo(root); });
Group.all.filter(function(g){ return g !== root && !made.hasOwnProperty(g.name); }).forEach(function(g){ g.children.slice().forEach(function(c){ c.addTo(root); }); g.remove(); });
Project.name = params.id; Project.geometry_name = params.id;
Canvas.updateAll(); Undo.finishEdit('rig weapon');
var b = Cube.all.reduce(function(m,c){ for(var i=0;i<3;i++){ m[0][i]=Math.min(m[0][i],c.from[i]); m[1][i]=Math.max(m[1][i],c.to[i]); } return m; }, [[1e9,1e9,1e9],[-1e9,-1e9,-1e9]]);
return JSON.stringify({bones: made, root: root.name, cubes: Cube.all.length, min: b[0], max: b[1]});
"""

def kf(bone, ch, t, v, interp="linear"):
    return {"bone": bone, "channel": ch, "time": round(t, 3), "value": v, "interpolation": interp}

def fire_anim(root, kick, rise):
    return [kf(root, "position", 0, [0, 0, 0]), kf(root, "position", 0.04, [-kick, 0.1, 0]),
            kf(root, "position", 0.25, [0, 0, 0], "catmullrom"),
            kf(root, "rotation", 0, [0, 0, 0]), kf(root, "rotation", 0.04, [0, 0, PITCH * rise]),
            kf(root, "rotation", 0.25, [0, 0, 0], "catmullrom"),
            kf("trigger", "rotation", 0, [0, 0, 0]), kf("trigger", "rotation", 0.03, [0, 0, -20]), kf("trigger", "rotation", 0.18, [0, 0, 0])]

def tilt(root, length, roll=20, pitch=12, drop=1.0):
    ts = [0, 0.2, 0.5, 0.8, 1.0]
    rs = [[0, 0, 0], [roll, 0, PITCH * pitch], [roll * 1.1, 0, PITCH * pitch * 1.1], [roll * 0.8, 0, PITCH * pitch * 0.7], [0, 0, 0]]
    ps = [[0, 0, 0], [0, -drop, 0], [0, -drop * 1.2, 0], [0, -drop * 0.8, 0], [0, 0, 0]]
    return [kf(root, "rotation", t * length, r, "catmullrom") for t, r in zip(ts, rs)] + \
           [kf(root, "position", t * length, p, "catmullrom") for t, p in zip(ts, ps)]

def reload_anim(kind, root, length):
    k = tilt(root, length)
    L = length
    if kind == "bolt":
        k += [kf("bolt", "rotation", 0, [0, 0, 0]), kf("bolt", "rotation", .12 * L, [70, 0, 0]), kf("bolt", "rotation", .8 * L, [70, 0, 0]),
              kf("bolt", "rotation", .92 * L, [0, 0, 0]),
              kf("bolt", "position", 0, [0, 0, 0]), kf("bolt", "position", .12 * L, [0, 0, 0]), kf("bolt", "position", .25 * L, [-2.4, 0, 0]),
              kf("bolt", "position", .68 * L, [-2.4, 0, 0]), kf("bolt", "position", .8 * L, [0, 0, 0])]
    elif kind == "magazine":
        k += [kf("magazine", "position", 0, [0, 0, 0]), kf("magazine", "position", .15 * L, [0, -1, 0]),
              kf("magazine", "position", .3 * L, [0, -7, 0], "catmullrom"), kf("magazine", "position", .55 * L, [0, -7, 0]),
              kf("magazine", "position", .75 * L, [0, -1, 0], "catmullrom"), kf("magazine", "position", .85 * L, [0, 0, 0])]
    elif kind == "toggle":
        k += [kf("toggle", "rotation", 0, [0, 0, 0]), kf("toggle", "rotation", .7 * L, [0, 0, 0]),
              kf("toggle", "rotation", .78 * L, [0, 0, PITCH * 45]), kf("toggle", "rotation", .9 * L, [0, 0, 0])]
    elif kind == "slide":
        k += [kf("slide", "position", 0, [0, 0, 0]), kf("slide", "position", .7 * L, [0, 0, 0]),
              kf("slide", "position", .78 * L, [-1.5, 0, 0]), kf("slide", "position", .9 * L, [0, 0, 0])]
    elif kind == "cover":
        k += [kf("cover", "rotation", 0, [0, 0, 0]), kf("cover", "rotation", .15 * L, [0, 0, PITCH * -60], "catmullrom"),
              kf("cover", "rotation", .75 * L, [0, 0, PITCH * -60]), kf("cover", "rotation", .88 * L, [0, 0, 0], "catmullrom")]
    return k

KICK = {"bolt": (0.9, 6), "magazine": (0.5, 3), "toggle": (0.6, 10), "slide": (0.6, 10), "cover": (0.4, 2), None: (1.5, 4)}

def run(wid):
    w = W.WEAPONS[wid]
    src = ROOT / f"art/blockbench/ww2_sources/{w['source']}.bbmodel"
    display = json.loads(src.read_text(encoding="utf-8")).get("display", {})
    for side in ("firstperson_righthand", "firstperson_lefthand"):  # same first-person placement as the Kar98k
        v = display.get(side)
        if v and v.get("translation") == [-2, 1.8, -0.9]:
            v.update(rotation=[0, 80, -6], translation=[1, 2, 1], scale=[round(x * 0.9, 3) for x in v["scale"]])
    mcp("close_project", {})
    mcp("load_project", {"path": str(src).replace("\\", "/")})
    out = mcp("execute_script", {"code": RIG_JS, "params": {"id": wid, "bones": w["bones"]}})
    info = json.loads(out[out.index("{"):out.rindex("}") + 1])
    print(wid, "rig:", info)
    root = info["root"]
    mcp("fix_z_fighting", {})
    mcp("pack_uv", {"mode": "box", "padding": 0})
    out = mcp("execute_script", {"code": "Texture.all.slice().forEach(function(t){t.remove();}); return [Project.texture_width, Project.texture_height]"})
    tw, th = json.loads(out[out.index("["):out.index("]") + 1])
    mcp("create_texture", {"name": wid, "width": tw, "height": th, "fill": "#3a3e42"})
    mcp("screenshot_views", {"views": ["front", "three_quarter"]})
    paint = {"finish": "pixel", "ao": 0.5, "bevel": 0.8, "vary": 0.03, "seed": 1939, "materials": w["paint"]}
    (ROOT / f"art/blockbench/weapons/{wid}.paint.json").write_text(json.dumps(paint, indent=1), encoding="utf-8")
    mcp("detail_cubes", paint)
    kick, rise = KICK[w["reload"]]
    mcp("create_animation", {"name": f"animation.{wid}.fire", "length": 0.25, "loop": "once"})
    mcp("add_keyframes", {"animation": f"animation.{wid}.fire", "keyframes": fire_anim(root, kick, rise) if "trigger" in w["bones"] else fire_anim(root, kick, rise)[:6]})
    if w["reload"]:
        mcp("create_animation", {"name": f"animation.{wid}.reload", "length": 2.0, "loop": "once"})
        mcp("add_keyframes", {"animation": f"animation.{wid}.reload", "keyframes": reload_anim(w["reload"], root, 2.0)})
    bb = ROOT / f"art/blockbench/weapons/{wid}.bbmodel"
    geo = ASSETS / f"geo/item/{wid}.geo.json"
    anim = ASSETS / f"animations/item/{wid}.animation.json"
    for p in (bb, geo, anim): p.parent.mkdir(parents=True, exist_ok=True)
    mcp("save_project", {"path": str(bb).replace("\\", "/")})
    mcp("export_project", {"path": str(geo).replace("\\", "/")})
    out = mcp("execute_script", {"code": "return JSON.stringify(Animator.buildFile())"})
    data = json.loads(json.loads(out[out.index('"'):out.rindex('"') + 1])) if out.lstrip().startswith('"') else json.loads(out[out.index("{"):out.rindex("}") + 1])
    anim.write_text(json.dumps(data, indent=1), encoding="utf-8")
    tex = images(mcp("get_texture", {"texture": wid}))
    if not tex:
        tex = [str(sorted((ROOT / "build/bbmcp").glob("get_texture-*.png"), key=lambda p: p.stat().st_mtime)[-1])]
    dst = ASSETS / f"textures/item/model/{wid}.png"; dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(pathlib.Path(tex[-1]).read_bytes())
    model = {"parent": "builtin/entity", "gui_light": "side", "display": display}
    (ASSETS / f"models/item/{wid}.json").write_text(json.dumps(model, indent=1), encoding="utf-8")
    shots = images(mcp("screenshot_views", {"views": ["front", "three_quarter"]}))
    print("exported", wid, *shots, sep="\n  ")

if __name__ == "__main__":
    for wid in sys.argv[1:]:
        run(wid)
