import sys, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
import fit as F
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)
me = np.asarray(Image.open('shots/full.png').convert('RGB')).astype(float)
plate = F.WALL*255
def mae(a,b): return np.abs(a-b).mean()
for name,(x0,x1,y0,y1) in {'bare x0-24':(0,24,0,1024),'rim x24-31':(24,31,27,833),'side x31-40':(31,40,27,833),
   'below sidebar x0-40 y840-1024':(0,40,840,1024),'bare top y0-27 x40-380':(40,380,0,25),'gap x362-383':(364,381,30,1000),
   'bottom y1003-1024':(400,1480,1004,1024),'right gap x1486-1535':(1488,1535,30,1000)}.items():
    r=ref[y0:y1,x0:x1]; m=me[y0:y1,x0:x1]; p=plate[y0:y1,x0:x1]
    print(f'{name:32s} me-ref {mae(m,r):6.2f}  plate-ref {mae(p,r):6.2f}  me-plate {mae(m,p):6.2f}  mean ref {r.mean(axis=(0,1)).round(1)} me {m.mean(axis=(0,1)).round(1)}')
