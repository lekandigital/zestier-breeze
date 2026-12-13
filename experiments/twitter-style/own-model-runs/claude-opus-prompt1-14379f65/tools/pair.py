"""pair.py shot.png out.png x0 y0 x1 y1 [scale]: reference above mine, enlarged (Lanczos), same box."""
import sys
from PIL import Image
shot, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3:7]); s = float(sys.argv[7]) if len(sys.argv) > 7 else 4
ref = Image.open('targets/reference.png').convert('RGB'); mine = Image.open(shot).convert('RGB')
w, h = int((x1 - x0) * s), int((y1 - y0) * s)
t = Image.new('RGB', (w, h * 2 + 4), (255, 0, 255))
t.paste(ref.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS), (0, 0))
t.paste(mine.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS), (0, h + 4))
t.save(out)
