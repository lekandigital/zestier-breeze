import sys, ast
import numpy as np
from PIL import Image, ImageFilter
R=np.asarray(Image.open('targets/reference.png').convert('RGB'),float)
B6=np.asarray(Image.open('background.png').convert('RGB').filter(ImageFilter.GaussianBlur(6)),float)
Y,H=24,978.8
st=ast.literal_eval(sys.argv[1])
tt=[s[0] for s in st]
def pred(ys,xs):
    t=np.clip((ys+.5-Y)/H,0,1); g=np.interp(t,tt,[s[1] for s in st]); F=np.stack([np.interp(t,tt,[s[2][c] for s in st]) for c in range(3)],-1)
    return g[...,None]*B6[ys,xs]+(1-g[...,None])*F
tot=[]
for name,(x0,x1,y0,y1,step) in {'vgap':(1098,1105,102,990,55),'cfgap':(430,1060,262,267,5),'rbgap':(1140,1440,838,843,5)}.items():
    for ya in range(y0,y1,step):
        yb=min(ya+step,y1); yy,xx=np.mgrid[ya:yb,x0:x1]
        r=R[yy,xx].reshape(-1,3); p=pred(yy,xx).reshape(-1,3)
        tot.append(((r-p)**2).mean())
        print('%5s y%4d t%.2f ref %3.0f %3.0f %3.0f pred %3.0f %3.0f %3.0f  d %+4.0f %+4.0f %+4.0f'%(name,ya,(ya-Y)/H,*r.mean(0),*p.mean(0),*(r.mean(0)-p.mean(0))))
print('rms', np.sqrt(np.mean(tot)))
