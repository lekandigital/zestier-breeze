i want to see if you could reproduce it. what would be the best way for you to reproduce it, encouraging 3js for glass like style and transparency, just html, maybe blender somehow

Do the work on my Ubuntu box, not on this Mac (details below). Use any tool you can think of to get there, and run it on the box: Blender on the box's GPU, Python or ImageMagick to measure and diff, headless Chrome, your own scripts, anything. You can also download and install anything you want: apps, packages, Blender add-ons, 3D models, textures, fonts, anything. Blender renders or baked maps can go into the page. It still has to be a browser page, though, and the reference images are only targets: don't put them in the page. The clean wallpaper and the cropped covers and photos are separate files made for the page, so do use those.

It also has to be a working page that looks exactly like the reference, not a picture of one (see **The page has to work**).

Whatever you suggest, keep going until your page looks exactly like the reference and everything on it works before you end your turn: screenshot it on the box, compare it side by side with the reference, fix the biggest difference, and repeat. Click through every control as well. Only stop when you are sure no visible difference is left and every control works. "Close" or "good enough" is not done, and never stop or hand back because you are unsure: pick the most reasonable fix and keep going.

/Users/lekan/Dev/spotify-glass-lab/public/reference.jpeg
/Users/lekan/Dev/spotify-glass-lab/public/reference-images/player-bar.png

## The page has to work

It has to look exactly like the reference **and** be a working page. Neither one is optional, and you can't trade one for the other.

- **Everything that looks clickable works.** Use real HTML controls, lined up exactly with the artwork. Nothing in the interface may be just a picture.
  - **Search:** typing, a visible cursor, Enter to submit and Escape to clear.
  - **Top bar:** back and forward, Upgrade, the bell, the profile menu and the window buttons each respond.
  - **Sidebar:** Home, Search and Your Library can be selected, and the highlight moves to them. The playlists scroll, and clicking one opens it.
  - **Album:** the green button plays the album. The plus, download and "..." buttons each do their job.
  - **Song list:** it scrolls, and clicking a song plays it. The highlight and the player bar follow.
  - **Player bar:** play and pause, previous and next, shuffle and repeat, the progress bar, the volume and the other icons all work.
  - **B key:** opens a small glass menu with the background choices. It types a normal "b" in the search field.
- **The background can be changed** to any image or video: drop a file on the page, choose one from the B menu, or call `window.setAeroBackground(source)` with an image, canvas or video element. The glass bends, blurs and tints whatever is behind it, in real time. Scenery from the original wallpaper (grass, clouds, sky) is never painted over another background.
- **It fits any window,** centered, with the wallpaper filling the rest, and it's sharp at device scale 2.
- **Hover, press and keyboard focus are visible,** and every control has a label for screen readers. Motion is quick and subtle.
- **It starts out identical to the reference.** Before anyone touches it, the page holds the exact moment in the picture, with no extra text, cursor or focus ring. The first press of either play button starts the song from there.
- **It draws correctly on a Mac too.** Chrome on an Apple chip (ANGLE's Metal backend) garbles very long shader functions: areas turn black or lose colors, with no error. Keep each shader function short and put repeated light and color steps in loops over data.
- **No server.** It's a mockup, so everything stays in the page. There's no song file, so a timer stands in for the music.

Check both halves every time around the loop:

1. **Looks.** Compare the untouched page with the reference, side by side and enlarged, and fix the biggest difference you can see.
2. **Works.** Use every control with real mouse clicks and key presses in the browser, and look at a screenshot of what happened. Also test at least three window sizes, device scale 2, a white, a black and a colorful background, and a playing video.

You're done only when you can't see any difference from the reference and every control works. If you can still name a visible difference, it isn't done: keep going.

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

## For this run

- **Only write the prompt.** Don't build anything, and don't run the prompt you write.
- **Your plan is the prompt.** Write one complete, self-contained prompt for building this page. A fresh session of you, with no memory of this one, will run it exactly as you write it. Include everything it needs: the goal, the approach you recommend, how to check the result, the reference paths, the box details above, the permission to download and install anything, the rule against putting the reference images in the page, the files that do belong in it (the clean wallpaper and the cropped covers and photos), everything under **The page has to work**, and the instruction to keep going until the page matches and works. Don't weaken any of it: never write that looks take priority over interaction, resizing or backgrounds.
- **Don't ask me questions.** Make reasonable assumptions and list them in the prompt.
- **This is a fresh try.** Don't open earlier attempts, and tell the next session not to either. On the box they are every `~/spotify-glass-*` folder except the references and your own, every `~/music-player-*`, `~/aero-glass-box-*` and `~/aero-glass-runs-*` folder, `~/aero-glass-benchmark`, `~/aero-glass-mirrors`, `~/aero-glass-benchmark-persist-2026-12-09`, `~/aero-glass-demo-2026-12-10`, `~/aero-glass-repro`, `~/aero-glass-repro-box`, `~/aero-tools`, and `~/aero-twitter-glass-lab`. Online they are the `lekandigital/aero-*` GitHub repos and their sites.
