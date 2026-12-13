# Aero Glass Demo Implementation Plan

## Goal Description

Build a standalone browser demo reproducing the Frutiger Aero / glassmorphism Twitter UI mockup ([reference.png](file:///home/o/aero-twitter-glass-lab/public/reference.png), `1535 × 1024`) and isolated search pill ([e7-glass-pill-search-bar.png](file:///home/o/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png), `1024 × 162`) over the clean wallpaper ([aero-bg.png](file:///home/o/aero-twitter-glass-lab/public/aero-bg.png)) inside a fresh directory `~/aero-glass-box-gemini4-<YYYYMMDD-HHMM>/`, keeping all previous lab implementations out of it.

The demo uses **plain HTML, CSS, and vanilla ES-module JavaScript** with a **locally pinned copy of Three.js `0.180.0`**, **live multi-pass WebGL SDF bevel refraction**, a **CSS `backdrop-filter` fallback**, **live keyboard search + responsive layout**, and a **wallpaper switcher** between `aero-bg.png` and a high-contrast calibration checkerboard.

---

## User Review Required

> [!IMPORTANT]
> **Missing Checkerboard File on Box**: Inspecting `/home/o/aero-twitter-glass-lab/public/` showed only `aero-bg.png`, `reference.png`, and `reference-images/e7-glass-pill-search-bar.png`—there is no pre-existing checkerboard image file. Unless you have a specific checkerboard image you want copied to the box, the plan will generate a crisp `1535 × 1024` calibration checkerboard (`assets/checkerboard.png`, e.g., 24 px neutral white/slate squares with subtle grid contrast so bevel refraction and milky blur read clearly).

> [!WARNING]
> **Box Disk Space (`19 GB` free vs `20 GB` target)**: `df -h ~` currently reports `19G` free (`99%` used) on `/dev/nvme0n1p4`. We will not install heavy packages or Python environments and will keep the entire project directory under ~15 MB (local `three@0.180.0` files, PNG assets, and verification screenshots), using the already-installed global `playwright@1.61.1`, Node `22.23.1`, Python `3.10`, and `convert`.

> [!NOTE]
> **Control Chrome & Default Screenshot Purity**: To keep the default `1535 × 1024` render visually faithful to `reference.png` with zero extra chrome, the wallpaper/fallback/view controls will live inside a glass popover attached to the **existing top-right Settings gear button** (closed by default), alongside keyboard shortcuts (`/`, `B`, `G`, `P`) and URL flags (`?bg=checkerboard`, `?fallback=css`, `?view=pill`). Please confirm if you prefer an always-visible control strip instead.

---

## Open Questions

1. Do you have a specific checkerboard image to supply, or is a freshly generated crisp `1535 × 1024` neutral gray/white calibration checkerboard (`24 px` squares) ideal?
2. Is housing the wallpaper/fallback/pill-view controls behind the existing Settings gear button + keyboard shortcuts + URL query params acceptable, or would you prefer an unobtrusive floating control bar?

---

## Reference Measurements & Optical Anatomy

Pixel scans of `reference.png` (`1535 × 1024`) and `e7-glass-pill-search-bar.png` (`1024 × 162`) established the exact target geometry and optical profile:

- **Search Pill Alignment**: Cropping `reference.png` at `(x=1034, y=34, w=373, h=59)` and bicubic-upscaling to `1024 × 162` aligns directly with `e7-glass-pill-search-bar.png`. Inside `reference.png`, the pill rim spans `x ≈ 1044..1392` (`w ≈ 348 px`), `y ≈ 42..83` (`h ≈ 41 px`, `r ≈ 20.5 px`).
- **Pill Optical Profile** (from `e7-glass-pill-search-bar.png` vertical & horizontal scans):
  1. **Thin Outer Contact Shadow**: subtle darkening (`1–2 px` at `1535×1024` scale) just outside the outer rim.
  2. **Crisp Outer Specular Rim**: bright cyan-white peak (`~203, 237, 255` on top, dimmer `~149, 207, 253` on bottom, stronger on left cap `~176, 209, 250` than right cap `~122, 168, 217`).
  3. **Dark/Clear Valley + Inner Bevel Ridge**: sharp drop into clear refracted blue right inside the outer edge, followed by a softer second inner rim ridge (`~6–10 px` inward in `1024×162` space, i.e., `~2.5–3.5 px` at `1×`), forming the signature **thin double rim**.
  4. **Clear Blue Center + Directional Highlights**: very low cloud-blur and minimal white haze in the center (`RGB ≈ 9, 108, 200`), with soft asymmetric diagonal sheen (brighter top-left and bottom-right curved inner shoulders).
- **Layout Bounding Boxes (`1535 × 1024`)**:
  - **Left Nav Panel** (clearer glass): `x: 26..361, y: 26..832`, `r ≈ 22 px`; contains Twitter bird logo, glossy royal-blue active **Home** pill (`x: 53..337, y: 121..169`), 10 monochrome white icons, and bottom glossy blue **Compose/Feather** pill (`x: 54..328, y: 740..799`).
  - **Bottom-Left Account Card** (clearer glass): `x: 26..361, y: 885..987`, `r ≈ 22 px`; circular glass avatar ring + `...`.
  - **Main Outer Glass Frame** (clearer glass): `x: 382..1485, y: 25..1001`, `r ≈ 28 px`; top rim includes crisp asymmetric sun glint (`x ≈ 920, y ≈ 25`) and corner glare near `x ≈ 1465, y ≈ 36`.
  - **Header Controls** (nested inside Main Outer Frame): **Search Pill** (`x: 1044..1392, y: 42..83`) + **Settings Circle** (`x: 1410..1458, y: 40..83`).
  - **Composer Card** (milkier frosted glass): `x: 397..1093, y: 97..257`, `r ≈ 20 px`; functional text area, 6 blue line icons, frosted **Globe** dropdown pill (`x: 834..952, y: 193..234`), and glossy blue **Post** pill (`x: 968..1071, y: 193..235`).
  - **Feed Timeline Card** (milkier frosted glass): `x: 397..1093, y: 270..999`, `r ≈ 20 px`; 4 slots separated by subtle translucent horizontal hairlines (`y ≈ 408, 577, 790`), each with frosted circular avatar, `...`, and 5 blue-gray action icons (reply, repost, heart, analytics, share).
  - **Right Sidebar Panel** (milkier frosted glass): `x: 1108..1465, y: 102..832`, `r ≈ 20 px`; contains nested clearer-frosted spotlight card (`x: 1131..1443, y: 176..308`, `r ≈ 18 px`) with inner rounded-square avatar (`x: 1141..1245, y: 190..297`), 4 rows with hairlines (`y ≈ 422, 530, 635, 765`) and `...`, plus circular down-chevron glass button (`x: 1402..1438, y: 775..811`).
  - **Bottom-Right Panel** (clearer-to-light-frosted glass): `x: 1108..1465, y: 848..976`, `r ≈ 20 px`.
  - **Ambient Glass Accents**: subtle refractive water droplets on the glass overlay (disabled/hidden or subtle in checkerboard calibration mode so grid distortion stays clean, or optically refracting the background too).

---

## Proposed Architecture & Changes

```mermaid
flowchart LR
    BG["Wallpaper Texture<br/>(aero-bg.png or checkerboard.png)"] --> Pass1["Pass 1: Background +<br/>Separable Blur RT"]
    Pass1 --> Pass2["Pass 2: Layer-1 Clear Outer Panels<br/>(Nav, Account, Main Shell)"]
    Pass2 --> Pass3["Pass 3: Layer-2 Nested Panels<br/>(Search Pill, Settings, Composer, Feed, Right Col)"]
    Pass3 --> Pass4["Pass 4: Layer-3 Inner Cards & Gloss Pills<br/>(Spotlight, Avatar Frame, Gel Buttons, Flares)"]
    DOM["DOM Layout & Controls<br/>(ResizeObserver -> getBoundingClientRect)"] -. syncs panel rects .-> Pass2
    DOM -. syncs panel rects .-> Pass3
    DOM -. syncs panel rects .-> Pass4
    Pass4 --> WebGL["Full-Viewport Three.js Canvas"]
    DOM --> HTML["Sharp HTML Layer<br/>(Input, SVGs, Dividers, Settings Popover)"]
    WebGL --> Screen["Final Composite (or CSS Fallback Mode)"]
    HTML --> Screen
```

### Workspace Setup & Assets

Create fresh workspace `~/aero-glass-box-gemini4-<YYYYMMDD-HHMM>/` (keeping `~/aero-twitter-glass-lab/` untouched):

- **[NEW] `package.json` & local `vendor/three/`**: Install `three@0.180.0` locally (`npm install --no-save three@0.180.0` or copy `three.module.min.js` / `three.module.js` into `vendor/three/`) so the browser loads a locally pinned copy of Three.js `0.180.0` with zero network dependency.
- **[NEW] `assets/aero-bg.png`**: Local copy of `/home/o/aero-twitter-glass-lab/public/aero-bg.png`.
- **[NEW] `assets/checkerboard.png`**: Generated `1535 × 1024` crisp `24 px` high-contrast calibration checkerboard (light `#f1f5f9` / slate `#334155` or `#ffffff` / `#64748b` squares—crisp edges to make bevel bending unmistakably visible).
- *(Reference images stay outside the browser page and are used only by offline comparison scripts in `tools/`.)*

---

### Core Glass Shader & Three.js Renderer

#### [NEW] `src/shaders/blur.glsl.js`
- Separable 9-tap Gaussian / dual-Kawase blur shader generating multi-level blurred textures (`rtBlurLow`, `rtBlurHigh`) from the current background/layer render target so milky panels (Composer, Feed, Right Panel) exhibit smooth frosted diffusion over the sky and green grass without sampling noise.

#### [NEW] `src/shaders/glassPanel.glsl.js`
- Analytical 2D rounded-box SDF shader (`sdRoundedBox(p, halfSize, radius)`) driving each panel's optical surface:
  - **Bevel Profile & Surface Normal**: Computes exact inward distance `d` from the rounded boundary; within `bevelWidth` (`~10–18 px` depending on panel type), maps `d` to a smooth domed bevel profile `h(d)` whose radial gradient gives the 2D refraction normal `n`.
  - **Live Refraction**: Shifts texture lookup UV along `-n * refractStrength * bevelCurve(d)` (with optional subtle R/G/B chromatic micro-dispersion near the tightest bevel curve), leaving `d > bevelWidth` (the center) clear/unbent (`shift → 0`).
  - **Material Parameterization** (`uClearness`, `uFrost`, `uBlueTint`, `uRimStrength`, `uInnerRimOffset`, `uSunBias`):
    - *Clear Glass* (Search Pill, Settings Circle, Left Nav, Bottom-Left, Main Outer Frame): mixes mostly crisp unblurred background (`rtPrev`) + micro-tint (`#0a6ec8` / sky clarity), strong crisp double-rim Fresnel.
    - *Milky Content Glass* (Composer, Feed, Right Panel): mixes `rtBlurHigh` with creamy translucent white/ice-blue veil (`#e8f3fc` -> `#d8eef8` gradient) and softer inner double-rim.
  - **Thin Double Rim & Asymmetric Directional Highlights**:
    - Outer specular peak right at the boundary (`d ∈ [0.0, 1.8 px]`), modulated by directional dot product `dot(n, normalize(vec2(-0.55, -0.85)))` + top-left / bottom-right asymmetric curve matching `e7-glass-pill-search-bar.png`.
    - Valley (`d ∈ [1.8, 3.5 px]`) returning to clear refracted glass.
    - Secondary inner bevel ridge (`d ≈ 3.5..6.5 px` at `1×`), plus soft top-left / bottom-right corner caustic glow and subtle `1.5 px` exterior contact darkening.
  - **Blue Gel Pills & Specular Accents**: Dedicated uniform mode / shader variant for the glossy blue Aero **Home** pill, **Compose** pill, **Post** pill, and **Globe** pill, plus crisp analytical top-frame sun glints and refractive water-droplet spheres.

#### [NEW] `src/glassStage.js`
- Manages the `THREE.WebGLRenderer` (`alpha: false`, `antialias: true`, `dpr = window.devicePixelRatio` clamped cleanly, `1535 × 1024` at DPR 1 during automated checks), `THREE.OrthographicCamera` in CSS-pixel coordinates, and multi-pass `WebGLRenderTarget` pipeline (`Pass 1` wallpaper `cover` UV mapping -> `Pass 2` outer panels -> `Pass 3` nested panels -> `Pass 4` inner cards & droplets).
- Reads live panel bounds from the DOM via `syncFromDOM()` on load and `ResizeObserver`, keeping Three.js quads pixel-locked to HTML elements at any viewport size.

---

### HTML Structure, Sharp Controls & CSS Fallback

#### [NEW] `index.html` & `src/icons.js`
- Clean semantic markup matching the 3-column layout (`Left Nav + Account`, `Main Shell -> Header (Search Pill + Settings Gear) + Composer + 4-row Feed`, `Right Column -> Spotlight Card + 4 List Rows + Chevron + Bottom-Right Card`).
- All icons (Twitter bird, Home, 10 nav icons, Feather quill, Search magnifier, Gear, 6 composer toolbar icons, Globe + chevron, 5 feed action icons, `...` dots, down chevron) rendered as crisp inline `<svg>` paths in HTML so icons and input text remain razor-sharp above the WebGL canvas.
- **Interactive HTML Features**:
  - Search `<input type="search">` inside the search pill (`/` or `Ctrl/Cmd+K` to focus, typing filters/highlights feed rows or triggers a subtle live search indicator pill when active, `Escape` clears/blurs).
  - Editable composer `<textarea>` (empty by default to match `reference.png`, supports typing + pressing **Post** to prepend a new glass-styled tweet row).
  - Settings Gear popover (`aria-expanded`) offering **Wallpaper** (`Aero Sky` / `Checkerboard`), **Renderer** (`WebGL Three.js` / `CSS Fallback`), and **View** (`Full Mockup` / `Isolated Search Pill`).

#### [NEW] `styles.css`
- Responsive proportional layout keyed to `1535 × 1024` (`--scale` / CSS grid tracks that match exact reference coordinates at `1535 × 1024` and scale smoothly across desktop & smaller viewports).
- **CSS Fallback Mode (`.css-fallback`)**: Automatically engaged if WebGL fails to initialize, or manually forced via `?fallback=css` / Settings popover / `G` shortcut. Uses `backdrop-filter: blur(...) saturate(...) brightness(...)`, multi-stop `linear-gradient` / `radial-gradient` directional sheen, and layered `box-shadow` inset double rims + outer contact shadows on every `.glass-panel` element, plus swaps `.bg-stage` background image cleanly between `assets/aero-bg.png` and `assets/checkerboard.png`.

#### [NEW] `src/main.js`
- Bootstraps URL query params (`?view=pill`, `?bg=checkerboard`, `?fallback=css`), initializes `GlassStage` (with `try/catch` WebGL fallback), binds `ResizeObserver`, keyboard shortcuts (`/`, `Cmd/Ctrl+K`, `B`, `G`, `P`, `Escape`), search filtering, composer posting, and Settings popover controls.

---

## Execution Workflow & Verification Plan

We will follow a strict **Pill-First Iterative Loop**, then **Full Mockup Iterative Loop**, using a local headless HTTP server + Playwright Chromium (`1535 × 1024`, DPR `1`) and Python/PIL side-by-side comparison scripts (storing comparison strips & scripts in a `tools/` subfolder or `/tmp` without touching the browser page).

### Stage 1: Search Pill Calibration Loop (40% Priority)
1. Implement the isolated search pill scene (`?view=pill` or centered pill over the exact wallpaper crop from `(1034, 34, 373, 59)` scaled to `1024 × 162`, AND also cropped directly from the `1535 × 1024` full frame and resized to `1024 × 162`).
2. Capture `pill-render.png` via Playwright (`google-chrome-stable` or Playwright Chromium at `1535 × 1024`, DPR `1`), crop `(1034, 34, 373, 59)` -> enlarge to `1024 × 162`, and generate a side-by-side + amplified diff image against `e7-glass-pill-search-bar.png`.
3. Inspect visually with `read_file` and refine shader bevel profile, outer/inner double rim widths/brightness, directional highlight falloff, center blue clarity, and magnifier SVG proportions until no visible discrepancy remains.
4. Capture and verify the isolated pill over `checkerboard.png` and in `?fallback=css` mode to confirm sharp magnifier + visible rim refraction on the grid lines.

### Stage 2: Full `1535 × 1024` Mockup Iterative Loop (25% Layout + 20% Refraction + 15% Controls/Fallback)
1. Apply the calibrated glass system across all panels (`clearer` nav/outer shell, `milkier` composer/feed/right column, glossy blue gel buttons, subtle droplets & top-rim sun flares).
2. Screenshot the full `1535 × 1024` page via Playwright, generate side-by-side & heatmap diffs against `reference.png`, inspect via `read_file`, and iterate panel bounds, radii, frost levels, inner-rim balance, dividers, and icon spacing until visually matching `reference.png`.
3. Verify all required states via automated Playwright checks + screenshot inspection:
   - Default `1535 × 1024` DPR 1 (`aero-bg.png`, WebGL) -> side-by-side vs `reference.png` + cropped `1024 × 162` pill vs `e7-glass-pill-search-bar.png`.
   - `?bg=checkerboard` (`1535 × 1024` DPR 1) -> verify clear grid bending along every rounded bevel while center & icons remain sharp.
   - `?fallback=css` (`1535 × 1024` DPR 1, both `aero-bg.png` and `checkerboard.png`) -> verify clean CSS `backdrop-filter` + double-rim fallback.
   - Interactive checks in Playwright: `/` focuses search input, typing filters/highlights feed items, composer posting adds an item, `B`/`G` shortcuts & Settings gear popover toggle wallpaper/fallback cleanly, and resizing to `1280 × 800` & `1920 × 1080` keeps WebGL glass aligned with HTML controls with zero console errors.

*(Note: After Stage 2 passes, we will verify `git`/file cleanliness—ensuring `~/aero-twitter-glass-lab/` is untouched and `df -h ~` footprint is minimal—and create a concise `walkthrough.md` summarizing the box path and verification results.)*
