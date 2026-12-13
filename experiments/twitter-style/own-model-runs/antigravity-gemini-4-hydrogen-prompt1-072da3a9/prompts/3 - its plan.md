# Implementation Plan: Real-Time Refractive Aero Glass Twitter/X Page

## Goal Description

Build a **single-file, zero-server (`file://`-safe)** interactive web application (`dist/index.html`) that achieves pixel-accurate visual parity with the untouched Frutiger Aero glass Twitter/X mockup (`reference.png`, `1535x1024`) and beveled search pill target (`e7-glass-pill-search-bar.png`, `1024x162`), while operating as a complete real-time browser application with live WebGL2 Snell refraction, multi-level frosted blur, Blender-baked neutral droplet/glint optical maps, responsive viewport scaling, and dynamic image/canvas/video background switching.

## User Review Required

> [!IMPORTANT]
> **Planning Approval Gate**: Per `/plan` instructions, no project directory, Blender renders, npm installs, or source files will be created until you review and approve this plan.
>
> **Strict Isolation & Resource Guarantees**:
> - **Sandbox Compliance**: Only the three allowed read-only files in `/home/o/aero-twitter-glass-lab/` (`public/reference.png`, `public/reference-images/e7-glass-pill-search-bar.png`, `public/aero-bg.png`) are referenced. No earlier local folders (`~/aero-glass-*`, `~/zestier-breeze*`, `~/music-player-*`, `~/spotify-glass-*`, `~/aero-tools`) or online repos will be accessed.
> - **Reference Purity**: `reference.png` and `e7-glass-pill-search-bar.png` serve strictly as visual targets and never appear as textures, crops, or color samples inside the shipped application. `aero-bg.png` is used solely as the default background wallpaper; no sky, clouds, or grass RGB will ever be baked into glass panels, droplets, bevels, or glints.
> - **Disk & Cache Safety**: Current free space on `/home/o` is **19 GB**. Installing only `three`, `vite`, `vite-plugin-singlefile`, and `playwright` (`PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`, reusing the read-only preinstalled Chromium at `/home/o/.cache/ms-playwright/chromium-1228/chrome-linux64/chrome` or `/usr/bin/google-chrome-stable`) keeps free space comfortably above the **8 GB minimum**.
> - **GPU Discipline**: Blender Cycles OPTIX rendering will wrap every GPU invocation inside `gpu-claim` ... `gpu-release`.

## Measured Reference Geometry & Visual Findings

Read-only analysis of `/home/o/aero-twitter-glass-lab/public/reference.png` (`1535x1024`) and `e7-glass-pill-search-bar.png` (`1024x162`) confirmed exact stage coordinates for sub-pixel alignment between the Three.js WebGL2 optics and DOM controls:

| Component | Measured Bounds (`1535x1024` Stage) | Key Sub-Elements & Optical Character |
| :--- | :--- | :--- |
| **Left Sidebar** | `x=27..359, y=26..832` | Clear beveled lens glass; 12 white icons at `cx≈87.5` (`cy=75.5` bird, then 11 nav slots `145.5..701.5` at `~56px` spacing); active Home 3D blue Aero pill `x=55..336, y=122..169`; Compose 3D blue pill `x=55..329, y=740..798` (quill `x=143..168, y=757..780`). |
| **Bottom-Left Card** | `x=29..360, y=886..987` | Clear frosted glass over grass; circular glass avatar left; white `...` button right (`x≈302..330, y≈932..940`). |
| **Main Outer Right Shell** | `x=382..1485, y=24..1001` | Translucent cyan-tinted glass frame with bright top-edge rim and starburst lens flares (`x≈48, 353, 449, 934, 1468`). |
| **Top Bar** | `y=41..83` | Search pill `x=1045..1394` (dual-ring bevel matching `e7-glass-pill-search-bar.png`, white magnifier `x=1050..1089`); Settings gear circle `x=1413..1457` (icon `x=1420..1450`). |
| **Composer Card** | `x=396..1094, y=95..257` | Milky inner textarea box `y=102..186`; 6 dark-slate icons at `y=205..224` (`cx ≈ 518.5, 569.0, 619.0, 669.0, 718.5, 767.0`); white-frost Audience pill `x≈837..966, y≈193..235`; glossy periwinkle Post pill `x≈985..1067, y≈193..235`. |
| **Feed Container** | `x=396..1094, y=271..996` | Thick milky porcelain Aero frost; dividers at `y=408, 577, 789` creating 3 full slots + 1 partial 4th slot (`...` at `y=818..820`); `~60px` circular avatars, right `...` (`x=1045..1061`), and 5 action icons (`cx ≈ 505, 634, 764, 898, 1041`). |
| **Tall Right Card** | `x=1109..1466, y=101..824` | Outer clear bevel frame (`y=102..111`) around frosted inner body; inset cyan-blue glass card `x=1131..1441, y=176..308` with rounded-square thumbnail left & diagonal specular sheen; dividers `y=422, 530, 635`; 4 `...` buttons (`x=1415..1431, y≈348, 449, 556, 660`); circular down-arrow button (`y≈760..804`). |
| **Bottom-Right Card** | `x=1109..1466, y=848..977` | Clear beveled glass card over grass/sky gradient. |
| **Droplets & Dew** | Sidebar + margins | Organic flattened droplets at `(309.5, 256.5)`, `(287, 625)`, `(1503, 377)`, `(1490.5, 442)`, and bottom-left grass/card dew beads. |

