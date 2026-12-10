import re, json, subprocess, sys
import numpy as np
from PIL import Image
S = '/Users/lekan/Dev/aero-glass-own-model-2026-12-09/work/scratch-2026-12-10/'
ref = np.asarray(Image.open('targets/reference.png').convert('RGB')).astype(float)
TOP, H = 270.4, 731.9
# stops to adjust: t -> (g, rows to measure)
G = {float(k): float(v) for k, v in (a.split('=') for a in sys.argv[1].split(','))}
X0, X1 = 430, 680
def rowmean(img, y): return img[y - 2:y + 3, X0:X1].reshape(-1, 3).mean(0)
def get_stops(s):
    m = re.search(r"(  feed:     \{ level: 0, r: 23, sigma: 16, sigma2: \[[^\]]*\], stops: )(\[\[.*?\]\]\])", s)
    return m, json.loads(re.sub(r"(?<![\d])\.(\d)", r"0.\1", m.group(2)))
for it in range(int(sys.argv[2]) if len(sys.argv) > 2 else 3):
    s = open('index.html').read(); m, st = get_stops(s)
    tks = [x[0] for x in st]
    for t, g in G.items():
        if t not in tks:
            # insert interpolated stop
            i = next(i for i, x in enumerate(st) if x[0] > t); a, b = st[i - 1], st[i]; w = (t - a[0]) / (b[0] - a[0])
            st.insert(i, [t, a[1] + (b[1] - a[1]) * w, [round(a[2][c] + (b[2][c] - a[2][c]) * w) for c in range(3)]])
            tks = [x[0] for x in st]
    if it > 0:
        shot = np.asarray(Image.open(S + 'fs.png').convert('RGB')).astype(float)
        for x in st:
            if x[0] in G:
                y = min(int(TOP + x[0] * H), 994)
                d = rowmean(ref, y) - rowmean(shot, y)
                x[2] = [int(np.clip(round(x[2][c] + d[c] / max(1 - x[1], .2)), 0, 255)) for c in range(3)]
                print('  it %d t %.2f y %d ref %s shot %s -> fill %s' % (it, x[0], y, np.round(rowmean(ref, y)).astype(int), np.round(rowmean(shot, y)).astype(int), x[2]))
    for x in st:
        if x[0] in G: x[1] = G[x[0]]
    def fm(v):
        t = '%g' % round(v, 3)
        return t[1:] if t.startswith('0.') else t
    txt = '[' + ', '.join('[%s, %s, [%d, %d, %d]]' % (fm(x[0]), fm(x[1]), *x[2]) for x in st) + ']'
    s = s[:m.start(2)] + txt + s[m.end(2):]
    open('index.html', 'w').write(s)
    subprocess.run(['node', 'tools/shoot.mjs', '--out', S + 'fs.png'], stdout=subprocess.DEVNULL, check=True)
shot = np.asarray(Image.open(S + 'fs.png').convert('RGB')).astype(float)
for y in (860, 888, 900, 920, 943, 960, 975, 985, 992, 995):
    print('y %d ref %s shot %s' % (y, np.round(rowmean(ref, y)).astype(int), np.round(rowmean(shot, y)).astype(int)))
print(txt)
