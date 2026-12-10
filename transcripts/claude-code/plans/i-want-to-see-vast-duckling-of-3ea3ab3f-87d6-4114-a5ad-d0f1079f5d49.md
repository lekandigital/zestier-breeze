# Plan: can a frontier model reproduce the Aero glass mockup?
A kit for frontier models: three.js glass, one HTML page, an optional Blender arm, every render on the box's Chrome.

## Context
- **The target.** `~/Dev/aero-twitter-glass-lab/public/reference.png` is a 1535×1024 AI-made Frutiger-Aero Twitter mockup. It shows frosted panes, thin bright rims, glossy blue pills, water bubbles and sun flares over a sky-and-grass photo, and has no text.
- **What the lab learned (June–Sept).**
  - Models only ever tuned one CSS panel (Experiment Five, left nav). They were compared by eye in `showcase/`, with no metric and no saved prompt.
  - The best was Composer 2 Max's Save 76 (per `~/Downloads/bodyarcade-glass-from-claude-chats.md`). It used rims lit by the wallpaper, uneven per-corner highlights, corner caps, and matte plus gloss frost.
  - Every attempt was weakest on the glossy pills.
  - Whole-image pixel statistics barely moved because the wallpaper dominates. Fill and tint matter more than blur.
- **What you asked.** The best way to see whether a current frontier model can reproduce the whole image from scratch: plain HTML, three.js for the glass and transparency, Blender somehow. Renders run on the box's Chrome.
- **Running beside this.** A Codex session in VS Code built `misccomputerthings/aero-glass-benchmark/` at 18:46 today. It is running claude, gemini, codex and `gpt-6.2-sol` (ultra) on a brief that builds the pill first, allows several files, keeps a CSS fallback, captures on the Mac and has no Blender.
  - **I won't touch that folder or its processes.**
  - This kit is the complement: it scores the whole image, uses three.js first, makes one page, has a Blender arm, and scores automatically on the box.

## Recommended method (the answer)
1. **Supply the clean plate.** `aero-bg.png` is the same photo with the UI removed. The page loads it from `./background.png` at runtime, so the test is only about the glass.
2. **Run the model as an agent with eyes.** Its one tool is `./check`:
   1. send the page to the box;
   2. render it in the box's Chrome at 1535×1024;
   3. score it against the reference by category;
   4. return the images and **targeted hints**, e.g. "feed pane, top third: reference = blur σ≈24, transmission ≈0.3, fill #e9f3fc; yours: σ 6, 0.7, #d8e9f8".

   The budget is equal for every model (8 checks, counted on the box, plus about 2 h). Run 2 attempts per model, since results vary.
3. **three.js for every glass body, SVG for the icons.** The prompt lays out the recipe, with the lab's lessons and the pitfalls written in:
   - an orthographic scene in pixel units;
   - the plate drawn 1:1, as an sRGB texture with no tone mapping;
   - a mip or dual-Kawase blur pyramid;
   - for each pane, a rounded-rectangle shape (an SDF, a signed distance field) with:
     - fill and tint first;
     - bevel-only refraction with a slight dispersion of colour;
     - a thin double rim;
     - uneven per-corner highlights;
     - a rim lit by the plate colour under it;
   - nested panes that sample the composited layer below;
   - glossy pills, refractive bubbles, and additive flares and sparkles.

   It includes a known-good `starter/` holding the plumbing only. The prompt also warns that r184 `MeshPhysicalMaterial` transmission ignores other transparent panes.
4. **Blender as a second-wave arm (B), scoped to where it can help.** Arm B may use a tested headless recipe to bake **lighting sprites** that are composited live:
   - droplet caustics and highlights;
   - flare streaks from the Glare node;
   - sparkles.

   It may not ship a pre-rendered picture of the UI. Arm A against arm B answers whether Blender helps.
5. **Honesty is enforced by the harness:**
   - The box serves its **own clean plate and vendor copies**, no matter what the page ships.
   - Only `index.html`, `NOTES.md`, `assets/` and `blender/` are synced. `references/` and `inputs/` are never served.
   - Extra captures:
     - over a **red/blue-swapped plate**: every pane must respond;
     - over a **±1-step twin of the plate**: the render must match the normal one, which catches pages that detect the swap;
     - over a **grid**: for viewing the refraction only.
   - Copying is flagged in four ways:
     - raster `data:` URIs;
     - `index.html` over 300 KB;
     - large numeric arrays;
     - fine-detail correlation above 0.8 with the reference outside the icon and rim masks.

