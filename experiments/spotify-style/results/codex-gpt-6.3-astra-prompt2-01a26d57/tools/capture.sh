#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.nvm/versions/node/v22.23.1/bin:$HOME/.local/bin:$PATH"
cd "$(dirname "$0")/.."
case "${1:-}" in
  ''|all|smoke|portable) ;;
  *) echo "Use bash tools/capture.sh [all|smoke|portable]" >&2; exit 2 ;;
esac
export TMPDIR="$PWD/tmp" XDG_CACHE_HOME="$PWD/tmp/cache" XDG_CONFIG_HOME="$PWD/tmp/config"
export XDG_DATA_HOME="$PWD/tmp/data" PYTHONDONTWRITEBYTECODE=1
mkdir -p comparisons "$TMPDIR" "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME"
[[ -f index.html ]] || { echo "Missing index.html" >&2; exit 1; }

# Limit the GPU claim to Chromium. Image comparisons run on the CPU.
(
  trap 'gpu-release' EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM
  gpu-claim "Aero glass Chromium capture"
  if [[ "${1:-}" == smoke ]]; then
    python3 -u tools/smoke.py
  elif [[ "${1:-}" == portable ]]; then
    python3 -u tools/portable.py
  else
    python3 -u tools/capture.py "$@"
  fi
)
if [[ "${1:-}" != smoke && "${1:-}" != portable ]]; then python3 tools/compare.py; fi
