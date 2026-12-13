"""fittopband.py: refit the shell's top band (frost stops at t=0 and t=.07 plus its three lights) against the reference,
emulating the page's frost (Gaussian sigma 6 over the wallpaper) and light mixing in Python on the band's visible pixels
(y 33-95; the pill, gear, flares and star excluded). Levenberg-Marquardt, RGB. Prints the stops and lights."""
import numpy as np
from PIL import Image, ImageFilter
R = np.asarray(Image.open('targets/reference.png').convert('RGB'), float)
B6 = np.asarray(Image.open('background.png').convert('RGB').filter(ImageFilter.GaussianBlur(6)), float)
Y, H = 24, 978.8
yy, xx = np.mgrid[33:95, 400:1475]
keep = np.ones(yy.shape, bool)
for (x0, y0, x1, y1) in ((1042, 38, 1399, 88), (1409, 37, 1462, 89), (880, 20, 990, 60), (1440, 18, 1490, 60)):
    keep &= ~((xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1))
ys, xs = yy[keep], xx[keep]; t = (ys + .5 - Y) / H; Bv = B6[ys, xs]; Rv = R[ys, xs]
w = np.clip(t / .07, 0, 1)                       # stop 0 -> stop .07
p0 = np.array([1, 0, 0, 255, .76, 98, 215, 227,
               905.9, 37, 169.5, 51.9, 1, 255, 254, 255,
               326.8, -83.8, 679.1, 133.4, .887, 57, 249, 255,
               1481.5, 78.5, 28.8, 62.3, 1, 139, 179, 227,
               1250, 60, 200, 40, .3, 0, 70, 170], float)
NL = 4
LO = np.array([.3, 0, 0, 0, .3, 0, 0, 0] + [300, -300, 5, 5, 0, 0, 0, 0] * NL, float)
HI = np.array([1, 255, 255, 255, 1, 255, 255, 255] + [1700, 200, 2000, 400, 1, 255, 255, 255] * NL, float)
import sys
if '--fix3' in sys.argv:   # keep the third light (under the gear, fitted with the gear) as it is
    LO[24:32] = p0[24:32]; HI[24:32] = p0[24:32]
def model(p):
    g = (1 - w) * p[0] + w * p[4]; F = (1 - w)[:, None] * p[1:4] + w[:, None] * p[5:8]
    col = g[:, None] * Bv + (1 - g[:, None]) * F
    for k in range(NL):
        cx, cy, sx, sy, a = p[8 + 8 * k: 13 + 8 * k]; C = p[13 + 8 * k: 16 + 8 * k]
        e = np.clip(a * np.exp(-(((xs + .5 - cx) / sx) ** 2 + ((ys + .5 - cy) / sy) ** 2)), 0, 1)[:, None]
        col = col * (1 - e) + C * e
    return col
def res(p): return (model(p) - Rv).ravel()
p = np.clip(p0, LO, HI); r0 = res(p); c0 = (r0 ** 2).sum(); lam = 1
print('start rms %.2f' % np.sqrt(c0 / r0.size))
scale = np.maximum(np.abs(p), 1) * 1e-4
if '--fix3' in sys.argv: scale[24:32] = 1e-12
for it in range(150):
    J = np.stack([(res(np.clip(p + e, LO, HI)) - res(np.clip(p - e, LO, HI))) / (2 * e.max()) for e in np.diag(scale)], 1)
    A = J.T @ J; g_ = J.T @ r0; ok = False
    for _ in range(12):
        npar = np.clip(p - np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), g_), LO, HI); rn = res(npar); cn = (rn ** 2).sum()
        if cn < c0: dc = c0 - cn; p, r0, c0, lam, ok = npar, rn, cn, lam / 3, True; break
        lam *= 4
    if not ok or dc < 1e-6 * c0: break
print('fit rms %.2f (%d iterations)' % (np.sqrt(c0 / r0.size), it + 1))
print('stops: [0, %.2f, [%d, %d, %d]], [.07, %.2f, [%d, %d, %d]]' % (p[0], *np.round(p[1:4]), p[4], *np.round(p[5:8])))
for k in range(NL):
    q = p[8 + 8 * k: 16 + 8 * k]
    print('  [%.1f, %.1f, %.1f, %.1f, %.3f, [%d, %d, %d]],' % (*q[:5], *np.round(q[5:])))
