import json, sys, numpy as np
from PIL import Image
d = sys.argv[1]
res = json.load(open(f'{d}/results.json'))
def load(k): return np.asarray(Image.open(f'{d}/{k}.png').convert('RGB')).astype(np.int16)
def frac(a, b, box=None):
    if box: a = a[box[1]:box[3], box[0]:box[2]]; b = b[box[1]:box[3], box[0]:box[2]]
    return (np.abs(a - b).max(2) > 8).mean() * 100
for k, st in res.items():
    try:
        o, f0, f72 = load(k + '-orig'), load(k + '-f0'), load(k + '-f72')
        print(f"{k:22} nudge {str(st.get('nudge')):30} orig→f0 {frac(o, f0):5.1f}%  motion all {frac(f0, f72):5.1f}%  glass {frac(f0, f72, (430, 300, 1080, 950)):5.1f}%")
    except Exception as e:
        print(k, 'ERR', e)
