"""Fit one parametric water-drop look to the reference drops (shared template, per-drop centre/radius).
Background under each drop = the page rendered with ?drops=0, offset-calibrated on a ring outside the drop.
dropfit.py ref.png nodrops.png cx,cy,r[,weight] ...   (stage / CSS px; pixel i covers [i, i+1])
Model: out = mix(mix(bg, Cd, K), white, W)
  W = sum of 4 Gaussian spots + top/bottom crescent bands (rho ~ rb) + thin inner ring + veil
  K = dark outline ring at rho 1 (angular cosine weight) + interior tint (uniform + upper-half)"""
import sys, json, os
import numpy as np
from PIL import Image

ref = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=np.float64) / 255
bgi = np.asarray(Image.open(sys.argv[2]).convert('RGB'), dtype=np.float64) / 255
drops = []
for a in sys.argv[3:]:
    v = list(map(float, a.split(','))); drops.append(v + [1.0] * (4 - len(v)))

data = []
for cx, cy, r, wgt in drops:
    h = int(np.ceil(r * 1.45)) + 1
    x0, y0 = int(cx) - h, int(cy) - h
    js, is_ = np.mgrid[max(y0, 0):min(y0 + 2 * h + 1, ref.shape[0]), max(x0, 0):min(x0 + 2 * h + 1, ref.shape[1])]
    P = ref[js, is_]; B = bgi[js, is_]
    X = is_ + 0.5; Y = js + 0.5
    d = np.hypot(X - cx, Y - cy) / r
    ring = (d >= 1.22) & (d <= 1.42)
    B = B + (P[ring] - B[ring]).mean(0)
    data.append(dict(P=P, B=B, X=X, Y=Y, w=wgt / (d <= 1.3).sum()))

NAMES = ['s1x', 's1y', 's1s', 's1a', 's2x', 's2y', 's2s', 's2a', 's3x', 's3y', 's3s', 's3a', 's4x', 's4y', 's4s', 's4a',
         'bt', 'bb', 'rb', 'wb', 'kt', 'kb',          # crescent amps (top, bottom), radius, width, angular sharpness top/bottom
         'rw', 'rwr', 'rww', 'rwc', 'rwang',          # inner white ring amp, radius, width, cosine weight, angle of max
         'lg',                                        # glow in the lower half (caustic)
         'veil0', 'veil1',                            # white veil: centre, at rho .7
         'kr', 'kw', 'kc', 'kang',                    # dark ring amp, width, cosine weight, angle of max (deg)
         'k0', 'ktop',                                # interior tint uniform, upper-half
         'cdr', 'cdg', 'cdb']                         # dark colour
P0 = dict(s1x=.25, s1y=-.66, s1s=.12, s1a=.9, s2x=-.42, s2y=-.62, s2s=.08, s2a=.4, s3x=-.4, s3y=.6, s3s=.1, s3a=.7,
          s4x=.32, s4y=.6, s4s=.08, s4a=.35, bt=.25, bb=.3, rb=.74, wb=.12, kt=2.0, kb=2.0,
          rw=.15, rwr=.92, rww=.04, rwc=.5, rwang=45, lg=.1, veil0=.0, veil1=.1, kr=.5, kw=.07, kc=.3, kang=180, k0=.1, ktop=.15,
          cdr=0, cdg=.35, cdb=.78)

