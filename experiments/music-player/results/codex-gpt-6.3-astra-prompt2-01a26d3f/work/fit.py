from scipy.optimize import least_squares
from PIL import Image
import numpy as np, sys
R=np.array(Image.open('references/playback-buttons.png')).astype('float32')
V=np.array(Image.open('captures/'+sys.argv[1]+'-buttons.png')).astype('float32')
y,x=np.mgrid[:300,:1020].astype(float)+.5
x=x-508.5
y=y-151
D=R-V
def edge(w,h,r,p):
 a=np.abs(x)-w+r;b=np.abs(y)-h+r
 return np.power(np.maximum(a,0)**p+np.maximum(b,0)**p,1/p)-r+np.minimum(np.maximum(a,b),0)
def printFit(x0,x1,mask,h):
 s=(x-x0)/(x1-x0)
 t=y/h
 u=np.stack([np.maximum(-t,0.),1-np.abs(t),np.maximum(t,0.)],2)
 basis=np.concatenate([(1-s[...,None])*u,s[...,None]*u],2)[mask]
 print(x0,x1)
 for frame in [R,D]:
  out=np.linalg.lstsq(basis,frame[mask],rcond=None)[0]
  print(out.round(2).tolist())
def block(a,b,c,d):
 return (x+508.5>a)&(x+508.5<b)&(y+151>c)&(y+151<d)
disc=edge(124.8,124.8,124.8,2)
inner=edge(312,78,52,2.4)
outer=edge(479.7,62.4,46.8,2)
for side in [-1,1]:
 clip=(x*side>0)
 printFit(-460 if side<0 else 310,-315 if side<0 else 478, clip&(outer<-8.8)&(inner>29)&~block(78,168,109,192)&~block(853,937,109,193),62.4)
 printFit(-275 if side<0 else 145,-125 if side<0 else 295, clip&(inner<-8.5)&(disc>28)&~block(258,331,110,191)&~block(679,752,110,191),78)
printFit(-100,100,(disc<-8.8)&~block(459,554,94,208),124.8)
# Fit superelliptic rim geometry from green-channel contour
def fit(w,h,rad,p,mask):
 Y=np.abs(y[mask]);X=np.abs(x[mask])
 def calc(params):
  r,n,W,H,offset=params
  a=X-W+r;b=Y-H+r
  A=np.maximum(a,0.00001);B=np.maximum(b,0.00001)
  g=(A**n+B**n)**(1/n)
  d=np.where(np.minimum(a,b)<0,np.maximum(a,b),((g-r)*g**(n-1))/np.sqrt(A**(2*n-2)+B**(2*n-2)))
  t=Y/H
  return d+offset
 g=R[:,:,1][mask]
 def loss(params):
  d=calc(params)
  return np.clip((d+.5),0,1)*np.minimum(.9,g/10)+np.clip(.5-d,0,1)*np.clip(1-g/14,0,1)
 def err(params):
  d=calc(params)
  W=np.where(d>0,np.maximum(1.,np.minimum(6.,g/20)),1.)
  return np.where(np.abs(d)<2.3,(np.clip(d+.5,0,1)-np.clip(g/(g.max()*.8),0,1)),0)
 # black point relative to our rendering
 z=np.array([rad,p,w,h,3.9])
 ind=np.abs(calc(z))<1.75
 # compare positions of bright rim at mid-intensity
 from scipy.ndimage import maximum_filter
 peak=maximum_filter(R[:,:,1],size=5)[mask]
 def dist(params):
  d=calc(params)
  return (np.clip(.5-d,0,1)-np.minimum(g/np.maximum(peak,1),1))[ind]
 res=least_squares(dist,z,bounds=([rad-6,p-.3,w-.03,h-.03,3.8],[rad+6,p+.3,w+.03,h+.03,4.]))
 print(res.x,res.fun.std())
fit(312.,78.,52,2.4,(abs(x)>220)&(np.abs(inner)<9))
fit(479.7,62.4,46.8,2.,(abs(x)>360)&(np.abs(outer)<9))

