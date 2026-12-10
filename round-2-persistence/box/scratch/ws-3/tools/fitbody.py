# usage: fitbody.py raw.png level
# Fits per-surface body fields  ref ~= T*raw + F(x,y)  (F = normalized Gaussian RBF grid)
# and rewrites js/body.js (keeping entries of other levels).
import sys, json, re
from PIL import Image, ImageFilter
import numpy as np
ROOT='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
raw = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)/255
LEVEL = int(sys.argv[2])
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
from lightsmap import light_map, unlit
refI = Image.open(__import__('os').environ.get('REF', ROOT+'reference/reference-full.png')).convert('RGB')
LMAP = light_map()
ref = unlit(np.asarray(refI).astype(float)/255, LMAP)
LIT = LMAP.max(axis=2) > 0.5
refB = np.asarray(Image.fromarray((ref*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(float)/255

# name: (level, [(x,y,w,h,r)...], nx, ny, T, minInset, exclude-children)
S = {
 'sidebar':   (1, [(27,27,335,806,34)], 5, 8, [0.72,0.72,0.72], 10),
 'account':   (1, [(31,886,331,103,26)], 4, 2, [0.5,0.5,0.5], 8),
 'window':    (1, [(383,25,1103,977,34)], 23, 10, [0.55,0.55,0.55], 9),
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
 'avatar':    (3, [(420.5,292.8,61,61,30.5),(420.5,426.6,61,61,30.5),(420.5,596.3,61,61,30.5)], 3, 3, [0.5,0.5,0.5], 3),
 'card':      (3, [(1131,178,312,131,22)], 5, 3, [0.45,0.45,0.45], 6),
 'showMore':  (3, [(1403,776,35,35,17.5)], 3, 3, [0.2,0.2,0.2], 2),
 'thumb':     (4, [(1141,189,105,109,16)], 3, 3, [0.5,0.5,0.5], 4),
}
# regions covered by children (excluded from a parent's fit)
CHILD = {   # (x, y, w, h, corner radius)
 'sidebar': [(55,122,283,48,24),(55,741,276,58,29)], 'account': [(56,905,61,61,30.5)],
 'window': [(1046,42,348,42,21),(1412,40,45,45,22.5),(397,96,697,162,24),(397,271,697,726,22),(1109,102,357,731,26),(1109,847,357,131,22)],
 'compose': [(836,194,133,42,21),(984,194,88,42,21)],
 'feed': [(420.5,292.8,61,61,30.5),(420.5,426.6,61,61,30.5),(420.5,596.3,61,61,30.5)],
 'trends': [(1131,178,312,131,22),(1403,776,35,35,17.5)],
 'card': [(1141,189,105,109,16)],
}
CHILD_W = 0.5   # weight of the children's insides in the parent's fit
# the children's rim profiles only reach 2.5 px outside them, so their parent's field must cover the rest
CHILD_MARGIN = 3
# rim LUT depth per surface (js/rims.js covers t < TMAX; the body field is fitted beyond it)
TMAX = {'sidebar':10,'account':9,'window':9,'navActive':6,'cta':6,'acctAvatar':4,'search':7,'settings':6,
        'compose':10,'feed':9,'trends':12,'who':8,'audience':5,'composePost':5,'avatar':4,'card':8,'showMore':5,'thumb':5}
FLARES = [(935,26,0),(1471,27,0)]
# boxes lit by the sun glints (drawn by the light pass, so keep them out of the body fields)
FLARE_BOXES = []
# thin features drawn by the light pass: segments (x0,y0,x1,y1,halfwidth)
FLARE_SEGS = [(935,24,914,108,7),(1471,27,1471,27,15)]
H, W = 1024, 1535
yy, xx = np.mgrid[0:H, 0:W] + 0.5

def gblur(a, sigma):
    # separable Gaussian blur of an (H, W[, C]) float array
    rad = int(3*sigma); k = np.exp(-0.5*(np.arange(-rad, rad+1)/sigma)**2); k /= k.sum()
    out = a.copy()
    for ax in (0, 1):
        pad = [(0,0)]*a.ndim; pad[ax] = (rad, rad)
        p = np.pad(out, pad, mode='edge'); acc = np.zeros_like(out)
        for i, kv in enumerate(k):
            sl = [slice(None)]*a.ndim; sl[ax] = slice(i, i + out.shape[ax]); acc += kv*p[tuple(sl)]
        out = acc
    return out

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
GAPLINES = {'window': ((0.6446, 0.6514, 0.6582, 0.9166, 0.9248, 0.9329, 0.9637, 0.9764, 0.9882),
                       (0.2385, 0.2451, 0.2518, 0.827, 0.8342, 0.8413))}
GRIDPOS = {
 # extra columns / rows across the narrow gaps between the window's panels (feed|trends x 1094-1109,
 # search|settings x 1394-1412, settings|window edge x 1457-1486, compose|feed y 258-271,
 # trends|who y 833-847), so the field can follow them
 'window': (sorted([k/22 for k in range(23)] + list(GAPLINES['window'][0])),
            sorted([0, 0.008, 0.022, 0.042, 0.06, 0.072, 0.08, 0.6, 1.0] + list(GAPLINES['window'][1]))),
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
    XRs = []; YRs = []; Y = []; cXRs = []; cYRs = []; cY = []
    for (x,y,w,h,r) in rects:
        x0, y0, x1, y1 = int(x), int(y), int(np.ceil(x+w)), int(np.ceil(y+h))
        PX = xx[y0:y1, x0:x1]; PY = yy[y0:y1, x0:x1]
        t = -sd_box(PX, PY, x, y, w, h, r)
        mask = (t > max(inset, TMAX.get(name, inset))) & ~LIT[y0:y1, x0:x1]
        for (cx, cy, cw, ch, cr) in CHILD.get(name, []):
            mask &= sd_box(PX, PY, cx, cy, cw, ch, cr) > CHILD_MARGIN
        for (fx, fy, fr) in FLARES:
            mask &= (PX-fx)**2 + (PY-fy)**2 > fr*fr
        for (bx0, by0, bx1, by1) in FLARE_BOXES:
            mask &= ~((PX>=bx0)&(PX<bx1)&(PY>=by0)&(PY<by1))
        for (sx0, sy0, sx1, sy1, hw) in FLARE_SEGS:
            vx, vy = sx1-sx0, sy1-sy0; ll = max(vx*vx+vy*vy, 1e-6)
            tt = np.clip(((PX-sx0)*vx + (PY-sy0)*vy)/ll, 0, 1)
            mask &= (PX-sx0-tt*vx)**2 + (PY-sy0-tt*vy)**2 > hw*hw
        rr = ref[y0:y1, x0:x1]
        # drop icons / lines: compare with a blur that ignores the children (their rims would leak in)
        own = np.ones(PX.shape)
        for (cx, cy, cw, ch, cr) in CHILD.get(name, []):
            own *= sd_box(PX, PY, cx, cy, cw, ch, cr) > 0
        rb = gblur(rr*own[...,None], 3) / np.maximum(gblur(own, 3)[...,None], 1e-3)
        mask &= np.abs(rr - rb).max(axis=2) < 0.06
        rw = raw[y0:y1, x0:x1]
        xr = ((PX - x)/w)[mask]; yr = ((PY - y)/h)[mask]
        tgt = rr[mask] - np.array(T)[None,:]*rw[mask]
        XRs.append(xr); YRs.append(yr); Y.append(tgt)
        # the children's insides (well past their rims) as weaker data: the field under a child is
        # only seen through it, and following the mockup there gives the child a closer backdrop
        for (cx, cy, cw, ch, cr) in CHILD.get(name, []):
            if cw*ch < 20000: continue    # small children (buttons, pills) would only drag the field around them
            tc = -sd_box(PX, PY, cx, cy, cw, ch, cr)
            inside = (tc > 10) & ~LIT[y0:y1, x0:x1]
            if not inside.any(): continue
            oc = (tc > 0).astype(float)
            rbc = gblur(rr*oc[...,None], 3) / np.maximum(gblur(oc, 3)[...,None], 1e-3)
            mc = inside & (np.abs(rr - rbc).max(axis=2) < 0.06)
            cXRs.append(((PX - x)/w)[mc]); cYRs.append(((PY - y)/h)[mc])
            cY.append(rr[mc] - np.array(T)[None,:]*rw[mc])
    XR = np.concatenate(XRs); YR = np.concatenate(YRs); B = np.concatenate(Y)
    rng = np.random.default_rng(0)
    if len(XR) > 60000:
        idx = rng.choice(len(XR), 60000, replace=False); XR = XR[idx]; YR = YR[idx]; B = B[idx]
    nOwn = len(XR); Wt = np.ones(nOwn)
    if cXRs:
        cXR = np.concatenate(cXRs); cYR = np.concatenate(cYRs); cB = np.concatenate(cY)
        if len(cXR) > 30000:
            idx = rng.choice(len(cXR), 30000, replace=False); cXR = cXR[idx]; cYR = cYR[idx]; cB = cB[idx]
        XR = np.concatenate([XR, cXR]); YR = np.concatenate([YR, cYR]); B = np.concatenate([B, cB])
        Wt = np.concatenate([Wt, np.full(len(cXR), CHILD_W)])
    gapx, gapy = GAPLINES.get(name, ((), ()))
    def solve(px, py, prior=None):
        A = rbf_weights(XR, YR, px, py) * Wt[:, None]
        nx, ny = len(px), len(py); n = nx*ny
        # smoothness (neighbour differences); grid lines added for narrow gaps may differ freely from
        # their neighbours across the gap
        softx = [i for i, v in enumerate(px) if any(abs(v - g) < 1e-4 for g in gapx)]
        softy = [j for j, v in enumerate(py) if any(abs(v - g) < 1e-4 for g in gapy)]
        Ls = []
        for j in range(ny):
            for i in range(nx):
                k = j*nx+i
                if i+1 < nx:
                    v = np.zeros(n); v[k]=1; v[k+1]=-1
                    Ls.append(v * (0.1 if (i in softx or i+1 in softx) else 1.0))
                if j+1 < ny:
                    v = np.zeros(n); v[k]=1; v[k+nx]=-1
                    Ls.append(v * (0.1 if (j in softy or j+1 in softy) else 1.0))
        Lm = np.array(Ls) if Ls else np.zeros((0,n))
        lam = 0.02 * np.sqrt(nOwn)
        rows = [A, lam*Lm]
        if prior is not None:
            mu = 0.2 * lam      # where no gap pixels say otherwise, stay with the smooth field
            rows.append(mu*np.eye(n))
        AA = np.vstack(rows)
        C = []
        for c in range(3):
            parts = [B[:,c]*Wt, np.zeros(len(Lm))]
            if prior is not None: parts.append(mu*prior[:, c])
            sol, *_ = np.linalg.lstsq(AA, np.concatenate(parts), rcond=None)
            C.append(sol)
        return np.stack(C, 1), A
    if gapx or gapy:
        # first the field without the gap lines, then the full grid pulled towards it
        bpx = [v for v in px if not any(abs(v - g) < 1e-4 for g in gapx)]
        bpy = [v for v in py if not any(abs(v - g) < 1e-4 for g in gapy)]
        C0, _ = solve(bpx, bpy)
        NX, NY = np.meshgrid(np.array(px), np.array(py))
        prior = rbf_weights(NX.ravel(), NY.ravel(), bpx, bpy) @ C0
        C, A = solve(px, py, prior)
    else:
        C, A = solve(px, py)
    pred = A[:nOwn] @ C
    err = np.abs(pred - B[:nOwn]).mean()*255
    BODY[name] = {'nx': nx, 'ny': ny, 'px': [round(v,4) for v in px], 'py': [round(v,4) for v in py], 'T': T, 'c': [[round(float(v),4) for v in row] for row in C]}
    print(f'{name}: {len(A)} px, fit MAE {err:.2f}')

out = '// Body light fields: transmission T and a smooth additive light field per surface\n'
out += '// (nx x ny control points spanning the surface, normalized Gaussian RBF).\n'
out += '// Fitted level by level against the reference mockup (see NOTES.md).\n'
out += 'export const BODY = ' + json.dumps(BODY, indent=1) + ';\n'
open(ROOT+'js/body.js','w').write(out)
