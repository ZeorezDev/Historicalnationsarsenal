"""Software renderer and geometry audits for the British vehicle models.

python -I tools/british_vehicles/render.py sheet out.png id [id...]     contact sheet (front, side, rear, top, underneath, inside)
python -I tools/british_vehicles/render.py audit id [id...]             floating parts, coincident faces, holes in closed cabs
"""
import io, json, math, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

ROOT = pathlib.Path(__file__).resolve().parents[2]
M = ROOT / "build/gb_vehicles/models"
CUBE = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def load(id_):
    d = json.loads((M / f"{id_}.json").read_text(encoding="utf-8"))
    tex = np.asarray(Image.open(M / f"{id_}.png").convert("RGB")).astype(float)
    T, UV, G, E = [], [], [], []
    for ei, e in enumerate(d["elements"]):
        if "c" in e:
            a, b = e["c"]
            V = np.array([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])
            F = CUBE
        else:
            V, F = np.array(e["v"]), e["f"]
        c = V.mean(0)
        for f, u in zip(F, e["uv"]):
            p = V[list(f)]
            q = np.array(u).reshape(-1, 2)
            for k in range(1, len(f) - 1):
                T.append(p[[0, k, k + 1]]); UV.append(q[[0, k, k + 1]]); G.append(e["g"]); E.append(ei)
    return d, tex, np.array(T), np.array(UV), np.array(G), np.array(E)


def normals(T, ang=42):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    fn = n / np.maximum(ln, 1e-12)
    key = np.round(T.reshape(-1, 3), 3)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    order = np.argsort(inv)
    out = np.zeros((len(T) * 3, 3))
    c = math.cos(math.radians(ang))
    st = np.r_[0, np.nonzero(np.diff(inv[order]))[0] + 1, len(order)]
    for a, b in zip(st[:-1], st[1:]):
        ix = order[a:b]
        f = ix // 3
        dots = fn[f] @ fn[f].T
        out[ix] = (dots > c).astype(float) @ n[f]
    out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-12
    return fn, out.reshape(-1, 3, 3)


