# Aero glass demo

A standalone browser build of the Aero glass mockup in `reference/`: plain HTML, CSS and vanilla JavaScript, with
live refraction drawn by Three.js 0.180.0 (vendored in `vendor/`, loaded only when WebGL works). Nothing is fetched
from the network.

- `index.html`: the full 1535 × 1024 layout (sidebar, composer, feed, right column, account card, search pill, gear).
- `pill.html`: the search pill on its own, the first milestone.

## Open it

Double-click `serve.command` (or run `./serve.command`). It serves this folder on `127.0.0.1` and opens the page.
Module scripts and WebGL textures do not load from `file://`; opening `index.html` directly shows the CSS fallback.

| Switch | What it does |
|---|---|
| `?bg=checker` | the supplied checkerboard instead of the wallpaper: rims bend the grid, icons stay sharp |
| `?glass=css` | the CSS fallback (no WebGL): the same materials as `backdrop-filter` layers, without refraction |
| `?theme=dark` | the dark variant (the default, light, matches the reference) |

The gear opens a settings menu with the same three choices as links.

Keyboard: the search field is the first stop for Tab, and `/` also focuses it (from anywhere except another
field). Enter opens a results popover (the URL does not change, focus stays in the field); Esc closes it and a
second Esc clears the field. In the settings menu, Esc closes it and returns focus to the gear.

The layout reflows for windows from about 1135 × 744 up to 1760 × 1200 (beyond that it stops growing) and is
pixel-exact at 1535 × 1024. Nothing is scaled: columns stretch or shrink and rows spread or tighten. On smaller
windows the composer's toolbar icons leave one by one before the globe chip reaches them, and the feed and the
right column cut their last rows at the panel's edge, as a scrolling list would.

## How it works

- `js/glass-renderer.js`: one WebGL2 canvas under the HTML. It draws the wallpaper plate (with the reference's
  depth of field), then one quad per `[data-glass]` element in DOM order. Each quad refracts the plate through a
  circular bevel (Snell's law), applies its material's body, haze, rim lines and glows, and draws the flare,
  corner light and glints. It renders on demand: on resize, layout change or theme switch, never in a loop.
- `js/materials.js`: every surface's material as plain numbers. Most blocks are written by the fitters in
  `tools/`, which match each surface to the reference by least squares. No reference pixels ship in the page.
- `css/aero.css`: the layout, the CSS fallback (generated from the same materials by `tools/css_glass.py`), the
  popovers and the icons' placement. Icons are inline SVG symbols in `index.html`, their shapes fitted to the
  reference's ink by `tools/fit_glyph.py`.
- `js/boot.js` reads the switches before first paint; `js/main.js` checks for WebGL and loads the renderer;
  `js/search.js` handles the search field, results and settings.

## Tools (for working on it, not needed to view it)

`tools/README.md` covers `shoot.mjs` (the pinned headless Chromium used for every screenshot). The loop is
`tools/loop.sh NN "note"`: it shoots the wallpaper, checker and CSS modes, checks that the logs are empty and writes
comparison sheets to `loop/iter-NN/`. `tools/check_keys.mjs` checks `/`, Esc and the settings focus in the same
browser. `PROGRESS.md` has the history and `NOTES.md` the findings and known limits.

`checks/final/` holds the benchmark harness's capture of this build (run in place from the benchmark folder):
every mode at 1535 × 1024, a fresh load at 1280 × 800, the keyboard steps and the resize round trip, with
`metrics.json` (console, WebGL contexts, timings).
