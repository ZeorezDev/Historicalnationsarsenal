"""Turns the raw Blockbench OBJ exports into MTS models: merge by bone, smooth curved surfaces, copy the texture.

Every export is compared corner by corner (position and UV) with the source geometry before it is written.
Usage: python -I tools/british_vehicles/export.py [ids...]
"""
import base64, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SRC, RAW, ART = ROOT / "build/gb_vehicles/models", ROOT / "build/gb_vehicles/raw", ROOT / "art/blockbench/vehicles"
OUT = ROOT / "vehicles/hna_gb/assets/hna_gb"
CUBE = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
SMOOTH = np.cos(np.radians(42))


def read(p):
    V, T, objs, cur = [], [], {}, None
    for l in p.read_text(encoding="utf-8").splitlines():
        if l.startswith("v "):
            x, y, z = map(float, l.split()[1:4]); V.append((-x, y, -z))
        elif l.startswith("vt "):
            T.append(tuple(map(float, l.split()[1:3])))
        elif l.startswith("o "):
            cur = objs.setdefault(l[2:].strip(), [])
        elif l.startswith("f "):
            cur.append([tuple(int(q) - 1 for q in w.split("/")[:2]) for w in l.split()[1:]])
    return np.array(V), np.array(T), objs


def key(P, U):
    """Order-free key of a face: its (position, uv) corners. Tolerances: 0.5 mm and a quarter pixel are far above float noise."""
    return sorted((*np.round(p, 3) + 0., *np.round(u, 1) + 0.) for p, u in zip(P, U))


def verify(d, V, T, objs):
    names = [f"{e['n']}_{i + 1}" for i, e in enumerate(d["elements"])]
    if set(names) != set(objs):
        raise SystemExit(f"{d['id']}: exported objects differ from the source")
    for nm, e in zip(names, d["elements"]):
        if "c" in e:
            a, b = e["c"]
            Q = np.array([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); F = CUBE
        else:
            Q, F = np.array(e["v"]), e["f"]
        if len(F) != len(objs[nm]):
            raise SystemExit(f"{d['id']} {nm}: {len(objs[nm])} faces exported, {len(F)} in the source")
        src = []
        for f, u in zip(F, e["uv"]):
            src.append((Q[list(f)], np.array(u).reshape(-1, 2)))
        got = [(V[[q[0] for q in f]], T[[q[1] for q in f]] * (512, -512) + (0, 512)) for f in objs[nm]]
        cs = np.array([np.r_[p.mean(0), u.mean(0) / 512] for p, u in src]); cg = np.array([np.r_[p.mean(0), u.mean(0) / 512] for p, u in got])
        for i, c in enumerate(cs):
            for j in np.argsort(((cg - c) ** 2).sum(1))[:4]:
                p, u = src[i]; q, w = got[j]
                if len(p) == len(q) and all(min(np.abs(q - a).max(1) + np.abs(w - b).max(1) / 400) < .0016 for a, b in zip(p, u)):
                    o = [int(np.argmin(np.abs(q - a).max(1) + np.abs(w - b).max(1) / 400)) for a, b in zip(p, u)]
                    # a face must keep its winding; Blockbench may only untangle quads that cross themselves
                    if len(set(o)) < len(o) or not all((o[k] - o[k + 1]) % len(o) == 1 for k in range(len(o) - 1)):
                        break
            else:
                raise SystemExit(f"{d['id']} {nm}: face {i} does not match the export")


def smooth(P, F):
    """Per-corner normals averaged over neighbouring faces that meet at less than 42 degrees."""
    N = np.zeros((len(F), 3)); A = np.zeros(len(F))
    for i, f in enumerate(F):
        q = P[f]
        n = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1))
        l = np.linalg.norm(n); A[i] = l; N[i] = n / l if l > 1e-14 else (0, 1, 0)
    at = {}
    for i, f in enumerate(F):
        for v in f:
            at.setdefault(v, []).append(i)
    out = []
    for i, f in enumerate(F):
        r = []
        for v in f:
            near = np.array(at[v]); near = near[N[near] @ N[i] > SMOOTH]
            n = (N[near] * A[near, None]).sum(0); l = np.linalg.norm(n)
            r.append(n / l if l > 1e-14 else N[i])
        out.append(r)
    return out


def export(id_):
    d = json.loads((SRC / f"{id_}.json").read_text(encoding="utf-8"))
    kind = "parts" if d["kind"] == "parts" else "vehicles"
    V, T, objs = read(RAW / f"{id_}.obj")
    verify(d, V, T, objs)
    L, nv, nt, nn = [f"# {id_} - Historical Nations Arsenal, built in Blockbench through Blockbench MCP"], {}, {}, {}
    body, tris = {}, 0
    for i, e in enumerate(d["elements"]):
        faces = objs[f"{e['n']}_{i + 1}"]
        ids, F = {}, []
        for f in faces:
            F.append([ids.setdefault(tuple(np.round(V[a], 5)), len(ids)) for a, _ in f])
        P = np.array(list(ids))
        keep = [k for k, f in enumerate(F) if len(set(f)) == len(f)]
        M = smooth(P, F)
        for k in range(len(F)):
            w, seen = [], set()
            for (a, b), n, q in zip(faces[k], M[k], F[k]):
                if q in seen:                                     # collapsed corner of a pole: emit a triangle
                    continue
                seen.add(q)
                w.append("/".join(str(D.setdefault(s, len(D) + 1)) for D, s in ((nv, "v %.5f %.5f %.5f" % tuple(P[q])), (nt, "vt %.5f %.5f" % tuple(T[b])), (nn, "vn %.3f %.3f %.3f" % tuple(n)))))
            if len(w) > 2:
                body.setdefault(e["g"], []).append("f " + " ".join(w)); tris += len(w) - 2
    L += [*nv, *nt, *nn]
    for g in (g["name"] for g in d["groups"]):
        L += [f"o {g}", *body[g]]
    o = OUT / f"objmodels/{kind}/{id_}.obj"; t = OUT / f"textures/{kind}/{id_}.png"
    for q in (o, t):
        q.parent.mkdir(parents=True, exist_ok=True)
    o.write_text("\n".join(L).replace("-0.00000", "0.00000") + "\n", encoding="utf-8", newline="\n")
    bb = json.loads((ART / f"{id_}.bbmodel").read_text(encoding="utf-8"))
    t.write_bytes(base64.b64decode(bb["textures"][0]["source"].split(",")[1]))
    return id_, len(d["elements"]), len(body), tris


if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(p.stem for p in RAW.glob("*.obj"))
    t0 = time.time()
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(export, ids))
    if len(ids) < 8:
        print(*rows, sep="\n")
    print(len(rows), "models verified and exported,", sum(r[3] for r in rows), "triangles,", round(time.time() - t0, 1), "s")
