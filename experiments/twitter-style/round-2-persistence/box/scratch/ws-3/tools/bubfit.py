# usage: bubfit.py raw99.png material[,material...] [--refine]
# Fits a shared polar look per bubble material:  out = A(r, angle) * X + B(r, angle)
# X = what the ball shows (raw=99 shot), r in units of the bubble radius, up to RMAX.
# Writes js/bubbles.js (keeps other materials' entries). With --refine, also re-estimates
# each bubble's centre/radius against the fitted look and rewrites index.html.
import sys, re, json, numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.linalg import spsolve
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)/255
raw=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)/255
mats=sys.argv[2].split(','); refine='--refine' in sys.argv
opt=dict(a[2:].split('=') for a in sys.argv[3:] if '=' in a)
LAMA=float(opt.get('lamA',1)); MUA=float(opt.get('muA',0)); A0=float(opt.get('A0',1))
NR, NTH, RMAX = int(opt.get("nr",14)), int(opt.get("nth",24)), 1.3
LAM, MU, EDGE = float(opt.get("lam",2e-3)), 1e-4, 10.0
html=open(R+'index.html').read()
PAT=r'data-glass="(\w+)" style="--bx:([\d.]+);--by:([\d.]+);--br:([\d.]+)"'
def bubbles(mat): return [(float(a),float(b),float(c)) for m,a,b,c in re.findall(PAT, html) if m==mat]
def pix(b):
    cx,cy,r=b; e=r*RMAX
    x0,x1=int(np.floor(cx-e)),int(np.ceil(cx+e)); y0,y1=int(np.floor(cy-e)),int(np.ceil(cy+e))
    yy,xx=np.mgrid[y0:y1,x0:x1]; X=xx+0.5-cx; Y=yy+0.5-cy
    rr=np.hypot(X,Y)/r; m=(rr<RMAX*0.999)&(xx>=0)&(xx<ref.shape[1])&(yy>=0)&(yy<ref.shape[0])
    return yy[m],xx[m],rr[m],np.arctan2(Y,X)[m]
def weights(rr,th):
    g=rr/RMAX*(NR-1); i0=np.minimum(np.floor(g).astype(int),NR-2); fr=g-i0
    f=(th/(2*np.pi)+0.5)*NTH-0.5; jf=np.floor(f); ft=f-jf; j0=jf.astype(int)%NTH; j1=(j0+1)%NTH
    idx=np.stack([i0*NTH+j0,i0*NTH+j1,(i0+1)*NTH+j0,(i0+1)*NTH+j1],1)
    w=np.stack([(1-fr)*(1-ft),(1-fr)*ft,fr*(1-ft),fr*ft],1)
    return idx,w
K=NR*NTH
def smooth_ops():
    r=[];c=[];v=[];k=0
    for i in range(NR):
        for j in range(NTH):
            if 0<i<NR-1: r+=[k]*3; c+=[(i-1)*NTH+j,i*NTH+j,(i+1)*NTH+j]; v+=[1,-2,1]; k+=1
            a=1.0/max(i/(NR-1)*RMAX,0.15)*0.5   # angular smoothing ~ arc length: stiff near the centre
            r+=[k]*3; c+=[i*NTH+(j-1)%NTH,i*NTH+j,i*NTH+(j+1)%NTH]; v+=[a,-2*a,a]; k+=1
    return sparse.csr_matrix((v,(r,c)),shape=(k,K))
D=smooth_ops()
def fit(bs):
    rows=[];cols=[];vals=[];rhs=[];n=0
    for b in bs:
        yy,xx,rr,th=pix(b); idx,w=weights(rr,th); X=raw[yy,xx]; Y=ref[yy,xx]
        for c in range(3):
            rid=np.arange(n,n+len(yy))
            for t in range(4):
                rows.append(rid); cols.append(idx[:,t]); vals.append(w[:,t]*X[:,c])
                rows.append(rid); cols.append(K*(1+c)+idx[:,t]); vals.append(w[:,t])
            rhs.append(Y[:,c]); n+=len(yy)
    A=sparse.csr_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(n,4*K))
    y=np.concatenate(rhs)
    Dfull=sparse.block_diag([D*np.sqrt(LAMA),D,D,D])
    outer=np.zeros(K); outer[(NR-1)*NTH:]=1
    P=sparse.diags(np.concatenate([MU+MUA*len(y)/1000+EDGE*outer]+[MU+EDGE*outer]*3))
    prior=np.concatenate([A0+(1-A0)*outer,np.zeros(3*K)])
    M=(A.T@A+LAM*len(y)/1000*(Dfull.T@Dfull)+P).tocsc()
    if float(opt.get('aRadial',0))>0:   # transmission depends on the radius only (reflections carry the angular detail)
        r_=[];c_=[];v_=[];k_=0
        for i in range(NR):
            for j in range(NTH): r_+=[k_,k_]; c_+=[i*NTH+j,i*NTH+(j+1)%NTH]; v_+=[1,-1]; k_+=1
        Da=sparse.csr_matrix((v_,(r_,c_)),shape=(k_,4*K))
        M=(M+1e3*len(y)/1000*(Da.T@Da)).tocsc()
    sol=spsolve(M,A.T@y+P@prior)
    return sol
