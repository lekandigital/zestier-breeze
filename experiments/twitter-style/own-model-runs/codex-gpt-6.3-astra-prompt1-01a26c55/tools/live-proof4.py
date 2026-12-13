"""Ensure the original landscape never appears in a custom background.
The untouched fix3 build was captured in the same renderer at each size.
Only coverage of independently edited icon atlas ink can change here.
"""
from pathlib import Path
from PIL import Image
import numpy as np,json,cv2,sys
from fix1 import root,sizes
out=root/'artifacts'/sys.argv[1]
saved=Path.home()/'aero-glass-runs-2026-12-12/before-fix4/public/assets'
prior=root/'artifacts/fix3/final'
def read(f):return np.asarray(Image.open(f))
def check(name):
 w,h,dpr=sizes[name]
 k=min(w/1535,h/1024)*dpr
 shiftX=(w*dpr-1535*k)*.5
 shiftY=(h*dpr-1024*k)*.5
 atlas='icons@2x.png' if dpr==2 else 'icons.png'
 delta=(read(saved/atlas)!=read(root/'public/assets'/atlas)).any(axis=2)
 matrix=np.float32([[k/dpr,0.,shiftX],[0.,k/dpr,shiftY]])
 mask=cv2.warpAffine(delta.astype('uint8'),matrix,(w*dpr,h*dpr),flags=cv2.INTER_NEAREST)
 # Allow a bilinear sampling footprint and a CSS fractional sprite origin.
 mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
 count={}
 for scene in ['black','white','red','yellow','color','checker','dropped-image']:
    f=out/name/(scene+'.png')
    if not f.exists():continue
    a,b=read(prior/name/f.name),read(f)
    changed=(a!=b).any(axis=2)
    uncovered=changed&(mask==0)
    count[scene]=dict(different=int(changed.sum()),outsideInk=int(uncovered.sum()))
    if uncovered.any():
        y,x=np.where(uncovered)
        print(name,scene,len(y),list(zip(x[:4],y[:4])))
 print(name,count)
 return count
data={k:check(k) for k in sys.argv[2:] or ['native','mac-size','small','portrait']}
(out/'live-parity.json').write_text(json.dumps(data,indent=2)+'\n')
assert all(r['outsideInk']==0 for cases in data.values() for r in cases.values())

