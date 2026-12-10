# audit_writes.py transcript.jsonl: every file this session wrote (Write/Edit tool calls, and shell redirections,
# --out / --png / -o arguments, cp/mv targets), resolved against the folder each command cd'd into; prints the
# ones that no longer exist, and the repo files that are not committed
import sys, json, re, os, subprocess
REPO = os.path.expanduser('~/Dev/aero-glass-own-model-2026-12-09')
S = '/Users/lekan/Dev/aero-glass-own-model-2026-12-09/work/scratch-2026-12-10'
HOME = os.path.expanduser('~')
paths = {}
def add(p, base, how):
    p = p.strip('\'"').replace('$S', S).replace('${S}', S).replace('~', HOME, 1) if p else p
    if not p or '$' in p or '*' in p or p.startswith('-') or p in ('/dev/null',): return
    if '&' in p or p.startswith('/dev/'): return
    import re as _re
    if not _re.fullmatch(r"[\w./~+@%-]+\.(png|jpg|txt|json|jsonl|log|html|md|py|sh|mjs|js|csv|npy|tsv|command|css|svg|plist)", p): return
    if not p.startswith('/'): p = os.path.join(base, p)
    p = os.path.normpath(p)
    paths.setdefault(p, how)
n = 0
for line in open(sys.argv[1]):
    try: j = json.loads(line)
    except Exception: continue
    m = j.get('message') or {}
    c = m.get('content')
    if not isinstance(c, list): continue
    for it in c:
        if not isinstance(it, dict) or it.get('type') != 'tool_use': continue
        n += 1
        inp = it.get('input') or {}
        if it.get('name') in ('Write', 'Edit', 'NotebookEdit'):
            add(inp.get('file_path') or inp.get('notebook_path'), REPO, it['name'])
        elif it.get('name') == 'Bash':
            cmd = inp.get('command', '')
            base = REPO if 'aero-glass-own-model-2026-12-09' in cmd.split('&&')[0] else os.path.expanduser('~/Dev/misccomputerthings')
            for heredoc in re.findall(r"cat > (\S+) <<", cmd): add(heredoc, base, 'heredoc')
            for t in re.findall(r"(?<![0-9&])>>? *([^\s;|&)]+)", cmd): add(t, base, 'redirect')
            for t in re.findall(r"--(?:out|png|o)[ =]([^\s;|&]+)", cmd): add(t, base, 'arg')
            for t in re.findall(r"\bcp (?:-[a-zA-Z]+ )*\S+ (\S+)", cmd): add(t, base, 'cp')
print('tool calls', n, 'written paths', len(paths))
tracked = set(subprocess.run(['git', '-C', REPO, 'ls-files'], capture_output=True, text=True).stdout.split('\n'))
missing, untracked, outside = [], [], []
for p, how in sorted(paths.items()):
    ex = os.path.exists(p)
    if p.startswith(REPO + '/'):
        rel = p[len(REPO) + 1:]
        if not ex: missing.append((p, how))
        elif os.path.isfile(p) and rel not in tracked: untracked.append(rel)
    elif p.startswith(S):
        if not ex: missing.append((p, how))
    else:
        outside.append((p, how, ex))
print('\nMISSING (written once, gone now):'); [print(' ', how, p) for p, how in missing]
print('\nREPO FILES NOT COMMITTED:'); [print(' ', r) for r in untracked]
print('\nWRITTEN OUTSIDE REPO AND SCRATCH:'); [print(' ', 'ok ' if ex else 'GONE', how, p) for p, how, ex in outside]
