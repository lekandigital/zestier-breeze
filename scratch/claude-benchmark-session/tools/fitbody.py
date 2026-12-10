# usage: fitbody.py raw.png level
# Fits per-surface body fields  ref ~= T*raw + F(x,y)  (F = normalized Gaussian RBF grid)
# and rewrites js/body.js (keeping entries of other levels).
import sys, json, re
from PIL import Image, ImageFilter
import numpy as np
ROOT='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
raw = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)/255
LEVEL = int(sys.argv[2])
refI = Image.open(ROOT+'reference/reference-full.png').convert('RGB')
ref = np.asarray(refI).astype(float)/255
refB = np.asarray(refI.filter(ImageFilter.GaussianBlur(3))).astype(float)/255

# name: (level, [(x,y,w,h,r)...], nx, ny, T, minInset, exclude-children)
S = {
 'sidebar':   (1, [(27,27,335,806,34)], 5, 8, [0.72,0.72,0.72], 10),
 'account':   (1, [(31,886,331,103,26)], 4, 2, [0.6,0.6,0.6], 8),
 'window':    (1, [(383,25,1103,977,34)], 8, 8, [0.55,0.55,0.55], 9),
 'navActive': (2, [(55,122,283,48,24)], 6, 5, [0.12,0.12,0.12], 3),
 'cta':       (2, [(55,741,276,58,29)], 6, 5, [0.12,0.12,0.12], 3),
 'acctAvatar':(2, [(56,905,61,61,30.5)], 3, 3, [0.65,0.65,0.65], 3),
 'search':    (2, [(1046,42,348,42,21)], 6, 6, [0.7,0.7,0.7], 2),
 'settings':  (2, [(1412,40,45,45,22.5)], 3, 4, [0.7,0.7,0.7], 3),
 'compose':   (2, [(397,96,697,162,24)], 6, 3, [0.15,0.15,0.15], 8),
 'feed':      (2, [(397,271,697,726,22)], 5, 6, [0.42,0.42,0.42], 8),
 'trends':    (2, [(1109,102,357,731,26)], 3, 6, [0.3,0.3,0.3], 10),
 'who':       (2, [(1109,847,357,131,22)], 4, 3, [0.55,0.55,0.55], 6),
 'audience':  (3, [(836,194,133,42,21)], 4, 4, [0.2,0.2,0.2], 2),
 'composePost':(3, [(984,194,88,42,21)], 3, 4, [0.2,0.2,0.2], 2),
 'avatar':    (3, [(420,292,62,62,31),(420,426,62,62,31),(420,596,62,62,31)], 3, 3, [0.5,0.5,0.5], 3),
 'card':      (3, [(1131,178,312,131,22)], 5, 3, [0.45,0.45,0.45], 6),
 'showMore':  (3, [(1403.5,775.5,35,35,17.5)], 3, 3, [0.2,0.2,0.2], 2),
 'thumb':     (4, [(1141,189,105,109,16)], 3, 3, [0.5,0.5,0.5], 4),
}
# regions covered by children (excluded from a parent's fit)
CHILD = {
 'sidebar': [(55,122,283,48),(55,741,276,58)], 'account': [(56,905,61,61)],
 'window': [(1046,42,348,42),(1412,40,45,45),(397,96,697,162),(397,271,697,726),(1109,102,357,731),(1109,847,357,131)],
 'compose': [(836,194,133,42),(984,194,88,42)],
 'feed': [(420,292,62,62),(420,426,62,62),(420,596,62,62)],
 'trends': [(1131,178,312,131),(1403.5,775.5,35,35)],
 'card': [(1141,189,105,109)],
}
FLARES = [(935,26,0),(1471,27,0)]
H, W = 1024, 1535
yy, xx = np.mgrid[0:H, 0:W] + 0.5

def sd_box(px, py, x, y, w, h, r):
    cx, cy = x + w/2, y + h/2
    qx = np.abs(px-cx) - w/2 + r; qy = np.abs(py-cy) - h/2 + r
    return np.sqrt(np.maximum(qx,0)**2 + np.maximum(qy,0)**2) + np.minimum(np.maximum(qx,qy),0) - r

def to_index(v, pos):
    idx = np.zeros_like(v)
    for a, b in zip(pos[:-1], pos[1:]):
        idx += np.clip((v - a)/max(b - a, 1e-5), 0, 1)
    return idx