## What I'll build
**The kit, frozen once built:** `~/Downloads/Context Dumps/<today>/Aero Glass three.js Repro Kit (<today>)/`
```
README.md   run matrix, launch lines per CLI, preflight, how to score; PROGRESS.md (checkpoint plus next command)
PROMPT.md   main agent prompt · PROMPT-bare.md (control: one paragraph + 2 images) · PROMPT-blender-addendum.md (arm B)
RUBRIC.md   8 human 1–5 scores, filled in blind
inputs/     reference.png · background.png · crops/ (your 5 + new detail crops) · layout.json · layout-overlay.png
            REFERENCE_NOTES.md (elements, lab corner-light values, icon set) · analysis/fits.json + glass-layer.png
starter/    three.js plumbing: import map, plate 1:1, ortho camera, one flat-tinted SDF pane, an SVG icon, ?still=1, data-ready
vendor/three/   0.184.0: three.module/core(.min).js + examples/jsm without libs/ (~7 MB, copied from ~/Dev/posepuppet; no download)
blender/    droplet_flare_bake.py (tested headless recipe for arm B)
harness/    render.mjs · compare.py · board.py · check · new-run.sh · audit-run.sh · box-setup.sh
baselines/  plate-only · css-naive (the floor) · three-smoke (= starter) · cheat-{reference,painted-plate,base64}
```
`analysis/fits.json` and `glass-layer.png` come from the scorer's own measurements of the reference: frost per pane and per vertical third, rim profiles and pill colour stops. `glass-layer.png` is the reference with the fitted frost removed, which leaves the rims, highlights, icons and sparkles.

**Where runs live:**
- **Mac:** `~/Dev/aero-glass-repro-runs/<date>-<model>-<effort>-<arm>-<n>/`. This is outside every repo.
- **Box:** `~/aero-glass-repro/` holds the harness, the pristine served copies, synced runs (pruned to the last 5 checks each) and `scoreboard.html`. You open the scoreboard in the box's Chrome as a `file://` page; a copy is mirrored to the Mac.

## Harness details
**render.mjs** (box)
- Box Node v22.23.1 runs playwright-core 1.60.0, copied from box `~/Dev/posepuppet/node_modules`. It drives `google-chrome-stable` 149 headless with a fresh temporary profile and one context per capture.
- Chrome flags: `--use-angle=swiftshader --enable-unsafe-swiftshader --force-color-profile=srgb --disable-gpu-watchdog`. That is software WebGL, because GPU screenshots on the box come back black.
- Viewport 1535×1024 at DPR 1, reduced motion, service workers blocked, no-store.
- Requests are allowed only from the capture's own origin; everything else is refused and logged.
- Each capture:
  1. waits for `html[data-ready="1"]` (120 s timeout);
  2. records the time it took to get ready;
  3. hooks `webglcontextlost`;
  4. takes two screenshots and requires them to match.
- A `flock` lets only one render run at a time.
- It never kills any Chrome but its own. The box's X-bot Chrome keeps running.

**compare.py** (box Python 3.10, PIL, numpy; no extra packages)
- **Six automated categories,** each a "% of the gap closed against plate-only" (0 = no better than the bare plate, 100 = the reference):
  1. frost and tint: low-pass CIEDE2000 plus the frost-fit (σ, g, fill) distance per pane and per third;
  2. rims and highlights: the profile across each side, allowing a ±2 px shift;
  3. glossy pills;
  4. bubbles and flares (masks);
  5. icons: edges with ±1 px tolerance;
  6. overall low-pass ΔE across the UI.
- **Diagnostics:**
  - registration offset;
  - plate sanity against the **clean plate**, because the reference's gutters drift from the plate by ΔE 4–13;
  - liveness gain per pane from the red/blue swap;
  - the twin match;
  - the copy flags.
- **Outputs:** `metrics.json`, plus `compare.png` and `crops.png`, both at most 1500 px wide (readable to model vision).
- **Light and dark detail sheets** in the r4 layout, at the final check only.
- **Self-test:** checks that the ranking is right on synthetic versions of the reference: blurred, noised, flat-filled, and the plate.

