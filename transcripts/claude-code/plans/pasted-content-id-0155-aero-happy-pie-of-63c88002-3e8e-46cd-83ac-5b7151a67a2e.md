# Aero glass demo: plan

## Context

You pasted the "Aero glass demo" brief: a standalone browser demo of the Aero glass mockup, built with plain HTML, CSS and vanilla JS. Three.js 0.180 provides live refraction. The pill comes first: clear blue center, thin double rim, asymmetric highlights, and wallpaper visibly bending near the bevel. The same glass system then covers the full 1535 × 1024 layout, with clearer glass for navigation and milkier glass for content. The demo needs a CSS fallback and a checkerboard swap. Work goes in a screenshot loop that ends only when a careful side-by-side comparison shows no visible difference.

The 2026-12-09 model benchmark is finished, and its `starter/` folder is exactly the kit this brief describes. This is a new build by this session, in a new folder. It is **not** a benchmark entrant: this run saw the harness, measured the reference during planning, and had a design review. It isn't added to the blind review, and I won't mention any letter↔model facts.

## Step 0: disk space (it ran out during planning)

- **What happened.** Bash failed with ENOSPC at about 21:35 EST, when 123 MB was free and swap was at 12.3 GB. A later check showed 12 GB free, with swap at 12.8 GB. Free space swings with swap.
- **The threshold.** Before anything else, run `df -h /System/Volumes/Data` and `sysctl vm.swapusage`.
  - Under 10 GB free: I stop and show you the usual privsize pick-list. Nothing is deleted unless you pick it, and a restart may be enough.
- **Keeping the loop small.**
  - Shots use fixed output names, so each one overwrites the last.
  - Each iteration keeps only small JPEG comparison sheets plus a line in `history.csv`.
  - Full PNGs are kept only for milestones.

## Assumptions (correct any)

**Setup**
1. **Folder.** The demo lives in `~/Dev/aero-glass-demo-2026-12-09/`, as its own git repo. I commit at each milestone and keep `PROGRESS.md` current with the status and the exact next command, so a cut-off can resume. Nothing in the benchmark folder or the lab repo changes.
2. **Kit.** It is copied from the benchmark's `starter/`, whose files are sha256-identical to the lab's `reference.png`, pill reference and `aero-bg.png`:
   - `reference/`: targets only, never shown in the page.
   - `assets/wallpaper.png`.
   - `assets/checkerboard.png`: the "supplied checkerboard", 16 px cells of #ececec and #3c3c3c.
   - `vendor/three-0.180.0/`.
   - `tools/shoot.mjs` with its playwright-core. It drives the pinned Chromium 159 in the harness folder, read-only.
3. **Independence.** I never open any earlier implementation or the blind key:
   - the benchmark's `entrants/`, `results/`, `review/` and `gemini-web/`;
   - the lab's `src/`, `showcase/`, `raw-reference-lab`, `vendor/reference-glass`, `scripts/`, `tests/`, `_reference_vault` and `.raw-reference-runners`.
4. **Harness compatibility.** The demo uses the benchmark's switches, so its harness can capture this build: `?bg=checker`, `?glass=css`, `data-bench="search-pill"` and `window.benchReady`.

**Matching the reference**

5. **Decorations.** "Exactly like the reference" includes its decorations, all drawn with code: glass bubbles, the sun flare and its glare, the corner star glint, the arc at the right edge, and sparkles in the grass. No reference pixels, and no maps derived from them, ship in the page. Each material has only scalar parameters, tuned or fitted against the targets.
6. **Wallpaper plate.** In bare areas the supplied wallpaper differs from the reference's background by 5–8 levels (MAE). That is the plate's own difference, so I won't chase it.

**Behavior**

7. **Resizing.** The layout reflows; it isn't uniformly scaled. It is pixel-exact, on whole pixels, at 1535 × 1024.
8. **Search.** The mockup has nothing to filter, so Enter opens a glass results popover. Esc closes it.
9. **Settings.** The gear opens a small settings popover with links that reload with query parameters: background, glass (WebGL or CSS) and theme.
10. **Dark variant.** This follows your light-and-dark rule. It comes from swapping the material table and the CSS variables, through `?theme=dark` or the settings links. The default stays light, so the default view matches the reference. It is done last.

**Scope and process**

