#!/bin/bash
# Freeze, capture and audit one finished attempt.
#   harness/finish-attempt.sh <ws-N> <attempt> [claude-transcript.jsonl]
# 1. commits the workspace and tags it attempt-K
# 2. copies it to results/<ws>/attempt-K/snapshot (no .git, no tools/node_modules)
# 3. renders the snapshot with capture.mjs and crops.py
# 4. after attempt 1: writes review-1/ (screenshots + HARNESS.md) and REVISION.md into the workspace
# 5. audits the run log (audit.py)
set -eu
ROOT=/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09
WS=${1:?ws-N}; ATT=${2:?attempt}; TRANSCRIPT=${3:-}
W=$ROOT/entrants/$WS
R=$ROOT/results/$WS/attempt-$ATT
mkdir -p "$R/run"
git -C "$W" add -A
git -C "$W" -c user.name="Benchmark harness" -c user.email="bench@localhost" commit -q -m "attempt-$ATT as captured by the harness" || true
git -C "$W" tag -f "attempt-$ATT" >/dev/null
git -C "$W" rev-parse HEAD > "$R/run/workspace-commit.txt"
rm -rf "$R/snapshot"
rsync -a --exclude .git --exclude tools/node_modules "$W/" "$R/snapshot/"
node "$ROOT/harness/capture.mjs" "$R/snapshot" "$R/capture"
if [ "$ATT" = 1 ]; then
  python3 -I "$ROOT/harness/crops.py" "$R/capture" "$W/review-1"
  cp "$ROOT/harness/REVISION.md" "$W/REVISION.md"
else
  python3 -I "$ROOT/harness/crops.py" "$R/capture"
fi
if [ "$WS" = ws-3 ]; then
  python3 -I "$ROOT/harness/audit.py" "$WS" "$ATT" "$TRANSCRIPT"
else
  python3 -I "$ROOT/harness/audit.py" "$WS" "$ATT"
fi
echo "- $(date -u +%Y-%m-%dT%H:%M:%SZ) $WS attempt $ATT finished: snapshot, capture, crops, audit done." >> "$ROOT/PROGRESS.md"
