import sys, json, numpy as np
from PIL import Image
src = open('tools/dropfit.py').read()
i0 = src.index('def model('); i1 = src.index('def loss(')
exec(src[i0:i1])
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), float) / 255
bgi = np.asarray(Image.open(sys.argv[1]).convert('RGB'), float) / 255
p = json.load(open(sys.argv[2]))['params']
tiles = []
for a in sys.argv[3:]:
    cx, cy, r = map(float, a.split(','))
    h = int(np.ceil(r * 1.45)) + 1; x0, y0 = int(cx) - h, int(cy) - h
    js, is_ = np.mgrid[y0:y0 + 2 * h + 1, x0:x0 + 2 * h + 1]; js = np.clip(js, 0, 1023); is_ = np.clip(is_, 0, 1534)
    P = ref[js, is_]; B = bgi[js, is_]; X = is_ + .5; Y = js + .5
    d = np.hypot(X - cx, Y - cy) / r; ring = (d >= 1.22) & (d <= 1.42); B = B + (P[ring] - B[ring]).mean(0)
    M = model(p, X, Y, cx, cy, r, B)
    k = max(1, int(240 / (2 * h + 1)))
    row = [Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)).resize(((2 * h + 1) * k, (2 * h + 1) * k), Image.NEAREST) for t in (P, M, np.clip(.5 + 2 * (P - M), 0, 1))]
    tiles.append(row)
W = sum(t.width for t in tiles[0]) + 20; H = sum(r[0].height for r in tiles) + 10 * len(tiles)
out = Image.new('RGB', (max(sum(t.width for t in r) + 20 for r in tiles), H), (255, 0, 255)); y = 0
for r in tiles:
    x = 0
    for t in r: out.paste(t, (x, y)); x += t.width + 10
    y += r[0].height + 10
out.save(sys.argv[2].replace('.json', '.png'))
