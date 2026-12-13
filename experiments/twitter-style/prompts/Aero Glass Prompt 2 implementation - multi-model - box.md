# Aero glass model benchmark

Use **plain HTML, CSS, and vanilla JavaScript, with Three.js encouraged for the glass**. Start with the search pill. Its clear center, thin double rim, and asymmetric highlights are easier to judge in isolation. Then reuse the material across the full mockup, with clearer glass for the navigation and milkier glass for the content panels.

## Give each model the same brief

Start each model in a fresh folder on my Ubuntu box (see **The box** below) with both reference images, the repo’s clean wallpaper, and a locally pinned copy of Three.js `0.180.0`. Give them the same box, the same tools and the same browser, and keep previous lab implementations out of the starting folders. [Full reference](/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png) · [Search pill](/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png) · [Clean wallpaper](/Users/lekan/Dev/aero-twitter-glass-lab/public/aero-bg.png)

> Build a standalone browser demo of the supplied Aero glass mockup. Start with the search pill, then apply the same glass system to the full 1535 × 1024 layout. Keep the search field and controls in HTML. Use the supplied wallpaper as the shared background and both reference images as visual targets only. Three.js is encouraged for live refraction. Aim for a clear blue center, thin double rim, directional highlights, and visible bending of the wallpaper near the bevel. Include a CSS fallback and a way to swap the wallpaper for the supplied checkerboard.
>
> <persistence>
> - You are an agent: keep going until your demo looks exactly like the reference images before you end your turn and hand back.
> - Work in a loop. Screenshot your page on the box at 1535 × 1024, compare it side by side with the references (the whole frame, and the pill enlarged to the size of the pill reference), fix the biggest difference you can see, and screenshot again. Repeat.
> - Only end your turn when you are sure a careful side-by-side comparison shows no visible difference left. "Close", "good enough" and "a working first version" are not done.
> - Never stop or hand back because you hit a problem or are unsure. Work out the most reasonable fix, note the assumption, and keep going.
> </persistence>

The Three.js approach I’d favor is **one canvas that samples the wallpaper texture**. Use the rounded edge of each panel to control how far the shader shifts the wallpaper sample, leaving the center mostly clear. Layer the HTML controls above it so the magnifier and text stay sharp. CSS `backdrop-filter`, gradients, and inset highlights make a good fallback and visual comparison. Beyond that, each model may use any tool it can think of, run on the box. Blender on the box's GPU can light a beveled capsule over a checkerboard, or bake normal, thickness and highlight maps for the page to load. Python or ImageMagick can measure screenshots against the references and diff them. The result must still be a browser page, and the reference images stay visual targets only: no model may put their pixels in its page. Anything a model makes this way, such as baked maps or renders, counts as part of its run. [Three.js shader docs](https://threejs.org/docs/pages/ShaderMaterial.html) · [CSS backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter)

## Run and score

- **Lineup.** Use Claude Fable 5.2 Max unless your runner offers the exact Fable 5.6 version you meant. Anthropic publicly lists Fable 5.2. Use Gemini 4 Carbon High for Google’s entry and GPT‑6.2 Sol Ultra where that reasoning level is available. Record the actual model, reasoning setting, and runner for each result. [Anthropic](https://www.anthropic.com/claude/fable) · [Google](https://antigravity.google/docs/models/) · [OpenAI](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex)
- **Captures.** Save the first attempt and one screenshot-assisted revision for each model. Use the same Chromium build on the box at 1535 × 1024 and DPR 1. Crop the rendered pill from the full frame and enlarge it to 1024 × 162 for side-by-side review. Capture the shared checkerboard version and the forced CSS fallback too.
- **Blind scoring.** Give 40% to pill fidelity, 25% to the full layout and panel materials, 20% to live refraction, and 15% to keyboard search, resizing, and fallback. On the checkerboard, look for grid lines that visibly bend near the rim while the search icon stays sharp.

## The box

- **Getting there.** From the Mac, `ssh box` logs in with no password (user `o`, home `/home/o`). Copy files with `scp` or `rsync` using `box:<path>`. If `hostname` already says `o-MacPro`, you're on the box.
- **Setup.** SSH commands don't load a login profile, so start each one with `export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH`.
- **Hardware.** Ubuntu 22.04, 32 CPU cores, 94 GB of RAM and an NVIDIA RTX 3090 Ti with 24 GB of memory. There's no display, so run Blender with `-b` and browsers headless. Headless Chromium uses the RTX for WebGL.
- **Tools already there:**
  - Blender 5.1.2 (`blender`). Cycles can render on the RTX with OptiX or CUDA.
  - Node 22 and Python 3.10.
  - ffmpeg and ImageMagick (`convert`).
  - `google-chrome-stable`, plus Playwright's Chromium builds in `~/.cache/ms-playwright`.

  A model can install anything else it needs inside its own folder, for example a Python venv, `npm install` or a downloaded binary.
- **The references on the box.** These are the same files as on the Mac. Models read them, but nothing in that folder changes:
  - `~/aero-twitter-glass-lab/public/reference.png`: the full mockup
  - `~/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png`: the search pill
  - `~/aero-twitter-glass-lab/public/aero-bg.png`: the clean wallpaper
- **Folders.** Each model works only in its own new folder, `~/aero-glass-box-<model>-<YYYYMMDD-HHMM>/`, and doesn't read the other models' folders. The box's disk has only about 20 GB free, so each folder stays at a few GB and nobody downloads large models or datasets.
- **Sharing the box.** Other services and agents run on the box.
  - Nobody stops, restarts or kills anything they didn't start.
  - Nobody uses `sudo` or changes anything system-wide.
  - Each model runs `gpu-claim` before a GPU render and `gpu-release` after it. If two models need the GPU at once, their renders run one after the other.
- **Seeing screenshots.** A model running on the Mac copies its screenshots back with `scp` to look at them.
- **At the end,** record the box path of each model's final page.
