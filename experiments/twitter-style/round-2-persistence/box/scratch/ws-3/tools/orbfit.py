# Fit the parametric orb look (see ORB in glass-webgl.js) to the mockup: centre, radius and 22 shading numbers.
# usage: orbfit.py backdrop.png   (backdrop = a shot where the orb is drawn; only pixels outside the orb are used from it)
import sys, json, numpy as np
from PIL import Image
from scipy.optimize import least_squares
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)/255
bgi=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)/255
X0,Y0,X1,Y1=286,234,334,281
ss=4
yy,xx=np.mgrid[Y0:Y1,X0:X1]
sub=(np.arange(ss)+0.5)/ss
def smoothstep(a,b,x): t=np.clip((x-a)/(b-a+1e-9),0,1); return t*t*(3-2*t)
def render(p):
    cx,cy,Rr=p[0:3]; top=p[3:6]; bot=p[6:9]; g0,g1=p[9:11]
    rc,wc,aw,sc=p[11:15]; ri,wi,st,sb=p[15:19]; rim=p[19:22]; oe0,so=p[22:24]; oc=p[24:27]
    acc=np.zeros(yy.shape+(3,)); cov=np.zeros(yy.shape)
    for sy in sub:
        for sx in sub:
            qx=(xx+sx-cx)/Rr; qy=(yy+sy-cy)/Rr; rr=np.hypot(qx,qy)
            inside=(rr<1.0).astype(float)
            col=top+(bot-top)*smoothstep(g0,g1,qy)[...,None]
            ang=np.arctan2(qy,qx)
            c=np.exp(-((rr-rc)/wc)**2)*np.exp(-((ang+np.pi/2)/aw)**2)
            col=col+(1-col)*np.clip(sc*c,0,1)[...,None]
            r_=np.exp(-((rr-ri)/wi)**2)*(st+(sb-st)*(qy*0.5+0.5))
            col=col+(rim-col)*np.clip(r_,0,1)[...,None]
            o=smoothstep(oe0,1.0,rr)
            col=col+(oc-col)*np.clip(so*o,0,1)[...,None]
            acc+=col*inside[...,None]; cov+=inside
    cov/=ss*ss; acc/=ss*ss
    return acc+(1-cov)[...,None]*bgi[Y0:Y1,X0:X1]
p0=np.array([309.7,257,14.6, 0.42,0.74,1.0, 0.12,0.505,0.965, -0.95,0.05, 0.80,0.06,0.7,0.9, 0.9,0.05,0.3,0.3, 0.55,0.82,1.0, 0.93,0.8, 0.02,0.42,0.78])
lo=np.array([306,254,12, 0,0,0, 0,0,0, -1.5,-0.6, 0.5,0.02,0.2,0, 0.6,0.02,0,0, 0,0,0, 0.7,0, 0,0,0])
hi=np.array([313,260,17, 1,1,1, 1,1,1, 0.0,1.0, 0.98,0.3,2.0,1.5, 1.0,0.2,1,1, 1,1,1, 0.995,1, 1,1,1])
res=least_squares(lambda p:(render(p)-ref[Y0:Y1,X0:X1]).ravel(), p0, bounds=(lo,hi), diff_step=1e-3, max_nfev=400)
p=res.x
print('box mae before %.2f after %.2f' % (np.abs(render(p0)-ref[Y0:Y1,X0:X1]).mean()*255, np.abs(render(p)-ref[Y0:Y1,X0:X1]).mean()*255))
print('current shot box mae %.2f' % (np.abs(bgi[Y0:Y1,X0:X1]-ref[Y0:Y1,X0:X1]).mean()*255))
print(json.dumps([round(float(v),4) for v in p]))
