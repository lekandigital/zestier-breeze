#!/bin/bash
# Google entry (ws-2) through the Antigravity CLI, run ON THE BOX (owner's request,
# 2026-12-10: "use the best antigravity gemini model on most effort ... on the box").
# The box's agy offers Gemini 4 Hydrogen low/medium/high/xhigh (no Carbon), so this is
# gemini-4-hydrogen-xhigh with --effort xhigh: agy says Hydrogen has no "max" effort
# (available: low, medium, high, xhigh), checked on the box 2026-12-10.
#   run-agy-box.sh 1   first attempt: the full BRIEF.md as the prompt
#   run-agy-box.sh 2   revision: continues the attempt-1 conversation with REVISION.md
set -u
ROOT=/home/o/aero-glass-benchmark-persist-2026-12-09
WS=$ROOT/entrants/ws-2
AGY=/home/o/.local/bin/agy
# node 22 first, so the entrant's `node tools/shoot.mjs` doesn't hit the system node 12
export PATH=/home/o/.nvm/versions/node/v22.23.1/bin:/home/o/.local/bin:/usr/local/bin:/usr/bin:/bin
ATT=${1:?attempt number}
RES=$ROOT/results/ws-2/attempt-$ATT/run
mkdir -p "$RES"
FLAGS=(--model gemini-4-hydrogen-xhigh --effort xhigh --dangerously-skip-permissions
  --output-format stream-json --log-file "$RES/agy.log")
date -u +%Y-%m-%dT%H:%M:%SZ > "$RES/started-utc.txt"
"$AGY" --version > "$RES/runner-version.txt" 2>&1
cd "$WS" || exit 1
if [ "$ATT" = 1 ]; then
  printf '%s\n' "agy ${FLAGS[*]} -p \"\$(cat BRIEF.md)\"" > "$RES/command.txt"
  "$AGY" "${FLAGS[@]}" -p "$(cat "$WS/BRIEF.md")" > "$RES/stream.jsonl" 2> "$RES/stderr.log"
else
  CID=$(cat "$ROOT/results/ws-2/attempt-1/run/conversation-id.txt")
  printf '%s\n' "agy ${FLAGS[*]} --conversation $CID -p \"\$(cat REVISION.md)\"" > "$RES/command.txt"
  "$AGY" "${FLAGS[@]}" --conversation "$CID" -p "$(cat "$WS/REVISION.md")" > "$RES/stream.jsonl" 2> "$RES/stderr.log"
fi
echo $? > "$RES/exit-code.txt.tmp"
date -u +%Y-%m-%dT%H:%M:%SZ > "$RES/finished-utc.txt"
grep -o '"conversation_id":"[^"]*"\|"conversationId":"[^"]*"' "$RES/stream.jsonl" | head -1 | sed 's/.*:"//; s/"$//' > "$RES/conversation-id.txt"
mv "$RES/exit-code.txt.tmp" "$RES/exit-code.txt"
