# Fit non-negative RGB intensities of a few new light primitives in one box (screen blend over the unlit render).
# usage: lightlocal.py nolights.png spec.json   (spec: {"box": [x0,y0,x1,y1], "prims": [{mode,x,y,...}, ...]})
# prints the primitives with fitted I, and the box MAE before/after.
import sys, json
import numpy as np
from PIL import Image
ROOT = '/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref = np.asarray(Image.open(ROOT+'reference/reference-full.png').convert('RGB')).astype(float)
base = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
cur = np.asarray(Image.open(sys.argv[3]).convert('RGB')).astype(float) if len(sys.argv) > 3 else None
spec = json.load(open(sys.argv[2]))
def pattern(p, X, Y):
    x, y, th, L, w, mode, th2 = p['x'], p['y'], p.get('a', 0), p.get('L', 10), p.get('w', 2), p['mode'], p.get('a2', 0)
    dx = X-x; dy = Y-y; r = np.sqrt(dx*dx+dy*dy)
    clip = np.clip(Y-th2+0.5, 0, 1) if (th2 > 0 and mode in ('glow', 'core')) else 1.0
    if mode == 'glow': return np.exp(-r/L)*clip
    if mode == 'core': return np.exp(-r*r/(2*w*w))*clip
    if mode in ('ray', 'beam'):
        t = np.radians(th); a = dx*np.cos(t)+dy*np.sin(t); b = -dx*np.sin(t)+dy*np.cos(t)
        if mode == 'ray':
            along = np.where(a >= 0, np.exp(-np.maximum(a, 0)/L), np.exp(-(a/w)**2))
            return along*np.exp(-(b/w)**2)
        ww = w*(1+np.maximum(a, 0)/L*0.6)
        along = np.where(a >= 0, np.exp(-np.maximum(a, 0)/L), np.exp(-(a/4)**2))
        return along*np.exp(-(b/ww)**2)
    if mode in ('arc', 'disc'):
        ang = np.degrees(np.arctan2(dy, dx))
        m = np.clip((ang-th)/8, 0, 1)*np.clip((th2-ang)/8, 0, 1)
        if mode == 'arc': return np.exp(-((r-L)/w)**2)*m
        return np.clip((L-r)/3+0.5, 0, 1)*np.exp(-np.maximum(L-r, 0)/w)*m
    if mode == 'oval':
        t = np.radians(th); a = (dx*np.cos(t)+dy*np.sin(t))/L; b = (-dx*np.sin(t)+dy*np.cos(t))/w
        return np.exp(-0.5*(a*a+b*b))
    if mode == 'spark':
        star = np.exp(-np.abs(dy)/(w*0.15))*np.exp(-np.abs(dx)/w)+np.exp(-np.abs(dx)/(w*0.15))*np.exp(-np.abs(dy)/w)
        return 0.6*star+np.exp(-r*r/(w*w*0.25))
    raise ValueError(mode)
x0, y0, x1, y1 = spec['box']
yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
B = base[y0:y1, x0:x1]; R = ref[y0:y1, x0:x1]
P = np.stack([pattern(p, xx, yy).ravel() for p in spec['prims']], 1)      # npx x nprim
gain = (255 - B).reshape(-1, 3)
I = np.zeros((len(spec['prims']), 3))
if spec.get('white'):                          # one intensity for all channels
    A = np.concatenate([P * gain[:, c:c+1] for c in range(3)]); b = np.concatenate([(R - B)[..., c].ravel() for c in range(3)])
    act = list(range(P.shape[1]))
    for _ in range(20):
        sol = np.linalg.lstsq(A[:, act], b, rcond=None)[0]
        if (sol >= 0).all(): break
        act = [a for a, s_ in zip(act, sol) if s_ > 0]
    sol = np.linalg.lstsq(A[:, act], b, rcond=None)[0]
    for a, s_ in zip(act, sol): I[a, :] = s_
for c in (range(3) if not spec.get('white') else []):
    A = P * gain[:, c:c+1]; b = (R - B)[..., c].ravel()
    act = list(range(P.shape[1]))
    for _ in range(20):                       # crude NNLS: drop negatives and refit
        sol = np.linalg.lstsq(A[:, act], b, rcond=None)[0]
        if (sol >= 0).all(): break
        act = [a for a, s in zip(act, sol) if s > 0]
    I[act, c] = np.linalg.lstsq(A[:, act], b, rcond=None)[0]
fit = B + (P @ I).reshape(B.shape) * (255 - B)
print('box mae: unlit', round(np.abs(B-R).mean(), 2), ' fitted', round(np.abs(np.clip(fit, 0, 255)-R).mean(), 2),
      ' current' if cur is not None else '', round(np.abs(cur[y0:y1, x0:x1]-R).mean(), 2) if cur is not None else '')
for p, i in zip(spec['prims'], I):
    q = dict(p); q['I'] = [round(float(v), 3) for v in i]
    print('  ' + json.dumps(q) + ',')
