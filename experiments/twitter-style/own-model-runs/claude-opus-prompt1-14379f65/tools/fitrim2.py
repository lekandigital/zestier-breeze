"""fitrim2.py norim.png panel [options]
Fit a panel's line stack against the reference, side by side, on a shot rendered with ?norim=<panel>
(frost, refraction, lights and the long inner glow stay; rims, groove, bevel shade, hairline and glow go).
Profiles are taken at pixel centres across each straight side, averaged along it, RGB.
Model, in the shader's order (u = depth inside the outer edge, ins = inner rim depth for that side):
  bevel shade   b = aB*exp(-max(u-uo,0)/bL)*smoothstep(0,uo,u) inside the band: b>0 mixes to white, b<0 darkens
  groove        multiply by factor gC (per channel) with aG*exp(-(((ins-u)-gO)/gW)^2)
  outer rim     mix to white with aO*exp(-((u-uo)/wo)^2)
  inner rim     mix to white with aI*exp(-((ins-u)/wi)^2)
  hairline      mix to (dR,dG,dB) with dk*exp(-((-u-dO)/dW)^2)   (dO > 0: outside)
Per side: aO aI ins aG aB.  Shared: uo wo wi bL gO gW gC dk.
Options: --u0 -3 --u1 12 (or --u1 T=9,R=12...), --range T=.1,.9 (fraction of the straight part), --excl x0,y0,x1,y1 (repeat),
         --init name=v[,v,v,v] (e.g. ins=6.4,6.8,7.3,7.5  uo=1.4), --freeze name,name, --sides TRBL, --rect x,y,w,h,r
Prints the values for the page's M table and the G profiles (ref / fit / base)."""
import sys
import numpy as np
from PIL import Image
P = {'leftnav': (26.5, 26.2, 336.4, 807.5, 30), 'shell': (382.1, 24, 1104.1, 978.8, 31), 'account': (30.4, 885.2, 332.1, 104.6, 26),
     'compose': (396.6, 95.6, 698, 163, 25), 'feed': (396.5, 270.4, 697.9, 731.65, 23), 'rightcol': (1108.3, 101.2, 358.3, 732.9, 27),
     'botright': (1108.2, 846.3, 358.5, 132.7, 24), 'pill': (1045.04, 41.12, 350.6, 43.7, 21.85)}
a = sys.argv[1:]
shot, name = a[0], a[1]
def opts(n):
    return [a[i + 1] for i in range(len(a) - 1) if a[i] == n]
def opt(n, d): v = opts(n); return v[-1] if v else d
rect = tuple(map(float, opt('--rect', ','.join(map(str, P.get(name, (0, 0, 0, 0, 0))))).split(',')))
x, y, w, h, r = rect
r = min(r, w / 2, h / 2)
SIDES = opt('--sides', 'TRBL')
u0 = float(opt('--u0', -3))
u1d = {'T': 12.0, 'R': 12.0, 'B': 12.0, 'L': 12.0}
v = opt('--u1', '12')
if '=' in v:
    for kv in v.split(','): k, vv = kv.split('='); u1d[k] = float(vv)
else:
    u1d = {k: float(v) for k in u1d}
rng = {k: (.1, .9) for k in 'TRBL'}
for vv in opts('--range'):
    k, s = vv.split('='); f0, f1 = map(float, s.split(',')); rng[k] = (f0, f1)
excl = [tuple(map(float, e.split(','))) for e in opts('--excl')]
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float) / 255
BAS = np.asarray(Image.open(shot).convert('RGB'), dtype=float) / 255
H, W = REF.shape[:2]

