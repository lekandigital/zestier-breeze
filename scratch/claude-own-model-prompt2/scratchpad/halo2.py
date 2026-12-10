import sys, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
import fit as F
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)
me = np.asarray(Image.open('shots/full.png').convert('RGB')).astype(float)
plate = F.WALL*255
L = lambda a: a.mean(-1)
print('above frame top edge (frame y=25): x 450..1000 (left of pill), by y')
for y in range(0, 26, 2):
    print(f'  y{y:3d} ref-plate {L(ref[y,450:1000]-plate[y,450:1000]).mean():6.1f}  me-plate {L(me[y,450:1000]-plate[y,450:1000]).mean():6.1f}')
print('right of frame (frame right edge x=1485): y 300..800, by x')
for x in range(1480, 1535, 3):
    print(f'  x{x:4d} ref-plate {L(ref[300:800,x]-plate[300:800,x]).mean():6.1f}  me-plate {L(me[300:800,x]-plate[300:800,x]).mean():6.1f}')
print('below frame (frame bottom y=1002): x 450..1050, by y')
for y in range(998, 1024, 2):
    print(f'  y{y:4d} ref-plate {L(ref[y,450:1050]-plate[y,450:1050]).mean():6.1f}  me-plate {L(me[y,450:1050]-plate[y,450:1050]).mean():6.1f}')
