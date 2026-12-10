# PROGRESS: Aero Glass three.js Repro Kit (2026-12-09)

Plan: `~/.claude/plans/i-want-to-see-vast-duckling-of-3ea3ab3f-87d6-4114-a5ad-d0f1079f5d49.md`, approved 2026-12-09 19:19 EST.

## Status: built and verified (2026-12-10 01:25 UTC). No frontier runs yet: Lekan launches them.
- [x] 1. Folder created (2026-12-10 00:22 UTC)
- [x] 2. Inputs: images, measured layout.json, overlay, detail crops, REFERENCE_NOTES.md
- [x] 3. three.js 0.184.0 vendored, plus the starter. The starter blends in sRGB space; the first version blended in linear light, so its tint read lavender.
- [x] 4. Harness:
  - the scripts: render.mjs, compare.py, receive.py, box-check.sh, check, new-run.sh, box-setup.sh, board.py, board-capture.mjs, audit-run.sh;
  - compare.py covers frost floors, registration, validity rules and console errors;
  - the self-test passes on both the Mac and the box.
- [x] 5. PROMPT.md, PROMPT-bare.md, PROMPT-blender-addendum.md, RUBRIC.md, README.md. The Blender recipe was tested on Blender 5.1.0 on the Mac.
- [x] 6. Six baselines run through ./check on the box and finalized. The board was captured in light and dark in the box's Chrome (`verification/`).
- [x] 7. Context Dumps README row; report

## Where things are
- **Kit:** this folder. It is frozen; changes go into a copy in a new folder.
- **Mac runs:** `~/Dev/aero-glass-repro-runs/`
  - Baselines are `2026-12-10-baseline-*`. three-smoke-A-1 is superseded; three-smoke-A-2 is current.
  - Transcripts are in `_transcripts/`; the Mac board is in `_board/`.
- **Box:** `~/aero-glass-repro/`
  - `kit/`: its KIT_VERSION names the commit;
  - `runs/<id>/`: `src/`, `score/` (the last 5 iterations plus the final) and `state.json` (the check count);
  - `board/`: `scoreboard.html`, `scoreboard-blind.html` and `captures/`;
  - `node_modules/playwright-core`: 1.60.0, copied from the box's `~/Dev/posepuppet`;
  - `render.lock`.
- **Untouched:** nothing was downloaded, pushed or deployed. No services or ssh keys were added on the box.

## Not mine, read-only
- `~/Dev/aero-twitter-glass-lab` (where the inputs came from)
- `~/Dev/misccomputerthings/aero-glass-benchmark/` (a Codex session's benchmark)

## Next commands
1. `harness/new-run.sh <model> <effort> A 1`, then `cd` into the folder it prints, run `./check --ping`, and paste the printed launch line. Models and efforts:
   - gpt-6.2-sol, ultra;
   - claude-fable-5-2, max;
   - claude-opus-5-5, max;
   - Gemini, after the model-id preflight.
2. After each run:
   1. `harness/audit-run.sh <id>`;
   2. `python3 -I harness/board.py --runs ~/Dev/aero-glass-repro-runs --kit . --out ~/Dev/aero-glass-repro-runs/_board`.
3. When the finals are in, score them blind per `RUBRIC.md`.
4. Optional extras, waiting for Lekan's go:
   - (a) one clean Opus 5.5 subagent attempt;
   - (b) scoring aero-glass-benchmark's demos from read-only copies.
