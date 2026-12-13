# usage: gridcrop.py src.png x0 y0 x1 y1 scale out.png [gridstep]
import sys
from PIL import Image, ImageDraw, ImageFont
src, x0, y0, x1, y1, scale, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
step = int(sys.argv[8]) if len(sys.argv) > 8 else 50
im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
im = im.resize((int(im.width * scale), int(im.height * scale)), Image.NEAREST if scale >= 4 else Image.LANCZOS)
d = ImageDraw.Draw(im)
try:
    f = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 11)
except Exception:
    f = ImageFont.load_default()
for gx in range((x0 // step + 1) * step, x1, step):
    X = (gx - x0) * scale
    d.line([(X, 0), (X, im.height)], fill=(255, 0, 0), width=1)
    d.text((X + 2, 2), str(gx), fill=(255, 255, 0), font=f)
for gy in range((y0 // step + 1) * step, y1, step):
    Y = (gy - y0) * scale
    d.line([(0, Y), (im.width, Y)], fill=(255, 0, 0), width=1)
    d.text((2, Y + 2), str(gy), fill=(255, 255, 0), font=f)
im.save(out)
