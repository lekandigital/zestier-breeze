# Aero glass

## View the page

Serve the `public` directory over HTTP. The page needs WebGL 2 with floating point render targets. The shaders, Three.js and all images are included locally.

```bash
export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH
cd /home/o/aero-glass-box-gpt-6-20261212-1720
python3 -m http.server 8080 --bind 127.0.0.1 --directory public
```

Open [the local page](http://127.0.0.1:8080/). From the Mac, `ssh -N -L 8080:127.0.0.1:8080 box` forwards the port. You can also copy the `public` directory and serve it locally.

The 1535 × 1024 design fits inside the window, centered on both axes. The drawing buffer follows the device scale. The default wallpaper extends into the margins. Custom media covers the viewport with its aspect ratio preserved and excess cropped equally on opposite sides. The initial view has four blank feed entries. The [control guide](CONTROLS.md) describes navigation, posting, search, menus and tests. Changes live in the tab and reset on reload. Keep the tab open for scheduled delivery. No account or application server is needed.

## Change the background

- Use the gear in the top right and select **Choose a file**, or drop a local image or video on the page. Videos opened this way play muted on a loop.
- Outside an editor, press **B** to preview the checkerboard. Press **B** again to return to your prior source.
- The gear also offers **Checkerboard** and **Original wallpaper**. **Escape** closes the front menu, collapses the topics drawer or clears an editor before restoring the original wallpaper.

### From another page

Call `window.setAeroBackground(source)` with an HTML image, canvas or video element. Passing `null` restores the original. For a same-origin iframe, call the function on the frame's `contentWindow` after the module has loaded. For instance, in the hosting page's iframe load handler you can run

```js
const aero = document.querySelector('iframe').contentWindow
const video = document.querySelector('video')
aero.setAeroBackground(video)
```

The caller controls playback, volume, looping and disposal of elements it supplies. The renderer follows presented video frames automatically. A host that already calls the function 24 times per second can keep passing the same element. Draw requests for the same frame are combined. Videos owned by a parent window draw directly in the presentation callback to avoid a second wait on the iframe’s animation clock. Call again after drawing new pixels into the same canvas. Image and video elements can be supplied before they finish loading. The source must be origin-clean for WebGL. Use same-origin files or CORS-enabled media.

Draws are scheduled asynchronously. `window.ready` becomes available when the initial render and asset loads finish. Its `frames` counter advances when another draw has been submitted. `window.failure` records rendering errors.

## Rendering

- `public/main.js` maintains one Three.js renderer, reusable half-float targets and cached materials. Each layer samples the preceding scene. The shaders operate in display RGB. `common.glsl` maps physical sample centers to top-left artboard coordinates.
- The renderer grades the original wallpaper once at its native resolution with `wall.glsl` and `meadow.glsl`. The subsequent `bend.glsl` pass uses a coarse cubic spline to align the photographic and drawn blades. It reuses a blur buffer. `breeze.glsl` registers cloud wisps before the buttons and icons appear. `extend.glsl` eases the landscape into wide margins or continues the sky and the field vertically. The original sky, cloud, grass and lighting fits are confined to the default scene.
- `backgrounds.js` manages source selection, file URLs and video scheduling. The live passes use `live.glsl` to sample media, bend rays near the bevels, scatter light and apply material tints. They reuse the same pane geometry, highlights, inset controls, bubbles and sparkles. The fast blur uses separable filtered taps at reduced resolution. Sharp rays, contours and highlights are evaluated at display resolution or higher.
- `glass.glsl`, `panels.glsl`, `bevel.glsl` and `corners.glsl` describe the large surfaces. `rails.glsl` contains horizontal and vertical reflections. `polish.glsl` follows the straight and curved rims using distance across and along the glass. `sun.glsl` adds the transmitted light and shadow along individual grass blades. The renderer skips all of these landscape adjustments for custom media. `small.glsl`, `controls.glsl`, `pills.glsl`, `search.glsl` and `accents.glsl` draw the smaller optics and decorations.
- `materials.json` contains analytical parameters for blades, lights, curves and surfaces. The renderer packs these records into a float texture and reads their lengths at runtime. The right-edge meadow uses four ordered layers and loops over light and blade records. Other long sequences use similar loops and shorter functions. This reduces the length of dependent shader expressions on ANGLE. Apple Metal remains unverified.
- The base icons come from the hand-drawn `public/icons.svg`. The 47 refined symbols have editable vector paths and lighting profiles in [tools/icons4](tools/icons4/README.md). Individual buttons paint their own symbol using a transparent CSS sprite with 1× and 2× exports. Each moves with its HTML container. Rebuild the refined symbols with `python3 tools/icons4/rebuild.py` from the project root. Compare the two exports in `artifacts/fix4/needle/rebuilt/` before replacing the matching PNG files in `public/assets/`.
- To inspect a layer of the original scene, append `?pass=wall`, `?pass=frame`, `?pass=panels`, `?pass=corners`, `?pass=controls`, `?pass=search` or `?pass=accents` to the URL. These views omit the icon layer.

## Clear header glass

For custom media the search and settings lenses use the refracted image of the frame underneath. The foreground lens suppresses the underlying frame glare, then adds its own highlights and shadows. The color of the transmitted light comes from the scene. The search magnifier has a contact shadow that darkens on bright backgrounds. With the supplied wallpaper the bar keeps its original calibrated blue. The search input is transparent in all focus and filled states. White text has a small local shadow so it remains readable over bright backgrounds.

## Live controls

`index.html`, `ui.js`, `controls.js`, `composer.js` and `feed.js` build the local interface. Every hit target belongs to a labeled HTML element. A common transform keeps the controls aligned with the artboard. The feed is a scroll container. Its layout drives the original empty glass avatars, and navigation moves the selected lens to the active button. The popup layer stays in window coordinates to keep menus readable even on a small display.

The renderer tracks visible articles, panels and the open dialog. `overlay.glsl` bends rays and adds edge reflections using their rounded bounds. CSS applies backdrop blur, a translucent coating and focus states. DOM text stays selectable. Repeated optical steps read short records from the material tables, including the `frost.json` leaf profiles and `highlights.json` reflections. The new scenery studies run only on the original wallpaper. The [calibration notes](tools/field4/README.md) describe the displacement controls and offline trials.

## Verification

From the project root on Ubuntu run `tools/check-fix4`. An optional argument selects a new report folder, for example `tools/check-fix4 local-review`. The wrapper checks free disk space, uses the existing local dependencies, generates missing synthetic test media and brackets all browser work with `gpu-claim` and `gpu-release`. It serves just the scene on temporary loopback ports. Allow several minutes for the 2× image captures and the video timing runs.

The [current comparison report](artifacts/fix4/final/REPORT.md) covers the project in this directory. The measurements are from headless Ubuntu Chromium on the RTX 3090 Ti with ANGLE Vulkan. The Mac-sized captures use 1800 × 1001 CSS pixels at DPR 2. They do not test Metal.

| Location in `artifacts/fix4/final/` | Evidence |
| --- | --- |
| `browser.png`, `side.png`, `overlay.png`, `blink.png` | Untouched page, reference on the left and browser on the right, aligned overlay, alternating PNG |
| `abs.png`, `difference-8x.png`, `metrics.json`, `crops/` | RGB error, error amplified eightfold and regional measurements |
| [Magnified comparisons](artifacts/fix4/final/proof/remaining.png) and [grass](artifacts/fix4/final/proof/grass-detail.png) | Target, saved build, final browser image and amplified error |
| [Search focus](artifacts/fix4/final/proof/search-focus.png) and `focus/` | Focus, typing, blur and the comparison to the saved field |
| `detail/` | Individual symbols, backgrounds and panel details |
| `reload/`, `verification.json` | Second comparison, resource manifest, requests, hashes and exact pixel counts |
| `native/`, `small/`, `portrait/`, `mac-size/` | Background and interaction screenshots. See each `interactions/` folder for the individual UI states |
| `composer/`, `edge-cases/`, `secondary/`, `pointer/` | Composer, keyboard, scheduling, submenus, pointer, labels and hit tests |
| `host/`, `host-mac-size/` | Embedded scene with parent-owned media |
| `native/performance.json`, `mac-size/performance.json` | 240 video API calls in ten seconds with one post and a menu |
| `native/interaction-performance.json`, `mac-size/interaction-performance.json` | Video timing during typing, posting, likes and opening menus |

`tools/stream.js` measures frame timing with a playing 1920 × 1080 VP9 source. It records API calls, browser video callbacks, submissions and video playback quality separately. A WebGL fence polled every 4 ms gives an upper estimate of the time from the video callback to GPU completion. The measurement hooks run only in the test harness.

For a faster native-only capture use `tools/run fix4/review --reload` followed by `python3 tools/verify.py fix4/review`. The enlarged search comparison for the delivered page is in `artifacts/search/fix4-final/detail-target-browser.png`.

Only offline analysis tools use the visual targets. Always serve `public` alone. Calibration studies under `artifacts` document intermediate experiments and use their own source snapshots. The older `tools/check-live` and `tools/check-lenses` runs in `artifacts/fix1` and `artifacts/fix2` reflect earlier versions. Older generators such as `tools/rebuild` can overwrite newer art direction. No build step is required.
