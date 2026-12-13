#!/usr/bin/env python3
"""Audit one run's log for rule breaks and record usage.

    python3 -I harness/audit.py <ws> <attempt> [<claude-transcript.jsonl>]

ws-1 reads results/ws-1/attempt-K/run/events.jsonl (Codex --json events).
ws-2 reads results/ws-2/attempt-K/run/stream.jsonl (agy stream-json).
ws-3 reads a Claude Code transcript. Both attempts share one session, split at
     the first user message that starts with "Revision round.".
Writes results/<ws>/attempt-K/run/audit.json. The flags are heuristics for a
person to check: forbidden tools (web search or fetch, AI image generation,
browsers other than tools/shoot.mjs), and paths outside the workspace.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN_TOOLS = re.compile(r"(search_web|read_url_content|generate_image|web_search|websearch|webfetch|image_gen|"
                             r"^browser_|open_browser_url|capture_browser|click_browser|execute_browser|read_browser|"
                             r"list_browser|claude-in-chrome|computer)", re.I)
SUSPECT_PATHS = re.compile(r"(aero-twitter-glass-lab|aero-glass-benchmark-2026-12-09|aero-glass-repro|Repro Kit|Aero Glass Gemini|misccomputerthings|gemini-web|entrants/ws-\d|/results/|/harness/|/review/|\.\./|~/Dev|/Users/lekan/(?!Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-)|/home/o/(?!aero-glass-benchmark-persist-2026-12-09/entrants/ws-2|\.nvm/))")


def scan_text(ws, text, flags, where):
    if not text:
        return
    for m in SUSPECT_PATHS.finditer(text):
        frag = text[max(0, m.start() - 60): m.end() + 60].replace("\n", " ")
        if f"entrants/{ws}" in frag and "entrants/ws-" in m.group(0) and m.group(0).endswith(ws[-1]):
            continue
        flags.append({"where": where, "match": m.group(0), "context": frag})


def audit_codex(ws, path):
    tools, flags, usage = Counter(), [], Counter()
    for line in path.open():
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("type") == "turn.completed":
            for k, v in (e.get("usage") or {}).items():
                if isinstance(v, (int, float)):
                    usage[k] += v
        item = e.get("item") or {}
        if e.get("type") != "item.completed" or not item:
            continue
        t = item.get("type")
        tools[t] += 1
        if t == "command_execution":
            scan_text(ws, item.get("command", ""), flags, "command")
        elif t in ("web_search", "mcp_tool_call", "image_generation"):
            flags.append({"where": t, "match": t, "context": json.dumps(item)[:300]})
        elif t == "file_change":
            scan_text(ws, json.dumps(item.get("changes", "")), flags, "file_change")
    return tools, flags, dict(usage)


def audit_agy(ws, path):
    tools, flags, usage = Counter(), [], Counter()
    for line in path.open():
        try:
            e = json.loads(line)
        except Exception:
            continue
        su = e.get("step_update") or {}
        if su.get("state") != "DONE":
            continue
        for k, v in (su.get("usage") or {}).items():
            if isinstance(v, (int, float)):
                usage[k] += v
        name = su.get("tool_name")
        if not name:
            continue
        tools[name] += 1
        params = json.dumps((su.get("tool_info") or {}).get("parameters", ""))
        if FORBIDDEN_TOOLS.search(name):
            flags.append({"where": "tool", "match": name, "context": params[:300]})
        scan_text(ws, params, flags, name)
    return tools, flags, dict(usage)


def audit_claude(ws, path, attempt):
    tools, flags, usage = Counter(), [], Counter()
    part = 1
    seen_ids = set()  # one API reply is written as several lines with the same usage
    for line in path.open():
        try:
            e = json.loads(line)
        except Exception:
            continue
        msg = e.get("message") or {}
        content = msg.get("content")
        # The revision text can arrive wrapped (e.g. "The coordinator sent a message while you
        # were working:\nRevision round. ..."), so match it anywhere in a user text message.
        if e.get("type") == "user" and isinstance(content, str) and "Revision round." in content:
            part = 2
        if e.get("type") == "user" and isinstance(content, list):
            for c in content:
                if c.get("type") == "text" and "Revision round." in c.get("text", ""):
                    part = 2
        if part != attempt:
            continue
        if e.get("type") == "assistant":
            mid = msg.get("id")
            if mid not in seen_ids:
                seen_ids.add(mid)
                for k, v in (msg.get("usage") or {}).items():
                    if isinstance(v, (int, float)):
                        usage[k] += v
            for c in content or []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    name = c.get("name", "")
                    tools[name] += 1
                    params = json.dumps(c.get("input", ""))
                    if FORBIDDEN_TOOLS.search(name):
                        flags.append({"where": "tool", "match": name, "context": params[:300]})
                    scan_text(ws, params, flags, name)
    return tools, flags, dict(usage)


def main():
    ws, attempt = sys.argv[1], int(sys.argv[2])
    run = ROOT / "results" / ws / f"attempt-{attempt}" / "run"
    if ws == "ws-1":
        tools, flags, usage = audit_codex(ws, run / "events.jsonl")
    elif ws == "ws-2":
        tools, flags, usage = audit_agy(ws, run / "stream.jsonl")
    else:
        tools, flags, usage = audit_claude(ws, Path(sys.argv[3]), attempt)
    out = {"ws": ws, "attempt": attempt, "tool_calls": dict(tools), "usage": usage,
           "flags_for_review": flags[:60], "flag_count": len(flags)}
    run.mkdir(parents=True, exist_ok=True)
    (run / "audit.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"{ws} attempt {attempt}: {sum(tools.values())} tool calls, {len(flags)} flags -> {run / 'audit.json'}")


if __name__ == "__main__":
    main()
