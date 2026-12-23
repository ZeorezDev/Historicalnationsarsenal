"""Geometry library for the British ground vehicle models.

Everything is in metres on the MTS axes: +X vehicle left, +Y up, +Z front, origin on the ground midway between the axles.
Every primitive is a closed solid (panels have real thickness), so no face can be missing from any viewpoint. The parts are
handed to Blockbench by tools/british_vehicles/build.mjs, which creates them as native cubes and meshes through the MCP server.
"""
import json, math, pathlib, zlib
import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "build/gb_vehicles/models"
UP = np.array([0., 1., 0.])


def curve(pts):
    """Smooth monotone curve through (position, value) points, constant beyond the ends."""
    if not isinstance(pts, (list, tuple)):
        return lambda t: pts
    pts = sorted(pts)
    if len(pts) == 1:
        return lambda t: pts[0][1]
    f = PchipInterpolator([p[0] for p in pts], [p[1] for p in pts])
    a, b = pts[0][0], pts[-1][0]
    return lambda t: float(f(min(b, max(a, t))))


def spline(pts, n):
    """n points along a Catmull-Rom style path through 2D or 3D control points, spaced by arc length."""
    p = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    f = PchipInterpolator(d, p)
    fine = f(np.linspace(0, d[-1], 200))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, fine[:, k]) for k in range(p.shape[1])], 1)


def lerp(a, b, t):
    return a + (b - a) * t


def earclip(poly):
    """Triangulates a simple polygon; returns index triples."""
    p = [tuple(q) for q in poly]
    idx = list(range(len(p)))
    area = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    if area < 0:
        idx.reverse()
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    out = []
    guard = 0
    while len(idx) > 3 and guard < 4000:
        guard += 1
        best = None
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            c = cr(p[i], p[j], p[l])
            if c <= 1e-12:
                if abs(c) <= 1e-12:
                    best = (9, k)
                    break
                continue
            if any(cr(p[i], p[j], p[m]) >= -1e-12 and cr(p[j], p[l], p[m]) >= -1e-12 and cr(p[l], p[i], p[m]) >= -1e-12
                   for m in idx if m not in (i, j, l)):
                continue
            q = c / (1e-9 + max(math.dist(p[i], p[j]), math.dist(p[j], p[l]), math.dist(p[l], p[i])) ** 2)
            if best is None or q > best[0]:
                best = (q, k)
        if best is None:
            break
        k = best[1]
        if best[0] != 9:
            out.append((idx[k - 1], idx[k], idx[(k + 1) % len(idx)]))
        idx.pop(k)
    if len(idx) == 3:
        out.append(tuple(idx))
    return out


def area(p):
    """Area vector of a polygon (twice its area along the normal), in plain floats."""
    ox, oy, oz = p[0]
    x = y = z = 0.
    ax, ay, az = p[1][0] - ox, p[1][1] - oy, p[1][2] - oz
    for q in p[2:]:
        bx, by, bz = q[0] - ox, q[1] - oy, q[2] - oz
        x += ay * bz - az * by; y += az * bx - ax * bz; z += ax * by - ay * bx
        ax, ay, az = bx, by, bz
    return x, y, z


