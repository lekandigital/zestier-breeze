# cropsheet.py shot.png out.png scale x0,y0,x1,y1 [...]: rows of reference | shot | 2x difference (grey = equal), nearest-neighbour scaled
import sys, numpy as np
from PIL import Image
ref = np.asarray(Image.open('targets/reference.png').convert('RGB')).astype(int)
sh = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
k = int(sys.argv[3]); rows = []
for b in sys.argv[4:]:
    x0, y0, x1, y1 = map(int, b.split(','))
    P, M = ref[y0:y1, x0:x1], sh[y0:y1, x0:x1]
    D = np.clip(128 + 2 * (P - M), 0, 255)
    ims = [Image.fromarray(t.astype(np.uint8)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.NEAREST) for t in (P, M, D)]
    rows.append(ims)
W = max(sum(i.width for i in r) + 20 for r in rows); H = sum(r[0].height + 10 for r in rows)
out = Image.new('RGB', (W, H), (40, 40, 40)); y = 0
for r in rows:
    x = 0
    for i in r: out.paste(i, (x, y)); x += i.width + 10
    y += r[0].height + 10
out.save(sys.argv[2]); print(out.size)
