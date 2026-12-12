"""Builds item icon PNGs from editable text grids in art/icons/*.txt (no third-party libraries).

Grid file format: lines 'key=#rrggbb' define the palette ('.' is always transparent),
then exactly 16 (or 32) rows of equal width. Output: assets/<ns>/textures/item/<name>.png
"""
import sys, zlib, struct, pathlib

def png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(px for c in r for px in c) for r in rows)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) \
        + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    pathlib.Path(path).write_bytes(data)

def build(src, out_dir):
    pal = {".": (0, 0, 0, 0)}; rows = []
    for line in pathlib.Path(src).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#!"): continue
        if len(line) > 2 and line[1] == "=" and line[2] == "#":
            h = line[3:9]; pal[line[0]] = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
        else:
            rows.append(line.rstrip("\n"))
    w = len(rows[0])
    if any(len(r) != w for r in rows) or len(rows) != w:
        raise SystemExit(f"{src}: grid must be square, got {len(rows)} rows, widths {set(map(len, rows))}")
    px = [[pal[c] for c in r] for r in rows]
    out = pathlib.Path(out_dir) / (pathlib.Path(src).stem + ".png")
    png(out, w, w, px); print("wrote", out)

if __name__ == "__main__":
    out = sys.argv[1]
    for s in sys.argv[2:]: build(s, out)
