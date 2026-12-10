"""fitrim3.py norim.png panel [options]
Fit a panel's rim as a list of K coloured lines (the page's `lines`), side by side, on a shot rendered with
?norim=<panel>. Profiles are taken at pixel centres across each straight side and averaged along it (RGB).
Model, in the shader's order (u = depth inside the outer edge):
  bevel shade  b = aB*exp(-max(u-U0,0)/bL)*smoothstep(0,U0,u) for u < ins: b>0 mixes to white, b<0 darkens
  line k       mix to colour Ck with Ak*exp(-((u-Uk)/Wk)^2)          (Uk, Ak per side; Wk, Ck per line)
  hairline     mix to (dR,dG,dB) with dk*exp(-((-u-dO)/dW)^2)        (dO > 0: outside)
Options:
  --line u,w,a,r,g,b   one per line, in drawing order (u may be uT/uR/uB/uL separated by '/'; a likewise)
  --ins T,R,B,L        band depth for the bevel shade (default: the last line's u)
  --u0 -3 --u1 12 | --u1 T=9,R=12   --range T=.1,.9   --excl x0,y0,x1,y1   --sides TRBL   --rect x,y,w,h,r
  --freeze U0,W1,C2,A3,bvl,dark,...  (U/A/W/C + line index; bvl = aB,bL; dark = hairline)   --nobvl  --init dk=.2 ...
Prints the page entry and the G profiles (ref / fit / base) per side."""
import sys
import numpy as np
from PIL import Image
P = {'leftnav': (26.5, 26.2, 336.4, 807.5, 30), 'shell': (382.1, 24, 1104.1, 978.8, 31), 'account': (30.4, 885.2, 332.1, 104.6, 26),
     'compose': (396.6, 95.6, 698, 163, 25), 'feed': (396.5, 270.4, 697.9, 731.65, 23), 'rightcol': (1108.3, 101.2, 358.3, 732.9, 27),
     'botright': (1108.2, 846.3, 358.5, 132.7, 24), 'pill': (1045.04, 41.12, 350.6, 43.7, 21.85)}
a = sys.argv[1:]
shot, name = a[0], a[1]
def opts(n): return [a[i + 1] for i in range(len(a) - 1) if a[i] == n]
def opt(n, d): v = opts(n); return v[-1] if v else d
x, y, w, h, r = tuple(map(float, opt('--rect', ','.join(map(str, P.get(name, (0, 0, 0, 0, 0))))).split(',')))
r = min(r, w / 2, h / 2)
SIDES = opt('--sides', 'TRBL')
u0 = float(opt('--u0', -3))
u1d = {k: 12.0 for k in 'TRBL'}
v = opt('--u1', '12')
if '=' in v:
    for kv in v.split(','): k, vv = kv.split('='); u1d[k] = float(vv)
else: u1d = {k: float(v) for k in u1d}
rng = {k: (.1, .9) for k in 'TRBL'}
for vv in opts('--range'):
    k, s = vv.split('='); f0, f1 = map(float, s.split(',')); rng[k] = (f0, f1)
excl = [tuple(map(float, e.split(','))) for e in opts('--excl')]
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float) / 255
BAS = np.asarray(Image.open(shot).convert('RGB'), dtype=float) / 255

