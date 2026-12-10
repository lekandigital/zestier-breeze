# insert the chosen dropfit2 fits (h-files) into index.html: DROPS geometry + DROP_INDIV looks
import re, sys
S = '/Users/lekan/Dev/aero-glass-own-model-2026-12-09/work/scratch-2026-12-10'
page = sys.argv[1]
picks = dict(A=0, B=1, C=1, D=0, E=0, F=0, G=0, H=0)
order = 'ABCDEFGH'   # look index i = position here
old = {'A': '[1510.87, 369.15, 16.98, 10]', 'B': '[1514.12, 865.39, 15.41, 11]', 'C': '[142.19, 849.39, 14.29, 12]',
       'D': '[235.68, 861.91, 13.99, 13]', 'E': '[278.9, 639.74, 14.63, 14]', 'F': '[323.84, 603.6, 8.008, 15]',
       'G': '[1511.48, 217.43, 9.781, 16]', 'H': '[18.77, 29.47, 8.015, 17]'}
h = open(page).read()
looks = []
for i, n in enumerate(order):
    t = open(f'{S}/h{n}{picks[n]}.txt').read()
    m = re.search(r'\[([-\d.]+), ([-\d.]+), ([-\d.]+), 10 \+ i\]  // DROPS entry', t)
    x, y, r = m.group(1), m.group(2), m.group(3)
    w = re.search(r'rms within 1.15 R: model ([\d.]+)\s+no-drop ([\d.]+)', t)
    look = t[t.index('{ tint:'):].strip()
    look = look[:look.rindex('}') + 1]
    lines = look.split('\n')
    body = '  ' + lines[0] + '\n' + '\n'.join('  ' + l if l.startswith('  ') else '    ' + l for l in lines[1:])
    looks.append(f'  // {i}: drop at {x}, {y} (r {r}): fit rms {w.group(1)} within 1.15 r (no drop {w.group(2)})\n{body},')
    assert h.count(old[n]) == 1, n
    h = h.replace(old[n], f'[{x}, {y}, {r}, {10 + i}]')
a = h.index('const DROP_INDIV = [\n') + len('const DROP_INDIV = [\n')
b = h.index('\n];', a)
h = h[:a] + '\n'.join(looks) + h[b:]
open(page, 'w').write(h)
print('ok')
