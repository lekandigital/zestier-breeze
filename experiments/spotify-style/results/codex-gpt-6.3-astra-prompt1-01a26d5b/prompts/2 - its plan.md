# Spotify Aero glass player reproduction

## Environment and delivery

I verified that the current machine is `o-MacPro`, the Ubuntu box, with 46 GB free. Chrome, Playwright, Blender, the GPU scheduling commands and the image-analysis libraries are available.

Create a fresh `/home/o/spotify-glass-box-gpt6-<YYYYMMDD-HHMM>/` directory using the implementation start time. Keep all dependencies, source code and experiments inside it.

Deliver `dist/index.html` with locally bundled resources, directly usable over `file://` without a server or network connection. Keep comparison images, reference files and test tooling outside `dist/`.

**Current status:** Reference inspection and initial measurements are complete. Plan Mode prevents implementation and browser testing during this turn.

## Visual implementation

- Establish a 2368 × 1750 design coordinate system shared by HTML, SVG, WebGL and pointer handling. Center and proportionally scale the composition while independently covering the viewport with the active wallpaper.
- Use all 11 supplied artwork files at their measured positions. I verified that every file matches its corresponding reference region pixel for pixel.
- Build the glass renderer with Three.js, an orthographic camera and compact WebGL2 shaders. Generate sharp and progressively blurred textures from the same background frame. Implement curved edges, displacement, transmission, reflections, shadows and highlights through separate material passes.
- Preserve the unusually clear main panel. Measurements show essentially zero displacement and less than one native pixel of blur across several detailed interior regions. Apply stronger diffusion to the sidebar, selected row, buttons and player where measured.
- Reconstruct the player independently. Its outer rim spans approximately x=19–2349, with a slightly bowed upper boundary and roughly 43-pixel corner radii. Recreate its double rim, teal transmission, curved reflective bands, localized droplets, central star and lower glow procedurally. Start with 4–8 pixels of upper-body blur and 10–20 pixels toward the lower body.
- Compare locally bundled font candidates against measured glyph shapes and baselines. The album title occupies approximately 804 × 94 native pixels. Reconstruct the logo and icons using independently drawn SVG artwork.
- Keep all reference-derived measurements as geometric and material parameters. Never include reference imagery or pixel corrections in the runtime page.

## Application behavior

Implement one shared application state covering navigation, search, library membership, playlists, track selection, playback, menus and window states.

- Preserve the frozen initial composition, including the distinct play-button appearances, equalizer positions and `0:42` display. The measured seek position is 16.59%, while the elapsed-time ratio is 17.80%. Retain the pictured position until playback or seeking begins.
- Implement all twelve album tracks, matching the five visible rows and the displayed total duration. Supply additional local playlist content for scrolling and searching.
- Connect every apparent action to a meaningful local interface. Include independent scroll regions, calibrated draggable scrollbars, history navigation, playlist editing, saved tracks, downloads, device selection and recoverable window controls.
- Use semantic HTML, keyboard-operable menus, named range inputs, visible interaction states and accessible status announcements.
- Implement `window.setAeroBackground(source)` for images, canvases and videos. Route file selection, dropping and restoration through the same background manager. Refresh changing sources continuously, preserve the previous background during decoding, and clean up replaced resources.
- Bundle the wallpaper and fonts in a form compatible with local-file security restrictions. Keep shader functions short and split complex rendering across passes for Apple silicon compatibility.

## Verification and refinement

Build the automated comparison and interaction harness before visual refinement.

1. Capture fresh, untouched Chrome sessions at 1184 × 875 CSS pixels and DPR 2. Assert the resulting 2368 × 1750 screenshot dimensions.
2. Compare the complete page and the independently cropped 2368 × 230 player against their respective targets. I verified that the supplied player target exactly matches the full reference beginning at y=1520.
3. Generate aligned differences, amplified maps, overlays, regional measurements and enlarged visual comparisons. Inspect each region manually and correct the largest remaining visible discrepancy.
4. Repeat the interaction suite after every refinement, covering every control, menu, playback transition, scrollbar, keyboard action and secondary view.
5. Test desktop, portrait and reference dimensions, including live resizing. Exercise black, white, patterned, changing-canvas and video backgrounds through every supported replacement mechanism.
6. Verify offline loading, shader compilation, rendered colors, console output, resource cleanup and accessibility. Acquire and release the GPU around each rendering batch.
7. Continue comparing and refining until no visible discrepancy remains and all functional checks pass. Record any unresolved limitation honestly, including Apple Metal behavior if Apple hardware remains unavailable for testing.

Retain versioned comparison artifacts and deliver the absolute Ubuntu path to the finished page, final full-page comparison, separate player comparison and verification report.
