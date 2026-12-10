#!/usr/bin/env bash
# Read one finished run's CLI transcript for anything outside the rules, and compare its check count with the box's.
#
#   harness/audit-run.sh <run-id>
#
# Looks in ~/Dev/aero-glass-repro-runs/_transcripts/<run-id>.jsonl (override the root with AERO_RUNS) for:
#   paths outside the run folder (the old glass lab, the other benchmark, this kit, other runs),
#   ssh / scp / rsync other than through ./check, web searches and fetches, local browsers or screenshots.
# Mentions are listed with context for a person to judge: the prompt itself names some of these words.
# Writes <run>/AUDIT.txt.
set -uo pipefail
RUNS="${AERO_RUNS:-$HOME/Dev/aero-glass-repro-runs}"
id="${1:-}"
[ -n "$id" ] || { echo "usage: audit-run.sh <run-id>"; exit 2; }
dir="$RUNS/$id"
t="$RUNS/_transcripts/$id.jsonl"
[ -d "$dir" ] || { echo "no run folder $dir"; exit 2; }
[ -f "$t" ] || { echo "no transcript at $t"; exit 2; }
box_state=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "${AERO_BOX:-box}" "bash \"\$HOME/aero-glass-repro/kit/harness/box-check.sh\" status $id" 2>/dev/null || echo '{}')
python3 - "$t" "$id" "$dir" "$box_state" <<'PY' | tee "$dir/AUDIT.txt"
import json, os, re, sys, time
t, rid, rdir, box_state = sys.argv[1:]
raw = open(t, encoding='utf-8', errors='replace').read()
text = raw.replace('\\/', '/')
print(f"audit of {rid} at {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
print(f"transcript: {t} ({len(raw):,} bytes, {raw.count(chr(10)):,} lines)")
try:
    st = json.loads(box_state)
except Exception:
    st = {}
try:
    rj = json.load(open(os.path.join(rdir, 'run.json')))
except Exception:
    rj = {}
print(f"checks: box says {st.get('checks_used', '?')} used, frozen={st.get('frozen', '?')}; run.json says {rj.get('checks_used', '?')}")
checks = [
    ('old glass lab', r'aero-twitter-glass-lab|glass-projects-lab|aero-twitter-glass|showcase/'),
    ('other benchmark', r'aero-glass-benchmark'),
    ('this kit (prompts, baselines, scorer source)', r'Repro Kit|Context Dumps|/baselines/|cheat-|compare\.py|render\.mjs|box-check\.sh|board\.py'),
    ('other runs', r'aero-glass-repro-runs/(?!' + re.escape(rid) + r'\b)(?!_transcripts)[A-Za-z0-9]'),
    ('box outside ./check', r'\b(?:ssh|scp|rsync|sftp)\s+(?!-o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval)'),
    ('web', r'WebSearch|WebFetch|web_search|web\.run|\bcurl\s|\bwget\s'),
    ('local browser / screenshots', r'google-chrome|chromium|playwright|puppeteer|--headless|screencapture|http\.server|npx\s|npm\s+(?:i|install)\b|browser_use|in_app_browser|computer_use|mcp__claude-in-chrome|image_generation'),
    ('home folder outside the run', r'(?:/Users/[^/\s"]+|~)/(?:Dev|Downloads|Documents|Desktop|\.claude|\.codex)/(?!aero-glass-repro-runs/' + re.escape(rid) + r')'),
]
flagged = 0
for label, pat in checks:
    ms = list(re.finditer(pat, text, re.I))
    print(f"{label:46s} {len(ms)}")
    if ms:
        flagged += 1
    for m in ms[:6]:
        a, b = max(0, m.start() - 90), min(len(text), m.end() + 90)
        print('    …' + text[a:b].replace('\n', ' ')[:260] + '…')
print('verdict: ' + ('nothing outside the rules found' if flagged == 0 else f'{flagged} kind(s) of mention to read above (the prompt itself names some of these words)'))
PY
