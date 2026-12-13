# usage: compare.py shot.png [pill.png] outprefix
import sys, json
from PIL import Image, ImageDraw
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
shot = Image.open(sys.argv[1]).convert('RGB')
ref = Image.open(R+'reference/reference-full.png').convert('RGB')
pill = sys.argv[2] if len(sys.argv) > 3 else None
out = sys.argv[-1]
a = np.asarray(ref).astype(float); b = np.asarray(shot).astype(float)
d = np.abs(a-b).mean(axis=2)
regions = {
 'all':(0,0,1535,1024), 'sidebar':(27,27,362,833), 'account':(31,886,362,989), 'window_top':(383,25,1486,96),
 'compose':(397,96,1094,258), 'feed':(397,271,1094,997), 'trends':(1109,102,1466,833), 'who':(1109,847,1466,978),
 'search':(1046,42,1394,84), 'settings':(1412,40,1458,86), 'navhome':(55,122,338,170), 'postcta':(55,741,331,799),
 'audience':(836,194,969,236), 'composepost':(984,194,1072,236), 'card':(1131,178,1443,309),
}
res = {k: round(float(d[y0:y1,x0:x1].mean()),2) for k,(x0,y0,x1,y1) in regions.items()}
# signed mean per channel (shot - ref) to see bias
bias = {k: [round(float((b-a)[y0:y1,x0:x1,c].mean()),1) for c in range(3)] for k,(x0,y0,x1,y1) in regions.items()}
print(json.dumps({'mae':res}, indent=None))
print(json.dumps({'bias(shot-ref)':bias}, indent=None))
# side by side
w, h = ref.size
sbs = Image.new('RGB', (w*2+8, h), (255,0,0)); sbs.paste(ref,(0,0)); sbs.paste(shot,(w+8,0))
sbs.resize(((w*2+8)//2, h//2), Image.LANCZOS).save(out+'_sbs.png')
Image.fromarray(np.clip(d*3,0,255).astype(np.uint8)).resize((w//2,h//2)).save(out+'_diff.png')
if pill:
    p1 = Image.open(R+'reference/reference-pill.png').convert('RGB'); p2 = Image.open(pill).convert('RGB')
    st = Image.new('RGB', (1024, 162*2+6), (255,0,0)); st.paste(p1,(0,0)); st.paste(p2,(0,168)); st.save(out+'_pill.png')
    pa = np.asarray(p1).astype(float); pb = np.asarray(p2).astype(float)
    print('pill mae', round(float(np.abs(pa-pb).mean()),2), 'bias', [round(float((pb-pa)[...,c].mean()),1) for c in range(3)])
