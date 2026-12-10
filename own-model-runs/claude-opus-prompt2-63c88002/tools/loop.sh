#!/bin/sh
# One full-page iteration: shoot index.html (wallpaper, checker, css; each with the pill crop), check the
# logs (console / page errors / blocked / failed must be empty), compare every region.
#   tools/loop.sh NN "note"
set -e
cd "$(dirname "$0")/.."
N=${1:?iteration number}
NOTE=${2:-}
mkdir -p shots
node tools/shoot.mjs --pill --out shots/full.png > shots/full.log 2>&1
node tools/shoot.mjs --pill --query bg=checker --out shots/checker.png > shots/checker.log 2>&1
node tools/shoot.mjs --pill --query glass=css --out shots/css.png > shots/css.log 2>&1
for f in shots/full.log shots/checker.log shots/css.log; do
  python3 -I -c "import json,sys; t=open(sys.argv[1]).read(); j=json.loads(t[t.index('{'):]); bad={k:j[k] for k in ('console','pageErrors','blocked','failed') if j.get(k)}; print(sys.argv[1], 'OK' if not bad else bad, 'benchReady', j.get('benchReady'))" "$f"
done
python3 -I tools/compare.py --render shots/full.png --checker shots/checker.png --css shots/css.png --regions all --out "loop/iter-$N" --note "$NOTE" | tail -2
