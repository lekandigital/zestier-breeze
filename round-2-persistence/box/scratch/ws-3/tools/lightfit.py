# Fit light primitive intensities to the residual (ref - render without lights), NNLS on luminance.
# usage: lightfit.py nolights.png   -> rewrites js/lights.js intensities, prints residual stats
import sys, json, re
from PIL import Image
import numpy as np
ROOT='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(ROOT+'reference/reference-full.png').convert('RGB')).astype(float)
base=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
res=(ref-base).mean(axis=2)
spec = json.loads(open('/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools/lights_spec.json').read())
H,W=1024,1535
yy,xx=np.mgrid[0:H,0:W]+0.5
def pattern(p, X, Y):
    x,y,th,L,w,mode,th2 = p['x'],p['y'],p.get('a',0),p.get('L',10),p.get('w',2),p['mode'],p.get('a2',0)
    dx=X-x; dy=Y-y; r=np.sqrt(dx*dx+dy*dy)
    if mode=='glow': return np.exp(-r/L)
    if mode=='core': return np.exp(-r*r/(2*w*w))
    if mode=='ray':
        t=np.radians(th); a=dx*np.cos(t)+dy*np.sin(t); b=-dx*np.sin(t)+dy*np.cos(t)
        along=np.where(a>=0, np.exp(-np.maximum(a,0)/L), np.exp(-(a/w)**2))
        return along*np.exp(-(b/w)**2)
    if mode=='beam':   # soft wide ray with gaussian width growing along the ray
        t=np.radians(th); a=dx*np.cos(t)+dy*np.sin(t); b=-dx*np.sin(t)+dy*np.cos(t)
        ww=w*(1+np.maximum(a,0)/L*0.6)
        along=np.where(a>=0, np.exp(-np.maximum(a,0)/L), np.exp(-(a/4)**2))
        return along*np.exp(-(b/ww)**2)
    if mode=='arc':
        ang=np.degrees(np.arctan2(dy,dx))
        m=np.clip((ang-th)/8,0,1)*np.clip((th2-ang)/8,0,1)
        return np.exp(-((r-L)/w)**2)*m
    if mode=='disc':   # inside of a big circle, fading inward over w px
        ang=np.degrees(np.arctan2(dy,dx))
        m=np.clip((ang-th)/8,0,1)*np.clip((th2-ang)/8,0,1)
        return np.clip((L-r)/3+0.5,0,1)*np.exp(-np.maximum(L-r,0)/w)*m
    if mode=='spark':
        star=np.exp(-np.abs(dy)/(w*0.15))*np.exp(-np.abs(dx)/w)+np.exp(-np.abs(dx)/(w*0.15))*np.exp(-np.abs(dy)/w)
        return 0.6*star+np.exp(-r*r/(w*w*0.25))
    raise ValueError(mode)
groups = spec['groups']
out_prims = []
for g in groups:
    x0,y0,x1,y1 = g['box']
    X=xx[y0:y1,x0:x1]; Y=yy[y0:y1,x0:x1]; target=res[y0:y1,x0:x1]
    mask=np.ones_like(target,bool)
    for (ex0,ey0,ex1,ey1) in g.get('exclude',[]):
        mask &= ~((X>=ex0)&(X<ex1)&(Y>=ey0)&(Y<ey1))
    pats=[pattern(p,X,Y)[mask] for p in g['prims']]
    A=np.stack(pats,1); b=target[mask]
    # NNLS via projected gradient (small problems)
    I=np.maximum(np.linalg.lstsq(A,b,rcond=None)[0],0)
    for it in range(400):
        grad=A.T@(A@I-b); step=1.0/(np.linalg.norm(A,2)**2)
        I=np.maximum(I-step*grad,0)
    before=np.abs(b).mean(); after=np.abs(b-A@I).mean()
    print(f"{g['name']}: residual MAE {before:.2f} -> {after:.2f}  intensities {np.round(I,1).tolist()}")
    for p,i in zip(g['prims'],I):
        q=dict(p); q['I']=round(float(i)/255,4); out_prims.append(q)
open('/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools/lights_fitted.json','w').write(json.dumps(out_prims))