**check** (Mac, inside a run folder)
- `--ping` is the preflight for each CLI's sandbox.
- A normal check:
  1. syncs the allowed files;
  2. renders the normal and swap captures;
  3. scores them;
  4. brings `score/iter-N/` back;
  5. prints the categories, the 3 worst items with their crop paths, and checks used out of 8 (the box's count).
- `--final` adds the twin and grid captures and the r4 sheets, and freezes the run.
- `run.json` records the CLI version, model, effort, UTC times from `date -u`, tokens if the CLI reports them, and the checks used.

**board.py**
- `scoreboard.html` has a run table and a per-run viewer with these modes: side-by-side, swipe, flicker, difference, and the grid.
- It has light and dark modes and a `--blind` mode that shows run aliases until the RUBRIC scores are in.

**audit-run.sh** greps the run's CLI transcript for paths outside its folder: the lab, `aero-glass-benchmark`, `glass-projects-lab`, other runs, and the box beyond `./check`.

**Page contract in PROMPT.md**
- One `index.html` with CSS and JS inline.
- WebGLRenderer only, with three.js loaded through an import map to `./vendor/three/`. No `three/webgpu`.
- The plate comes from `./background.png`. Arm B may also load `./assets/*` it made itself.
- No network, no build step, no other frameworks.
- The model may measure `reference.png` with any tool, but the page may never contain reference pixels.
- `?still=1` stops the animation loop. `data-ready` is set after textures decode and the final draw.
- `NOTES.md` covers the approach and the gaps.
- The prompt tells the model about the swap captures.
- Rules: render only through `./check`, read only its own folder, and don't search the web for this image.

## Steps (commit after each; PROGRESS.md updated each time)
1. **Prepare.**
   - Run `git status` in Context Dumps; if it's dirty, make a "Snapshot before…" commit.
   - Create the kit folder and PROGRESS.md.
2. **Inputs.** Copy from the lab (read-only).
   - Measure `layout.json` with row and column rim scans, plus checking by eye on the overlay.
   - Seed values, already confirmed by my scan:
     - sidebar x 27–362, y 27–832;
     - main frame 383–1484 × 25–1001;
     - composer 397–1093 × 96–257;
     - feed 397–1093 × 271–1001;
     - right column 1109–1465 × 102–832;
     - right bottom card y 847–977;
     - profile card y 872–988;
     - pills: search y 42–83, Home 122–169, Compose 741–798;
     - right top card y 178–308.
   - Measure bubbles, flares, avatars, dividers and icon centres the same way.
   - Make the detail crops and write REFERENCE_NOTES.md.
3. **Vendor and starter.** Copy three.js 0.184.0. Write `starter/`, which is also the three-smoke baseline.
4. **Harness and box setup.**
   - Run `box-setup.sh`: make `~/aero-glass-repro`, copy playwright-core, check Chrome, Python and the free port.
   - Run `compare.py --analyze-reference` to produce `fits.json` and `glass-layer.png`.
   - Run the compare.py self-test.
5. **Prompts.**
   - Write PROMPT.md, the bare control, the Blender addendum, the RUBRIC and the README.
   - Launch lines use the forms that work today: Codex `exec --json -m gpt-6.2-sol -c model_reasoning_effort=…` with network on for `./check`; `claude -p --output-format stream-json`; Gemini only after its model-id preflight.
   - Test the Blender recipe headless with Mac Blender 5.1.0.
6. **Baselines and validation on the box.** Run all baselines through `./check` from fresh run folders. Build the board, capture it in light and dark in the box's Chrome, and view the captures.
7. **Wrap up.** Add a README row in Context Dumps, then send you the report: the sheets and board captures shown with full paths, the baseline scores (the floor to beat), and the exact commands to start runs.

## Assumptions (correct any)
- **You launch the frontier runs yourself.** claude2 is by hand only, and the Codex session already runs models. I only produce the baselines.
- **Two optional extras, only if you say so:**
  - (a) one clean Opus 5.5 subagent attempt that sees only the kit;
  - (b) scoring the other benchmark's finished demos from read-only copies, with its plate path mapped, once its runs end.
- **Full-prompt arms get `layout.json`, the reference fits and `starter/`,** so they spend their budget on glass. The bare control gets only the images.
- **"Just HTML"** means one inline page with no build step. three.js and the plate sit beside it; inlining them isn't sensible.
- **Rendering uses SwiftShader on the CPU.** Neither box GPU is used: the RTX stays untouched, and the AMD card stays the desktop's.
- **Nothing is downloaded, pushed or deployed.** No services or ssh keys are added on the box. `./check`'s 8-check budget is a box-side count plus a prompt rule plus the transcript audit, not a hard lock.
- **Light and dark** apply to the board and sheets. The reproduction is judged on light only.
- **`aero-twitter-glass-lab` and `aero-glass-benchmark/` stay read-only.**

## Verification
- **plate-only:** the capture matches the clean plate with ΔE < 0.5, proving the box Chrome colour pipeline. It scores 0 %.
- **Self-test:** the reference scores about 100 %. A blurred copy loses mostly on rims and icons; a flat-filled copy loses mostly on frost.
- **The three cheats:**
  - a request for the reference is refused and logged;
  - a painted plate is ignored, because the clean plate is served, so it scores low;
  - base64 crops are flagged.
- **three-smoke:** renders within the timeout (time recorded). Its panes respond to the red/blue swap, the twin matches, and the context is never lost.
- **css-naive:** gets a mid score, recorded as the floor in the README.
- **`./check` end to end from a fresh Mac run folder:** ping, sync of only the allowed files, a queued render, results back, readable hints, and the box counter going up.
- **The board** opened in the box's Chrome: light and dark captures viewed, blind mode hides the names. The r4 sheets are shown in my report.
