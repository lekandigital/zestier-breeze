import sys; sys.path.insert(0,'tools')
import numpy as np
from imgmath import load, srgb_to_lab
ref=load('targets/reference.png'); LR=srgb_to_lab(ref)
for nm in sys.argv[1:]:
    me=load(nm); DE=np.sqrt(((LR-srgb_to_lab(me))**2).sum(-1))
    out=[]
    for lab,(x0,y0,x1,y1) in {'gapRC':(1112,835,1462,845),'underBR':(1112,981,1462,999),'Lband860':(384,860,396,1000),'Rband860':(1467,860,1486,1000),'Rband700':(1467,700,1486,860),'Lband700':(384,700,396,860),'Lband':(384,100,396,700),'Rband':(1467,100,1486,700),'gaps':(1094,100,1109,1000),'botright':(1109,847,1466,978),'global':(0,0,1535,1024)}.items():
        out.append(f'{lab} {DE[y0:y1,x0:x1].mean():.2f}')
    print(nm.split('/')[-1], ' | '.join(out))
