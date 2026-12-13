# Aero glass music player

## Summary

Build a standalone HTML, CSS and vanilla JavaScript demo with locally pinned Three.js 0.180.0. Perfect the playback buttons first, then reuse their glass material across the full player. Judge fidelity through repeated side-by-side comparisons on the Ubuntu box.

## Implementation

1. **Prepare the workspace.** Create `/home/o/music-player-box-gpt-6-<YYYYMMDD-HHMM>/` using the box’s local time. Copy all five supplied images into it, keeping the two references separate from runtime assets. Install dependencies locally and preserve at least 20 GB of free disk space.

2. **Build the playback buttons in isolation.** Reproduce three overlapping glass surfaces centered at CSS coordinates `(779.25, 940.5)`.

   | Surface | CSS dimensions |
   |---|---:|
   | Outer capsule | 480 × 62.4 |
   | Inner capsule | 312 × 78 |
   | Pause disc | 125 × 125 |

   Use approximately 2 px black outlines, 2 px directional inner rims, darker horizontal midlines and soft exterior shadows. Hand-author the five beveled cyan glyphs as inline SVGs inside HTML buttons, matching their measured asymmetric positions and individual brightness.

3. **Develop the shared glass renderer.** Use one Three.js canvas with a wallpaper texture, cached blur passes and rounded-rectangle distance fields. Displace texture coordinates along the bevel normals, preserving detail near the rim and minimizing displacement toward the center. Start with the measured 40 CSS px backdrop blur and approximately 70% wallpaper brightness for the main panel, 56% for the inset playlist and 62% for the lyrics inset. Tune these values against screenshots. Reproduce the same geometry and lighting with CSS backdrop filters, gradients and inset shadows when WebGL is unavailable.

4. **Complete the composition.** Position the cover, main panel, playlist, progress bar, microphone and lyrics panel using the reference measurements. Keep the supplied cover at its exact native alignment. Render typography as HTML, beginning with locally packaged Nunito and refining the font match through comparisons. Reproduce the visible lyric lines, blur progression and partially highlighted current line without researching or completing obscured lyrics.

5. **Implement interaction and resizing.** Support play/pause, previous, next, shuffle, repeat, track selection, seeking and lyrics visibility. Scale the complete composition proportionally while keeping HTML and WebGL coordinates synchronized. Provide `?wallpaper=checkerboard` and `?glass=css` switches, plus keyboard shortcuts, without adding visible diagnostic controls to the reference view.

## Verification

- Use the installed Playwright Chromium 1228 build consistently at 1920 × 1080 and DPR 2. Claim the GPU before rendering and release it afterward.
- Capture the complete 3840 × 2160 frame and extract the 1020 × 300 button crop at `(1050, 1730)`. I verified that this crop exactly matches the supplied button reference.
- Compare both targets at native resolution using side-by-side images, difference maps and regional error measurements. Correct the largest visible discrepancy and repeat, prioritizing buttons, panel materials, refraction and interaction in that order.
- Verify checkerboard bending near curved edges, sharp stationary glyphs, forced CSS rendering, WebGL failure recovery, keyboard interaction and multiple viewport sizes.
- Continue refinement until careful visual comparison reveals no remaining visible discrepancy. Preserve the final captures and report any unresolved differences honestly alongside the absolute path to `index.html`.

## Assumptions

- No audio files were supplied. Unless directed otherwise, use simulated playback with a functioning clock and controls, holding the reference state at `0:54 / 2:46` until interaction.
- The supplied wallpaper has slight grain and softness differences from the reference. Reproduce those qualities procedurally where necessary. Reference pixels will never enter the rendered page.
- The exact typeface is unconfirmed. Select the closest locally available or downloadable match through measured glyph comparisons.
