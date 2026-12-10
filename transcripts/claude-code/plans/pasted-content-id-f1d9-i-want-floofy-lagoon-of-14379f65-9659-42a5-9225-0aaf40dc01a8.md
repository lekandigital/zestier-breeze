# Reproduce the Aero glass mockup: one HTML page with Three.js glass

## Context

You asked whether I can reproduce `aero-twitter-glass-lab/public/reference.png`, a 1535×1024 Aero-style Twitter mockup, plus its enlarged search pill (`reference-images/e7-glass-pill-search-bar.png`), and what the best way is. You suggested Three.js for the glass, plain HTML, and maybe Blender. After that, the brief is to keep looping (screenshot, compare side by side, fix the biggest difference) until no visible difference is left.

This is the "Prompt 1 concise, own model" run: I answer and build it myself in this session. It isn't a run of the repro kit (`Context Dumps/2026-12-09/Aero Glass three.js Repro Kit`) and it isn't part of the benchmark.

What I found:
- `public/aero-bg.png` is the same 1535×1024 wallpaper the mockup sits on. Where no UI covers it, the reference differs from it by RMSE ≈10–18. So the glass can be computed from the real wallpaper, but the reference's own background has a small floor of differences (grain, slightly different photo, added bubbles and flares).
- The mockup has no text, only icons. That makes exact matching realistic.
- Installed: Blender 5.1.0 (`/Applications/Blender.app`), the benchmark's pinned headless Chromium 159 with playwright-core, Three.js 0.180.0 vendored in the benchmark starter, Python with PIL and numpy.

## My recommendation (the "best way")

**One Three.js canvas composites all the glass from the wallpaper texture with a custom shader, and plain HTML sits on top for every icon and control.** I calibrate the shader numerically against the reference. The loop runs in one pinned headless Chromium at 1535×1024 and DPR 1.

- **Why a shader, not 3D glass meshes:** the reference is a painted 2D mockup, not a physical render. Three.js `MeshPhysicalMaterial` transmission is hard to steer pixel by pixel. A rounded-rectangle SDF shader gives direct control over each panel: frost, tint gradient, bevel refraction, double rim and highlights.
- **Why not CSS alone:** `backdrop-filter` can't bend the wallpaper at the bevel or light the rims from the backdrop. I'll still use CSS as the fallback.
- **Blender:** it isn't on the main path. The page has to be live HTML, and a Blender render placed in the page would be a picture of glass, not glass. I'll use it for one optional job: a separate Cycles lighting study of a beveled capsule over a checkerboard. I'll run that only if I can't tell from the reference which way, or how far, the rim should bend the backdrop. It stays out of the page.

## Assumptions (correct any of these)

1. **Independent attempt.** I won't read earlier implementations: the lab's `src/` and `showcase/`, benchmark entrants and results, `gemini-web/`, the repro kit's `inputs/` fits, layout and starter, the runs folder, or the Downloads glass zips. Inputs: the two reference images (as targets only), `aero-bg.png`, Three.js 0.180.0 (copied from the benchmark starter's verified vendor folder) and the benchmark's `tools/shoot.mjs` plus its pinned Chromium (read-only use).
2. **New folder:** `~/Dev/aero-glass-own-model-2026-12-09/`, with its own git repo. I write nothing in the lab repo, the benchmark, the kit or `aero-glass-repro-runs/`.
3. **Honest glass.** The page never loads or embeds either reference image. No pixel data or `data:` images come from them, and no numeric array is longer than 128 numbers. Only measured numbers go into the page: positions, radii, colours, blur amounts and fitted tint gradients. That also keeps the page within the repro kit's validity rules if you later want it scored there. I won't run `./check` or use the box.
4. **Floor.** The reference was painted over a slightly different copy of the wallpaper. I'll fit a global colour grade and recreate the bubbles, flares and sparkles procedurally. Any difference left that only copying the reference could remove (for example, grain or small cloud details in the photo) gets listed as the floor, not hidden.
5. **Extras.** Each is small, and comes after the match loop unless it helps the loop:
   - `?bg=grid` swaps in a generated checkerboard, to prove the refraction is live;
   - `?glass=css` (and an automatic no-WebGL fallback) for the CSS version;
   - `?theme=dark` for a dark twin, per the light-and-dark rule.

   The default view is the reference look.
6. **No helper agents.** The loop is serial, so I do it myself. No claude.ai Artifacts: the page is a local file, served by a local static server (ES modules and WebGL textures need http) and opened in your Chrome at the end.

## Build

**Files.** In `~/Dev/aero-glass-own-model-2026-12-09/`:
- `index.html`: all CSS and JS inline, under 300 KB.
- `background.png`: a copy of `aero-bg.png`.
- `vendor/three/build/three.module.js` and `three.core.js` (0.180.0).
- `tools/`:
  - `shoot.mjs`, copied with its `node_modules`;
  - `measure.py`, `fit.py` and `compare.py`, which I write; numpy and PIL only, run with `python3 -I`.
