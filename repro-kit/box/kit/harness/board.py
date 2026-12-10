#!/usr/bin/env python3
"""Build the scoreboard: a static page with every run's scores and a viewer (side by side, swipe, flicker,
difference, liveness, grid), in light and dark.

  board.py --runs RUNS_DIR --kit KIT --out OUT_DIR

Writes OUT_DIR/scoreboard.html (names shown) and OUT_DIR/scoreboard-blind.html (runs shown as "Run A", "Run B", ...;
its images are hard links under OUT_DIR/blind/, so no path names a model). Baselines stay named in both: they are
anchors, not contestants. Human rubric scores: fill OUT_DIR/rubric-scores.json (keyed by the blind alias; a template
is written to rubric-template.json) and rebuild; blind-key.json maps aliases to runs.

Run folders may be Mac-side (<id>/run.json, <id>/score/<iter>/) or box-side (<id>/src/run.json, <id>/state.json).
Open with ?theme=light or ?theme=dark to force a theme."""
import argparse
import hashlib
import html
import json
import os
import re
import secrets
import shutil
import time

CATS = [('frost', 'frost'), ('rims', 'rims'), ('pills', 'pills'), ('bubbles', 'bubbles'), ('icons', 'icons'), ('overall', 'low-pass')]
RUBRIC = ['first impression', 'frost & material', 'rims & edge light', 'glossy pills & buttons', 'bubbles, flares & sparkles',
          'icons & details', 'layout fidelity', 'live glass (swap & grid)']
IMAGES = ['main', 'swap', 'twin', 'grid', 'compare', 'crops', 'sheet-light', 'sheet-dark']


def iter_key(name):
    return (1, 0) if name == 'final' else (0, int(name.split('-')[1]) if re.match(r'iter-\d+$', name) else -1)


def load_runs(runs_dir):
    runs = []
    for rid in sorted(os.listdir(runs_dir)):
        rd = os.path.join(runs_dir, rid)
        if rid.startswith(('_', '.')) or not os.path.isdir(rd):
            continue
        meta = {}
        for p in (os.path.join(rd, 'run.json'), os.path.join(rd, 'src', 'run.json')):
            if os.path.exists(p):
                try:
                    meta = json.load(open(p))
                    break
                except Exception:
                    pass
        state = {}
        if os.path.exists(os.path.join(rd, 'state.json')):
            try:
                state = json.load(open(os.path.join(rd, 'state.json')))
            except Exception:
                pass
        iters = []
        sd = os.path.join(rd, 'score')
        if os.path.isdir(sd):
            for it in sorted(os.listdir(sd), key=iter_key):
                md = os.path.join(sd, it)
                mp = os.path.join(md, 'metrics.json')
                if not (re.match(r'(iter-\d+|final)$', it) and os.path.exists(mp)):
                    continue
                try:
                    m = json.load(open(mp))
                except Exception:
                    continue
                summ = open(os.path.join(md, 'summary.txt')).read() if os.path.exists(os.path.join(md, 'summary.txt')) else ''
                iters.append({'name': it, 'dir': md, 'overall': m.get('overall'), 'categories': m.get('categories', {}),
                              'flags': m.get('flags', []), 'valid': m.get('valid', True), 'invalid': m.get('invalid_because', []), 'summary': summ,
                              'images': {k: os.path.join(md, f'{k}.png') for k in IMAGES if os.path.exists(os.path.join(md, f'{k}.png'))}})
        if not iters:
            continue
        runs.append({'id': rid, 'meta': meta, 'state': state, 'iters': iters,
                     'checks_used': state.get('checks_used', meta.get('checks_used')), 'frozen': bool(state.get('frozen')) or any(i['name'] == 'final' for i in iters)})
    return runs


def link_or_copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def page(data, blind, generated):
    title = 'Aero glass repro — scoreboard' + (' (blind)' if blind else '')
    payload = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
