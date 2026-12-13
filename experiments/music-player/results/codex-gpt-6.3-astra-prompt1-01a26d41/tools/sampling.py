from PIL import Image
from pathlib import Path
import cv2,numpy as np
from scipy.optimize import minimize
pub=Path.home()/'music-player-glass-lab/public'
r=cv2.imread(str(pub/'reference.png'))[:,:,::-1]
bg=cv2.imread('assets/background.png')[:,:,::-1]
def axis(n,start=.45):
 k=np.arange(n)
 left=np.floor((k-start)/1.95)*1.95+start
 t=np.round(np.maximum(0,k+1-left-1.95)*8)/8
 return left+.975,t
def stencil(a,pos):
 x0=np.floor(pos).astype(int)
 return (np.take(a,x0,axis=-1)*(1-pos+x0)+np.take(a,x0+1,axis=-1)*(pos-x0))
def model(bl,dx=-.045,dy=0.,start=.45):
 x,t=axis(3840,start)
 y,u=axis(2160,start)
 xx=x[x0:x1]+dx-.5;yy=y[y0:y1]+dy-.5
 xx2=xx+1.95;yy2=yy+1.95
 xp,yp=np.meshgrid(xx.astype('f'),yy.astype('f'));a=t[None,x0:x1,None];b=u[y0:y1,None,None]
 g=lambda m,n:cv2.remap(bl,m,n,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 return ((1-a)*g(xp,yp)+a*g(xp+1.95,yp))*(1-b)+((1-a)*g(xp,yp+1.95)+a*g(xp+1.95,yp+1.95))*b
if __name__=='__main__':
 for box in [(3470,650,3810,1980),(40,1030,443,1480),(30,1550,470,2070),(560,40,970,95)]:
  x0,y0,x1,y1=box
  z=r[y0:y1,x0:x1]
  print(box)
  for sigma in [0,.5,.7,.85]:
   bb=bg if not sigma else cv2.GaussianBlur(bg,(5,5),sigma)
   p=model(bb)
   print(sigma,'mae',abs(p-z).mean().round(3),'sigma',np.std(p-z,(0,1)).round(2),'bias',(p-z).mean((0,1)).round(2))
