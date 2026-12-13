"""Fit optical parameters on CPU against a browser screenshot from ?pass=search."""
import numpy as np,cv2,os,ctypes,sys,subprocess,re
from pathlib import Path
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[2]
out=root/'artifacts'/'accents'
out.mkdir(exist_ok=True)
sample=root/'artifacts'/sys.argv[1]/'browser.png'
def read(p): return np.ascontiguousarray(cv2.imread(str(p))[:,:,::-1],dtype=np.float32)/255.
ref=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
s=read(sample) if sys.argv[1]!='wall' else read(root/'public'/'assets'/'aero-bg.png')
so=out/'tune.so'
subprocess.run(['g++','-O3','-fPIC','-shared','-std=c++17','-fsingle-precision-constant',str(Path(__file__).with_name('preview.cpp')),'-o',str(so)],check=True,env=dict(os.environ,TMPDIR=str(out)))
lib=ctypes.CDLL(str(so))
def fmt(x,digits=3): return str(round(float(x),digits))
def vec(*v):return 'vec%d('%len(v)+','.join(map(fmt,v))+')'
def sphere(line):
    groups=re.findall(r'vec[23]\((.*?)\)|(-?[.\d]+)',line.split('bg,p,')[1])
    seed=[]
    for vals,v in groups:
        if vals:
            q=[float(x) for x in vals.split(',')]
            if len(q)==1:q=q*(2 if len(seed)<10 else 3)
            seed+=q
        else:seed.append(float(v))
    base=np.array(seed)
    assert base.size==23,base
    cx,cy,r1,r2=base[:4]
    if 124<cy<200 or cy>448 and cy<451:return line
    width=int(np.ceil(max(r1,r2)+2))*2
    x0,y0=round(cx)-width//2,round(cy)-width//2
    target=ref[y0:y0+width,x0:x0+width]
    p=np.empty_like(target)
    ptr=lambda v:ctypes.c_void_p(v.ctypes.data)
    scales=np.array([1.,1.,1.,1.,.16,.0,.40,.65,.5,.45,25.,16.,14.,.6,.56]+[.11]*8)
    def params(a):
        v=base+a*scales
        v[4]=min(1.,v[4]);v[6:10]=np.maximum(0,v[6:10])
        return v
    def objective(a):
        v=params(a).astype('float32')
        lib.sphere(ptr(s),ptr(p),ptr(v),x0,y0,width,width)
        return np.r_[(p-target).astype('float64').ravel(),a*.066]
    def jac(a):
        return np.column_stack([(objective(a+d)-objective(a-d))*80. for d in np.eye(len(a))/160.])
    initial=np.zeros(len(scales))
    mae=lambda a:round(255*np.abs(objective(a)[:-len(a)]).mean(),2)
    res=least_squares(objective,initial,jac=jac,bounds=(-1.2,1.2),loss='soft_l1',f_scale=.073,ftol=3e-5)
    print((cx,cy),mae(initial),mae(res.x),flush=True)
    v=params(res.x)
    print(np.round(v,3))
    geometry=vec(*v[:2])+','+vec(*v[2:4])+','+','.join(map(fmt,v[4:10]))
    optics=vec(*np.round(v[10:13],1))+','+','.join(map(fmt,v[13:15]))+','+','.join(vec(*v[i:i+2]) for i in range(15,23,2))
    return 'bg=acBubble(bg,p,'+geometry+',\n                        '+optics+');'
shader=root/'public'/'accents.glsl'
code=shader.read_text()
patch=re.sub(r'bg=acBubble\(bg,p,[^;]+;',lambda m:sphere(m.group(0)),code)
if '--update' in sys.argv and sys.argv[1]!='wall':shader.write_text(patch)