11. **Blender study.** It is optional and comes last. It lives in a separate `blender-study/` folder that the page never loads, and it is reduced to one quick Cycles render: a beveled capsule over the checkerboard, to confirm which way the bevel bends and how far.
12. **Offline and local only.** No network access, installs, web search or AI image generation. You open the demo through `serve.command`, a local static server, plus `open`, because module scripts and WebGL textures don't load from `file://`; the CSS fallback still does. No Artifacts.
13. **Helper agents.** At most one, at the end: a fresh-eyes reviewer that gets only the references and the latest sheets.

## What the probes established (reference at 1×)

- **Pill box.** The DOM box is (1046, 42, 348, 42); glow and shadow sit outside it. The top and bottom rims are single rows: y42 at L200 and y83 at L210. The cap rims span two columns, x1046/47 and x1393/94, so the shader gets an optional sub-pixel inset.
- **Rim profile.** From the outside in:
  - a dark ring outside the edge, about −10;
  - the outer line, about 1.1 px;
  - a gap about 2 px in;
  - a weak inner line, a soft peak about 4.5 px in, σ ≈ 1.5, only +5 to +10 at the top and left (stronger on the right cap);
  - a glow band just inside the bottom edge (y81/82/83 = 153/142/210).
  The left cap is the brightest and the right cap the dimmest.
