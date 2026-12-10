#!/bin/zsh
# Fit every layout element in parallel (4 at a time, 2 BLAS threads each).
#   tools/fit-all.sh [element ...]   (default: all)   extra flags via FITFLAGS="--fresh --rounds 24"
cd "${0:A:h}/.."
if (( $# )); then els=($@); else els=(sidebar feed rightcol composer account card brcard thumb home compose post avatar avatar-ring chevron); fi
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
flags=(${=FITFLAGS:-})
n=0
for e in $els; do
  { python3 -I tools/fit_panels.py $e $flags > loop/measure/fit-$e.log 2>&1; print "done $e ($?)"; } &
  (( ++n % 4 == 0 )) && wait      # batches of 4 (jobs -r does not count reliably here)
done
wait
