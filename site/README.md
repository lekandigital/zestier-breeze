# The comparison site

**Live: https://zestier-breeze-experiments-demo.vercel.app** (the old address, aero-glass-compare.vercel.app, forwards there)

One page for comparing each original mockup with what the models built from it. The tabs at the top pick the design: the Twitter-style page, the music player or the Spotify-style page. Then:

- **Slider:** the original on the left and the result on the right, over the same background and at the same size. Drag the divider or use ← and →. Zoom with the buttons, a pinch or a double-click, then drag to move around. *Compare with* swaps the original for another version.
- **Side by side:** the same two pictures next to each other, zooming together.
- **Use it live:** the model's own page, running. Change its background, or put a second version next to it.
- **All versions:** every version of the design at once. On the Twitter-style tab you can change the background here too.

The list on the right is sorted by difference from the original: the average color difference, 0–255, between the page's screenshot and the mockup. Most of each picture is background, so a small number doesn't always mean the glass looks right. Next to it, *clearly off* is the share of pixels where some colour channel is more than 12 of 255 away from the mockup, which shows how much of the page is visibly different. *Hide names* hides the models and shuffles the order. The address remembers the version, the view and the background.

## Backgrounds

| Name | What it is | Made with |
|---|---|---|
| Aero bubbles | The benchmark wallpaper drifting slowly, with glass bubbles rising over it. A 6 s seamless loop. | Blender 5.1 (Cycles, OptiX) on the box: [`tools/bubbles.py`](tools/bubbles.py) |
| Earth from the ISS | NASA's "Earth Views from the ISS – No Music" (NHQ_2020_1221), 28:00–28:56 at 8× speed, cropped to 3:2, crossfaded into a 6 s loop. NASA footage is in the public domain. | ffmpeg: [`tools/make_bg.sh`](tools/make_bg.sh) |
| Checkerboard | The benchmark's checkerboard (24 px squares), scrolling diagonally one period per loop. | numpy + ffmpeg: [`tools/make_bg.sh`](tools/make_bg.sh) |
| 22 Aerials | Apple's screensavers from the Apple TV and the Mac, none of them space: coast, reefs, ice, desert, cities by day and night, and the Mac's pink, lime and purple capsules. Each is cut into a 6 s crossfaded loop, most sped up 2–5×. The footage is Apple's. | ffmpeg: step 5 of [`tools/make_bg.sh`](tools/make_bg.sh) |
| 8 test patterns | Bold shapes, colour tiles, rings, black and white stripes, a rainbow, neon on black, scrolling text and a nearly white page. | numpy + Pillow: [`tools/patterns.py`](tools/patterns.py) |
| Your own GIF or video | Any GIF or video file you pick or drop on the page, or a link to one. It stays in your browser. | — |

The names are in [`src/bg/list.js`](src/bg/list.js). The Aerial loops and the card previews recorded over them aren't in this repo (`.gitignore`): `make_bg.sh`, `capture.mjs` and `encode.py` rebuild them. The moving pictures in [`../demo/`](../demo/) and the main README run over the *Hawaii* one (shot H007_C003).

**One page, every background.** [`src/backgrounds.html`](src/backgrounds.html) shows one output over all of them at once. Click a tile to open the page live, then use ← and → to go through the rest.

## How a page gets a moving background

The pages' own code isn't changed. The build copies each output into `o/<id>/` and puts one script, [`src/motion.js`](src/motion.js), first in its `<head>`. It does nothing until a background is chosen. Then:

- **WebGL pages.** It records which texture the page uploaded the wallpaper into. Each video frame is written into that texture, at the same size and with the same unpack settings, and mipmaps are rebuilt when the page uses them. The page's own later uploads of the wallpaper, and any `drawImage` of the wallpaper into its own 2D canvases, get the current frame instead.
- **Redraw.** Every page here draws only on demand, so the script asks it to redraw. It tries these in order until the page draws: replaying the last animation-frame callback that drew, a `resize` event, then synthetic `ResizeObserver` entries. Some pages need a nudge set by hand in [`tools/build_site.py`](tools/build_site.py):
  - Round 2 GPT, both attempts: it redraws only when a nav item is clicked.
  - Antigravity prompt 2: it rebuilds its blur only from its background setting.
  - Claude own-model prompt 2: it rebuilds its blurred background only when the canvas size changes.

  The next frame waits until the page has drawn, so a page that debounces `resize` still moves.
- **Pages with the wallpaper built in.** GPT-6.3 Astra's page carries its images inside `index.html`, so there is no file name to go by. `build_site.py` marks it `data-embedded`, and the script then takes its large colourful embedded image as the wallpaper.
- **Pages with their own background function.** GPT-6.3 Astra's prompt 1 page has `setAeroBackground()`, so the script hands it the video (`data-hook`).
- **Pages that blur the wallpaper once.** The music player from prompt 2 makes its frosted glass from a small blurred copy of the wallpaper when it loads. The script refreshes those copies too (`data-frost`).
- **CSS pages and CSS fallbacks.** `background-image` layers, `<img>` and SVG `<image>` that show the wallpaper get the frame as a blob URL.

