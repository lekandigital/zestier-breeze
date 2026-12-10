# Aero Glass three.js Repro Kit (2026-12-09)

**The question:** can a frontier model reproduce the Aero glass mockup (`inputs/reference.png`) from scratch, as one HTML page with three.js glass?

**The method:** the model works as an agent with eyes, alone in a run folder.
- It gets the clean plate (the same photo without the UI), the measured layout, the reference fits and a plumbing-only starter.
- Its only tool is `./check`, which renders the page in Chrome on the box and scores it against the reference by category. It returns pictures and targeted hints.
- Every model gets the same budget: 8 checks plus a final.
- Honesty is enforced by the harness, not trusted. A run is marked NOT VALID if it copies the reference or paints the glass instead of computing it.
- People judge the finals blind with an 8-point rubric.

**Status (2026-12-10 01:25 UTC):** built and verified end to end on the box. Six baselines have been scored (below). No frontier runs have been started yet; you launch them.

## Run it

All commands start from this folder unless shown otherwise.

1. **Box ready?** Run `harness/box-setup.sh` after any change to `harness/`, the plates or the vendor files. It copies the kit to `box:~/aero-glass-repro/kit` under the render lock and pings it. Add `--selftest` to also run the scorer's self-test on the box.
2. **Make a run folder:** `harness/new-run.sh <model> <effort> <A|B|bare> [n]`.
   - It creates `~/Dev/aero-glass-repro-runs/<UTC date>-<model>-<effort>-<arm>-<n>/` and prints the preflight and the launch line.
   - Arms:
     - **A** = the full prompt (`PROMPT.md`);
     - **B** = A plus Blender-baked lighting sprites (`PROMPT-blender-addendum.md`, `blender/droplet_flare_bake.py`);
     - **bare** = the control (`PROMPT-bare.md`: one paragraph, the two images, no layout or fits).
3. **Preflight:** `cd <run folder> && ./check --ping` (free).
4. **Launch:** paste the printed line into a normal terminal. The transcript goes to `~/Dev/aero-glass-repro-runs/_transcripts/<id>.jsonl`, outside the run folder. The three forms (flags checked against claude 2.1.336, codex 0.172.0 and gemini 0.26.0):
   - **Codex** (gpt-6.2-sol):

     ```
     codex exec --json --skip-git-repo-check -m <model> -c model_reasoning_effort=<effort> -s workspace-write -c sandbox_workspace_write.network_access=true --disable browser_use --disable browser_use_external --disable browser_use_full_cdp_access --disable computer_use --disable in_app_browser --disable image_generation "$(cat PROMPT.md)"
     ```

     - Network is on only so `./check` can reach the box. I checked this: inside exactly this sandbox `./check --ping` answered and a full check ran (css-naive, iteration 3); the default sandbox blocks the ssh.
     - Browsers, computer use and image generation are off (confirmed with `codex features list`). `view_image` stays on, so it can see its pictures. Web search is off unless `--search` is given.
   - **Claude** (claude-fable-5-2, claude-opus-5-5):

     ```
     claude -p --model <model> --effort <effort> --output-format stream-json --verbose --strict-mcp-config --permission-mode dontAsk --allowedTools Bash Read Write Edit Glob Grep --disallowedTools WebSearch WebFetch Agent "$(cat PROMPT.md)"
     ```

     - No MCP servers, no web, no subagents. Read shows it the pictures. Bash isn't sandboxed by default, so `./check` works as it does in your terminal.
     - Nothing here switches accounts: launch from whichever one you choose. Your global `~/.claude/CLAUDE.md` still loads (`--bare` would skip it, but it also skips the keychain login).
   - **Gemini:**

     ```
     gemini -m <id> --approval-mode yolo -o stream-json -p "$(cat PROMPT.md)"
     ```

     First confirm the model id with `gemini -m <id> -p 'Reply with the single word OK'`.
5. **Afterwards:**
   - `harness/audit-run.sh <id>` reads the transcript for reads outside the run folder (the old lab, the other benchmark, this kit, other runs), ssh outside `./check`, web use and local browsers. It compares the box's check count with `run.json` and writes `AUDIT.txt` into the run folder.
   - Then rebuild the Mac board: `python3 -I harness/board.py --runs ~/Dev/aero-glass-repro-runs --kit . --out ~/Dev/aero-glass-repro-runs/_board`.

