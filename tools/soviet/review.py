"""Contact sheets from live Blockbench or opt-in Minecraft renders for local QA."""
from pathlib import Path
from PIL import Image,ImageDraw
from io import BytesIO
from base64 import b64decode
import sys
folder=Path('build/su-review')
files=sorted(folder.glob('su_*.'+sys.argv[1]))
out=Image.new('RGB',(960,156*((len(files)+4)//5)),(135,145,157))
for i,p in enumerate(files):
    im=Image.open(BytesIO(b64decode(p.read_text().split(',')[1])) if p.suffix=='.preview' else p).convert('RGBA')
    im.thumbnail((192,133))
    x=i%5*192;y=i//5*156
    out.paste(im,(x+(192-im.width)//2,y),im)
    ImageDraw.Draw(out).text((x+8,y+134),p.stem,fill='black')
out.save(folder/(sys.argv[1]+'.png'))
