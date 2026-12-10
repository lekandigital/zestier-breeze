"""dropsheet.py shot.png out.png : reference | mine, zoomed, for every drop in the page's DROPS table; prints disc RMSE."""
import sys, re, json
import numpy as np
from PIL import Image
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)
m = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=float)
src = open('index.html').read()
blk = src[src.index('const DROPS = ['):]; blk = blk[:blk.index('];') + 2]
drops = [list(map(float, t)) for t in re.findall(r'\[([\d.]+), ([\d.]+), ([\d.]+), (\d)\]', blk)]
js, is_ = np.mgrid[0:1024, 0:1535]
out = []
for cx, cy, r, k in drops:
    d = np.hypot(is_ + .5 - cx, js + .5 - cy) <= r * 1.1
    print(f'({cx},{cy}) kind {int(k)} rmse {np.sqrt(((m[d] - ref[d]) ** 2).mean()):.1f}')
    h = int(r * 1.6) + 2; box = (int(cx) - h, int(cy) - h, int(cx) + h, int(cy) + h)
    a = Image.fromarray(ref.astype(np.uint8)).crop(box).resize((220, 220), Image.NEAREST)
    b = Image.fromarray(m.astype(np.uint8)).crop(box).resize((220, 220), Image.NEAREST)
    t = Image.new('RGB', (444, 220), (40, 40, 40)); t.paste(a, (0, 0)); t.paste(b, (224, 0)); out.append(t)
S = Image.new('RGB', (444 * 3 + 16, (len(out) + 2) // 3 * 224), (40, 40, 40))
for i, t in enumerate(out): S.paste(t, ((i % 3) * 452, (i // 3) * 224))
S.save(sys.argv[2])