def predict(sol,b,dx=0,dy=0,sr=1):
    cx,cy,r=b; cx+=dx; cy+=dy; r*=sr
    yy,xx,rr,th=pix((cx,cy,r)); idx,w=weights(rr,th)
    Aa=(sol[:K][idx]*w).sum(1); out=np.empty((len(yy),3))
    for c in range(3): out[:,c]=Aa*raw[yy,xx,c]+(sol[K*(1+c):K*(2+c)][idx]*w).sum(1)
    return yy,xx,out
def err_box(sol,b,dx=0,dy=0,sr=1):
    # error over a fixed box around the original bubble (pixels outside the LUT keep the raw value)
    cx,cy,r=b; e=r*RMAX+2
    x0,x1=max(int(cx-e),0),min(int(cx+e)+1,ref.shape[1]); y0,y1=max(int(cy-e),0),min(int(cy+e)+1,ref.shape[0])
    img=raw[y0:y1,x0:x1].copy()
    yy,xx,out=predict(sol,b,dx,dy,sr); img[yy-y0,xx-x0]=out
    return np.abs(img-ref[y0:y1,x0:x1]).mean()*255, np.abs(raw[y0:y1,x0:x1]-ref[y0:y1,x0:x1]).mean()*255
try:
    BUBS=json.loads(re.search(r'export const BUBS = (\{.*\});', open(R+'js/bubbles.js').read(), re.S).group(1))
except Exception: BUBS={}
for mat in mats:
    bs=bubbles(mat); print(mat, len(bs), 'bubbles')
    sol=fit(bs)
    for it in range(3 if refine else 0):
        nb=[]
        for b in bs:
            best=(err_box(sol,b)[0],0,0,1)
            for dx in np.arange(-1,1.01,0.25):
                for dy in np.arange(-1,1.01,0.25):
                    for sr in (0.94,0.97,1.0,1.03,1.06):
                        e=err_box(sol,b,dx,dy,sr)[0]
                        if e<best[0]: best=(e,dx,dy,sr)
            nb.append((round(b[0]+best[1],2),round(b[1]+best[2],2),round(b[2]*best[3],2)))
        print(' refine', it, [f'{a}->{c}' for a,c in zip(bs,nb)])
        for a,c in zip(bs,nb):
            html=html.replace(f'data-glass="{mat}" style="--bx:{a[0]:g};--by:{a[1]:g};--br:{a[2]:g}"', f'data-glass="{mat}" style="--bx:{c[0]:g};--by:{c[1]:g};--br:{c[2]:g}"')
        bs=nb; sol=fit(bs)
    for b in bs: print('  ', b, 'box mae raw %.2f -> fitted %.2f' % err_box(sol,b)[::-1])
    Aa=sol[:K]; Bc=sol[K:].reshape(3,K)
    d=[]
    for k in range(K): d+= [round(float(Bc[0,k]),4),round(float(Bc[1,k]),4),round(float(Bc[2,k]),4),round(float(Aa[k]),4)]
    BUBS[mat]={'nr':NR,'nth':NTH,'rmax':RMAX,'d':d}
    print('  A range', Aa.min().round(3), Aa.max().round(3))
if refine: open(R+'index.html','w').write(html)
out='// Fitted bubble looks: per bubble material, colour = A * (what the ball shows) + B on a polar table\n'
out+='// (rows: radius 0..rmax in units of the bubble radius; columns: angle from -180 deg; texel = B.rgb, A).\n'
out+='// Written by the fitting tools from the mockup (see NOTES.md).\n'
out+='export const BUBS = '+json.dumps(BUBS)+';\n'
open(R+'js/bubbles.js','w').write(out)
print('wrote js/bubbles.js')