def model(p, X, Y, cx, cy, r, B):
    qx = (X - cx) / r; qy = (Y - cy) / r; rho = np.hypot(qx, qy); th = np.arctan2(qy, qx)
    cov = np.clip((1 - rho) * r + 0.5, 0, 1)
    W = np.zeros_like(rho)
    for k in '1234':
        sx, sy, ss, sa = p['s%sx' % k], p['s%sy' % k], max(p['s%ss' % k], .02), p['s%sa' % k]
        W += sa * np.exp(-((qx - sx) ** 2 + (qy - sy) ** 2) / (2 * ss * ss))
    band = np.exp(-((rho - p['rb']) / max(p['wb'], .02)) ** 2)
    W += p['bt'] * band * np.exp(p['kt'] * (np.cos(th + np.pi / 2) - 1))     # centred on straight up
    W += p['bb'] * band * np.exp(p['kb'] * (np.cos(th - np.pi / 2) - 1))     # centred on straight down
    W += p['rw'] * np.exp(-((rho - p['rwr']) / max(p['rww'], .02)) ** 2) * np.clip(1 + p['rwc'] * np.cos(th - np.radians(p['rwang'])), 0, 2)
    W += p['lg'] * np.clip(qy, 0, 1) * np.clip((0.9 - rho) / 0.15, 0, 1)
    W += p['veil0'] + (p['veil1'] - p['veil0']) * np.clip(rho / .7, 0, 1) ** 2
    W = np.clip(W, 0, 1) * cov
    ka = np.radians(p['kang'])
    K = p['kr'] * np.exp(-((rho - 1) / max(p['kw'], .02)) ** 2) * np.clip(1 + p['kc'] * np.cos(th - ka), 0, 2)
    K += cov * (p['k0'] + p['ktop'] * np.clip(-qy, 0, 1))
    K = np.clip(K, 0, 1)
    Cd = np.array([p['cdr'], p['cdg'], p['cdb']])
    out = B * (1 - K[..., None]) + Cd * K[..., None]
    return out * (1 - W[..., None]) + W[..., None]

def loss(p, geo):
    L = 0.0
    for D, (cx, cy, r) in zip(data, geo):
        e = model(p, D['X'], D['Y'], cx, cy, r, D['B']) - D['P']
        L += D['w'] * (e * e).sum()
    return L

geo = [list(d[:3]) for d in drops]
p = dict(P0)
if os.environ.get('INIT'): p.update(json.load(open(os.environ['INIT']))['params'])
FIX = dict((kv.split('=')[0], float(kv.split('=')[1])) for kv in os.environ.get('FIX', '').split(',') if kv)
p.update(FIX)
steps = dict((k, .05) for k in NAMES)
for k in ('kang', 'rwang'): steps[k] = 20
for k in ('kt', 'kb'): steps[k] = .5
L = loss(p, geo)
print('start loss', L)
gstep = [[.3, .3, .3] for _ in geo]
import os
NIT = int(os.environ.get('NIT', 60))
for it in range(NIT):
    improved = False
    for k in NAMES:
        if k in FIX: continue
        for sgn in (1, -1):
            q = dict(p); q[k] = p[k] + sgn * steps[k]
            if k.endswith('a') or k in ('bt', 'bb', 'rw', 'kr', 'k0', 'ktop', 'veil0', 'veil1', 'lg'): q[k] = max(q[k], 0)
            if k.startswith('cd'): q[k] = min(max(q[k], 0), 1)
            Lq = loss(q, geo)
            if Lq < L: p, L, improved = q, Lq, True; break
    for i in range(len(geo)):
        for c in range(3):
            for sgn in (1, -1):
                g2 = [list(g) for g in geo]; g2[i][c] += sgn * gstep[i][c]
                Lq = loss(p, g2)
                if Lq < L: geo, L, improved = g2, Lq, True; break
    if not improved:
        for k in steps: steps[k] *= .5
        for g in gstep: g[:] = [s * .5 for s in g]
    if it % 10 == 9: print('it', it + 1, 'loss', round(L, 5))
print('final loss', L)
print(json.dumps({k: round(v, 3) for k, v in p.items()}))
for g, d in zip(geo, drops): print('drop', [round(v, 2) for v in g], 'was', d[:3])
# per-drop RMSE before/after (in 0-255), and with no drop at all
for D, g in zip(data, geo):
    m = np.hypot(D['X'] - g[0], D['Y'] - g[1]) <= g[2] * 1.1
    e1 = (model(p, D['X'], D['Y'], *g, D['B']) - D['P'])[m]; e0 = (D['B'] - D['P'])[m]
    print(f'  rmse model {255*np.sqrt((e1**2).mean()):.1f}  no-drop {255*np.sqrt((e0**2).mean()):.1f}')
json.dump(dict(params=p, geo=geo), open(os.environ.get('OUT', 'analysis/dropfit.json'), 'w'), indent=1)
