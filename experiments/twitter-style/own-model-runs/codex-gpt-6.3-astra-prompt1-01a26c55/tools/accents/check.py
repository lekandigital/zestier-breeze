"""Usage: python3 tools/accents/check.py <capture> [cpu]
Supply a ?pass=search capture to exercise only the accent shader with the CPU backend.
Without 'cpu' the tool measures the browser's full output directly.
"""
import numpy as np,cv2,os,ctypes,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=root/'artifacts'/'accents'
out.mkdir(exist_ok=True)
base=Path(sys.argv[1])
sample=root/'artifacts'/base/'browser.png'
def read(p): return np.ascontiguousarray(cv2.imread(str(p))[:,:,::-1],dtype=np.float32)/255.
ref=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
s=read(sample) if str(base)!="wall" else read(root/"public"/"assets"/"aero-bg.png")
if 'cpu' in sys.argv:
    so=out/'preview.so'
    subprocess.run(['g++','-O3','-fPIC','-shared','-std=c++17','-fsingle-precision-constant',str(Path(__file__).with_name('preview.cpp')),'-o',str(so)],check=True,env=dict(os.environ,TMPDIR=str(out)))
    lib=ctypes.CDLL(str(so))
    p=np.empty_like(s)
    lib.render(ctypes.c_void_p(s.ctypes.data),ctypes.c_void_p(p.ctypes.data))
else: p=s
def save(name,coords,w,h,scale):
    rows=[]
    for cx,cy in coords:
        left=min(max(0,cx-w//2),1535-w)
        top=min(max(0,cy-h//2),1024-h)
        sl=np.s_[top:top+h,left:left+w]
        a,b=ref[sl],p[sl]
        err=b-a
        row=np.hstack([a,b,np.minimum(1,np.abs(err)*3)])
        rows.append(row)
        print('(%4d,%4d) %5.2f RMSE %5.2f %s'%(cx,cy,255*np.mean(np.abs(err)),255*np.sqrt((err**2).mean()),np.round(255*err.mean((0,1)),1)))
    img=np.vstack(rows)
    cv2.imwrite(str(out/(name+'.png')),np.clip(cv2.resize(img[:,:,::-1],None,fx=scale,fy=scale,interpolation=0)*255,0,255).astype('uint8'))
save('spheres',[(279,640),(1511,369),(1511,217),(323,604),(19,30),(141,850),(236,863),(1514,866),(1430,140),(1448,166),(1499,449)],40,40,3)
save('sky',[(934,47),(1471,47),(448,25),(674,25),(1050,25),(346,35),(1410,204)],155,92,2)
save('lights',[(139,814),(213,735),(326,490),(299,983),(22,1010),(841,984),(952,942),(959,858),(1192,847),(441,952),(299,705),(1447,976)],82,58,2)
