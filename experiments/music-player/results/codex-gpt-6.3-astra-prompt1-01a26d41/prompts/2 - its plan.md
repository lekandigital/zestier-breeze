# Glass music player reproduction

## Summary

Build a self-contained, offline `index.html` using WebGL2 for optical materials, original vector icons, and accessible HTML controls and typography.

The Ubuntu host is confirmed as `o-MacPro`, with 49 GB available. Both reference images have been inspected and measured. The separate playback crop matches the corresponding full-reference pixels exactly.

**Session status:** Plan Mode permits inspection and measurement only. Implementation, workspace creation, browser rendering, and functional verification remain pending.

## Rendering and visual fidelity

Create `/home/o/music-player-box-gpt-6-<YYYYMMDD-HHMM>/` using the box time at execution. Keep all source, dependencies, experiments, and artifacts inside it. Copy the clean wallpaper and artwork. Restrict reference access to measurement and verification.

Use a shared 3840 × 2160 coordinate system, centered uniformly within the viewport, with independent cover positioning for the wallpaper and native device-resolution rendering.

### Measured material starting points

| Surface | Gaussian σ in reference pixels | RGB transmission |
|---|---:|---:|
| Main body | 82 | 70% |
| Track recess | 82 | 56% |
| Lyrics wing | 88 | 78% |
| Lyrics recess | 88 | 62% |

These estimates come from comparing unobstructed reference regions against the clean wallpaper. Refine them against browser captures.

- Build separate WebGL passes for source sampling, multiscale blur, refraction, shadowing, optical surfaces, and highlights. Use mirrored blur boundaries for the lyrics wing.
- Reconstruct continuous corners, approximately four-pixel outlines and reflective lips, directional bevel lighting, inset shadows, and layered cast shadows.
- Use fixed procedural grain and approximately one-pixel wallpaper filtering to match the measured surface texture without introducing idle animation.
- Register the album artwork at `(588,189)` at its original dimensions. Mask the supplied image’s corner remnants and generate the rim separately.
- Keep shaders short and data-driven for ANGLE Metal compatibility.

### Playback controls

Construct independent outer and inner housings, center disc, and microphone using the measured geometry.

| Element | Measured reference geometry |
|---|---|
| Outer housing | `(1078.7,1818.5)–(2038.3,1943.5)` |
| Inner housing | `(1246.4,1803.0)–(1870.4,1959.2)` |
| Center disc | `(1558.25,1881)`, radius `124.9` |
| Microphone | `(2342.35,375.65)`, radius `93.7` |
| Progress interior | `x969.65–2151.3`, center `y1701.3` |

Draw original SVG glyphs and apply independent cyan-white bevels, textured shading, shadows, and interaction lighting. Calibrate each against enlarged crops, including the slightly asymmetric pause-bar placement.

### Typography

- Compare locally bundled rounded fonts, beginning with Nunito variable, using browser-rendered glyph masks, widths, baselines, and weight.
- Fit header text around 64 reference pixels, track text around 56, active lyrics around 67, and timestamps around 52.
- Preserve the measured 216-pixel track pitch, duration alignment at `x2282`, and selected-row separators at `y1197.5` and `y1409.5`.
- Transcribe only the visible lyrics, preserving wrapping and punctuation. Reproduce the initial karaoke gradient from full brightness at `x2828` to dim at `x2914`.
- Use local mock metadata where hidden text cannot be established from the supplied images.

## Interaction and public interface

Maintain one playback state driven by `performance.now()`. Initialize track 12 at 54 of 166 seconds, frozen with pause bars, accessible Play action, shuffle enabled, repeat disabled, and lyrics visible.

- Map elapsed time to progress using continuous linear segments through `(0,0)`, `(54/166,0.35311)`, and `(1,1)`. Apply the inverse mapping during seeking.
- Implement pointer-captured dragging, keyboard seeking, playback toggling, shuffle queue and history, repeat-current, and automatic advancement.
- Make tracks and lyrics genuinely scrollable and keyboard-operable. Anchor synthetic lyric timings to the measured initial fill, scale them for other tracks, and resume automatic following three seconds after manual scrolling.
- Keep the microphone toggle, background changes, and menu independent of playback.
- Expose `window.setAeroBackground(source): Promise<void>` accepting image, canvas, and video elements. Share its source-management pipeline with drag-and-drop and the B menu.
- Update live textures independently of music playback. Retain the previous valid source on loading failure and release obsolete textures, media handles, and object URLs.
- Bundle all runtime dependencies, fonts, shaders, and permitted imagery into the offline HTML. Retain editable sources and a repeatable build script.

## Verification and completion

Use Python Playwright with installed Chrome, checking the active WebGL renderer. Acquire the GPU through `gpu-claim` and guarantee `gpu-release` through cleanup handlers.

Run both verification suites after every refinement.

**Visual verification**

- Capture an untouched 3840 × 2160 PNG at 1920 × 1080 CSS pixels and DPR 2. Confirm that repeated idle captures are identical.
- Generate full-size side-by-side, absolute difference, amplified difference, enlarged regional comparisons, and the exact playback crop.
- Measure regional pixel errors, structural similarity, edge alignment, typography masks, and material profiles independently.
- Inspect the comparisons directly, correct the largest visible discrepancy, and repeat until no remaining visible difference can be identified. Never use reference pixels as runtime corrections.

**Functional verification**

- Exercise every control using genuine mouse, drag, wheel, and keyboard input. Verify state synchronization, boundaries, queue behavior, scrolling, focus, accessibility, and overlapping hit targets.
- Test reference, smaller landscape, and portrait viewports with multiple device scales.
- Exercise wallpaper restoration, white, black, high-contrast imagery, changing canvas, and moving video through every supported input method.
- Verify successive frames, failed source recovery, GPU rendering, shader compilation, console cleanliness, and offline `file://` operation with networking disabled.

Keep the final HTML, screenshots, comparison images, measurements, and test reports in the unique workspace. Report their absolute paths and observed results. Distinguish Apple Silicon shader precautions from actual hardware testing.