def raster(tri2, z, attrs, W, H, zb=None):
    """tri2 (n,3,2) pixels, z (n,3) nearer = smaller, returns index buffer, bary buffer, depth. Works on whole batches of pixels."""
    zb = np.full((H, W), np.inf) if zb is None else zb
    ib = np.full(H * W, -1, int)
    bb = np.zeros((H * W, 3))
    zf = zb.reshape(-1)
    x0 = np.maximum(0, np.floor(tri2[..., 0].min(1))).astype(int)
    y0 = np.maximum(0, np.floor(tri2[..., 1].min(1))).astype(int)
    x1 = np.minimum(W - 1, np.ceil(tri2[..., 0].max(1))).astype(int)
    y1 = np.minimum(H - 1, np.ceil(tri2[..., 1].max(1))).astype(int)
    a, b, c = tri2[:, 0], tri2[:, 1], tri2[:, 2]
    d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    ix = np.nonzero((np.abs(d) > 1e-9) & (x1 >= x0) & (y1 >= y0))[0]
    if not len(ix):
        return ib.reshape(H, W), bb.reshape(H, W, 3), zb
    w = (x1 - x0 + 1)[ix]
    n = w * (y1 - y0 + 1)[ix]
    cut = np.searchsorted(np.cumsum(n), np.arange(1500000, n.sum() + 1500000, 1500000), side="left") + 1
    for lo, hi in zip(np.r_[0, cut[:-1]], cut):
        t, nn = ix[lo:hi], n[lo:hi]
        if not len(t):
            continue
        i = np.repeat(t, nn)
        k = np.arange(nn.sum()) - np.repeat(np.cumsum(nn) - nn, nn)
        ww = np.repeat(w[lo:hi], nn)
        px, py = x0[i] + k % ww, y0[i] + k // ww
        dx, dy = px + .5 - a[i, 0], py + .5 - a[i, 1]
        w1 = (dx * (c[i, 1] - a[i, 1]) - (c[i, 0] - a[i, 0]) * dy) / d[i]
        w2 = ((b[i, 0] - a[i, 0]) * dy - dx * (b[i, 1] - a[i, 1])) / d[i]
        w0 = 1 - w1 - w2
        zz = w0 * z[i, 0] + w1 * z[i, 1] + w2 * z[i, 2]
        q = py * W + px
        ok = np.nonzero((w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (zz < zf[q]))[0]
        ok = ok[np.lexsort((zz[ok], q[ok]))]                      # nearest first in every pixel
        ok = ok[np.r_[True, np.diff(q[ok]) > 0]] if len(ok) else ok
        zf[q[ok]] = zz[ok]
        ib[q[ok]] = i[ok]
        bb[q[ok]] = np.stack([w0[ok], w1[ok], w2[ok]], -1)
    return ib.reshape(H, W), bb.reshape(H, W, 3), zb


def shade(ib, bb, UV, tex, N, L=np.array([.35, .8, .5])):
    H, W = ib.shape
    img = np.ones((H, W, 3)) * (196, 204, 210)
    ok = ib >= 0
    i = ib[ok]
    b = bb[ok][..., None]
    uv = (UV[i] * b).sum(1)
    n = (N[i] * b).sum(1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    tx = np.clip(uv.astype(int), 0, tex.shape[0] - 1)
    L = L / np.linalg.norm(L)
    k = .5 + .55 * np.clip(n @ L, 0, 1) + .12 * np.clip(n @ np.array([-.6, .1, -.6]), 0, 1)
    img[ok] = np.clip(tex[tx[:, 1], tx[:, 0]] * k[:, None], 0, 255)
    return img


def scene(id_, wheels=True):
    """Model plus its wheels, each with its own texture stacked into one."""
    d, tex, T, UV, G, E = load(id_)
    if wheels and d["layout"].get("wheels"):
        off = tex.shape[0]
        L = d["layout"]
        cache = {}
        Ts, Us, Gs, Es, X = [T], [UV], [G], [E], [tex]
        for w in L["wheels"]:
            pn = w.get("part") or L["wheel"]
            if not (M / f"{pn}.json").exists():
                continue
            if pn not in cache:
                q = load(pn)
                cache[pn] = q + (off,)
                X.append(q[1]); off += q[1].shape[0]
            _, _, t, u, g, e, o = cache[pn]
            t = t.copy()
            if w["mirror"]:
                t = t[:, ::-1] * (-1, 1, 1); u = u[:, ::-1]
            Ts.append(t + np.array(w["pos"])); Us.append(u + (0, o)); Gs.append(np.array(["wheel"] * len(t))); Es.append(e + 100000)
        T, UV, G, E = map(np.concatenate, (Ts, Us, Gs, Es))
        tex = np.concatenate(X)
    return d, tex, T, UV, G, E


def view(id_, yaw, pitch, W=640, H=400, sc=None, S=None, zoom=1.0, center=None, glass=True, drop=()):
    d, tex, T, UV, G, E = S or scene(id_)
    if drop:
        k = ~np.isin(G, drop); T, UV, G, E = T[k], UV[k], G[k], E[k]
    fn, N = normals(T)
    a, b = math.radians(yaw), math.radians(pitch)
    fwd = np.array([-math.sin(a) * math.cos(b), -math.sin(b), -math.cos(a) * math.cos(b)])
    right = np.cross(fwd, (0, 1, 0)); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    P = T.reshape(-1, 3)
    c = (P.min(0) + P.max(0)) / 2 if center is None else np.array(center)
    q = np.stack([(P - c) @ right, -(P - c) @ up], 1)
    k = min(W * .94 / (np.ptp(q[:, 0]) + 1e-6), H * .94 / (np.ptp(q[:, 1]) + 1e-6)) * zoom if sc is None else sc
    q = (q * k + (W / 2, H / 2)).reshape(-1, 3, 2)
    z = ((P - c) @ fwd).reshape(-1, 3)
    win = np.char.find(G.astype(str), "window") >= 0
    ib, bb, zb = raster(q[~win], z[~win], None, W, H)
    img = shade(ib, bb, UV[~win], tex, N[~win])
    if glass and win.any():
        i2, b2, _ = raster(q[win], z[win], None, W, H, zb.copy())
        ok = i2 >= 0
        img[ok] = img[ok] * .62 + np.array([150, 178, 190]) * .38
    return img.astype(np.uint8)


def inside(id_, eye, look, W=480, H=320, fov=85, S=None):
    d, tex, T, UV, G, E = S or scene(id_)
    fn, N = normals(T)
    f = np.array(look, float); f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0) if abs(f[1]) < .95 else (0, 0, 1)); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    Q = (T - np.array(eye)) @ np.stack([r, u, f], 1)
    keep = (Q[..., 2] > .02).all(1)
    # clip the triangles that straddle the near plane
    ext = []
    for i in np.nonzero((Q[..., 2] > .02).any(1) & ~keep)[0]:
        poly = []
        for k in range(3):
            a, b = Q[i, k], Q[i, (k + 1) % 3]
            ua, ub = UV[i, k], UV[i, (k + 1) % 3]
            if a[2] > .02:
                poly.append((a, ua))
            if (a[2] > .02) != (b[2] > .02):
                t = (.02 - a[2]) / (b[2] - a[2])
                poly.append((a + (b - a) * t, ua + (ub - ua) * t))
        for k in range(1, len(poly) - 1):
            ext.append((i, [poly[0], poly[k], poly[k + 1]]))
    idx = np.r_[np.nonzero(keep)[0], [i for i, _ in ext]].astype(int)
    Q2 = np.concatenate([Q[keep]] + ([np.array([[p for p, _ in t] for _, t in ext])] if ext else []))
    U2 = np.concatenate([UV[keep]] + ([np.array([[q for _, q in t] for _, t in ext])] if ext else []))
    N2, G2 = N[idx], G[idx]
    k = W / 2 / math.tan(math.radians(fov / 2))
    p = np.stack([W / 2 + Q2[..., 0] / Q2[..., 2] * k, H / 2 - Q2[..., 1] / Q2[..., 2] * k], -1)
    win = np.char.find(G2.astype(str), "window") >= 0
    ib, bb, zb = raster(p[~win], -1 / Q2[..., 2][~win], None, W, H)
    img = shade(ib, bb, U2[~win], tex, N2[~win])
    i2, b2, _ = raster(p[win], -1 / Q2[..., 2][win], None, W, H, zb.copy())
    ok = i2 >= 0
    img[ok] = img[ok] * .7 + np.array([150, 178, 190]) * .3
    hole = (ib < 0) & ~ok
    return img.astype(np.uint8), hole


