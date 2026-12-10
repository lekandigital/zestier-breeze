from pathlib import Path
import sys
from PIL import Image
import numpy as np
benchmark=Path('/Users/lekan/Dev/misccomputerthings/aero-glass-benchmark')
references=benchmark/'starter/references'
reference=Image.open(references/'reference.png').convert('RGB')
detail=Image.open(references/'e7-glass-pill-search-bar.png').convert('RGB')
box=(1034.5,34.4,1407,93.5)
size=(1024,162)
regions={'overall':(0,0,1024,162),'inside':(32,21,990,136),'center':(180,45,850,110),'upper rim':(175,17,875,30),'lower rim':(160,122,875,142),'left':(42,45,180,110),'right cap':(892,38,973,127)}
panel=Image.new('RGB',(1024,162*(len(sys.argv))))
panel.paste(detail,(0,0))
for index, shot in enumerate(sys.argv[1:],start=1):
    full=Image.open(shot).convert('RGB')
    pill=full.transform(size,Image.Transform.EXTENT,box,Image.Resampling.BILINEAR)
    panel.paste(pill,(0,162*index))
    print(shot)
    for reg,area in regions.items():
        a=np.asarray(detail.crop(area),dtype=np.float32)
        b=np.asarray(pill.crop(area),dtype=np.float32)
        delta=a-b
        print(f'{reg:10} MAE {np.abs(delta).mean():6.2f} median',np.round(np.median(delta.reshape(-1,3),axis=0),1))
panel.save('/tmp/aero-pill-compare.png')