class Model:
    def __init__(self, id_, paint="#3a4a35", paint2=None, camo=None, kind="vehicles", mats=None, dirt=0.35, gloss=0.0):
        self.id, self.kind = id_, kind
        self.paint = {"paint": paint, "paint2": paint2 or paint}
        self.camo, self.dirt, self.gloss = camo, dirt, gloss
        self.mats = mats or {}
        self.groups = {"body": (0., 0., 0.)}
        self.cur = "body"
        self.parts = []       # dict(name, group, mat, V, F, cube)
        self.decals = []      # images for the decal cells
        self.lines = []       # painted shut lines on the side projection
        self.layout = {}

    # ---- groups
    def group(self, name, origin=(0, 0, 0)):
        self.groups.setdefault(name, tuple(float(v) for v in origin))
        self.cur = name
        return self

    def into(self, name="body"):
        self.cur = name
        return self

    # ---- raw
    def add(self, name, mat, V, F, cube=None, uv=None, group=None):
        V = np.array(V, float)
        key = {}
        remap = []
        W = []
        for p, k in zip(V, map(tuple, np.round(V, 5).tolist())):                      # weld
            if k not in key:
                key[k] = len(W)
                W.append(p)
            remap.append(key[k])
        W = np.array(W)
        Q = W.tolist()
        G, U = [], []
        for fi, f in enumerate(F):
            g, u = [], []
            for c, i in enumerate(f):
                r = remap[i]
                if r not in g:
                    g.append(r)
                    if uv:
                        u.append(uv[fi][c])
            if len(g) >= 3:
                n = area([Q[i] for i in g])
                if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] > 1e-18:
                    G.append(tuple(g))
                    U.append(u)
        vol = 0.
        c = W.mean(0).tolist()
        for f in G:
            n, q = area([Q[i] for i in f]), Q[f[0]]
            vol += (q[0] - c[0]) * n[0] + (q[1] - c[1]) * n[1] + (q[2] - c[2]) * n[2]
        if vol < 0:
            G = [f[::-1] for f in G]
            U = [u[::-1] for u in U]
        self.parts.append(dict(name=name, group=group or self.cur, mat=mat, V=W, F=G, cube=cube, uv=U if uv else None))
        return self.parts[-1]

    # ---- primitives
    def box(self, name, mat, x0, x1, y0, y1, z0, z1):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return self.add(name, mat, V, F, cube=((x0, y0, z0), (x1, y1, z1)))

    def cbox(self, name, mat, x0, x1, y0, y1, z0, z1, c=0.02):
        """Box with chamfered edges, for cushions and castings."""
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        c = min(c, (x1 - x0) * .45, (y1 - y0) * .45, (z1 - z0) * .45)
        lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1])
        V, ix = [], {}
        for s in np.ndindex(2, 2, 2):
            for a in range(3):
                p = np.where(s, hi - c, lo + c).astype(float)
                p[a] = hi[a] if s[a] else lo[a]
                ix[s, a] = len(V)
                V.append(p)
        F = []
        for a in range(3):
            b, d = (a + 1) % 3, (a + 2) % 3
            for e in (0, 1):
                q = []
                for m, n in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    s = [0, 0, 0]; s[a], s[b], s[d] = e, m, n
                    q.append(ix[tuple(s), a])
                F.append(tuple(q) if e else tuple(q[::-1]))
            for m in (0, 1):
                for n in (0, 1):
                    s0 = [0, 0, 0]; s1 = [0, 0, 0]
                    s0[b] = s1[b] = m; s0[d] = s1[d] = n; s1[a] = 1
                    q = (ix[tuple(s0), b], ix[tuple(s1), b], ix[tuple(s1), d], ix[tuple(s0), d])
                    F.append(q if m == n else q[::-1])
        for s in np.ndindex(2, 2, 2):
            q = (ix[s, 0], ix[s, 1], ix[s, 2])
            F.append(q if sum(s) % 2 else q[::-1])
        return self.add(name, mat, V, F)

    def beam(self, name, mat, p0, p1, w, h, up=UP):
        """Rectangular bar from p0 to p1; w across, h along the up direction."""
        p0, p1 = np.array(p0, float), np.array(p1, float)
        d = p1 - p0
        d /= np.linalg.norm(d)
        s = np.cross(np.array(up, float), d)
        if np.linalg.norm(s) < 1e-3:
            s = np.cross(np.array([0, 0, 1.]), d)
        s /= np.linalg.norm(s)
        u = np.cross(d, s)
        V = [p + s * a * w / 2 + u * b * h / 2 for p in (p0, p1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        F = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)]
        return self.add(name, mat, V, F)

    def loft(self, name, mat, rings, cap=(True, True)):
        """Closed loops with the same point count, joined into a solid."""
        rings = [np.array(r, float) for r in rings]
        n = len(rings[0])
        V = np.concatenate(rings)
        F = []
        for i in range(len(rings) - 1):
            for k in range(n):
                F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        V = list(V)
        for end, on in ((0, cap[0]), (len(rings) - 1, cap[1])):
            if on:
                c = len(V)
                V.append(rings[end].mean(0))
                for k in range(n):
                    t = (end * n + k, end * n + (k + 1) % n, c)
                    F.append(t[::-1] if end == 0 else t)
        return self.add(name, mat, V, F)

    def prism(self, name, mat, poly, axis, c0, c1):
        """Extrudes a polygon. axis x: poly in (z, y); axis z: poly in (x, y); axis y: poly in (x, z)."""
        put = {"x": lambda a, b, c: (c, b, a), "z": lambda a, b, c: (a, b, c), "y": lambda a, b, c: (a, c, b)}[axis]
        n = len(poly)
        V = [put(a, b, c) for c in (c0, c1) for a, b in poly]
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        tri = earclip(poly)
        F = [t[::-1] for t in tri] + [tuple(i + n for i in t) for t in tri]
        for k in range(n):
            q = (k, (k + 1) % n, n + (k + 1) % n, n + k)
            F.append(q if area > 0 else q[::-1])
        return self.add(name, mat, V, F)

    def lathe(self, name, mat, prof, c, axis=(1, 0, 0), n=16, phase=0.):
        """Solid of revolution. prof: (radius, distance along axis) from one end to the other."""
        a = np.array(axis, float); a /= np.linalg.norm(a)
        e1 = np.cross(a, UP if abs(a[1]) < .9 else np.array([0, 0, 1.])); e1 /= np.linalg.norm(e1)
        e2 = np.cross(a, e1)
        c = np.array(c, float)
        prof = list(prof)
        if prof[0][0] > 1e-6:
            prof = [(0, prof[0][1])] + prof
        if prof[-1][0] > 1e-6:
            prof = prof + [(0, prof[-1][1])]
        V, F = [], []
        for r, t in prof:
            for k in range(n):
                th = 2 * math.pi * k / n + phase
                V.append(c + a * t + (e1 * math.cos(th) + e2 * math.sin(th)) * r)
        for i in range(len(prof) - 1):
            for k in range(n):
                F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        return self.add(name, mat, V, F)

    def ring(self, name, mat, prof, c, axis=(1, 0, 0), n=20):
        """Closed profile (radius, distance) revolved: tyres, bezels, steering rims."""
        a = np.array(axis, float); a /= np.linalg.norm(a)
        e1 = np.cross(a, UP if abs(a[1]) < .9 else np.array([0, 0, 1.])); e1 /= np.linalg.norm(e1)
        e2 = np.cross(a, e1)
        c = np.array(c, float)
        m = len(prof)
        V = [c + a * t + (e1 * math.cos(2 * math.pi * k / n) + e2 * math.sin(2 * math.pi * k / n)) * r
             for k in range(n) for r, t in prof]
        F = [(k * m + j, k * m + (j + 1) % m, ((k + 1) % n) * m + (j + 1) % m, ((k + 1) % n) * m + j)
             for k in range(n) for j in range(m)]
        return self.add(name, mat, V, F)

    def tube(self, name, mat, path, r, n=6, closed=False):
        p = np.array(path, float)
        m = len(p)
        t = np.zeros_like(p)
        for i in range(m):
            a = p[(i - 1) % m] if closed or i else p[i]
            b = p[(i + 1) % m] if closed or i < m - 1 else p[i]
            t[i] = (b - a) / (np.linalg.norm(b - a) + 1e-12)
        ref = UP if abs(t[0][1]) < .9 else np.array([1., 0, 0])
        s = np.cross(t[0], ref); s /= np.linalg.norm(s)
        rings = []
        for i in range(m):
            s = s - t[i] * np.dot(s, t[i]); s /= np.linalg.norm(s)
            u = np.cross(t[i], s)
            rr = r[i] if isinstance(r, (list, tuple, np.ndarray)) else r
            rings.append([p[i] + (s * math.cos(2 * math.pi * k / n) + u * math.sin(2 * math.pi * k / n)) * rr for k in range(n)])
        if closed:
            V = np.concatenate(rings)
            F = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % m) * n + (k + 1) % n, ((i + 1) % m) * n + k)
                 for i in range(m) for k in range(n)]
            return self.add(name, mat, V, F)
        return self.loft(name, mat, rings)

    def split(self, p, inner, faces):
        """Gives the inner faces of a panel their own lining material."""
        q = dict(p, F=[f for f, i in zip(p["F"], faces) if i], mat=inner, name=p["name"] + "_lining")
        p["F"] = [f for f, i in zip(p["F"], faces) if not i]
        self.parts.append(q)
        for r in (p, q):
            u = sorted({i for f in r["F"] for i in f})
            m = {a: b for b, a in enumerate(u)}
            r["V"] = r["V"][u]
            r["F"] = [tuple(m[i] for i in f) for f in r["F"]]

    def sheet(self, name, mat, P, us, vs, t=0.025, holes=(), ref=None, both=0.0, inner=None):
        """Panel of thickness t over the surface P(u, v). holes: (u0, u1, v0, v1) left open, with proper edges."""
        us = sorted(set([round(float(u), 6) for u in us] + [round(h[k], 6) for h in holes for k in (0, 1)]))
        vs = sorted(set([round(float(v), 6) for v in vs] + [round(h[k], 6) for h in holes for k in (2, 3)]))
        nu, nv = len(us), len(vs)
        G = np.array([[P(u, v) for v in vs] for u in us], float)
        du = np.gradient(G, axis=0)
        dv = np.gradient(G, axis=1)
        N = np.cross(du, dv)
        ln = np.linalg.norm(N, axis=2, keepdims=True)
        N = np.where(ln > 1e-10, N / np.maximum(ln, 1e-10), 0)
        for _ in range(3):                      # borrow normals at pinched corners
            bad = np.linalg.norm(N, axis=2) < .5
            if not bad.any():
                break
            for i, j in zip(*np.nonzero(bad)):
                q = [N[a, b] for a in range(max(0, i - 1), min(nu, i + 2)) for b in range(max(0, j - 1), min(nv, j + 2))]
                s = np.sum(q, 0); l = np.linalg.norm(s)
                if l > 1e-6:
                    N[i, j] = s / l
        r = np.array(ref if ref is not None else (0, .7, float(G[..., 2].mean())), float)
        if (N * (G - r)).sum() < 0:
            N = -N
        A = G + N * both
        B = G - N * (t - both)
        V = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)])
        k = nu * nv
        ix = lambda i, j: i * nv + j
        on = np.ones((nu - 1, nv - 1), bool)
        for h in holes:
            for i in range(nu - 1):
                for j in range(nv - 1):
                    if h[0] - 1e-6 <= us[i] and us[i + 1] <= h[1] + 1e-6 and h[2] - 1e-6 <= vs[j] and vs[j + 1] <= h[3] + 1e-6:
                        on[i, j] = False
        F = []
        for i in range(nu - 1):
            for j in range(nv - 1):
                if not on[i, j]:
                    continue
                a, b, c, d = ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1)
                F.append((a, b, c, d))
                F.append((d + k, c + k, b + k, a + k))
                for (p, q), (m, n) in (((a, b), (i, j - 1)), ((b, c), (i + 1, j)), ((c, d), (i, j + 1)), ((d, a), (i - 1, j))):
                    if not (0 <= m < nu - 1 and 0 <= n < nv - 1 and on[m, n]):
                        F.append((q, p, p + k, q + k))
        if not F:
            return None
        part = self.add(name, mat, V, F)
        if inner:
            B2 = {tuple(np.round(b, 5)) for b in B.reshape(-1, 3)}
            isin = [tuple(np.round(p, 5)) in B2 for p in part["V"]]
            self.split(part, inner, [all(isin[i] for i in f) for f in part["F"]])
        return part

    def decal(self, img, c, w, h, normal="x+", t=0.004):
        """Thin raised plate with a picture; img is a key registered by textures.decal_image."""
        x, y, z = c
        cell = len(self.decals)
        self.decals.append(img)
        ax, sg = normal[0], 1 if normal[1] == "+" else -1
        right = {"x": np.array([0, 0, -1.]) * sg, "z": np.array([1., 0, 0]) * sg, "y": np.array([1., 0, 0])}[ax]
        up = UP if ax != "y" else np.array([0, 0, 1.])
        n = {"x": np.array([1., 0, 0]), "z": np.array([0, 0, 1.]), "y": UP}[ax] * sg
        c = np.array(c, float)
        q = [c - right * w / 2 - up * h / 2, c + right * w / 2 - up * h / 2, c + right * w / 2 + up * h / 2, c - right * w / 2 + up * h / 2]
        V = [p + n * t for p in q] + [p - n * t for p in q]
        uvf = [(0, 1), (1, 1), (1, 0), (0, 0)]
        F = [(0, 1, 2, 3), (7, 6, 5, 4)] + [((k + 1) % 4, k, 4 + k, 4 + (k + 1) % 4) for k in range(4)]
        UV = [uvf, [(.5, .02)] * 4] + [[(.02, .02)] * 4] * 4
        return self.add("sign", f"decal:{cell}", V, F, uv=UV)

    # ---- finishing
    def stats(self):
        return len(self.parts), sum(len(f) - 2 for p in self.parts for f in p["F"])

    def bounds(self):
        V = np.concatenate([p["V"] for p in self.parts])
        return V.min(0), V.max(0)

    def save(self):
        import textures
        OUT.mkdir(parents=True, exist_ok=True)
        lo, hi = self.bounds()
        # neighbouring parts never share an exact plane: each one is a fraction of a millimetre larger than the last
        for i, p in enumerate(self.parts):
            if p["name"] in ("sign", "window_glass", "windscreen_glass"):
                continue
            a, b = p["V"].min(0), p["V"].max(0)
            d = .00022 * (1 + i * 5 % 13)
            k = 1 + 2 * d / np.maximum(b - a, .004)
            c = (a + b) / 2
            p["V"] = c + (p["V"] - c) * k
            if p["cube"] is not None:
                p["cube"] = tuple(tuple(c + (np.array(q) - c) * k) for q in p["cube"])
        self.layout.setdefault("size", [round(float(hi[2] - lo[2]), 3), round(float(hi[0] - lo[0]), 3), round(float(hi[1]), 3)])
        tex, parts = textures.bake(self)
        (OUT / f"{self.id}.png").write_bytes(tex)
        merged, order = {}, []
        for p in parts:
            if p["cube"] is not None:
                order.append(p)
                continue
            k = (p["group"], p["name"], p["mat"])
            if k not in merged:
                merged[k] = dict(name=p["name"], mat=p["mat"], group=p["group"], V=[], F=[], uv=[], cube=None)
                order.append(merged[k])
            m = merged[k]
            b = len(m["V"])
            m["V"] += p["V"].tolist()
            m["F"] += [[i + b for i in f] for f in p["F"]]
            m["uv"] += p["uv"]
        R = lambda a, n=4: [round(float(x), n) for x in a]
        out = dict(id=self.id, kind=self.kind, layout=self.layout,
                   groups=[dict(name=g, origin=R(o)) for g, o in self.groups.items() if any(p["group"] == g for p in self.parts)],
                   elements=[dict(n=p["name"], m=p["mat"], g=p["group"], c=[R(p["cube"][0], 5), R(p["cube"][1], 5)], uv=[R(np.ravel(u), 2) for u in p["uv"]])
                             if p["cube"] is not None else
                             dict(n=p["name"], m=p["mat"], g=p["group"], v=[R(q, 5) for q in p["V"]], f=[list(map(int, f)) for f in p["F"]],
                                  uv=[R(np.ravel(u), 2) for u in p["uv"]]) for p in order])
        (OUT / f"{self.id}.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
        layout = HERE / f"{self.id}.json"
        layout.write_text(json.dumps(dict(id=self.id, kind=self.kind, groups=[g["name"] for g in out["groups"]], layout=self.layout),
                                     indent=1) + "\n", encoding="utf-8")
        return self


def superarch(hw, y0, y1, n=4.0, k=13):
    """Points (x, y) of a rounded arch from the left foot over the top to the right foot."""
    out = []
    for i in range(k):
        a = math.pi * i / (k - 1)
        c, s = math.cos(a), math.sin(a)
        out.append((hw * math.copysign(abs(c) ** (2 / n), c), y0 + (y1 - y0) * abs(s) ** (2 / n)))
    return out