def side_profiles(s):
    """pixel-centre profiles across side s: returns u (depth of each pixel centre), ref and base means (n, 3)"""
    f0, f1 = rng[s]
    if s in 'TB':
        xa, xb = x + r + f0 * (w - 2 * r), x + r + f1 * (w - 2 * r)
        cols = np.arange(int(np.ceil(xa - .5)), int(np.floor(xb - .5)) + 1)
        if s == 'T':
            rows = np.arange(int(np.floor(y + u0 - .5)), int(np.ceil(y + u1d[s] - .5)) + 1); u = rows + .5 - y
        else:
            rows = np.arange(int(np.floor(y + h - u1d[s] - .5)), int(np.ceil(y + h - u0 - .5)) + 1); u = y + h - (rows + .5)
        R_, B_ = [], []
        for rr in rows:
            keep = [c for c in cols if not any(e[0] <= c + .5 <= e[2] and e[1] <= rr + .5 <= e[3] for e in excl)]
            R_.append(REF[rr, keep].mean(0)); B_.append(BAS[rr, keep].mean(0))
    else:
        ya, yb = y + r + f0 * (h - 2 * r), y + r + f1 * (h - 2 * r)
        rows = np.arange(int(np.ceil(ya - .5)), int(np.floor(yb - .5)) + 1)
        if s == 'L':
            cols = np.arange(int(np.floor(x + u0 - .5)), int(np.ceil(x + u1d[s] - .5)) + 1); u = cols + .5 - x
        else:
            cols = np.arange(int(np.floor(x + w - u1d[s] - .5)), int(np.ceil(x + w - u0 - .5)) + 1); u = x + w - (cols + .5)
        R_, B_ = [], []
        for cc in cols:
            keep = [rr for rr in rows if not any(e[0] <= cc + .5 <= e[2] and e[1] <= rr + .5 <= e[3] for e in excl)]
            R_.append(REF[keep, cc].mean(0)); B_.append(BAS[keep, cc].mean(0))
    u = np.asarray(u, float); o = np.argsort(u)
    return u[o], np.asarray(R_)[o], np.asarray(B_)[o]

data = {s: side_profiles(s) for s in SIDES}
DARK = np.array([0, 31, 89]) / 255
names_side = ['aO', 'aI', 'ins', 'aG', 'aB']
names_sh = ['uo', 'wo', 'wi', 'bL', 'gO', 'gW', 'gR', 'gG', 'gB', 'dk', 'dO', 'dW', 'dR', 'dG', 'dB']
init = {'aO': [.5] * 4, 'aI': [.4] * 4, 'ins': [6.0] * 4, 'aG': [.1] * 4, 'aB': [.0] * 4,
        'uo': 1.4, 'wo': .8, 'wi': .8, 'bL': 2.0, 'gO': 1.0, 'gW': .8, 'gR': .1, 'gG': .3, 'gB': .1, 'dk': .2, 'dO': .1, 'dW': .8, 'dR': 0, 'dG': 31 / 255, 'dB': 89 / 255}
for vv in opts('--init'):
    k, s = vv.split('='); vals = [float(t) for t in s.split(',')]
    init[k] = vals if k in names_side and len(vals) == 4 else (vals * 4 if k in names_side else vals[0])
frozen = set(sum([f.split(',') for f in opts('--freeze')], []))
lo = {'aO': 0, 'aI': 0, 'ins': 1.0, 'aG': 0, 'aB': -1, 'uo': .2, 'wo': .3, 'wi': .3, 'bL': .3, 'gO': -1, 'gW': .3, 'gR': 0, 'gG': 0, 'gB': 0, 'dk': 0, 'dO': -.5, 'dW': .3, 'dR': 0, 'dG': 0, 'dB': 0}
hi = {'aO': 1.2, 'aI': 1.2, 'ins': 16, 'aG': 1, 'aB': 1, 'uo': 3, 'wo': 2.5, 'wi': 2.5, 'bL': 12, 'gO': 3, 'gW': 2.5, 'gR': 1, 'gG': 1, 'gB': 1, 'dk': 1, 'dO': 1, 'dW': 1.2, 'dR': .6, 'dG': .6, 'dB': .8}   # a hairline is thin and dark
SI = {s: 'TRBL'.index(s) for s in 'TRBL'}
keys = []   # (name, side index or None)
for n in names_side:
    if n in frozen: continue
    for s in SIDES: keys.append((n, SI[s]))
for n in names_sh:
    if n not in frozen: keys.append((n, None))

def unpack(vec):
    p = {n: list(init[n]) for n in names_side}; p.update({n: init[n] for n in names_sh})
    for (n, i), val in zip(keys, vec):
        if i is None: p[n] = val
        else: p[n][i] = val
    return p
