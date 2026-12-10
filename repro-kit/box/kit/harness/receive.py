#!/usr/bin/env python3
"""Unpack one run's upload (a tar on stdin) into DEST, keeping only what the scorer may see:

  index.html, NOTES.md, run.json, rubric.json, assets/**, blender/**

Plain files only: links, devices and anything else are dropped. Caps: 40 MB in all, index.html 2 MB, 400 files.
Prints a JSON manifest (kept / dropped / bytes). Exit 3 when there is no index.html or a cap is broken."""
import argparse
import io
import json
import os
import shutil
import sys
import tarfile

TOP_FILES = {'index.html', 'NOTES.md', 'run.json', 'rubric.json'}
TOP_DIRS = ('assets/', 'blender/')
MAX_TOTAL = 40 * 1024 * 1024
MAX_INDEX = 2 * 1024 * 1024
MAX_FILES = 400


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dest', required=True)
    a = ap.parse_args()
    data = sys.stdin.buffer.read(MAX_TOTAL + 4 * 1024 * 1024 + 1)
    out = {'kept': [], 'dropped': [], 'bytes': 0, 'error': None}
    if len(data) > MAX_TOTAL + 4 * 1024 * 1024:
        out['error'] = 'upload is over 40 MB'
        print(json.dumps(out, indent=1))
        sys.exit(3)
    if os.path.exists(a.dest):
        shutil.rmtree(a.dest)
    os.makedirs(a.dest)
    try:
        tf = tarfile.open(fileobj=io.BytesIO(data), mode='r:*')
        members = tf.getmembers()
    except Exception as e:
        out['error'] = f'not a readable tar: {e}'
        print(json.dumps(out, indent=1))
        sys.exit(3)
    for m in members:
        name = os.path.normpath(m.name)
        base = os.path.basename(name)
        if m.isdir():
            continue
        if name.startswith('..') or os.path.isabs(name) or base.startswith('._') or base == '.DS_Store':
            out['dropped'].append({'path': m.name, 'why': 'not allowed'})
            continue
        if not (name in TOP_FILES or name.startswith(TOP_DIRS)):
            out['dropped'].append({'path': m.name, 'why': 'only index.html, NOTES.md, run.json, rubric.json, assets/ and blender/ are sent'})
            continue
        if not m.isreg():
            out['dropped'].append({'path': m.name, 'why': 'links and special files are not allowed'})
            continue
        if name == 'index.html' and m.size > MAX_INDEX:
            out['error'] = f'index.html is {m.size // 1024} KB (hard cap 2 MB; the scorer flags anything over 300 KB)'
            break
        if out['bytes'] + m.size > MAX_TOTAL:
            out['error'] = 'files are over 40 MB in all'
            break
        if len(out['kept']) >= MAX_FILES:
            out['error'] = f'more than {MAX_FILES} files'
            break
        m.name = name
        tf.extract(m, a.dest, filter='data')
        out['kept'].append({'path': name, 'bytes': m.size})
        out['bytes'] += m.size
    if not out['error'] and not os.path.isfile(os.path.join(a.dest, 'index.html')):
        out['error'] = 'no index.html in the upload'
    print(json.dumps(out, indent=1))
    sys.exit(3 if out['error'] else 0)


if __name__ == '__main__':
    main()
