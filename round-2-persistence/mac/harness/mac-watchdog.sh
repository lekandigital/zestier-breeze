#!/bin/bash
# Exits, which notifies the coordinator, when the Mac's free space drops below 3 GiB
# or when the cap passes.
#   harness/mac-watchdog.sh <cap-seconds>
CAP=${1:-14400}; T0=$(date +%s)
while :; do
  AV=$(df -k /System/Volumes/Data | awk 'NR==2{print $4}')
  if [ "$AV" -lt 3145728 ]; then echo "LOW DISK: $((AV/1024)) MiB free at $(date -u +%H:%M:%SZ)"; exit 0; fi
  if [ $(( $(date +%s) - T0 )) -ge "$CAP" ]; then echo "CAP: ${CAP}s passed at $(date -u +%H:%M:%SZ); free $((AV/1024)) MiB"; exit 0; fi
  sleep 30
done
