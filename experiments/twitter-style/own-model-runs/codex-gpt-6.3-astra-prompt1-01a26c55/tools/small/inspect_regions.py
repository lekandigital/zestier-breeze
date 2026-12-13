from pathlib import Path
import cv2 as cv,numpy as np
from sys import argv
root=Path(__file__).resolve().parents[2]
def read(path):return cv.imread(str(path))[:,:,::-1].astype(np.float32)
ref=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
boxes=dict(gear=(1407,36,57,56),bell=(290,238,40,39),arrow=(1397,769,48,49),account=(50,899,74,78),first=(416,288,72,72),second=(416,422,72,72),third=(416,592,72,72),pale=(828,187,149,57),blue=(977,187,102,57))
def compare(m,tag):
 print(tag)
 for name,(x,y,w,h) in boxes.items():
  a=ref[y:y+h,x:x+w]
  b=m[y:y+h,x:x+w]
  d=np.abs(a-b)
  q=np.argmax(d.mean(2))
  print(name,'MAE/p95/max',d.mean().round(2),round(np.percentile(d,95),2),round(d.max(),2),'worst point',x+q%w,y+q//w,'RGB delta',(a-b).mean(axis=(0,1)).round(1))
  zoom=4 if w>74 else 6
  im=np.hstack([a,b,np.minimum(255,d*4)])[:,:,::-1].astype(np.uint8)
  cv.imwrite(str(root/f'artifacts/small/{tag}-{name}.png'),cv.resize(im,None,fx=zoom,fy=zoom,interpolation=cv.INTER_NEAREST))
if __name__=='__main__':
 tag=argv[1] if len(argv)>1 else 'three'
 compare(read(root/'artifacts'/tag/'browser.png'),tag)
