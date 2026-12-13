import sys, numpy as np
from PIL import Image
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)
me = np.asarray(Image.open('shots/full.png').convert('RGB')).astype(float)
sh = np.asarray(Image.open(sys.argv[1] if len(sys.argv)>1 else 'loop/measure/fit-frame.png').convert('RGB')).astype(float)
X0,Y0,PH = 378,20,987
model = sh[PH+4:2*PH+4]
def cut(a,x0,x1,y0,y1,off=False):
    return a[y0-Y0:y1-Y0, x0-X0:x1-X0] if off else a[y0:y1,x0:x1]
G = {'composer/feed y260-269':(420,1080,260,269), 'composer/right x1096-1107':(1096,1107,120,250),
     'feed/right x1096-1107':(1096,1107,300,820), 'right/brcard y836-845':(1120,1455,836,845),
     'left of composer x388-395':(388,395,110,990), 'below feed y998-1000':(420,1080,998,1001),
     'header y40-90 x400-1030':(400,1030,40,90), 'right of rc x1468-1483':(1468,1483,120,830),
     'outside left x364-381':(364,381,100,800), 'outside top y5-22 x420-1450':(420,1450,5,22)}
for k,(x0,x1,y0,y1) in G.items():
    r=cut(ref,x0,x1,y0,y1); m=cut(model,x0,x1,y0,y1,True); s=cut(me,x0,x1,y0,y1)
    L=lambda a: a.mean()
    print(f'{k:30s} ref {L(r):6.1f} model {L(m):6.1f} shot {L(s):6.1f} | MAE model {np.abs(m-r).mean():5.2f} shot {np.abs(s-r).mean():5.2f} | sd ref {r.mean(-1).std():5.1f} model {m.mean(-1).std():5.1f} shot {s.mean(-1).std():5.1f}')
