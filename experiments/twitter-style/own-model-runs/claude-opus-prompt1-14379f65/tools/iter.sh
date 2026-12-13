#!/usr/bin/env bash
# tools/iter.sh NN [extra shoot.mjs args]: screenshot the page into iterations/NN and compare it with the reference
set -euo pipefail
cd "$(dirname "$0")/.."
N="$1"; shift || true
D="iterations/$N"; mkdir -p "$D"
node tools/shoot.mjs --out "$D/shot.png" --pill "$@" > "$D/shoot.json"
python3 -c "import json,sys; j=json.load(open('$D/shoot.json')); print('shoot:', {k: j.get(k) for k in ('benchReady','ms','consoleErrors','pageErrors','blocked','errors')})" 2>/dev/null || cat "$D/shoot.json"
python3 -I tools/compare.py "$D"