def one(id_):
    S = scene(id_)
    seats = S[0]["layout"].get("seats") or []
    v = [view(id_, 35, 18, S=S), view(id_, 90, 0, S=S), view(id_, 215, 18, S=S), view(id_, 0, 0, S=S), view(id_, 30, -35, S=S)]
    if seats:
        x, y, z = seats[0]["pos"]
        v.append(inside(id_, (x * .9, y + .75, z - .15), (-x * .5, -.42, 1), 640, 400, S=S)[0])
    else:
        v.append(view(id_, 180, 60, S=S))
    im = Image.fromarray(np.concatenate([np.concatenate(v[:3], 1), np.concatenate(v[3:], 1)], 0))
    ImageDraw.Draw(im).text((8, 6), f"{id_}  {S[0]['layout'].get('size')}  {len(S[2])} tris", fill=(0, 0, 0))
    return im


def mini(id_):
    S = scene(id_)
    v = [view(id_, 38, 16, 380, 230, S=S), view(id_, 90, 0, 380, 230, S=S)]
    im = Image.fromarray(np.concatenate(v, 1))
    ImageDraw.Draw(im).text((6, 4), f"{id_} {S[0]['layout'].get('size')}", fill=(0, 0, 0))
    return im


def audit(id_):
    d, tex, T, UV, G, E = load(id_)
    L = d["layout"]
    msg = []
    P = T.reshape(-1, 3)
    # connected component per element, split by welded vertices
    _, inv = np.unique(np.c_[np.repeat(E, 3), np.round(P * 1e5)], axis=0, return_inverse=True)
    inv = inv.reshape(-1, 3)
    par = np.arange(inv.max() + 1)

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b, c in inv:
        for x, y in ((a, b), (b, c)):
            rx, ry = find(x), find(y)
            if rx != ry:
                par[rx] = ry
    comp = np.array([find(a) for a in inv[:, 0]])
    u, comp = np.unique(comp, return_inverse=True)
    # sample every surface about every 2 cm, then join components whose samples come within reach
    rng = np.random.default_rng(1)
    area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    n = np.clip((area / .0004).astype(int), 4, 9000)
    i = np.repeat(np.arange(len(T)), n)
    r = rng.random((len(i), 2))
    f = r.sum(1) > 1
    r[f] = 1 - r[f]
    pts = T[i, 0] + r[:, :1] * (T[i, 1] - T[i, 0]) + r[:, 1:] * (T[i, 2] - T[i, 0])
    pts = np.concatenate([pts, P]); ci = np.r_[comp[i], np.repeat(comp, 3)]
    if L.get("wheels"):
        w = np.array([np.array(q["pos"]) + (t * (-1 if q["mirror"] else 1), 0, 0) for q in L["wheels"] for t in np.linspace(-.12, .12, 9)])
        pts = np.concatenate([pts, w]); ci = np.r_[ci, np.full(len(w), len(u))]
    tree = cKDTree(pts)
    pairs = tree.query_pairs(.022, output_type="ndarray")
    a, b = ci[pairs[:, 0]], ci[pairs[:, 1]]
    k = a != b
    par = np.arange(ci.max() + 1)
    for x, y in np.unique(np.stack([a[k], b[k]], 1), axis=0):
        rx, ry = find(x), find(y)
        if rx != ry:
            par[rx] = ry
    root = np.array([find(c) for c in range(len(u))])
    main = np.bincount(root).argmax()
    loose = {}
    for c in np.nonzero(root != main)[0]:
        t = np.nonzero(comp == c)[0]
        loose.setdefault(d["elements"][E[t[0]]]["n"] + "@" + G[t[0]], []).append(np.round(T[t].reshape(-1, 3).mean(0), 2).tolist())
    for name, w in loose.items():
        msg.append(f"floating {name} x{len(w)} {w[0]}")
    # coincident faces pointing the same way
    fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    key = np.round(np.c_[fn * 200, (fn * T[:, 0]).sum(1) * 6000]).astype(int)
    _, kv = np.unique(key, axis=0, return_inverse=True)
    kv = kv.reshape(-1)
    od = np.argsort(kv)
    st = np.r_[0, np.nonzero(np.diff(kv[od]))[0] + 1, len(od)]
    bad = {}
    for a0, b0 in zip(st[:-1], st[1:]):
        ix = od[a0:b0]
        if b0 - a0 < 2 or len(set(comp[ix])) < 2 or b0 - a0 > 900:
            continue
        ax = int(np.argmax(np.abs(fn[ix[0]])))
        q = np.delete(T[ix], ax, 2)
        s = q + (q.mean(1, keepdims=True) - q) * .06
        for m in range(len(ix)):
            for n2 in range(m + 1, len(ix)):
                if comp[ix[m]] == comp[ix[n2]] or d["elements"][E[ix[m]]]["m"] == d["elements"][E[ix[n2]]]["m"] or (s[m].max(0) <= s[n2].min(0)).any() or (s[n2].max(0) <= s[m].min(0)).any():
                    continue
                if sat(s[m], s[n2]):
                    nm = tuple(sorted((d["elements"][E[ix[m]]]["n"], d["elements"][E[ix[n2]]]["n"])))
                    bad.setdefault(nm, []).append(np.round(T[ix[m]].mean(0), 2).tolist())
    for nm, w in bad.items():
        msg.append(f"coincident {nm[0]}/{nm[1]} x{len(w)} {w[0]}")
    # a closed cab must not show daylight except through glass
    if L.get("closed"):
        S = (d, tex, T, UV, G, E)
        eye = L["closed"]
        for look in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, .01), (0, -1, .01)):
            hole = inside(id_, eye, look, 200, 200, 90, S)[1]
            if hole.sum() > 25:
                yy, xx = np.nonzero(hole)
                msg.append(f"daylight looking {look}: {int(hole.sum())} px around ({xx.mean():.0f},{yy.mean():.0f})")
    lo, hi = P.min(0), P.max(0)
    if lo[1] < .0:
        msg.append(f"below ground {lo[1]:.3f}")
    return id_, len(T), msg


