"""pillprof.py img x y w h r [angles...]: RGB profiles across a pill/rounded rect edge, u = depth inside the outer edge.
Straight sides T/B averaged over the middle 10-90% (excluding --excl box); caps sampled radially at given angles (deg, 0 = +x, 90 = +y down)."""
import sys, math
import numpy as np
from PIL import Image
a = sys.argv[1:]
img = np.asarray(Image.open(a[0]).convert('RGB'), dtype=float)
x, y, w, h, r = map(float, a[1:6])
angs = [float(v) for v in a[6:]] or [180, 135, 225, 0, 45, 315]
def bil(px, py):
    x0, y0 = int(math.floor(px - .5)), int(math.floor(py - .5)); fx, fy = px - .5 - x0, py - .5 - y0
    c = img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy
    return c
us = np.arange(-3, 10.01, .5)
def show(name, rows):
    print(name, ' '.join('%5.1f' % u for u in us))
    for ch, k in (('R', 0), ('G', 1), ('B', 2)):
        print('  ' + ch, ' '.join('%5d' % v for v in rows[:, k]))
# T and B: average over x in middle
xs = np.arange(x + r + 4, x + w - r - 4, 1.0) + .5
xs = [v for v in xs if not (130 <= v <= 185)]  # skip the feather column
for side in 'TB':
    rows = []
    for u in us:
        py = y + u if side == 'T' else y + h - u
        rows.append(np.mean([bil(px, py) for px in xs], axis=0))
    show(side, np.array(rows))
cyl, cyr, cy = x + r, x + w - r, y + h / 2
for an in angs:
    th = math.radians(an); cx = cyl if math.cos(th) < 0 or an in (90, 270) else cyr
    if 90 < an < 270: cx = cyl
    else: cx = cyr
    rows = []
    for u in us:
        rr = r - u
        rows.append(bil(cx + rr * math.cos(th), cy + rr * math.sin(th)))
    show('cap%d' % an, np.array(rows))
