# Pixel-accurate Aero glass reproduction

## 1. Target and verified starting conditions

Build a deterministic, locally served browser page matching the full 1535 × 1024 mockup, with independently recreated glass, icons, reflections and decorative elements.

I inspected all three permitted images at native resolution on `o-MacPro`. Both full-resolution images are opaque sRGB PNGs. The enlarged search detail is an sRGB JPEG. The workstation has 60 GB available, and the required image-analysis libraries, Playwright, Chromium, Blender and GPU management utilities are installed.

**Current status:** Read-only inspection and measurements are complete. Plan Mode prevents file creation, implementation and rendering during this turn.

## 2. Implementation

Create `/home/o/aero-glass-box-gpt-6-<YYYYMMDD-HHMM>/` using the workstation's local time when execution begins. Keep all dependencies and generated output inside it.

- `public/` will contain `index.html`, local JavaScript, shaders, SVGs and the permitted wallpaper.
- `tools/` will contain measurement, capture, fitting and verification scripts.
- `artifacts/` will contain versioned screenshots, comparisons and metrics, outside the served directory.

Use Three.js with an orthographic WebGL2 renderer and an SVG overlay. Fix the artboard at native resolution with DPR 1, explicit sRGB handling, pixel-center alignment and deterministic antialiasing.

Implement successive framebuffer passes for the wallpaper, outer glass, nested panels, controls, icons and decorative lighting. Each glass material will independently control blur, transmission, tint, refraction, bevel normals, specular bands, shadowing and localized reflections.

Use Blender selectively for independently generated optical assets where shader-based rendering leaves visible discrepancies.

## 3. Measurement-driven reconstruction

The initial inspection established several important calibration targets.

| Feature | Measured target |
|---|---|
| Search capsule rim | x1046.72–1394.11, y42.5–83.5, radius 20.5 |
| Magnifier circle | Center (1080.09, 61.15), radius 7.24, stroke 1.70 |
| Navigation upper rim | Highlight rows 27 and 33 |
| Navigation lower rim | Highlight rows 826, 829 and 832 |
| Feed dividers | Rows 408, 577 and 790 |
| Feed avatar centers | x451.7, y323.9, 457.5 and 627.4 |
| Sidebar dividers | Rows 322, 422, 530, 635 and 764 |
| Principal starbursts | (449, 25), (934, 27), (1083, 25), (1470, 30) |

- **Wallpaper.** Fit smooth regional color grading and geometric adjustments. The exposed upper-left sky is approximately nine green levels and 27 blue levels darker than the supplied wallpaper. Cloud and grass registration varies spatially.
- **Glass.** Fit large-area transmission first, followed by asymmetric rim profiles, inner highlights, refraction and contact shadows. Preserve the distinct frosted feed, lighter sidebar and green lower panels.
- **Search.** Register the enlarged JPEG at approximately 0.364 scale. Recreate the curved lower reflection, which rises roughly seven pixels toward the right end, and separately draw the magnifier and its shadow.
- **Details.** Hand-draw the icons as editable SVG paths. Reproduce the eleven measured bubbles, faint lens ghosts, paired inset-card reflections, grass highlights and individual starburst rays.

Preserve every intentionally empty content region. Restrict fitting to meaningful material and geometry parameters. Never introduce reference-derived image textures, residual maps or pixel reconstructions.

## 4. Rendering and verification

Establish the automated comparison workflow before detailed material development.

1. Check disk availability and maintain the required 20 GB reserve. Wrap GPU work in a failure-safe claim and release procedure.
2. Launch headless Chromium through Playwright at 1535 × 1024, DPR 1 and 100% zoom. Verify NVIDIA hardware rendering and wait for the completed composited frame.
3. Capture lossless screenshots and produce full-resolution side-by-side comparisons, overlays, alternating frames, absolute and amplified differences, and enlarged component crops.
4. Measure regional MAE, RMSE, SSIM, percentile errors, color profiles, edge placement and sharpness.
5. Visually inspect every comparison. Refine the largest remaining discrepancy, recapture and check previously matched regions for regressions.
6. Continue through wallpaper, panel interiors, bevels, search, iconography and decorative details without an arbitrary iteration or similarity cutoff.

Finish with a clean reload, repeat capture, deterministic-render comparison and network-resource audit confirming neither reference target is loaded by the page.

## 5. Final deliverables

Provide the absolute implementation directory, editable source, local assets, reproducible scripts and final verification artifacts.

The page will be served with:

```bash
cd /home/o/aero-glass-box-gpt-6-<YYYYMMDD-HHMM>
python3 -m http.server 8080 --directory public
```

The final report will include the exact `index.html` path, screenshot and comparison paths, measured results, and any remaining visible discrepancies. Literal pixel equality will be claimed only if the complete RGB comparison establishes it.
