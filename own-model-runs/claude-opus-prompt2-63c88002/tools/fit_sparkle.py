"""Fit a small mix-mode glint (a sparkle) to the reference, over our current render (which must not have it yet).
Same model as FRAG_GLINT's mix mode, evaluated at pixel centres like the shader: tint layer t1 = A1 exp(-r^2/2s1^2)
in colour C1, white layer t2 = c2 + (1 - c2) rays, c2 = A2 exp(-r/D2), one ray set (rotation fixed) with per-arm
amps, length, falloff, width; out = base (1-t1)(1-t2) + C1 t1 (1-t2) + 255 t2.
  python3 -I tools/fit_sparkle.py X Y HALF [--rot DEG] [--tint] [--shot shots/full.png]
      [--box x0,y0,x1,y1]  window instead of the square around X, Y
      [--init k=v,..] [--hold k=v,..] [--bound k=lo:hi,..]   start values / held values / bounds by name
      [--set2]  a second ray set (s2rot deg, s2len, s2fall, s2W; arms s2apy/s2amy along its rotated y axis),
                e.g. a streak leaving the star at an angle; written as the second group of data-glint-rays
Prints the data-glint / data-glint-mix / data-glint-rays attributes and the style (--x, --y)."""
import sys
import numpy as np
from PIL import Image

ROOT = __file__.rsplit('/tools/', 1)[0]
a = sys.argv[1:]
def opt(k, d=None, flag=False):
    if k in a:
        i = a.index(k)
        if flag: a.pop(i); return True
        v = a[i + 1]; del a[i:i + 2]; return v
    return d
shot = opt('--shot', 'shots/full.png'); rot = float(opt('--rot', 0)); tint = opt('--tint', flag=True)
set2 = opt('--set2', flag=True)
save = opt('--save')   # write the base image with the fitted glint drawn in the window (for checks)
box = opt('--box'); init = opt('--init', ''); hold = opt('--hold', ''); bnd = opt('--bound', '')
X, Y, h = float(a[0]), float(a[1]), int(a[2])
R = np.asarray(Image.open(ROOT + '/reference/reference-full.png').convert('RGB')).astype(float)
B = np.asarray(Image.open(ROOT + '/' + shot).convert('RGB')).astype(float)
x0, y0 = int(X) - h, int(Y) - h
x1, y1 = x0 + 2 * h + 1, y0 + 2 * h + 1
if box:
    x0, y0, x1, y1 = (int(v) for v in box.split(','))
T, Bs = R[y0:y1, x0:x1], B[y0:y1, x0:x1]
yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0]
px, py = x0 + xx + 0.5, y0 + yy + 0.5

