# Aero glass player

Open `index.html` directly in Chromium. The demo is self-contained and works offline.
For the reference view, use a 1920 × 1080 viewport at device scale 2. Other sizes fit the same composition to the window.

## Controls

| Action | Input |
| --- | --- |
| Swap between the mountain photo and checkerboard | **C** |
| Move the checkerboard behind the glass | Drag outside the buttons and playlist |
| Switch between WebGL and CSS glass | **G** |
| Pause or resume | Center button or Space |
| Seek | Drag the timeline, or use the left and right arrows |
| Show or hide the lyrics | Microphone |
| Change tracks | Click a row or a skip button |
| Shuffle or repeat the current track | Outer transport buttons |

You can also load `index.html?wallpaper=checkerboard`, `index.html?glass=css`, or combine the options with `&`.

Playback is simulated. The initial view holds track 12 at 0:54 with the pause glyph and progress fill from the mockup. Press pause and then play to start the clock. Seeking or selecting another row also starts it from the initial view. No audio was supplied.

Only the visible lyric excerpt is included, and the first two track names are partly hidden in the reference. The leading ellipsis on track 9 stands for the missing text. No lyric timing is inferred.

## Rendering

One Three.js 0.180.0 WebGL canvas renders the wallpaper and glass. Signed distances to the panel edges control refraction, shadows, outlines and the inner highlights. The checkerboard reduces the frosting to make displacement visible. HTML provides the text, cover, range input and buttons. Inline SVGs use original vector paths and procedural relief masks. The font is a local adaptation of Nunito. The OFL and Three.js licenses are included.

The files in `references/` are visual targets for comparison only. The page never requests them. Local file mode uses `vendor/file-textures.js`, containing only the supplied wallpaper and checkerboard, so Chromium can upload them to WebGL. HTTP mode reads the two PNGs directly.

## Verification on the box

The final captures and test results are in `captures/`. The side-by-side comparisons place the supplied target on the left. The button comparison uses the exact 1020 × 300 crop at (1050, 1730) from the complete frame.

Run these commands from this folder to repeat the checks with the installed Python Playwright and Chromium build.

```bash
export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH
(
  set -e
  gpu-claim aero-player-tests
  trap gpu-release EXIT
  python3 work/test.py
  python3 work/capture.py final 'checkerboard?wallpaper=checkerboard' 'css?glass=css' 'checkerboard-css?glass=css&wallpaper=checkerboard'
)
```

No build is required to use the demo. To recreate the vendored files from the pinned packages and local images, run the following.

```bash
npm ci
node_modules/.bin/esbuild work/three.js --bundle --minify --format=iife --global-name=THREE --outfile=vendor/three-0.180.0.js
python3 work/offline.py
```
