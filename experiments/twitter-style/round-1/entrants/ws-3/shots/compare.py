# Side-by-side crops: reference (top) vs render (bottom), enlarged.
# usage: python3 shots/compare.py render.png out.png x0 y0 x1 y1 [scale]
import sys
from PIL import Image, ImageDraw
render, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3:7])
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 2.0
ref = Image.open('reference/reference-full.png').convert('RGB').crop((x0, y0, x1, y1))
ren = Image.open(render).convert('RGB').crop((x0, y0, x1, y1))
w, h = int((x1 - x0) * scale), int((y1 - y0) * scale)
ref = ref.resize((w, h), Image.LANCZOS); ren = ren.resize((w, h), Image.LANCZOS)
sheet = Image.new('RGB', (w, h * 2 + 6), (255, 0, 255))
sheet.paste(ref, (0, 0)); sheet.paste(ren, (0, h + 6))
sheet.save(out)
