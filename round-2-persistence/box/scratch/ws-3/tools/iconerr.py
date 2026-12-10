# usage: iconerr.py shot.png noicons.png [names]  -> splits each icon box's error into background vs ink pixels
import sys, io, contextlib
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
with contextlib.redirect_stdout(io.StringIO()):
    a = sys.argv; sys.argv = [a[0], a[1]]
    from inkbox import ICONS
    sys.argv = a
import os
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(os.environ.get('REF', R+'reference/reference-full.png')).convert('RGB')).astype(float)
shot=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
bg=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)
only = sys.argv[3:] or None
print(f"{'name':10s} {'all':>6s} {'bgonly':>7s} {'ink':>6s} {'n_ink':>6s}  meanRGB(ref-shot) on ink")
for name,(x0,y0,x1,y1),mode in ICONS:
    if only and name not in only: continue
    x0-=3;y0-=3;x1+=3;y1+=3
    A=ref[y0:y1,x0:x1]; S=shot[y0:y1,x0:x1]; B=bg[y0:y1,x0:x1]
    ink_me=np.abs(S-B).mean(2)>6
    # ref ink: where ref differs from my background by a lot
    ink_ref=np.abs(A-B).mean(2)>12
    ink=ink_me|ink_ref
    e=np.abs(A-S).mean(2)
    d=(A-S)[ink].mean(0)
    print(f"{name:10s} {e.mean():6.2f} {e[~ink].mean() if (~ink).any() else 0:7.2f} {e[ink].mean():6.2f} {ink.sum():6d}  {d.round(1)}")