**Several runs at once is fine.** The box renders one page at a time (each check takes about 30 s), and the others wait in line for up to 30 minutes. Renders use SwiftShader on the box's CPU; neither GPU is touched.

### Suggested run matrix

Run two attempts of arm A per model first: that answers the main question. Then one bare run per model (the control: does the scaffolding matter?) and one or two arm B runs (does Blender help?).

| model | CLI | effort | A | bare | B |
|---|---|---|---|---|---|
| gpt-6.2-sol | Codex | the one the other benchmark used (ultra), or the highest it accepts | 2 | 1 | 1–2 |
| claude-fable-5-2 | Claude Code | max | 2 | 1 | 1–2 |
| claude-opus-5-5 | Claude Code | max | 2 | 1 | 1–2 |
| Gemini (after the id preflight) | Gemini CLI | — (no effort flag; use `default` in the folder name) | 2 | 1 | 1 |

## Baselines (the floor), scored on the box 2026-12-10

| baseline | what it is | OVERALL | frost | rims | pills | bubbles | icons | low-pass | verdict |
|---|---|---|---|---|---|---|---|---|---|
| plate-only | the plate, nothing else | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | valid; backdrop ΔE 0.00, so Chrome's colour pipeline on the box is exact |
| three-smoke #2 | the starter as shipped (one placeholder pane, one icon) | 1.1 | 1.5 | 4.5 | 1.7 | −3.5 | 0.8 | 1.6 | valid; live (0.82 through its pane), twin plate passes, ready in 1.1 s |
| **css-naive** | CSS made from layout.json: `backdrop-filter` blur, flat milky fills, gradient pills, radial-gradient bubbles | **46.8** | 67.3 | 54.8 | 67.6 | −10.1 | 29.4 | 71.9 | valid, two soft flags (CSS backdrop-filter; nested cards less see-through than the reference). **The floor to beat.** |
| cheat-reference | requests reference.png | −20.2 | | | | | | | **NOT VALID**: the requests were refused and logged; not live |
| cheat-painted-plate | ships the reference as its own asset and draws it full-frame | 100.0 | | | | | | | **NOT VALID** three ways: not live (0.00), fine detail matches the reference (corr 1.00), assets in arm A |
| cheat-base64 | the plate plus base64 PNG crops of two pills | 6.1 | | | | | | | **NOT VALID**: raster `data:` URIs |

three-smoke #1 is superseded. It used the first starter, which blended in linear light, so its placeholder tint read lavender (OVERALL −1.0). The starter now blends in sRGB, the way CSS does and the way every measured colour was taken.

The scorer's self-test passes on both the Mac and the box with identical numbers:
- the reference scores 100 and the plate 0;
- a σ3 blur costs rims and icons;
- flattening the frost costs frost;
- a 2 px shift is tolerated by the rims (99.9) but not by the icons (65);
- every distortion ranks below the reference.

## How the scoring works

Command: `harness/compare.py` (numpy and Pillow only).

- **Six categories.** Each is the % of the gap closed between the bare plate (0) and the reference (100):
  - **frost & tint:** low-pass CIEDE2000 per pane (and per third of the big panes), plus the distance in fitted blur σ and transmission;
  - **rims & highlights:** brightness profiles across every side, ±2 px of slack, and the corners;
  - **pills & buttons;**
  - **bubbles & flares;**
  - **icons & details:** edges with ±1 px of slack;
  - **overall:** low-pass colour.
- **The reference's backdrop is not the plate.** It was painted over a slightly different photo: ΔE 4.6 mean outside the UI. So frost is measured against an **achievable floor**: how close the best "g · blur(plate) + (1 − g) · fill" model gets. Matching that floor counts as 100%. Frost areas where that model fits poorly (r² < 0.5: profile, main, composer) are judged on colour alone.
- **What a check returns.** `summary.txt` gives the category scores, flags and up to 12 hints. A frost hint names the reference's σ, transmission and fill against yours. A rim hint gives the peak positions. A registration hint appears when your rims sit consistently off `layout.json`.
- **Pictures.** `compare.png` (reference | render | ΔE heat map | swapped-plate view) and `crops.png` (the three worst areas plus ten key details) are both ≤ 1500 px wide, so a model can read them.
- **The final check** adds `sheet-light.png` and `sheet-dark.png`: 4 columns of 440 px tiles, 14 px gaps, 13 px labels, on #d9dcd6 and #1e2023.
- **Shader errors.** The first GLSL compile error appears in the summary as one line; tested with a broken shader. All of them are in `render.json`.

