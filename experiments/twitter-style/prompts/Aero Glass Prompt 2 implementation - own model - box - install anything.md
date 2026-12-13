# Aero glass demo

Use **plain HTML, CSS, and vanilla JavaScript, with Three.js encouraged for the glass**. Start with the search pill. Its clear center, thin double rim, and asymmetric highlights are easier to judge in isolation. Then reuse the material across the full mockup, with clearer glass for the navigation and milkier glass for the content panels.

## Your brief

Work in a fresh folder on my Ubuntu box (see **The box** below) with both reference images, the repo’s clean wallpaper, and a locally pinned copy of Three.js `0.180.0`. Keep previous lab implementations out of it. [Full reference](/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png) · [Search pill](/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png) · [Clean wallpaper](/Users/lekan/Dev/aero-twitter-glass-lab/public/aero-bg.png)

> Build a standalone browser demo of the supplied Aero glass mockup. Start with the search pill, then apply the same glass system to the full 1535 × 1024 layout. Keep the search field and controls in HTML. Use the supplied wallpaper as the shared background and both reference images as visual targets only. Three.js is encouraged for live refraction. Aim for a clear blue center, thin double rim, directional highlights, and visible bending of the wallpaper near the bevel. Include a CSS fallback and a way to swap the wallpaper for the supplied checkerboard.
>
> <persistence>
> - You are an agent: keep going until your demo looks exactly like the reference images before you end your turn and hand back.
> - Work in a loop. Screenshot your page on the box at 1535 × 1024, compare it side by side with the references (the whole frame, and the pill enlarged to the size of the pill reference), fix the biggest difference you can see, and screenshot again. Repeat.
> - Only end your turn when you are sure a careful side-by-side comparison shows no visible difference left. "Close", "good enough" and "a working first version" are not done.
> - Never stop or hand back because you hit a problem or are unsure. Work out the most reasonable fix, note the assumption, and keep going.
> </persistence>

The Three.js approach I’d favor is **one canvas that samples the wallpaper texture**. Use the rounded edge of each panel to control how far the shader shifts the wallpaper sample, leaving the center mostly clear. Layer the HTML controls above it so the magnifier and text stay sharp. CSS `backdrop-filter`, gradients, and inset highlights make a good fallback and visual comparison. Beyond that, use any tool you can think of, and run it on the box. You can also download and install anything you want: apps, packages, Blender add-ons, 3D models, textures, fonts, anything. Blender on the box's GPU can light a beveled capsule over a checkerboard, or bake normal, thickness and highlight maps for the page to load. Python or ImageMagick can measure your screenshots against the references and diff them. The result must still be a browser page, and the reference images stay visual targets only: never put their pixels in the page. [Three.js shader docs](https://threejs.org/docs/pages/ShaderMaterial.html) · [CSS backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter)

## Check your work

- **Screenshots.** Take them on the box with one Chromium build at 1535 × 1024 and DPR 1. Crop the rendered pill from the full frame and enlarge it to 1024 × 162 to compare it side by side with the pill reference. Check the checkerboard version and the forced CSS fallback too.
- **Priorities.** Pill fidelity matters most (40%), then the full layout and panel materials (25%), live refraction (20%), and keyboard search, resizing, and fallback (15%). On the checkerboard, grid lines should visibly bend near the rim while the search icon stays sharp.

## The box

- **Getting there.** From the Mac, `ssh box` logs you in with no password (user `o`, home `/home/o`). Copy files with `scp` or `rsync` using `box:<path>`. If `hostname` already says `o-MacPro`, you're on the box.
- **Setup.** SSH commands don't load a login profile, so start each one with `export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH`.
- **Hardware.** Ubuntu 22.04, 32 CPU cores, 94 GB of RAM and an NVIDIA RTX 3090 Ti with 24 GB of memory. There's no display, so run Blender with `-b` and browsers headless. Headless Chromium uses the RTX for WebGL.
- **Tools already there:**
  - Blender 5.1.2 (`blender`). Cycles can render on the RTX with OptiX or CUDA.
  - Node 22 and Python 3.10.
  - ffmpeg and ImageMagick (`convert`).
  - `google-chrome-stable`, plus Playwright's Chromium builds in `~/.cache/ms-playwright`.

  Download and install anything else you need inside your own folder, for example a Python venv, `npm install` or a downloaded binary.
- **The references on the box.** These are the same files as on the Mac. Read them, but don't change anything in that folder:
  - `~/aero-twitter-glass-lab/public/reference.png`: the full mockup
  - `~/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png`: the search pill
  - `~/aero-twitter-glass-lab/public/aero-bg.png`: the clean wallpaper
- **Your folder.** Work only in a new folder, `~/aero-glass-box-<model>-<YYYYMMDD-HHMM>/`. The box's disk has about 67 GB free. Download whatever you need, but check `df -h ~` before anything large and leave at least 20 GB free.
- **Sharing the box.** Other services and agents run on the box.
  - Don't stop, restart or kill anything you didn't start.
  - Don't use `sudo`, and don't change anything system-wide.
  - Run `gpu-claim` before a GPU render and `gpu-release` after it.
- **Seeing your screenshots.** If you're on the Mac, copy them back with `scp` and look at them there.
- **When you finish,** give the box path of your final page.
