#!/usr/bin/env python3
"""Writes demo/README.md: every result, moving, at full size. Usage: python3 -I gen_demo_readme.py <outputs.json> <demo dir>
The pictures come from readme_media.py."""
import json, os, sys
from PIL import Image

outputs_path, demo = sys.argv[1:3]
data = json.load(open(outputs_path))
outputs = data['outputs']
designs = data['designs']
SITE = 'https://zestier-breeze-experiments-demo.vercel.app'
GROUPS = {'early': 'First pass, before the benchmark', 'round1': 'Round 1', 'round2': 'Round 2, with the persistence line',
          'own': "Each model's own run of the two prompts"}


STILL = {
    'e-codex-exec': 'It never finishes loading, so this is a still.',
    'r1-gemweb-orig': 'This is a still of what it shows.',
    'spotify-astra-p2': "Its three.js glass loads the meadow in a way the background script can't swap yet, so this is the page over its own wallpaper.",
}


def anchor(title):
    return ''.join(c for c in title.lower().replace(' ', '-') if c.isalnum() or c == '-')


def code_link(src):
    path = os.path.dirname(src) + '/' if src.endswith('/index.html') else src
    return f'[code](../{path})'


def moving(oid):
    im = Image.open(os.path.join(demo, 'motion', f'{oid}.avif'))
    return getattr(im, 'n_frames', 1) > 1


lines = [
    '# Every result, moving',
    '',
    "Each picture is the model's own page running in Chrome over *Hawaii*, one of Apple's Aerial screensavers (footage by Apple), "
    "at the mockup's full size. Click a picture to open it at full resolution. "
    "The pages' code is unchanged: a small script ([`../site/src/motion.js`](../site/src/motion.js)) swaps the wallpaper for the moving picture and asks the page to redraw.",
    '',
    f'To use the pages yourself, over any background and next to the original: **{SITE}**',
    '',
    'Times are US Eastern. **Difference** is the average colour difference from the original mockup, 0 to 255, and **clearly off** the share of pixels more than 12 of 255 away; '
    'both are measured on the page over its own wallpaper, not over the Aerial.',
    '',
    'Contents: ' + ' · '.join(f'[{d["name"]}](#{anchor(d["name"])})' for d in designs) + ' · [One page over every background](#one-page-over-every-background)',
    '',
]
for d in designs:
    items = [o for o in outputs if o['design'] == d['id']]
    lines += [f'## {d["name"]}', '']
    groups = list(dict.fromkeys(o['group'] for o in items))
    for g in groups:
        if len(groups) > 1:
            lines += [f'### {GROUPS.get(g, g)}', '']
        for o in (o for o in items if o['group'] == g):
            meta = [o['runner'], o['time'], o['end'].lower(), o['made'],
                    f"difference **{o['diff']:.2f}**, {o['off']:.1f}% clearly off", code_link(o['source'])]
            meta[0] = meta[0][:1].upper() + meta[0][1:]
            lines += [f"#### {o['model']} · {o['label']}", '', ' · '.join(meta), '',
                      f'<img src="motion/{o["id"]}.avif" alt="{o["model"]}, {o["label"]}, over the Hawaii Aerial screensaver">', '']
            notes = [o['note']] if o.get('note') else []
            if not moving(o['id']):
                notes.append(STILL.get(o['id'], "It can't take a moving background, so this is the page over its own wallpaper."))
            if notes:
                lines += ['*' + ' '.join(notes) + '*', '']
lines += [
    '## One page over every background',
    '',
    "GPT-6.3 Astra's prompt 2 page on the Twitter-style mockup, over its own wallpaper and then each background on the comparison site, 1.4 seconds each: "
    "22 Aerial screensavers (footage by Apple), 8 test patterns, the Blender bubbles, NASA's Earth from the ISS and the checkerboard. "
    'They show how the glass handles different colours, shapes, text, near white and near black.',
    '',
    '<img src="backgrounds.avif" alt="The same glass page over 34 different backgrounds, one after another">',
    '',
]
open(os.path.join(demo, 'README.md'), 'w').write('\n'.join(lines))
print('wrote', os.path.join(demo, 'README.md'), sum(1 for l in lines if l.startswith('<img')), 'pictures')
