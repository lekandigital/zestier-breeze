# Fit per-side rim profiles (js/rims.js) for the glass surfaces of one level.
# usage: rimlut.py shots/rawL.png L
# Model, for a pixel at distance t from the edge (stage px, + inside) with outward normal g:
#   final = A(t,g) * X + B(t,g)       X = refracted backdrop inside (t >= 0), the frame underneath outside
#   A, B = side-weighted (top, bottom, left, right) piecewise-linear profiles sampled at t0 + k
#   inside, the profile hands over to the body (T*seen + field) over [tmax-2, tmax]
import sys, json, re
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
from PIL import Image
import numpy as np
from lightsmap import light_map, unlit
ROOT='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
raw = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)/255
raw0 = raw.copy()   # 'raw' also collects earlier siblings' outside tints (see the end of the loop)
LEVEL = int(sys.argv[2])
LMAP = light_map()
ref = unlit(np.asarray(Image.open(__import__('os').environ.get('REF', ROOT+'reference/reference-full.png')).convert('RGB')).astype(float)/255, LMAP)
LIT = LMAP.max(axis=2) > 0.5
H, W = 1024, 1535
yy, xx = np.mgrid[0:H, 0:W] + 0.5
# outside, the profile may only act this close to the edge: over the wallpaper (level 1) the reference's
# backdrop differs, so keep it tight there; nested surfaces sit on fitted glass and may shade more of it
# (the narrow gaps between siblings are left to the parent's body field, which has extra grid lines there)
N, T0 = 22, -6.5
TFREE = -2.5 if LEVEL == 1 else -6.0
# name: (level, rects (x,y,w,h,r), tmax)
S = {
 'sidebar':   (1, [(27,27,335,806,34)], 10),
 'account':   (1, [(31,886,331,103,26)], 9),
 'window':    (1, [(383,25,1103,977,34)], 9),
 'navActive': (2, [(55,122,283,48,24)], 6),
 'cta':       (2, [(55,741,276,58,29)], 6),
 'acctAvatar':(2, [(56,905,61,61,30.5)], 4),
 'search':    (2, [(1046,42,348,42,21)], 7),
 'settings':  (2, [(1412,40,45,45,22.5)], 6),
 'compose':   (2, [(397,96,697,162,24)], 10),
 'feed':      (2, [(397,271,697,726,22)], 9),
 'trends':    (2, [(1109,102,357,731,26)], 12),
 'who':       (2, [(1109,847,357,131,22)], 8),
 'audience':  (3, [(836,194,133,42,21)], 5),
 'composePost':(3, [(984,194,88,42,21)], 5),
 'avatar':    (3, [(420.5,292.8,61,61,30.5),(420.5,426.6,61,61,30.5),(420.5,596.3,61,61,30.5)], 4),
 'card':      (3, [(1131,178,312,131,22)], 8),
 'showMore':  (3, [(1403,776,35,35,17.5)], 5),
 'thumb':     (4, [(1141,189,105,109,16)], 5),
}
CHILD = {
 'sidebar': [(55,122,283,48,24),(55,741,276,58,29)], 'account': [(56,905,61,61,30.5)],
 'window': [(1046,42,348,42,21),(1412,40,45,45,22.5),(397,96,697,162,24),(397,271,697,726,22),(1109,102,357,731,26),(1109,847,357,131,22)],
 'compose': [(836,194,133,42,21),(984,194,88,42,21)],
 'feed': [(420.5,292.8,61,61,30.5),(420.5,426.6,61,61,30.5),(420.5,596.3,61,61,30.5)],
 'trends': [(1131,178,312,131,22),(1403,776,35,35,17.5)],
 'card': [(1141,189,105,109,16)],
}
# more control points where the rim's brightness changes quickly along a side
MOVR = {'search': 12}
# HTML content that sits near edges (icons, dots, separators): keep it out of the fit
CONTENT = [(1066,47,1094,76),(1420,47,1452,79),(296,928,338,946),(1410,786,1434,802)]
# small bubbles drawn on top (level 99)
BUBBLES = [(18,28,7),(309.7,257,14.1),(322.5,603,7.5),(278.8,640,14.8),(141,848,13),(236,862,12),(1510,217,9),(1511,368.8,16.2),(1514.5,865.5,15.5),(1430,140,6),(1447,163,8)]

