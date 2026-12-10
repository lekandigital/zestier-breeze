"""fitshell.py: refit the shell's frost where it shows (its gaps and side bands, away from every rim), emulating the page:
  col = g(t)*blur6(wallpaper) + (1-g(t))*fill(t)      stops at fixed t, fills fixed, g free for t >= .1
  col = mix(col, C_k, a_k*exp(-|q_k|^2)) for the fixed top-band lights, then one free broad light
  col = mix(col, white, ea), ea = kL(t)*exp(-max(dL-uo,0)/12) + kR(t)*exp(-max(dR-uo,0)/9)   (edgeV stops, free)
Visible pixels: inside the shell by more than 9 px, outside the nested panels by more than 3 px, no flares.
Levenberg-Marquardt against the reference, RGB. Prints the stops, the light and edgeV for the page.
Options: --nolight (no free light), --gmin .5"""
import sys
import numpy as np
from PIL import Image, ImageFilter
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), float)
B6 = np.asarray(Image.open('background.png').convert('RGB').filter(ImageFilter.GaussianBlur(6)), float)
SX, SY, SW, SH, SR = 382.1, 24, 1104.1, 978.8, 31
UO = 1.08
TS = np.array([0, .07, .1, .2, .3, .45, .6, .75, .87, 1.0])
G0 = np.array([1, .73, .81, 1, 1, .82, .78, .95, .83, .85])
W_ = (240, 248, 255)
FILLS = np.array([(0, 0, 238), (100, 225, 230), W_, W_, W_, W_, W_, (0, 90, 200), (200, 230, 255), (200, 230, 255)], float)
LIGHTS = [(908.8, 36.9, 171, 52.1, 1, (255, 255, 255)), (334.4, -84.8, 699.3, 131.7, .891, (61, 250, 255)),
          (1481.5, 78.5, 28.8, 62.3, 1, (139, 179, 227)), (1247.4, 79.8, 193.5, 25.4, .358, (3, 65, 181))]
EVT = np.array([.05, .15, .25, .35, .45, .55, .75, .95])
EVL0 = np.array([.06, .05, .36, .67, .51, 0, 0, 0]); EVR0 = np.array([.04, .16, .29, .64, .48, .45, .41, .27])
NESTED = [(396.6, 95.6, 698, 163, 25), (396.5, 270.4, 697.9, 727.1, 23), (1108.3, 101.2, 358.3, 732.9, 27),
          (1108.2, 846.3, 358.5, 132.7, 24), (1045.04, 41.12, 350.6, 43.7, 21.85), (1411.75, 40.15, 47, 45.4, 22.7)]
def sdbox(px, py, x, y, w, h, r):
    r = min(r, w / 2, h / 2); qx = np.abs(px - x - w / 2) - w / 2 + r; qy = np.abs(py - y - h / 2) - h / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
yy, xx = np.mgrid[24:1003, 382:1487]; X = xx + .5; Y = yy + .5
m = sdbox(X, Y, SX, SY, SW, SH, SR) < -9
for n in NESTED: m &= sdbox(X, Y, *n) > 3
for (x0, y0, x1, y1) in ((875, 18, 995, 62), (1436, 16, 1490, 64)): m &= ~((X >= x0) & (X < x1) & (Y >= y0) & (Y < y1))
ys, xs = yy[m], xx[m]; px, py = xs + .5, ys + .5
t = np.clip((py - SY) / SH, 0, 1)
Bv = B6[ys, xs]; Rv = REF[ys, xs]
dL = px - SX; dR = SX + SW - px
u = -sdbox(px, py, SX, SY, SW, SH, SR)
sm = np.clip(u / UO, 0, 1); sm = sm * sm * (3 - 2 * sm)
hat = np.array([np.interp(t, TS, np.eye(len(TS))[k]) for k in range(len(TS))]).T
Ft = hat @ FILLS
hatE = np.array([np.interp(t, EVT, np.eye(len(EVT))[k]) for k in range(len(EVT))]).T
fixed_light = np.zeros((len(t), 3)); base_keep = np.ones(len(t))
NOL = '--nolight' in sys.argv
gmin = float(sys.argv[sys.argv.index('--gmin') + 1]) if '--gmin' in sys.argv else .3
FREE_G = [k for k in range(len(TS)) if TS[k] >= .1]
def unpack(p):
    g = G0.copy(); g[FREE_G] = p[:len(FREE_G)]; i = len(FREE_G)
    kL = p[i:i + 8]; kR = p[i + 8:i + 16]; i += 16
    L = None if NOL else p[i:i + 8]
    return g, kL, kR, L
