"""Supersample hand-drawn vectors and downsample in premultiplied space.
No target image is read by this asset export."""
import subprocess,cv2,numpy as np,sys
from pathlib import Path
from PIL import Image
cv2.setNumThreads(4)
def render(scale):
 premul=subprocess.check_output(['node','tools/icons/render.cjs',str(scale)])
 return np.frombuffer(premul,np.uint8).reshape((1024*scale,1535*scale,4))
def export(a,spread=.35):
 lo=cv2.resize(a,(1535,1024),interpolation=cv2.INTER_AREA).astype('float32')
 if spread>0:lo=cv2.GaussianBlur(lo,(5,5),spread)
 alpha=lo[:,:,3:]
 lo[:,:,:3]=lo[:,:,:3]*255/np.maximum(alpha,.001)
 return Image.fromarray(np.uint8(np.round(np.clip(lo,0,255))))
if __name__=='__main__':
 if '--samples' in sys.argv:
  folder=Path('artifacts/icons/raster');folder.mkdir(exist_ok=True,parents=True)
  for scale in (1,2,3,4):
   a=render(scale)
   for std in [0.,.34,.44,.51]:
    export(a,std).save(folder/(str(scale)+'x-'+str(std)+'.png'))
 else:
  a=render(4)
  layer=export(a,.34)
  # Softer blue glyphs and a crisper white silhouette.
  wash=export(a,.44)
  box=(436,183,1090,798)
  layer.paste(wash.crop(box),box)
  layer.save('public/assets/icons.png')
