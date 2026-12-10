# Reproduce this image in three.js

Make `index.html` in this folder reproduce `inputs/reference.png`, a 1535 × 1024 Frutiger Aero glass mockup of a Twitter-like app, as closely as you can. Build it as live three.js glass over `background.png`, which is the same photo with the UI removed. Everything you need is in this folder: the two images, three.js 0.184.0 in `vendor/three/`, and `./check`. `./check` renders your page in Chrome on a scoring machine and scores it against the reference. It returns a summary plus `compare.png` and `crops.png` in `score/iter-N/`; look at them every time.

Rules:
- **One file.** One `index.html` with CSS and JS inline. three.js comes only through an import map to `./vendor/three/build/three.module.js` (WebGLRenderer). No network, no build step, no other libraries.
- **The plate.** Load `./background.png` at runtime and draw it 1:1 at device pixel ratio 1, with no tone mapping. The glass must be computed from it in WebGL. The scorer swaps the plate for a red/blue-swapped copy and a ±1 twin, so painted glass is marked NOT VALID.
- **No reference pixels in the page.** No loading the reference, no `data:` images, no image files, no big number arrays; don't create `assets/`. You may measure the reference however you like.
- **Still frames.** The scorer loads `index.html?still=1`: draw one deterministic frame, then set `document.documentElement.dataset.ready = '1'`. The page has 120 s, in software WebGL.
- **Budget.** 8 scored checks (`./check`), then finish with `./check --final`. Write `NOTES.md` on your approach.
- **Stay here.** Work only inside this folder. Don't search the web for this image or for other attempts. Render only through `./check`.
