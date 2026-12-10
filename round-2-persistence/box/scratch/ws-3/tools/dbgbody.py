import sys, json, re
sys.argv = ['x', '/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/shots/raw1.png', '1']
src = open('/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools/fitbody.py').read()
src = src.split("for name, (lvl, rects, nx, ny, T, inset) in S.items():")[0]
exec(src)
from PIL import Image
import numpy as np
R2 = np.asarray(Image.open(ROOT+'shots/raw2.png').convert('RGB')).astype(float)/255
name='window'; (lvl, rects, nx, ny, T, inset) = S[name]
x,y,w,h,r = rects[0]
bd = BODY[name]; px, py = bd['px'], bd['py']; C = np.array(bd['c'])
pts = [(1200,95),(1200,92),(1200,37),(1400,60),(1403,50),(1020,90),(1300,36)]
for (X_, Y_) in pts:
    PX = np.array([[X_+0.5]]); PY = np.array([[Y_+0.5]])
    t = -sd_box(PX, PY, x, y, w, h, r)[0,0]
    inm = t > max(inset, TMAX.get(name, inset))
    ch = [float(sd_box(PX, PY, cx, cy, cw, chh, min(cw,chh)/2*0.6)[0,0]) for (cx,cy,cw,chh) in CHILD[name]]
    lit = bool(LIT[Y_, X_])
    xr = (PX-x)/w; yr = (PY-y)/h
    Wt = rbf_weights(xr.ravel(), yr.ravel(), px, py)
    pred = np.array(T)*raw[Y_, X_] + (Wt @ C)[0]
    print((X_,Y_), 't=%.1f'%t, 'body' if inm else 'rim', 'minchild=%.1f'%min(ch), 'LIT' if lit else '', 'ref', (ref[Y_,X_]*255).astype(int), 'pred', (pred*255).astype(int), 'rendered', (R2[Y_,X_]*255).astype(int))
