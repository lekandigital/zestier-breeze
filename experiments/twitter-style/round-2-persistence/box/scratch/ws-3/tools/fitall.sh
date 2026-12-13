#!/bin/bash
# fit body fields + rim profiles level by level, then shoot the result
cd /home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3
T=/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools
LEVELS=${LEVELS:-"1 2 3 4"}
for L in $LEVELS; do
  node tools/shoot.mjs --query "raw=$L&lights=0" --out shots/raw$L.png > /dev/null 2>&1
  python3 -I $T/fitbody.py shots/raw$L.png $L
  [[ -z "$NORIM" ]] && python3 -I $T/rimlut.py shots/raw$L.png $L
done
OUT=${1:-shots/cur.png}
node tools/shoot.mjs --out $OUT --pill 2>&1 | grep -E 'pageErrors|console' -A2 | grep -v '^\s*\]' | head -8
python3 -I $T/compare.py $OUT ${OUT%.png}-pill.png /home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/ana/$(basename ${OUT%.png})
