# Spotify Aero

Open [dist/index.html](dist/index.html) directly in a WebGL 2 browser. Keep the contents of `dist` together when moving the page. The build embeds its own fonts, wallpaper, cover art, Three.js and ZIP writer. It has no server or runtime network requirements.

## Using the player

The initial scene holds at 0:42. Either play control starts the simulated clock. Use **B** outside a text field to choose or restore a background. You can also drop an image or video anywhere on the window. Search accepts Enter and Escape. The menus support arrow keys and Escape.

The catalog contains the pictured album and a local collection of sample tracks and playlists. Changes to the library, queue, profile and device selection are kept for the current page session. Reloading restores the initial view. Download saves a ZIP with the album artwork and track list.

## Live sources

Pass a browser image, canvas or video to `window.setAeroBackground(element)`. The returned promise resolves once the source has been installed or returns false if superseded during loading. Images and videos must be readable by the browser's canvas API. Use a user-selected file, object URL, embedded data or a server that allows cross-origin reads. For a video supplied by code, the caller controls playback. The application manages videos selected through the file picker.

```js
const canvas = document.createElement('canvas')
canvas.width = 1280
canvas.height = 720
const ctx = canvas.getContext('2d')
ctx.fillStyle = '#702d88'
ctx.fillRect(0, 0, canvas.width, canvas.height)
await window.setAeroBackground(canvas)
```

Paint into the same canvas to change the scene in real time. The renderer shares one cover transform across all optical surfaces, samples mip levels for diffusion, and uses rounded signed distances, refraction and procedural lighting for the glass. The stage and renderer share a 2368 × 1750 coordinate system.

## Project and verification

Run `npm run build` to regenerate the two runtime files and license notices. Use `npm test` from this folder on the Ubuntu box for an offline browser run in a new timestamped directory. The wrapper claims the GPU, releases it on exit and performs image comparisons on the CPU. Tests use local Python, Playwright, Chrome, Chromium, NumPy, Pillow, OpenCV and scikit-image.

The visual targets are read only by analysis and test scripts. The runtime uses the clean wallpaper and individual artwork under `assets`. The source for the glass is in `src/optics.glsl` and `src/player.glsl`. The application code, HTML construction, CSS and vector symbols are in `src`. The measurement studies are in `experiments`.

The most recent verified run is under [out/final](out/final/). The full comparison places the supplied mockup on the left. Stacked player and enlarged region comparisons put the original above the browser capture. The amplified map multiplies each absolute channel difference by five. The metrics report mean and root mean square channel error on the 0–255 scale, grayscale structural similarity and Sobel edge differences.
