# usage: inkmap.py shot.png x0 y0 x1 y1 [w|b]  -> ink maps (0-9) for ref and shot, side by side
import sys
from PIL import Image
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
me=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
x0,y0,x1,y1=map(int,sys.argv[2:6]); mode=sys.argv[6] if len(sys.argv)>6 else 'w'
def ink(im):
    s=im[y0:y1,x0:x1]
    if mode=='w':
        v=s.min(2); bg=np.percentile(v,30); return np.clip((v-bg)/(250-bg),0,1)
    v=255-s[...,0]; bg=np.percentile(v,30); return np.clip((v-bg)/(200-bg+1e-6),0,1)
a=ink(ref); b=ink(me)
print('     ' + ''.join(f'{x%100:<3d}'[:2] for x in range(x0,x1)) + '   ' + ''.join(f'{x%100:<3d}'[:2] for x in range(x0,x1)))
for j in range(y1-y0):
    ra=''.join(' .' if v<0.08 else f'{min(int(v*10),9):2d}' for v in a[j])
    rb=''.join(' .' if v<0.08 else f'{min(int(v*10),9):2d}' for v in b[j])
    print(f'{y0+j:4d} {ra}   {rb}')
