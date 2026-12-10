#!/bin/bash
# Exits, which notifies the coordinator, when the Mac's free space drops below a stop line
# or when the cap passes.
#   harness/mac-watchdog.sh <cap-seconds> [stop-line-MiB, default 3072] [check-every-seconds, default 30]
CAP=${1:-14400}; MIN_MIB=${2:-3072}; EVERY=${3:-30}; T0=$(date +%s)
while :; do
  AV=$(df -k /System/Volumes/Data | awk 'NR==2{print $4}')
  if [ "$AV" -lt $((MIN_MIB*1024)) ]; then echo "LOW DISK: $((AV/1024)) MiB free at $(date -u +%H:%M:%SZ) (stop line ${MIN_MIB} MiB)"; exit 0; fi
  if [ $(( $(date +%s) - T0 )) -ge "$CAP" ]; then echo "CAP: ${CAP}s passed at $(date -u +%H:%M:%SZ); free $((AV/1024)) MiB"; exit 0; fi
  sleep "$EVERY"
done
