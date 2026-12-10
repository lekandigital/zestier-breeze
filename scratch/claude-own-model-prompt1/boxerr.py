import sys; sys.path.insert(0,'tools')
import numpy as np
from imgmath import load, srgb_to_lab
ref=load('targets/reference.png'); LR=srgb_to_lab(ref)
boxes={'accAvatar':(55.16,904.41,63.5,63.5),'audience':(834.81,193.56,135.5,42.09),'post':(983.48,192.48,88,43),'av1':(420.81,292.95,61.7,61.7),'av2':(420.81,426.61,61.7,61.7),'av3':(420.81,596.47,61.7,61.7),'thumb':(1140.17,189.39,106.75,109.52),'chev':(1402.22,774.57,37.8,37.8)}
for f in sys.argv[1:]:
    me=load(f); DE=np.sqrt(((LR-srgb_to_lab(me))**2).sum(-1)); out=[]
    for k,(x,y,w,h) in boxes.items():
        sl=np.s_[int(y)-3:int(y+h)+4,int(x)-3:int(x+w)+4]
        out.append(f'{k} {DE[sl].mean():.2f}/{np.sqrt(((ref[sl]-me[sl])**2).mean()):.1f}')
    print(f.split('/')[-1], ' | '.join(out))
