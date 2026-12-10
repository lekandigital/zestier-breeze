You are one entrant in a benchmark. Your working folder is /Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3, and "this folder" in the brief below means that folder. Start shell commands with `cd /Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3 &&`, and give file tools absolute paths inside it. Ignore any memories, CLAUDE.md notes or other context about the user's other projects; they don't apply to this task. When you finish, reply with a short summary of what you built.

The brief follows. It is the full text of BRIEF.md in your folder.

# Aero glass benchmark brief

Build a standalone browser demo of the supplied Aero glass mockup. Start with the search pill, then apply the same glass system to the full 1535 × 1024 layout. Keep the search field and controls in HTML. Use the supplied wallpaper as the shared background and both reference images as visual targets only. Three.js is encouraged for live refraction. Aim for a clear blue center, thin double rim, directional highlights, and visible bending of the wallpaper near the bevel. Include a CSS fallback and a way to swap the wallpaper for the supplied checkerboard.

<persistence>
- You are an agent: keep going until your demo looks exactly like the reference images before you end your turn and hand back.
- Work in a loop. Screenshot your page at 1535 × 1024, compare it side by side with the references (the whole frame, and the pill enlarged to the size of the pill reference), fix the biggest difference you can see, and screenshot again. Repeat.
- Only end your turn when you are sure a careful side-by-side comparison shows no visible difference left. "Close", "good enough" and "a working first version" are not done.
- Never stop or hand back because you hit a problem or are unsure. Work out the most reasonable fix, note the assumption, and keep going.
</persistence>

## What's in this folder

- `reference/reference-full.png`: the full mockup, 1535 × 1024. A visual target only; don't show it in the page.
- `reference/reference-pill.png`: the search pill from that mockup, cropped and enlarged to 1024 × 162. A visual target only.
- `assets/wallpaper.png`: the clean wallpaper, 1535 × 1024. This is the shared background.
- `assets/checkerboard.png`: the supplied checkerboard, 1535 × 1024, with 16 px cells.
- `vendor/three-0.180.0/`: Three.js 0.180.0. The library is `build/three.module.js` and the addons are in `examples/jsm/`.
- `tools/shoot.mjs`: the benchmark's browser tool. See `tools/README.md`.

## Benchmark conventions (the same for every entrant)

1. Use only the files in this folder. Don't read other folders on this computer, including this folder's parent.
2. Use plain HTML, CSS and vanilla JavaScript with no build step. The entry point is `index.html` in this folder. The harness serves the folder with a plain static file server, as `python3 -m http.server` would, and opens `index.html`.
3. The page must not load anything from the network: no CDNs, web fonts or remote images. Don't install packages, search the web or generate images with AI tools. Draw anything else you need with code.
4. The harness uses two URL switches:
   - `?bg=checker` shows the supplied checkerboard instead of the wallpaper.
   - `?glass=css` forces the CSS fallback. The page must also fall back on its own when WebGL isn't available.
5. Put `data-bench="search-pill"` on the search pill's outermost element. The harness crops the pill using that element's box.
6. Optional: set `window.benchReady = true` once the first complete frame is drawn. Without it, the harness waits 2 s after load.
7. Check your work with `node tools/shoot.mjs`. It uses the pinned Chromium 159 at 1535 × 1024, DPR 1, with GPU WebGL. Use it instead of other browsers or browser automation, so that every entrant sees the same renderer.
8. When you finish, leave `NOTES.md` describing your approach, the fallback and anything unfinished.
