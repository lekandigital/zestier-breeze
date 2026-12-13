#!/usr/bin/env python3
"""Print the run record table (markdown) from results/*/attempt-*/run/.

    python3 -I harness/run_record.py
"""
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"ws-1": "GPT-6.2 Sol, ultra (Codex)", "ws-2": "Gemini 4 Hydrogen XHigh, effort xhigh (agy on the box)", "ws-3": "Claude Opus 5.5, max (subagent)"}


def t(p):
    return datetime.strptime(p.read_text().strip(), "%Y-%m-%dT%H:%M:%SZ") if p.exists() else None


def tokens(ws, a):
    u = a.get("usage") or {}
    if ws == "ws-1":
        return f"in {u.get('input_tokens', 0):,} ({u.get('cached_input_tokens', 0):,} cached), out {u.get('output_tokens', 0):,} (reasoning {u.get('reasoning_output_tokens', 0):,})"
    if ws == "ws-2":
        return f"in {u.get('input_tokens', 0):,} + cache read {u.get('cache_read_tokens', 0):,}, out {u.get('output_tokens', 0):,}, thinking {u.get('thinking_tokens', 0):,}"
    return f"in {u.get('input_tokens', 0):,} + cache write {u.get('cache_creation_input_tokens', 0):,} + cache read {u.get('cache_read_input_tokens', 0):,}, out {u.get('output_tokens', 0):,}"


rows = ["| Entrant | Attempt | Start (UTC) | Minutes | Tool calls | Tokens (runner's own accounting) | Audit flags |", "|---|---|---|---|---|---|---|"]
for ws in ("ws-1", "ws-2", "ws-3"):
    for k in (1, 2):
        run = ROOT / "results" / ws / f"attempt-{k}" / "run"
        a = json.loads((run / "audit.json").read_text())
        s, f = t(run / "started-utc.txt"), t(run / "finished-utc.txt")
        mins = None
        au = run / "agent-usage.json"
        if au.exists():  # subagent: use its own measured duration
            mins = json.loads(au.read_text())["duration_ms"] / 60000
        elif s and f:
            mins = (f - s).total_seconds() / 60
        calls = sum(a["tool_calls"].values())
        rows.append(f"| {NAMES[ws]} | {'first' if k == 1 else 'revision'} | {s:%H:%M:%S} | {mins:.1f} | {calls} | {tokens(ws, a)} | {a['flag_count']} (to review) |"
                    if a["flag_count"] else
                    f"| {NAMES[ws]} | {'first' if k == 1 else 'revision'} | {s:%H:%M:%S} | {mins:.1f} | {calls} | {tokens(ws, a)} | 0 |")
print("\n".join(rows))
