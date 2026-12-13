# Aero Glass Benchmark Notes

## Approach

- **HTML-driven layout (`index.html`, `styles.css`, `app.js`)**:
  - Built a standalone 1535 × 1024 Aero layout with semantic HTML containers (`#left-sidebar`, `#profile-card`, `#main-shell`, `#search-pill` with `data-bench="search-pill"`, `#settings-btn`, `#compose-card`, `#feed-card`, `#right-sidebar`, `#bottom-right-card`), interactive controls (`<input type="search">` in the search pill, `<textarea>` in the compose card, buttons, and inline crisp SVG icons), and an interactive settings popover (`#settings-popover`, hidden on initial load).
  - Non-1535 × 1024 viewports scale `#stage` uniformly around center while keeping exact 1:1 stage coordinates at 1535 × 1024.
  - All glass element coordinates and border radii are sampled directly from HTML elements via `getBoundingClientRect()` and `getComputedStyle()`, keeping DOM hitboxes and WebGL glass synchronized.

- **Three.js multi-pass refractive glass system (`glass-renderer.js`)**:
  - Uses Three.js `0.180.0` (`vendor/three-0.180.0/build/three.module.js`) with an orthographic full-viewport pipeline and `WebGLRenderTarget` passes (`rtBase`, `rtShell`, `rtLayer1`, `rtLayer2`, plus separable Gaussian blur ping-pong targets `rtBlurA` / `rtBlurB`).
  - **Analytical SDF + 3D Bevel Snell Refraction**: Each glass element uses a rounded-box signed distance field (`sdRoundBox`) and surface gradient to construct a smooth 3D meniscus heightfield along the bevel. Rays refract via Snell's law (`IOR ≈ 1.52`) with subtle RGB chromatic dispersion near bevel curvature while keeping flat interior centers crisp and clear.
  - **Double Rim & Directional Speculars**: Outer and inner rim peaks separated by a dark refractive trough, combined with top-left key and bottom-right bounce directional lighting (`L_tl`, `L_br`) and Screen-blended Fresnel bevel reflections that preserve underlying texture visibility (including checkerboard bending).
  - **Layered Presets**: One shared shader drives clear beveled glass (`pill-clear`, `circle-clear`, `shell`, `shell-sidebar`), softly frosted cards (`card-clear-frost`), milky frosted cards (`card-frosted`, `card-frosted-feed`, `card-frosted-right`), nested specular cards (`card-nested`, `card-nested-inner`), glossy Aero blue/cyan/periwinkle pills (`pill-aero-blue`, `pill-aero-cyan`, `pill-periwinkle`), spherical water droplets (`droplet`, `bead-blue`), and subtle additive sun flares/rim sparkles (`FLARE_FRAG`, enabled over the wallpaper).

## CSS Fallback & Background Switching

- **CSS Fallback (`?glass=css` or missing WebGL)**:
  - `app.js` activates `body.glass-css` whenever `?glass=css` is present, WebGL context creation fails, or Three.js renderer initialization throws.
  - In CSS fallback mode, `#glass-canvas` is hidden, `#bg-image` renders directly with `object-fit: cover`, and every `[data-glass]` preset renders via `backdrop-filter`, layered `box-shadow` double rims, radial/linear directional highlights, and gradient gloss.
- **Wallpaper / Checkerboard Swap**:
  - `?bg=checker` loads `assets/checkerboard.png` in place of `assets/wallpaper.png`.
  - Clicking `#settings-btn` opens `#settings-popover` (hidden by default) with live toggles for **Wallpaper ↔ Checkerboard** and **WebGL ↔ CSS Fallback**. Pressing `B` toggles background and `G` toggles glass mode (outside text inputs).

## Revision Round Changes

1. **Eliminated resize letterbox/pillarbox bars (`index.html`, `styles.css`, `glass-renderer.js`, `app.js`)**:
   - Moved `#bg-image` and `#glass-canvas` to fill `#viewport-root` edge-to-edge (`100% × 100%`), added `BG_FRAG` (`object-fit: cover` aspect matching) and dynamic `setViewport(vw, vh, stageX, stageY, scale)` target resizing, and scaled bevel/refraction/flare/droplet metrics by `scale`. Live resizes (`1180×820`, `1920×1080`, `1280×800`) fill the full viewport without blue bars and return pixel-identical output at `1535×1024`.
2. **Search pill optics & CSS fallback refinement (`glass-renderer.js`, `styles.css`)**:
   - Tightened the top-center `MainShell` sun bloom so it illuminates the left side of the pill without bleaching its center, giving `pill-clear` a clear deep cobalt center (`styleMode: 8`).
   - Widened the double-rim spacing (`innerRimDist: 3.3`), strengthened the refractive trough (`troughDark: 0.24`), smoothed the monotonic bevel slope (`refractPx: 9.5`, `pow(1.0 - tBevel, 1.55)`) to eliminate edge inversion artifacts over the checkerboard, and sharpened the CSS fallback pill's clear center and double-rim groove.
3. **Full-frame parity polish (`glass-renderer.js`)**:
   - Brightened `#left-sidebar` top frost (`styleMode: 6`) and smoothed `#nav-home-pill` (`styleMode: 1`) and `#compose-pill-btn` (`styleMode: 4`) gloss gradients.
   - Increased `rtShell` blur spread (6 passes) and tuned `card-frosted-feed` bottom tint to cool misty aqua (`[0.83, 0.94, 0.98, 0.74]`), brightened `card-frosted` (`ComposeCard`), and balanced `card-frosted-right` translucency.

## Verification & Unfinished Items

- Verified in pinned Chromium (`159.0.8154.6`) via `node tools/shoot.mjs` across default WebGL (`1535×1024`), `?bg=checker`, `?glass=css`, `--no-webgl`, `1180×820`, and `1920×1080` with `benchReady: true`, zero console/page/network errors, and exact `search-pill` coordinates (`x: 1046, y: 42, w: 348, h: 41` at `1535×1024`).
- Unfinished: None known for the visual mockup, resize behavior, keyboard reachability, and benchmark switches; timeline post rows and action buttons are interactive controls without placeholder text or mock backend persistence, matching the blank visual reference layout.
