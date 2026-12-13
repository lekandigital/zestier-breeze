# Aero glass Spotify demo

## Summary

Build a standalone HTML, CSS and vanilla JavaScript demo on `o-MacPro`, starting with the player bar and extending its glass material to the complete 1184 × 875 interface. Use one Three.js canvas for live wallpaper refraction and HTML for sharp, interactive controls.

## Implementation

1. **Prepare the workspace.** Create `~/spotify-glass-box-gpt-6-<YYYYMMDD-HHMM>/` using the box’s local time. Copy the supplied assets, keeping both references in a separate comparison directory excluded from the page. Pin [Three.js 0.180.0](https://raw.githubusercontent.com/mrdoob/three.js/r180/package.json) locally, bundle fonts and dependencies, and support opening `index.html` offline. Leave the original lab untouched.

2. **Build the player first.** Position the glass at approximately `(9.5, 773.5)` CSS pixels, with a 1165.5 × 93.5 footprint and 20.5-pixel corner radius. Reproduce the teal-to-blue tint, two thin rims separated by a darker bevel, blurred grass, curved reflections, droplets, bright lower edge and individual starbursts. Match the pause disc, inline SVG icons, slider geometry, typography and supplied miniature cover before building the remaining interface.

3. **Implement shared glass.** Use [Three.js ShaderMaterial](https://threejs.org/docs/pages/ShaderMaterial.html) with signed-distance rounded rectangles and circles. Derive bevel normals from distance to the edge and displace the shared wallpaper texture accordingly. Keep centers substantially clear, with separate parameters for tint, blur, rim width, directional highlights and gloss. Use the same geometry for HTML and shader rendering. Retain sharp texture samples near the bevel so checkerboard lines visibly bend.

4. **Complete the mockup.** Recreate the window border, header, sidebar, album panel, track table, scrollbars and glossy circular buttons. Use all 11 supplied image crops at their verified `positions.json` coordinates. Preserve the wallpaper’s existing sun, bubbles and grass, adding the missing upper-panel flare and glass reflections procedurally. Start with locally bundled Inter and Figtree, then tune glyph sizes, weights and spacing against screenshots.

5. **Add the CSS fallback.** Reproduce the glass with [backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter), gradients, inset highlights and shadows. Activate it automatically if WebGL fails or loses context.

## Controls and demo behavior

- Default to the reference’s **We Ride** state, with the pause icon, elapsed time of 0:42, duration of 3:56 and volume near 74%.
- Provide playback simulation, previous/next, shuffle, repeat, seeking, volume, mute, liked state and track selection. Synchronize the current row, player metadata and playback clock.
- Implement an accessible search dropdown matching the displayed tracks, playlists and artist, with keyboard navigation and dismiss behavior.
- Support `?wallpaper=checkerboard` and `?glass=css`, independently or together. Provide keyboard shortcuts to switch modes without adding visible diagnostic controls to the reference layout.
- Scale the composition proportionally on resize, updating canvas resolution, wallpaper coordinates and control hit areas together.

## Verification and refinement

Use the installed Playwright Chromium 1228 build consistently, claiming and releasing the GPU around rendering sessions. Keep all generated artifacts in the new workspace and maintain at least 20 GB of free disk space.

| Check | Acceptance criterion |
|---|---|
| Player bar — 40% | Capture the full frame at DPR 2 and crop exactly 2368 × 230 at `(0, 1520)`. Compare the material, reflections, geometry, icons and typography at native resolution. |
| Full layout — 25% | Compare the complete 2368 × 1750 screenshot with the reference, including panel transparency, alignment, shadows, artwork and text. |
| Refraction — 20% | Verify visible curvature of checkerboard lines around bevels, clear centers and undistorted HTML controls. |
| Behavior — 15% | Exercise search, playback, sliders, keyboard controls, resizing, forced CSS mode and WebGL failure recovery. |

For each iteration, generate side-by-side comparisons, absolute-difference heatmaps and regional image-error measurements. Inspect the largest visible discrepancy, correct it, and capture again. Complete the player comparison before extending the material, then repeat the full-frame and player comparisons after every significant adjustment.

The visual acceptance target is no discernible difference under careful side-by-side inspection. Record any remaining discrepancies honestly. Reference pixels must never enter the runtime page.

## Assumptions and delivery

- Playback is simulated because no audio assets were supplied.
- Search covers the content visible in the mockup. Resizing preserves its proportions.
- The reference seek thumb sits at 16.6% despite the displayed times implying 17.8%. Preserve its pictured initial position and use elapsed-time-based positioning after interaction.
- Deliver the absolute box path to `index.html`, the comparison screenshots, checkerboard and fallback captures, and concise instructions for switching modes.
