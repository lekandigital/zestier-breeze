"""Fit illuminated stalks and shadowed blades viewed through the lower frost.
Each reed is a finite, curved stem with a width, taper and diffuse pigment.
The optical parameters are shared with the display shader.
"""
import numpy as np
from pathlib import Path
from PIL import Image
import json, torch, sys, cv2
from scipy.optimize import minimize
from concurrent.futures import ThreadPoolExecutor
torch.set_num_threads(2)
cv2.setNumThreads(1)
here=Path('artifacts/fix3/frost')
fine='--detail' in sys.argv
source=np.asarray(Image.open((here.parent/'combined' if fine else here)/'browser.png').convert('RGB'),np.float32)
target=np.asarray(Image.open(Path.home()/'aero-twitter-glass-lab/public/reference.png').convert('RGB'),np.float32)
# Prominent foreground blades visible as individual silhouettes.
seeds=[
(441,1001,402,931,21,9),(428,956,400,864,23,4),(458,1001,469,931,4,10),
(487,1002,442,888,20,8),(526,995,462,941,16,4),(523,996,567,916,-8,6),
(507,977,503,904,-20,4),(540,965,502,852,14,4),(574,988,512,903,-15,6),
(616,994,565,891,23,5),(644,994,619,895,7,5),(653,997,707,962,-17,4),
(696,998,655,955,9,3.2),(736,1002,694,901,42,6),
(792,1002,760,920,7,4),(808,994,779,920,27,4),(865,1006,941,905,-7,6),
(930,995,877,925,27,5),(888,986,810,882,22,6),(975,981,925,854,18,5),
(1011,990,1047,894,-12,6),(1025,997,963,896,16,5),(1066,979,1007,884,7,6),
(1118,965,1190,900,38,5),(1210,953,1161,875,12,5),(1213,977,1165,925,-5,6),
(1275,986,1201,862,19,9),(1331,982,1266,874,-6,7),(1367,976,1296,849,16,6),
(1353,978,1338,879,-2,7),(1402,967,1323,856,-4,8),(1459,957,1370,856,9,5),
(1272,930,1344,845,-26,4),(1244,932,1208,856,2,4),(1141,976,1227,874,5,5)]
def ramp(t):
 a=torch.clamp(t,0,1)
 return a*a*(3-2*a)
def tune(n):
 account=n==5
 wing=n>=4
 a,b=(1119,1456) if wing else [(407,577),(577,747),(747,917),(917,1084)][n]
 top,bottom=(858,968) if wing else (846,992)
 if account:a,b,top,bottom=43,350,896,979
 rng=np.random.default_rng((713 if fine else 386)+n)
 sample=[list(s) for s in seeds if a<=s[0]<b]
 if fine:sample=[]
 # Distant plane of short, overlapping, out of focus stems.
 for x in np.arange(a+3,b,(7 if wing else 5) if fine else (9 if wing else 6)):
  y=bottom+rng.uniform(-25,23)
  sample.append([x,y,x+rng.uniform(-60,60),y-rng.uniform(37,86) if fine else y-rng.uniform(57,129),rng.uniform(-20,20),rng.uniform(2.8,5.5) if fine else rng.uniform(3.2,9.)])
 # Optimize in overlapping panels. Retain physical coordinates across seams.
 yy,xx=np.mgrid[top:bottom:2,a:b:2]
 if account:
  mask=((xx-87)**2+(yy-936)**2>34**2)&~((np.abs(xx-316)<24)&(np.abs(yy-936)<15))
  yy,xx=yy[mask],xx[mask]
 goal=torch.tensor((target-source)[yy,xx].reshape(-1,3))
 x=torch.tensor(xx.reshape(-1,1)+.5,dtype=torch.float32)
 y=torch.tensor(yy.reshape(-1,1)+.5,dtype=torch.float32)
 init=torch.tensor(sample,dtype=torch.float32)
 # Seed alternate reeds in shade and light.
 color=torch.tensor([[1.,.62,-.18],[.56,.74,.94],[.04,.45,1.]],dtype=torch.float32)
 sign=torch.ones(len(init),3)
 sign[:,1:]=0
 sign[1::2,0]*=-1
 def draw(w):
  x0,y0,x1,y1,bow,r=(init+w[:,:6]*torch.tensor([16.,15.,21.,22.,32.,2.25])).T
  t=(y-y0)/(y1-y0)
  u=torch.clamp(t,0,1)
  axis=x0+(x1-x0)*u+bow*u*(1-u)
  breadth=r.clamp(min=2.15)
  width=(breadth*(1-.54*u)).clamp(min=1.95)
  alpha=torch.exp(-.5*((x-axis)/width)**2)*ramp((t+.12)/.23)*ramp((1.14-t)/.32)
  rgb=((w[:,6:]*torch.tensor([13.,7.,5.])+sign*2.4)@color)
  if wing: alpha=alpha*1.28
  else:alpha=alpha*(.34+.66*ramp((y-824)/156))
  return alpha@rgb,torch.cat([torch.stack([x0,y0,x1,y1,bow,breadth],1),rgb],1)
 def loss(z):
  w=torch.tensor(z.reshape(-1,9),dtype=torch.float32,requires_grad=True)
  predicted,_=draw(w)
  err=predicted-goal
  cost=(err**2+5.).sqrt().mean()+.00041*(w**2).sum()
  cost.backward()
  return cost.item(),w.grad.numpy().ravel().astype(float)
 fit=minimize(loss,np.zeros(len(init)*9),jac=True,method='L-BFGS-B',
       bounds=[(-1.35,1.35)]*len(init)*9,options={'maxcor':25,'ftol':1e-6})
 p,out=draw(torch.tensor(fit.x.reshape(-1,9),dtype=torch.float32))
 print(n,fit.nit,float(goal.abs().mean()),'to',float((goal-p).abs().mean()),flush=True)
 rows=[]
 for r in out.detach().numpy().tolist():
  if max(map(abs,r[6:]))<.62:continue
  rows.append([round(value,4) for value in r[:6]+[1.28 if wing else 1.,0]+r[6:]+[0]])
 return rows
with ThreadPoolExecutor(max_workers=6) as pool: fitted=list(pool.map(tune,range(6 if fine else 5)))
(here/('detail.json' if fine else 'stalks.json')).write_text(json.dumps({('Reeds' if fine else 'Stalks')+str(n):v for n,v in enumerate(fitted)},indent=1))

