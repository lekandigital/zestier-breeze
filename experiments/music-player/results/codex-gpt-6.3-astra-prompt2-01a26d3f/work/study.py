import numpy as np, cv2 as c
c.setNumThreads(4)
bg=c.imread('assets/background.png')[:,:,::-1].astype('float32')
r=c.imread('references/reference.png')[:,:,::-1].astype('float32')
def blur(rad):
 return c.resize(c.GaussianBlur(c.resize(bg,None,fx=.125,fy=.125,interpolation=c.INTER_AREA),(0,0),rad/8,borderType=c.BORDER_REPLICATE),(3840,2160))
if __name__=='__main__':
 bb=blur(80)
 for x,h in [(75,62.4),(175,62.4),(242,78),(346,78),(508,124.8),(662,78),(765,78),(846,62.4),(944,62.4),(2342-1050,93.6)]:
  cx=x+1050; cy=1881 if x<1000 else 375
  print(x)
  for f in [-.8,-.5,0,.5,.8]:
   y=int(cy+h*f)
   rgb=r[y-1:y+2,cx-1:cx+2].mean((0,1))
   source=bb[y,cx]
   print('  %4.1f'%f, rgb.round().astype(int), source.round().astype(int), (rgb/source).round(3))
