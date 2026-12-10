"""Fit a pill/panel edge profile per side against the reference, with the shot's interior as the base.
fitrim.py shot.png name x y w h r  (stage px, outer edge; r corner radius, 99 = pill)
Model across the edge (u = depth inside, px): base(u) = shot interior at u = 6 (flat), outside = shot at u=-4;
  col = mix(base, white, aO*exp(-((u-uo)/wo)^2)); col = mix(col, white, aI*exp(-((u-ui)/wi)^2));
  col = mix(col, dark, k*exp(-((u+uk)/wk)^2))   (outside shadow; dark = (0, 30, 90))
Shared: uo, wo, ui, wi, uk, wk. Per side: aO, aI, k. Prints values for the page."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from polar import bilinear
shot = sys.argv[1]; name = sys.argv[2]; x, y, w, h, R = map(float, sys.argv[3:8])
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float) / 255
me = np.asarray(Image.open(shot).convert('RGB'), dtype=float) / 255
us = np.arange(-5, 8.01, 0.5)
r = min(R, w / 2, h / 2)
sides = {}
# sample lines perpendicular to straight parts of each side (CSS coords -> index: -0.5)
def prof(img, px, py, nx, ny):
    xs = px - nx * us - .5; ys = py - ny * us - .5          # u inside = against the outward normal
    return bilinear(img, xs, ys)
pos = dict(T=[(x + r + t * (w - 2 * r), y, 0, -1) for t in np.linspace(.1, .9, 9)],
           B=[(x + r + t * (w - 2 * r), y + h, 0, 1) for t in np.linspace(.1, .9, 9)],
           L=[(x, y + h / 2 + t, -1, 0) for t in (-2, 0, 2)] if h - 2 * r < 4 else [(x, y + r + t * (h - 2 * r), -1, 0) for t in np.linspace(.1, .9, 5)],
           R=[(x + w, y + h / 2 + t, 1, 0) for t in (-2, 0, 2)] if h - 2 * r < 4 else [(x + w, y + r + t * (h - 2 * r), 1, 0) for t in np.linspace(.1, .9, 5)])
data = {}
for s, pl in pos.items():
    Rr = np.mean([prof(ref, *p) for p in pl], axis=0); Mm = np.mean([prof(me, *p) for p in pl], axis=0)
    data[s] = (Rr, Mm)
dark = np.array([0, 30, 90]) / 255
def model(par, s, Mm):
    uo, wo, ui, wi, uk, wk = par['g']; aO, aI, k = par[s]
    inside = Mm[us >= 6].mean(0) if False else Mm[np.argmin(np.abs(us - 6))]
    outside = Mm[0]
    base = np.where((us >= 0)[:, None], inside[None], outside[None])
    # smooth step over the edge (1 px)
    t = np.clip(us + .5, 0, 1)[:, None]; base = outside[None] * (1 - t) + inside[None] * t
    # interior keeps the shot's own gradient beyond u=6
    base[us > 6] = Mm[us > 6]
    c = base
    a = np.clip(aO * np.exp(-((us - uo) / wo) ** 2), 0, 1)[:, None]; c = c * (1 - a) + a
    a = np.clip(aI * np.exp(-((us - ui) / wi) ** 2), 0, 1)[:, None]; c = c * (1 - a) + a
    a = np.clip(k * np.exp(-((us + uk) / wk) ** 2), 0, 1)[:, None]; c = c * (1 - a) + dark * a
    return c
par = dict(g=[1.0, .7, 3.0, .7, 2.0, 1.5], T=[.8, .3, .1], B=[.5, .2, .2], L=[.6, .1, .1], R=[.5, .1, .1])
def loss(par):
    return sum(((model(par, s, data[s][1]) - data[s][0]) ** 2).sum() for s in data)
L = loss(par); st = dict(g=[.2] * 6, T=[.1] * 3, B=[.1] * 3, L=[.1] * 3, R=[.1] * 3)
for it in range(300):
    imp = False
    for k in par:
        for i in range(len(par[k])):
            for sg in (1, -1):
                q = {kk: list(v) for kk, v in par.items()}; q[k][i] += sg * st[k][i]
                if k != 'g': q[k][i] = min(max(q[k][i], 0), 1)
                else: q[k][i] = max(q[k][i], .3 if i in (1, 3, 5) else -2)
                Lq = loss(q)
                if Lq < L: par, L, imp = q, Lq, True; break
    if not imp:
        st = {k: [v * .5 for v in vv] for k, vv in st.items()}
        if max(max(v) for v in st.values()) < 1e-3: break
print(name, 'shared uo %.2f wo %.2f ui %.2f wi %.2f | shadow at -%.2f width %.2f' % tuple(par['g']))
for s in 'TRBL': print(f'  {s}: aO {par[s][0]:.2f} aI {par[s][1]:.2f} shadow {par[s][2]:.2f}')
for s in 'TRBL':
    Rr, Mm = data[s]; Fm = model(par, s, Mm)
    print(f'  {s} G ref  ' + ' '.join(f'{255*v:4.0f}' for v in Rr[::2, 1]))
    print(f'  {s} G fit  ' + ' '.join(f'{255*v:4.0f}' for v in Fm[::2, 1]))
print('  u        ' + ' '.join(f'{u:4.0f}' for u in us[::2]))
