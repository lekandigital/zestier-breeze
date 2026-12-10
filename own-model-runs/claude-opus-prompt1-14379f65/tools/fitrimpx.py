"""fitrimpx.py norim.png --rect x,y,w,h,r [options]
Pixel-wise rim fit for any rounded rect (pills included: the caps are fitted, not just the straight sides).
Every pixel whose centre lies at depth u0..u1 inside the outer edge (u < 0: outside) is compared with the reference;
the base is a shot rendered with ?norim=<panel> (no lines, no hairline). Model, in the shader's order:
  coloured line k   mix to Ck with clamp(side4(Ak) + light, 0, 1) * exp(-((u - side4(Uk)) / Wk)^2) * coverage
                    (light: the rim lights' outer alpha for line 0, their inner alpha for the others)
  rim light j       Gaussian spot at (x, y), radius rad: outer alpha aO, inner alpha aI
  hairline          mix to Cd with side4(Ad) * exp(-((d - dO) / dW)^2)   (d = -u; dO > 0: outside)
side4 blends the T, R, B, L values by the outward normal, as the shader does.
Options:
  --line U,W,A,r,g,b       U and A may be T/R/B/L separated by '/'
  --rl x,y,rad,aO,aI       a rim light (up to 4)
  --dark A,dO,dW,r,g,b     A may be T/R/B/L
  --u0 -2.5 --u1 7  --excl x0,y0,x1,y1  --box x0,y0,x1,y1 (only pixels inside)
  --freeze U0,A1,W2,C0,L0,L1,dark,dA,...   (L<j>: rim light j; dark: dO,dW,Cd; dA: hairline alphas)
  --cmp shot.png           also print that shot's rms by sector over the same pixels
  --show ang,ang,...       print R/G profiles (ref / fit) near these normal angles (deg, 0 = +x, 90 = down)
Prints the page entry (lines, rimLights, dark, darkP) and rms by sector."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
shot = a[0]
def opts(n): return [a[i + 1] for i in range(len(a) - 1) if a[i] == n]
def opt(n, d): v = opts(n); return v[-1] if v else d
x, y, w, h, r = map(float, opt('--rect', '').split(','))
r = min(r, w / 2, h / 2)
u0, u1 = float(opt('--u0', -2.5)), float(opt('--u1', 7))
excl = [tuple(map(float, e.split(','))) for e in opts('--excl')]
box = tuple(map(float, opt('--box', '-1e9,-1e9,1e9,1e9').split(',')))
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float) / 255
BAS = np.asarray(Image.open(shot).convert('RGB'), dtype=float) / 255

def sdbox(px, py):
    cx, cy, bx, by = x + w / 2, y + h / 2, w / 2, h / 2
    qx, qy = np.abs(px - cx) - bx + r, np.abs(py - cy) - by + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
X0, X1 = int(np.floor(x + u0 - 1)), int(np.ceil(x + w - u0 + 1))
Y0, Y1 = int(np.floor(y + u0 - 1)), int(np.ceil(y + h - u0 + 1))
gy, gx = np.mgrid[Y0:Y1, X0:X1]; px, py = gx + .5, gy + .5
d = sdbox(px, py); u = -d
keep = (u >= u0) & (u <= u1) & (px >= box[0]) & (px <= box[2]) & (py >= box[1]) & (py <= box[3])
for e in excl: keep &= ~((px >= e[0]) & (px <= e[2]) & (py >= e[1]) & (py <= e[3]))
px, py, u, d = px[keep], py[keep], u[keep], d[keep]
ref, base = REF[gy[keep], gx[keep]], BAS[gy[keep], gx[keep]]
nx = sdbox(px + .5, py) - sdbox(px - .5, py); ny = sdbox(px, py + .5) - sdbox(px, py - .5)
nn = np.hypot(nx, ny) + 1e-9; nx, ny = nx / nn, ny / nn
W4 = np.stack([np.maximum(-ny, 0), np.maximum(nx, 0), np.maximum(ny, 0), np.maximum(-nx, 0)], 1)
W4 /= np.maximum(W4.sum(1, keepdims=True), 1e-4)
ang = np.degrees(np.arctan2(ny, nx))
cov = np.clip(.5 + u, 0, 1)[:, None]
print('%d pixels' % len(u))

def four(s): v = [float(t) for t in s.split('/')]; return np.array(v * 4 if len(v) == 1 else v)
par = {}
K = 0
for L in opts('--line'):
    f = L.split(','); par[f'U{K}'] = four(f[0]); par[f'W{K}'] = np.array([float(f[1])]); par[f'A{K}'] = four(f[2])
    par[f'C{K}'] = np.array([float(t) / 255 for t in f[3:6]]); K += 1
J = 0
for L in opts('--rl'):
    par[f'L{J}'] = np.array([float(t) for t in L.split(',')]); J += 1
dk = opt('--dark', '0,.1,.8,0,31,89').split(',')
par['dA'] = four(dk[0]); par['dark'] = np.array([float(dk[1]), float(dk[2])] + [float(t) / 255 for t in dk[3:6]])
frozen = set(sum([f.split(',') for f in opts('--freeze')], []))
keys = [(n, i) for n, arr in par.items() if n not in frozen for i in range(len(arr))]
def bounds(n, i):
    if n[0] == 'U': return (-.5, 12)
    if n[0] == 'W': return (.3, float(opt('--wmax', 1.6)))
    if n[0] == 'A' or n == 'dA': return (0, 1)
    if n[0] == 'C': return (0, 1)
    if n[0] == 'L': return [(x - 40, x + w + 40), (y - 40, y + h + 40), (2, 80), (-1, 1), (-1, 1)][i]
    if n == 'dark': return [(-1.5, 2.5), (.3, 2.5), (0, 1), (0, 1), (0, 1)][i]
LO = np.array([bounds(n, i)[0] for n, i in keys]); HI = np.array([bounds(n, i)[1] for n, i in keys])
def unpack(vec):
    p = {n: arr.copy() for n, arr in par.items()}
    for (n, i), val in zip(keys, vec): p[n][i] = val
    return p
def pack(p): return np.array([p[n][i] for n, i in keys])
def model(p):
    c = base.copy()
    rl = np.zeros(len(u)); rlI = np.zeros(len(u))
    for j in range(J):
        lx, ly, rad, aO, aI = p[f'L{j}']; e = np.exp(-((px - lx) ** 2 + (py - ly) ** 2) / rad ** 2)
        rl += aO * e; rlI += aI * e
    for k in range(K):
        al = np.maximum(W4 @ p[f'A{k}'] + (rl if k == 0 else rlI), 0) * np.exp(-((u - W4 @ p[f'U{k}']) / p[f'W{k}'][0]) ** 2)
        al = np.clip(al, 0, 1)[:, None] * cov
        c = c * (1 - al) + p[f'C{k}'] * al
    dO, dW = p['dark'][:2]
    da = np.clip((W4 @ p['dA']) * np.exp(-((d - dO) / dW) ** 2), 0, 1)[:, None]
    return c * (1 - da) + p['dark'][2:] * da
def resid(vec): return ((model(unpack(vec)) - ref) * 255).ravel()
vec = np.clip(pack(par), LO, HI)
lam = 1.0; R0 = resid(vec); cost = (R0 ** 2).sum()
base_rms = np.sqrt((((base - ref) * 255) ** 2).mean())
print('base rms %.2f, start rms %.2f  (%d parameters)' % (base_rms, np.sqrt(cost / R0.size), len(keys)))
for it in range(int(opt('--iters', 300))):
    Jm = np.empty((R0.size, vec.size))
    for k in range(vec.size):
        e = np.zeros_like(vec); e[k] = 1e-3
        Jm[:, k] = (resid(np.clip(vec + e, LO, HI)) - resid(np.clip(vec - e, LO, HI))) / 2e-3
    A_ = Jm.T @ Jm; g = Jm.T @ R0; ok = False
    for _ in range(14):
        nv = np.clip(vec - np.linalg.solve(A_ + lam * np.diag(np.diag(A_) + 1e-6), g), LO, HI); Rn = resid(nv); cn = (Rn ** 2).sum()
        if cn < cost: dc = cost - cn; vec, R0, cost, lam, ok = nv, Rn, cn, max(lam / 3, 1e-7), True; break
        lam *= 4
    if not ok or dc < 1e-7 * cost: break
p = unpack(vec)
F = model(p)
print('fit rms %.2f (%d iterations)' % (np.sqrt(cost / R0.size), it + 1))
f2 = lambda v: ('%.2f' % v).rstrip('0').rstrip('.') if abs(v) >= .005 else '0'
def arr(v): return f2(v[0]) if np.allclose(v, v[0]) else '[' + ', '.join(f2(t) for t in v) + ']'
rgb = lambda v: '[' + ', '.join(str(int(round(t * 255))) for t in v) + ']'
print('lines: [' + ', '.join(f"[{arr(p[f'U{k}'])}, {f2(p[f'W{k}'][0])}, {arr(p[f'A{k}'])}, {rgb(p[f'C{k}'])}]" for k in range(K)) + '],')
if J: print('rimLights: [' + ', '.join('[' + ', '.join(('%.1f' if i < 3 else '%.2f') % t for i, t in enumerate(p[f'L{j}'])) + ']' for j in range(J)) + '],')
print(f"dark: {arr(p['dA'])}, darkP: [{f2(p['dark'][0])}, {f2(p['dark'][1])}, {rgb(p['dark'][2:])}],")
sec = ((ang + 22.5) // 45).astype(int) % 8
names = ['R', 'BR', 'B', 'BL', 'L', 'TL', 'T', 'TR']
print('rms by sector (base -> fit):', '  '.join('%s %.1f->%.1f' % (names[s], np.sqrt((((base - ref)[sec == s] * 255) ** 2).mean()), np.sqrt((((F - ref)[sec == s] * 255) ** 2).mean())) for s in range(8) if (sec == s).any()))
if opt('--cmp', ''):   # another shot (e.g. the current page) over the same pixels
    CM = np.asarray(Image.open(opt('--cmp', '')).convert('RGB'), dtype=float)[gy[keep], gx[keep]] / 255
    print('rms by sector, --cmp shot:', '  '.join('%s %.1f' % (names[s], np.sqrt((((CM - ref)[sec == s] * 255) ** 2).mean())) for s in range(8) if (sec == s).any()), ' all %.2f' % np.sqrt((((CM - ref) * 255) ** 2).mean()))
for sa in [float(t) for t in opt('--show', '').split(',') if t]:
    m = np.abs(((ang - sa + 180) % 360) - 180) < 4
    if not m.any(): continue
    bins = np.round(u[m] * 2) / 2; ub = np.unique(bins)
    print('ang %4d u   ' % sa + ' '.join('%5.1f' % t for t in ub))
    for ch, cn in ((0, 'R'), (1, 'G'), (2, 'B')):
        print('   %s ref     ' % cn + ' '.join('%5.0f' % (255 * ref[m][bins == t, ch].mean()) for t in ub))
        print('   %s fit     ' % cn + ' '.join('%5.0f' % (255 * F[m][bins == t, ch].mean()) for t in ub))
