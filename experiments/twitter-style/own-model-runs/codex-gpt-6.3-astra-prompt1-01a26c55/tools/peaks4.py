"""Find regions to inspect on the enlarged viewer, offline only."""
import numpy as np, cv2, sys
from compare import root,ref
from PIL import Image
p=root/'artifacts'/sys.argv[1]
def read(f):return np.array(Image.open(f).convert('RGB'),np.float32)
A=read(ref);B=read(p/'browser.png')
if '--predict' in sys.argv:
 b=p.parent
 B+=read(b/'borders/calibrated/sun-preview.png')-read(b/'sun/browser.png')
D=np.abs(A-B);v=D.max(2);e=D.mean(2)
if '--predict' in sys.argv:v[(np.indices(e.shape)[0]>831)&(np.indices(e.shape)[0]<885)]=0
def sparse(data,r,count):
 m=data.copy();a=[]
 for i in range(count):
    y,x=np.unravel_index(m.argmax(),m.shape)
    a.append(f'{x},{y}={m[y,x]:.1f}')
    m[max(0,y-r):y+r,max(0,x-r):x+r]=0
 print(' '.join(a))
sparse(v,18,17)
for k,r in [(5,20),(19,40),(75,105)]:sparse(cv2.blur(e,(k,k)),r,15)
p8=Image.fromarray(cv2.applyColorMap(np.minimum(255,e*14).astype('uint8'),cv2.COLORMAP_MAGMA)[:,:,::-1])
p8.resize((1152,768),Image.Resampling.LANCZOS).save(p/('heat-forecast.png' if '--predict' in sys.argv else 'heat.png'))
