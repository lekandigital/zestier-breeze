import sys, json, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
import fit as F
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)
plate = F.WALL*255
H,W = 1024,1535
mask = np.ones((H,W),bool)
b = json.load(open('tools/boxes.json'))
for e in b['glass']:
    x,y,w,h = [int(round(v)) for v in e["rect"]]; m=24
    mask[max(0,y-m):y+h+m, max(0,x-m):x+w+m] = False
print('bare px', mask.sum())
d = (ref-plate).mean(axis=-1)
# coarse grid of mean differences over bare pixels
ys = list(range(0,1024,64)); xs = list(range(0,1535,96))
print('      ' + ' '.join(f'{x:5d}' for x in xs))
for y in ys:
    row=[]
    for x in xs:
        mm = mask[y:y+64, x:x+96]
        row.append(f'{d[y:y+64,x:x+96][mm].mean():5.1f}' if mm.sum()>200 else '    .')
    print(f'{y:5d} ' + ' '.join(row))
