# Aero glass Spotify demo

Use **plain HTML, CSS, and vanilla JavaScript, with Three.js encouraged for the glass**. Start with the player bar at the bottom. Its wet blue-green glass, thin double rim, and bright sparkles are easier to judge in isolation. Then reuse the material across the full mockup, with clearer glass for the sidebar and album panels and glossy glass for the round buttons.

## Your brief

Work in a fresh folder on my Ubuntu box (see **The box** below) with both reference images, the clean wallpaper, the cropped covers and photos, and a locally pinned copy of Three.js `0.180.0`. Keep previous lab implementations out of it. [Full reference](/Users/lekan/Dev/spotify-glass-lab/public/reference.jpeg) · [Player bar](/Users/lekan/Dev/spotify-glass-lab/public/reference-images/player-bar.png) · [Clean wallpaper](/Users/lekan/Dev/spotify-glass-lab/public/background.jpeg) · [Covers and photos](/Users/lekan/Dev/spotify-glass-lab/public/images/)

> Build a standalone browser demo of the supplied Aero glass Spotify mockup. Start with the player bar, then apply the same glass system to the full 1184 × 875 layout. Keep the search field, text and controls in HTML. Use the supplied wallpaper as the shared background, the supplied covers and photos where they appear, and both reference images as visual targets only. Three.js is encouraged for live refraction. Aim for clear blue panels, thin double rims, directional highlights, and visible bending of the wallpaper near the bevel. Include a CSS fallback and a way to swap the wallpaper for the supplied checkerboard.
>
> <persistence>
> - You are an agent: keep going until your demo looks exactly like the reference images before you end your turn and hand back.
> - Work in a loop. Screenshot your page on the box at 1184 × 875 and DPR 2, compare it side by side with the references (the whole frame, and the player bar at the size of the player bar reference), fix the biggest difference you can see, and screenshot again. Repeat.
> - Only end your turn when you are sure a careful side-by-side comparison shows no visible difference left. "Close", "good enough" and "a working first version" are not done.
> - Never stop or hand back because you hit a problem or are unsure. Work out the most reasonable fix, note the assumption, and keep going.
> </persistence>

The Three.js approach I’d favor is **one canvas that samples the wallpaper texture**. Use the rounded edge of each panel to control how far the shader shifts the wallpaper sample, leaving the center mostly clear. Layer the HTML controls above it so the icons and text stay sharp. CSS `backdrop-filter`, gradients, and inset highlights make a good fallback and visual comparison. Beyond that, use any tool you can think of, and run it on the box. You can also download and install anything you want: apps, packages, Blender add-ons, 3D models, textures, fonts, anything. Blender on the box's GPU can light a beveled capsule over a checkerboard, or bake normal, thickness and highlight maps for the page to load. Python or ImageMagick can measure your screenshots against the references and diff them. The result must still be a browser page, and the reference images stay visual targets only: never put their pixels in the page. [Three.js shader docs](https://threejs.org/docs/pages/ShaderMaterial.html) · [CSS backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter)

## Check your work

- **Screenshots.** Take them on the box with one Chromium build at 1184 × 875 and DPR 2. Crop the rendered player bar from the full frame (2368 × 230 at x 0, y 1520) to compare it side by side with the player bar reference. Check the checkerboard version and the forced CSS fallback too.
- **Priorities.** Player bar fidelity matters most (40%), then the full layout and panel materials (25%), live refraction (20%), and working search, playback controls, resizing, and fallback (15%). On the checkerboard, grid lines should visibly bend near the rim while the icons stay sharp.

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
  - `~/spotify-glass-lab/public/reference.jpeg`: the full mockup (2368 × 1750, which is 1184 × 875 at device scale 2)
  - `~/spotify-glass-lab/public/reference-images/player-bar.png`: the player bar, cropped from the mockup at x 0, y 1520 (2368 × 230)
  - `~/spotify-glass-lab/public/background.jpeg`: the clean wallpaper, already lined up with the mockup. It's a very close match but not an exact one, so you can retouch a copy of it where it differs.
  - `~/spotify-glass-lab/public/images/`: the album cover, playlist covers and small photos, cropped from the mockup. Their positions are in `positions.json`.
- **Your folder.** Work only in a new folder, `~/spotify-glass-box-<model>-<YYYYMMDD-HHMM>/`. The box's disk has about 50 GB free. Download whatever you need, but check `df -h ~` before anything large and leave at least 20 GB free.
- **Sharing the box.** Other services and agents run on the box.
  - Don't stop, restart or kill anything you didn't start.
  - Don't use `sudo`, and don't change anything system-wide.
  - Run `gpu-claim` before a GPU render and `gpu-release` after it.
- **Seeing your screenshots.** If you're on the Mac, copy them back with `scp` and look at them there.
- **When you finish,** give the box path of your final page.