- `targets/`: the two reference images for the comparison tools. They are never loaded by the page.
- `iterations/NN/`, `PROGRESS.md`, `NOTES.md`, `serve.command`.

**Step 1: measure.**
- `measure.py` works on the difference image (reference − wallpaper), which isolates the UI layer.
- It finds every panel's rim lines from brightness profiles. The output is exact x/y/w/h, corner radius, and the outer and inner rim offsets.
- Connected components give icon, avatar, divider, bubble and sparkle boxes. Everything goes into `layout.json`, which I write and inline into the page as constants.
- Inventory to cover:
  - left nav: the bird, the glossy blue Home pill, 11 white line icons, the blue notification bead and the glossy Tweet button with its feather;
  - account card: avatar and "•••";
  - main clear shell:
    - top bar: search pill and round gear button;
    - milky compose card: 6 blue toolbar icons, the white audience pill with globe and chevron, and the light-blue post pill;
    - milky feed card: 4 rows, each with a frosted avatar disc, "•••", 5 action icons and a divider; the frost fades to grass at the bottom;
  - right milky column: a trend card with a thumbnail square, 4 "•••" rows with dividers, and a round chevron button;
  - bottom-right clear card;
  - about 10 water droplets, the lens flares at the top-centre and top-right (including the big arc) and the sparkles.

**Step 2: fit the frost.**
- `fit.py` models each panel's interior as `g(y)·blur_σ(wallpaper) + (1−g(y))·fill(y)`.
- It grid-searches σ, then fits g and fill by least squares, as top, middle and bottom values per panel. It also fits the global background grade on the uncovered margins.
- The output is a few numbers per panel.

**Step 3: renderer in `index.html`.**
- Three.js `WebGLRenderer` with an orthographic pixel camera, all in raw sRGB values: `NoColorSpace` textures, `LinearSRGBColorSpace` output, no tone mapping. Tints then blend the way CSS and the measurements do.
- The background is static, so passes re-render only on load, resize or a background swap:
  1. wallpaper, plus the grade, droplets (sphere refraction of the wallpaper with a specular spot and a rim) and flares (additive star sprites);
  2. a separable Gaussian blur pyramid;
  3. glass panels drawn level by level: outer panels first, then cards, then pills and discs. Each level samples the previous level's composite (blurred again when needed), so nested cards frost what's under them.
- Glass shader, per panel:
  - rounded-rect SDF with analytic anti-aliasing;
  - a bevel profile that pushes the sample along the edge normal (strong at the rim, zero in the centre);
  - σ-mixed blur and the fitted g(y) and fill(y);
  - outer and inner rim lines, brightened by edge angle (light from the top and top-left) and by the backdrop's luminance;
  - corner glints, specular bands for the glossy pills, a faint outer glow and a shadow.
- HTML layer, on a 1535×1024 stage scaled to fit the window:
  - absolutely positioned elements with `data-glass` attributes; JS reads their rects to place the shader quads, so the layout drives the glass;
  - inline SVG icons;
  - a real `<input>` in the search pill (`data-bench="search-pill"` on the pill, reachable by Tab early, Enter handled).
- `window.benchReady = true` after the first full frame.

## The compare loop (runs until no visible difference is left)

Each iteration:
1. Shoot the page: `node tools/shoot.mjs --out iterations/NN/shot.png --pill`.
2. Compare: `python3 -I tools/compare.py iterations/NN`. It writes:
   - `compare.png`: reference | mine | ×3 difference heat map, ≤1500 px wide;
   - `crops.png`: reference and mine side by side at 3–4× for the 8 worst 64-px tiles, plus fixed key details (Home pill, Tweet button, one toolbar, one action row, gear, trend card, a droplet and a flare);
   - `pill.png`: e7 reference over my pill crop at 1024×162, plus the difference;
   - `metrics.txt`: ΔE per region, ranked, next to the floor measured on the bare margins.
3. Look at all three pictures. Pick the biggest visible difference: the eye decides, and the ranking is a cross-check.
4. Fix it and log one line in `PROGRESS.md` (the difference, the change, the metric before and after).
5. `git commit`, so a cut-off loses at most one iteration. `PROGRESS.md` always names the next step.

**Stop only when all of these hold:**
- every crop and the pill crop show no difference I can name (position, size, radius, colour, frost, blur, rim, glint, icon shape or weight);
- every region's ΔE is at the background floor;
- a final whole-frame check at 100% shows nothing either.

There's no iteration cap. Anything I can't remove without copying the reference is written down as the floor.

## Verification at the end

- Final shots: default, `?bg=grid` (grid lines bend at the rims while the icons stay sharp), `?glass=css`, Chromium with WebGL off, `?theme=dark`, and a 1280×800 resize. Each gets a side-by-side sheet against the reference (light and dark sheets), saved in `iterations/final/` and shown to you.
- Zero console or page errors and zero blocked requests (`shoot.mjs` reports both).
- Serve the folder on 127.0.0.1 and open it in your Chrome for a look. `NOTES.md` covers the approach, the parameters, the remaining floor and how to run it.
