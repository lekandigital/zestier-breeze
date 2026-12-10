# Frutiger Aero Glass UI Reproduction Walkthrough

Reproduced the target desktop dashboard (`/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png`, `1535 × 1024`) and high-resolution search pill close-up (`e7-glass-pill-search-bar.png`, `1024 × 162`) as a standalone interactive web application in [aero-glass-repro](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/index.html) using **Blender 5.1.2 Cycles OPTIX** + **Three.js `0.180.0` WebGL2** + **semantic HTML/SVG** with automatic and forced CSS fallbacks.

## Architecture & Key Files

- [build_aero_glass.py](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/blender/build_aero_glass.py) — Builds 16 procedural rounded-bevel glass slabs, 14 hemispherical droplets (`DROPLETS`), and an orthographic camera in Blender 5.1.2, exports [aero-glass.glb](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/assets/aero-glass.glb) (`0.34s` on final bake), and runs two GPU OPTIX Cycles passes on `box`:
  1. Pure dielectric raytraced refraction (`IOR ~1.46–1.52`, `ShaderNodeBsdfRefraction` + outward face normals via `bmesh.ops.recalc_face_normals`) baking a 32-bit float EXR UV displacement & bend-weight map quantized into [aero-refract.png](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/assets/aero-refract.png) (`3.0–4.3s`).
  2. Studio environment bevel gloss pass (`AeroStudioDome` gradient dome + Fresnel glaze shader keeping interior flat faces transparent) baked into [aero-cycles-gloss.png](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/assets/aero-cycles-gloss.png) (`9.0–12.9s`).
- [glass-engine.js](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/glass-engine.js) — Multi-pass Three.js `0.180.0` WebGL2 optical pipeline compositing atmospheric sky glows (`ATMOSPHERE_FRAG`), 4-level separable Gaussian mip blur pyramid, Cycles 3D refraction + chromatic dispersion (`GLASS_FRAG`), calibrated per-panel double-rim bevel profiles (`uKind` `0..17`), 14 refracting droplet overlays (`DROPLET_FRAG`), Cycles studio gloss composite, and 11 oriented 4-point diffraction flares (`FLARE_FRAG`).
- [index.html](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/index.html), [styles.css](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/styles.css), [app.js](file:///Users/lekan/Dev/misccomputerthings/aero-glass-repro/app.js) — Resolution-independent `--u` viewport layout matching measured panel coordinates, corner radii (`nav: 38u`, `profile: 30u`, `sidebar/footer: 20u`), divider rows, avatar sizes (`60u`), magnifier geometry, keyboard navigation, search submission/Escape clear, interactive nav/post toggle buttons, settings popover, and full `?renderer=css` + WebGL-unavailable fallback styling.

## Side-by-Side Visual Verification (`iter-23` Final)

### Full Frame Comparison & Diff Heatmap

![Full-frame side-by-side comparison](/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/final-cmp/full-comparison.png)

![Full-frame diff heatmap](/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/final-cmp/full-diff.png)

### Search Pill (`e7`) Close-Up Comparison & Diff Heatmap

![Search pill comparison](/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/final-cmp/pill-comparison.png)

![Search pill diff heatmap](/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/final-cmp/pill-diff.png)

### Refracting Checkerboard & CSS Fallback Modes

````carousel
![Full-frame WebGL checkerboard refraction](/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/final-cmp/checkerboard.png)
<!-- slide -->
![Search pill checkerboard refraction](/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/final-cmp/checkerboard-pill.png)
<!-- slide -->
![CSS-only fallback renderer](/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/final-cmp/css-fallback.png)
````

## Measured Metrics & Verification Checks (`iter-23`)

Captured in headless Chromium `149.0.7827.55` at `1535 × 1024` (DPR 1) on `box`:

- **Full-frame RGB MAE**: **`11.2667 / 255`** (`p95 = 54.0`), compared against un-glassed background wallpaper baseline differences (`left wallpaper edge: 10.9971`, `right wallpaper edge: 10.4352`):
  - `composer`: `7.2774`
  - `feed`: `8.0892` (`lower feed`: `8.3080`)
  - `search pill`: `8.5047`
  - `right panel card`: `8.7251`
  - `right panel`: `9.8383`
  - `right footer`: `11.7119`
  - `navigation`: `14.1459`
  - `top frame`: `14.3114`
  - `profile`: `16.2371`
- **Search pill (`e7`) RGB MAE**: **`8.3238 / 255`** (`p95 = 29.0`):
  - `face`: `5.4118`, `left cap`: `8.4695`, `magnifier`: `9.2595`, `lower rim`: `9.5474`, `upper rim`: `12.1113`, `right cap`: `14.1415`
- **Runtime & Fallbacks (`capture.json`)**:
  - `wallpaper`, `checkerboard`, `css-fallback`, and `withoutWebGL` all reported `errors: []`, `failedResponses: []`, `blockedRequests: []`, `networkSettled: true`.
  - `checkerboard` (`?background=checkerboard`): `visibleCanvases: 1`, `changedPixelFraction: 0.9763`.
  - `css-fallback` (`?renderer=css`) & `withoutWebGL`: `renderer: "css"`, `visibleCanvases: 0`, `searchInputVisible: true`, `keyboard` passing.
  - `wallpaper` keyboard (`htmlInputFound`, `tabReached`, `acceptsTyping`, `formSubmitObserved`, `pageTextChanged`) and responsive viewports (`800×900` and `390×844`, `horizontalOverflow: false`, `inputInViewport: true`) all passed.
- Local and remote (`box:~/aero-glass-repro-box/`) file checksums match identically across all source files and Blender-generated assets.
