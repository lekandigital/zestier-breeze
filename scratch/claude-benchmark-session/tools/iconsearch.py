# usage: iconsearch.py offsets|scales  -> renders variants of index.html with every icon nudged the same way,
# picks the best variant per icon against the reference, and writes the winners into index.html.
import sys, re, os, subprocess, json
import numpy as np
from PIL import Image
sys.path.insert(0, '/private/tmp/claude-501/s/914781595004/scratchpad/tools')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    sv = sys.argv; sys.argv = [sv[0], '/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/shots/v27.png']
    from inkbox import ICONS
    sys.argv = sv
R = '/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
MODE = sys.argv[1]
TOOLS = ('Media', 'GIF', 'Poll', 'Emoji', 'Schedule', 'Location')
def defaults(l):
    if 'class="ic dots"' in l: return 18.1, 4.1
    if any(f'aria-label="{t}"' in l for t in TOOLS): return 24, 24
    return 28, 28
src = open(R + 'index.html').read()
lines = src.split('\n')
icon_idx = [i for i, l in enumerate(lines) if re.search(r'class="ic[ "]', l) and re.search(r'style="[^"]*--cx', l)]
def props_of(l):
    st = re.search(r'style="([^"]*)"', l).group(1)
    return st, dict(p.split(':', 1) for p in st.split(';') if ':' in p)
def fmt(v): return f'{v:.2f}'.rstrip('0').rstrip('.')
def variant(dx, dy, s, only=None):
    out = list(lines)
    for i in icon_idx:
        if only is not None and i not in only: continue
        l = out[i]; st, p = props_of(l); dw, dh = defaults(l)
        p['--cx'] = fmt(float(p['--cx']) + dx)
        if '--cy' in p: p['--cy'] = fmt(float(p['--cy']) + dy)
        else: p['--dy'] = fmt(float(p.get('--dy', 0)) + dy)
        if s != 1:
            p['--w'] = fmt(float(p.get('--w', dw)) * s); p['--h'] = fmt(float(p.get('--h', dh)) * s)
        out[i] = l.replace(f'style="{st}"', 'style="' + ';'.join(f'{k}:{v}' for k, v in p.items()) + '"')
    return out
if MODE == 'offsets':
    VARS = [(dx, dy, 1) for dx in (-0.5, -0.25, 0, 0.25, 0.5) for dy in (-0.5, -0.25, 0, 0.25, 0.5)]
else:
    VARS = [(0, 0, s) for s in (0.94, 0.97, 1, 1.03, 1.06)]
ref = np.asarray(Image.open(R + 'reference/reference-full.png').convert('RGB')).astype(float)
os.makedirs(R + 'shots/iv', exist_ok=True)
errs = {}
tmp = R + '_iconvar.html'
try:
    for k, (dx, dy, s) in enumerate(VARS):
        open(tmp, 'w').write('\n'.join(variant(dx, dy, s)))
        out = f'shots/iv/{MODE}_{k}.png'
        subprocess.run(['node', 'tools/shoot.mjs', '--page', '_iconvar.html', '--out', out], cwd=R, capture_output=True)
        img = np.asarray(Image.open(R + out).convert('RGB')).astype(float)
        for name, (x0, y0, x1, y1), mode in ICONS:
            errs.setdefault(name, []).append(np.abs(img[y0-2:y1+2, x0-2:x1+2] - ref[y0-2:y1+2, x0-2:x1+2]).mean())
finally:
    if os.path.exists(tmp): os.remove(tmp)
json.dump({'vars': VARS, 'errs': errs}, open(R + f'shots/iv/{MODE}.json', 'w'))
k0 = VARS.index((0, 0, 1))
for name, e in errs.items():
    kb = int(np.argmin(e))
    print(f'{name:10s} now {e[k0]:6.2f} best {e[kb]:6.2f} at {VARS[kb]}')
