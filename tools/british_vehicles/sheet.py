"""Contact sheet: python sheet.py out.jpg columns width picture..."""
import sys, pathlib
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = [pathlib.Path(f) for f in sys.argv[4:]]
ims = []
for f in files:
    im = Image.open(f).convert("RGB"); h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((4, 3), f.stem.removeprefix("gb_"), fill=(255, 255, 0), stroke_width=1, stroke_fill=(0, 0, 0)); ims.append(im)
h = max(i.height for i in ims)
s = Image.new("RGB", (cols * w, -(-len(ims) // cols) * h), (30, 30, 30))
for i, im in enumerate(ims): s.paste(im, (i % cols * w, i // cols * h))
s.save(out, quality=88)
