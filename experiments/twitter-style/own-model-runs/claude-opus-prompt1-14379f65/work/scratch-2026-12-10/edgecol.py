# edgecol.py noedge.png [L]: per height band, fit alpha_b with a shared glow colour C (and per-band colours for reference)
import sys; sys.path.insert(0,'tools')
import numpy as np
from imgmath import load
ref=load('targets/reference.png'); me=load(sys.argv[1])
X,Y,W,H=382.1,24,1104.1,978.8; L=float(sys.argv[2]) if len(sys.argv)>2 else 40.0; uo=1.21
YC=(130,210,290,370,450,530,610,690,770,850,930)
data={}
for side,(u0,u1) in (('L',(5,13)),('R',(7,18))):
    for yc in YC:
        ys=np.arange(yc-40,yc+40); ys=ys[(ys>100)&(ys<990)]
        us=np.arange(u0,u1+1); B=[];R=[];E=[]
        for u in us:
            x=int(X+u) if side=='L' else int(X+W-u)
            B.append(me[ys,x]); R.append(ref[ys,x]); E.append(np.full(len(ys),np.exp(-(u+.5-uo)/L)))
        data[(side,yc)]=(np.concatenate(B),np.concatenate(R),np.concatenate(E))
def solve(C):
    tot=0; al={}
    for k,(B,R,E) in data.items():
        D=(C-B)*E[:,None]; a=max(0,min(1,(D*(R-B)).sum()/max((D*D).sum(),1e-9)))
        al[k]=a; tot+=(((B+a*D)-R)**2).sum()
    return tot,al
best=None
for r in range(100,256,15):
    for g in range(180,256,15):
        for b in range(180,256,15):
            t,_=solve(np.array([r,g,b],float))
            if best is None or t<best[0]: best=(t,np.array([r,g,b],float))
C=best[1]; step=8.0
while step>.5:
    imp=False
    for i in range(3):
        for s in (1,-1):
            c=C.copy(); c[i]=min(255,max(0,c[i]+s*step)); t,_=solve(c)
            if t<best[0]: best=(t,c); C=c; imp=True
    if not imp: step/=2
tot,al=solve(C)
n=sum(len(v[0]) for v in data.values())*3
_,alw=solve(np.array([255,255,255.]))
print('colour',C.round(),'rms',round(np.sqrt(tot/n),2),' white rms',round(np.sqrt(solve(np.array([255,255,255.]))[0]/n),2),' no glow rms',round(np.sqrt(sum((((v[0]-v[1])**2).sum()) for v in data.values())/n),2))
rows=[[.074,0,0]]+[[round((yc-Y)/H,3),round(al[('L',yc)],2),round(al[('R',yc)],2)] for yc in YC]
print('edgeV: ['+', '.join('['+', '.join(('%g'%v).lstrip('0') if 0<v<1 else '%g'%v for v in r)+']' for r in rows)+']')
