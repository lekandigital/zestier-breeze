# Aero Glass Browser Demo — Implementation Plan

## Goal Description

Build a standalone browser demo of the Aero glass mockup in a fresh folder using plain HTML, CSS, and vanilla JavaScript with Three.js `0.180.0` for live glass refraction, a CSS `backdrop-filter` fallback, a toggleable 24 px checkerboard background, interactive keyboard search and settings controls, and responsive behavior down to `800 × 900` and `390 × 844`.

Development will proceed in two disciplined visual phases, verifying against the supplied references at `1535 × 1024` (DPR 1) in headless Chromium:
1. **Phase 1 — Search Pill First:** Isolate and tune the search pill's optical shader (clear deep-blue center, thin double rim, opposing diagonal highlights, soft bottom inner glow, and visible rim-concentrated refraction over the checkerboard) until its enlarged `1024 × 162` crop matches [e7-glass-pill-search-bar.png](file:///Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png).
2. **Phase 2 — Full 1535 × 1024 Glass System:** Apply the unified Three.js shader material across every panel in [reference.png](file:///Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png) with tiered frosting (clearer navigation, vivid glossy Aero blue active pills, milkier frosted content panels, and crisp HTML/SVG overlays), then iterate in a screenshot-compare loop until side-by-side comparisons show high fidelity across wallpaper, checkerboard, and forced CSS fallback modes.

## User Review Required

> [!IMPORTANT]
> **Fresh Folder Path & Clean Starter Isolation**
> The plan creates a fresh standalone directory at `/Users/lekan/Dev/misccomputerthings/aero-glass-demo/` containing only:
> - `assets/aero-bg.png` (copied from `/Users/lekan/Dev/aero-twitter-glass-lab/public/aero-bg.png`)
> - `assets/checkerboard.png` (24 px neutral gray tile PNG matching `1535 × 1024`)
> - `references/reference.png` and `references/e7-glass-pill-search-bar.png` (copied from the supplied paths)
> - `vendor/three/{LICENSE,three.core.js,three.module.js}` (locally pinned Three.js `0.180.0`)
>
> All previous lab implementations (`aero-twitter-glass-lab` code/SVGs and prior benchmark outputs) will be kept completely out of this folder. All HTML, CSS, JS, GLSL shaders, and SVG icons will be authored cleanly from scratch.

> [!NOTE]
> **Clean Rest State vs. Interactive Search Feedback**
> At rest on initial load, `reference.png` and `e7-glass-pill-search-bar.png` show an uncluttered wireframe (no visible placeholder text inside the search pill, no visible text inside the composer/feed, and no open menus). To keep the rest-state screenshot faithful while supporting full keyboard search (`Tab` → type `"messages"` / `"bookmarks"` / `"aero"` → `Enter`), search results and the settings menu will appear in compact Aero glass popovers only upon interaction/submission (and disappear cleanly when cleared or closed).

## Open Questions

1. **Fresh folder path:** Is `/Users/lekan/Dev/misccomputerthings/aero-glass-demo/` your preferred path for the fresh folder?
2. **Optional Blender lighting study:** You noted Blender fits as an optional separate lighting study (beveled capsule over a checkerboard). Should we keep the scope strictly to the browser demo unless extra optical verification is needed, or would you also like a separate `/Users/lekan/Dev/misccomputerthings/aero-glass-blender-study/` script/render?

---

## Reference Geometry & Optical Findings

From direct pixel inspection of [reference.png](file:///Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png) (`1535 × 1024`), [e7-glass-pill-search-bar.png](file:///Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png) (`1024 × 162`), and [aero-bg.png](file:///Users/lekan/Dev/aero-twitter-glass-lab/public/aero-bg.png) (`1535 × 1024`), the layout and material system break down as follows:

| Region / Panel | Bounding Box (`1535 × 1024`) | Glass Tier | Key Visual Traits |
| --- | --- | --- | --- |
| **Left Nav Rail** | `x: 33..361, y: 33..832` | Clearer nav glass | Thin double rim, clear sky/grass pass-through with mild blur (`std` ~half of bg), subtle top-left corner specular glint |
| **Nav Active Pill (Home)** | `x: 38..338, y: 121..170` | Glossy blue Aero pill | Saturated cobalt-to-cyan vertical glass gradient, bright inner bottom reflection, crisp double rim |
| **Nav Post Pill (Feather)** | `x: 38..329, y: 740..800` | Glossy blue Aero pill | Vivid cyan/cerulean pill over grass, strong edge refraction & top sheen |
| **Bottom-Left Profile Card** | `x: 31..355, y: 886..988` | Clear tinted glass | Subtle light-green/ice veil (~25% lift) over blurred grass, avatar ring + `...` |
| **Main Outer Frame** | `x: 383..1484, y: 25..1001` | Clear container frame | Thin bright double rim, top-edge directional sun flare (`x ≈ 910, y ≈ 24`) & top-right corner highlight |
| **Search Pill** | `x: 1046..1394, y: 42..83` | Clear blue pill | Clear deep-blue center, thin double rim (bright top-left & bottom-right opposing peaks, darker trough between rims, milky bottom-right inner rim), crisp white magnifier |
| **Settings Gear Button** | `x: 1412..1457, y: 41..84` | Clear circular button | 44 × 43 px circle matching search pill double rim and crisp white outline gear |
| **Composer Card** | `x: 398..1093, y: 98..257` | Milkier content glass | ~82–86% frosted white-ice veil (`rgb ≈ 227, 239, 250`), 6 blue outline icons, globe audience pill, soft blue glossy submit pill |
| **Feed Container (4 rows)** | `x: 397..1093, y: 271..1000` | Milkier content glass | ~78–82% frosted white-ice veil fading softly over bottom grass (`rgb ≈ 198, 228, 218`), 3 avatar circles, dividers, `...` + 5 action icons per row |
| **Right Sidebar Panel** | `x: 1109..1465, y: 102..832` | Medium-milky glass | ~65–72% cool frosted veil, nested promo card (`1131..1442, 178..308`) with inner square box (`1140..1245, 189..297`), 4 divided rows, circular down-chevron button |
| **Right Footer Card** | `x: 1109..1465, y: 847..977` | Clear tinted glass | ~25–30% frosted veil over grass matching profile card |

---

## Proposed Changes

### 1. Fresh Workspace Setup

#### [NEW] `aero-glass-demo/` (directory structure)
Initialize `/Users/lekan/Dev/misccomputerthings/aero-glass-demo/` with clean pinned assets only:
- `assets/aero-bg.png` — clean supplied wallpaper (`1535 × 1024`)
- `assets/checkerboard.png` — `1535 × 1024` 24 px neutral gray checkerboard (`#d5d5d5` / `#3e3e3e`)
- `references/reference.png` & `references/e7-glass-pill-search-bar.png` — visual targets only
- `vendor/three/{LICENSE,three.core.js,three.module.js}` — pinned Three.js `0.180.0`
- `index.html`, `styles.css`, `src/main.js`, `src/glass-renderer.js`, `src/glass-shaders.js`, `src/icons.js`, `src/layout-ui.js`

---

### 2. Single-Canvas Three.js Refraction Architecture (`src/glass-renderer.js` & `src/glass-shaders.js`)

```mermaid
flowchart LR
    BG["Background Texture<br/>(aero-bg.png / checkerboard.png)"] --> Blur["Separable Multi-Radius Blur Pass<br/>(uBlurSoft + uBlurFrost RenderTargets)"]
    DOM["Live HTML Panel Bounds<br/>(getBoundingClientRect per panel)"] --> Uniforms["Panel Rect + Corner Radius + Material Tier Uniforms"]
    BG --> Composite["Single Full-Viewport Glass Shader<br/>(Back-to-Front Layered SDF Evaluation)"]
    Blur --> Composite
    Uniforms --> Composite
    Composite --> Canvas["WebGL2 Canvas (z-index: 1)"]
    HTML["Crisp HTML Controls & SVG Icons (z-index: 2)"] --> User["Browser Viewport"]
    Canvas --> User
```

#### [NEW] `src/glass-shaders.js`
Write clean GLSL shaders for Three.js `0.180.0`:
- **Separable Gaussian Blur Pass (`BLUR_VERTEX_SHADER`, `BLUR_FRAGMENT_SHADER`):** Produces two pre-filtered RenderTargets (`uBlurMid` ~10 px radius for clearer navigation/cards; `uBlurHeavy` ~26 px radius for milkier composer/feed panels) whenever the texture or viewport changes, keeping per-frame GPU cost negligible.
- **Unified Aero Glass Pass (`GLASS_FRAGMENT_SHADER`):**
  - Evaluates rounded-rectangle signed distance `sdRoundBox(p, halfSize, radius)` and analytical outward normal `n` for each panel in back-to-front order (so nested panels like the Search Pill inside Main Frame, Active Pill inside Left Nav, and Nested Card inside Right Panel composite naturally over the outer frame glass).
  - **Edge-Concentrated Refraction:** Computes bevel factor `t = clamp(-d / bevelWidth, 0.0, 1.0)` inside each panel. Sample offset peaks near `t ∈ [0, 0.7]` along `-n` and decays smoothly (`pow(1.0 - t, 2.2)`) to `0.0` in the center so the Search Pill center remains clear while checkerboard lines visibly bend along the rim and end caps. Subtle RGB chromatic channel offset near the steep outer bevel adds glass dispersion without blurring the center.
  - **Double Rim & Asymmetric Highlights:**
    - Sharp **outer rim** (`exp(-pow((d + 0.7) / 0.85, 2.0))`)
    - Narrow **dark internal trough** between rims (`exp(-pow((d + 2.3) / 0.9, 2.0))`)
    - Secondary **inner caustic rim** (`exp(-pow((d + 4.1) / 1.25, 2.0))`)
    - **Directional lighting anisotropy:** Primary key from top-left (`normalize(-0.62, -0.78)`) plus opposing bottom-right bounce reflection, plus per-panel corner/diagonal specular sheen (matching the exact top-left bright rim, top-right subtle glare, and bottom-right soft inner glow of `e7-glass-pill-search-bar.png`).
  - **Ambient Aero Accents:** Subtle top-rim lens flare glint on the Main Outer Frame (`x ≈ 910, y ≈ 24`) and subtle procedural droplets/sparkles matching `reference.png` (active on wallpaper mode; kept clean on checkerboard mode so refraction bending stays unobstructed).

#### [NEW] `src/glass-renderer.js`
Manage the Three.js `0.180.0` pipeline cleanly:
- Uses an `importmap` or relative ES import `./vendor/three/three.module.js` (no external network requests).
- Detects WebGL2/WebGL availability via a guarded `try { new THREE.WebGLRenderer(...) }`; on failure or `?renderer=css`, cleanly disposes/hides the canvas and switches `document.documentElement.dataset.renderer = 'css'`.
- Measures live `getBoundingClientRect()` of every `[data-glass-panel]` element on load, `ResizeObserver`, and layout shifts, normalizing them into pixel-space uniforms so WebGL refraction tracks responsive resizing at `1535 × 1024`, `800 × 900`, and `390 × 844`.
- Supports `setBackground('wallpaper' | 'checkerboard')` and `setRenderer('webgl' | 'css')` dynamically via the gear menu or URL parameters (`?background=checkerboard`, `?renderer=css`), plus an optional `?isolated=pill` query mode for isolated search-pill study during Phase 1 calibration.

---

### 3. Semantic HTML, Crisp Icons, CSS Fallback, & Responsive Layout

#### [NEW] `index.html`
Semantic, accessible HTML structure layered cleanly above the canvas (`pointer-events` scoped appropriately):
- `<div class="aero-backdrop">` (CSS fallback wallpaper/checkerboard layer using `object-fit: cover` / exact `1535 × 1024` alignment)
- `<canvas id="aero-glass-canvas" aria-hidden="true">`
- `<div class="aero-shell">` containing:
  - `<nav class="aero-nav-rail" aria-label="Primary navigation">` with 12 labeled icon buttons (`Home` active, `Search`, `Notifications`, `Messages`, `Grok`, `Bookmarks`, `Lists`, `Communities`, `Premium`, `Profile`, `More`) + classic bird mark and bottom `Post` feather button.
  - `<section class="aero-profile-card" data-glass-panel="profile">` with glass avatar ring and `...` button.
  - `<main class="aero-main-frame" data-glass-panel="main-frame">`:
    - `<header class="aero-topbar">`:
      - `<form role="search" class="aero-search-pill" data-glass-panel="search-pill">` containing crisp SVG magnifier, `<label class="sr-only">` + `<input type="search" name="q" autocomplete="off">`, and hidden-until-active Aero search results popover (`aria-live="polite"`).
      - `<div class="aero-settings-wrap">` containing circular `<button type="button" class="aero-settings-btn" data-glass-panel="gear-btn" aria-expanded="false" aria-controls="aero-settings-menu">` + Aero settings popover (`Wallpaper` / `Checkerboard` background switch, `WebGL` / `CSS Fallback` renderer switch).
    - `<section class="aero-composer" data-glass-panel="composer">`: clean transparent `<textarea aria-label="Compose post">` (no rest-state text), 6 crisp toolbar icon buttons, audience globe dropdown pill (`data-glass-panel="audience-pill"`), and glossy blue submit pill (`data-glass-panel="compose-submit"`).
    - `<section class="aero-feed" data-glass-panel="feed">`: 4 post slots separated by subtle hairlines, circular avatar rings, `...` buttons, and 5 crisp action buttons per post.
    - `<aside class="aero-right-column">`:
      - `<section class="aero-right-panel" data-glass-panel="right-panel">`: nested promo card (`data-glass-panel="right-nested"`) with inner square glass card (`data-glass-panel="right-nested-thumb"`), 4 divided list rows with `...`, and bottom-right circular down-chevron button (`data-glass-panel="right-more"`).
      - `<footer class="aero-right-footer" data-glass-panel="right-footer">`.

#### [NEW] `styles.css`
- **Pixel-accurate desktop grid at `1535 × 1024`:** Exact coordinates/widths/radii matching the measured reference geometry so every edge aligns with `reference.png` and `e7-glass-pill-search-bar.png`.
- **Responsive breakpoints:**
  - `max-width: 1240px` (covers `800 × 900`): Fluid grid (`72px` compact icon rail + `1fr` main column + collapsible/stacked right sidebar), zero horizontal overflow.
  - `max-width: 640px` (covers `390 × 844`): Single-column mobile flow with compact top nav strip, full-width search pill + gear button visible inside the viewport (`scrollWidth <= innerWidth`), stacked composer and feed cards.
- **Forced / Automatic CSS Fallback (`[data-renderer="css"]`):**
  - Hides `#aero-glass-canvas`, renders `.aero-backdrop` background image, and styles each `[data-glass-panel]` using `backdrop-filter: blur(...) saturate(...)`, tiered translucent linear gradients, sharp outer borders, inset double-rim `box-shadow` stacks, and `::before` / `::after` directional rim highlights.

#### [NEW] `src/icons.js` & `src/layout-ui.js` & `src/main.js`
- `src/icons.js`: Clean, original, crisp inline SVGs matching all navigation, search, gear, composer, feed, and chevron icons in `reference.png` (stroke weights and proportions matched directly to visual inspection).
- `src/layout-ui.js`:
  - Handles `<form role="search">` submission (`preventDefault()`, updates URL `?q=...` via `history.replaceState` preserving existing query flags, highlights matching nav items like `"messages"` or `"bookmarks"`, and toggles the search results popover).
  - Handles the gear button popover (`Wallpaper` / `Checkerboard` and `WebGL` / `CSS`), keyboard Escape closing, and syncing `dataset.background` / `dataset.renderer` / URL query parameters.
  - Supports interactive composer focus/post preview and active nav switching without altering the clean initial state.
- `src/main.js`: Parses URL query parameters (`?background=`, `?renderer=`, `?isolated=`), initializes DOM bindings, instantiates the Three.js glass renderer (with graceful automatic fallback to CSS if WebGL fails), and coordinates resize observers.

---

## Execution & Verification Plan

### Phase 1: Isolated Search Pill Calibration
1. Serve `aero-glass-demo/` locally via `python3 -m http.server` on `127.0.0.1`.
2. Render the pill in Chromium `141.0.7390.37` at `1535 × 1024` (DPR 1, `--force-color-profile=srgb --use-angle=swiftshader --enable-unsafe-swiftshader`).
3. Crop `{ x: 1034.5, y: 34.4, width: 372.5, height: 59.1 }` and bilinearly scale to `1024 × 162`.
4. Compare side by side against `references/e7-glass-pill-search-bar.png` (both visual inspection and pixel error metrics via `aero-glass-benchmark/tools/compare.py`), refining bevel width, refraction displacement, double rim spacing/intensity, asymmetric highlights, bottom inner glow, and magnifier sharpness across wallpaper and checkerboard modes until matched.

### Phase 2: Full Layout Calibration & Iterative Loop
1. Enable all panels across the `1535 × 1024` layout with tiered frosting (`nav`/`search` clearer; `composer`/`feed`/`right-panel` milkier; `active`/`post` pills glossy Aero blue).
2. Run full capture & comparison loop (`aero-glass-benchmark/tools/capture.mjs` and `tools/compare.py` outputting to `/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/scratch/captures/`):
   - Full frame `wallpaper.png` (`1535 × 1024`) vs `reference.png`
   - Enlarged search pill `wallpaper-pill.png` (`1024 × 162`) vs `e7-glass-pill-search-bar.png`
   - Checkerboard `checkerboard.png` & `checkerboard-pill.png` (verify bent grid lines near rims and sharp HTML magnifier)
   - Forced CSS fallback `css-fallback.png` & `css-fallback-pill.png`
3. Inspect side-by-side sheets and difference heatmaps after each pass, fix the largest remaining visual discrepancy, and repeat until no visible mismatch remains.

### Automated & Interactive Checks
- **Keyboard search:** Tab from document root to `<input type="search">`, type query (`aero`, `messages`, `bookmarks`), press `Enter`, verify `submit` event, URL state update, and visible match feedback without console errors.
- **Responsive layout:** Verify `800 × 900` and `390 × 844` viewports for zero horizontal overflow (`scrollWidth <= viewport.width`) and visible in-bounds search input.
- **Automatic CSS fallback:** Block WebGL in Chromium (`HTMLCanvasElement.prototype.getContext` returning `null` for `/webgl/i`) and verify automatic `dataset.renderer === "css"`, `0` visible canvases, intact UI, and zero console/page errors.
- **Manual verification:** Serve `aero-glass-demo/`, open in browser at `1535 × 1024`, toggle wallpaper/checkerboard and WebGL/CSS via the gear menu, and verify live keyboard search and responsive resizing.
