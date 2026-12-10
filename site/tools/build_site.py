#!/usr/bin/env python3
"""Builds the comparison site's output copies: www/o/<id>/ for every entry in manifest.json.

Copies only what each page loads (crawl.json) plus its own code and assets, never screenshots, tools or notes,
and injects motion.js as the first script in <head>.
Usage: python3 -I build_site.py <repo> <manifest.json> <crawl.json> <www> <snapshot label>
"""
import html as htmlmod, json, os, re, shutil, sys

repo, manifest_path, crawl_path, www, snap = sys.argv[1:6]
manifest = json.load(open(manifest_path))
crawl = json.load(open(crawl_path))

SKIP_DIRS = {'shots', 'tools', 'loop', 'iterations', 'analysis', 'targets', 'review-1', 'verify-render',
             'vendor', 'reference', 'references', 'node_modules', '.git', '__pycache__'}
CODE_EXT = {'.html', '.js', '.mjs', '.css', '.png', '.jpg', '.jpeg', '.webp', '.svg', '.json', '.woff', '.woff2', '.glsl', '.wgsl'}
NUDGE = {  # pages whose only redraw path is a user action
    'r2-gpt-1': 'click:#nav-items [aria-current]',
    'r2-gpt-2': 'click:#nav-items [aria-current]',
    'o-agy-p2': 'click:[data-set-bg="{background}"]',  # its blur is rebuilt only by setBackground
    'o-claude-p2': 'jiggle',  # caches its blurred background until the canvas size changes
}
WALL_FOR_GEMINI_WEB = os.path.join(repo, 'prompts/gemini-web-upload-images/aero-bg.png')


def inject(html, nudge):
    tag = '<script src="/motion.js"%s></script>' % (f' data-nudge="{htmlmod.escape(nudge)}"' if nudge else '')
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
    open(page, 'w', encoding='utf-8').write(inject(html, NUDGE.get(m['id'])))
    size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(dest) for f in fs)
    total += size
    entry = {k: m[k] for k in ('id', 'group', 'model', 'runner', 'attempt', 'time')}
    note = m.get('note', '')
    if note.startswith('still running'):
        note = f'still running; snapshot of {snap}'
    if m['id'] == 'e-codex-exec':
        note = 'unfinished: app.js and layout.css were never written'
    entry['note'] = note
    entry['source'] = rel
    out.append(entry)
    print(f"{m['id']:16} {len(files):4} files {size / 1e6:6.1f} MB")

json.dump({'snapshot': snap, 'outputs': out}, open(os.path.join(www, 'outputs.json'), 'w'), indent=1)
print(f'total {total / 1e6:.1f} MB')
