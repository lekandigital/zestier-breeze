i want to see if you could reproduce it. what would be the best way for you to reproduce it, encouraging 3js for glass like style and transparency, just html, maybe blender somehow

Do the work on my Ubuntu box, not on this Mac (details below). Use any tool you can think of to get there, and run it on the box: Blender on the box's GPU, Python or ImageMagick to measure and diff, headless Chrome, your own scripts, anything. You can also download and install anything you want: apps, packages, Blender add-ons, 3D models, textures, fonts, anything. Blender renders or baked maps can go into the page. It still has to be a browser page, though, and the reference images are only targets: don't put them in the page.

Whatever you suggest, keep going until your page looks exactly like the reference before you end your turn: screenshot it on the box, compare it side by side with the reference, fix the biggest difference, and repeat. Only stop when you are sure no visible difference is left. "Close" or "good enough" is not done, and never stop or hand back because you are unsure: pick the most reasonable fix and keep going.

/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png
/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png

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

## For this run

- **Only write the prompt.** Don't build anything, and don't run the prompt you write.
- **Your plan is the prompt.** Write one complete, self-contained prompt for building this page. A fresh session of you, with no memory of this one, will run it exactly as you write it. Include everything it needs: the goal, the approach you recommend, how to check the result, the reference paths, the box details above, the permission to download and install anything, the rule against putting the reference images in the page, and the instruction to keep going until the page matches.
- **Don't ask me questions.** Make reasonable assumptions and list them in the prompt.
- **This is a fresh try.** Don't open earlier attempts, and tell the next session not to either. On the box they are `~/aero-glass-benchmark`, `~/aero-glass-mirrors`, `~/aero-glass-benchmark-persist-2026-12-09`, `~/aero-glass-demo-2026-12-10`, `~/aero-glass-repro`, `~/aero-glass-repro-box`, `~/aero-tools`, and everything in `~/aero-twitter-glass-lab` except the files listed above. Online they are the `lekandigital/aero-*` GitHub repos and their sites.
