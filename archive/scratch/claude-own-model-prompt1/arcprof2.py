import sys; sys.path.insert(0,'tools')
import numpy as np
from imgmath import load
ref=load('targets/reference.png'); me=load(sys.argv[1])
cx,cy,R=map(float,sys.argv[2:5]); a0,a1,st=map(float,sys.argv[5:8]); dmax=float(sys.argv[8]) if len(sys.argv)>8 else 8
def at(img,x,y):
    x-=.5;y-=.5;x0,y0=int(np.floor(x)),int(np.floor(y));fx,fy=x-x0,y-y0
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
ds=np.arange(-dmax,dmax+.1,1.0)
print('d       '+' '.join(f'{d:5.0f}' for d in ds))
for ang in np.arange(a0,a1+.1,st):
    t=np.radians(ang)
    pr=np.array([at(ref,cx+(R+d)*np.cos(t),cy+(R+d)*np.sin(t)) for d in ds])
    pm=np.array([at(me,cx+(R+d)*np.cos(t),cy+(R+d)*np.sin(t)) for d in ds])
    print(f'{ang:5.0f} R '+' '.join(f'{v:5.0f}' for v in pr.mean(1)))
    print(f'      d '+' '.join(f'{v:5.0f}' for v in (pr-pm).mean(1)))