def side_profiles(s):
    f0, f1 = rng[s]
    def keep_mask(rr, cc): return not any(e[0] <= cc + .5 <= e[2] and e[1] <= rr + .5 <= e[3] for e in excl)
    R_, B_ = [], []
    if s in 'TB':
        xa, xb = x + r + f0 * (w - 2 * r), x + r + f1 * (w - 2 * r)
        cols = np.arange(int(np.ceil(xa - .5)), int(np.floor(xb - .5)) + 1)
        if s == 'T': rows = np.arange(int(np.floor(y + u0 - .5)), int(np.ceil(y + u1d[s] - .5)) + 1); u = rows + .5 - y
        else: rows = np.arange(int(np.floor(y + h - u1d[s] - .5)), int(np.ceil(y + h - u0 - .5)) + 1); u = y + h - (rows + .5)
        for rr in rows:
            kp = [c for c in cols if keep_mask(rr, c)]; R_.append(REF[rr, kp].mean(0)); B_.append(BAS[rr, kp].mean(0))
    else:
        ya, yb = y + r + f0 * (h - 2 * r), y + r + f1 * (h - 2 * r)
        rows = np.arange(int(np.ceil(ya - .5)), int(np.floor(yb - .5)) + 1)
        if s == 'L': cols = np.arange(int(np.floor(x + u0 - .5)), int(np.ceil(x + u1d[s] - .5)) + 1); u = cols + .5 - x
        else: cols = np.arange(int(np.floor(x + w - u1d[s] - .5)), int(np.ceil(x + w - u0 - .5)) + 1); u = x + w - (cols + .5)
        for cc in cols:
            kp = [rr for rr in rows if keep_mask(rr, cc)]; R_.append(REF[kp, cc].mean(0)); B_.append(BAS[kp, cc].mean(0))
    u = np.asarray(u, float); o = np.argsort(u)
    return u[o], np.asarray(R_)[o], np.asarray(B_)[o]
data = {s: side_profiles(s) for s in SIDES}
SI = {s: 'TRBL'.index(s) for s in 'TRBL'}

# ---- parameters
lines = []
for L in opts('--line'):
    f = L.split(',')
    U = [float(t) for t in f[0].split('/')]; U = U * 4 if len(U) == 1 else U
    A = [float(t) for t in f[2].split('/')]; A = A * 4 if len(A) == 1 else A
    lines.append(dict(U=np.array(U), W=float(f[1]), A=np.array(A), C=np.array([float(t) / 255 for t in f[3:6]])))
K = len(lines)
ins = np.array([float(t) for t in opt('--ins', ','.join(str(t) for t in lines[-1]['U'])).split(',')])
par = {}
for k, L in enumerate(lines):
    par[f'U{k}'] = L['U'].copy(); par[f'A{k}'] = L['A'].copy(); par[f'W{k}'] = np.array([L['W']]); par[f'C{k}'] = L['C'].copy()
par['aB'] = np.zeros(4); par['bL'] = np.array([2.0])
par['dark'] = np.array([.2, .1, .8, 0, 31 / 255, 89 / 255])   # dk, dO, dW, rgb
for vv in opts('--init'):
    k, s = vv.split('='); vals = np.array([float(t) for t in s.split(',')])
    if k in ('dk', 'dO', 'dW'): par['dark'][['dk', 'dO', 'dW'].index(k)] = vals[0]
    elif k == 'dC': par['dark'][3:] = vals / 255
    else: par[k] = vals if len(vals) == len(par[k]) else np.repeat(vals, len(par[k]))
frozen = set(sum([f.split(',') for f in opts('--freeze')], []))
if '--nobvl' in a: frozen |= {'aB', 'bL'}
if 'bvl' in frozen: frozen |= {'aB', 'bL'}
lo_hi = {'U': (0, 24), 'A': (0, 1), 'W': (.3, float(opt('--wmax', 1.5))), 'C': (0, 1), 'aB': (-1, 1), 'bL': (.3, 12)}
keys = []
for n, arr in par.items():
    if n in frozen: continue
    for i in range(len(arr)):
        if n in ('U0', 'U1', 'U2', 'U3', 'U4', 'A0', 'A1', 'A2', 'A3', 'A4', 'aB') and 'TRBL'[i] not in SIDES: continue
        keys.append((n, i))
def bounds(n, i):
    if n == 'dark': return [(0, 1), (-1, 2.5), (.3, 2.5), (0, 1), (0, 1), (0, 1)][i]
    return lo_hi.get(n[0] if n[0] in 'UAWC' and n[1:].isdigit() else n)
LO = np.array([bounds(n, i)[0] for n, i in keys]); HI = np.array([bounds(n, i)[1] for n, i in keys])
def unpack(vec):
    p = {n: arr.copy() for n, arr in par.items()}
    for (n, i), val in zip(keys, vec): p[n][i] = val
    return p
