#!/usr/bin/env python3
"""Builds the comparison site's output copies: www/o/<id>/ for every entry in manifest.json.

Copies only what each page loads (crawl.json) plus its own code and assets, never screenshots, tools or notes,
and injects motion.js as the first script in <head>. Also writes outputs.json: the designs (designs.json) and every
version with its difference from the original (diffs.json, from stills.py).
Usage: python3 -I build_site.py <repo> <manifest.json> <crawl.json> <www> <snapshot label>
"""
import html as htmlmod, json, os, re, shutil, sys

repo, manifest_path, crawl_path, www, snap = sys.argv[1:6]
manifest = json.load(open(manifest_path))
crawl = json.load(open(crawl_path))
tools = os.path.dirname(os.path.abspath(manifest_path))
diffs = json.load(open(os.path.join(tools, 'diffs.json')))
offs = json.load(open(os.path.join(tools, 'offs.json')))
designs = json.load(open(os.path.join(tools, 'designs.json')))

SKIP_DIRS = {'shots', 'tools', 'loop', 'iterations', 'analysis', 'targets', 'review-1', 'verify-render', 'checks',
             'vendor', 'reference', 'references', 'node_modules', '.git', '__pycache__',
             'work', 'captures', 'first-version', 'before-round-4', 'round-4-checks', 'comparisons', 'artifacts', 'experiments', 'out', 'prompts', 'licenses'}  # notes, screenshots and earlier copies the page never loads
CODE_EXT = {'.html', '.js', '.mjs', '.css', '.png', '.jpg', '.jpeg', '.webp', '.svg', '.json', '.woff', '.woff2', '.glsl', '.wgsl'}
NUDGE = {  # pages whose only redraw path is a user action
    'r2-gpt-1': 'click:#nav-items [aria-current]',
    'r2-gpt-2': 'click:#nav-items [aria-current]',
    'o-agy-p2': 'click:[data-set-bg="{background}"]',  # its blur is rebuilt only by setBackground
    'o-claude-p2': 'jiggle',  # caches its blurred background until the canvas size changes
}
HOOK = {'o-astra-p1': 'setAeroBackground', 'o-agy13-p1': 'setAeroBackground', 'player-astra-p1': 'setAeroBackground', 'spotify-astra-p1': 'setAeroBackground'}  # pages with their own function for changing the background
HOOK_RESET = {'player-astra-p1': 'button.original'}  # the page's own button for going back to its wallpaper
FROST = {'player-astra-p2': '480x270:10'}  # pages that blur the wallpaper once in their own code: the size of that copy and its blur
EMBEDDED = {'o-astra-p2'}  # pages that carry the wallpaper inside their own file
WALL_FOR_GEMINI_WEB = os.path.join(repo, 'experiments/twitter-style/prompts/gemini-web-upload-images/aero-bg.png')


def inject(html, nudge, embedded=False, hook=None, frost=None, hook_id=None):
    tag = '<script src="/motion.js"%s></script>' % ((f' data-nudge="{htmlmod.escape(nudge)}"' if nudge else '') + (' data-embedded' if embedded else '') + (f' data-hook="{hook}"' if hook else '') + (f' data-hook-reset="{HOOK_RESET[hook_id]}"' if hook_id in HOOK_RESET else '') + (f' data-frost="{frost}"' if frost else ''))
    tag += '<script src="/posthog-static.js" defer></script>'  # counts only when the page is opened on its own
    m = re.search(r'<meta[^>]+charset[^>]*>', html[:2048], re.I)
    if m:
        return html[:m.end()] + tag + html[m.end():]
    m = re.search(r'<head[^>]*>', html, re.I)
    if m:
        return html[:m.end()] + tag + html[m.end():]
    m = re.search(r'<html[^>]*>', html, re.I)
    if m:
        return html[:m.end()] + tag + html[m.end():]
    return tag + html


def copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


out = []
total = 0
for m in manifest:
    rel = m['path']
    src_page = os.path.join(repo, rel)
    dest = os.path.join(www, 'o', m['id'])
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    files = set()
    if os.path.basename(rel) == 'index.html':
        root = os.path.dirname(src_page)
        root_rel = os.path.dirname(rel) + '/'
        for f in crawl[m['id']]['got']:
            if f.startswith(root_rel):
                files.add(f[len(root_rel):])
            else:
                print('  outside its folder, not copied:', m['id'], f)
        for dirpath, dirnames, filenames in os.walk(root):
            reld = os.path.relpath(dirpath, root)
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                if os.path.splitext(fn)[1].lower() in CODE_EXT:
                    files.add(os.path.normpath(os.path.join(reld, fn)))
        for f in sorted(files):
            copy(os.path.join(root, f), os.path.join(dest, f))
    else:
        copy(src_page, os.path.join(dest, 'index.html'))
        files.add('index.html')
        html = open(src_page, encoding='utf-8', errors='replace').read()
        if 'aero-bg.png' in html:
            copy(WALL_FOR_GEMINI_WEB, os.path.join(dest, 'aero-bg.png'))
            files.add('aero-bg.png')
    page = os.path.join(dest, 'index.html')
    html = open(page, encoding='utf-8', errors='replace').read()
    open(page, 'w', encoding='utf-8').write(inject(html, NUDGE.get(m['id']), m['id'] in EMBEDDED, HOOK.get(m['id']), FROST.get(m['id']), m['id']))
    size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(dest) for f in fs)
    total += size
    entry = {k: m[k] for k in ('id', 'design', 'group', 'model', 'runner', 'attempt', 'label', 'time', 'when', 'end', 'note', 'onMain', 'made', 'how')}
    entry['diff'] = diffs.get(m['id']); entry['off'] = offs.get(m['id'])
    entry['source'] = rel
    out.append(entry)
    print(f"{m['id']:16} {len(files):4} files {size / 1e6:6.1f} MB")

for d in designs:  # the pictures themselves are made by stills.py
    d.update(ref=f"ref/{d['id']}.webp", refThumb=f"ref/{d['id']}.thumb.webp", wall=f"ref/{d['id']}-wall.webp")
json.dump({'snapshot': snap, 'designs': designs, 'outputs': out}, open(os.path.join(www, 'outputs.json'), 'w'), indent=1)
print(f'total {total / 1e6:.1f} MB')
