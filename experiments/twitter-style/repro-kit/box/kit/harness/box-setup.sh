#!/usr/bin/env bash
# Install or refresh the scoring side on the box:  ~/aero-glass-repro/{kit,runs,board,node_modules/playwright-core}
#
#   harness/box-setup.sh [--selftest]
#
# Copies only what the box needs (harness, plates, vendor/three, the reference and its analysis) with tar over ssh,
# and swaps it in under the render lock so no check sees a half-copied kit. playwright-core 1.60.0 is copied from the
# box's own ~/Dev/posepuppet/node_modules (nothing is downloaded). Runs and boards already on the box are kept.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
BOX="${AERO_BOX:-box}"
ssh_box() { ssh -o BatchMode=yes -o ConnectTimeout=10 "$BOX" "$@"; }
ver="$(git -C "$KIT" log -1 --format='%h %cI' -- . 2>/dev/null || echo unknown) (box-setup $(date -u +%Y-%m-%dT%H:%M:%SZ))"

ssh_box 'set -e
R="$HOME/aero-glass-repro"; mkdir -p "$R/runs" "$R/board" "$R/node_modules"
if [ ! -f "$R/node_modules/playwright-core/package.json" ]; then cp -a "$HOME/Dev/posepuppet/node_modules/playwright-core" "$R/node_modules/"; fi
command -v google-chrome-stable >/dev/null; command -v flock >/dev/null
test -x "$HOME/.nvm/versions/node/v22.23.1/bin/node"'

COPYFILE_DISABLE=1 tar --no-mac-metadata --no-xattrs -C "$KIT" -cf - harness plates vendor inputs/reference.png inputs/layout.json inputs/analysis/fits.json \
  | ssh_box "set -e
R=\"\$HOME/aero-glass-repro\"; rm -rf \"\$R/kit.new\"; mkdir \"\$R/kit.new\"; tar -xf - -C \"\$R/kit.new\"
printf '%s\n' $(printf '%q' "$ver") > \"\$R/kit.new/KIT_VERSION\"
chmod +x \"\$R/kit.new/harness/box-check.sh\"
exec 9>\"\$R/render.lock\"; flock -w 1800 9
rm -rf \"\$R/kit.old\"; if [ -d \"\$R/kit\" ]; then mv \"\$R/kit\" \"\$R/kit.old\"; fi; mv \"\$R/kit.new\" \"\$R/kit\"; rm -rf \"\$R/kit.old\""

ssh_box 'bash "$HOME/aero-glass-repro/kit/harness/box-check.sh" ping'
if [ "${1:-}" = --selftest ]; then
  ssh_box 'cd "$HOME/aero-glass-repro" && python3 -I kit/harness/compare.py selftest --kit kit'
fi
