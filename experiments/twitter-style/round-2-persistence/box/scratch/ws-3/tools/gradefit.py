# usage: gradefit.py nolights.png withlights.png [NX NY LAM]
# Fits a smooth RGB gain field over the wallpaper (bilinear grid, stage coords) so that
# wallpaper * gain matches the reference wherever no glass, bubble or light covers it.
# Writes js/grade.js.
import sys, re, numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.ndimage import binary_erosion, binary_dilation
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
wp=np.asarray(Image.open(R+'assets/wallpaper.png').convert('RGB')).astype(float)
nol=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
wl=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)
NX=int(sys.argv[3]) if len(sys.argv)>3 else 40
NY=int(sys.argv[4]) if len(sys.argv)>4 else 28
LAM=float(sys.argv[5]) if len(sys.argv)>5 else 3e5
MU=float(sys.argv[6]) if len(sys.argv)>6 else 2000.0
H,W=wp.shape[:2]
# the grade was already applied in nolights if grade.js exists: undo by comparing with the wallpaper ratio
unc=np.abs(nol-wp).max(2)<3
try:
    g0=open(R+'js/grade.js').read()
    if 'GRADE' in g0: print('note: js/grade.js exists; make sure the shots were taken with ?grade=0')
except FileNotFoundError: pass
unc=binary_erosion(unc, iterations=6)
lit=binary_dilation(np.abs(wl-nol).max(2)>2, iterations=4)
m=unc&~lit
html=open(R+'index.html').read()
for bx,by,br in re.findall(r'--bx:([\d.]+);--by:([\d.]+);--br:([\d.]+)', html):
    bx,by,br=float(bx),float(by),float(br)
    yy,xx=np.ogrid[:H,:W]; m&=~((xx+0.5-bx)**2+(yy+0.5-by)**2<(br+5)**2)
print('data px', m.sum())
ys,xs=np.nonzero(m)
# bilinear tent weights: control i at x = i*W/(NX-1)
gx=(xs+0.5)/W*(NX-1); gy=(ys+0.5)/H*(NY-1)
i0=np.clip(np.floor(gx).astype(int),0,NX-2); j0=np.clip(np.floor(gy).astype(int),0,NY-2)
fx=gx-i0; fy=gy-j0
n=len(xs); K=NX*NY
rows=np.repeat(np.arange(n),4)
cols=np.stack([j0*NX+i0, j0*NX+i0+1, (j0+1)*NX+i0, (j0+1)*NX+i0+1],1).ravel()
wts=np.stack([(1-fx)*(1-fy), fx*(1-fy), (1-fx)*fy, fx*fy],1).ravel()
Bm=sparse.csr_matrix((wts,(rows,cols)),shape=(n,K))
# second-difference smoothness
def d2(nx,ny,axis):
    r=[];c=[];v=[];k=0
    for j in range(ny):
        for i in range(nx):
            if axis==0 and 0<i<nx-1: r+= [k]*3; c+=[j*nx+i-1,j*nx+i,j*nx+i+1]; v+=[1,-2,1]; k+=1
            if axis==1 and 0<j<ny-1: r+= [k]*3; c+=[(j-1)*nx+i,j*nx+i,(j+1)*nx+i]; v+=[1,-2,1]; k+=1
    return sparse.csr_matrix((v,(r,c)),shape=(k,nx*ny))
D=sparse.vstack([d2(NX,NY,0),d2(NX,NY,1)])
G=np.ones((K,3))
for c in range(3):
    a=wp[ys,xs,c]; y=ref[ys,xs,c]
    w0=(a>=30).astype(float); w=w0.copy()
    for it in range(4):
        A=Bm.multiply(a[:,None]).tocsr()
        Wd=sparse.diags(w)
        M=(A.T@Wd@A + LAM*(D.T@D) + MU*sparse.identity(K)).tocsc()
        rhs=A.T@(w*y) + MU*np.ones(K)
        g=spsolve(M,rhs)
        res=A@g-y; s=8.0
        w=w0*np.where(np.abs(res)<s,1.0,s/np.maximum(np.abs(res),1e-6))
    G[:,c]=g
    print('ch',c,'gain range',g.min().round(3),g.max().round(3),'mae before',np.abs(a-y).mean().round(2),'after',np.abs([email](g,0.75,1.3)-y).mean().round(2))
G=np.clip(G,0.75,1.3)
np.save('/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/grade.npy',G.reshape(NY,NX,3))
with open(R+'js/grade.js','w') as f:
    f.write('// Colour grade of the wallpaper: smooth RGB gain on a %dx%d grid over the image (row-major, top row first),\n' % (NX,NY))
    f.write('// bilinear between points. Fitted so the uncovered sky and grass match the mockup (see NOTES.md).\n')
    f.write('export const GRADE = { nx: %d, ny: %d, g: [\n' % (NX,NY))
    for j in range(NY):
        f.write('  ' + ','.join(f'{G[j*NX+i,0]:.3f},{G[j*NX+i,1]:.3f},{G[j*NX+i,2]:.3f}' for i in range(NX)) + ',\n')
    f.write('] };\n')
print('wrote js/grade.js')