Notice also from the `e7-glass-pill-search-bar.png` vertical intensity cross-section: the pill has a **dual-ring optical bevel** (sharp outer rim crest at `y=22` / `y=134`, thin dark inner channel at `y=26` / `y=130`, secondary softer convex cushion at `y=30..34` / `y=124..128`, and smooth curved-lens refraction across the center).

---

## Proposed Architecture

```mermaid
flowchart LR
    BG["Live Background Source\n(aero-bg.png / File / Video / Canvas /\nwindow.setAeroBackground)"] --> Tex["Three.js WebGL2\nCover-Aspect Texture"]
    Tex --> Blur["5-Level Dual-Kawase\nBlur Pyramid (1/2 .. 1/32)"]
    Blender["Blender 5.1.2 OPTIX\nNeutral Optical Maps\n(Droplet Normals, Thickness,\nGlints, Starburst Flares)"] --> Meshes
    DOM["Aligned Semantic HTML + SVG\nStage (1535x1024 Scaled,\ngetBoundingClientRect Sync)"] --> Meshes["Three.js Glass Meshes\n(ANGLE-Metal-Safe Compact GLSL)"]
    Blur --> Meshes
    Tex --> Meshes
    DOM --> A11y["Full UI Interactivity\n(Search, Composer, Feed,\nRight Rail, Gear Menu, DnD)"]
```

---

## Proposed Changes

All project work will live inside a newly created isolated directory:
`~/aero-glass-box-<model>-<YYYYMMDD-HHMM>/`

### 1. Workspace Bootstrap & Packaging (`package.json`, `vite.config.js`)

#### [NEW] `package.json` & `vite.config.js`
- Initialize npm project inside the working directory with `three`, `vite`, `vite-plugin-singlefile`, and `playwright` (`PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`).
- Configure `vite-plugin-singlefile` with `assetsInlineLimit: Infinity` (or explicit asset base64 imports) so `npm run build` outputs a single zero-server, `file://`-safe `dist/index.html` containing all JS, CSS, Three.js, GLSL shaders, inline SVGs, Blender PNG maps, and `aero-bg.png` as `data:` URIs.

---

### 2. Blender 5.1.2 Neutral Optical Maps (`blender/`)

#### [NEW] `blender/generate_optical_maps.py`
- Executed headless (`gpu-claim`, `blender -b -P blender/generate_optical_maps.py -- --cycles-device OPTIX`, `gpu-release`).
- Produces strictly **background-agnostic** (zero sky/grass/cloud RGB) 16-bit/8-bit PNG optical maps imported into the shader pipeline:
  1. **`src/assets/droplet_atlas_normal.png` & `droplet_atlas_mask.png` & `droplet_atlas_glint.png`**:
     - Models 4 distinct sessile water droplet silhouettes (symmetric dew sphere-cap, elongated gravity-settled meniscus drop, slightly tilted side-edge bead, and small micro-droplet cluster) with subtle meniscus edge curvature in Blender.
     - Renders orthographic tangent-space normal maps (`RGB = N * 0.5 + 0.5`), normalized thickness/alpha masks, and monochrome white-on-black upper-left specular + lower internal caustic glint maps.
  2. **`src/assets/flare_starburst.png`**:
     - Neutral monochrome white-on-black optical starburst & soft radial halo bloom map for top-edge lens flares and subtle edge sparkles.
  3. **`blender/pill_bevel_validation.png`** (build-time look-dev reference only, **not** bundled into `dist/index.html`):
     - A 3D Cycles glass pill (`IOR = 1.48`) with a dual-step rounded bevel rendered over a neutral blue gradient to cross-check our analytical GLSL SDF dual-bevel normal and caustic profile against `e7-glass-pill-search-bar.png`.

---

### 3. Three.js WebGL2 Glass & Refraction Engine (`src/gl/`)