def pack(p): return np.array([p[n][i] for n, i in keys])
def sstep(e0, e1, t): t = np.clip((t - e0) / max(e1 - e0, 1e-6), 0, 1); return t * t * (3 - 2 * t)
def model(p, s):
    u, _, base = data[s]; i = SI[s]
    cov = np.clip(.5 + u, 0, 1)[:, None]
    c = base.copy()
    U0 = p['U0'][i] if K else 1.4
    band = np.clip(.5 + (ins[i] - u), 0, 1)
    bv = (p['aB'][i] * np.exp(-np.maximum(u - U0, 0) / p['bL'][0]) * sstep(0, U0, u) * band)[:, None] * cov
    c = np.where(bv >= 0, c * (1 - np.clip(bv, 0, 1)) + np.clip(bv, 0, 1), c * (1 + np.clip(bv, -1, 0)))
    for k in range(K):
        al = np.clip(p[f'A{k}'][i] * np.exp(-((u - p[f'U{k}'][i]) / p[f'W{k}'][0]) ** 2), 0, 1)[:, None] * cov
        c = c * (1 - al) + p[f'C{k}'] * al
    dk, dO, dW = p['dark'][:3]; dC = p['dark'][3:]
    d = np.clip(dk * np.exp(-((-u - dO) / dW) ** 2), 0, 1)[:, None]; c = c * (1 - d) + dC * d
    return c
def resid(vec):
    p = unpack(vec)
    return np.concatenate([((model(p, s) - data[s][1]) * 255).ravel() for s in SIDES])
vec = np.clip(pack(par), LO, HI)
lam = 1.0; R0 = resid(vec); cost = (R0 ** 2).sum()
print('start rms %.2f  (%d parameters)' % (np.sqrt(cost / R0.size), len(keys)))
for it in range(int(opt('--iters', 600))):
    J = np.empty((R0.size, vec.size))
    for k in range(vec.size):
        e = np.zeros_like(vec); e[k] = 1e-3
        J[:, k] = (resid(np.clip(vec + e, LO, HI)) - resid(np.clip(vec - e, LO, HI))) / 2e-3
    A_ = J.T @ J; g = J.T @ R0; ok = False
    for _ in range(14):
        nv = np.clip(vec - np.linalg.solve(A_ + lam * np.diag(np.diag(A_) + 1e-6), g), LO, HI); Rn = resid(nv); cn = (Rn ** 2).sum()
        if cn < cost: dc = cost - cn; vec, R0, cost, lam, ok = nv, Rn, cn, max(lam / 3, 1e-7), True; break
        lam *= 4
    if not ok or dc < 1e-7 * cost: break
p = unpack(vec)
print('fit rms %.2f (%d iterations)' % (np.sqrt(cost / R0.size), it + 1))
f2 = lambda v: ('%.2f' % v).rstrip('0').rstrip('.') if abs(v) >= .005 else '0'
arr = lambda v: '[' + ', '.join(f2(t) for t in v) + ']'
rgb = lambda v: '[' + ', '.join(str(int(round(t * 255))) for t in v) + ']'
print(f"{name}: lines: [" + ', '.join(f"[{arr(p[f'U{k}'])}, {f2(p[f'W{k}'][0])}, {arr(p[f'A{k}'])}, {rgb(p[f'C{k}'])}]" for k in range(K)) + "],")
print(f"   bvl: [{arr(p['aB'])}, {f2(p['bL'][0])}], inset: {arr(ins)}, dark: {f2(p['dark'][0])}, darkP: [{f2(p['dark'][1])}, {f2(p['dark'][2])}, {rgb(p['dark'][3:])}],")
for s in SIDES:
    u, Rr, Bb = data[s]; F = model(p, s)
    print(f'{s} u      ' + ' '.join('%5.1f' % t for t in u))
    for ch, cn in ((1, 'G'), (0, 'R')):
        print(f'{s} {cn} ref  ' + ' '.join('%5.0f' % (255 * t) for t in Rr[:, ch]))
        print(f'{s} {cn} fit  ' + ' '.join('%5.0f' % (255 * t) for t in F[:, ch]))
    print(f'{s} rms %.2f' % (np.sqrt(((F - Rr) ** 2).mean()) * 255))