def pack(p): return np.array([p[n][i] if i is not None else p[n] for n, i in keys])
def sstep(e0, e1, t): t = np.clip((t - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def model(p, s):
    u, _, base = data[s]; i = SI[s]
    aO, aI, ins, aG, aB = (p[n][i] for n in names_side)
    uo, wo, wi, bL, gO, gW, dk = p['uo'], p['wo'], p['wi'], p['bL'], p['gO'], p['gW'], p['dk']
    gC = np.array([p['gR'], p['gG'], p['gB']])
    cov = np.clip(.5 + u, 0, 1)[:, None]
    c = base.copy()
    band = np.clip(.5 + (ins - u), 0, 1)
    bv = (aB * np.exp(-np.maximum(u - uo, 0) / bL) * sstep(0, uo, u) * band)[:, None] * cov
    c = np.where(bv >= 0, c * (1 - np.clip(bv, 0, 1)) + np.clip(bv, 0, 1), c * (1 + np.clip(bv, -1, 0)))
    g = np.clip(aG * np.exp(-(((ins - u) - gO) / gW) ** 2), 0, 1)[:, None] * cov; c = c * (1 - g + gC * g)   # multiply by a factor
    o = np.clip(aO * np.exp(-((u - uo) / wo) ** 2), 0, 1)[:, None] * cov; c = c * (1 - o) + o
    q = np.clip(aI * np.exp(-((ins - u) / wi) ** 2), 0, 1)[:, None] * cov; c = c * (1 - q) + q
    dC = np.array([p['dR'], p['dG'], p['dB']])
    d = np.clip(dk * np.exp(-((-u - p['dO']) / p['dW']) ** 2), 0, 1)[:, None]; c = c * (1 - d) + dC * d
    return c

def resid(vec):
    p = unpack(vec)
    return np.concatenate([((model(p, s) - data[s][1]) * 255).ravel() for s in SIDES])
LO = np.array([lo[n] for n, i in keys]); HI = np.array([hi[n] for n, i in keys])
p0 = {n: list(init[n]) for n in names_side}; p0.update({n: init[n] for n in names_sh})
vec = np.clip(pack(p0), LO, HI)
lam = 1.0; R0 = resid(vec); cost = (R0 ** 2).sum()
print('start rms %.2f' % np.sqrt(cost / R0.size))
for it in range(200):
    J = np.empty((R0.size, vec.size))
    for k in range(vec.size):
        e = np.zeros_like(vec); e[k] = 1e-3
        J[:, k] = (resid(np.clip(vec + e, LO, HI)) - resid(np.clip(vec - e, LO, HI))) / 2e-3
    A = J.T @ J; gvec = J.T @ R0
    improved = False
    for _ in range(12):
        step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), -gvec)
        nv = np.clip(vec + step, LO, HI); Rn = resid(nv); cn = (Rn ** 2).sum()
        if cn < cost: vec, R0, lam, improved = nv, Rn, max(lam / 3, 1e-6), True; dc = cost - cn; cost = cn; break
        lam *= 4
    if not improved or dc < 1e-6 * cost: break
p = unpack(vec)
print('fit rms %.2f (%d iterations)' % (np.sqrt(cost / R0.size), it + 1))
f2 = lambda v: '%.2f' % v
side = lambda n: '[' + ', '.join(f2(p[n][i]) for i in range(4)) + ']'
print(f"{name}: rimO: {side('aO')}, uo: {f2(p['uo'])}, wo: {f2(p['wo'])}, inset: {side('ins')}, rimI: {side('aI')}, wi: {f2(p['wi'])},")
print(f"   groove: [{side('aG')}, [{round(p['gR']*255)}, {round(p['gG']*255)}, {round(p['gB']*255)}], [{f2(p['gO'])}, {f2(p['gW'])}]], bvl: [{side('aB')}, {f2(p['bL'])}], dark: {f2(p['dk'])}, darkP: [{f2(p['dO'])}, {f2(p['dW'])}, [{round(p['dR']*255)}, {round(p['dG']*255)}, {round(p['dB']*255)}]]")
for s in SIDES:
    u, Rr, Bb = data[s]; F = model(p, s)
    print(f'{s} u      ' + ' '.join('%5.1f' % t for t in u))
    print(f'{s} G ref  ' + ' '.join('%5.0f' % (255 * t) for t in Rr[:, 1]))
    print(f'{s} G fit  ' + ' '.join('%5.0f' % (255 * t) for t in F[:, 1]))
    print(f'{s} G base ' + ' '.join('%5.0f' % (255 * t) for t in Bb[:, 1]))
    print(f'{s} rms %.2f' % (np.sqrt(((F - Rr) ** 2).mean()) * 255))