def rbf_weights(xr, yr, px, py):
    gx = to_index(xr, px); gy = to_index(yr, py)
    Ws = []
    for j in range(len(py)):
        for i in range(len(px)):
            dx = gx - i; dy = gy - j
            Ws.append(np.exp(-(dx*dx+dy*dy)*1.39))
    Wm = np.stack(Ws, 1)
    return Wm / Wm.sum(1, keepdims=True)
GRIDPOS = {
 'window': (None, [0, 0.008, 0.022, 0.042, 0.072, 0.25, 0.6, 1.0]),
 'sidebar': (None, [0, 0.02, 0.06, 0.13, 0.3, 0.5, 0.75, 1.0]),
}

# load existing body.js
bodyjs = open(ROOT+'js/body.js').read()
m = re.search(r'export const BODY = (\{.*\});', bodyjs, re.S)
BODY = json.loads(m.group(1)) if m and m.group(1).strip() != '{}' else {}

for name, (lvl, rects, nx, ny, T, inset) in S.items():
    if lvl != LEVEL: continue
    gp = GRIDPOS.get(name, (None, None))
    px = list(gp[0]) if gp[0] else [i/max(nx-1,1) for i in range(nx)]
    py = list(gp[1]) if gp[1] else [j/max(ny-1,1) for j in range(ny)]
    nx, ny = len(px), len(py)
    X = []; Y = []
    for (x,y,w,h,r) in rects:
        x0, y0, x1, y1 = int(x), int(y), int(np.ceil(x+w)), int(np.ceil(y+h))
        PX = xx[y0:y1, x0:x1]; PY = yy[y0:y1, x0:x1]
        t = -sd_box(PX, PY, x, y, w, h, r)
        mask = t > inset
        for (cx, cy, cw, ch) in CHILD.get(name, []):
            mask &= sd_box(PX, PY, cx, cy, cw, ch, min(cw,ch)/2*0.6) > 4
        for (fx, fy, fr) in FLARES:
            mask &= (PX-fx)**2 + (PY-fy)**2 > fr*fr
        rr = ref[y0:y1, x0:x1]; rb = refB[y0:y1, x0:x1]
        mask &= np.abs(rr - rb).max(axis=2) < 0.06       # drop icons / lines
        rw = raw[y0:y1, x0:x1]
        xr = ((PX - x)/w)[mask]; yr = ((PY - y)/h)[mask]
        tgt = rr[mask] - np.array(T)[None,:]*rw[mask]
        X.append(rbf_weights(xr, yr, px, py)); Y.append(tgt)
    A = np.concatenate(X); B = np.concatenate(Y)
    if len(A) > 60000:
        idx = np.random.default_rng(0).choice(len(A), 60000, replace=False); A = A[idx]; B = B[idx]
    n = nx*ny
    # smoothness (neighbour differences) + light ridge to the mean
    Ls = []
    for j in range(ny):
        for i in range(nx):
            k = j*nx+i
            if i+1 < nx: v = np.zeros(n); v[k]=1; v[k+1]=-1; Ls.append(v)
            if j+1 < ny: v = np.zeros(n); v[k]=1; v[k+nx]=-1; Ls.append(v)
    Lm = np.array(Ls) if Ls else np.zeros((0,n))
    lam = 0.02 * np.sqrt(len(A))
    AA = np.vstack([A, lam*Lm])
    C = []
    for c in range(3):
        bb = np.concatenate([B[:,c], np.zeros(len(Lm))])
        sol, *_ = np.linalg.lstsq(AA, bb, rcond=None)
        C.append(sol)
    C = np.stack(C, 1)
    pred = A @ C
    err = np.abs(pred - B).mean()*255
    BODY[name] = {'nx': nx, 'ny': ny, 'px': [round(v,4) for v in px], 'py': [round(v,4) for v in py], 'T': T, 'c': [[round(float(v),4) for v in row] for row in C]}
    print(f'{name}: {len(A)} px, fit MAE {err:.2f}')

out = '// Body light fields: transmission T and a smooth additive light field per surface\n'
out += '// (nx x ny control points spanning the surface, normalized Gaussian RBF).\n'
out += '// Fitted level by level against the reference mockup (see NOTES.md).\n'
out += 'export const BODY = ' + json.dumps(BODY, indent=1) + ';\n'
open(ROOT+'js/body.js','w').write(out)
