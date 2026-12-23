"""Contact prints of Forge screenshots for visual inspection, no synthetic frames."""
from pathlib import Path
from PIL import Image,ImageDraw
import re,sys
root=Path(sys.argv[1])
log=(root/'logs/latest.log').read_text(errors='ignore')
for label,cols,w in [('HAND',5,260),('RENDER',2,550)]:
    shots=re.findall(r'GB-'+label+r' (.*?)((?:20\d\d-)[\w.\-]+\.png)',log)
    h=w*9//16
    if not shots:continue
    out=Image.new('RGB',(cols*w,(h+19)*((len(shots)+cols-1)//cols)),'#172231')
    for i,(name,path) in enumerate(shots):
        im=Image.open(root/'screenshots'/path)
        x=i%cols*w;y=i//cols*(h+19)
        out.paste(im.resize((w,h)),(x,y))
        ImageDraw.Draw(out).text((x+6,y+h+2),name.split()[0],fill='white')
    out.save(root/(label+'.jpg'),quality=93)