def sd_box(px, py, x, y, w, h, r):
    cx, cy = x + w/2, y + h/2
    qx = np.abs(px-cx) - w/2 + r; qy = np.abs(py-cy) - h/2 + r
    return np.sqrt(np.maximum(qx,0)**2 + np.maximum(qy,0)**2) + np.minimum(np.maximum(qx,qy),0) - r
def grad_box(px, py, x, y, w, h, r):
    cx, cy = x + w/2, y + h/2
    sx = np.where(px-cx < 0, -1.0, 1.0); sy = np.where(py-cy < 0, -1.0, 1.0)
    qx = np.abs(px-cx) - w/2 + r; qy = np.abs(py-cy) - h/2 + r
    corner = (qx > 0) & (qy > 0)
    ln = np.sqrt(np.maximum(qx,0)**2 + np.maximum(qy,0)**2) + 1e-9
    gx = np.where(corner, sx*qx/ln, np.where(qx > qy, sx, 0.0))
    gy = np.where(corner, sy*qy/ln, np.where(qx > qy, 0.0, sy))
    return gx, gy

# body fields (to know the colour the profile hands over to)
bodyjs = open(ROOT+'js/body.js').read()
BODY = json.loads(re.search(r'export const BODY = (\{.*\});', bodyjs, re.S).group(1))
def to_index(v, pos):
    idx = np.zeros_like(v)
    for a, b in zip(pos[:-1], pos[1:]): idx += np.clip((v - a)/max(b - a, 1e-5), 0, 1)
    return idx
def body_field(name, xr, yr):
    bd = BODY[name]; px, py = bd['px'], bd['py']
    gx = to_index(xr, px); gy = to_index(yr, py)
    Ws = []
    for j in range(len(py)):
        for i in range(len(px)):
            Ws.append(np.exp(-((gx-i)**2 + (gy-j)**2)*1.39))
    Wm = np.stack(Ws, -1); Wm /= Wm.sum(-1, keepdims=True)
    return Wm @ np.array(bd['c'])

rimsjs = open(ROOT+'js/rims.js').read() if __import__('os').path.exists(ROOT+'js/rims.js') else ''
m = re.search(r'export const RIMS = (\{.*\});', rimsjs, re.S)
RIMS = json.loads(m.group(1)) if m else {}

