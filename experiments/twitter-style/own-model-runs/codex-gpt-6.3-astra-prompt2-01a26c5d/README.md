# Aero glass

Open **index.html** directly in a browser. The file is self-contained and can be copied on its own. For the native composition use a 1535 × 1024 viewport at DPR 1.

## Using the demo

The gear opens the glass settings. Every switch also has a keyboard shortcut that works when the search field is unfocused.

| Key | Action | URL option |
| --- | --- | --- |
| / | Focus the search field | |
| Enter | Submit locally and keep the query visible | |
| Escape | Clear the query, release focus when empty, or close the menu | |
| B | Toggle the supplied checkerboard | `?wallpaper=checkerboard` |
| C | Toggle CSS glass | `?renderer=css` |
| P | Toggle the magnified search view | `?view=pill` |
| , | Open or close settings | |

Combine options as in `index.html?view=pill&wallpaper=checkerboard`. The sidebar magnifier also focuses search. The social interface is a visual mockup with no feed backend. Search stays local.

## How it works

One Three.js 0.180.0 WebGL 2 canvas uses the active background texture. Rounded-rectangle distance fields drive the lens offset, double rim, shadows and directional glints. Two alternating render targets allow nested panes to refract the layer beneath them. The browser redraws the scene when settings, available GPU state or size change. The magnifier and controls are HTML and inline SVG. CSS backdrop blur, gradients and inset reflections take over when WebGL is disabled or lost. The CSS version approximates the lighting and has no optical grid displacement.

The shape registry and input handling are in `src/app.js`. The renderer is in `src/glass.js` with shading in `src/glass.glsl` and `src/panels.glsl`. The build uses only the two PNGs in `assets` and the vendored Three.js distribution. The two comparison images in `targets` are used only by the inspection scripts.

## Rebuild and verify on the box

Run these commands in the demo folder. The pinned build dependency is installed locally.

```bash
export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH
node build.mjs
./gpu-run python3 verify.py
./gpu-run python3 capture.py final grid css css-grid solo solo-grid solo-css
```

The capture wrapper uses the NVIDIA driver for this process and releases the GPU on exit. Both Python scripts use the same installed Chromium 1228 executable. The interaction tests check offline loading, background hashes, keyboard input, resolution changes, grid displacement, WebGL loss, restoration and startup without WebGL.

## Visual comparisons

- `checks/final-pair.png` puts the reference on the left and the browser screenshot on the right.
- `checks/final-pill-pair.png` puts the supplied close-up above the 1024 × 162 enlargement cropped from the full screenshot. The native crop starts at (1034.44, 34.41) and spans 372.63 × 59.07 pixels including padding.
- `checks/grid-pill.png` shows the checkerboard bending near the lens edge. `checks/css-grid-pill.png` shows the CSS fallback.
- Difference images amplify absolute RGB differences fourfold. The comparison metrics and device checks are recorded in `checks/validation.txt`. Earlier iterations are in `checks/history`.

The clean wallpaper and the mockup differ in the clouds and grass, and the close-up has JPEG compression despite its PNG extension. Expect residual differences there and in the small procedural reflections.
