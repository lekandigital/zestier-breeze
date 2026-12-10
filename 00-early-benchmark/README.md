# Aero glass demo

## Reference reproduction

The reference-matching version is in `sol-ultra-demo/`. Its HTML controls sit over a live WebGL shader, with CSS glass available from the gear menu or `?renderer=css`. Use `?background=checkerboard` to see the search bevel bend the grid.

```sh
python3 -m http.server 8766 --bind 127.0.0.1 --directory sol-ultra-demo
```

Open `http://127.0.0.1:8766/`. To repeat the Chromium capture and generate the side-by-sides and difference images, run the following from this directory. The comparison script uses Pillow and NumPy.

```sh
node tools/capture.mjs sol-ultra-demo captures/reference-match/reproduced
python3 tools/compare.py captures/reference-match/reproduced captures/reference-match/reproduced
```

The [reference matching captures](captures/reference-match/) include the starting point, each visual pass, and the final full frame and enlarged search pill.

## Original benchmark demo

The standalone demo is in `demo/`. Serve it locally so the browser can load the Three.js module and its textures.

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory demo
```

Open `http://127.0.0.1:8765/`. The gear beside the search pill switches the background and renderer. You can also open `/?background=checkerboard`, `/?renderer=css`, or combine the two query parameters. Tab to the search field and press Enter to search the mockup’s navigation labels. Try “messages” or “bookmarks”.

One Three.js 0.180.0 canvas samples the wallpaper for each glass surface. Displacement peaks near the rim while the center stays clear. The navigation uses lighter tinting and the content panels add more scattering. HTML carries the controls over both renderers. Browsers without WebGL 2 switch to CSS automatically.

## Captures

| Stage | Full frame | Search pill | Checkerboard | Forced CSS |
| --- | --- | --- | --- | --- |
| Isolated pill | | [Pill study](captures/pill-study.png) | | |
| First full attempt | [Wallpaper](captures/first/wallpaper.png) | [Pill](captures/first/wallpaper-pill.png) | [Full](captures/first/checkerboard.png) · [Pill](captures/first/checkerboard-pill.png) | [Full](captures/first/css-fallback.png) · [Pill](captures/first/css-fallback-pill.png) |
| Screenshot-assisted revision | [Wallpaper](captures/revised/wallpaper.png) | [Pill](captures/revised/wallpaper-pill.png) | [Full](captures/revised/checkerboard.png) · [Pill](captures/revised/checkerboard-pill.png) | [Full](captures/revised/css-fallback.png) · [Pill](captures/revised/css-fallback-pill.png) |

The revision sharpened the pill’s opposing rim highlights and lightened the cloudier content panels. The [pill comparison](captures/pill-comparison.png) includes both attempts and both diagnostic modes. The checkerboard uses generated 24 px gray tiles because the source assets did not include a checkerboard.

Both attempts used Chromium 141.0.7390.37 at 1535 × 1024 and DPR 1. The 1024 × 162 pill crops use the same position as the close reference. [First capture manifest](captures/first/capture.json) · [Revised capture manifest](captures/revised/capture.json)

## Reproduce

From this directory, install the capture tool’s pinned dependencies and browser once.

```sh
npm --prefix tools ci
npm --prefix tools run install-browser
node tools/capture.mjs demo captures/reproduced
node tools/capture.mjs snapshots/first captures/reproduced-first
```

The capture manifest reports keyboard submission, resizing at 800 and 390 px, and automatic CSS fallback with WebGL disabled. The first attempt remains runnable in `snapshots/first/`.