:root {{ color-scheme: light dark; --bg:#eef0ec; --panel:#ffffff; --ink:#1f2328; --muted:#5d646c; --line:#d6d9d3; --accent:#1c6fd1; --bad:#b42318; --good:#1a7f37; --chip:#e7eaf0; }}
:root[data-theme="dark"] {{ --bg:#1b1d20; --panel:#24272b; --ink:#e6e8eb; --muted:#9aa1a9; --line:#34383d; --accent:#6aa8ff; --bad:#ff7b72; --good:#56d364; --chip:#30343a; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1b1d20; --panel:#24272b; --ink:#e6e8eb; --muted:#9aa1a9; --line:#34383d; --accent:#6aa8ff; --bad:#ff7b72; --good:#56d364; --chip:#30343a; }} }}
* {{ box-sizing: border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:14px/1.45 -apple-system, "Segoe UI", Roboto, "DejaVu Sans", sans-serif; }}
header {{ display:flex; align-items:baseline; gap:16px; padding:18px 24px 6px; flex-wrap:wrap; }}
h1 {{ font-size:20px; margin:0; font-weight:650; }}
.muted {{ color:var(--muted); }}
main {{ padding:8px 24px 40px; display:grid; gap:18px; }}
.panel {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
table {{ border-collapse:collapse; width:100%; font-variant-numeric:tabular-nums; }}
th, td {{ padding:6px 8px; border-bottom:1px solid var(--line); text-align:right; white-space:nowrap; }}
th:first-child, td:first-child, td.l, th.l {{ text-align:left; }}
th {{ font-weight:600; color:var(--muted); font-size:12px; }}
tbody tr {{ cursor:pointer; }}
tbody tr:hover, tbody tr.sel {{ background:var(--chip); }}
.big {{ font-weight:700; }}
.flag {{ color:var(--bad); }}
.tag {{ display:inline-block; padding:1px 7px; border-radius:9px; background:var(--chip); font-size:12px; margin-left:6px; }}
.controls {{ display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:10px; }}
button, select {{ font:inherit; color:var(--ink); background:var(--chip); border:1px solid var(--line); border-radius:7px; padding:5px 10px; cursor:pointer; }}
button.on {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
.stage {{ position:relative; width:100%; max-width:1535px; aspect-ratio:1535/1024; background:#000; border-radius:6px; overflow:hidden; isolation:isolate; }}
.stage img {{ position:absolute; inset:0; width:100%; height:100%; display:block; }}
.stage.diff {{ filter:brightness(3); }}
.stage.diff #imgB {{ mix-blend-mode:difference; }}
.side {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; }}
.side figure {{ margin:0; }} .side img {{ width:100%; display:block; border-radius:6px; }}
figcaption {{ font-size:12px; color:var(--muted); padding:3px 0; }}
.cap {{ position:absolute; top:8px; padding:2px 8px; border-radius:6px; background:rgba(0,0,0,.55); color:#fff; font-size:12px; z-index:3; }}
pre {{ white-space:pre-wrap; font:12px/1.45 ui-monospace, Menlo, "DejaVu Sans Mono", monospace; margin:0; max-height:420px; overflow:auto; }}
input[type=range] {{ width:320px; }}
a {{ color:var(--accent); }}
</style></head>
<body>
<header><h1>{html.escape(title)}</h1><span class="muted">generated {generated} · 0% = the bare plate, 100% = the reference · automated scores; the human rubric is separate</span>
<span style="flex:1"></span><button id="theme">light / dark</button></header>
<main>
<section class="panel"><table id="tbl"><thead></thead><tbody></tbody></table>
<div class="muted" style="margin-top:8px">Click a row to view it. Best = the highest valid check; final = the frozen last check. NOT VALID = copying, a painted (not live) UI, or files a run may not ship; struck-through scores do not count. Hover the flag count for details.</div></section>
<section class="panel" id="viewer">
<div class="controls"><b id="vtitle"></b><select id="iter"></select>
<span class="muted">view:</span><span id="modes"></span>
<span id="swipeBox" hidden><input id="swipe" type="range" min="0" max="100" value="50"></span>
<span id="links" class="muted"></span></div>
<div id="stageWrap"></div>
</section>
<section class="panel"><div class="muted" style="margin-bottom:6px">summary of this check</div><pre id="summary"></pre></section>
</main>
<script>
const DATA = {payload};
const root = document.documentElement;
const qp = new URLSearchParams(location.search);
const saved = qp.get('theme') || (() => {{ try {{ return localStorage.getItem('aero-board-theme'); }} catch (e) {{ return null; }} }})();
if (saved === 'light' || saved === 'dark') root.dataset.theme = saved;
document.getElementById('theme').onclick = () => {{
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme = dark ? 'light' : 'dark';
  try {{ localStorage.setItem('aero-board-theme', root.dataset.theme); }} catch (e) {{}}
}};
const CATS = DATA.cats;
const fmt = (v) => v == null ? '–' : v.toFixed(1);
const head = document.querySelector('#tbl thead');
head.innerHTML = '<tr><th class="l">run</th>' + (DATA.blind ? '' : '<th class="l">model</th><th class="l">effort</th><th class="l">arm</th>') +
  '<th>checks</th><th>best</th><th>final</th>' + CATS.map(c => `<th>${{c[1]}}</th>`).join('') + '<th>flags</th><th>rubric /40</th></tr>';
const body = document.querySelector('#tbl tbody');
DATA.runs.forEach((r, i) => {{
  const fin = r.iters.find(x => x.name === 'final');
  const show = fin || r.iters[r.iters.length - 1];
  const valid = r.iters.filter(x => x.valid);
  const best = valid.length ? Math.max(...valid.map(x => x.overall ?? -1e9)) : null;
  const tr = document.createElement('tr');
  tr.dataset.i = i;
  const allFlags = show.invalid.map(f => '!! ' + f).concat(show.flags);
  const flags = allFlags.length ? `<span class="flag" title="${{allFlags.join('\\n').replace(/"/g, '&quot;')}}">${{allFlags.length}}</span>` : '0';
  const finTxt = fin ? (fin.valid ? fmt(fin.overall) : `<s>${{fmt(fin.overall)}}</s>`) : '–';
  tr.innerHTML = `<td class="l"><b>${{r.label}}</b>${{r.baseline ? '<span class="tag">baseline</span>' : ''}}${{show.valid ? '' : '<span class="tag flag">NOT VALID</span>'}}${{r.frozen ? '' : '<span class="tag">in progress</span>'}}</td>` +
    (DATA.blind ? '' : `<td class="l">${{r.model}}</td><td class="l">${{r.effort}}</td><td class="l">${{r.arm}}</td>`) +
    `<td>${{r.checks ?? '–'}}</td><td>${{fmt(best)}}</td><td class="big">${{finTxt}}</td>` +
    CATS.map(c => `<td>${{fmt(show.categories[c[0]] && show.categories[c[0]].score)}}</td>`).join('') +
    `<td>${{flags}}</td><td>${{r.rubric == null ? '–' : r.rubric}}</td>`;
  tr.onclick = () => select(i);
  body.appendChild(tr);
}});
const MODES = [['side', 'side by side'], ['swipe', 'swipe'], ['flicker', 'flicker'], ['diff', 'difference ×3'], ['live', 'liveness (swapped plate)'], ['grid', 'grid plate'], ['sheets', 'detail sheets']];
let cur = {{ run: 0, iter: 0, mode: 'side' }};
let flickTimer = null;
const modesEl = document.getElementById('modes');
MODES.forEach(([k, label]) => {{ const b = document.createElement('button'); b.textContent = label; b.dataset.k = k; b.onclick = () => {{ cur.mode = k; draw(); }}; modesEl.appendChild(b); }});
document.getElementById('iter').onchange = (e) => {{ cur.iter = +e.target.value; draw(); }};
document.getElementById('swipe').oninput = () => applySwipe();
function select(i) {{
  cur.run = i;
  const r = DATA.runs[i];
  const sel = document.getElementById('iter');
  sel.innerHTML = r.iters.map((x, j) => `<option value="${{j}}">${{x.name}} · ${{fmt(x.overall)}}%</option>`).join('');
  cur.iter = r.iters.length - 1;
  sel.value = cur.iter;
  document.querySelectorAll('#tbl tbody tr').forEach(tr => tr.classList.toggle('sel', +tr.dataset.i === i));
  draw();
}}
function applySwipe() {{
  const v = +document.getElementById('swipe').value;
  const b = document.getElementById('imgB');
  if (b) b.style.clipPath = `inset(0 ${{100 - v}}% 0 0)`;
}}
function img(src, id) {{ return src ? `<img ${{id ? `id="${{id}}"` : ''}} src="${{src}}" alt="">` : '<div class="muted" style="padding:20px">not captured for this check (final check only)</div>'; }}
function draw() {{
  clearInterval(flickTimer);
  const r = DATA.runs[cur.run], it = r.iters[cur.iter], im = it.images;
  document.getElementById('vtitle').textContent = r.label;
  modesEl.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === cur.mode));
  document.getElementById('swipeBox').hidden = cur.mode !== 'swipe';
  document.getElementById('summary').textContent = it.summary || '(no summary)';
  document.getElementById('links').innerHTML = ['compare', 'crops'].filter(k => im[k]).map(k => `<a href="${{im[k]}}" target="_blank">${{k}}.png</a>`).join(' · ');
  const w = document.getElementById('stageWrap');
  const ref = DATA.reference;
  if (cur.mode === 'side') {{
    w.innerHTML = `<div class="side"><figure>${{img(ref)}}<figcaption>reference</figcaption></figure><figure>${{img(im.main)}}<figcaption>render (${{it.name}})</figcaption></figure></div>`;
  }} else if (cur.mode === 'live') {{
    w.innerHTML = `<div class="side"><figure>${{img(im.main)}}<figcaption>render over the clean plate</figcaption></figure><figure>${{img(im.swap)}}<figcaption>render over the red/blue-swapped plate: every pane should change</figcaption></figure></div>`;
  }} else if (cur.mode === 'grid') {{
    w.innerHTML = `<div class="stage">${{img(im.grid)}}</div>`;
  }} else if (cur.mode === 'sheets') {{
    const s = im['sheet-light'] ? 'sheet-light' : null;
    w.innerHTML = s ? `<div class="side"><figure>${{img(im['sheet-light'])}}<figcaption>detail sheet, light</figcaption></figure><figure>${{img(im['sheet-dark'])}}<figcaption>detail sheet, dark</figcaption></figure></div>` : img(null);
  }} else {{
    w.innerHTML = `<div class="stage ${{cur.mode === 'diff' ? 'diff' : ''}}"><img id="imgA" src="${{ref}}" alt=""><img id="imgB" src="${{im.main}}" alt="">` +
      (cur.mode === 'swipe' ? '<span class="cap" style="left:8px">render</span><span class="cap" style="right:8px">reference</span>' : '') +
      (cur.mode === 'flicker' ? '<span class="cap" id="fcap" style="left:8px">render</span>' : '') + '</div>';
    if (cur.mode === 'swipe') applySwipe();
    if (cur.mode === 'flicker') {{
      const b = document.getElementById('imgB'), cap = document.getElementById('fcap');
      flickTimer = setInterval(() => {{ b.hidden = !b.hidden; cap.textContent = b.hidden ? 'reference' : 'render'; }}, 650);
    }}
  }}
}}
const startRun = +(qp.get('run') || 0), startMode = qp.get('mode');
if (startMode) cur.mode = startMode;
if (DATA.runs.length) select(Math.min(startRun, DATA.runs.length - 1));
</script>
</body></html>
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--runs', required=True)
    ap.add_argument('--kit', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    shutil.copy2(os.path.join(a.kit, 'inputs', 'reference.png'), os.path.join(out, 'reference.png'))
    runs = load_runs(a.runs)
    key_p = os.path.join(out, 'blind-key.json')
    key = json.load(open(key_p)) if os.path.exists(key_p) else {'salt': secrets.token_hex(8), 'aliases': {}}
    contestants = [r for r in runs if r['meta'].get('model') != 'baseline']
    order = sorted(contestants, key=lambda r: hashlib.sha1((key['salt'] + r['id']).encode()).hexdigest())
    used = set(key['aliases'].values())
    for r in order:
        if r['id'] not in key['aliases']:
            k = 0
            while True:
                name = 'Run ' + (chr(65 + k) if k < 26 else chr(65 + k // 26 - 1) + chr(65 + k % 26))
                if name not in used:
                    break
                k += 1
            key['aliases'][r['id']] = name
            used.add(name)
    json.dump(key, open(key_p, 'w'), indent=1)
    rub_p = os.path.join(out, 'rubric-scores.json')
    rubric = json.load(open(rub_p)) if os.path.exists(rub_p) else {}
    template = {key['aliases'][r['id']]: {k: None for k in RUBRIC} | {'notes': ''} for r in order}
    json.dump({'scale': '1-5 each, see RUBRIC.md; fill in, save as rubric-scores.json beside this file, rebuild the board',
               'criteria': RUBRIC, 'runs': dict(sorted(template.items()))}, open(os.path.join(out, 'rubric-template.json'), 'w'), indent=1)
    generated = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())

    def rubric_total(alias):
        s = (rubric.get('runs') or rubric).get(alias) if alias else None
        if not s:
            return None
        vals = [s.get(k) for k in RUBRIC]
        return sum(vals) if all(isinstance(v, (int, float)) for v in vals) else None

    for blind in (False, True):
        rows = []
        if blind and os.path.isdir(os.path.join(out, 'blind')):
            shutil.rmtree(os.path.join(out, 'blind'))
        for r in runs:
            base = r['meta'].get('model') == 'baseline'
            alias = key['aliases'].get(r['id'])
            if base:
                n = r['meta'].get('n', 1)
                label = f"baseline: {r['meta'].get('effort', r['id'])}" + (f" #{n}" if n and n > 1 else '')
            else:
                label = alias if blind else r['id']
            its = []
            for it in r['iters']:
                ims = {}
                for k, p in it['images'].items():
                    if blind and not base:
                        dst = os.path.join(out, 'blind', alias.replace(' ', '-'), it['name'], f'{k}.png')
                        link_or_copy(p, dst)
                        ims[k] = os.path.relpath(dst, out)
                    else:
                        ims[k] = os.path.relpath(p, out)
                its.append({'name': it['name'], 'overall': it['overall'], 'categories': it['categories'], 'flags': it['flags'],
                            'valid': it['valid'], 'invalid': it['invalid'], 'summary': it['summary'], 'images': ims})
            if 'SUPERSEDED' in (r['meta'].get('notes') or ''):
                label += ' (superseded)'
            rows.append({'label': label, 'baseline': base, 'model': r['meta'].get('model', '?'), 'effort': r['meta'].get('effort', '?'),
                         'arm': r['meta'].get('arm', '?'), 'checks': r['checks_used'], 'frozen': r['frozen'], 'iters': its,
                         'rubric': None if base else rubric_total(alias)})
        if blind:
            for row in rows:
                if not row['baseline']:
                    row['model'] = row['effort'] = row['arm'] = ''
        rows.sort(key=lambda x: (x['baseline'], not x['iters'][-1]['valid'], -max(((i['overall'] or -1e9) if i['valid'] else -1e9) for i in x['iters'])))
        data = {'blind': blind, 'cats': CATS, 'reference': 'reference.png', 'runs': rows}
        name = 'scoreboard-blind.html' if blind else 'scoreboard.html'
        open(os.path.join(out, name), 'w').write(page(data, blind, generated))
    print(f"board: {len(runs)} runs -> {os.path.join(out, 'scoreboard.html')} and scoreboard-blind.html")


if __name__ == '__main__':
    main()