#### [NEW] `src/gl/shaders/` (ANGLE-Metal-Safe Modular GLSL)
To prevent silent shader garbling on Apple Silicon Chrome (ANGLE Metal), **every shader file stays under ~70 lines**, every helper function under **~25–30 lines**, repeated blur/glint work uses small bounded `for` loops, and each panel layer renders as its own parameterized mesh rather than a monolithic SDF loop:
- `fullscreen.vert`: Shared UV + screen-pixel vertex shader for post/blur passes.
- `panel.vert`: Transforms unit quad `[0,1]` to exact DOM-synced NDC screen coordinates while passing pixel dimensions `(uSize)` and UV.
- `kawaseDown.frag` & `kawaseUp.frag`: Clean 5-level dual-Kawase down/up pyramid passes (`1/2`, `1/4`, `1/8`, `1/16`, `1/32`) generating smooth progressive frost textures every time the background updates.
- `glassPanel.frag`: Analytical rounded-rect SDF + physical bevel normal + Snell refraction (`refract` sampling blurred pyramid + crisp layer), dual-ring bevel support (for search pill & circular buttons), Fresnel rim highlight, diagonal specular sheen, milky acrylic veil mixing, and interactive `uHover` / `uPress` / `uFocus` micro-response.
- `aeroPill.frag`: Rich 3D glossy Aero blue gel capsule shader (upper glossy white glass shelf, vibrant cobalt/sky-blue internal gradient, lower bounce rim, soft translucent shadow) for the active sidebar indicator, compose quill pill, and composer post button.
- `droplet.frag` & `flare.frag`: Samples the Blender-baked droplet normal/thickness/glint atlas to refract the live background texture dynamically via Snell's law, and renders additive neutral optical starburst flares.

#### [NEW] `src/gl/BackgroundManager.js`
- Manages `HTMLImageElement` (`aero-bg.png` default), `HTMLCanvasElement`, `HTMLVideoElement`, `File`/`Blob`, and URL sources.
- Implements `window.setAeroBackground(source)` cleanly, attaching `requestAnimationFrame` per-frame texture uploads whenever a `<video>` or animated `<canvas>` is active, and computing exact viewport `cover` UV transforms.

#### [NEW] `src/gl/GlassEngine.js`
- Sets up WebGL2 renderer (`antialias: true`, `dpr = Math.min(window.devicePixelRatio, 2)`), dual-Kawase FBO pyramid (`HalfFloatType` fallback to `UnsignedByteType`), and sorted back-to-front Three.js glass meshes synchronized every frame/resize/scroll/tab-switch with `[data-glass-id]` DOM element rects (`getBoundingClientRect()`).
- Smoothly interpolates the active sidebar highlight pill `y` coordinate when switching tabs, and reflects hover/press/focus states in shader uniforms (`120–180ms` ease-out).

---

### 4. Aligned Interactive HTML / SVG UI Layer (`src/ui/`, `src/styles/`, `src/main.js`)

#### [NEW] `src/ui/icons.js`
- Precision hand-tuned inline SVGs matching exact stroke weights, corner geometry, and pixel positions from `reference.png`:
  - Classic Twitter bird, 11 sidebar navigation icons (`Home`, `Search`, `Notifications`, `Messages`, `Grok` slashed-circle, `Bookmarks`, `Lists`, `Communities`, `X` double-line logo, `Profile`, `More ...`), Compose quill, Search magnifier, Settings gear.
  - Composer 6 toolbar icons (`Media`, `GIF`, `Poll`, `Emoji`, `Schedule`, `Location`), Globe + Chevron.
  - Feed 5 action icons (`Reply`, `Repost`, `Like`, `Analytics`, `Share`) + `...` button, Right-column `...` & circular down-arrow `v`.

#### [NEW] `src/ui/StageLayout.js` & `src/ui/Interactions.js`
- Centered `1535x1024` stage container scaled smoothly (`min(vw / 1535, vh / 1024)`, clamped gracefully with adaptive stage padding on extreme viewports so every control remains accessible and unclipped).
- **Untouched Initial State Guarantees**:
  - Zero initial text, zero `placeholder` text, `caret-color: transparent` until focused, `:focus-visible` outlines only, zero `autofocus`, zero fake handles/tweets/trends.
  - Full semantic `<button>`, `<input>`, `<textarea>` controls with `aria-label`, `aria-expanded`, `aria-pressed`, `aria-current`, and `aria-haspopup`.
