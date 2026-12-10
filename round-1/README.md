# Aero glass model benchmark (2026-12-09)

Three models build the same standalone Aero glass demo from the same starter folder. Each gets one first attempt and one screenshot-assisted revision. The harness renders every attempt in one pinned Chromium build, and the results are scored blind.

The protocol comes from the "Aero glass model benchmark" plan pasted on 2026-12-09. Its brief is reproduced word for word at the top of [`starter/BRIEF.md`](starter/BRIEF.md).

## Lineup

| Workspace | Model asked for | Model actually used | Reasoning | Runner |
|---|---|---|---|---|
| `entrants/ws-1` | GPT-6.2 Sol Ultra | `gpt-6.2-sol` | `ultra` | Codex CLI 0.172.0, `codex exec`, ChatGPT login |
| `entrants/ws-2` | Gemini 4 Carbon High | `gemini-4-hydrogen-xhigh` (substitute, see below) | `xhigh` | Antigravity CLI `agy` 1.5.26, print mode |
| `entrants/ws-3` | Claude Fable 5.2 Max, then Claude Opus 5.5 at its highest setting (owner's change, 2026-12-10) | `claude-opus-5-5` | `max` | Claude Code 2.1.336 subagent (Agent tool, general-purpose) inside the owner's interactive session |

- **Gemini substitution.** This Google account's model list (`agy models`, 2026-12-09) offers only Gemini 4 Hydrogen at Low, Medium, High and XHigh. Carbon isn't offered. The `agy` binary names Carbon variants up to `gemini-4-carbon-high`, so "Carbon High" is Carbon's top setting. The stand-in is Hydrogen at its own top setting, XHigh. The Gemini CLI 0.26.0 can't run this Workspace account without a `GOOGLE_CLOUD_PROJECT`, so `agy` is the runner.
- **Claude run.** The owner asked for Opus 5.5 at its highest setting instead of Fable (2026-12-10 ~00:20Z) and asked me to run it. `claude -p` is blocked on this account, so it runs as a subagent of the owner's interactive Claude Code session. Its prompt is the full `BRIEF.md` plus a short preface that names its folder, because a subagent doesn't start inside its workspace, and tells it to ignore unrelated memories. Its revision is sent to the same agent. The by-hand Fable launcher was removed.
- Fable 5.2 is the Fable version Anthropic lists publicly. No Fable 5.6 is offered here.

## What every entrant gets

The starter folder ([`starter/`](starter/)) is copied unchanged into each workspace. Each workspace is its own git repo, with the starter as its first commit.

- `BRIEF.md`: the brief plus neutral benchmark conventions. These cover the file layout, the `?bg=checker` and `?glass=css` switches, the `data-bench="search-pill"` crop hook, the shared browser tool, and no network, packages, web search or AI image generation.
- `reference/reference-full.png` (1535×1024) and `reference/reference-pill.png` (1024×162): the two visual targets, copied from `aero-twitter-glass-lab/public/`.
- `assets/wallpaper.png`: the lab's clean wallpaper (`public/aero-bg.png`, 1535×1024).
- `assets/checkerboard.png`: 1535×1024, with 16 px cells of #ececec and #3c3c3c. Made by `harness/prep_assets.py`.
- `vendor/three-0.180.0/`: `build/` and `examples/jsm/` from the npm tarball `three@0.180.0`. The tarball's sha512 matched the registry's integrity value.
- `tools/shoot.mjs`: the one browser tool. It uses playwright-core 1.65.2 driving Chromium 159.0.8154.6 (build 1255) in new headless mode, with GPU WebGL through ANGLE Metal on the Apple M5, at 1535×1024 and DPR 1.

No earlier lab implementation is in the starter. The prompt is the full text of `BRIEF.md`, the same for all three. The runners' own browser features are switched off where a flag exists: Codex uses `--disable browser_use/computer_use/in_app_browser/plugins/image_generation` and `web_search=disabled`, and Claude uses `--no-chrome` and denies `WebSearch`/`WebFetch`. The rest is enforced by the brief's instructions only. Codex's global memories feature is off on this Mac.

## Capture protocol

`node harness/capture.mjs <site> <out>`, then `python3 -I harness/crops.py <out> [<feedbackDir>]`.

- Every attempt is rendered in one Chromium build at DPR 1. The scenarios are:
  - `full`: the wallpaper at 1535×1024
  - `checker`: `?bg=checker`
  - `param-css`: `?glass=css`
  - `nowebgl`: Chromium launched with WebGL off
  - `keyboard-*`: Tab from the page start to the search field, type "aero glass", press Enter
  - `resize-*`: live resize from 1535×1024 to 1180×820, then 1920×1080, then back
  - `fresh-1280x800`: a fresh load at 1280×800
- Pill crops are enlarged to 1024×162 in two ways:
  - **`*-pill.png`** is framed on the `data-bench="search-pill"` box, using the reference's own framing: the rim sits at x 33–988 and y 22–134 of the 1024×162 reference.
  - **`*-pill-fixed.png`** is cut at the reference pill's position in the frame. That box is x 1034.45, y 34.40, 372.63×59.10. It was found by matching `reference-pill.png` against `reference-full.png`, with an RMSE of 3.1/255.
- The revision round gives each entrant `review-1/`. It holds the comparison sheets, the key frames and `HARNESS.md`, which lists objective facts only: errors, blocked requests, keyboard reach and resize stability. There's no subjective critique, and every entrant gets the same revision prompt ([`harness/REVISION.md`](harness/REVISION.md)).

## Scoring (blind)

The weights are 40% pill fidelity, 25% full layout and panel materials, 20% live refraction, and 15% keyboard search, resizing and fallback. On the checkerboard, look for grid lines that visibly bend near the rim while the search icon stays sharp. Review pages and the scoring sheet go in `review/`. The blind key that maps entries to models is kept apart from the review pages.

## Run record (all six attempts complete, 2026-12-10)

| Entrant | Attempt | Start (UTC) | Minutes | Tool calls | Tokens (runner's own accounting) | Audit flags |
|---|---|---|---|---|---|---|
| GPT-6.2 Sol, ultra (Codex) | first | 00:03:09 | 10.5 | 39 | in 2,447,625 (2,380,800 cached), out 27,961 (reasoning 7,722) | 3 (false positives) |
| GPT-6.2 Sol, ultra (Codex) | revision | 00:14:41 | 7.3 | 46 | in 8,342,191 (8,194,304 cached), out 44,750 (reasoning 14,088) | 1 (false positives) |
| Gemini 4 Hydrogen, xhigh (agy) | first | 00:03:10 | 10.3 | 79 | in 265,949 + cache read 6,096,381, out 133,435, thinking 57,099 | 0 |
| Gemini 4 Hydrogen, xhigh (agy) | revision | 00:14:01 | 3.0 | 29 | in 66,526 + cache read 2,759,409, out 34,839, thinking 7,636 | 0 |
| Claude Opus 5.5, max (subagent) | first | 00:17:17 | 47.1 | 184 | in 220 + cache write 564,942 + cache read 17,950,306, out 300,579 | 3 (false positives) |
| Claude Opus 5.5, max (subagent) | revision | 01:05:19 | 26.1 | 87 | in 144 + cache write 280,582 + cache read 14,920,311, out 153,322 | 0 |

- Every attempt rendered with no console or page errors and no blocked network requests in every scenario. Each one has `results/<ws>/attempt-K/{run,capture,snapshot}`, and each workspace is tagged `attempt-1` and `attempt-2`.
- All audit flags were false positives: relative `../` paths inside the entrant's own folder, in test pages or its own CSS and JS. No entrant used web search, AI image generation or another browser.
- **Codex:** its own command policy rejected two cleanup commands (`rm -f` of its temporary probe files) in attempt 1. Its revision made one collaboration "wait" call with no receivers, which started no helper agent.
- **agy** loaded its built-in browser, web and image tools (no flag removes them). It didn't use them.
- **Opus** ran as a subagent. Its context was compacted (summarized) once during the revision. Its duration is the agent's own measurement.
- The token counts follow each runner's own accounting (cache reads, reasoning, thinking), so they can't be compared directly across runners.

## Layout

```
starter/      pristine starting folder (copied into each workspace)
entrants/     ws-1, ws-2, ws-3: the live workspaces (each its own git repo)
harness/      capture.mjs, crops.py, prep_assets.py, run scripts, pinned Chromium
results/      ws-N/attempt-K/{run/, capture/, snapshot/}: logs, renders, code snapshot
review/       side-by-side review + blind scoring sheet (light and dark)
PROGRESS.md   timestamped log of every step (UTC from `date -u`)
```
