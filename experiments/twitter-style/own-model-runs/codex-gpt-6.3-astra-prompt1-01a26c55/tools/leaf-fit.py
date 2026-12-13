"""Right bank, near leaf width / trajectory and main reflection lobes."""
from pathlib import Path
from PIL import Image
from scipy.optimize import least_squares
import numpy as np
y,x=np.mgrid[978:1002,1390:1476]+.5
def read(path):return np.asarray(Image.open(path).convert('RGB'),float)[978:1002,1390:1476]/255.
a,b=read(Path.home()/'aero-twitter-glass-lab/public/reference.png'),read('artifacts/fix3/detail/browser.png')
u=x-1430.
def g(y,r):return np.exp(-.5*(y/r)**2)
def ramp(a,b,x):
 t=((x-a)/(b-a)).clip(0,1);return t*t*(3-2*t)
def render(z):
 cy,s,bow,w,taper,h,low,high,spark,soft,penumbra,warm,cool,l,sl,offset,dark,deep=z
 v=y-cy-s*u-bow*u*u
 face=w+taper*u
 alpha=ramp(-32.,-9.,u)*ramp(18.,6.,u)*ramp(978.,981.,y)
 reflection=alpha*ramp(face+h,face-h,abs(v))*(low+high*g(u-spark,soft))
 shade=g(u-l,penumbra)*g(v-sl,offset)*ramp(978.,982.,y)*ramp(1002.,999.,y)
 glass=b-np.outer(shade,[warm,cool,deep]).reshape(b.shape)
 return glass+(np.array([.85,.924,.901])-glass)*reflection[:,:,None]
z=[987.7,-.41,.003,2.64,.07,.97,.13,.12,6.,4.,11.,.09,.046,-3.,1.,4.,.12,.078]
bounds=([985.,-.58,-.01,1,0,.52,.02,.05,1.,2.,3.,.01,0.,-13.,-4.,1.,0.,0.],[990.,-.25,.018,4.,.13,1.8,.29,.4,11.,10.,26.,.34,.31,7.,4.,9.,.35,.35])
sol=least_squares(lambda z:(render(z)-a).ravel(),z,bounds=bounds)
print(sol.x.round(5));print(abs(a-b).mean()*255,abs(render(sol.x)-a).mean()*255)

