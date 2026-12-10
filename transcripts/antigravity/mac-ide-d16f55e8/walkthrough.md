# Aero Glass Browser Demo — Walkthrough

A standalone Aero glass browser demo was built in [/Users/lekan/Dev/misccomputerthings/aero-glass-demo](file:///Users/lekan/Dev/misccomputerthings/aero-glass-demo) using plain HTML, CSS, vanilla JavaScript, and a locally pinned copy of Three.js `0.180.0`, with all previous lab implementations kept out of the folder.

## Files Created

- [index.html](file:///Users/lekan/Dev/misccomputerthings/aero-glass-demo/index.html) — Semantic layout layering HTML navigation, `<form role="search">` search pill, settings gear popover, composer, feed, and right column cleanly above the single WebGL `<canvas>`.
- [styles.css](file:///Users/lekan/Dev/misccomputerthings/aero-glass-demo/styles.css) — Exact `1535 × 1024` desktop geometry, crisp icon/divider styling, interactive Aero popovers, `?isolated=pill` study view, CSS `backdrop-filter` fallback (`[data-renderer="css"]`), and responsive breakpoints (`800 × 900` and `390 × 844`).
- [glass-shaders.js](file:///Users/lekan/Dev/misccomputerthings/aero-glass-demo/src/glass-shaders.js) — Separable Gaussian blur pass and unified multi-panel SDF glass `ShaderMaterial` handling edge-concentrated bevel refraction, double-rim + trough shading, directional highlight anisotropy, nested glass compositing, and main-frame top sun glare.
- [glass-renderer.js](file:///Users/lekan/Dev/misccomputerthings/aero-glass-demo/src/glass-renderer.js) — Three.js `0.180.0` lifecycle manager (`AeroGlassRenderer`) syncing live `getBoundingClientRect()` DOM bounds, switching textures (`aero-bg.png` / `checkerboard.png`), and falling back gracefully when WebGL is unavailable.
- [icons.js](file:///Users/lekan/Dev/misccomputerthings/aero-glass-demo/src/icons.js) — Clean inline SVG icon set rendered crisply in HTML above the canvas.
- [layout-ui.js](file:///Users/lekan/Dev/misccomputerthings/aero-glass-demo/src/layout-ui.js) — Keyboard search submission (`?q=...` URL update, nav label matching, and popover results), settings menu toggles, and active nav switching.
- [main.js](file:///Users/lekan/Dev/misccomputerthings/aero-glass-demo/src/main.js) — Query parameter parsing (`?background=checkerboard`, `?renderer=css`, `?isolated=pill`), WebGL/CSS detection, and `ResizeObserver` wiring.

## Visual Verification (`1535 × 1024`, DPR 1, Chromium `141.0.7390.37`)

### Search Pill (`1024 × 162` Enlarged Crop vs. Reference)
Across 8 iterative capture-compare passes, search pill RGB MAE improved from `126.82` (initial error before Three.js color-space fix) and `24.92` (first WebGL pass) down to **`15.90 / 255`** (`face` MAE **`10.37 / 255`**, `right cap` MAE **`16.43 / 255`**).

![Search Pill Comparison](/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/walkthrough_assets/pill-comparison.png)

### Full `1535 × 1024` Frame vs. Reference
Full-frame RGB MAE reached **`15.09 / 255`** (note that untouched background edges already carry ~`10.6 / 255` baseline difference between `reference.png` and `aero-bg.png`).

![Full Frame Comparison](/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/walkthrough_assets/full-comparison.png)

### Checkerboard Refraction & CSS Fallback
````carousel
![Checkerboard Search Pill Refraction](/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/walkthrough_assets/checkerboard-pill.png)
<!-- slide -->
![Full Checkerboard Refraction](/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/walkthrough_assets/checkerboard.png)
<!-- slide -->
![CSS Fallback Full Frame](/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/walkthrough_assets/css-fallback.png)
<!-- slide -->
![CSS Fallback Search Pill](/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/walkthrough_assets/css-fallback-pill.png)
````

### Responsive Layouts (`800 × 900` & `390 × 844`)
````carousel
![Responsive 800x900](/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/walkthrough_assets/responsive-800.png)
<!-- slide -->
![Responsive 390x844](/Users/lekan/.gemini/antigravity/brain/d16f55e8-fff6-4aee-a2a1-abacd31d8ea2/walkthrough_assets/responsive-390.png)
````

## Diagnostic Summary

| Check | Result | Notes |
| --- | --- | --- |
| **WebGL Wallpaper (`1535 × 1024`, DPR 1)** | Pass | `visibleCanvases: 1`, `errors: []`, `networkSettled: true`, `pillBounds: { x: 1046, y: 42, width: 348, height: 42 }` |
| **Keyboard Search (`WebGL` & `CSS`)** | Pass | Tab reaches `<input type="search">`, typing + `Enter` triggers `submit`, updates URL, and displays matching nav items |
| **Gear Popover Controls** | Pass | Switches background (`wallpaper` / `checkerboard`) and renderer (`webgl` / `css`), closes on `Escape` |
| **Checkerboard Mode (`?background=checkerboard`)** | Pass | `changedPixelFraction: 0.998`, visible grid bending along rims/caps, crisp HTML magnifier |
| **Forced CSS Fallback (`?renderer=css`)** | Pass | `visibleCanvases: 0`, `renderer: "css"`, `errors: []` |
| **Automatic WebGL-Disabled Fallback** | Pass | `renderer: "css"`, `visibleCanvases: 0`, `searchInputVisible: true`, `errors: []` |
| **Responsive Resizing (`800 × 900` & `390 × 844`)** | Pass | `horizontalOverflow: false`, `inputInViewport: true` at both sizes |

## Running Locally

Serve the fresh directory over HTTP so ES modules and textures load cleanly:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory /Users/lekan/Dev/misccomputerthings/aero-glass-demo
```

Open `http://127.0.0.1:8765/` (or `?background=checkerboard`, `?renderer=css`, `?isolated=pill`).
