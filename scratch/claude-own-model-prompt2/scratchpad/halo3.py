import sys, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
import fit as F
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)
me = np.asarray(Image.open('shots/full.png').convert('RGB')).astype(float)
plate = F.WALL*255
L = lambda a: a.mean(-1)
print('halo above top edge: mean over y 17..22 (3..8 px out) by x-band; and y 5..10 baseline')
for x in range(400, 1490, 60):
    d = L(ref[17:23,x:x+60]-plate[17:23,x:x+60]).mean(); d0 = L(ref[4:10,x:x+60]-plate[4:10,x:x+60]).mean()
    m = L(me[17:23,x:x+60]-plate[17:23,x:x+60]).mean()
    print(f'  x{x:5d}  ref {d:6.1f} (far {d0:6.1f})  me {m:6.1f}')
print('halo left of frame: mean over x 372..379 by y-band')
for y in range(30, 1000, 80):
    d = L(ref[y:y+80,372:380]-plate[y:y+80,372:380]).mean(); m = L(me[y:y+80,372:380]-plate[y:y+80,372:380]).mean()
    print(f'  y{y:5d}  ref {d:6.1f}  me {m:6.1f}')
