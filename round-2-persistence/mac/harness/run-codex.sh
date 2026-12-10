#!/bin/bash
# GPT-6.2 Sol Ultra entry (ws-1) through Codex CLI.
#   harness/run-codex.sh 1   first attempt: the full BRIEF.md as the prompt
#   harness/run-codex.sh 2   revision: resumes the attempt-1 thread with REVISION.md
set -u
ROOT=/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09
WS=$ROOT/entrants/ws-1
ATT=${1:?attempt number}
RES=$ROOT/results/ws-1/attempt-$ATT/run
mkdir -p "$RES"
FLAGS=(-m gpt-6.2-sol -c model_reasoning_effort=ultra --skip-git-repo-check
  --disable browser_use --disable browser_use_external --disable in_app_browser
  --disable computer_use --disable image_generation --disable plugins
  -c web_search=disabled -c mcp_servers.node_repl.enabled=false)
date -u +%Y-%m-%dT%H:%M:%SZ > "$RES/started-utc.txt"
codex --version > "$RES/runner-version.txt" 2>&1
cd "$WS" || exit 1
if [ "$ATT" = 1 ]; then
  printf '%s\n' "codex exec ${FLAGS[*]} -s danger-full-access -C $WS --json -o $RES/last-message.md \"\$(cat BRIEF.md)\"" > "$RES/command.txt"
  codex exec "${FLAGS[@]}" -s danger-full-access -C "$WS" --json -o "$RES/last-message.md" "$(cat "$WS/BRIEF.md")" \
    > "$RES/events.jsonl" 2> "$RES/stderr.log"
else
  TID=$(cat "$ROOT/results/ws-1/attempt-1/run/thread-id.txt")
  printf '%s\n' "codex exec resume ${FLAGS[*]} --json -o $RES/last-message.md $TID \"\$(cat REVISION.md)\"" > "$RES/command.txt"
  codex exec resume "${FLAGS[@]}" --json -o "$RES/last-message.md" "$TID" "$(cat "$WS/REVISION.md")" \
    > "$RES/events.jsonl" 2> "$RES/stderr.log"
fi
echo $? > "$RES/exit-code.txt"
date -u +%Y-%m-%dT%H:%M:%SZ > "$RES/finished-utc.txt"
python3 -I -c '
import json,sys
for line in open(sys.argv[1]):
    try: e=json.loads(line)
    except Exception: continue
    if e.get("type")=="thread.started":
        print(e.get("thread_id")); break
' "$RES/events.jsonl" > "$RES/thread-id.txt"
