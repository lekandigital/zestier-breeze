# Fit light primitives (screen-blended, RGB) to the reference.
# usage: lightfit2.py nolights.png   -> writes js/lights.js
# target per channel = (ref - base) / (255 - base)   (screen blend: out = base + L (1 - base))
import sys, json
from PIL import Image, ImageFilter
import numpy as np
ROOT='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
refI=Image.open(ROOT+'reference/reference-full.png').convert('RGB')
ref=np.asarray(refI).astype(float)
base=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
refB=np.asarray(refI.filter(ImageFilter.GaussianBlur(2))).astype(float)
tgt=(ref-base)/np.maximum(256-base,12)
H,W=1024,1535
yy,xx=np.mgrid[0:H,0:W]+0.5
def pattern(p, X, Y):
    x,y,th,L,w,mode,th2 = p['x'],p['y'],p.get('a',0),p.get('L',10),p.get('w',2),p['mode'],p.get('a2',0)
    dx=X-x; dy=Y-y; r=np.sqrt(dx*dx+dy*dy)
    clip=np.clip(Y-th2+0.5,0,1) if th2>0 else 1.0
    if mode=='glow': return np.exp(-r/L)*clip
    if mode=='core': return np.exp(-r*r/(2*w*w))*clip
    if mode in ('ray','beam'):
        t=np.radians(th); a=dx*np.cos(t)+dy*np.sin(t); b=-dx*np.sin(t)+dy*np.cos(t)
        if mode=='ray':
            along=np.where(a>=0, np.exp(-np.maximum(a,0)/L), np.exp(-(a/w)**2))
            return along*np.exp(-(b/w)**2)
        ww=w*(1+np.maximum(a,0)/L*0.6)
        along=np.where(a>=0, np.exp(-np.maximum(a,0)/L), np.exp(-(a/4)**2))
        return along*np.exp(-(b/ww)**2)
    if mode in ('arc','disc'):
        ang=np.degrees(np.arctan2(dy,dx))
        m=np.clip((ang-th)/8,0,1)*np.clip((th2-ang)/8,0,1)
        if mode=='arc': return np.exp(-((r-L)/w)**2)*m
        return np.clip((L-r)/3+0.5,0,1)*np.exp(-np.maximum(L-r,0)/w)*m
    if mode=='spark':
        star=np.exp(-np.abs(dy)/(w*0.15))*np.exp(-np.abs(dx)/w)+np.exp(-np.abs(dx)/(w*0.15))*np.exp(-np.abs(dy)/w)
        return 0.6*star+np.exp(-r*r/(w*w*0.25))
    raise ValueError(mode)

# edge / icon mask (pixels with strong local structure in the reference), kept near light centres
edge=np.abs(ref-refB).max(2)>14
spec=json.load(open('/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools/lights2_spec.json'))
out=[]
for g in spec['groups']:
    if g.get('fixed'):
        tint=g.get('tint',[1,1,1])
        for q in g['prims']:
            q=dict(q); I=q['I']; tt=q.pop('tint',tint); q['I']=I if isinstance(I,list) else [round(I*t,3) for t in tt]; out.append(q)
        continue
    x0,y0,x1,y1=g['box']
    X=xx[y0:y1,x0:x1]; Y=yy[y0:y1,x0:x1]
    mask=np.ones(X.shape,bool)
    if g.get('edges',True): mask&=~edge[y0:y1,x0:x1]
    for (ex0,ey0,ex1,ey1) in g.get('exclude',[]):
        mask&=~((X>=ex0)&(X<ex1)&(Y>=ey0)&(Y<ey1))
    for (kx,ky,kr) in g.get('keep',[]):
        mask|=(X-kx)**2+(Y-ky)**2<kr*kr
    for (ex0,ey0,ex1,ey1) in g.get('hard_exclude',[]):
        mask&=~((X>=ex0)&(X<ex1)&(Y>=ey0)&(Y<ey1))
    A=np.stack([pattern(p,X,Y)[mask] for p in g['prims']],1)
    tint=np.array(g.get('tint',[1,1,1]),float)
    b=np.clip(tgt[y0:y1,x0:x1][mask].mean(1),-0.3,1.0)
    I=np.maximum(np.linalg.lstsq(A,b,rcond=None)[0],0)
    step=1.0/(np.linalg.norm(A,2)**2)
    for it in range(3000):
        I=np.maximum(I-step*(A.T@(A@I-b)),0)
    print(f"{g['name']}: residual {np.abs(b).mean():.3f} -> {np.abs(b-A@I).mean():.3f}", np.round(I,2).tolist())
    Is=I[:,None]*tint[None,:]
    for p,I in zip(g['prims'],Is):
        if I.max()<0.01: continue
        q=dict(p); q['I']=[round(float(v),3) for v in I]; out.append(q)
print(len(out),'lights')
js="""// Light primitives drawn over the finished glass, screen-blended (stage px; see LIGHT_FS in glass-webgl.js).
//   glow  exp(-r/L)            core   gaussian, width w
//   ray   one-sided streak from (x, y) at angle a (deg), falloff L, half-width w
//   beam  soft widening shaft  arc    ring of radius L, width w, between angles a..a2
//   disc  inside of a big circle fading over w      spark  four-point star of size w
// I is the RGB intensity. Positions follow the sun glints and sparkles of the mockup;
// intensities were fitted to it (see NOTES.md).
export const LIGHT_TINT = [1, 1, 1];
export const LIGHTS = [
"""
for p in out:
    keys=['mode','x','y','a','L','w','a2','I']
    js+='  { '+', '.join(f"{k}: {json.dumps(p[k])}" for k in keys if k in p)+' },\n'
js+='];\n'
open(ROOT+'js/lights.js','w').write(js)
