from study import *
from scipy.optimize import least_squares
def fit(name,x0,y0,sx,sy,radius,n):
 y,x=np.mgrid[:round(radius*1.1),:round(radius*1.1)]
 X=x0+sx*x-(1 if sx<0 else 0)
 Y=y0+sy*y-(1 if sy<0 else 0)
 shade=r[Y,X,1]
 def sdf(params,x=x+.5,y=y+.5):
  a,b,rad,p=params
  dx=np.maximum(0,rad+a-x);dy=np.maximum(0,rad+b-y)
  g=(dx**p+dy**p)**(1/p)
  return (g-rad)*((g+1e-6)**(p-1))/np.sqrt(dx**(2*p-2)+dy**(2*p-2)+1e-6)
 v=np.array([0.,0.,radius,n])
 for j in range(4):
  d=sdf(v)
  mask=(shade<4)&(np.abs(d+1.95)<(7 if j==0 else 4))
  def err(z):
   return sdf(z)[mask]+1.95
  ls=least_squares(err,v,bounds=([-1.,-1.,radius*.6,1.8],[1.,1.,radius*1.35,2.7]))
  v=ls.x
 print(name, np.round(v,2),'N',mask.sum(),np.std(err(v)).round(2))
fit('main',720,1889,1,-1,100,2.4)
fit('lyrics',3274,446,-1,1,100,2.4)
fit('album',580,181,1,1,100,2.4)
fit('middle',1246,1803,1,1,53,2.4)
fit('outer',1079,1819,1,1,47,2.)

