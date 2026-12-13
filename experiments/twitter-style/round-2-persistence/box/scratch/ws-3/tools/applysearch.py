# usage: applysearch.py offsets|scales  -> writes the per-icon winners of iconsearch.py into index.html
import sys, re, json
import numpy as np
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
R = '/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
MODE = sys.argv[1]
J = json.load(open(R + f'shots/iv/{MODE}.json'))
VARS = [tuple(v) for v in J['vars']]; E = {k: np.array(v) for k, v in J['errs'].items()}
k0 = VARS.index((0, 0, 1))
src = open('/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools/applyicons.py').read()
MAP = eval(src[src.index('MAP = {') + 6: src.index('}\n# merge row fits') + 1])
GROUPS = {'reply': ['reply1', 'reply3'], 'rt': ['rt1', 'rt3'], 'like': ['like1'], 'stats': ['stats1', 'stats3'],
          'share': ['share1'], 'dotsF': ['dotsF1'], 'dotsT': ['dotsT1']}
TOOLS = ('Media', 'GIF', 'Poll', 'Emoji', 'Schedule', 'Location')
def defaults(l):
    if 'class="ic dots"' in l: return 18.1, 4.1
    if any(f'aria-label="{t}"' in l for t in TOOLS): return 24, 24
    return 28, 28
def fmt(v): return f'{v:.3f}'.rstrip('0').rstrip('.')
lines = open(R + 'index.html').read().split('\n')
for name, (pat, dw, dh, rowdy) in MAP.items():
    keys = GROUPS.get(name, [name])
    if not all(k in E for k in keys): continue
    e = sum(E[k] for k in keys)
    kb = int(np.argmin(e))
    if kb == k0 or e[k0] - e[kb] < 0.15 * len(keys): continue
    dx, dy, s = VARS[kb]
    hits = [i for i, l in enumerate(lines) if re.search(pat, l) and 'style="' in l and '--cx' in l]
    for i in hits:
        l = lines[i]; st = re.search(r'style="([^"]*)"', l).group(1)
        p = dict(q.split(':', 1) for q in st.split(';') if ':' in q)
        p['--cx'] = fmt(float(p['--cx']) + dx)
        if '--cy' in p: p['--cy'] = fmt(float(p['--cy']) + dy)
        else: p['--dy'] = fmt(float(p.get('--dy', 0)) + dy)
        if s != 1:
            w0, h0 = defaults(l)
            p['--w'] = fmt(float(p.get('--w', w0)) * s); p['--h'] = fmt(float(p.get('--h', h0)) * s)
        lines[i] = l.replace(f'style="{st}"', 'style="' + ';'.join(f'{k}:{v}' for k, v in p.items()) + '"')
    print(f'{name:10s} {VARS[kb]}  {e[k0]:.2f} -> {e[kb]:.2f}  ({len(hits)} elements)')
open(R + 'index.html', 'w').write('\n'.join(lines))