def sat(a, b):
    for p in (a, b):
        for k in range(3):
            e = p[(k + 1) % 3] - p[k]
            n = np.array([-e[1], e[0]])
            x, y = a @ n, b @ n
            if x.max() <= y.min() + 1e-9 or y.max() <= x.min() + 1e-9:
                return False
    return True


if __name__ == "__main__":
    mode, ids = sys.argv[1], sys.argv[2:]
    if mode == "sheet":
        out, ids = ids[0], ids[1:]
        with ProcessPoolExecutor(min(8, len(ids))) as ex:
            ims = list(ex.map(one, ids))
        W, H = ims[0].size
        S = Image.new("RGB", (W, H * len(ims)))
        for i, m in enumerate(ims):
            S.paste(m, (0, H * i))
        S.save(out)
    elif mode == "mini":
        out, ids = ids[0], ids[1:]
        with ProcessPoolExecutor(min(8, len(ids))) as ex:
            ims = list(ex.map(mini, ids))
        W, H = ims[0].size
        S = Image.new("RGB", (W * 2, H * ((len(ims) + 1) // 2)))
        for i, m in enumerate(ims):
            S.paste(m, (W * (i % 2), H * (i // 2)))
        S.save(out)
    else:
        with ProcessPoolExecutor(min(8, len(ids))) as ex:
            for id_, n, msg in ex.map(audit, ids):
                print(id_, n, "tris", "OK" if not msg else "")
                for q in msg:
                    print("   ", q)
