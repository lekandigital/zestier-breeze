"""Polar maps of droplets: reference minus the page rendered with ?drops=0 (calibrated on a ring outside).
dropmaps.py ref.png nodrops.png out.png  cx,cy,r  [cx,cy,r ...]
Writes a sheet: per drop, polar dY map (angle across, rho down 0..1.5) for ref-bg, plus the zoomed crops."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from polar import polar, lum

ref = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=np.float64)
bgi = np.asarray(Image.open(sys.argv[2]).convert('RGB'), dtype=np.float64)
out = sys.argv[3]
drops = [tuple(map(float, a.split(','))) for a in sys.argv[4:]]
rows = []
maps = []
for cx, cy, r in drops:
    P, rhos, th = polar(ref, cx, cy, r, nth=72, rhos=np.arange(0, 1.501, 0.05))
    B, _, _ = polar(bgi, cx, cy, r, nth=72, rhos=np.arange(0, 1.501, 0.05))
    ring = (rhos >= 1.25)
    off = (P[ring] - B[ring]).mean(axis=0)          # per angle
    D = P - (B + off[None])
    Y = lum(D)
    maps.append((D, B + off[None]))
    img = np.clip(128 + Y * 1.0, 0, 255).astype(np.uint8)
    im = Image.fromarray(img).resize((72 * 6, len(rhos) * 6), Image.NEAREST)
    h = int(r * 1.6) + 2
    crop = Image.fromarray(ref.astype(np.uint8)).crop((int(cx) - h, int(cy) - h, int(cx) + h, int(cy) + h)).resize((len(rhos) * 6, len(rhos) * 6), Image.NEAREST)
    row = Image.new('RGB', (72 * 6 + len(rhos) * 6 + 8, len(rhos) * 6), (40, 40, 40))
    row.paste(crop, (0, 0)); row.paste(im.convert('RGB'), (len(rhos) * 6 + 8, 0))
    rows.append(row)
W = max(r.width for r in rows); H = sum(r.height + 6 for r in rows)
sheet = Image.new('RGB', (W, H), (40, 40, 40)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 6
sheet.save(out)
np.save(out.replace('.png', '.npy'), np.array([m[0] for m in maps]))
np.save(out.replace('.png', '-bg.npy'), np.array([m[1] for m in maps]))
print('ok', sheet.size)
