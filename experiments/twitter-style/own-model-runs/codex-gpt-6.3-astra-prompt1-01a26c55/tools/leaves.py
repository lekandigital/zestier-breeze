"""Refine the geometry and focus of drawn grass. Models the material in
meadow.glsl. Only emits updated arguments to the original blade strokes."""
import numpy as np, torch as T, re, sys
from scipy.optimize import minimize
from study import *
T.set_num_threads(1)
P=Path('public/meadow.glsl')
source=P.read_text()
V=pic(sys.argv[1])
def smooth(a,b,x):
 k=((x-a)/(b-a)).clamp(0.,1.)
 return k*k*(3.-2.*k)
def draw(coords,X,Y,bg):
 x1,y1,x2,y2,bend,breadth,foc,r,g,b,opacity=coords.T[:,:,None]
 dx=x2-x1;dy=y2-y1
 l=dx**2+dy**2
 t=(dx*(X-x1)+dy*(Y-y1))/l
 v=(dx*(Y-y1)-dy*(X-x1))/T.sqrt(l)-4*bend*t*(1-t)
 w=breadth*(.074+.98*smooth(-.14,1.13,t))
 f=foc+.07*w
 cov=1-smooth(w-f,w+f,v.abs())
 env=smooth(-.06,.16,t)*(1-smooth(.83,1.07,t))
 gauss=lambda x,s:T.exp(-.5*(x/s)**2)
 edge=gauss(v-.53*w,.43*w+f)
 spine=gauss(v+.14*w,.14*w+.57*f)
 light=(1.115-.18*t+.083*edge-.062*spine)
 shade=gauss(v+w+2.5,f+2)*(1.-cov)
 alpha=opacity*cov*env
 trans=(1.-alpha)*(1.-.15*shade*env*opacity)
 deeper=T.cumprod(trans.flip(0),0).flip(0)
 after=T.cat((deeper[1:],T.ones_like(deeper[:1])),0)
 return deeper[0,:,None]*bg+(after*alpha*light).T@coords[:,7:10]
def fit(name,coords,area):
 x0,y0,x1,y1=area
 yy,xx=np.mgrid[y0:y1,x0:x1]
 idx=((xx+yy)%2==0)
 if name=='Gap':
  for x,y in [(142,849),(236,863)]:idx&=((xx-x)**2+(yy-y)**2>15**2)
 if name=='Bottom':idx&=(xx>31)
 if name=='Right':idx&=(yy!=1001)
 xx,yy=xx[idx],yy[idx]
 x=T.tensor(xx+.5,dtype=T.float32)
 y=T.tensor(yy+.5,dtype=T.float32)
 scale=np.array([7.5,5.,8.,6.,4.3,.47,.53,.087,.075,.026,.23])
 lb=np.array([-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1])
 ub=-lb
 mat=np.tile(scale,(len(coords),1))
 mat[:,5:7]*=coords[:,5:7]
 low=np.array([-100.,0.,-100.,0.,-40.,1.9,.99,.004,.18,.001,.38])
 high=np.array([1600.,1200.,1600.,1200.,40.,19.,9.5,.60,.73,.28,.992])
 base=T.tensor(coords,dtype=T.float32)
 change=T.tensor(mat,dtype=T.float32)
 lower=np.minimum(0.,np.maximum(lb,(low-coords)/mat))
 upper=np.maximum(0.,np.minimum(ub,(high-coords)/mat))
 img=T.tensor(V[yy,xx]/255.,dtype=T.float32)
 desired=T.tensor(R[yy,xx]/255.,dtype=T.float32)
 field=img*.52+T.tensor([.166,.436,.036])*.48
 initial=draw(base,x,y,field)
 strength=T.where(y<1000,.61,1.)[:,None] if name=='Right' else (.76 if name=='Gap' else .91)
 def objective(v):
  q=T.tensor(v.reshape(base.shape),requires_grad=True,dtype=T.float32)
  z=draw(base+change*q,x,y,field)
  error=255*(img+strength*(z-initial)-desired)
  cost=T.sqrt(error.square()+14.).mean()+.009*q.square().sum()
  cost.backward()
  return cost.item(),q.grad.numpy().ravel().astype(float)
 optimum=minimize(objective,np.zeros(coords.size),method='L-BFGS-B',jac=True,bounds=list(zip(lower.ravel(),upper.ravel())),options={'ftol':4e-6,'maxcor':20})
 print(name,round(objective(np.zeros(coords.size))[0],3),'to',round(optimum.fun,3),'steps',optimum.nit,flush=True)
 return coords+mat*optimum.x.reshape(coords.shape)
rx=r'c=mdBlade\(c,p,vec2\(([^)]*)\),vec2\(([^)]*)\),(.*?),vec3\(([^)]*)\),([.0-9]+)\);'
def parse(s):
 return [float(n) for r in s.groups() for n in r.split(',')]
def group(element):
 a=parse(element)
 if a[0]>1100:return 'Right'
 if a[0]>380:return 'Foreground'
 if a[1]>919:return 'Bottom'
 return 'Gap'
def stroke(a):
 return 'c=mdBlade(c,p,vec2(%.3f,%.3f),vec2(%.3f,%.3f),%.3f,%.3f,%.3f,vec3(%.4f,%.4f,%.4f),%.4f);'%tuple(a)
out={}
for key,area in [('Gap',(30,834,378,885)),('Bottom',(31,990,379,1024)),('Foreground',(390,1003,1100,1024)),('Right',(1132,980,1487,1024))]:
 matches=[a for a in re.finditer(rx,source) if group(a)==key]
 opt=fit(key,np.array([parse(a) for a in matches]),area)
 for a,z in zip(matches,opt):out[a[0]]=stroke(z)
text=P.read_text()
for a,b in out.items():
 assert text.count(a)==1
 text=text.replace(a,b)
P.write_text(text)
