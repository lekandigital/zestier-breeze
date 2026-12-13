"""Measure the size and strength of secondary starbursts against a background capture."""
from pathlib import Path
import cv2,sys,numpy as np
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[2]
a,b=[cv2.imread(str(p))[:,:,::-1].astype(float) / 255 for p in [Path.home()/'aero-twitter-glass-lab/public/reference.png',root/'artifacts'/sys.argv[1]/'browser.png']]
def fit(x,y,s,amp,ang):
 yy,xx=np.mgrid[-17:18,-17:18]+.5
 left,top=int(x)-17,int(y)-17
 s0=a[top:top+35,left:left+35]
 b0=b[top:top+35,left:left+35]
 xx=xx[:len(s0)]; yy=yy[:len(s0)]
 weight=np.exp(-.5*((xx/(s*6.))**2+(yy/(s*6.))**2))[:,:,None]
 def model(v):
  X,Y,scale,alpha,angle,hue=v
  u=((xx-X)*np.cos(angle)+(yy-Y)*np.sin(angle))/scale
  w=((yy-Y)*np.cos(angle)-(xx-X)*np.sin(angle))/scale
  def g(sig,sy=None):return np.exp(-.5*((u/sig)**2+(w/(sy or sig))**2))
  bright=.31*g(1.58)+.38*g(4.1)+.22*g(7.8)+.096*g(9.,.74)+.079*g(.83,8.)
  return b0+(np.array([1.,.991,hue])-b0)*np.minimum(1,alpha*bright)[:,:,None]
 def residual(v):return ((model(v)-s0)*weight).ravel()
 seed=np.array([x-int(x),y-int(y),s,amp,ang,.94]);delta=[1.,1.,.45*s,.29,.7,.081]
 r=least_squares(residual,seed,bounds=(seed-delta,seed+delta),loss='soft_l1',f_scale=.065)
 print((x,y),np.round(np.array([int(x),int(y),0,0,0,0])+r.x,3),np.round(np.mean(abs(residual(seed)))*255,2),'->',np.round(np.mean(abs(r.fun))*255,2))
for args in [(139.,813.8,1.36,.94,1.088),(82.,826.,.98,.46,1.19),(52.,881.,.85,.65,1.36),(299.7,983.4,1.69,.85,-1.12),(213.6,735.4,.89,.93,.986),(841.6,984.9,1.41,.93,.362),(835.,999.,1.04,.52,-1.26),(952.4,941.8,.90,.63,1.19),(959.3,858.6,1.,.87,.43),(1192.,847.3,.89,.47,1.373),(441.5,952.8,.84,.48,.544),(1498.6,282.6,.44,.91,1.354),(1499.5,321.6,.29,.65,1.23)]:
 fit(*args)
