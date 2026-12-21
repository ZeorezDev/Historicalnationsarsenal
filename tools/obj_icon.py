"""Renders a 32x32 inventory icon from the actual exported vehicle/part OBJ models (three-quarter view).

Usage: python -I tools/obj_icon.py <out.png> <obj> <png> [<obj> <png> x y z mirror]...
The first model is drawn at the origin; each further model is placed at (x, y, z) in metres and mirrored
across X when mirror is 1 (MTS mirrors right-hand wheels the same way). Pure software rasteriser with a
depth buffer, so the icon always matches the model that ships in the pack.
"""
import math, sys
from PIL import Image

S, OUT = 256, 32


def load(obj_path, tex_path):
    v, vt, faces = [], [], []
    for line in open(obj_path, encoding="utf-8"):
        p = line.split()
        if not p:
            continue
        if p[0] == "v":
            v.append(tuple(map(float, p[1:4])))
        elif p[0] == "vt":
            vt.append(tuple(map(float, p[1:3])))
        elif p[0] == "f":
            idx = [tuple(int(x) if x else 0 for x in q.split("/")) for q in p[1:]]
            faces.append(idx)
    return v, vt, faces, Image.open(tex_path).convert("RGBA")


def render(models, yaw=-35, pitch=22):
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    tris = []
    for (v, vt, faces, tex), (ox, oy, oz, mirror) in models:
        W, H = tex.size
        px = tex.load()
        for f in faces:
            pts = []
            for vi, ti, *_ in f:
                x, y, z = v[vi - 1]
                if mirror:
                    x = -x
                x, y, z = x + ox, y + oy, z + oz
                # view from the front-left: rotate about Y then tilt about X
                rx, rz = x * cy + z * sy, -x * sy + z * cy
                ry, rz2 = y * cp - rz * sp, y * sp + rz * cp
                pts.append((rx, ry, rz2))
            us = [vt[ti - 1] for _, ti, *_ in f if ti]
            if us:
                u = sum(a for a, _ in us) / len(us)
                w = sum(b for _, b in us) / len(us)
                col = px[min(W - 1, max(0, int(u * W))), min(H - 1, max(0, int((1 - w) * H)))]
            else:
                col = (90, 90, 90, 255)
            if col[3] < 10:
                continue
            for k in range(1, len(pts) - 1):
                tris.append((pts[0], pts[k], pts[k + 1], col))
    xs = [p[0] for t in tris for p in t[:3]]
    ys = [p[1] for t in tris for p in t[:3]]
    span = max(max(xs) - min(xs), max(ys) - min(ys)) * 1.08
    cx, cyy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out = img.load()
    zb = [[-1e9] * S for _ in range(S)]
    light = (0.45, 0.75, 0.48)
    for a, b, c, col in tris:
        P = [((p[0] - cx) / span * S + S / 2, S / 2 - (p[1] - cyy) / span * S, p[2]) for p in (a, b, c)]
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        ln = math.sqrt(sum(q * q for q in n)) or 1
        shade = 0.62 + 0.38 * abs(sum(q / ln * l for q, l in zip(n, light)))
        rgb = tuple(min(255, int(ch * shade)) for ch in col[:3]) + (255,)
        x0, x1 = max(0, int(min(p[0] for p in P))), min(S - 1, int(max(p[0] for p in P)) + 1)
        y0, y1 = max(0, int(min(p[1] for p in P))), min(S - 1, int(max(p[1] for p in P)) + 1)
        (ax, ay, az), (bx, by, bz), (qx, qy, qz) = P
        den = (by - qy) * (ax - qx) + (qx - bx) * (ay - qy)
        if abs(den) < 1e-9:
            continue
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                l1 = ((by - qy) * (xx - qx) + (qx - bx) * (yy - qy)) / den
                l2 = ((qy - ay) * (xx - qx) + (ax - qx) * (yy - qy)) / den
                l3 = 1 - l1 - l2
                if l1 < -0.001 or l2 < -0.001 or l3 < -0.001:
                    continue
                z = l1 * az + l2 * bz + l3 * qz
                if z > zb[yy][xx]:
                    zb[yy][xx] = z
                    out[xx, yy] = rgb
    small = img.resize((OUT, OUT), Image.BOX)
    sp_ = small.load()
    for yy in range(OUT):        # crisp pixel-art alpha and a dark outline
        for xx in range(OUT):
            r, g, b, al = sp_[xx, yy]
            sp_[xx, yy] = (r, g, b, 255) if al > 110 else (0, 0, 0, 0)
    edge = small.copy()
    ep = edge.load()
    for yy in range(OUT):
        for xx in range(OUT):
            if sp_[xx, yy][3] == 0 and any(0 <= xx + dx < OUT and 0 <= yy + dy < OUT and sp_[xx + dx, yy + dy][3]
                                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                ep[xx, yy] = (24, 22, 20, 255)
    return edge


if __name__ == "__main__":
    a = sys.argv
    models = [(load(a[2], a[3]), (0, 0, 0, False))]
    i = 4
    while i < len(a):
        models.append((load(a[i], a[i + 1]), (float(a[i + 2]), float(a[i + 3]), float(a[i + 4]), a[i + 5] == "1")))
        i += 6
    render(models).save(a[1])
    print("wrote", a[1])
