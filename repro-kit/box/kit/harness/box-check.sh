#!/usr/bin/env bash
# The box side of ./check (Aero glass repro kit). The Mac's ./check calls it over ssh; nothing else should.
#
#   box-check.sh ping                                       versions and budget (free)
#   box-check.sh check  <run-id> [--final] < upload.tar     receive, render in Chrome, score; prints ITER=... USED=...
#   box-check.sh fetch  <run-id> <iter>    > results.tar    one scored iteration (iter-N or final)
#   box-check.sh status <run-id>                            checks used (free)
#   box-check.sh board                                      rebuild ~/aero-glass-repro/board/
#
# One render at a time (flock on ~/aero-glass-repro/render.lock). 8 scored checks per run, then one --final, which
# adds the twin and grid captures and the detail sheets and freezes the run. A check that fails inside the harness
# itself (not the page) is not counted. Only the last 5 iterations are kept here; the Mac keeps every one it fetched.
set -uo pipefail
ROOT="$HOME/aero-glass-repro"
KIT="$ROOT/kit"
NODE="${AERO_NODE:-$HOME/.nvm/versions/node/v22.23.1/bin/node}"
BUDGET="${AERO_BUDGET:-8}"
KEEP=5

valid_id() { [[ "${1:-}" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{2,100}$ ]] || { echo "check: bad run id '${1:-}'" >&2; exit 2; }; }

state() {  # state <state.json> get|count <iter> <seconds> <overall>|freeze
  python3 -I - "$@" <<'PY'
import json, sys, time
p, op = sys.argv[1], sys.argv[2]
try:
    s = json.load(open(p))
except Exception:
    s = {'checks_used': 0, 'frozen': False, 'history': []}
if op == 'get':
    print(s.get('checks_used', 0), 1 if s.get('frozen') else 0)
    sys.exit(0)
it, secs, overall = sys.argv[3], float(sys.argv[4]), sys.argv[5]
s.setdefault('history', []).append({'iter': it, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'seconds': secs,
                                    'overall': None if overall in ('', 'None') else float(overall)})
if op == 'count':
    s['checks_used'] = s.get('checks_used', 0) + 1
elif op == 'freeze':
    s['frozen'] = True
s['budget'] = int(sys.argv[6])
json.dump(s, open(p, 'w'), indent=1)
PY
}

cmd="${1:-}"
shift || true
case "$cmd" in
ping)
  echo "pong from $(hostname) at $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "kit: $(cat "$KIT/KIT_VERSION" 2>/dev/null || echo unknown)"
  echo "chrome: $(google-chrome-stable --version 2>/dev/null)"
  echo "node: $("$NODE" --version 2>/dev/null) | playwright-core $(python3 -I -c "import json;print(json.load(open('$ROOT/node_modules/playwright-core/package.json'))['version'])" 2>/dev/null)"
  echo "python: $(python3 -I -c 'import sys, numpy, PIL; print(sys.version.split()[0], "numpy", numpy.__version__, "Pillow", PIL.__version__)')"
  echo "budget: $BUDGET scored checks per run, then ./check --final"
  ;;
status)
  valid_id "${1:-}"
  f="$ROOT/runs/$1/state.json"
  if [ -f "$f" ]; then cat "$f"; else echo '{"checks_used": 0, "frozen": false}'; fi
  ;;
fetch)
  valid_id "${1:-}"
  [[ "${2:-}" =~ ^(iter-[0-9]+|final)$ ]] || { echo "check: bad iteration '${2:-}'" >&2; exit 2; }
  tar -C "$ROOT/runs/$1/score" -cf - "$2"
  ;;
board)
  python3 -I "$KIT/harness/board.py" --runs "$ROOT/runs" --kit "$KIT" --out "$ROOT/board"
  ;;
check)
  id="${1:-}"
  valid_id "$id"
  shift
  final=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --final) final=1 ;;
      *) echo "check: unknown option $1" >&2; exit 2 ;;
    esac
    shift
  done
  RUN="$ROOT/runs/$id"
  mkdir -p "$RUN/score"
  # 1. receive this run's files (only its own incoming folder is touched, so no lock yet)
  if ! python3 -I "$KIT/harness/receive.py" --dest "$RUN/incoming" > "$RUN/incoming.json"; then
    echo "check: upload refused:"; cat "$RUN/incoming.json"; rm -rf "$RUN/incoming"; exit 3
  fi
  # 2. one render at a time on this box
  exec 9>"$ROOT/render.lock"
  if ! flock -w 1800 9; then echo "check: the box renderer stayed busy for 30 minutes; try again later (not counted)"; exit 4; fi
  read -r used frozen < <(state "$RUN/state.json" get)
  if [ "$frozen" = 1 ]; then echo "check: this run is frozen (its final check is done)"; exit 5; fi
  if [ "$final" = 0 ] && [ "$used" -ge "$BUDGET" ]; then
    echo "check: budget used ($used of $BUDGET scored checks). Finish with ./check --final"; exit 6
  fi
  if [ "$final" = 1 ]; then iter=final; caps=main,swap,twin,grid; else iter="iter-$((used + 1))"; caps=main,swap; fi
  rm -rf "$RUN/src"
  mv "$RUN/incoming" "$RUN/src"
  OUT="$RUN/score/$iter"
  rm -rf "$OUT"
  mkdir -p "$OUT"
  mv "$RUN/incoming.json" "$OUT/upload.json"
  t0=$(date +%s)
  if ! "$NODE" "$KIT/harness/render.mjs" --src "$RUN/src" --kit "$KIT" --out "$OUT" --captures "$caps" > "$OUT/render.log" 2>&1; then
    echo "check: the renderer itself failed (not counted against your budget):"; tail -n 8 "$OUT/render.log"; rm -rf "$OUT"; exit 7
  fi
  label="$iter"   # drawn into compare.png, which the blind board links: never the run id (it names the model)
  extra=()
  [ "$final" = 1 ] && extra+=(--final)
  if ! python3 -I "$KIT/harness/compare.py" score --kit "$KIT" --dir "$OUT" --src "$RUN/src" --label "$label" "${extra[@]}" > "$OUT/score.log" 2>&1; then
    echo "check: the scorer itself failed (not counted against your budget):"; tail -n 8 "$OUT/score.log"; exit 8
  fi
  secs=$(( $(date +%s) - t0 ))
  overall=$(python3 -I -c "import json,sys; print(json.load(open(sys.argv[1]))['overall'])" "$OUT/metrics.json" 2>/dev/null)
  if [ "$final" = 1 ]; then state "$RUN/state.json" freeze "$iter" "$secs" "$overall" "$BUDGET"; else state "$RUN/state.json" count "$iter" "$secs" "$overall" "$BUDGET"; fi
  read -r used frozen < <(state "$RUN/state.json" get)
  # keep the last $KEEP scored iterations here (and the final)
  ls -1d "$RUN"/score/iter-* 2>/dev/null | sort -V | head -n "-$KEEP" | xargs -r rm -rf
  python3 -I "$KIT/harness/board.py" --runs "$ROOT/runs" --kit "$KIT" --out "$ROOT/board" > /dev/null 2>&1 || true
  head -n 1 "$OUT/render.log"
  cat "$OUT/summary.txt"
  echo "box time: ${secs}s"
  echo "ITER=$iter USED=$used BUDGET=$BUDGET FROZEN=$frozen"
  ;;
*)
  echo "usage: box-check.sh ping | check <run-id> [--final] | fetch <run-id> <iter> | status <run-id> | board" >&2
  exit 2
  ;;
esac
