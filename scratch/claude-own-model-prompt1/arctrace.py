import sys; sys.path.insert(0,'tools')
import numpy as np
from imgmath import load, gblur
ref=load('targets/reference.png'); L=ref.mean(2); HP=L-gblur(L,4)
def sdbox(px,py,x,y,w,h,r):
    cx,cy=x+w/2,y+h/2; qx=np.maximum(np.abs(px-cx)-(w/2-r),0); qy=np.maximum(np.abs(py-cy)-(h/2-r),0); return np.hypot(qx,qy)-r
def rimmask(px,py):
    d1=sdbox(px,py,1108.2,846.3,358.5,132.7,22); d2=sdbox(px,py,382.1,24,1104.1,978.8,31)
    return (np.abs(d1+4)<7)|(np.abs(d2+5)<8)
def at(img,x,y):
    x-=.5;y-=.5;x0,y0=int(np.floor(x)),int(np.floor(y));fx,fy=x-x0,y-y0
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
cx,cy,R,band=map(float,sys.argv[1:5]); a0,a1=map(float,sys.argv[5:7])
pts=[]
for ang in np.arange(a0,a1,4):
    t=np.radians(ang); rs=np.arange(R-band,R+band,.25)
    xs=cx+rs*np.cos(t); ys=cy+rs*np.sin(t)
    ok=(xs>2)&(xs<1532)&(ys>2)&(ys<1021)
    if ok.sum()<5: continue
    xs,ys,rs=xs[ok],ys[ok],rs[ok]
    m=~rimmask(xs,ys)
    if m.sum()<5: print(f'{ang:6.0f} masked'); continue
    prof=np.array([at(HP,x,y) for x,y in zip(xs,ys)])
    prof[~m]=-99
    i=int(np.argmax(prof))
    pts.append((xs[i],ys[i],prof[i],ang))
    print(f'{ang:6.0f} r {rs[i]:6.2f} at ({xs[i]:7.1f},{ys[i]:7.1f}) hp {prof[i]:5.1f}')
P=np.array(pts); w=P[:,2]>float(sys.argv[7]) if len(sys.argv)>7 else np.ones(len(P),bool)
Q=P[w]
for _ in range(3):
    A=np.c_[2*Q[:,0],2*Q[:,1],np.ones(len(Q))]; bb=(Q[:,:2]**2).sum(1)
    c,*_=np.linalg.lstsq(A,bb,rcond=None); x0,y0=c[0],c[1]; rr=np.sqrt(c[2]+x0**2+y0**2)
    res=np.abs(np.hypot(Q[:,0]-x0,Q[:,1]-y0)-rr); keep=res<max(1.0,2.5*np.median(res)); Q=Q[keep]
print('circle', round(x0,1), round(y0,1), round(rr,1), 'n', len(Q), 'angles', Q[:,3].min(), Q[:,3].max())