def model(p):
    g, kL, kR, L = unpack(p)
    gt = hat @ g
    col = gt[:, None] * Bv + (1 - gt[:, None]) * Ft
    for (cx, cy, sx, sy, a, C) in LIGHTS:
        e = np.clip(a * np.exp(-(((px - cx) / sx) ** 2 + ((py - cy) / sy) ** 2)), 0, 1)[:, None]; col = col * (1 - e) + np.array(C) * e
    if L is not None:
        cx, cy, sx, sy, a = L[:5]; C = np.array([240, 248, 255]) if True else L[5:8]
        e = np.clip(a * np.exp(-(((px - cx) / sx) ** 2 + ((py - cy) / sy) ** 2)), 0, 1)[:, None]; col = col * (1 - e) + C * e
    ea = (hatE @ kL) * np.exp(-np.maximum(dL - UO, 0) / 12) + (hatE @ kR) * np.exp(-np.maximum(dR - UO, 0) / 9)
    ea = np.clip(ea, 0, 1)[:, None] * sm[:, None]
    return col * (1 - ea) + 255 * ea
p = np.concatenate([G0[FREE_G], EVL0, EVR0] + ([] if NOL else [np.array([700, 260, 600, 250, .1, 240, 248, 255.])]))
LO = np.concatenate([np.full(len(FREE_G), gmin), np.zeros(16)] + ([] if NOL else [np.array([382, -200, 50, 30, 0, 0, 0, 0.])]))
HI = np.concatenate([np.ones(len(FREE_G)), np.ones(16)] + ([] if NOL else [np.array([1487, 1100, 2000, 1500, 1, 255, 255, 255.])]))
def res(p): return (model(p) - Rv).ravel()
p = np.clip(p, LO, HI); r0 = res(p); c0 = (r0 ** 2).sum(); lam = 1.0
print('pixels %d  start rms %.2f' % (len(t), np.sqrt(c0 / r0.size)))
step = np.maximum(np.abs(p), 1) * 1e-4
for it in range(200):
    J = np.stack([(res(np.clip(p + e, LO, HI)) - res(np.clip(p - e, LO, HI))) / (2 * e.max()) for e in np.diag(step)], 1)
    A = J.T @ J; g_ = J.T @ r0; ok = False
    for _ in range(12):
        npar = np.clip(p - np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), g_), LO, HI); rn = res(npar); cn = (rn ** 2).sum()
        if cn < c0: dc = c0 - cn; p, r0, c0, lam, ok = npar, rn, cn, lam / 3, True; break
        lam *= 4
    if not ok or dc < 1e-6 * c0: break
g, kL, kR, L = unpack(p)
print('fit rms %.2f (%d iterations)' % (np.sqrt(c0 / r0.size), it + 1))
print('stops: [' + ', '.join('[%g, %.2f, [%d, %d, %d]]' % (TS[k], g[k], *FILLS[k]) for k in range(len(TS))) + ']')
print('edgeV: [' + ', '.join('[%g, %.2f, %.2f]' % (EVT[k], kL[k], kR[k]) for k in range(8)) + ']')
if L is not None: print('light: [%.1f, %.1f, %.1f, %.1f, %.3f, [240, 248, 255]]' % tuple(L[:5]))
# per region report
for name, (x0, x1, y0, y1) in {'vgap': (1097, 1106, 100, 995), 'cfgap': (420, 1070, 260, 269), 'rbgap': (1130, 1445, 837, 844),
                               'lband': (391, 394, 40, 990), 'rband': (1476, 1478, 100, 975)}.items():
    k = (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)
    if k.sum(): print('  %-6s n %5d  bias %s  rms %.1f' % (name, k.sum(), np.round((Rv[k] - model(p)[k]).mean(0), 1), np.sqrt(((Rv[k] - model(p)[k]) ** 2).mean())))
