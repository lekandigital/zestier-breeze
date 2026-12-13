# zoom.py REF SHOT x0 y0 x1 y1 z OUT  -> ref | shot | |diff|x3, nearest-neighbour zoom
import sys
from PIL import Image, ImageChops, ImageOps
ref, shot, x0, y0, x1, y1, z, out = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8]), sys.argv[8]
R = Image.open(ref).convert('RGB').crop((x0, y0, x1, y1))
S = Image.open(shot).convert('RGB').crop((x0, y0, x1, y1))
D = ImageOps.grayscale(ImageChops.difference(R, S)).point(lambda v: min(255, v * 3)).convert('RGB')
W, H = (x1 - x0) * z, (y1 - y0) * z
sheet = Image.new('RGB', (W * 3 + 16, H), (24, 24, 24))
for i, im in enumerate((R, S, D)):
    sheet.paste(im.resize((W, H), Image.NEAREST), (i * (W + 8), 0))
sheet.save(out)
print(out, sheet.size)
