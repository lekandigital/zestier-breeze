# tools/shoot.mjs

The benchmark's browser tool. It serves this folder on `127.0.0.1`, opens `index.html` in the pinned Chromium (159.0.8154.6, new headless mode, GPU WebGL through ANGLE Metal) and saves a PNG.

```sh
node tools/shoot.mjs                                # shots/shot-<time>.png at 1535x1024, DPR 1
node tools/shoot.mjs --out shots/pill.png --pill    # also writes shots/pill-pill.png (1024x162)
node tools/shoot.mjs --query bg=checker --pill      # checkerboard instead of the wallpaper
node tools/shoot.mjs --query glass=css              # forced CSS fallback
node tools/shoot.mjs --no-webgl                     # Chromium with WebGL turned off
node tools/shoot.mjs --width 1200 --height 800      # another viewport size
```

- It waits for `window.benchReady === true` for up to 8 s. Without it, it waits 2 s after load. `--wait <ms>` adds more time.
- `--pill` crops the element with `data-bench="search-pill"`, framed like `reference/reference-pill.png`: the pill's outer edge spans x 33–988 and y 22–134 of 1024 × 162. It then enlarges the crop to 1024 × 162.
- Requests to anything other than the local server are blocked and listed in the output, along with console errors and page errors.
- The output is JSON: the URL, viewport, Chromium version, whether `benchReady` was seen, the timing, the pill box and the logs.
