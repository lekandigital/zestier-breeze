#!/bin/bash
# Google entry (ws-2) through the Antigravity CLI. Gemini 4 Carbon isn't offered
# to this account, so it runs Gemini 4 Hydrogen at XHigh (see README).
#   harness/run-agy.sh 1   first attempt: the full BRIEF.md as the prompt
#   harness/run-agy.sh 2   revision: continues the attempt-1 conversation with REVISION.md
set -u
ROOT=/Users/lekan/Dev/aero-glass-benchmark-2026-12-09
WS=$ROOT/entrants/ws-2
AGY=/Users/lekan/.gemini/bin/agy
ATT=${1:?attempt number}
RES=$ROOT/results/ws-2/attempt-$ATT/run
mkdir -p "$RES"
FLAGS=(--model gemini-4-hydrogen-xhigh --effort xhigh --dangerously-skip-permissions
  --output-format stream-json --log-file "$RES/agy.log")
date -u +%Y-%m-%dT%H:%M:%SZ > "$RES/started-utc.txt"
python3 -I -c 'import json;print(json.load(open("/Users/lekan/.gemini/bin/agy.version.json"))["version"])' > "$RES/runner-version.txt" 2>&1
cd "$WS" || exit 1
if [ "$ATT" = 1 ]; then
  printf '%s\n' "agy ${FLAGS[*]} -p \"\$(cat BRIEF.md)\"" > "$RES/command.txt"
  "$AGY" "${FLAGS[@]}" -p "$(cat "$WS/BRIEF.md")" > "$RES/stream.jsonl" 2> "$RES/stderr.log"
else
  CID=$(cat "$ROOT/results/ws-2/attempt-1/run/conversation-id.txt")
  printf '%s\n' "agy ${FLAGS[*]} --conversation $CID -p \"\$(cat REVISION.md)\"" > "$RES/command.txt"
  "$AGY" "${FLAGS[@]}" --conversation "$CID" -p "$(cat "$WS/REVISION.md")" > "$RES/stream.jsonl" 2> "$RES/stderr.log"
fi
echo $? > "$RES/exit-code.txt"
date -u +%Y-%m-%dT%H:%M:%SZ > "$RES/finished-utc.txt"
