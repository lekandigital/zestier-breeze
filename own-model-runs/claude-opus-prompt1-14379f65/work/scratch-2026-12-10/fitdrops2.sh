#!/usr/bin/env bash
# refit every water drop with the ring fade: two starts (default init, previous best), keep the better
cd ~/Dev/aero-glass-own-model-2026-12-09
S=/Users/lekan/Dev/aero-glass-own-model-2026-12-09/work/scratch-2026-12-10
for d in A:1510.87,369.15,16.98:1 B:1514.12,865.39,15.41:0 C:142.19,849.39,14.29:1 D:235.68,861.91,13.99:1 E:278.9,639.74,14.63:0 F:323.84,603.6,8.008:0 G:1511.48,217.43,9.781:0 H:18.77,29.47,8.015:0; do
  n=${d%%:*}; rest=${d#*:}; g=${rest%:*}; pk=${rest##*:}
  python3 -I tools/dropfit2.py targets/reference.png $S/nodrops42.png $g --it 300 --out $S/h${n}0.json > $S/h${n}0.txt 2>&1
  python3 -I tools/dropfit2.py targets/reference.png $S/nodrops42.png $g --it 300 --init $S/g${n}${pk}.json --out $S/h${n}1.json > $S/h${n}1.txt 2>&1
  echo "$n default: $(grep 'final rms' $S/h${n}0.txt) | $(grep within $S/h${n}0.txt)   prev: $(grep 'final rms' $S/h${n}1.txt) | $(grep within $S/h${n}1.txt)"
done
echo done
