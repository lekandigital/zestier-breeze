import sys, json, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
import fit as F
name, fitjson = sys.argv[1], sys.argv[2]
shot = sys.argv[3] if len(sys.argv) > 3 else 'shots/full.png'
d = json.load(open(fitjson)); rect = d['rect']
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)
me = np.asarray(Image.open(shot).convert('RGB')).astype(float)
B = json.load(open('tools/boxes.json'))
x, y, w, h, r = rect
x0, y0, x1, y1 = int(np.floor(x)) - 5, int(np.floor(y)) - 5, int(np.ceil(x + w)) + 5, int(np.ceil(y + h)) + 5
ys, xs = np.mgrid[y0:y1, x0:x1]; ys = ys.ravel(); xs = xs.ravel()
sd, *_ = F.sd_rr(xs + 0.5, ys + 0.5, rect)
m = sd < 4.0
for c in B['content']:
    cx, cy, cw, ch = c['rect']
    m &= ~((xs >= cx - 3) & (xs < cx + cw + 3) & (ys >= cy - 3) & (ys < cy + ch + 3))
for a0, b0, a1, b1 in [tuple(map(int, b)) for b in (sys.argv[4].split(',') if len(sys.argv) > 4 else [])] and [] or []:
    pass
bx = [(1449, 8, 1496, 56)] if name == 'gear' else []
for a0, b0, a1, b1 in bx:
    m &= ~((xs >= a0) & (xs < a1) & (ys >= b0) & (ys < b1))
s = -sd
err = np.abs(me[ys, xs] - ref[ys, xs]).mean(1)
zones = {"outside": s < 0, "rim0-3": (s >= 0) & (s < 3), "rim3-12": (s >= 3) & (s < 12), "body": s >= 12}
print(name, 'render zone MAE', {k: round(float(err[z & m].mean()), 2) for k, z in zones.items() if np.any(z & m)}, 'fit said', d['zone_mae'])
