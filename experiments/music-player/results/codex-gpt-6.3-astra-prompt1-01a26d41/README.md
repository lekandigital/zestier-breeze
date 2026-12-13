# Glass music player

Open `index.html` directly in a browser with WebGL 2 enabled. All scripts, shaders, media and font data needed by the player are inside that file. The first press of Play starts the simulated clock at 0:54. There is no audio.

## Controls

- Click a track to start it, or a lyric to jump to that cue. Wheel or touch scrolling lets you browse the lists. Lyric following resumes after three seconds.
- Use Space to play or pause, Tab to move between controls, and Enter or Space to activate a focused button. Use the arrow keys and Home or End to browse the two lists.
- Drag the rail or focus it and seek with arrows, Page Up, Page Down, Home and End. Left and right also seek when a transport control has focus.
- Shuffle maintains a deck and reversible navigation history. Repeat loops the current track on completion. The microphone toggles the lyrics.
- Press B for backgrounds. Use arrows and Enter to select, Escape to dismiss, or drop a local image or video onto the page.

The asynchronous `window.setAeroBackground(element)` API accepts an HTML image, video or canvas with browser-readable pixels. Callers retain control of their own media, including playback. Canvas changes and video frames refresh independently of the music clock. The newest load takes precedence.

The initial timeline maps 54 of 166 seconds to 35.311% of the inner rail. A pair of linear segments and their inverse keep seeking and playback continuous. Track names and durations behind the sleeve use local placeholders where the text cannot be seen. Only the readable lyric groups from the supplied artwork are used. Their times are synthetic and scaled to each track.

## Source and verification

The HTML, CSS, JavaScript and GLSL sources live under `src/`. The clean wallpaper and photograph are in `assets/`. The locally modified GlassRound font is based on Nunito and includes its SIL Open Font License. The icon atlas contains distance and shadow information from the vector paths in `tools/controls_glyphs.py`. The font generator is `tools/text-font.py`. Both generated assets are included, so an ordinary rebuild only needs Python 3.

Run the following from this directory on the Ubuntu box.

```bash
python3 tools/build.py
tools/verify
```

The verification wrapper rebuilds the page, creates a dated directory under `artifacts/`, acquires the GPU for the headless Chrome session and releases it on exit. It checks the active NVIDIA renderer, opens the local file in an offline Playwright context, runs browser interactions and writes the screenshots, comparisons and measurements. The comparison scripts read the supplied reference directory. The player and bundler have no dependency on the comparison images.

For the retained run, open `artifacts/final/overview.png` first. Side-by-side comparisons show the reference on the left and the browser on the right. Stacked details show the reference first, then the browser and an amplified absolute difference. Full-frame difference amplification is 8×. Regional SSIM is measured on luminance and mean absolute error is measured in 8-bit RGB levels.

The GPU verification targets Ubuntu Chrome using ANGLE Vulkan. Shader work is split across short functions and separate passes to reduce compiler risk on Metal. The verification does not exercise Apple hardware.
