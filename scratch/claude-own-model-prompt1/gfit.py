# fit g per stop (fills fixed) for the shell on the three inner gaps: out = fill + g*(blur - fill), linear in g
import numpy as np
from PIL import Image, ImageFilter
R=np.asarray(Image.open('targets/reference.png').convert('RGB'),float)
B6=np.asarray(Image.open('background.png').convert('RGB').filter(ImageFilter.GaussianBlur(6)),float)
Y,H=24,978.8
ts=np.array([0,.07,.1,.2,.3,.45,.6,.75,.87,1.0])
W=(240,248,255)
fills=np.array([(0,60,150),(0,60,150),W,W,W,W,W,(0,90,200),(200,230,255),(200,230,255)],float)
fixed={0:.9,1:.9}
pix=[]
for (x0,y0,x1,y1) in ((1098,102,1105,990),(430,260,1060,269),(1140,838,1440,843)):
    yy,xx=np.mgrid[y0:y1,x0:x1]; pix.append(np.stack([yy.ravel(),xx.ravel()],1))
pix=np.concatenate(pix); t=np.clip((pix[:,0]+.5-Y)/H,0,1)
hat=np.array([np.interp(t,ts,np.eye(len(ts))[k]) for k in range(len(ts))]).T
Bv=B6[pix[:,0],pix[:,1]]; Rv=R[pix[:,0],pix[:,1]]
F=hat@fills                       # fill(t) per pixel
# out = F + G*(B - F) where G = hat@g ; linear in g
A=np.concatenate([hat*(Bv[:,c]-F[:,c])[:,None] for c in range(3)]); b=np.concatenate([Rv[:,c]-F[:,c] for c in range(3)])
free=[k for k in range(len(ts)) if k not in fixed]
bb=b-A[:,list(fixed)]@np.array(list(fixed.values()))
g_free,*_=np.linalg.lstsq(A[:,free],bb,rcond=None)
g=np.zeros(len(ts)); g[free]=np.clip(g_free,.3,1); g[list(fixed)]=list(fixed.values())
pred=A@g; print('rms %.2f'%np.sqrt(((pred-b)**2).mean()))
print('stops: ['+', '.join('[%g, %.2f, [%d, %d, %d]]'%(ts[k],g[k],*fills[k]) for k in range(len(ts)))+']')
