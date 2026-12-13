import sys, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
import fit as F
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)
me = np.asarray(Image.open('shots/full.png').convert('RGB')).astype(float)
plate = F.WALL*255
L = lambda a: a.mean(axis=-1)
print('top strip above sidebar (x 60..330), by y: ref-plate L, me-plate L')
for y in range(0, 28, 2):
    print(y, round(L(ref[y,60:330]-plate[y,60:330]).mean(),1), round(L(me[y,60:330]-plate[y,60:330]).mean(),1))
print('left strip (y 100..800), by x')
for x in range(0, 28, 2):
    print(x, round(L(ref[100:800,x]-plate[100:800,x]).mean(),1), round(L(me[100:800,x]-plate[100:800,x]).mean(),1))
print('gap sidebar|frame (y 100..800), by x')
for x in range(360, 386, 1):
    print(x, round(L(ref[100:800,x]-plate[100:800,x]).mean(),1), round(L(me[100:800,x]-plate[100:800,x]).mean(),1))
