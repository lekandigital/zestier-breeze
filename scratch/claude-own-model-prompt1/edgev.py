import sys; sys.path.insert(0,'tools')
import numpy as np
from imgmath import load
ref=load('targets/reference.png'); me=load(sys.argv[1])
X,Y,W,H=382.1,24,1104.1,978.8; L=float(sys.argv[2]) if len(sys.argv)>2 else 40.0; uo=1.21
out=[[0.074,0,0]]
for yc in (130,210,290,370,450,530,610,690,770,850,930):
    ys=np.arange(yc-40,yc+40); ys=ys[(ys>100)&(ys<990)]
    res=[]
    for side,(u0,u1) in (('L',(5,13)),('R',(7,18))):
        us=np.arange(u0,u1+1); p=[]
        for u in us:
            x=int(X+u) if side=='L' else int(X+W-u)
            rr=ref[ys,x]; mm=me[ys,x]; p.append(((rr-mm)/np.maximum(255-mm,1)).mean())
        p=np.array(p); e=np.exp(-(us+.5-uo)/L)
        res.append(max(0,(p*e).sum()/(e*e).sum()))
    out.append([round((yc-Y)/H,3), round(float(res[0]),2), round(float(res[1]),2)])
print('edgeV: ['+', '.join('['+', '.join(('%g'%v).lstrip('0') if 0<v<1 else '%g'%v for v in r)+']' for r in out)+']')
