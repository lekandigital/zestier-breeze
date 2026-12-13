i want to see if a frontier could reproduce it. what would be the best way to reproduce it, encouraging 3js for glass like style and transparency, just html, maybe blender somehow

Each model does its work on my Ubuntu box, not on this Mac, in its own folder there (details below). If a model's runner is on the Mac, the model works over `ssh box`. Each model may use any tool it can think of, run on the box: Blender on the box's GPU, Python or ImageMagick to measure and diff, headless Chrome, its own scripts, anything. Blender renders or baked maps can go into the page. The result still has to be a browser page, though, and the reference images are only targets: no model puts them in its page.

Whatever you suggest, each model keeps going until its page looks exactly like the reference before it ends its turn: it screenshots the page on the box, compares it side by side with the reference, fixes the biggest difference, and repeats. It only stops when it is sure no visible difference is left. "Close" or "good enough" is not done, and it never stops or hands back because it is unsure: it picks the most reasonable fix and keeps going.

/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png
/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png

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
