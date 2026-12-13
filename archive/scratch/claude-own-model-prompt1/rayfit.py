# rayfit.py base.png x0,y0,x1,y1 cx,cy ang,len,w,a r,g,b [--excl ...] [--circ cx,cy,r ...] [--panel x,y,w,h,r ...]
import sys; sys.path.insert(0,'tools')
import numpy as np
from imgmath import load
a=sys.argv[1:]
B=load(a[0]); REF=load('targets/reference.png')
x0,y0,x1,y1=map(int,a[1].split(',')); cx,cy=map(float,a[2].split(',')); p0=np.array([float(t) for t in a[3].split(',')]); C=np.array([float(t) for t in a[4].split(',')])
def many(n):
    out=[]
    if n in a:
        i=a.index(n)+1
        while i<len(a) and not a[i].startswith('--'): out.append(tuple(map(float,a[i].split(',')))); i+=1
    return out
js,is_=np.mgrid[y0:y1,x0:x1]; X=is_+.5; Y=js+.5
M=np.ones(X.shape,bool)
for e in many('--excl'): M&=~((X>=e[0])&(X<=e[2])&(Y>=e[1])&(Y<=e[3]))
for c in many('--circ'): M&=np.hypot(X-c[0],Y-c[1])>c[2]
for c in many('--panel'):
    px,py,pw,ph,pr=c; qx=np.maximum(np.abs(X-px-pw/2)-(pw/2-pr),0); qy=np.maximum(np.abs(Y-py-ph/2)-(ph/2-pr),0); M&=~(np.hypot(qx,qy)-pr<-1)
b=B[y0:y1,x0:x1][M]; r=REF[y0:y1,x0:x1][M]; Xm=X[M]; Ym=Y[M]
def model(p):
    ang,ln,w,al=p; th=np.radians(ang); ux,uy=np.cos(th),np.sin(th); dx=Xm-cx; dy=Ym-cy
    along=dx*ux+dy*uy; pe=dx*uy-dy*ux
    A=np.where(along>0, al*np.exp(-along/max(ln,.5))*np.exp(-.5*pe*pe/max(w,.3)**2),0)
    A=np.clip(A,0,1)[:,None]; return b*(1-A)+C*A
def loss(p): return ((model(p)-r)**2).mean()
print('pixels',M.sum(),'no ray rms',round(np.sqrt(((b-r)**2).mean()),2),'start rms',round(np.sqrt(loss(p0)),2))
best=p0.copy(); bl=loss(best)
steps=np.array([4,8,1,.05])
for it in range(60):
    imp=False
    for k in range(4):
        for sgn in (1,-1):
            q=best.copy(); q[k]+=sgn*steps[k]
            if k==3: q[k]=min(max(q[k],0),1)
            if k in (1,2): q[k]=max(q[k],.5)
            l=loss(q)
            if l<bl: best,bl,imp=q,l,True
    if not imp: steps/=2
    if steps.max()<1e-3: break
print('fit rms',round(np.sqrt(bl),2),'ray',np.round(best,2).tolist())
