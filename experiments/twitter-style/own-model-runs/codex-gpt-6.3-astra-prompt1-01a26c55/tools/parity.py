"""Offline regression report against the saved pre-update browser capture."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]/'artifacts/fix1'
def compare(folder,layer='',images=False):
 folder=root/folder/layer
 with Image.open(root/'before'/layer/'browser.png') as a,Image.open(folder/'browser.png') as b:
  v=np.array(a.convert('RGB'),dtype=np.int16)
  w=np.array(b.convert('RGB'),dtype=np.int16)
  diff=np.abs(w-v)
  dist=diff.max(axis=2)
  y,x=np.unravel_index(np.argmax(dist),dist.shape)
  rows={'max':int(dist.max()),'MAE':float(diff.mean()),'pixelsChanged':int((dist>0).sum()),
        'aboveOne':int((dist>1).sum()),'rightEdgeMax':int(dist[690:,1475:].max()),
        'worst':[int(x),int(y)],'before':v[y,x].tolist(),'after':w[y,x].tolist()}
  print(layer or folder.name,rows,flush=True)
  (folder/'parity.json').write_text(json.dumps(rows,indent=2))
  if images:
   for name,d in [('diff',diff),('amplified',diff*32)]:
    Image.fromarray(np.minimum(d,255).astype(np.uint8)).save(folder/(name+'.png'))
   Image.fromarray(np.hstack((v,w)).astype(np.uint8)).save(folder/'side.png')
   Image.blend(a.convert('RGB'),b.convert('RGB'),.5).save(folder/'overlay.png')
   a.save(folder/'blink.png',save_all=True,append_images=[b],duration=650,loop=0)
   box=(1460,670,1535,1024)
   pair=np.hstack([np.array(im.crop(box).convert('RGB')) for im in (a,b)])
   Image.fromarray(pair).resize((450,1062),Image.Resampling.NEAREST).save(folder/'edge.png')
  return rows
if __name__=='__main__':
 for f in sys.argv[1:]:compare(f,images=True)
