# halo.py shot x0 y0 x1 y1 [thr]: ref - mine by distance (px rings) from the white glyph in mine
import sys; sys.path.insert(0,'tools')
import numpy as np
from imgmath import load
ref=load('targets/reference.png'); me=load(sys.argv[1])
x0,y0,x1,y1=map(int,sys.argv[2:6]); thr=float(sys.argv[6]) if len(sys.argv)>6 else 200
R=ref[y0:y1,x0:x1].mean(2); M=me[y0:y1,x0:x1].mean(2)
g=M>thr
def dil(m):
    o=m.copy(); o[1:]|=m[:-1]; o[:-1]|=m[1:]; o[:,1:]|=m[:,:-1]; o[:,:-1]|=m[:,1:]; return o
def ero(m): return ~dil(~m)
inner=g&~ero(g)
print('glyph core', round((R-M)[ero(g)].mean(),1), 'glyph edge', round((R-M)[inner].mean(),1))
cur=g
for k in range(1,7):
    nxt=dil(cur); m=nxt&~cur
    print('ring',k,'n',m.sum(),'ref',round(R[m].mean(),1),'mine',round(M[m].mean(),1),'diff',round((R-M)[m].mean(),1)); cur=nxt
print('rms', round(float(np.sqrt(((ref[y0:y1,x0:x1]-me[y0:y1,x0:x1])**2).mean())),2))
