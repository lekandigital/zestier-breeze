"""Fit elliptical lights inside one rounded rect: out = mix(base, C, clamp(a*exp(-|(p-c)/s|^2), 0, 1)) per light.
Base = the current page shot (lights already in it stay). Minimises RGB error against the reference over the
interior (inset by --inset px), excluding --excl boxes (x0,y0,x1,y1; e.g. the icon).
fitlight.py shot.png x y w h N  [--init cx,cy,sx,sy,a,r,g,b ...] [--inset 5] [--excl x0,y0,x1,y1 ...] [--amax 1] [--r radius]
Prints the lights as page entries [cx, cy, sx, sy, a, [r, g, b]] (stage px)."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
shot = a[0]; x, y, w, h = map(float, a[1:5]); N = int(a[5])
def opt(name, many=False):
    out = []
    i = 0
    while i < len(a):
        if a[i] == name:
            j = i + 1
            while j < len(a) and not a[j].startswith('--'): out.append(a[j]); j += 1
            i = j
        else: i += 1
    return out
inset = float(opt('--inset')[0]) if opt('--inset') else 5.0
amax = float(opt('--amax')[0]) if opt('--amax') else 1.0
excl = [tuple(map(float, e.split(','))) for e in opt('--excl')]
init = [list(map(float, e.split(','))) for e in opt('--init')]
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float) / 255
base = np.asarray(Image.open(shot).convert('RGB'), dtype=float) / 255
js, is_ = np.mgrid[int(y):int(np.ceil(y + h)), int(x):int(np.ceil(x + w))]
X = is_ + .5; Y = js + .5
r = float(opt('--r')[0]) if opt('--r') else min(w, h) / 2
cx, cy = x + w / 2, y + h / 2
qx = np.maximum(np.abs(X - cx) - (w / 2 - r), 0); qy = np.maximum(np.abs(Y - cy) - (h / 2 - r), 0)
sd = np.hypot(qx, qy) - r
m = sd < -inset
for e in excl: m &= ~((X >= e[0]) & (X <= e[2]) & (Y >= e[1]) & (Y <= e[3]))
B = base[js, is_][m]; R = ref[js, is_][m]; Xm = X[m]; Ym = Y[m]
print('pixels', m.sum(), 'rmse before', round(255 * np.sqrt(((B - R) ** 2).mean()), 2))
P = init[:N] + [[cx, y, w / 2, h / 2, .3, 1, 1, 1] for _ in range(N - len(init))]
P = [list(p) for p in P]
for p in P:
    if max(p[5:8]) > 1.5: p[5:8] = [v / 255 for v in p[5:8]]
def model(P):
    out = B.copy()
    for p in P:
        al = np.clip(p[4] * np.exp(-(((Xm - p[0]) / max(p[2], 1)) ** 2 + ((Ym - p[1]) / max(p[3], 1)) ** 2)), 0, 1)[:, None]
        out = out * (1 - al) + np.array(p[5:8]) * al
    return out
def loss(P): return ((model(P) - R) ** 2).sum()
L = loss(P)
steps = [[w / 8, h / 8, w / 8, h / 8, .1, .1, .1, .1] for _ in P]
for it in range(400):
    imp = False
    for k, p in enumerate(P):
        for i in range(8):
            for sg in (1, -1):
                q = [list(t) for t in P]; q[k][i] += sg * steps[k][i]
                if i >= 4: q[k][i] = min(max(q[k][i], 0), amax if i == 4 else 1)
                Lq = loss(q)
                if Lq < L: P, L, imp = q, Lq, True; break
    if not imp:
        steps = [[s * .5 for s in st] for st in steps]
        if max(max(st) for st in steps) < 1e-3: break
print('rmse after', round(255 * np.sqrt(L / B.size), 2))
for p in P: print(f'  [{p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f}, {p[3]:.1f}, {p[4]:.3f}, [{round(255*p[5])}, {round(255*p[6])}, {round(255*p[7])}]],')
