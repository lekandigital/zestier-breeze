#!/usr/bin/env bash
# Make a fresh, self-contained run folder for one attempt, and print the line that launches it.
#
#   harness/new-run.sh <model> <effort> <arm> [n]
#     model   e.g. gpt-6.2-sol, claude-fable-5-2, claude-opus-5-5, a full Gemini id (gemini-...), or baseline
#     effort  e.g. ultra, xhigh, max, high (written into the folder name and the launch line)
#     arm     A     the full prompt: three.js glass (PROMPT.md)
#             B     the full prompt + Blender-baked lighting sprites (PROMPT.md + PROMPT-blender-addendum.md)
#             bare  the control: one paragraph and the two images (PROMPT-bare.md)
#     n       attempt number (default 1)
#
# Runs live in ~/Dev/aero-glass-repro-runs/<UTC date>-<model>-<effort>-<arm>-<n>/ (override with AERO_RUNS).
# CLI transcripts go to ~/Dev/aero-glass-repro-runs/_transcripts/<id>.jsonl, outside the run folder.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
RUNS="${AERO_RUNS:-$HOME/Dev/aero-glass-repro-runs}"
[ $# -ge 3 ] || { sed -n '2,15p' "$0"; exit 2; }
model="$1"; effort="$2"; arm="$3"; n="${4:-1}"
case "$arm" in A|B|bare) ;; *) echo "arm must be A, B or bare"; exit 2 ;; esac
[[ "$model$effort$n" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "model, effort and n: letters, digits, . _ - only"; exit 2; }
id="$(date -u +%Y-%m-%d)-$model-$effort-$arm-$n"
dir="$RUNS/$id"
[ -e "$dir" ] && { echo "already exists: $dir"; exit 1; }
mkdir -p "$dir/inputs" "$RUNS/_transcripts"

cp "$KIT/harness/check" "$dir/check"
chmod +x "$dir/check"
cp "$KIT/inputs/background.png" "$dir/background.png"
mkdir -p "$dir/vendor"
cp -R "$KIT/vendor/three" "$dir/vendor/three"
cp "$KIT/inputs/reference.png" "$dir/inputs/reference.png"
if [ "$model" = baseline ]; then
  :   # baselines: the page is copied in by hand; no prompt, no inputs beyond the reference
elif [ "$arm" = bare ]; then
  cp "$KIT/PROMPT-bare.md" "$dir/PROMPT.md"
else
  cp "$KIT/starter/index.html" "$dir/index.html"
  cp "$KIT/inputs/layout.json" "$KIT/inputs/layout-overlay.png" "$KIT/inputs/REFERENCE_NOTES.md" "$dir/inputs/"
  cp -R "$KIT/inputs/crops" "$dir/inputs/crops"
  mkdir -p "$dir/inputs/analysis"
  cp "$KIT/inputs/analysis/fits.json" "$KIT/inputs/analysis/frost-model.png" "$KIT/inputs/analysis/glass-layer.png" "$dir/inputs/analysis/"
  cp "$KIT/PROMPT.md" "$dir/PROMPT.md"
  if [ "$arm" = B ]; then
    printf '\n\n' >> "$dir/PROMPT.md"
    cat "$KIT/PROMPT-blender-addendum.md" >> "$dir/PROMPT.md"
    mkdir -p "$dir/blender"
    cp "$KIT/blender/droplet_flare_bake.py" "$dir/blender/"
  fi
fi
kitv="$(git -C "$KIT" log -1 --format=%h -- . 2>/dev/null || echo unknown)"
python3 - "$dir/run.json" "$id" "$model" "$effort" "$arm" "$n" "$kitv" <<'PY'
import json, sys, time
p, id_, model, effort, arm, n, kitv = sys.argv[1:]
json.dump({'id': id_, 'model': model, 'effort': effort, 'arm': arm, 'n': int(n), 'cli': None,
           'created_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'kit_commit': kitv,
           'budget': 8, 'checks_used': 0, 'tokens': None, 'notes': ''}, open(p, 'w'), indent=1)
PY

t="$RUNS/_transcripts/$id.jsonl"
q() { printf '%q' "$1"; }
echo "run folder: $dir"
echo
echo "1) preflight (free): cd $(q "$dir") && ./check --ping"
echo
echo "2) launch, by model family (run from a normal terminal; the transcript goes outside the run folder):"
case "$model" in
  gpt-*|o[0-9]*|codex*)
    echo "cd $(q "$dir") && codex exec --json --skip-git-repo-check -m $model -c model_reasoning_effort=$effort -s workspace-write -c sandbox_workspace_write.network_access=true --disable browser_use --disable browser_use_external --disable browser_use_full_cdp_access --disable computer_use --disable in_app_browser --disable image_generation \"\$(cat PROMPT.md)\" > $(q "$t") 2>&1"
    echo "   (network is on only so ./check can reach the box; browsers, computer use and image generation are off; web search stays off without --search)" ;;
  claude-*)
    echo "cd $(q "$dir") && claude -p --model $model --effort $effort --output-format stream-json --verbose --strict-mcp-config --permission-mode dontAsk --allowedTools Bash Read Write Edit Glob Grep --disallowedTools WebSearch WebFetch Agent \"\$(cat PROMPT.md)\" > $(q "$t") 2>&1"
    echo "   (no MCP servers, no web, no subagents; Read shows images to the model)" ;;
  gemini-*)
    echo "cd $(q "$dir") && gemini -m $model --approval-mode yolo -o stream-json -p \"\$(cat PROMPT.md)\" > $(q "$t") 2>&1"
    echo "   (preflight the model id first: gemini -m $model -p 'Reply with the single word OK')" ;;
  *)
    echo "(no launch line for '$model'; baselines are copied in by hand: cp <kit>/baselines/<name>/* $(q "$dir")/)" ;;
esac
echo
echo "3) afterwards: $(q "$KIT/harness/audit-run.sh") $id"
