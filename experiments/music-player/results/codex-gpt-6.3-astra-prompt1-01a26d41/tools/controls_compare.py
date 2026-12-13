"""Inspect control shape and lighting mismatches against browser screenshots."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
folder=Path(sys.argv[1]); base=folder/'untouched.png'
def load(name):
    return np.array(Image.open(name).convert('RGB')).astype('int16')
root=Path.home()/'music-player-glass-lab/public'
r=load(root/'reference.png')
p=load(base)
e=p-r
assert not np.any(r[1730:2030,1050:2070]-load(root/'reference-images/playback-buttons.png'))
def crop(name,x1,y1,x2,y2,scale=1):
    key=np.s_[y1:y2,x1:x2]
    err=e[key]
    print(name, 'mae=%.2f rmse=%.2f p99=%.1f max=%.1f'%(np.abs(err).mean(),np.sqrt((err.astype(float)**2).mean()),np.percentile(abs(err),99),abs(err).max()),'mean RGB',err.mean(axis=(0,1)).round(2))
    triplet=[r[key],p[key],np.minimum(abs(err)*8,255)]
    grid=np.concatenate(triplet,axis=int(y2-y1>=x2-x1*.999)).astype(np.uint8)
    result=Image.fromarray(grid)
    result.resize((result.width*scale,result.height*scale),Image.Resampling.NEAREST).save(folder/('controls-'+name+'.png'))
crop('playback',1050,1730,2070,2030)
crop('mic',2215,248,2470,503,2)
crop('center',1429,1754,1687,2012,2)
for x,y in [(1172,1881),(1344,1881),(1558,1881),(1765,1881),(1945,1881),(2342,376)]:
    crop(str(x),x-53,y-53,x+53,y+53,4)