def ss(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

# p: cx, cy, A2, D2, len, fall, W, a+x, a-x, a+y, a-y, core, A1, s1, r, g, b
NAMES = ['cx', 'cy', 'A2', 'D2', 'len', 'fall', 'W', 'apx', 'amx', 'apy', 'amy', 'core', 'A1', 's1', 'r', 'g', 'b',
         's2rot', 's2len', 's2fall', 's2W', 's2apy', 's2amy']
def model(p):
    cx, cy, A2, D2, ln, fall, W, apx, amx, apy, amy, core, A1, s1, r, g, b, q2r, q2l, q2f, q2w, q2p, q2m = p
    dx, dy = px - cx, py - cy
    rr = np.hypot(dx, dy)
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    u, v = c * dx + s * dy, -s * dx + c * dy
    ax = amx + (apx - amx) * ss(-2, 2, u); ay = amy + (apy - amy) * ss(-2, 2, v)
    ln = max(ln, 1e-3); W = max(W, 0.05)
    rays = ax * np.exp(-np.abs(v) / W) * np.exp(-(np.abs(u) / ln) ** fall) + ay * np.exp(-np.abs(u) / W) * np.exp(-(np.abs(v) / ln) ** fall)
    if set2:   # as the shader's raySet: arms along the set's rotated y axis only
        c2r, s2r = np.cos(np.radians(q2r)), np.sin(np.radians(q2r))
        u2, v2 = c2r * dx + s2r * dy, -s2r * dx + c2r * dy
        a2 = q2m + (q2p - q2m) * ss(-2, 2, v2)
        rays = rays + a2 * np.exp(-np.abs(u2) / max(q2w, 0.05)) * np.exp(-(np.abs(v2) / max(q2l, 1e-3)) ** q2f)
    c2 = np.clip(A2 * np.exp(-rr / max(D2, 0.05)), 0, 1)
    t2 = np.clip(c2 + (1 - c2) * np.clip(rays * ss(0, max(core, 1e-3), rr), 0, 1), 0, 1)
    t1 = np.clip(A1 * np.exp(-rr ** 2 / (2 * max(s1, 0.05) ** 2)), 0, 1) if tint else 0 * rr
    C1 = np.array([r, g, b])
    out = Bs * ((1 - t1) * (1 - t2))[..., None] + C1 * (t1 * (1 - t2))[..., None] + 255 * t2[..., None]
    return out

def loss(p): return float(((model(p) - T) ** 2).mean())

p = [X + 0.5, Y + 0.5, 0.8, 0.9, 3.0, 1.5, 0.5, 0.3, 0.3, 0.3, 0.3, 0.7, 0.0, 3.0, 230.0, 240.0, 255.0,
     15.0, 40.0, 1.5, 2.0, 0.3, 0.0]
if tint: p[12] = 0.3
steps = dict(s2rot=1.0, s2len=4.0, s2fall=0.1, s2W=0.2, s2apy=0.05, s2amy=0.05, cx=0.2, cy=0.2, A2=0.1, D2=0.1, len=0.4, fall=0.1, W=0.1, apx=0.05, amx=0.05, apy=0.05, amy=0.05, core=0.1, A1=0.05, s1=0.3, r=5, g=5, b=5)
free = [n for n in NAMES if (tint or n not in ('A1', 's1', 'r', 'g', 'b')) and (set2 or not n.startswith('s2')) and n != 's2amy']
BOUND = dict(s2rot=(-45, 45), s2len=(3, 200), s2fall=(0.5, 4), s2W=(0.3, 12), s2apy=(0, 3), s2amy=(0, 3), A2=(0, 3), D2=(0.05, 6), len=(0.3, 30), fall=(0.5, 3), W=(0.05, 4), apx=(0, 2), amx=(0, 2), apy=(0, 2), amy=(0, 2), core=(0.05, 4), A1=(0, 1), s1=(0.3, 20), r=(0, 255), g=(0, 255), b=(0, 255))
def kv(s): return {k: float(v) for k, v in (e.split('=') for e in s.split(',') if e)}
for k, v in {**kv(init), **kv(hold)}.items(): p[NAMES.index(k)] = v
free = [n for n in free if n not in kv(hold)]
for e in (x for x in bnd.split(',') if x):
    k, r = e.split('='); lo, hi = r.split(':'); BOUND[k] = (float(lo), float(hi))
l0 = float(((Bs - T) ** 2).mean())
best, scale = loss(p), 1.0
while scale > 0.01:
    imp = False
    for n in free:
        i = NAMES.index(n)
        for sg in (1, -1):
            v0 = p[i]; v1 = v0 + sg * steps[n] * scale
            lo, hi = BOUND.get(n, (-1e9, 1e9))
            if not lo <= v1 <= hi: continue
            p[i] = v1; l = loss(p)
            if l < best - 1e-9: best, imp = l, True; break
            p[i] = v0
    if not imp: scale *= 0.5
q = dict(zip(NAMES, p))
f = lambda v: ('%.3f' % v).rstrip('0').rstrip('.')
print('MSE without %.1f -> with %.1f' % (l0, best))
print('style="--x:%spx; --y:%spx; --gs:%spx; --gr:%sdeg"' % (f(q['cx']), f(q['cy']), f(max(3, q['len'])), f(rot)))
print('data-glint="%s,0,%s,%s,%s,%s,0,1,0"' % (f(q['len']), f(q['core']), f(q['W']), f(rot), f(q['fall'])))
print('data-glint-mix="%s,%s,%s,%s,%s,%s,%s"' % (f(q['A1'] if tint else 0), f(q['s1']), f(q['r'] if tint else 0), f(q['g'] if tint else 0), f(q['b'] if tint else 0), f(q['A2']), f(q['D2'])))
s2 = (' | %s,%s,%s,%s,0,0,0,%s,%s,1,1,1,1' % (f(q['s2rot']), f(q['s2len']), f(q['s2fall']), f(q['s2W']), f(q['s2apy']), f(q['s2amy']))) if set2 else ''
print('data-glint-rays="%s,%s,%s,%s,0,%s,%s,%s,%s,1,1,1,1%s"' % (f(rot), f(q['len']), f(q['fall']), f(q['W']), f(q['apx']), f(q['amx']), f(q['apy']), f(q['amy']), s2))
if set2: print('set 2 rotation %.2f deg' % q['s2rot'])
if save:
    C = B.copy(); C[y0:y1, x0:x1] = np.clip(model(p), 0, 255)
    Image.fromarray(np.round(C).astype(np.uint8)).save(save)
