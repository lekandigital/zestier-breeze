"""Icon ink comparison: for each icon box, local background = median of the box border; ink = bg - lum (dark strokes)
or lum - bg (light glyphs). Prints bbox (ink > thr), ink mass and centroid for the reference and the render.
  python3 -I tools/icons_measure.py [shots/full.png] [group]"""
import sys, json
import numpy as np
from PIL import Image
ROOT = __file__.rsplit('/tools/', 1)[0]
R = np.asarray(Image.open(ROOT + '/reference/reference-full.png').convert('RGB')).astype(float)
M = np.asarray(Image.open(ROOT + '/' + (sys.argv[1] if len(sys.argv) > 1 else 'shots/full.png')).convert('RGB')).astype(float)
L = lambda I: I @ [0.299, 0.587, 0.114]
LR, LM = L(R), L(M)
GROUPS = {
  # name: (list of (cx, cy), half-size, sign)  sign -1 = dark strokes on light glass, +1 = light glyph
  'composer': ([(519.5, 213.5), (569, 213.5), (620, 213.5), (669, 213.5), (719, 213.5), (767.5, 213.5)], 14, -1),
}
def one(Lx, cx, cy, h, sgn, thr):
    x0, y0, x1, y1 = int(round(cx - h)), int(round(cy - h)), int(round(cx + h)), int(round(cy + h))
    a = Lx[y0:y1, x0:x1]
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border)
    ink = np.clip(sgn * (a - bg), 0, None)
    m = ink > thr
    if not m.any(): return None
    ys, xs = np.nonzero(m)
    tot = ink.sum()
    gy, gx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    return dict(bg=round(bg), bbox=(x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max()),
                w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1), mass=round(tot), px=int(m.sum()),
                c=(round(x0 + (ink * gx).sum() / tot, 2), round(y0 + (ink * gy).sum() / tot, 2)))
if __name__ == '__main__':
    g = sys.argv[2] if len(sys.argv) > 2 else 'composer'
    pts, h, sgn = GROUPS[g]
    for cx, cy in pts:
        r, m = one(LR, cx, cy, h, sgn, 40), one(LM, cx, cy, h, sgn, 40)
        print((cx, cy))
        print('  ref', r)
        print('  me ', m)
