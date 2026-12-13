# usage: redview.py shot.png x0 y0 x1 y1 scale out.png [channel lo hi]  -> contrast-stretched channel, ref above shot
import sys
from PIL import Image
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
me=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]); out=sys.argv[7]
ch=int(sys.argv[8]) if len(sys.argv)>8 else 0
lo=float(sys.argv[9]) if len(sys.argv)>9 else 0; hi=float(sys.argv[10]) if len(sys.argv)>10 else 180
def enh(a):
    c=a[y0:y1,x0:x1,ch]
    return (np.clip((c-lo)/(hi-lo),0,1)*255).astype(np.uint8)
a=enh(ref); b=enh(me); H,W=a.shape
if W >= H*1.3:
    im=np.full((H*2+3,W),255,np.uint8); im[:H]=a; im[H+3:]=b
else:
    im=np.full((H,W*2+3),255,np.uint8); im[:,:W]=a; im[:,W+3:]=b
Image.fromarray(im).resize((int(im.shape[1]*s),int(im.shape[0]*s)),Image.NEAREST).save(out)
