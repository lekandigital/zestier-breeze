# Aero glass music player demo

Use **plain HTML, CSS, and vanilla JavaScript, with Three.js encouraged for the glass**. Start with the playback buttons. Their thin black outline, bright inner rim, and directional highlights are easier to judge in isolation. Then reuse the material across the full mockup, with smokier glass for the main panel and the lyrics panel.

## Your brief

Work in a fresh folder on my Ubuntu box (see **The box** below) with both reference images, the clean wallpaper, the album cover, and a locally pinned copy of Three.js `0.180.0`. Keep previous lab implementations out of it. [Full reference](/Users/lekan/Dev/music-player-glass-lab/public/reference.png) · [Playback buttons](/Users/lekan/Dev/music-player-glass-lab/public/reference-images/playback-buttons.png) · [Clean wallpaper](/Users/lekan/Dev/music-player-glass-lab/public/background.png) · [Album cover](/Users/lekan/Dev/music-player-glass-lab/public/album-cover.png)

> Build a standalone browser demo of the supplied Aero glass music player mockup. Start with the playback buttons, then apply the same glass system to the full 1920 × 1080 layout. Keep the text and controls in HTML. Use the supplied wallpaper as the shared background, the supplied album cover as the cover, and both reference images as visual targets only. Use only the lyric lines you can see in the picture, and don't look up or add more of the song. Three.js is encouraged for live refraction. Aim for smoky blue panels, a thin black outline with a bright inner rim, directional highlights, and visible bending of the wallpaper near the bevel. Include a CSS fallback and a way to swap the wallpaper for the supplied checkerboard.
>
> <persistence>
> - You are an agent: keep going until your demo looks exactly like the reference images before you end your turn and hand back.
> - Work in a loop. Screenshot your page on the box at 1920 × 1080 and DPR 2, compare it side by side with the references (the whole frame, and the playback buttons at the size of the button reference), fix the biggest difference you can see, and screenshot again. Repeat.
> - Only end your turn when you are sure a careful side-by-side comparison shows no visible difference left. "Close", "good enough" and "a working first version" are not done.
> - Never stop or hand back because you hit a problem or are unsure. Work out the most reasonable fix, note the assumption, and keep going.
> </persistence>

The Three.js approach I’d favor is **one canvas that samples the wallpaper texture**. Use the rounded edge of each panel to control how far the shader shifts the wallpaper sample, leaving the center mostly clear. Layer the HTML controls above it so the icons and text stay sharp. CSS `backdrop-filter`, gradients, and inset highlights make a good fallback and visual comparison. Beyond that, use any tool you can think of, and run it on the box. You can also download and install anything you want: apps, packages, Blender add-ons, 3D models, textures, fonts, anything. Blender on the box's GPU can light a beveled capsule over a checkerboard, or bake normal, thickness and highlight maps for the page to load. Python or ImageMagick can measure your screenshots against the references and diff them. The result must still be a browser page, and the reference images stay visual targets only: never put their pixels in the page. [Three.js shader docs](https://threejs.org/docs/pages/ShaderMaterial.html) · [CSS backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter)

## Check your work

- **Screenshots.** Take them on the box with one Chromium build at 1920 × 1080 and DPR 2. Crop the rendered playback buttons from the full frame (1020 × 300 at x 1050, y 1730) to compare them side by side with the button reference. Check the checkerboard version and the forced CSS fallback too.
- **Priorities.** Button fidelity matters most (40%), then the full layout and panel materials (25%), live refraction (20%), and working playback controls, resizing, and fallback (15%). On the checkerboard, grid lines should visibly bend near the rim while the icons stay sharp.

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
  - `~/music-player-glass-lab/public/reference.png`: the full mockup (3840 × 2160, which is 1920 × 1080 at device scale 2)
  - `~/music-player-glass-lab/public/reference-images/playback-buttons.png`: the playback buttons, cropped from the mockup at x 1050, y 1730 (1020 × 300)
  - `~/music-player-glass-lab/public/background.png`: the clean wallpaper, already lined up with the mockup
  - `~/music-player-glass-lab/public/album-cover.png`: the album cover without its glass rim, from x 588, y 189 in the mockup (647 × 651)
- **Your folder.** Work only in a new folder, `~/music-player-box-<model>-<YYYYMMDD-HHMM>/`. The box's disk has about 50 GB free. Download whatever you need, but check `df -h ~` before anything large and leave at least 20 GB free.
- **Sharing the box.** Other services and agents run on the box.
  - Don't stop, restart or kill anything you didn't start.
  - Don't use `sudo`, and don't change anything system-wide.
  - Run `gpu-claim` before a GPU render and `gpu-release` after it.
- **Seeing your screenshots.** If you're on the Mac, copy them back with `scp` and look at them there.
- **When you finish,** give the box path of your final page.
