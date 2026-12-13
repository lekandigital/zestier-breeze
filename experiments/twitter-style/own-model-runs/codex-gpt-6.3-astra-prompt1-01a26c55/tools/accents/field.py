"""Compare changes to visible grass strips using a CPU preview.
Supply the names of the wall and full captures from before meadow.glsl was added.
"""
import ctypes,cv2,numpy as np,os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=root/'artifacts'/'accents'
out.mkdir(exist_ok=True)
so=out/'field.so'
subprocess.run(['g++','-O3','-fPIC','-shared','-std=c++17','-fsingle-precision-constant',str(Path(__file__).with_name('field.cpp')),'-o',str(so)],check=True,env=dict(os.environ,TMPDIR=str(out)))
lib=ctypes.CDLL(str(so))
def read(p):return np.ascontiguousarray(cv2.imread(str(p))[:,:,::-1],dtype='f')/255.
target=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
back,before=[read(root/'artifacts'/k/'browser.png') for k in sys.argv[1:3]]
ptr=lambda p:ctypes.c_void_p(p.ctypes.data)
wall=back.copy()
lib.field(ptr(back),ptr(wall))
estimate=before.copy()
lib.render(ptr(wall),ptr(estimate))
y,x=np.mgrid[0:1024,0:1535]+.5
def rect(x1,y1,x2,y2,r):
    return np.hypot(x-np.clip(x,x1+r,x2-r),y-np.clip(y,y1+r,y2-r)) - r
mask=(x<382)&(y>=777)&(rect(27.89,27.13,361.76,832.36,31.1)>2.)&(rect(31.29,886.43,361.66,988.54,24.6)>2.)
estimate[~mask]=before[~mask]
for title,region in {'all':mask, 'left':x<26, 'right':x>362,'upper':(y<893)&(x>26)&(x<362),'lower':(y>980)&(x>26)&(x<362)}.items():
 m=mask&region
 for label,im in [('before',before),('after',estimate)]:
  d=(im[m]-target[m])*255
  print(title,label,'mae',round(abs(d).mean(),2),'rmse',round(np.mean(d*d)**.5,2),'bias',d.mean(0).round(1))
def montage(path,x,y,w,h,scale=2,axis=0):
 img=np.concatenate([a[y:y+h,x:x+w,::-1] for a in [target,before,estimate]],axis=axis)
 cv2.imwrite(str(out/path),np.clip(cv2.resize(img,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)*255,0,255).astype('uint8'))
montage('upper.png',0,828,385,66,3)
montage('lower.png',0,980,385,44,3)
montage('left.png',0,777,35,247,3,1)
montage('right.png',352,777,35,247,3,1)
