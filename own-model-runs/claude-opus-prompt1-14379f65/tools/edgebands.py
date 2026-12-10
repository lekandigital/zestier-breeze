"""Edge-glow amplitude per height band (left/right sides) with a fixed decay length, from a shot WITHOUT edge glow.
edgebands.py shot.png x y w h Lleft Lright [--bands 10] [--umin 9] [--umax 50]
Prints t, A_left, A_right (white alpha at the rim depth u0=1.4, least squares on u in [umin, umax])."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
shot = a[0]; X, Y, W, H, LL, LR = map(float, a[1:7])
def opt(k, d): return a[a.index(k) + 1] if k in a else d
nb, umin, umax = int(opt('--bands', 10)), float(opt('--umin', 9)), float(opt('--umax', 50))
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)
me = np.asarray(Image.open(shot).convert('RGB'), dtype=float)
us = np.arange(umin, umax + .1, 1.0)
for b in range(nb):
    t0, t1 = b / nb, (b + 1) / nb
    ys = np.arange(Y + t0 * H, Y + t1 * H, 2).astype(int)
    ys = ys[(ys > Y + 30) & (ys < Y + H - 30)]
    if len(ys) == 0: continue
    out = []
    for side, Ls in (('L', LL), ('R', LR)):
        p = []
        for u in us:
            x = int(X + u) if side == 'L' else int(X + W - u)
            rr = ref[ys, x]; mm = me[ys, x]
            p.append(((rr - mm) / np.maximum(255 - mm, 1)).mean())
        p = np.array(p); e = np.exp(-(us - 1.4) / Ls)
        A = (p * e).sum() / (e * e).sum()
        out.append(A)
    print(f't {0.5*(t0+t1):.2f} (y {Y+t0*H:.0f}-{Y+t1*H:.0f}): A_L {out[0]:+.2f}  A_R {out[1]:+.2f}')
