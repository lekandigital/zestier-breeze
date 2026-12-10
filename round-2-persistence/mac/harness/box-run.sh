#!/bin/bash
# Mac side of the ws-2 (Gemini, box) run.
#   harness/box-run.sh <attempt>
# 1. mirrors entrants/ws-2 (with .git and review-1/) and run-agy-box.sh to the box
# 2. starts run-agy-box.sh detached on the box (it survives ssh drops)
# 3. waits for its exit-code.txt, polling once a minute
# 4. mirrors the box workspace and run folder back here
set -u
MAC=/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09
BOX=/home/o/aero-glass-benchmark-persist-2026-12-09
ATT=${1:?attempt}
RUN=results/ws-2/attempt-$ATT/run
ssh box "mkdir -p $BOX/entrants/ws-2 $BOX/harness $BOX/$RUN" || exit 1
rsync -a --delete "$MAC/entrants/ws-2/" "box:$BOX/entrants/ws-2/" || exit 1
rsync -a "$MAC/harness/run-agy-box.sh" "box:$BOX/harness/" || exit 1
if [ "$ATT" = 2 ]; then rsync -a "$MAC/results/ws-2/attempt-1/run/conversation-id.txt" "box:$BOX/results/ws-2/attempt-1/run/" || exit 1; fi
ssh box "cd ~; setsid nohup bash $BOX/harness/run-agy-box.sh $ATT > $BOX/$RUN/launcher.log 2>&1 < /dev/null &" || exit 1
echo "$(date -u +%H:%M:%SZ) launched ws-2 attempt $ATT on the box"
while :; do
  sleep 60
  if ssh -o ConnectTimeout=10 box "test -f $BOX/$RUN/exit-code.txt" 2>/dev/null; then break; fi
done
mkdir -p "$MAC/$RUN"
rsync -a --delete "box:$BOX/entrants/ws-2/" "$MAC/entrants/ws-2/"
rsync -a "box:$BOX/$RUN/" "$MAC/$RUN/"
echo "$(date -u +%H:%M:%SZ) ws-2 attempt $ATT finished on the box, exit $(cat "$MAC/$RUN/exit-code.txt")"