- **Complete Interactive Behavior** (all popovers/modals styled in translucent Aero glass):
  - **Search pill**: Click reveals visible caret & adaptive-contrast text; `Enter` filters/highlights matching feed posts & opens dismissible glass results popover; `Escape` clears query, closes popover, blurs back to clean pill.
  - **Sidebar & Compose pill**: Clicking any of 11 nav slots smoothly glides the Three.js 3D blue pill and updates `aria-current="page"`; clicking **Compose** opens a glass Compose modal (with working textarea, 6 tools, audience dropdown, Post, Escape/Close); clicking bottom-left **`...`** or profile card opens an account options popover.
  - **Inline Composer & Feed**: Typing reveals caret & text; all 6 toolbar icons (**Media** local picker, **GIF** tag picker, **Poll** inline option inputs, **Emoji** glass grid, **Schedule** date/time popover, **Location** selector) plus **Audience** dropdown work cleanly; clicking **Post** prepends a full interactive post to the feed (with scroll support inside the feed card once posts exceed 3 slots; empty submit pulses & focuses textarea). Feed **Like** & **Repost** toggle glowing active states; **Reply** opens inline glass reply box & appends replies; **Analytics**, **Share**, and **`...`** open/close interactive glass popovers.
  - **Right Column**: 4 **`...`** buttons toggle glass option menus; **Inset card** toggles a glass featured-spotlight drawer; **Down arrow (`v`)** rotates chevron and expands/cycles items.
  - **Settings Gear & Backgrounds**: Clicking gear opens/closes an Aero glass switcher with **Aero Meadow** (`aero-bg.png`), **Pure White**, **Pure Black**, **Colorful Spectrum** (canvas), **Live Video** (embedded offline looping WebM/procedural canvas video), and **Upload Image / Video...** (`<input type="file">`), plus full-page drag-and-drop and `window.setAeroBackground(source)`.

---

## Verification Plan

Iterative two-half loop (**Looks + Works**) repeated until zero visible discrepancy and 100% pass rate:

### 1. Looks — Pixel & Crop Verification (`scripts/verify_looks.py` + Chromium render)
- Launch built `dist/index.html` directly via `file://` in headless Chromium (`1535x1024`, DPR 1 and DPR 2) over `aero-bg.png`.
- Compute full-frame MAE/RMSE/SSIM against `reference.png`, generate side-by-side full comparisons, amplified difference heatmaps, and **3x–4x enlarged side-by-side crops** of:
  1. Search pill (vs both `reference.png` and `e7-glass-pill-search-bar.png`) + gear button
  2. Left sidebar + 12 icons + blue 3D pills
  3. Composer + 6 toolbar icons + Audience & Post pills
  4. Feed posts + dividers + avatars + 5 action icons
  5. Tall right card + cyan inset card + thumbnail + 4 `...` + down arrow
  6. Bottom-left/bottom-right cards over grass + droplets + top-edge starburst flares
- Inspect every comparison image directly via `read_file`, resolve the largest remaining difference, rebuild, and re-measure.

### 2. Works — Automated Playwright & Matrix Suite (`scripts/verify_works.mjs`)
- Run via `node scripts/verify_works.mjs` against `file:///.../dist/index.html` using `/home/o/.cache/ms-playwright/chromium-1228/chrome-linux64/chrome` (or `/usr/bin/google-chrome-stable`) with WebGL enabled:
  1. **Zero errors & clean initial state**: assert zero console/page/WebGL errors, zero initial visible text/placeholders/carets/focus rings.
  2. **All UI controls via real clicks & keystrokes**: Search (type, `Enter`, `Escape`), Sidebar nav (pill transition across tabs), Compose modal, Bottom-left `...`, Inline composer + all 6 toolbar buttons + Audience + Post creation, Feed Like/Repost/Reply/Analytics/Share/`...`, Right `...`/inset card/down arrow, Gear menu presets, Drag-and-drop `DataTransfer`, `Tab` focus-visible & `aria-label` coverage.
  3. **API & Live Media**: Test `window.setAeroBackground(source)` directly with `HTMLImageElement`, `HTMLCanvasElement`, and a playing `HTMLVideoElement`; capture two frames `~400ms` apart during video playback and verify non-zero live refractive pixel changes inside the glass panels.
  4. **Viewport, DPI & Background Matrix** (capturing and visually inspecting screenshots of every case via `read_file`):
     - Sizes: `1535x1024`, `1920x1080`, `1024x768`, `800x1000`
     - Scale: `deviceScaleFactor: 2` (`1535x1024`)
     - Backgrounds: `Pure White`, `Pure Black`, `Colorful Spectrum`, `Live Video` (confirming zero grass/sky leaks from `aero-bg.png`).
  5. **Final audit**: confirm all GLSL functions/files obey ANGLE Metal length/loop rules, disk free space `>= 8 GB`, and zero forbidden paths accessed.
