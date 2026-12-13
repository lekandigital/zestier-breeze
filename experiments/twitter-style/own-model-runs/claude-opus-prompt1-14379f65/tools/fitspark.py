"""fitspark.py shot.png x y [--half 16] [--nr 4] [--init coreS,coreA,haloS,haloA,ang,len,wid,rayA]
Fit one white sparkle (the page's flare model: core Gaussian + round halo + nr rays at ang + k*360/nr, each
exp(-along/len) * exp(-perp^2/(2 wid^2))) over the current shot, against the reference, in a (2*half+1)^2 window.
The shot must not already contain this sparkle. Prints a FLARES row (stage px)."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
shot = a[0]; X0, Y0 = float(a[1]), float(a[2])
def opt(n, d):
    return a[a.index(n) + 1] if n in a else d
half = int(opt('--half', 16)); nr = int(opt('--nr', 4))
p = [X0, Y0] + [float(v) for v in opt('--init', '1.3,.8,3,.25,0,4,.8,.2').split(',')]
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float) / 255
base = np.asarray(Image.open(shot).convert('RGB'), dtype=float) / 255
cx, cy = int(round(X0)), int(round(Y0))
js, is_ = np.mgrid[cy - half:cy + half + 1, cx - half:cx + half + 1]
Xp = is_ + .5; Yp = js + .5
Bw = base[js, is_]; Rw = ref[js, is_]
def alpha(q):
    x, y, cs, ca, hs, ha, ang, ln, wd, ra = q
    dx = Xp - x; dy = Yp - y
    A = ca * np.exp(-.5 * (dx * dx + dy * dy) / max(cs, .2) ** 2) + ha * np.exp(-.5 * (dx * dx + dy * dy) / max(hs, .2) ** 2)
    for k in range(nr):
        th = np.radians(ang + k * 360 / nr); ux, uy = np.cos(th), np.sin(th)
        al = dx * ux + dy * uy; pe = dx * uy - dy * ux
        A = A + np.where(al > 0, ra * np.exp(-al / max(ln, .3)) * np.exp(-.5 * pe * pe / max(wd, .2) ** 2), 0)
    return np.clip(A, 0, 1)
def err(q):
    A = alpha(q)[..., None]
    o = Bw * (1 - A) + A
    return float(((o - Rw) ** 2).mean())
step = [.5, .5, .3, .1, .5, .05, 10, 1, .2, .05]
lo = [X0 - 4, Y0 - 4, .3, 0, .5, 0, -360, .5, .3, 0]; hi = [X0 + 4, Y0 + 4, 6, 1, 15, 1, 360, 30, 4, 1]
e = err(p); e0 = err([X0, Y0, 1, 0, 1, 0, 0, 1, 1, 0])
for it in range(60):
    imp = False
    for k in range(len(p)):
        for s in (step[k], -step[k]):
            q = list(p); q[k] = min(max(q[k] + s, lo[k]), hi[k])
            eq = err(q)
            if eq < e: p, e, imp = q, eq, True
    if not imp:
        step = [s / 2 for s in step]
        if max(step[:2]) < .02: break
print('rmse without', round(255 * np.sqrt(e0), 2), 'with', round(255 * np.sqrt(e), 2))
x, y, cs, ca, hs, ha, ang, ln, wd, ra = p
print('  [%.1f, %.1f, %.2f, %.2f, %.1f, %.1f, %.2f, %d, %.0f, %.1f, %.2f, %.2f],' % (x, y, cs, ca, hs, hs, ha, nr, ang % 360, ln, wd, ra))
