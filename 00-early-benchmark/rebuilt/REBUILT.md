# Rebuilt GPT-6.2 Sol ultra pages (7:07 PM first attempt, 7:13 PM revision)

Two "Reproduce with Sol Ultra" attempts ran in `../sol-ultra-demo/`: the first from 6:56 to 7:07 PM, the revision from 7:08 to 7:13 PM US Eastern on 2026-12-09. Each one overwrote the page in place: the revision overwrote the first attempt, and the 9:31 PM Codex own-model runs later overwrote the revision. Only the screenshots survived, in `../sol-ultra-first/` and `../sol-ultra-final/`.

These two folders rebuild the code. [`replay.py`](replay.py) starts from the untouched `../starter/`. It then replays every step that wrote a page file, in timestamp order, taken from the Codex rollouts of that run (thread `01a25d3c…`: `18-56-36` and its helper sessions `18-56-50`, `18-56-56`, `18-57-00`). That's 13 patches and 3 shell writes. All of them applied cleanly.

- `sol-ultra-attempt-1-7.07pm/`: the replay stops at 00:08 UTC, before the revision.
- `sol-ultra-revision-7.13pm/`: the replay stops at 00:14 UTC, the end of the revision.

**Verification.** Each folder was rendered with the benchmark's own `../tools/capture.mjs` in the same Chromium 141.0.7390.37 build with SwiftShader. All 6 images match the original captures with 0 differing pixels: wallpaper, checkerboard and forced CSS, each as a full frame and a pill crop. The keyboard, resize, pill-bounds and error results in `capture.json` are also identical. The renders are in each folder's `verify-render/`.
