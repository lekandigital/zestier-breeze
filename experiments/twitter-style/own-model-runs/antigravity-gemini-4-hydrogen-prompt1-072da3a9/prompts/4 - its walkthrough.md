# Walkthrough: Real-Time Refractive Aero Glass Twitter/X Page

## Final Output

- **Standalone Zero-Server Build**: [`/home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/dist/index.html`](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/dist/index.html) (`4,177,797` bytes, `file://`-safe with all JS, CSS, Three.js, GLSL shaders, SVG icons, Blender optical maps, `aero-bg.png`, and `live-bg.webm` inlined as 6 `data:` URIs).
- **Working Folder**: `/home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938`
- **Free Disk Space Remaining**: `17G` on `/home/o` (well above the 8 GB minimum).

---

## Architecture Summary

### 1. Blender 5.1.2 (RTX 3090 Ti OPTIX) Neutral Optical Maps
- Script: [generate_optical_maps.py](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/blender/generate_optical_maps.py)
- Rendered strictly background-agnostic optical maps inside `gpu-claim` / `gpu-release`:
  - `src/assets/droplet_normal.png` (2x2 atlas of 4 sculpted sessile water droplets, exported linear from 32-bit `OPEN_EXR` to bypass display gamma)
  - `src/assets/droplet_mask.png` (coverage, normalized vertical thickness, and meniscus facing edge)
  - `src/assets/droplet_glint.png` (monochrome white-on-black Cycles `Glass BSDF` `IOR 1.333` specular + internal caustic highlights)
  - `src/assets/flare_starburst.png` (monochrome optical diffraction starburst & radial halo)
  - `blender/pill_bevel_validation.png` (build-time Cycles `IOR 1.48` 3D dual-bevel pill look-dev check; not shipped)

### 2. Three.js WebGL2 Glass & Refraction Engine
- Engine & Background API: [GlassEngine.js](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/src/gl/GlassEngine.js), [BackgroundManager.js](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/src/gl/BackgroundManager.js)
- **Live 5-Level Dual-Kawase Blur Pyramid**: Dynamically blurs `HTMLImageElement`, `HTMLCanvasElement`, `HTMLVideoElement`, `File`/`Blob`, and URL sources with `cover` aspect framing (updating every `requestAnimationFrame` for live video/canvas).
- **ANGLE Metal Compatibility**: Split into 9 compact shader files (`280` total lines, `glassPanel.frag` `82` lines max, helper functions `<= 28` lines, small bounded loops, zero dynamic sampler indexing).
- **DOM-Synchronized Geometry**: Reads `getBoundingClientRect()` on `[data-glass-id]` elements (including `position: fixed` popovers/modals via computed visibility) for sub-pixel alignment across DPR 1, DPR 2, and viewport resizing.

### 3. Aligned Interactive HTML/SVG UI
- Modules: [StageLayout.js](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/src/ui/StageLayout.js), [Interactions.js](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/src/ui/Interactions.js), [icons.js](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/src/ui/icons.js), [main.css](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/src/styles/main.css), [main.js](file:///home/o/aero-glass-box-gemini-4-hydrogen-20261213-0938/src/main.js)
- Untouched initial view preserves zero visible text, zero placeholders, transparent blurred carets, `:focus-visible`-only outlines, and full `aria-label` / `aria-pressed` / `aria-expanded` / `aria-current` semantics.
- Every control works interactively: Search (`Enter`/`Escape`), all 11 sidebar navigation tabs (smoothly animating the Three.js 3D blue pill), Compose quill modal, bottom-left `...` menu, inline composer + all 6 toolbar buttons (`Media`, `GIF`, `Poll`, `Emoji`, `Schedule`, `Location`) + `Audience` + `Post`, feed `Like` / `Repost` / `Reply` / `Analytics` / `Share` / `...`, right-column `...` / inset spotlight / `v` expansion, Settings gear presets (`Aero Meadow`, `Pure White`, `Pure Black`, `Colorful Spectrum`, `Live Video`, `Upload Image / Video...`), full-window drag-and-drop, and `window.setAeroBackground(source)`.

---

## Verification Results

### Visual Comparisons (`scripts/capture_looks.mjs` + `scripts/compare_looks.py`)
- Rendered directly from `file:///.../dist/index.html` in headless Chromium at `1535x1024` (DPR 1 and DPR 2) with **0 console/page/WebGL errors**.
- Final visual metrics against `reference.png`: `MAE=15.62`, `RMSE=25.30`, `SSIM=0.7819` (`crop_feed_top MAE=9.66`, `crop_right_edge_drops MAE=12.29`, `crop_right_card MAE=13.20`, `crop_composer MAE=15.30`).

![Full frame side-by-side comparison](/home/o/.gemini/antigravity-cli/brain/072da3a9-bf71-471d-908d-5851004f9d37/assets/cmp_full_sbs.png)
![Search pill comparison vs e7 and reference](/home/o/.gemini/antigravity-cli/brain/072da3a9-bf71-471d-908d-5851004f9d37/assets/crop_search_vs_e7.png)

### Interactive, API, Video, & Viewport Matrix (`scripts/verify_works.mjs`)
All 8 test suites passed with **0 errors**:
1. Untouched initial state + `aria-label` coverage
2. Search input focus, typing, `Enter` results popover, `Escape` reset
3. Sidebar navigation pill transition, Compose modal posting, bottom-left menu
4. Inline composer + all 6 toolbar icons + Audience dropdown + live post insertion
5. Feed Like, Repost, Reply drawer + submission, Analytics, Share, and `...` menus
6. Right rail `...` menus, inset card spotlight, down-arrow expansion
7. Background presets (`Pure White`, `Pure Black`, `Colorful Spectrum`, `Live Video` measuring `feedDiff=15.85` and `sidebarDiff=107.66` across 450ms playback), full-window file drag-and-drop, `window.setAeroBackground(...)` (`HTMLImageElement`, `HTMLCanvasElement`, `HTMLVideoElement`), and `Tab` `:focus-visible` navigation
8. Responsive viewport matrix (`1920x1080`, `1024x768`, `800x1000`) with full-bleed wallpaper and zero clipped controls

![Posted feed with media, poll, and tags](/home/o/.gemini/antigravity-cli/brain/072da3a9-bf71-471d-908d-5851004f9d37/assets/works_posted_feed.png)
![Pure Black background refraction](/home/o/.gemini/antigravity-cli/brain/072da3a9-bf71-471d-908d-5851004f9d37/assets/works_bg_black.png)
![Colorful Spectrum background refraction](/home/o/.gemini/antigravity-cli/brain/072da3a9-bf71-471d-908d-5851004f9d37/assets/works_bg_colorful.png)
![1024x768 viewport alignment](/home/o/.gemini/antigravity-cli/brain/072da3a9-bf71-471d-908d-5851004f9d37/assets/works_vp_1024x768.png)
