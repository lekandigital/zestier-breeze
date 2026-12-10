# Aero Glass Demo — Notes

## Approach

### Layout & HTML Controls
- `index.html` and `styles.css` build the full `1535 × 1024` Aero glass layout using plain HTML5, CSS, and vanilla ES modules (`src/main.js`, `src/glass-gl.js`) with no build step and zero external network requests.
- Scaling uses a single viewport-proportional CSS unit (`--u: min(calc(100vw / 1535), calc(100vh / 1024))`), matching exact `1535 × 1024` pixel coordinates at benchmark resolution while preserving aspect ratio and crisp vector/HTML scaling at alternate viewports (such as `1200 × 800`).
- All interactive elements remain in HTML:
  - Search pill (`[data-bench="search-pill"]`) wraps an inline SVG magnifying glass and a real `<input type="search">` field that filters feed items when typed into.
  - Navigation rail items, bottom/composer Post buttons, composer `<textarea>`, composer toolbar/audience buttons, feed action buttons (like/repost toggles, `...` menus), and the top-right settings gear (`#settings-btn`) are real HTML `<button>` / `<input>` / `<textarea>` controls with inline SVG icons.
  - Clicking the top-right Settings gear button opens a popover (`#settings-popover`) allowing live switching between **Wallpaper** (`assets/wallpaper.png`) and **Checkerboard** (`assets/checkerboard.png`), and between **Three.js WebGL** and **CSS Fallback**. Keyboard shortcuts `B`/`C` (background swap), `G` (renderer swap), and `/` (focus search) are also supported outside text inputs.
- URL switches `?bg=checker` and `?glass=css` are read on load in `src/main.js`.

### Three.js Live Refraction Glass System (`src/glass-gl.js`)
- Uses `vendor/three-0.180.0/build/three.module.js` with an orthographic multi-pass `WebGLRenderTarget` pipeline synced dynamically to each `[data-glass]` HTML element's `getBoundingClientRect()` and `borderTopLeftRadius`.
- **Multi-pass layering & blur pyramid**:
  1. Renders the shared background (`wallpaper.png` or `checkerboard.png`) with CSS `cover`-equivalent UV mapping into `sharp`, and builds a linear-light separable 9-tap Gaussian blur pyramid (`blur0S` at 1/2 resolution and multi-pass `blur0L` at 1/4 resolution).
  2. Renders Layer 1 outer glass windows (`left-rail`, `user-card`, `main-window`) into `comp1`, then blurs `comp1` (`blur1S`, `blur1L`) so nested Layer 2 elements (`inner-chrome`, `search-pill`, `settings-btn`, `composer-card`, `feed-card`, `right-sidebar-card`, `right-bottom-card`, active blue gel pills) refract the composited outer glass underneath.
  3. Renders Layer 3 nested controls (`everyone-pill`, `composer-post-btn`, `feed-avatar`, `featured-card`, `featured-thumb`, `more-chevron-btn`) over blurred `comp2`.
  4. Final overlay pass composites decorative refractive water droplets and top-rim sun starburst glints.
- **Glass optical shader (`AERO_GLASS_FRAG`)**:
  - Evaluates an analytical rounded-box SDF and its gradient for subpixel AA edges and smooth bevel normals.
  - Models a sculpted bevel profile with an outer chamfer, a thin recessed optical groove (~`1.8px` inside the edge), and an inner secondary rim ridge (~`3.4px` inside), producing the **thin double rim**.
  - Applies Snell's law refraction (`IOR = 1.48`) plus subtle RGB chromatic dispersion near steep bevels, visibly bending the wallpaper and checkerboard near the bevel while tapering smoothly in the center so the interior stays sharp and readable.
  - Combines Beer-Lambert cobalt-blue glass absorption with minimal frost (`uFrost = 0.0` on `search-pill`) for a **clear blue center**, directional upper-right/upper-left specular highlights, Fresnel rim reflections, and an internal lower-bevel caustic glow.
- Sets `window.benchReady = true` after the initial frame renders and two `requestAnimationFrame` ticks settle.

## CSS Fallback
- Triggered automatically when WebGL2/WebGL is unavailable (probed prior to creating `THREE.WebGLRenderer` so `--no-webgl` produces zero WebGL console warnings) or forced via `?glass=css`.
- Sets `body.glass-css`, hides `#aero-gl-canvas`, reveals `.bg-layer` using `assets/wallpaper.png` or `assets/checkerboard.png`, and styles every `[data-glass]` preset with pure CSS `backdrop-filter` blur/saturation, multi-stop inset `box-shadow` double rims, directional highlight gradients, and clear blue interior tints on the search pill and clear windows.
- Pure CSS fallback approximates the clear blue center, frosted cards, directional highlights, and double rims cleanly, though physical ray-bent bevel refraction and refractive water droplets/starbursts require WebGL.

## Revision Round Changes
- **Fixed stage-relative overlay alignment on live/ultrawide resizes (`src/glass-gl.js`)**: Added `uStageOrigin` (`#aero-stage` viewport offset) to `OVERLAY_FRAG` so decorative water droplets and top-rim starburst glints stay locked to the `.aero-stage` bounds at non-`1535:1024` aspect ratios (e.g., `1920×1080`, `1180×820`) instead of drifting inward over the right sidebar.
- **Refined glass hue, clarity, and bevel refraction (`src/glass-gl.js`, `styles.css`, `index.html`)**:
  - Lightened `clear-window` and `clear-rail` absorption (`[0.76, 0.93, 1.03]` / `[0.72, 0.92, 1.03]`) to match the bright cerulean sky of `assets/wallpaper.png` without dark indigo cast, and tuned `search-pill` (`absorption: [0.22, 0.64, 1.02]`, `tint: [0.008, 0.30, 0.78]`, `refract: 19.0`, `bevel: 12.5`) for a cleaner azure-blue center, smoother wider bevel bending, and finer translucent thin double rims.
  - Tuned `blue-gel-home` / `blue-gel-post` to reduce upper chalky washout, lowered `frosted-card` opacity (`0.64`) so clouds and lower green grass glow through cleanly, reduced `clear-card` / `clear-card-bright` tint haze so green grass shines through, softened `featured-thumb` / `frosted-avatar` rims, and refined `search-icon` stroke weight (`1.95`).
  - Added a secondary top-edge glint and header sunbeam wash in `OVERLAY_FRAG`, and aligned the CSS fallback (`body.glass-css`) colors and rims across all presets.

## Known Limitations / Unfinished Details
- Resting skeleton text fields (feed copy, trend labels, and placeholder labels) are intentionally blank to match the visual target mockups; typing in the search pill or publishing from the composer populates/filters live HTML content.
- In CSS fallback mode (`?glass=css` / `--no-webgl`), `backdrop-filter` does not perform non-linear UV bevel bending at rounded edges.
