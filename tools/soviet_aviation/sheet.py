"""Cropped contact sheets of Blockbench review captures: sheet.py OUT view,view columns ids..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
out, views, C, ids = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]), sys.argv[4:]
R = Path('build/su_aviation/reviews')
W, H = 1920//C, 1920//C*2//3
cells = [(i, v) for i in ids for v in views]
S = Image.new('RGB', (W*C, H*-(-len(cells)//C)), (60, 64, 70))
for k, (i, vw) in enumerate(cells):
    im = Image.open(R/f'{i}_{vw}.png').convert('RGB')
    a = np.asarray(im).astype(int)
    h = len(a); top, bot = int(h*.09), int(h*.92)
    m = np.abs(a[top:bot]-a[h//5, 5]).sum(2) > 24
    ys, xs = np.where(m)
    im = im.crop((max(0, xs.min()-8), max(top, ys.min()+top-8), xs.max()+8, ys.max()+top+8))
    s = min(W/im.width, H/im.height)
    im = im.resize((int(im.width*s), int(im.height*s)))
    x, y = k % C*W, k//C*H
    S.paste(im, (x+(W-im.width)//2, y+(H-im.height)//2))
    ImageDraw.Draw(S).text((x+6, y+4), i+' '+vw, fill='yellow')
S.save(out, quality=88)