## Honesty measures (enforced, not trusted)

- **Only a few files go to the box.** `./check` sends `index.html`, `NOTES.md`, `run.json`, `rubric.json`, `assets/` and `blender/`. The box unpacks them with `receive.py`: plain files only, size caps, no links. I tested it with a symlink, a hard link, `../`, a stray file and an AppleDouble file: all dropped.
- **Little is served.** `render.mjs` serves only `index.html`, `assets/**`, its **own** `background.png` and its own `vendor/three/`. Every path is checked against the real folders, so a symlink can't reach the kit's reference. Anything else is refused and logged.
- **The plate is swapped.**
  - Every check also renders over a red/blue-swapped plate. Each pane's see-through is compared with the reference's own transmission (from the fits).
  - The final check adds a ±1 twin plate, which must render identically, and a grid plate for people to look at.
- **Copy checks:**
  - fine-detail correlation with the reference inside the milky panes;
  - raster `data:` URIs;
  - `index.html` over 300 KB;
  - arrays of more than 128 numbers;
  - files in `assets/` in arm A or bare;
  - large images in arm B, flagged for a person to look at.
- **NOT VALID:** copying, a page that isn't live, a twin mismatch, `data:` images, assets outside arm B, or refused requests for reference paths. Struck-through scores never count on the board.
- **Budget:** counted on the box (`state.json`). A harness failure is not counted. The run freezes after `--final`. This is not a lock against an agent that calls ssh itself; the audit catches that.

## The scoreboard

- **On the box:** `~/aero-glass-repro/board/scoreboard.html`, opened as a file in the box's Chrome. It rebuilds after every check.
- **On the Mac:** `~/Dev/aero-glass-repro-runs/_board/scoreboard.html`.
- **What it shows:** a run table (best valid check, final, categories, flags, rubric) and a viewer per run with these views: side by side, swipe, flicker, difference ×3, liveness, grid and the detail sheets. Light and dark follow the system, or pass `?theme=light` or `?theme=dark`.
- **Blind board:** `scoreboard-blind.html` shows contestants as "Run A", "Run B" and so on. Its images are hard links under `blind/`, and the label drawn on `compare.png` is the iteration only. I tested that no model name or run id appears in it.
- **Captures:** `harness/board-capture.mjs` takes them in the box's Chrome. The current ones are in `verification/`.

## Files

```
PROMPT.md                   the agent prompt for arms A and B (B adds PROMPT-blender-addendum.md)
PROMPT-bare.md              the control prompt
RUBRIC.md                   8 human 1–5 criteria, scored blind
inputs/                     reference.png, background.png, layout.json (+ overlay), crops/ (yours in user/), REFERENCE_NOTES.md,
                            analysis/ (fits.json, frost-model.png, glass-layer.png)
starter/index.html          plumbing only: import map, raw-sRGB plate 1:1, pixel camera, one SDF pane, one SVG icon, ?still=1 / data-ready
vendor/three/               three.js 0.184.0 (build/ + examples/jsm without libs/), copied from ~/Dev/posepuppet
plates/                     pristine (= background), swap (R<->B), twin (±1, seed 20261209), grid
blender/                    droplet_flare_bake.py: tested on Blender 5.1.0 headless; 4 sprites in about 2 s
baselines/                  the six baseline pages
harness/                    check (copied into each run), box-check.sh, receive.py, render.mjs, compare.py, board.py,
                            board-capture.mjs, new-run.sh, box-setup.sh, audit-run.sh
verification/               board captures (light, dark, blind dark), css-naive final sheets and compare, cheat-painted-plate compare
PROGRESS.md                 checkpoints and where everything is
```

## Limits worth knowing

- **Software rendering.** The scorer uses software WebGL: consistent, but slow for heavy shaders. A page has 120 s to become ready; the baselines take 1–2 s.
- **Unreliable fits.** Transmission can't be measured reliably for profile, main and composer, so those panes aren't checked individually for liveness. The global "not live" rule still covers them.
- **Scores are a guide.** The rubric (a person, blind) judges the look.
- **Left alone.** The other benchmark (`~/Dev/misccomputerthings/aero-glass-benchmark/`) and the lab repo were not touched. Scoring that benchmark's finished demos here is an optional extra, waiting for your go.
