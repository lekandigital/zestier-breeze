#!/bin/sh
# One pill iteration: shoot pill.html (wallpaper, checker, css) and compare. Usage: tools/pill-loop.sh NN "note"
set -e
cd "$(dirname "$0")/.."
N=${1:?iteration number}
NOTE=${2:-}
mkdir -p shots
node tools/shoot.mjs --page pill.html --out shots/pill-page.png > shots/pill-page.log 2>&1
node tools/shoot.mjs --page pill.html --query bg=checker --out shots/pill-checker.png > shots/pill-checker.log 2>&1
node tools/shoot.mjs --page pill.html --query glass=css --out shots/pill-css.png > shots/pill-css.log 2>&1
for f in shots/pill-page.log shots/pill-checker.log shots/pill-css.log; do
  python3 -I -c "import json,sys; t=open(sys.argv[1]).read(); j=json.loads(t[t.index('{'):]); bad={k:j[k] for k in ('console','pageErrors','blocked','failed') if j.get(k)}; print(sys.argv[1], 'OK' if not bad else bad)" "$f"
done
python3 -I tools/compare.py --render shots/pill-page.png --checker shots/pill-checker.png --css shots/pill-css.png --regions pill --out "loop/iter-$N" --note "$NOTE" | tail -2
python3 -I tools/profiles.py --render shots/pill-page.png --plot "loop/iter-$N/profiles.png" | grep '^=='