for name, (lvl, rects, tmax) in S.items():
    if lvl != LEVEL: continue
    r_ = rects[0]
    M = MOVR.get(name) or int(min(9, max(3, round(max(r_[2], r_[3]) / 150) + 1)))   # profiles along each side, ~150 px apart
    nU = 4*M*N*4
    AtA = np.zeros((nU, nU)); Atb = np.zeros(nU); npx = 0; sse0 = 0
    T = np.array(BODY[name]['T']) if name in BODY else np.ones(3)
    for (x, y, w, h, r) in rects:
        x0, y0 = int(np.floor(x + T0 - 1)), int(np.floor(y + T0 - 1))
        x1, y1 = int(np.ceil(x + w - T0 + 1)), int(np.ceil(y + h - T0 + 1))
        PX = xx[y0:y1, x0:x1]; PY = yy[y0:y1, x0:x1]
        d = sd_box(PX, PY, x, y, w, h, r); t = -d
        gx, gy = grad_box(PX, PY, x, y, w, h, r)
        mask = (t >= T0) & (t <= tmax) & ~LIT[y0:y1, x0:x1]
        for (cx, cy, cw, ch, cr) in CHILD.get(name, []):
            mask &= sd_box(PX, PY, cx, cy, cw, ch, cr) > 7.5
        for (bx0, by0, bx1, by1) in CONTENT:
            mask &= ~((PX >= bx0) & (PX < bx1) & (PY >= by0) & (PY < by1))
        for (bx, by, br) in BUBBLES:
            mask &= (PX-bx)**2 + (PY-by)**2 > (br+2)**2
        X = raw[y0:y1, x0:x1][mask]; Rf = ref[y0:y1, x0:x1][mask]
        tt = t[mask]; GX = gx[mask]; GY = gy[mask]
        X = np.where(tt[:, None] >= 0, raw0[y0:y1, x0:x1][mask], X)   # inside: the surface's own backdrop
        xr = np.clip((PX[mask]-x)/w, 0, 1); yr = np.clip((PY[mask]-y)/h, 0, 1)
        s = np.clip((tt - (tmax-2))/2, 0, 1); s = s*s*(3-2*s)
        if name in BODY:
            body = T[None,:]*X + body_field(name, xr, yr)
        else:
            body = X
        alpha = np.where(tt < 0, np.clip((tt - T0)/3, 0, 1), 1.0)   # outside, the shader fades the profile in
        tgt = Rf - s[:,None]*body - (1 - alpha)[:,None]*X
        ws = np.stack([np.maximum(-GY,0), np.maximum(GY,0), np.maximum(-GX,0), np.maximum(GX,0)], 1)**2
        ws /= np.maximum(ws.sum(1, keepdims=True), 1e-9)
        f = np.clip(tt - T0, 0, N - 1.001); k0 = np.floor(f).astype(int); fr = f - k0
        P = len(tt); npx += P
        for c0 in range(0, P, 2000):
            sl = slice(c0, min(P, c0+2000)); p = sl.stop - sl.start
            A = np.zeros((3*p, nU))
            for side in range(4):
                u = (xr if side < 2 else yr)[sl] * (M - 1)
                m0 = np.minimum(np.floor(u).astype(int), M - 2); fm = u - m0
                for (mm, mw) in ((m0, 1-fm), (m0+1, fm)):
                    for (kk, lw) in ((k0[sl], 1-fr[sl]), (k0[sl]+1, fr[sl])):
                        wgt = (1 - s[sl]) * alpha[sl] * ws[sl, side] * lw * mw
                        base = ((side*M + mm)*N + kk)*4
                        for c in range(3):
                            rows = np.arange(p)*3 + c
                            np.add.at(A, (rows, base), wgt * X[sl, c])
                            np.add.at(A, (rows, base + 1 + c), wgt)
            b = tgt[sl].reshape(-1)
            AtA += A.T @ A; Atb += A.T @ b; sse0 += (b*b).sum()
    avg = np.trace(AtA)/nU + 1e-9
    a0 = np.zeros(nU); Reg = np.zeros(nU)
    bx, by, bw, bh, _ = rects[0]
    for side in range(4):
        for mm in range(M):
            for k in range(N):
                tk = T0 + k; i = ((side*M + mm)*N + k)*4
                # prior: identity outside; inside, what the body alone would give at this node
                if tk < 0:
                    a0[i] = 1.0
                else:
                    a0[i] = float(T.mean())
                    if name in BODY:
                        u = mm/(M-1); d = min(tk, min(bw, bh)/2)
                        px_, py_ = [(bx + u*bw, by + d), (bx + u*bw, by + bh - d), (bx + d, by + u*bh), (bx + bw - d, by + u*bh)][side]
                        a0[i+1:i+4] = body_field(name, np.array([(px_-bx)/bw]), np.array([(py_-by)/bh]))[0]
                # pinned: beyond the reach outside, and past the hand-over to the body inside (the data barely
                # see those nodes, and free values there turn into thin bright arcs at the hand-over)
                strong = tk < TFREE or tk > tmax
                Reg[i] = avg * (10 if strong else 0.01)         # A -> prior: when the backdrop barely varies,
                Reg[i+1:i+4] = avg * (10 if strong else 0.001)  # prefer explaining the colour with B
    R2 = np.diag(Reg)
    # smoothness along the side (neighbouring control points)
    lam_m = 0.02 * np.trace(AtA)/nU
    for side in range(4):
        for mm in range(M-1):
            for k in range(N):
                for c in range(4):
                    i = ((side*M + mm)*N + k)*4 + c; j = ((side*M + mm + 1)*N + k)*4 + c
                    R2[i,i] += lam_m; R2[j,j] += lam_m; R2[i,j] -= lam_m; R2[j,i] -= lam_m
    sol = np.linalg.solve(AtA + R2, Atb + Reg*a0)
    sse = sol @ AtA @ sol - 2*sol @ Atb + sse0
    print(f"{name}: {npx} px, rms {np.sqrt(max(sse,0)/(3*npx))*255:.2f} (target rms {np.sqrt(sse0/(3*npx))*255:.2f})")
    texels = []
    for side in range(4):
        for mm in range(M):
            for k in range(N):
                i = ((side*M + mm)*N + k)*4
                a, br, bg, bb = sol[i:i+4]
                texels += [round(float(br),4), round(float(bg),4), round(float(bb),4), round(float(a),4)]
    RIMS[name] = {'n': N, 'm': M, 't0': T0, 'tmax': tmax, 'd': texels}
    # later siblings are drawn over this surface's outside tint (the shader blends A * dst + B), so give
    # them the tinted frame as their 'X' there
    for (x, y, w, h, r) in rects:
        x0, y0 = int(np.floor(x + T0 - 1)), int(np.floor(y + T0 - 1))
        x1, y1 = int(np.ceil(x + w - T0 + 1)), int(np.ceil(y + h - T0 + 1))
        PX = xx[y0:y1, x0:x1]; PY = yy[y0:y1, x0:x1]
        t = -sd_box(PX, PY, x, y, w, h, r); gx, gy = grad_box(PX, PY, x, y, w, h, r)
        om = (t >= T0) & (t < 0)
        tt = t[om]; GX = gx[om]; GY = gy[om]
        xr = np.clip((PX[om]-x)/w, 0, 1); yr = np.clip((PY[om]-y)/h, 0, 1)
        ws = np.stack([np.maximum(-GY,0), np.maximum(GY,0), np.maximum(-GX,0), np.maximum(GX,0)], 1)**2
        ws /= np.maximum(ws.sum(1, keepdims=True), 1e-9)
        f = np.clip(tt - T0, 0, N - 1.001); k0 = np.floor(f).astype(int); fr = f - k0
        Aout = np.zeros(len(tt)); Bout = np.zeros((len(tt), 3))
        for side in range(4):
            u = (xr if side < 2 else yr) * (M - 1)
            m0 = np.minimum(np.floor(u).astype(int), M - 2); fm = u - m0
            for (mm, mw) in ((m0, 1-fm), (m0+1, fm)):
                for (kk, lw) in ((k0, 1-fr), (k0+1, fr)):
                    base = ((side*M + mm)*N + kk)*4; wgt = ws[:, side]*lw*mw
                    Aout += wgt*sol[base]
                    Bout += wgt[:, None]*np.stack([sol[base+1], sol[base+2], sol[base+3]], 1)
        al = np.clip((tt - T0)/3, 0, 1)
        Xo = raw[y0:y1, x0:x1][om]
        raw[y0:y1, x0:x1][om] = al[:, None]*(Aout[:, None]*Xo + Bout) + (1 - al[:, None])*Xo

out = '// Rim profiles: for each surface, side (top, bottom, left, right) and m control points along the side,\n// colour = A(t) * seen + B(t) '
out += 'at distance t from the edge (texel k is t = t0 + k; rgb = B, a = A). Fitted to the mockup (NOTES.md).\n'
out += 'export const RIMS = ' + json.dumps(RIMS, separators=(',', ':')) + ';\n'
open(ROOT+'js/rims.js','w').write(out)