Two pages can't move. The first `codex exec` run never wrote its `app.js`, and the first Gemini web download crashes on load. They are shown as they are.

## Folders

- `src/`: the site as served, minus the generated parts.
  - `index.html`: the comparison page.
  - `backgrounds.html`: one page over every background.
  - `motion.js`: the background script.
  - `bg/`: the background loops, as WebM and MP4, with posters.
  - `ref/`: each original mockup and its background.
  - `shots/`: a full-size screenshot of each page as built, for the slider, and a small one for the lists.
  - `previews/`: the card previews, a 6 s loop per output and background as MP4 (H.264) and WebM (VP9), plus a still of each page as built.
- `tools/`: the scripts that make everything.
  - `build_site.py` copies each output, keeping only the files its page loads (from `crawl.json`), its code and its assets, then injects the script.
  - `crawl.mjs` records which files each page loads.
  - `designs.json` lists the designs and `manifest.json` the versions. `stills.mjs` takes each page's full-size screenshot, and `stills.py` turns them into `src/shots/` and measures the differences (`diffs.json`) and the share of pixels clearly off (`offs.json`).
  - `capture.mjs` captures 72 frames per output and background with SwiftShader, or on the GPU with `GPU_ARGS`. With `DESIGNS` pointing at `designs.json`, each page opens at its design's own size and pixel ratio. 
  - `encode.py` makes the card previews. `readme_media.py` makes the full-size pictures in [`../demo/`](../demo/) as animated AVIF (full colour, unlike GIF, and smooth on the glass's soft gradients, where WebP shows 8-pixel blocks): each result moving, the sweeps between each original and its closest result, and one page over every background. `gen_demo_readme.py` writes the gallery page there.
  - The checks:
    - `motiontest.mjs` and `diffs.py` seek two frames and measure how much of the page, and of the glass, changes.
    - `livetest.mjs` does the same during normal playback.
    - `pagetest.mjs`, `gridshot.mjs` and `owntest.mjs` were written for the first version of the comparison page and don't fit the current one.
  - `serve.py` is a static server with byte ranges, which videos need to seek.

## The public copy

Vercel takes at most 100 MB from the command line, and the full build is over 400 MB with every moving preview. [`tools/make_public_copy.sh`](tools/make_public_copy.sh) makes a copy of about 90 MB without changing any page:

- The background loops are re-encoded smaller, and only as MP4.
- Moving previews are kept for the *Hawaii* background and for the page on `backgrounds.html`. The other cards show a still and open the page live.
- Files the pages never load (build sources, earlier copies, notes) are left out.
- A file several pages share, such as the wallpaper or three.js, is stored once in `/_s/` and `vercel.json` rewrites each page's own address for it there.

## Rebuild and deploy

From the repo root, with Playwright installed somewhere (`PLAYWRIGHT_FROM` points at any file inside that project):

```sh
python3 -m http.server 8931 --bind 127.0.0.1 &                      # serves the repo for the crawl
PLAYWRIGHT_FROM=/path/to/project/package.json node site/tools/crawl.mjs site/tools/manifest.json http://127.0.0.1:8931/ site/tools/crawl.json
rm -rf /tmp/zb-site && cp -R site/src /tmp/zb-site
python3 -I site/tools/build_site.py . site/tools/manifest.json site/tools/crawl.json /tmp/zb-site "<snapshot time>"
site/tools/make_public_copy.sh /tmp/zb-site /tmp/zb-public                  # fits it under Vercel's 100 MB
cd /tmp/zb-public && vercel deploy --prod
```

For a new version, add it to `manifest.json`, crawl it, build once, take its screenshot with `stills.mjs`, run `stills.py`, and build again.

The screenshots for the slider were taken on 2026-12-12 in Chrome on an Apple M5 Mac, and those of the two 13 December results the next day the same way.

Previews and the README pictures come from frames captured with `capture.mjs` (set `CHROME` to a Chromium binary if Playwright's own isn't installed), then `encode.py` and `readme_media.py`.

The frames for 2026-12-10 were captured on a Linux box with two renderers:
- **SwiftShader (CPU):** the first-pass pages, all of round 1, and round 2's two Gemini attempts. Attempt 1 was captured before the switch to the GPU. Attempt 2 lost its WebGL context under ANGLE/Vulkan, so it stayed on SwiftShader.
- **NVIDIA RTX 3090 Ti through ANGLE/Vulkan** (`GPU_ARGS`, see `capture.mjs`): the rest. Round 2 Gemini's heaviest page took 18 s per background on the GPU against about 6 minutes on SwiftShader, on a busy box.

The first `codex exec` page never finishes loading in headless Chromium, so its picture is a still.

The README pictures were captured on 2026-12-12 (11:22 PM US Eastern) over the Hawaii aerial from the current build, each page at its design's own size, the music player and Spotify pages at 2×: Round 2 Gemini's attempt 2 on SwiftShader, the rest on the RTX.
