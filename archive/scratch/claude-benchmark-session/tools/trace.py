# usage: trace.py x0 y0 x1 y1 level [w|b] [tol] [up]  -> SVG path (stage coords) of the reference's icon outline
import sys
from PIL import Image
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
x0,y0,x1,y1=map(int,sys.argv[1:5]); lev=float(sys.argv[5]); mode=sys.argv[6] if len(sys.argv)>6 else 'w'
tol=float(sys.argv[7]) if len(sys.argv)>7 else 0.15; up=int(sys.argv[8]) if len(sys.argv)>8 else 4
s=ref[y0:y1,x0:x1]
if mode=='w':
    v=s.min(2); bg=np.percentile(v,25); pk=np.percentile(v,99); ink=np.clip((v-bg)/(pk-bg),0,1)
else:
    v=255-s[...,0]; bg=np.percentile(v,25); pk=np.percentile(v,99); ink=np.clip((v-bg)/(pk-bg),0,1)
H,W=ink.shape
im=Image.fromarray(ink.astype(np.float32),'F').resize((W*up,H*up),Image.BICUBIC)
a=np.asarray(im)
# pixel (i,j) of the upsampled grid sits at stage x0 + (i+0.5)/up
def P(i,j): return (x0+(i+0.5)/up, y0+(j+0.5)/up)
def epos(e):
    kind,i,j=e
    if kind=='h': a0,a1=a[j,i],a[j,i+1]; t=(lev-a0)/(a1-a0); return (i+t,j)
    a0,a1=a[j,i],a[j+1,i]; t=(lev-a0)/(a1-a0); return (i,j+t)
segs=[]
for j in range(a.shape[0]-1):
    for i in range(a.shape[1]-1):
        c=[a[j,i],a[j,i+1],a[j+1,i+1],a[j+1,i]]
        ins=[v>lev for v in c]
        E=[('h',i,j),('v',i+1,j),('h',i,j+1),('v',i,j)]   # top, right, bottom, left
        cross=[k for k,(p_,q_) in enumerate([(0,1),(1,2),(3,2),(0,3)]) if ins[p_]!=ins[q_]]
        if not cross: continue
        if len(cross)==2: segs.append((E[cross[0]],E[cross[1]]))
        else:
            centre=sum(c)/4>lev
            if ins[0]==centre: segs += [(E[0],E[1]),(E[2],E[3])]   # corners 1 and 3 cut off
            else: segs += [(E[3],E[0]),(E[1],E[2])]               # corners 0 and 2 cut off
from collections import defaultdict
adj=defaultdict(list)
for k,(p_,q_) in enumerate(segs): adj[p_].append(k); adj[q_].append(k)
used=set(); loops=[]
for k in range(len(segs)):
    if k in used: continue
    used.add(k); p_,q_=segs[k]; loop=[p_,q_]; cur=q_
    while True:
        nxt=[m for m in adj[cur] if m not in used]
        if not nxt: break
        m=nxt[0]; used.add(m); a_,b_=segs[m]; cur=b_ if a_==cur else a_; loop.append(cur)
    loops.append([epos(e) for e in loop])
def dp(pts,tol):
    if len(pts)<3: return pts
    a_=np.array(pts[0]); b_=np.array(pts[-1]); d=b_-a_; n=np.hypot(*d)+1e-9
    dist=[abs(d[0]*(p[1]-a_[1])-d[1]*(p[0]-a_[0]))/n for p in pts]
    k=int(np.argmax(dist))
    if dist[k]>tol: return dp(pts[:k+1],tol)[:-1]+dp(pts[k:],tol)
    return [pts[0],pts[-1]]
out=[]
for loop in sorted(loops,key=len,reverse=True):
    if len(loop)<12: continue
    pts=[P(*p) for p in loop]
    if pts[0]==pts[-1]: pts=pts[:-1]
    f=int(np.argmax([np.hypot(x-pts[0][0],y-pts[0][1]) for x,y in pts]))
    sp=dp(pts[:f+1],tol)[:-1]+dp(pts[f:]+[pts[0]],tol)[:-1]
    out.append('M'+' '.join(f'{x:.2f} {y:.2f}' for x,y in sp)+'z')
print(' '.join(out))
print(len(out),'loops', sum(o.count(' ')//2 for o in out),'points', file=sys.stderr)
