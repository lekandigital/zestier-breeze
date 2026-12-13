#!/usr/bin/env python3
"""Writes demo/README.md: the per-output GIF gallery. Usage: python3 -I gen_demo_readme.py <outputs.json> <demo dir> <snapshot>"""
import json, os, sys

outputs_path, demo, snap = sys.argv[1:4]
outputs = json.load(open(outputs_path))
outputs = outputs['outputs'] if isinstance(outputs, dict) else outputs
GROUPS = [('early', 'First pass, before the benchmark'), ('round1', 'Round 1'), ('round2', 'Round 2, with the persistence line'), ('own', 'Own-model prompts')]
SITE = 'https://aero-glass-compare.vercel.app'

lines = [
    '# Every output over a moving background',
    '',
    f'Live versions you can use, with more backgrounds and side-by-side compare: **{SITE}**',
    '',
    'Each GIF is the page itself, captured in headless Chromium, over *Hawaii*, one of the Apple TV Aerial screensavers (footage by Apple). '
    'The pages\' code is unchanged; a small script ([`../site/src/motion.js`](../site/src/motion.js)) swaps the wallpaper for the moving picture and asks the page to redraw. '
    'How the GIFs are made: [`../site/README.md`](../site/README.md).',
    '',
    f'Times are US Eastern on 2026-12-09. Runs marked *still running* are snapshots from {snap}.',
    '',
]
for key, title in GROUPS:
    items = [o for o in outputs if o['group'] == key]
    lines += [f'## {title}', '', '| | |', '|---|---|']
    for i in range(0, len(items), 2):
        cells = []
        for o in items[i:i + 2]:
            cap = f"**{o['model']}** · {o['runner']} · {o['attempt']} · {o['time']}"
            if o.get('note'):
                cap += f"<br>*{o['note']}*"
            cells.append(f'<img src="gifs/{o["id"]}.gif" width="420" alt="{o["model"]}, {o["attempt"]}"><br>{cap}')
        while len(cells) < 2:
            cells.append('')
        lines.append('| ' + ' | '.join(cells) + ' |')
    lines.append('')
lines += [
    '## One page over 30 backgrounds',
    '',
    'GPT-6.3 Astra\'s page (prompt 2, 12 December) over 22 Aerial screensavers (footage by Apple) and 8 test patterns, to show how the glass handles different colours, shapes, text, near white and near black.',
    '',
    '<picture><source media="(prefers-color-scheme: dark)" srcset="backgrounds-dark.gif"><img src="backgrounds-light.gif" alt="The same Aero glass page over 30 different moving backgrounds"></picture>',
    '',
    '## The grid',
    '',
    'All of them at once, as in the main README: [`grid-light.gif`](grid-light.gif) and [`grid-dark.gif`](grid-dark.gif).',
    '',
]
open(os.path.join(demo, 'README.md'), 'w').write('\n'.join(lines))
print('wrote', os.path.join(demo, 'README.md'))
