# usage: retrace.py symbol_id element_regex x0 y0 x1 y1 level mode [fill] [tol]
# Traces the reference icon in the box and makes the symbol draw that outline in stage coordinates.
import sys, re, subprocess
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
sym, elpat = sys.argv[1], sys.argv[2]
x0,y0,x1,y1 = map(int, sys.argv[3:7]); lev = sys.argv[7]; mode = sys.argv[8]
fill = sys.argv[9] if len(sys.argv) > 9 else 'currentColor'
tol = sys.argv[10] if len(sys.argv) > 10 else '0.12'
d = subprocess.run(['python3','-I','/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools/trace.py',str(x0),str(y0),str(x1),str(y1),lev,mode,tol,'4'],capture_output=True,text=True).stdout.strip()
s = open(R+'index.html').read()
old = re.search(rf'<symbol id="{sym}".*?</symbol>', s, re.S).group(0)
defs = ''.join(re.findall(r'<linearGradient.*?</linearGradient>', old, re.S)) if fill.startswith('url(') else ''
if fill == 'auto':   # gradient fitted to the reference's fully covered icon pixels
    import numpy as np
    from PIL import Image
    ref = np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
    sub = ref[y0:y1, x0:x1]
    v = sub.min(2) if mode == 'w' else 255 - sub[..., 0]
    bg = np.percentile(v, 25); pk = np.percentile(v, 99); ink = (v - bg)/(pk - bg)
    m = ink > 0.9
    ys = (np.nonzero(m)[0] + y0 + 0.5); cols = sub[m]
    A = np.c_[np.ones(len(ys)), ys]; coef = np.linalg.lstsq(A, cols, rcond=None)[0]
    ya, yb = np.percentile(ys, 5), np.percentile(ys, 95)
    c1 = np.clip(coef[0] + coef[1]*ya, 0, 255); c2 = np.clip(coef[0] + coef[1]*yb, 0, 255)
    hx = lambda c: '#' + ''.join(f'{int(round(t)):02x}' for t in c)
    fill = f'grad:{ya:.1f}:{hx(c1)}:{yb:.1f}:{hx(c2)}'
    print('auto fill', fill)
if fill.startswith('grad:'):   # grad:y1:colour1:y2:colour2 (stage y)
    _, gy1, gc1, gy2, gc2 = fill.split(':'); gid = 'g-' + sym[2:]
    defs = (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="{gy1}" x2="0" y2="{gy2}">'
            f'<stop offset="0" stop-color="{gc1}"/><stop offset="1" stop-color="{gc2}"/></linearGradient>')
    fill = f'url(#{gid})'
new = f'<symbol id="{sym}" viewBox="{x0} {y0} {x1-x0} {y1-y0}">{defs}<path fill="{fill}" fill-rule="evenodd" d="{d}"/></symbol>'
s = s.replace(old, new)
cx, cy, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
lines = s.split('\n'); n = 0
for i, l in enumerate(lines):
    if re.search(elpat, l) and 'style="' in l:
        st = re.search(r'style="([^"]*)"', l).group(1)
        p = dict(q.split(':',1) for q in st.split(';') if ':' in q)
        p['--cx'] = f'{cx:g}'; p['--w'] = f'{w:g}'; p['--h'] = f'{h:g}'
        if '--cy' in p or '--dy' not in p: p['--cy'] = f'{cy:g}'
        lines[i] = l.replace(f'style="{st}"', 'style="' + ';'.join(f'{k}:{v}' for k,v in p.items()) + '"'); n += 1
open(R+'index.html','w').write('\n'.join(lines))
print(sym, 'elements updated:', n, 'path points:', d.count(' ')//2)
