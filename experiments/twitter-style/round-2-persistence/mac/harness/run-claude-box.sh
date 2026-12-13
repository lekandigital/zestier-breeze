#!/bin/bash
# Runs on the box. Resumes the ws-3 (Claude Opus 5.5) conversation with the Claude Code CLI,
[line omitted: private]
#   run-claude-box.sh <attempt> <session-id> <prompt-file> <cap-seconds>
# GPU: CUDA hidden, EGL/GLX forced to Mesa and Vulkan to lavapipe, no display, so the RTX cards are never used.
set -u
ROOT=/home/o/aero-glass-benchmark-persist-2026-12-09
ATT=$1; SID=$2; PROMPT_FILE=$3; CAP=$4
W=$ROOT/entrants/ws-3; RES=$ROOT/results/ws-3/attempt-$ATT/run
mkdir -p "$RES"
# ~/.local/bin first: it holds the native Claude Code; nvm's node folder also holds an old npm claude (2.1.220).
export PATH=/home/o/.local/bin:/home/o/.nvm/versions/node/v22.23.1/bin:$PATH
export CUDA_VISIBLE_DEVICES= __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json __GLX_VENDOR_LIBRARY_NAME=mesa
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json
unset DISPLAY WAYLAND_DISPLAY
cd "$W"
[ "$(command -v claude)" = /home/o/.local/bin/claude ] || { echo "wrong claude: $(command -v claude)" > "$RES/box-stderr.txt"; echo 99 > "$RES/box-exit-code.txt"; exit 1; }
claude --version > "$RES/box-runner-version.txt" 2>&1
date -u +%Y-%m-%dT%H:%M:%SZ > "$RES/box-started-utc.txt"
[line omitted: private]
  --model claude-opus-5-5 --effort max --dangerously-skip-permissions --output-format stream-json --verbose \
  > "$RES/box-stream.jsonl" 2> "$RES/box-stderr.txt"
echo $? > "$RES/box-exit-code.tmp"
date -u +%Y-%m-%dT%H:%M:%SZ > "$RES/box-finished-utc.txt"
mv "$RES/box-exit-code.tmp" "$RES/box-exit-code.txt"
