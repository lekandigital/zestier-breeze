# Spotify Aero glass demo

Open [index.html](index.html) directly in a browser. To move the demo, unpack `spotify-aero.zip` and open the copy of `index.html` inside. The page works offline. The 1184 × 875 layout scales uniformly to fit the window.

## Try it

- Press **G** to swap the wallpaper and checkerboard. Look at the edges of the player, sidebar and search field to see the grid bend. Press **C** to switch between WebGL and CSS. The oceanic profile menu has both options.
- Open `index.html?wallpaper=checkerboard`, `index.html?glass=css` or `index.html?glass=css&wallpaper=checkerboard` to start in a specific mode.
- Press **/** or click Search. Type a song, artist, album or playlist name. Choose with the arrow keys and Enter. Escape dismisses results and menus.
- Press **Space** outside a button or input to toggle playback. Click a song, use the transport controls or drag either slider. The three-dot menus offer queue and playlist actions. The album download button saves a text track list.

The opening pose holds at 0:42 with the thumb positioned as drawn in the mockup. Playing or seeking starts a local playback clock. The five visible tracks are simulated. No audio files were supplied, and the page makes no streaming or account requests. Playlist changes last for the current tab session and reset on reload.

## Implementation

The HTML, text, range inputs, buttons and inline SVG controls stay above one WebGL canvas. Three.js 0.180.0 renders the wallpaper and overlapping glass surfaces. The shader in `glass.glsl` uses rounded rectangle distances, surface normals and a tangential offset to sample the wallpaper. The bevel, reflections, droplets and highlights are procedural. Rendering runs on setup, resize, mode changes and context restoration. CSS gradients, inset shadows and backdrop filters provide the fallback when WebGL is unavailable.

The supplied covers, photos, wallpaper and checkerboard are in `assets/`. The files in `targets/` are inputs to the comparison tools only. The offline bundle uses inline texture copies to support opening a local file in Chromium. The installed dependency and lockfile pin Three.js. The site contains no CDN dependencies.

## Reproduce the checks on the box

From this folder, run the following commands. The prebuilt demo already includes the compiled shader and display lettering. Rebuilding the font is only needed after editing the hand-drawn glyph outlines in `tools/display.py`.

```bash
export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH
export npm_config_cache="$PWD/tmp/npm"
python3 -B tools/display.py
npm run build
python3 -B tools/pack.py
bash tools/capture.sh all
bash tools/capture.sh smoke
bash tools/capture.sh portable
```

The capture wrapper claims and releases the GPU for each browser run. It uses Playwright's Chromium build 1228 at DPR 2 with an 1184 × 875 viewport. The smoke test includes a deliberate WebGL failure to check automatic recovery to CSS. The portable test unpacks the ZIP in a temporary folder, disables the network, compares its initial screenshot with the local build, and exercises search and track switching.

- [Full comparison](comparisons/side.png) shows the target on the left and browser capture on the right.
- [Player comparison](comparisons/pair.png) shows the target above the 2368 × 230 crop at x = 0, y = 1520.
- [Metrics](comparisons/metrics.json) include the mean absolute RGB channel difference on a 0–255 scale and structural similarity. The [full](comparisons/heat.png) and [player](comparisons/bar-heat.png) heat maps highlight remaining differences.
- [WebGL](comparisons/full.png), [checkerboard](comparisons/checkerboard.png), [CSS](comparisons/css.png), [CSS with checkerboard](comparisons/css-checkerboard.png) and [search](comparisons/search.png) captures are saved separately.
