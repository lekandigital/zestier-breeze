# usage: crops.py shot.png x0 y0 x1 y1 scale out.png   -> ref crop above shot crop
import sys
from PIL import Image
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
shot = Image.open(sys.argv[1]).convert('RGB'); ref = Image.open(R+'reference/reference-full.png').convert('RGB')
x0,y0,x1,y1 = map(int, sys.argv[2:6]); s = float(sys.argv[6]); out = sys.argv[7]
a = ref.crop((x0,y0,x1,y1)); b = shot.crop((x0,y0,x1,y1))
W, H = int(a.width*s), int(a.height*s)
rs = Image.NEAREST if s >= 4 else Image.LANCZOS
a = a.resize((W,H), rs); b = b.resize((W,H), rs)
if W >= H*1.3:
    im = Image.new('RGB', (W, H*2+4), (255,0,0)); im.paste(a,(0,0)); im.paste(b,(0,H+4))
else:
    im = Image.new('RGB', (W*2+4, H), (255,0,0)); im.paste(a,(0,0)); im.paste(b,(W+4,0))
im.save(out)
