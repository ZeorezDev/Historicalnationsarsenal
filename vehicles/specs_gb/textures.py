"""Original procedural textures for the British vehicles: one 512 px atlas per model.

Paint is projected from the model's own side, front and top elevations, so grime, camouflage and shut lines run on across
neighbouring panels instead of repeating per face. Bright metal is mapped by surface direction, which gives a baked reflection.
"""
import io, math, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 512
PAINT = {"paint": dict(side=(0, 0, 256, 128), front=(256, 0, 96, 128), top=(0, 128, 256, 96)),
         "paint2": dict(side=(0, 224, 256, 128), front=(256, 224, 96, 128), top=(0, 352, 256, 96))}
WIDE = {"canvas": (0, 448, 128, 64), "wood": (128, 448, 128, 64), "trim": (256, 448, 48, 64), "seat": (304, 448, 48, 64)}
DECALS = [(256, 128, 96, 32), (256, 160, 96, 32), (256, 192, 96, 32), (256, 352, 96, 32), (256, 384, 48, 32), (304, 384, 48, 32),
          (256, 416, 32, 32), (288, 416, 32, 32), (320, 416, 32, 32)]
SMALL = ["chrome", "steel", "black", "rubber", "dark", "lens", "red", "amber", "glass", "brass", "rust", "cast", "floor", "white",
         "cream", "under", "leather", "sand", "alu", "navy", "yellow", "green", "wheel", "tread", "blue", "rope", "tan", "maroon",
         "mesh", "dial", "orange", "grey"]
BASE = dict(chrome="#c4cacd", steel="#7c8084", black="#1d1e20", rubber="#26262a", dark="#141517", lens="#f3efdc", red="#a5180f",
            amber="#d98a1c", glass="#7f9aa4", brass="#b08a3c", rust="#5e4232", cast="#565b5c", floor="#3b3a37", white="#dcdad0",
            cream="#d9cba2", under="#262522", leather="#5a3626", sand="#a58e60", alu="#a9adaf", navy="#1d2a49", yellow="#c79a1e",
            green="#2c4a31", wheel="#3d4636", tread="#2b2b2d", blue="#2b4a78", rope="#a08a5c", tan="#8a7147", maroon="#5a1b22",
            mesh="#3c3f40", dial="#1a1a1a", orange="#b5561c", grey="#6d7272", canvas="#6a6445", wood="#8a6a42", trim="#7a5a42",
            seat="#4a2d20")
