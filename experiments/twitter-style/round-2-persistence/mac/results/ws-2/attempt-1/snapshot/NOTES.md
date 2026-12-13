# Aero Glass Benchmark Notes

## Approach

- **HTML-driven layout (`index.html`, `styles.css`, `app.js`)**:
  - Built a standalone 1535 × 1024 Aero layout with semantic HTML containers (`#left-sidebar`, `#profile-card`, `#main-shell`, `#search-pill` with `data-bench="search-pill"`, `#settings-btn`, `#compose-card`, `#feed-card`, `#right-sidebar`, `#bottom-right-card`), interactive controls (`<input type="search">` in the search pill, `<textarea>` in the compose card, buttons, and inline crisp SVG icons).
  - Non-1535 × 1024 viewports scale `#stage` uniformly around center while keeping exact 1:1 stage coordinates at 1535 × 1024.
  - All glass element coordinates and border radii are sampled directly from HTML elements via `getBoundingClientRect()` and `getComputedStyle()`, keeping DOM hitboxes and WebGL glass synchronized.

- **Three.js multi-pass refractive glass system (`glass-renderer.js`)**:
  - Uses Three.js `0.180.0` (`vendor/three-0.180.0/build/three.module.js`) with an orthographic full-stage pipeline and `WebGLRenderTarget` passes (`rtBase`, `rtShell`, `rtLayer1`, `rtLayer2`, plus separable Gaussian blur ping-pong targets `rtBlurA` / `rtBlurB`).
  - **Analytical SDF + 3D Bevel Snell Refraction**: Each glass element uses a rounded-box signed distance field (`sdRoundBox`) and surface gradient to construct a curved 3D meniscus heightfield along the bevel. Rays refract via Snell's law (`IOR ≈ 1.52`) with subtle RGB chromatic dispersion near steep bevel curvature while keeping flat interior centers crisp and clear.
  - **Double Rim & Directional Speculars**: Outer and inner rim peaks separated by a narrow refractive trough, combined with top-left key and bottom-right bounce directional lighting (`L_tl`, `L_br`) and Screen-blended Fresnel bevel reflections that preserve underlying texture visibility (including checkerboard bending).
  - **Layered Presets**: One shared shader drives clear beveled glass (`pill-clear`, `circle-clear`, `shell`, `shell-sidebar`), softly frosted cards (`card-clear-frost`), milky frosted cards (`card-frosted`, `card-frosted-feed`, `card-frosted-right`), nested specular cards (`card-nested`, `card-nested-inner`), glossy Aero blue/cyan/periwinkle pills (`pill-aero-blue`, `pill-aero-cyan`, `pill-periwinkle`), spherical water droplets (`droplet`, `bead-blue`), and subtle additive sun flares/rim sparkles (`FLARE_FRAG`, enabled over the wallpaper).

## CSS Fallback & Background Switching

- **CSS Fallback (`?glass=css` or missing WebGL)**:
  - `app.js` activates `body.glass-css` whenever `?glass=css` is present, WebGL context creation fails, or Three.js renderer initialization throws.
  - In CSS fallback mode, `#glass-canvas` is hidden, `#bg-image` renders directly, and every `[data-glass]` preset renders via `backdrop-filter`, layered `box-shadow` double rims, radial/linear directional highlights, and gradient gloss.
- **Wallpaper / Checkerboard Swap**:
  - `?bg=checker` loads `assets/checkerboard.png` in place of `assets/wallpaper.png`.
  - Clicking the top-right Settings gear button (`#settings-btn`) opens a small popover (`#settings-popover`, hidden by default) with live toggles for **Wallpaper ↔ Checkerboard** and **WebGL ↔ CSS Fallback**. Pressing `B` toggles background and `G` toggles glass mode (when not typing in inputs).

## Verification & Unfinished Items

- Verified in pinned Chromium (`159.0.8154.6`) via `node tools/shoot.mjs` across default WebGL (`1535x1024`), `?bg=checker`, `?glass=css`, `--no-webgl`, `?bg=checker&glass=css`, and `1200x800` viewport scaling with zero console/page/network errors.
- Unfinished: None known for the visual mockup and benchmark switches; timeline post rows and action buttons are interactive controls without placeholder text or mock backend persistence, matching the blank visual reference layout.
