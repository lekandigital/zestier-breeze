# Aero Glass Demo Walkthrough

- **Final Box Page Path:** `/home/o/aero-glass-box-gemini4-20261213-0938/index.html`
- **Total Workspace Footprint:** `13M` (previous lab files in `/home/o/aero-twitter-glass-lab/` untouched; `refs/` images excluded from page code)

---

## Implemented Files

- [index.html](file:///home/o/aero-glass-box-gemini4-20261213-0938/index.html): Semantic 3-column HTML structure, crisp SVG icon mounts, live `<input type="search">` search bar, composer `<textarea>`, Settings gear popover, isolated `?view=pill` container, and droplet accents.
- [styles.css](file:///home/o/aero-glass-box-gemini4-20261213-0938/styles.css): Proportional CSS Grid layout (`--u: min(calc(100vw / 1535), calc(100vh / 1024))`) calibrated to `1535 × 1024` and full `.css-fallback` `backdrop-filter` + layered `box-shadow` double-rim styles.
- [glassStage.js](file:///home/o/aero-glass-box-gemini4-20261213-0938/src/glassStage.js): Three.js `0.180.0` (locally pinned in [vendor/three/](file:///home/o/aero-glass-box-gemini4-20261213-0938/vendor/three/three.module.js)) multi-pass `WebGLRenderTarget` pipeline (`Pass 1` wallpaper `cover` mapping -> `Pass 2` outer clear shell/nav -> `Pass 3` nested panels -> `Pass 4` inner cards, blue Aero gel pills, and refractive droplets) dynamically synced to DOM `getBoundingClientRect()` and CSS `borderTopLeftRadius`.
- [glassPanel.glsl.js](file:///home/o/aero-glass-box-gemini4-20261213-0938/src/shaders/glassPanel.glsl.js) & [blur.glsl.js](file:///home/o/aero-glass-box-gemini4-20261213-0938/src/shaders/blur.glsl.js): Analytical 2D rounded-box SDF bevel refraction with micro-dispersion, separable dual-pass Gaussian blur for milky content panels, thin double rim (`outerPeak`, clear valley, `innerPeak`), asymmetric directional highlights, top-rim sun flare, and glossy blue gel shading.
- [main.js](file:///home/o/aero-glass-box-gemini4-20261213-0938/src/main.js) & [icons.js](file:///home/o/aero-glass-box-gemini4-20261213-0938/src/icons.js): URL query flags (`?bg=checkerboard`, `?fallback=css`, `?view=pill`), automatic WebGL fallback guard, `ResizeObserver` + `window.resize` syncing, `/` / `Ctrl+K` search focus & live feed filtering, `Escape` clear/blur, `B` / `G` / `P` hotkeys, composer posting, and Settings popover toggle.
- [assets/checkerboard.png](file:///home/o/aero-glass-box-gemini4-20261213-0938/assets/checkerboard.png) & [assets/aero-bg.png](file:///home/o/aero-glass-box-gemini4-20261213-0938/assets/aero-bg.png): Clean wallpaper and generated `1535 × 1024` (`24 px` square) calibration checkerboard.

---

## Visual Verification Results

### Search Pill Calibration (`1024 × 162` Crop vs `e7-glass-pill-search-bar.png`)

![Search pill comparison](/home/o/.gemini/antigravity-cli/brain/af1ffcf4-9372-4baa-a6da-505c7ddc70bf/compare_pill.png)

- Measured `RMSE = 21.03`, `MAE = 14.26` on the `(1034, 34, 373, 59)` crop enlarged to `1024 × 162`.
- Checkerboard bevel refraction crop (`pill_checker_crop.png`) confirms clear grid bending along the beveled edge and rounded caps while keeping the center sharp and the white magnifier vector crisp:

![Search pill checkerboard refraction](/home/o/.gemini/antigravity-cli/brain/af1ffcf4-9372-4baa-a6da-505c7ddc70bf/pill_checker_crop.png)

### Full `1535 × 1024` Layout, Checkerboard & CSS Fallback

![Full layout comparison](/home/o/.gemini/antigravity-cli/brain/af1ffcf4-9372-4baa-a6da-505c7ddc70bf/compare_full.png)

- Measured full frame `RMSE = 26.51`, `MAE = 15.95` across `1535 × 1024`.

````carousel
![WebGL checkerboard mode](/home/o/.gemini/antigravity-cli/brain/af1ffcf4-9372-4baa-a6da-505c7ddc70bf/full_checker.png)
<!-- slide -->
![CSS backdrop-filter fallback mode](/home/o/.gemini/antigravity-cli/brain/af1ffcf4-9372-4baa-a6da-505c7ddc70bf/full_css.png)
````

### Automated Playwright Checks (`node tools/capture.mjs all`)

All checks ran at `1535 × 1024` DPR `1` (plus `1280 × 800` resize) with **zero console errors or page errors**:
- **WebGL (`full`, `pill`, `checker`):** `fallback: false`, `panels: 26` (`aero` with droplets), `panels: 20` (`checkerboard`), `panels: 1` (`?view=pill`).
- **CSS Fallback (`?fallback=css`, `?fallback=css&bg=checkerboard`):** `fallback: true`, matching pill bounds (`x: 1045.5, y: 41.91, w: 348.5, h: 41.19`).
- **Interactive Controls:** `/` focused `#search-input`; typing `aero` highlighted `1` matching feed row (`#search-badge` = `1`); `Escape` cleared & blurred; posting added a 5th `.feed-row`; Settings popover opened and closed with `Escape`; `B` swapped wallpaper to `checkerboard`; `G` toggled `.css-fallback`; resizing to `1280 × 800` updated canvas backing size to `1280 × 800` and pill bounds proportionally (`pillX: 897.58, pillW: 272.27`).
