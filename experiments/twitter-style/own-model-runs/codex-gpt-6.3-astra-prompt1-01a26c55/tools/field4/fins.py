"""Fit the directional lighting of individual drawn, bowed grass blades.
Records contain centre, direction, spread, curvature and the amplitudes
of transmitted sunlight, shadow, and sky glint. Only the botanical
parameters are used by the renderer.
"""
from apply import pub,dest,root
from pathlib import Path
import numpy as np, ctypes as c, json, sys
from PIL import Image
from guides import axes
from scipy.optimize import minimize
from multiprocessing import get_context
sun=np.array([.85,.79,.085])
def img(f):return np.asarray(Image.open(f).convert('RGB')).astype(float)
R=img(Path.home()/'aero-twitter-glass-lab/public/reference.png')
A=img(dest.parent/'loft/browser.png')
M={}
for f in ['materials','highlights','frost']:M.update(json.loads((pub/(f+'.json')).read_text()))
def ramp(a,b,x):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def camera(key,x,y):
 if key=='Gap':
  al=ramp(832,835,y)*ramp(887,883,y)*ramp(22,36,x)*ramp(370,353,x)
  return al*ramp(14,16,np.hypot(x-142,y-849))*ramp(13,15,np.hypot(x-236,y-863))
 if key=='Foot':return ramp(988,992,y)*ramp(405,385,x)
 if key=='Shore':return ramp(640,666,y)*ramp(992,987,y)*ramp(33,24,x)
 if key=='East':return ramp(685,715,y)*ramp(1483,1490,x)*ramp(16,18,np.hypot(x-1514,y-865))
 if key=='Bank':
  return ramp(978,981,y)*ramp(1081,1102,x)*ramp(1490,1476,x)*(1-ramp(993,996,y)*ramp(1004,1001,y))*ramp(1459,1449,x)
 if key=='Strait':return ramp(361,365,x)*ramp(385,380,x)*ramp(717,772,y)*ramp(991,983,y)
 if key=='Shelf':return ramp(833,835,y)*ramp(848,845,y)*ramp(1103,1119,x)*ramp(1467,1451,x)
 if key=='Account':return ramp(893,903,y)*ramp(982,975,y)*ramp(37,51,x)*ramp(355,342,x)*ramp(30,36,np.hypot(x-87,y-937))
 if key=='Side':return ramp(854,863,y)*ramp(974,966,y)*ramp(1115,1127,x)*ramp(1461,1449,x)
 if key=='Central':return ramp(1001,1004,y)*ramp(390,404,x)*ramp(754,735,x)
 if key=='Middle':return ramp(1001,1004,y)*ramp(735,754,x)*ramp(1103,1080,x)
def guides(key):
 rows=list(axes[key])
 for k in {'East':['Dawn','Dusk'],'Account':[],'Side':[]}.get(key,[key]):
  for x,y,X,Y,b,w,f,*extra in M.get('Tuft'+k,[]):
   rows.append([x,y,X,Y,min(9,.65*w+.16*f),b])
 if key in ('Account','Side'):
  for x,y,X,Y,b,w,*extra in M['Reeds'+('4' if key=='Side' else '5')]:
   rows.append([x,y,X,Y,w,-b/4])
 return rows
def model(key):
 x,y=np.meshgrid(np.arange(1535)+.5,np.arange(500,1024)+.5)
 w=camera(key,x,y)
 yl,xl=np.nonzero(w>0)
 y0,x0=500+yl.min(),xl.min()
 h,b=int(yl.ptp()+1) if hasattr(yl,'ptp') else int(np.ptp(yl)+1),int(np.ptp(xl)+1)
 sl=np.s_[y0:y0+h,x0:x0+b]
 fg=A[sl];under=fg/255.
 coverage=w[yl.min():yl.max()+1,x0:x0+b,None]
 return sl,fg,coverage,x0,y0,h,b
