import json, sys, os, glob
pat = sys.argv[1] if len(sys.argv) > 1 else ''
files = sorted(glob.glob(os.path.expanduser('~/.codex/sessions/2026/12/09/*.jsonl')) + glob.glob(os.path.expanduser('~/.codex/sessions/2026/12/08/rollout-2026-12-08T2*.jsonl')))
for f in files:
    cwd = None; msgs = []; originator = None
    with open(f, errors='replace') as fh:
        for line in fh:
            try: o = json.loads(line)
            except Exception: continue
            t = o.get('type'); p = o.get('payload') or {}
            if t == 'session_meta':
                cwd = p.get('cwd'); originator = p.get('originator') or p.get('source')
            elif t == 'event_msg' and p.get('type') == 'user_message':
                msgs.append(p.get('message') or '')
    blob = '\n'.join(msgs)
    if pat and pat.lower() not in blob.lower(): continue
    print('=' * 100)
    print(os.path.basename(f), '| cwd:', cwd, '| orig:', originator, '| user msgs:', len(msgs))
    for m in msgs:
        s = m.strip().replace('\n', ' ⏎ ')
        print('  >', s[:600] + (' …[%d chars]' % len(s) if len(s) > 600 else ''))