- **One flare explains the "asymmetric" light.** A flare at about (940, 30) runs across everything inside the frame (it is clipped to the frame's top edge):
  - the lift is about 161 at the flare and falls to about 5 by 340 px away;
  - along y=63 it measures 68 just outside the pill and 68 just inside, then 43 at x1100 and 0 near x1290;
  - the brightness of the pill's top rim follows the same falloff.
  So the pill isn't clearer than the frame. One global flare field F(p), clipped to the frame, feeds every material.
- **Children sample the raw background**, not their parent's composite. The right column's inner card is (163, 216, 243) against the column's (192, 221, 245).
- **Milky panels.** Composer ≈ (226, 242, 254) and feed rows ≈ (219, 237, 250), both nearly opaque. The right column is ≈ 0.35 × wallpaper + (154, 159, 191), and the bottom cards show the grass through. Blur radius barely matters on this wallpaper.

## Design

### Files

```
index.html            full mockup; the search form's input is the FIRST focusable element
pill.html             pill milestone: wallpaper + frame + pill + gear only
css/aero.css          whole-pixel layout at 1535×1024, fluid between; CSS glass fallback; popovers; dark theme
js/boot.js            inline-able classic script: query → <html> classes before first paint
js/main.js            WebGL check → dynamic import of three → renderer; benchReady; popovers
js/glass-renderer.js  Three.js pipeline + shader
js/materials.js       material presets (scalars) + flare field; mirrored into CSS variables
js/icons.js           inline SVG icons drawn by code
js/search.js          keyboard search + results popover
tools/shoot.mjs       copied unchanged
tools/compare.py      LANCZOS pill enlargement (crops.py's fixed box), sheets, weighted region metrics, history.csv
tools/measure.py      rim/edge/icon-box finder on the reference (geometry)
tools/profiles.py     rim cross-sections and metrics (peak position/height, FWHM, energy, first-difference L2)
tools/fit_pill.py     numpy mirror of the pill shader terms; ridge least squares for the amplitudes; grid search for B, A and decay constants
tools/fit_panels.py   per-panel least squares: ref ≈ (a0+a1u+a2v)·wallpaper + (b0+b1u+b2v)
tools/loop.sh         one iteration: shots (fixed names) → compare → sheet paths
NOTES.md  README.md  PROGRESS.md  serve.command   loop/iter-NN/*.jpg   checks/final/
```

### Renderer (Three.js r180, verified against the vendored build)

**Starting up and falling back**
- The page creates the WebGL2 context itself, with `alpha:false, antialias:false, depth:false, stencil:false`. If that returns null, it stays on CSS without logging anything; r180's own context creation would log a console error.
- `three` is loaded by dynamic `import()` only after that check passes, and never for `?glass=css`.
- Init: `new WebGLRenderer({canvas, context})`, then `renderer.debug.onShaderError` falls back to CSS, then `renderer.compile()`.
- `.webgl-glass` is added in the same animation frame as the first good frame. On `webglcontextlost`, that class is removed and the canvas hidden.

**Color**
- `ColorManagement.enabled = false`. Uniforms are Vector3/4, and `outputColorSpace` is left alone.
- Textures use NoColorSpace, `generateMipmaps=false` and linear filters.
- Blur targets are HalfFloat with no depth buffer.
- First test: a background-only render must equal `wallpaper.png` exactly.

**Drawing**
- Quads use ShaderMaterial (GLSL ES 3.00 already), with `transparent` and `premultipliedAlpha`, `DoubleSide`, `frustumCulled=false`, depth off, and `sortObjects=false`.
- One premultiplied blend state covers normal layers, additive glows and shadows.

**Passes**
- Blur levels of the background go into render targets once per change.
- One pass to the screen then draws, in order:
  - the background, cover-fit, with the same fit for the checkerboard so wider screens have no seam;
  - one quad per `data-glass` element, in DOM order, each covering its rect plus a margin and sampling the raw background and blur levels;
  - the flare, glints and lighting-only bubbles.
- It never samples the target it is drawing into, and the shipped page never calls `readPixels`.

**Sync with the page**
- Rects are read in GL device pixels with y pointing up, rounding each edge separately.
- The canvas size comes from ResizeObserver's device-pixel box.
- Every trigger recomputes every rect and renders synchronously inside the ResizeObserver callback: resize, scroll, layout, a fonts-ready event.
- There is no animation loop, no `Math.random` and no transition on geometry.

### Shared glass material

- **Shape.** A capsule, rounded-rect or circle SDF with an analytic normal. The sign helper avoids `sign()`, which returns 0 on the center rows. Coverage is `clamp(s+.5,0,1)`, and lines use area-coverage `band(s,a,b)`.
- **Bevel and refraction.** The bevel is circular, with Snell's law: `t = clamp(1−s/B, 0, .995)`, `φ = asin t − asin(t/1.5)`, `D = A·φ/φ_max`. The sample offset is `o = −n·D`: inward, like a convex lens. RGB dispersion is k ≈ 0.03.
  - The pill starts at B≈10, A≈6. Strength is raised (B=12, A=8 or more) until a 16 px checker edge that crosses a cap visibly curves in the enlarged crop, while the wallpaper result still matches.
- **Body.** A background transform (gain, bias, saturation, blur level) plus a low-order haze field. Milky panels keep at least 0.15 transmission of the blurred background, so the checkerboard reads as frosted glass rather than white cards.
- **Rims.** Composited as `mix(col, rimCol, clamp(I·band,0,1))`, with the outer line, dark ring, inner line and bottom glow profiled above. Brightness follows `I = c0 + Σk≤2 (a_k cos kθ + b_k sin kθ) + kF·F(p) + up to 2 blobs in element space`. The same numbers map onto CSS rgba borders and inset shadows for the fallback.
- **Flare field F(p).** Measured falloff from about (940, 30), clipped to the frame, plus rays. It is used by every material inside the frame. Glints are additive.
- **Presets (scalars only).**
  - `pill`, `orb` (gear and chevron), `nav` (sidebar, clear), `frame`;
  - `milky` (composer, feed, right column), `card-clear` (right inner card), `card-grass` (bottom cards);
  - `button-blue` (glossy Home and compose), `chip` (globe and post);
  - `bubble`: sphere normals, a crescent rim and a spot highlight.
- **Panel shadows.** Added only where the gap profiles show darkening; the planning numbers disagree, so I measure first.

### HTML, keyboard and fallback

- **HTML.** The HTML is the source of truth: `data-glass` elements, inline SVG icons, and aria-labels (the reference has no visible text). The icons and the field always sit above the canvas.
- **Keyboard.**
  - The input inside `data-bench="search-pill"` is the first focusable element. No button comes before it, and there's no skip link, `tabindex>0` or `autofocus`.
  - `/` also focuses it. Keyboard shortcuts are ignored while a field has focus.
  - Chromium's native search ✕ and the search decoration are hidden. There is no placeholder, only an aria-label.
  - Enter calls `preventDefault`. The URL is unchanged, focus stays in the field, and the popover is painted within the harness's 700 ms wait.
  - The focus ring is a CSS rim glow on the pill element and never shows in the default shot.
- **Popovers.** The results and settings popovers are CSS glass (`backdrop-filter`) in both modes, because anything on the canvas sits under all the HTML.
- **CSS fallback.** It is the default state and works without JS or from `file://`. It uses `backdrop-filter` blur and saturation, and gradients built from the same preset numbers. A border plus layered inset shadows make the double rim. Pseudo-elements add the highlights, with CSS bubbles and glints. WebGL upgrades the page by making the CSS surfaces transparent.
- **Head and page details.**
  - `<link rel=icon href="data:,">` avoids a favicon 404 console error.
  - `overflow:hidden`, so the page never overflows at any tested size.
  - Hover styles must not change the default look; headless Chromium reports hover.
  - `prefers-reduced-transparency` makes the panels more opaque.
  - On the checkerboard, the white search icon gets a faint dark edge so it stays visible on light squares.
- **benchReady** is set in both modes: after textures, the first frame and one more animation frame, or after `img.decode()` in CSS mode.

## Execution order

Each checkpoint is a git commit plus a `PROGRESS.md` update.

0. **Set up.**
   - Run the disk check.
   - Create the folder, copy the kit, `git init`, and add a stub page.
   - Confirm `shoot.mjs` runs.
1. **Build the tooling.**
   - Write `measure.py`, `compare.py`, `profiles.py` and `loop.sh`.
   - Baseline: a background-only render must equal the wallpaper.
2. **Build the pill first (`pill.html`).**
   - Get the geometry exact.
   - Add the magnifier icon, the renderer, the pill material, the flare field and the frame around the pill.
   - Once every feature is in, run `fit_pill.py`, limited to about an hour. The gear is held out of the fit and used as a check.
   - Loop until the pill comparison shows no visible difference.
   - Check it on the checkerboard (lines bend, icon stays sharp) and in CSS mode.
3. **Build the full layout in `index.html`.**
   - Set the measured geometry and draw every icon.
   - Add the panel materials, starting from `fit_panels.py`, then adjust by eye in this order: frame, sidebar, milky panels, buttons/chips/orbs, then cards.
   - Add the decorations.
4. **Make the functions work.**
   - Checker lines bend at every rim.
   - The CSS fallback looks like the WebGL version minus refraction.
   - The no-WebGL path falls back with zero console messages.
   - Keyboard search and the popovers work.
   - The resize round trip returns the identical frame, and a fresh load at 1280 × 800 looks right.
5. **Converge.** Loop over the whole frame until the stop rule holds.
6. **Finish.**
   - Add the dark variant and write `NOTES.md` and the README.
   - Run the final harness capture.
   - Do the optional Blender render.
   - Open the demo for you and write a memory note.

## The loop and when to stop

**Each iteration**
- `tools/loop.sh` takes the shots (full frame, checkerboard and CSS, each with a pill crop) and runs `compare.py`. Then I look at:
  - `sheet-pill`: the reference pill, my crop enlarged with LANCZOS from the same fixed box, and the difference ×4;
  - `sheet-regions`: about 14 reference/render pairs zoomed 2–3×;
  - `sheet-full` and the difference heatmap.
- Metrics are computed at 1× against `reference-full.png`. `reference-pill.png` is only for viewing, since it's an enlargement of that same reference.
- I fix the biggest visible difference, ranked by region and weighted by the brief's priorities (pill 40%, layout and materials 25%, refraction 20%, function 15%), not by raw error. That keeps grass misregistration from always coming first. I commit if the result is better.
- `history.csv` tracks each region's MAE and the pill profile metrics.

**Stop only when all of these hold:**
- (a) the pill side by side at 1024 × 162 shows no visible difference in rim positions, widths, per-side brightness, bottom glow, center color or icon;
- (b) no region pair and nothing in the full frame shows a visible difference;
- (c) region errors sit at the wallpaper plate's noise floor;
- (d) the fresh-eyes reviewer finds no visible difference;
- (e) every check under Verification passes.

## Verification

**During the loop**

All shots run at 1535 × 1024, DPR 1, in the pinned Chromium 159, with zero console messages, failed requests or blocked requests:
- `node tools/shoot.mjs --out shots/full.png --pill`
- `node tools/shoot.mjs --query bg=checker --out shots/checker.png --pill`
- `node tools/shoot.mjs --query glass=css --out shots/css.png --pill`
- `node tools/shoot.mjs --no-webgl --out shots/nowebgl.png`

**Final capture**

Run the harness in place, writing into the demo folder:
- `node ~/Dev/aero-glass-benchmark-2026-12-09/harness/capture.mjs ~/Dev/aero-glass-demo-2026-12-09 ~/Dev/aero-glass-demo-2026-12-09/checks/final`
- `python3 -I ~/Dev/aero-glass-benchmark-2026-12-09/harness/crops.py ~/Dev/aero-glass-demo-2026-12-09/checks/final`

Pass means:
- The search field is reached in 1 Tab, and typed "aero glass" plus the Enter popover are visible with the URL unchanged.
- The resize round trip changes 0.00% of pixels, and a fresh load at 1280 × 800 looks right.
- The CSS and no-WebGL frames look like the WebGL frame minus refraction.
- Checker lines bend at every rim while the icons stay sharp.
- Exactly one WebGL context in the WebGL runs, none in the CSS runs.

**Hand-off.** Open the demo in your browser through `serve.command`, and show you the final sheets with their paths.