def fit(key):
 sl,fg,coverage,x0,y0,h,b=model(key)
 sky=1-fg/255.;leaf=fg/255.
 soft=key in ('Account','Side')
 collection=[]
 for x,y,X,Y,w,bow in guides(key):
  L=max(1,np.hypot(X-x,Y-y))
  t=np.arctan2(Y-y,X-x)
  at=np.clip(np.dot([(x0+b/2)-x,(y0+h/2)-y],[np.cos(t),np.sin(t)])/L,.23,.78)
  if key not in ('Shore','Strait','Shelf','East','Foot','Bank','Central','Middle','Gap'):at=.5
  cx=x+at*(X-x)-4*bow*at*(1-at)*np.sin(t)
  cy=y+at*(Y-y)+4*bow*at*(1-at)*np.cos(t)
  t+=np.arctan(4*bow*(1-2*at)/L)
  length=min(27,max(3.35,.255*L))
  w=np.clip(w,1.35 if soft else .63,length*.80)
  curve=-4*bow*(length/L)**2
  # A softly shaded face and one narrower, glancing edge.
  collection.append([cx,cy,t,length,w,curve,0,0,0])
  if not soft and L>19:
   collection.append([cx-.74*w*np.sin(t),cy+.74*w*np.cos(t),t,length*.69,max(.64,.36*w),curve*.47,0,0,0])
 a=np.array(collection);n=len(a)
 q=np.array([min(8.,h/3),min(7.,h/3),.3,5.,1.6,.6,14.,19.,10.])
 s=np.tile(q,(n,1))
 s[:,3]=a[:,3]*.31;s[:,4]=a[:,4]*.37;s[:,2]=np.minimum(.39,(a[:,4]+1.)/a[:,3]*.39)
 s[:,5]=np.minimum(a[:,4]*.45,.96)
 limits=np.array([16.,15.,.56,17.,6.,1.8,63.,65.,77.])
 lo=a-limits;hi=a+limits
 lo[:,3]=np.maximum(5. if soft else 2.5,a[:,3]*.43);lo[:,4]=np.maximum(1.65 if soft else .52,a[:,4]*.34)
 hi[:,3]=np.minimum(39,a[:,3]*2.5);hi[:,4]=np.minimum(14,a[:,4]*2.6)
 if soft:lo[:,6:]=-23.;hi[:,6:]=23.
 ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
 fn=c.CDLL(str(dest/'leaf.so')).illuminate
 fn.argtypes=[ptr,c.c_int,c.c_int,c.c_int,c.c_double,c.c_double,ptr,ptr,c.c_bool];fn.restype=None
 def objective(raw,finish=False):
    v=np.ascontiguousarray(a+raw.reshape(n,-1)*s)
    energy=np.zeros(fg.shape);g=np.zeros(v.shape)
    fn(v,n,b,h,x0+.5,y0+.5,energy,g,False)
    lit=energy[:,:,0,None]*sun-energy[:,:,1,None]*leaf+energy[:,:,2,None]*sky
    actual=fg+lit*coverage
    if finish:return actual,v
    err=actual-R[sl]
    smooth=np.sqrt(err**2+2.35**2)
    cost=(smooth+.036*err**2).sum()+.133*np.dot(raw,raw)
    dr=(err/smooth+.072*err)*coverage
    dE=np.stack([dr@sun,-np.sum(leaf*dr,axis=2),np.sum(sky*dr,axis=2)],2)
    fn(v,n,b,h,x0+.5,y0+.5,dE,g,True)
    return cost,(g*s).flatten()+.266*raw
 bounds=list(zip(((lo-a)/s).flatten(),((hi-a)/s).flatten()))
 fit=minimize(objective,np.zeros(a.size),method='L-BFGS-B',jac=True,bounds=bounds,options={'ftol':1e-8,'maxiter':350,'maxcor':13})
 F,v=objective(fit.x,True)
 def score(P):return round(np.sum(np.abs(P-R[sl])*coverage)/(coverage.sum()*3),3)
 print(key,n,score(fg),score(F),fit.nit,flush=True)
 np.save(dest/(key+'-leaf.npy'),v)
def combine(title="sun"):
 out={};preview=A.copy()
 for key in axes:
    sl,fg,coverage,x0,y0,h,b=model(key)
    y,x=np.mgrid[y0:y0+h,x0:x0+b]+.5
    v=np.load(dest/(key+'-leaf.npy'))
    rows=[]
    for X,Y,t,l,w,k,u,d,a in v:
       if max(abs(u),abs(d),abs(a))<.9:continue
       cs,sn=np.cos(t),np.sin(t)
       rows.append([X,Y,cs,sn,l,w,k,4.15*l,u,d,a,0])
       q=(cs*(x-X)+sn*(y-Y))/l
       r=(-sn*(x-X)+cs*(y-Y)-k*q*q)/w
       preview[sl]+=coverage*np.exp(-.5*(q**2+r**2))[:,:,None]*(sun*u-d*fg/255.+a*(1.-fg/255.))
    out['Sun'+key]=np.round(rows,5).tolist()
 (dest/(title+".json")).write_text(json.dumps(out))
 Image.fromarray(np.uint8(np.clip(np.round(preview),0,255))).save(dest/(title+"-preview.png"))
if __name__=='__main__':
 if sys.argv[1:]!=['preview']:
    with get_context('fork').Pool(10) as pool:pool.map(fit,sys.argv[1:] or list(axes))
 combine()