CELL = {n: (352 + 40 * (i % 4), 40 * (i // 4), 40, 40) for i, n in enumerate(SMALL)}
MATCAP = {"chrome", "brass", "lens", "red", "amber", "alu"}


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def vnoise(p, seed):
    """Value noise at points p (..., 3)."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)

    def h(a, b, c):
        n = (a * 374761393 + b * 668265263 + c * 1274126177 + seed * 144665) & 0x7fffffff
        n = ((n ^ (n >> 13)) * 1103515245) & 0x7fffffff
        return ((n ^ (n >> 16)) & 0xffff) / 65535.
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * h(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz)
    return out


FONT = None


def font(sz):
    for f in ("arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def text(s, bg, fg, w=96, h=32, border=None):
    """Lettered sign, fitted to its plate."""
    k = 4
    im = Image.new("RGB", (w * k, h * k), bg)
    d = ImageDraw.Draw(im)
    lines = s.split("\n")
    sz = int(h * k / len(lines) * .92)
    while sz > 8:
        f = font(sz)
        if max(d.textlength(l, font=f) for l in lines) <= w * k * .92:
            break
        sz -= 2
    f = font(sz)
    for i, l in enumerate(lines):
        d.text((w * k / 2, h * k * (i + .5) / len(lines)), l, fill=fg, font=f, anchor="mm")
    if border:
        d.rectangle((0, 0, w * k - 1, h * k - 1), outline=border, width=2 * k)
    return im.resize((w, h), Image.LANCZOS)


def symbol(kind, w, h):
    k = 6
    W, H = w * k, h * k
    if kind == "redcross":
        im = Image.new("RGB", (W, H), "#e6e4da"); d = ImageDraw.Draw(im); a = W * .16
        d.rectangle((W / 2 - a, H * .12, W / 2 + a, H * .88), fill="#a81a14"); d.rectangle((W * .12, H / 2 - a, W * .88, H / 2 + a), fill="#a81a14")
    elif kind == "star":
        im = Image.new("RGB", (W, H), "#3a4a35"); d = ImageDraw.Draw(im)
        p = [(W / 2 + W * .45 * (1 if i % 2 == 0 else .4) * math.sin(math.pi * i / 5), H / 2 - H * .45 * (1 if i % 2 == 0 else .4) * math.cos(math.pi * i / 5)) for i in range(10)]
        d.polygon(p, fill="#e6e4da")
    elif kind == "raf":
        im = Image.new("RGB", (W, H), "#4c5f70"); d = ImageDraw.Draw(im)
        for r, c in ((.48, "#c9a526"), (.42, "#1d2a55"), (.3, "#e6e4da"), (.16, "#a81a14")):
            d.ellipse((W / 2 - W * r, H / 2 - H * r, W / 2 + W * r, H / 2 + H * r), fill=c)
    elif kind == "dial":
        im = Image.new("RGB", (W, H), "#16171a"); d = ImageDraw.Draw(im)
        n = max(1, round(w / h))
        for i in range(n):
            cx, r = W * (i + .5) / n, H * .42
            d.ellipse((cx - r, H / 2 - r, cx + r, H / 2 + r), fill="#e4dfc8", outline="#9aa0a2", width=k)
            for a in range(-130, 131, 26):
                t = math.radians(a)
                d.line((cx + r * .7 * math.sin(t), H / 2 - r * .7 * math.cos(t), cx + r * .9 * math.sin(t), H / 2 - r * .9 * math.cos(t)), fill="#222", width=k)
            t = math.radians(-100 + 45 * i)
            d.line((cx, H / 2, cx + r * .75 * math.sin(t), H / 2 - r * .75 * math.cos(t)), fill="#a81a14", width=k)
    elif kind == "mesh":
        im = Image.new("RGB", (W, H), "#17181a"); d = ImageDraw.Draw(im)
        for x in range(0, W, 3 * k):
            d.line((x, 0, x, H), fill="#5a5f61", width=k)
        for y in range(0, H, 3 * k):
            d.line((0, y, W, y), fill="#5a5f61", width=k)
    return im.resize((w, h), Image.LANCZOS)


def small(name, col, rng, w, h):
    y, x = np.mgrid[0:h, 0:w]
    a = np.ones((h, w, 3)) * col
    n = rng.normal(0, 1, (h, w))
    if name in MATCAP:
        t = y / (h - 1)                           # sky, horizon, ground
        k = np.interp(t, [0, .3, .46, .52, .6, .85, 1], [1.18, 1.12, .98, .5, .62, .85, .95]) if name in ("chrome", "alu", "brass") \
            else np.interp(t, [0, .25, .5, 1], [1.12, 1.05, .95, .8])
        k = k + .12 * np.exp(-(((x / w - .32) ** 2 + (t - .22) ** 2) / .012))
        a = a * k[..., None]
    elif name == "canvas":
        a += (((x + y) % 2) * 5 - 2.5)[..., None] + (6 * np.sin(x / w * math.pi * 6))[..., None] + n[..., None] * 3
    elif name == "wood":
        a += (10 * np.sin(y * .9 + 1.5 * np.sin(x * .12)) + n * 4)[..., None]
        a[y % 16 == 0] *= .55
    elif name in ("seat", "leather", "trim"):
        a += n[..., None] * 3
        a[:, ::8] *= .82
    elif name == "tread":
        a *= np.where((x + y // 2) % 6 < 2, .6, 1.05)[..., None]
    elif name == "mesh":
        a *= np.where((x % 4 == 0) | (y % 4 == 0), 1.1, .35)[..., None]
    elif name == "rope":
        a *= np.where((x + y) % 5 < 2, .75, 1.05)[..., None]
    elif name in ("steel", "cast", "rust", "floor", "under"):
        a += n[..., None] * 7
    else:
        a += n[..., None] * 3
    return a


def paint_pixels(m, base, pos, up, rng_seed, lo, hi):
    """Colour of a painted surface at world points pos (h, w, 3)."""
    c = np.ones(pos.shape) * base
    if m.camo:
        col, scale, cut = m.camo
        n = vnoise(pos * scale, rng_seed) * .65 + vnoise(pos * scale * 2.3 + 7, rng_seed) * .35
        c = np.where((n > cut)[..., None], rgb(col), c)
    n1 = vnoise(pos * 1.7, rng_seed + 1) - .5
    n2 = vnoise(pos * 9., rng_seed + 2) - .5
    c = c * (1 + n1 * .10 + n2 * .05)[..., None]
    y = pos[..., 1]
    if not up:
        h = max(.6, min(1.1, hi[1] * .5))
        d = np.clip(1 - (y - .2) / h, 0, 1) ** 1.6 * (.6 + .8 * vnoise(pos * 5, rng_seed + 3)) * m.dirt
        c = c * (1 - d[..., None]) + rgb("#6f6047") * d[..., None]
        c = c * (1 + .06 * np.clip((y - lo[1]) / (hi[1] - lo[1] + 1e-6) * 2 - 1, -1, 1))[..., None]
    else:
        c = c * 1.03
    return c


def bake(m):
    from geo import area
    lo, hi = m.bounds()
    seed = zlib.crc32(m.id.encode()) % 100000
    rng = np.random.default_rng(seed)
    L, W, H = hi[2] - lo[2], hi[0] - lo[0], hi[1] - min(0, lo[1])
    s = min(96., 252 / L, 124 / max(H, .1), 92 / W)
    y0 = min(0., lo[1])
    im = np.zeros((S, S, 3))
    for pn, reg in PAINT.items():
        base = rgb(m.paint[pn])
        for face, (rx, ry, rw, rh) in reg.items():
            j, i = np.mgrid[0:rh, 0:rw] + .5
            z0 = np.zeros((rh, rw))
            if face == "side":
                p = np.stack([z0 + hi[0] * .8, y0 + (rh - 2 - j) / s, hi[2] - (i - 2) / s], -1)
            elif face == "front":
                p = np.stack([lo[0] + (i - 2) / s, y0 + (rh - 2 - j) / s, z0 + hi[2] * .7], -1)
            else:
                p = np.stack([lo[0] + (j - 2) / s, z0 + hi[1] * .8, hi[2] - (i - 2) / s], -1)
            im[ry:ry + rh, rx:rx + rw] = paint_pixels(m, base, p, face == "top", seed, lo, hi)
            if face == "side":
                pil = Image.fromarray(np.zeros((rh, rw), np.uint8))
                d = ImageDraw.Draw(pil)
                for q in m.lines:
                    d.line([(2 + (hi[2] - z) * s, rh - 2 - (y - y0) * s) for z, y in q], fill=150)
                a = np.asarray(pil)[..., None] / 255.
                im[ry:ry + rh, rx:rx + rw] *= 1 - a
    for n, (x, y, w, h) in {**WIDE, **CELL}.items():
        im[y:y + h, x:x + w] = small(n, rgb(m.mats.get(n, BASE[n])), rng, w, h)
    im = np.clip(im, 0, 255).astype(np.uint8)
    pil = Image.fromarray(im)
    keys = {}
    for img in m.decals:
        if repr(img) in keys:
            continue
        wide = img[0] == "text" or (img[0] == "dial" and img[1] != "one")
        used = set(keys.values())
        cell = next((c for c in (DECALS if wide else DECALS[::-1]) if c not in used), None)
        if cell is None:
            raise SystemExit(f"{m.id}: too many different signs")
        keys[repr(img)] = cell
        x, y, w, h = cell
        pil.paste(text(*img[1:4], w=w, h=h, border=img[4] if len(img) > 4 else None) if img[0] == "text" else symbol(img[0], w, h), (x, y))
    # ---- UV
    out = []
    for p in m.parts:
        V, uv, mat = p["V"], [], p["mat"]
        N = np.zeros((len(V), 3))
        fn = []
        Q = V.tolist()
        for f in p["F"]:
            n = np.array(area([Q[i] for i in f]))
            fn.append(n / (np.linalg.norm(n) + 1e-12))
            for i in f:
                N[i] += n
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        lo2, hi2 = V.min(0), V.max(0)
        for fi, f in enumerate(p["F"]):
            a, n = V[list(f)], fn[fi]
            ax = int(np.argmax(np.abs(n) * (1.0, 1.05, 1.0)))
            if mat.startswith("decal:"):
                x, y, w, h = keys[repr(m.decals[int(mat[6:])])]
                uv.append([(x + .4 + u * (w - .8), y + .4 + v * (h - .8)) for u, v in p["uv"][fi]])
                continue
            q = mat
            if q in PAINT and ax == 1 and n[1] < -.6 and hi2[1] < 1.4:
                q = "under"
            if q in PAINT:
                face = ("side", "top", "front")[ax]
                rx, ry, rw, rh = PAINT[q][face]
                if ax == 0:
                    c = np.stack([rx + 2 + (hi[2] - a[:, 2]) * s, ry + rh - 2 - (a[:, 1] - y0) * s], 1)
                elif ax == 2:
                    c = np.stack([rx + 2 + (a[:, 0] - lo[0]) * s, ry + rh - 2 - (a[:, 1] - y0) * s], 1)
                else:
                    c = np.stack([rx + 2 + (hi[2] - a[:, 2]) * s, ry + 2 + (a[:, 0] - lo[0]) * s], 1)
                uv.append(c.tolist())
                continue
            rx, ry, rw, rh = WIDE.get(q) or CELL[q]
            if q in MATCAP:
                nn = np.array([N[i] if np.dot(N[i], n) > .5 else n for i in f])
                side = nn[:, 0] if abs(n[2]) >= abs(n[0]) else nn[:, 2]
                c = np.stack([rx + rw * (.5 + .45 * side), ry + rh * (.5 - .45 * nn[:, 1])], 1)
                uv.append(c.tolist())
                continue
            i, j = ((2, 1), (2, 0), (0, 1))[ax]
            ext = max(hi2[i] - lo2[i], 1e-6), max(hi2[j] - lo2[j], 1e-6)
            k = min(48., (rw - 3) / ext[0], (rh - 3) / ext[1]) if q not in WIDE else None
            if k is None:                         # cloth and planking may be squeezed separately along each axis
                ka, kb = min(32., (rw - 3) / ext[0]), min(32., (rh - 3) / ext[1])
            else:
                ka = kb = k
            off = (zlib.crc32(p["name"].encode()) % 97) / 97.
            oa, ob = (rw - 3 - ext[0] * ka) * off, (rh - 3 - ext[1] * kb) * off
            uv.append(np.stack([rx + 1.5 + oa + (a[:, i] - lo2[i]) * ka, ry + 1.5 + ob + (hi2[j] - a[:, j]) * kb], 1).tolist())
        out.append(dict(p, uv=uv))
    b = io.BytesIO()
    pil.quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB").save(b, "PNG", optimize=True)
    return b.getvalue(), out
