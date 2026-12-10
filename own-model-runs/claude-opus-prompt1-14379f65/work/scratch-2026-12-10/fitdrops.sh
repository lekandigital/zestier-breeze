#!/usr/bin/env bash
# fit every water drop twice (default init, init from drop A scaled), keep the better
cd ~/Dev/aero-glass-own-model-2026-12-09
S=/Users/lekan/Dev/aero-glass-own-model-2026-12-09/work/scratch-2026-12-10
python3 -I tools/dropfit2.py targets/reference.png $S/nodrops42.png 1510.91,368.91,17.05 --it 300 --out $S/fA0.json > $S/fA0.txt 2>&1
for d in A:1510.91,368.91,17.05 B:1514.26,864.98,15.42 C:142.92,849.42,13.7 D:236.56,863.06,12.99 E:279.19,640.04,14.46 F:323.5,603.6,7.77 G:1511.72,217.5,9.67 H:19.26,29.68,7.43; do
  n=${d%%:*}; g=${d#*:}
  [ $n = A ] || python3 -I tools/dropfit2.py targets/reference.png $S/nodrops42.png $g --it 300 --out $S/f${n}0.json > $S/f${n}0.txt 2>&1
  python3 -I tools/dropfit2.py targets/reference.png $S/nodrops42.png $g --it 300 --init $S/fA0.json --out $S/f${n}1.json > $S/f${n}1.txt 2>&1
  echo "$n default: $(grep 'within' $S/f${n}0.txt)   initA: $(grep 'within' $S/f${n}1.txt)"
done
