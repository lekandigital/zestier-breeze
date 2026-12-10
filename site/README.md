# The comparison site

**Live: https://aero-glass-compare.vercel.app**

One page with every Aero glass output from 2026-12-09, each running live, over a moving background. Click a card to open the page itself. Pick a second one under *Compare with* to see two side by side. *Blind* hides the names and shuffles the order.

## Backgrounds

| Name | What it is | Made with |
|---|---|---|
| Aero bubbles | The benchmark wallpaper drifting slowly, with glass bubbles rising over it. A 6 s seamless loop. | Blender 5.1 (Cycles, OptiX) on the box: [`tools/bubbles.py`](tools/bubbles.py) |
| Earth from the ISS | NASA's "Earth Views from the ISS – No Music" (NHQ_2020_1221), 28:00–28:56 at 8× speed, cropped to 3:2, crossfaded into a 6 s loop. NASA footage is in the public domain. | ffmpeg: [`tools/make_bg.sh`](tools/make_bg.sh) |
| Checkerboard | The benchmark's checkerboard (24 px squares), scrolling diagonally one period per loop. | numpy + ffmpeg: [`tools/make_bg.sh`](tools/make_bg.sh) |
| Your own GIF or video | Any GIF or video file you pick or drop on the page, or a link to one. It stays in your browser. | — |

Apple's Aerial screensavers are Apple's footage, so they aren't hosted here. A copy you have yourself works through *Your own GIF or video*.

## How a page gets a moving background

The pages' own code isn't changed. The build copies each output into `o/<id>/` and puts one script, [`src/motion.js`](src/motion.js), first in its `<head>`. It does nothing until a background is chosen. Then:

- **WebGL pages.** It records which texture the page uploaded the wallpaper into. Each video frame is written into that texture, at the same size and with the same unpack settings, and mipmaps are rebuilt when the page uses them. The page's own later uploads of the wallpaper, and any `drawImage` of the wallpaper into its own 2D canvases, get the current frame instead.
- **Redraw.** Every page here draws only on demand, so the script asks it to redraw. It tries these in order until the page draws: replaying the last animation-frame callback that drew, a `resize` event, then synthetic `ResizeObserver` entries. Three pages need a nudge set by hand in [`tools/build_site.py`](tools/build_site.py):
  - Round 2 GPT, both attempts: it redraws only when a nav item is clicked.
  - Antigravity prompt 2: it rebuilds its blur only from its background setting.
  - Claude own-model prompt 2: it rebuilds its blurred background only when the canvas size changes.

  The next frame waits until the page has drawn, so a page that debounces `resize` still moves.
- **CSS pages and CSS fallbacks.** `background-image` layers, `<img>` and SVG `<image>` that show the wallpaper get the frame as a blob URL.

Two pages can't move. The first `codex exec` run never wrote its `app.js`, and the first Gemini web download crashes on load. They are shown as they are.

## Folders

- `src/`: the site as served, minus the generated parts.
  - `index.html`: the comparison page.
  - `motion.js`: the background script.
  - `bg/`: the background loops, as WebM and MP4, with posters.
  - `ref/`: the reference mockup.
  - `previews/`: the card previews, a 6 s loop per output and background as MP4 (H.264) and WebM (VP9), plus a still of each page as built.
- `tools/`: the scripts that make everything.
  - `build_site.py` copies each output, keeping only the files its page loads (from `crawl.json`), its code and its assets, then injects the script.
  - `crawl.mjs` records which files each page loads.
  - `capture.mjs` captures 72 frames per output and background with SwiftShader.
  - `encode.py` makes the previews, the GIFs in [`../demo/`](../demo/) and the README grid GIF. `gen_demo_readme.py` writes the gallery page in `demo/`.
  - The checks:
    - `motiontest.mjs` and `diffs.py` seek two frames and measure how much of the page, and of the glass, changes.
    - `livetest.mjs` does the same during normal playback.
    - `pagetest.mjs`, `gridshot.mjs` and `owntest.mjs` cover the comparison page, the card grid, and a background of your own.
  - `serve.py` is a static server with byte ranges, which videos need to seek.

## Rebuild and deploy

From the repo root, with Playwright installed somewhere (`PLAYWRIGHT_FROM` points at any file inside that project):

```sh
python3 -m http.server 8931 --bind 127.0.0.1 &                      # serves the repo for the crawl
PLAYWRIGHT_FROM=/path/to/project/package.json node site/tools/crawl.mjs site/tools/manifest.json http://127.0.0.1:8931/ site/tools/crawl.json
rm -rf /tmp/aero-glass-compare && cp -R site/src /tmp/aero-glass-compare
python3 -I site/tools/build_site.py . site/tools/manifest.json site/tools/crawl.json /tmp/aero-glass-compare "<snapshot time>"
cd /tmp/aero-glass-compare && vercel deploy --prod
```

Previews and GIFs come from frames captured with `capture.mjs` (set `CHROME` to a Chromium binary if Playwright's own isn't installed), then `encode.py`.

The frames for 2026-12-10 were captured on a Linux box with two renderers:
- **SwiftShader (CPU):** the first-pass pages, all of round 1, and round 2's two Gemini attempts. Attempt 1 was captured before the switch to the GPU. Attempt 2 lost its WebGL context under ANGLE/Vulkan, so it stayed on SwiftShader.
- **NVIDIA RTX 3090 Ti through ANGLE/Vulkan** (`GPU_ARGS`, see `capture.mjs`): the rest. Round 2 Gemini's heaviest page took 18 s per background on the GPU against about 6 minutes on SwiftShader, on a busy box.

The first `codex exec` page never finishes loading in headless Chromium, so its GIF is its still image.
