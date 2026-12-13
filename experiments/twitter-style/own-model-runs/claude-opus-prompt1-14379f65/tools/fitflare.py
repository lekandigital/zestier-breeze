"""fitflare.py noflares.png x0 y0 x1 y1 cx cy ang1,ang2,... [--excl x0,y0,x1,y1 ...] [--circ cx,cy,r ...] [--ring cx,cy,r0,r1 ...] [--keep cx,cy,r ...] [--panel x,y,w,h,r ...] [--fixang] [--rgb] [--colour] [--init0 coreS,coreA,haloX,haloY,haloA] [--wmax px] [--lmax px]
Fit one white flare (the page model: core Gaussian + elliptical halo + free rays, each ray
A*exp(-along/len)*exp(-perp^2/(2 w^2)) for along > 0) to the reference's white alpha over a flare-free shot.
alpha* = sum_c (ref - base)(255 - base) / sum_c (255 - base)^2 per pixel; Huber loss; boxes/circles excluded.
Prints FLARES rows (stage px): the first row carries the core, halo and first ray, the rest one ray each."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
shot = a[0]; x0, y0, x1, y1 = map(int, a[1:5]); CX, CY = float(a[5]), float(a[6]); angs = [float(v) for v in a[7].split(',')]
def many(n):
    out = []
    if n in a:
        i = a.index(n) + 1
        while i < len(a) and not a[i].startswith('--'): out.append(tuple(map(float, a[i].split(',')))); i += 1
    return out
excl = many('--excl'); circ = many('--circ')
R = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)[y0:y1, x0:x1]
B = np.asarray(Image.open(shot).convert('RGB'), dtype=float)[y0:y1, x0:x1]
w = 255 - B
T = ((R - B) * w).sum(2) / np.maximum((w * w).sum(2), 1)
js, is_ = np.mgrid[y0:y1, x0:x1]; X = is_ + .5; Y = js + .5
M = np.ones(T.shape, bool)
for e in excl: M &= ~((X >= e[0]) & (X <= e[2]) & (Y >= e[1]) & (Y <= e[3]))
for c in circ: M &= np.hypot(X - c[0], Y - c[1]) > c[2]
for c in many('--ring'): M &= ~((np.hypot(X - c[0], Y - c[1]) > c[2]) & (np.hypot(X - c[0], Y - c[1]) < c[3]))
for c in many('--panel'):   # exclude a panel's interior (rounded rect x, y, w, h, r; 3 px inside its edge)
    px, py, pw, ph, pr = c
    qx = np.maximum(np.abs(X - px - pw / 2) - (pw / 2 - pr), 0); qy = np.maximum(np.abs(Y - py - ph / 2) - (ph / 2 - pr), 0)
    M &= ~(np.hypot(qx, qy) - pr < -3)
for c in many('--keep'): M |= np.hypot(X - c[0], Y - c[1]) < c[2]
Wt = np.minimum((w * w).sum(2) / (3 * 60 ** 2), 1)    # trust pixels whose base is not already near white
COL = '--colour' in a   # halo + rays mix toward a fitted colour (the core stays white); implies --rgb
NP = 7 + 4 * len(angs)
def glow(p):
    cx, cy, cs, ca, hx, hy, ha = p[:7]
    dx = X - cx; dy = Y - cy
    A = ha * np.exp(-.5 * ((dx / max(hx, .3)) ** 2 + (dy / max(hy, .3)) ** 2))
    for k in range(len(angs)):
        ang, ln, wd, ra = p[7 + 4 * k:11 + 4 * k]
        th = np.radians(ang); ux, uy = np.cos(th), np.sin(th)
        al = dx * ux + dy * uy; pe = dx * uy - dy * ux
        A = A + np.where(al > 0, ra * np.exp(-al / max(ln, .5)) * np.exp(-.5 * pe * pe / max(wd, .3) ** 2), 0)
    return np.clip(A, 0, 1), np.clip(ca * np.exp(-.5 * (dx * dx + dy * dy) / max(cs, .3) ** 2), 0, 1)
def model(p):
    cx, cy, cs, ca, hx, hy, ha = p[:7]
    dx = X - cx; dy = Y - cy
    A = ca * np.exp(-.5 * (dx * dx + dy * dy) / max(cs, .3) ** 2) + ha * np.exp(-.5 * ((dx / max(hx, .3)) ** 2 + (dy / max(hy, .3)) ** 2))
    for k in range(len(angs)):
        ang, ln, wd, ra = p[7 + 4 * k:11 + 4 * k]
        th = np.radians(ang); ux, uy = np.cos(th), np.sin(th)
        al = dx * ux + dy * uy; pe = dx * uy - dy * ux
        A = A + np.where(al > 0, ra * np.exp(-al / max(ln, .5)) * np.exp(-.5 * pe * pe / max(wd, .3) ** 2), 0)
    return np.clip(A, 0, 1)
RGB = '--rgb' in a or COL   # fit in colour (L2 on mix(base, white, alpha) vs the reference) instead of on alpha
def err(p):
    if COL:
        G, Cc = glow(p); C = np.array(p[NP:NP + 3])
        o = B * (1 - G[..., None]) + C * G[..., None]
        o = o * (1 - Cc[..., None]) + 255 * Cc[..., None]
        return float((((o - R) ** 2).sum(2))[M].mean())
    if RGB:
        A = model(p)[..., None]
        return float((((B * (1 - A) + 255 * A - R) ** 2).sum(2))[M].mean())
    r = (model(p) - T)[M]; d = .1
    h = np.where(np.abs(r) < d, .5 * r * r, d * (np.abs(r) - .5 * d))
    return float((h * Wt[M]).mean())
p = [CX, CY] + ([float(v) for v in a[a.index('--init0') + 1].split(',')] if '--init0' in a else [3, .8, 10, 10, .3])
for g in angs: p += [g, 20, 1.5, .3]
step = [.5, .5, .5, .1, 2, 2, .05] + [4, 4, .3, .05] * len(angs)
lo = [CX - 6, CY - 6, .5, 0, 1, 1, 0] + [-400, 1, .3, 0] * len(angs)
WMAX = float(a[a.index('--wmax') + 1]) if '--wmax' in a else 8    # widest ray (px)
LMAX = float(a[a.index('--lmax') + 1]) if '--lmax' in a else 120  # longest ray decay length (px)
hi = [CX + 6, CY + 6, 15, 1, 60, 60, 1] + [400, LMAX, WMAX, 1] * len(angs)
if COL: p += [255, 220, 240]; step += [8, 8, 8]; lo += [0, 0, 0]; hi += [255, 255, 255]
if '--fixang' in a:   # angles may move at most 12 degrees
    for k, g in enumerate(angs): lo[7 + 4 * k] = g - 12; hi[7 + 4 * k] = g + 12
e = err(p); e0 = float((np.minimum(np.abs(T[M]), .1) ** 2).mean())
for it in range(200):
    imp = False
    for k in range(len(p)):
        for s in (step[k], -step[k]):
            q = list(p); q[k] = min(max(q[k] + s, lo[k]), hi[k]); eq = err(q)
            if eq < e: p, e, imp = q, eq, True
    if not imp:
        step = [s / 2 for s in step]
        if max(step) < .01: break
print('final err', round(e, 3))
r = (model(p) - T)[M]
c = lambda v: round(float(np.sqrt((np.clip(v, -.5, .5) ** 2).mean())), 3)
print('pixels', int(M.sum()), 'alpha rms resid (clipped)', c(r), 'without flare', c(T[M]))
cx, cy, cs, ca, hx, hy, ha = p[:7]
if COL: print('glow colour', [round(v) for v in p[NP:NP + 3]])
for k in range(len(angs)):
    ang, ln, wd, ra = p[7 + 4 * k:11 + 4 * k]
    if k == 0: print('  [%.1f, %.1f, %.2f, %.2f, %.1f, %.1f, %.2f, 1, %.0f, %.1f, %.2f, %.2f],' % (cx, cy, cs, ca, hx, hy, ha, ang, ln, wd, ra))
    else: print('  [%.1f, %.1f, 0, 0, 0, 0, 0, 1, %.0f, %.1f, %.2f, %.2f],' % (cx, cy, ang, ln, wd, ra))
np.save(shot.rsplit('/', 1)[0] + '/flarefit.npy', np.stack([T, model(p)]))
