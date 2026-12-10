# usage: gridzoom.py img.png x0 y0 x1 y1 scale out.png  -> nearest-neighbour zoom with a 1px grid and labels every 2px
import sys
from PIL import Image, ImageDraw
img = Image.open(sys.argv[1]).convert('RGB')
x0, y0, x1, y1 = map(int, sys.argv[2:6]); s = int(sys.argv[6]); out = sys.argv[7]
c = img.crop((x0, y0, x1, y1)).resize(((x1-x0)*s, (y1-y0)*s), Image.NEAREST)
W, H = c.size; M = 30
im = Image.new('RGB', (W+M, H+M), (255, 255, 255)); im.paste(c, (M, M)); d = ImageDraw.Draw(im)
for i in range(x1-x0+1):
    d.line([(M+i*s, M), (M+i*s, M+H)], fill=(255, 0, 0) if (x0+i) % 5 == 0 else (90, 90, 90), width=1)
    if (x0+i) % 5 == 0: d.text((M+i*s+1, 2), str(x0+i), fill=(0, 0, 0))
for j in range(y1-y0+1):
    d.line([(M, M+j*s), (M+W, M+j*s)], fill=(255, 0, 0) if (y0+j) % 5 == 0 else (90, 90, 90), width=1)
    if (y0+j) % 5 == 0: d.text((1, M+j*s+1), str(y0+j), fill=(0, 0, 0))
im.save(out)
