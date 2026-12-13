# Reproduce the glass music player exactly

## 1. Goal

Build a fully interactive browser reproduction of the supplied glass music player. The reference is the visual specification. Match its geometry, typography, colors, transparency, refraction, lighting, shadows, texture, layering, and every small detail.

**Visual fidelity and working functionality are equally mandatory.** Everything must work, including responsive resizing, live background replacement, and interaction with every control.

Use HTML, CSS, JavaScript, Three.js, custom WebGL shaders, SVG, Blender, or any combination that produces the best result. You have permission to download and install anything you need.

Do the actual implementation and verification in this session. Make decisions independently. Don't ask me questions.

**Keep going until the reproduction is visually indistinguishable from the reference and every control works.** Screenshot it, compare it side by side with the reference, identify the biggest remaining difference, fix it, and repeat. Never accept “close enough.” If you can describe a visible difference, you still have work to do.

## 2. Environment, references, and permissions

### Work on my Ubuntu box

All implementation, rendering, measurement, browser testing, and computation must happen on my Ubuntu box. Use the Mac only for connecting, transferring files, and inspecting screenshots if necessary.

- Run `hostname` first. If it returns `o-MacPro`, you're already on the box.
- Otherwise, connect using `ssh box`. Passwordless login is configured for user `o`, home `/home/o`.
- Transfer files using `scp` or `rsync` with `box:<path>`.
- SSH commands don't load the login profile. Start each remote command with `export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH`.

Create a new, unique working directory named `~/music-player-box-<model>-<YYYYMMDD-HHMM>/` using your model name and the current box time. Work exclusively inside it. Keep your implementation, downloaded dependencies, experiments, measurements, renders, scripts, screenshots, and test artifacts there.

### Hardware and software

The box has Ubuntu 22.04, 32 CPU cores, 94 GB RAM, and an NVIDIA RTX 3090 Ti with 24 GB VRAM. There is no display.

Available tools include:

- Blender 5.1.2, invoked with `blender -b`, with Cycles OptiX and CUDA rendering.
- Node 22 and Python 3.10.
- ffmpeg and ImageMagick, including `convert`.
- `google-chrome-stable` and Playwright Chromium builds in `~/.cache/ms-playwright`.
- Headless Chromium with NVIDIA-accelerated WebGL.

You can download and install **anything you need**, including applications, packages, Blender add-ons, models, textures, fonts, and standalone binaries. Use a local Python virtual environment, local npm packages, or other installations inside your working directory.

The box has approximately 50 GB free. Check `df -h ~` before large downloads or installations and leave at least 20 GB free.

Other agents and services share this machine.

- Never stop, restart, or kill anything you didn't start.
- Never use `sudo` or change system-wide settings.
- Run `gpu-claim` before GPU rendering and `gpu-release` afterward. Ensure release happens even if rendering fails.

### Reference files

Read these files directly from the box. Never modify anything in their directory.

| File | Purpose |
|---|---|
| `~/music-player-glass-lab/public/reference.png` | Complete 3840 × 2160 reference, corresponding to 1920 × 1080 CSS pixels at device scale 2 |
| `~/music-player-glass-lab/public/reference-images/playback-buttons.png` | Detailed 1020 × 300 playback crop beginning at reference coordinates (1050, 1730) |
| `~/music-player-glass-lab/public/background.png` | Clean wallpaper, already aligned with the reference |
| `~/music-player-glass-lab/public/album-cover.png` | Clean 647 × 651 album artwork, corresponding to reference coordinates (588, 189), without its glass rim |

The original Mac reference locations are `/Users/lekan/Dev/music-player-glass-lab/public/reference.png` and `/Users/lekan/Dev/music-player-glass-lab/public/reference-images/playback-buttons.png`. The box copies are identical.

**The two reference images are strictly measurement and comparison targets.** Never include them in the page, embed portions of them, extract their UI as sprites, or disguise their pixels as textures, overlays, correction maps, or other runtime assets.

Use the supplied clean wallpaper and clean album cover in the actual page. Copy those two assets into your working directory.

You may create original Blender renders, procedural textures, material maps, vector artwork, and other assets for the page.

### Fresh attempt

Do not inspect, search, read, reuse, or learn from earlier attempts. This applies even if your starting directory belongs to an earlier attempt.

The prohibited locations include every `~/music-player-*` directory except the supplied reference directory and your newly created workspace, every `~/aero-glass-box-*` and `~/aero-glass-runs-*` directory, and all of the following:

- `~/aero-glass-benchmark`
- `~/aero-glass-mirrors`
- `~/aero-glass-benchmark-persist-2026-12-09`
- `~/aero-glass-demo-2026-12-10`
- `~/aero-glass-repro`
- `~/aero-glass-repro-box`
- `~/aero-tools`
- `~/aero-twitter-glass-lab`

Do not visit or search the `lekandigital/aero-*` GitHub repositories or their associated sites. Avoid broad filesystem searches that would expose earlier attempts.

Develop this reproduction independently from the supplied references.

## 3. Recommended implementation

### Measure the design before building

Open both reference images at full resolution. Inspect enlarged crops of the typography, glass edges, album rim, microphone, track list, lyric panel, progress rail, and individual playback buttons.

Use Python, Pillow, NumPy, OpenCV, SciPy, ImageMagick, or your own tools to measure the reference objectively. Determine exact boundaries, corner profiles, gradients, edge widths, shadow falloff, text baselines, spacing, icon silhouettes, blur, and color values.

Compare the clean wallpaper with the reference to understand what the glass does to the underlying image. Measure how much of the wallpaper survives through each material, how far it is blurred, and how the tint, brightness, and contrast vary.

Use these approximate **physical reference-pixel** measurements as starting points. Refine them against the actual files.

| Element | Approximate reference geometry |
|---|---|
| Main glass body | (720, 321) to (2397, 1889) |
| Recessed track list | (767, 571) to (2354, 1628) |
| Lyrics wing | (2394, 446) to (3274, 1756) |
| Album rim | (580, 181) to (1243, 844) |
| Microphone | Center (2342, 376), radius 94 |
| Shuffle | Center (1172, 1881) |
| Previous | Center (1344, 1881) |
| Main playback button | Center (1558, 1881), radius approximately 125 |
| Next | Center (1765, 1881) |
| Repeat | Center (1945, 1881) |

Preserve the deliberate overlaps. The album projects above and to the left of the main panel and covers portions of the upper track rows. The lyrics wing sits behind the main body. The microphone overlaps their upper junction. The playback controls straddle the bottom edge.

### Build a hybrid HTML and Three.js renderer

My recommended architecture is an orthographic, screen-space Three.js/WebGL2 renderer for the optical materials, combined with real HTML controls and text, and custom SVG paths for the icons.

Use a shared design coordinate system corresponding to the 3840 × 2160 reference. At the target viewport, two reference pixels equal one CSS pixel. Keep rendering, text, pointer targets, clipping, and hit testing aligned through a common layout transform.

Use the actual device pixel ratio for rendering. Scale the composition uniformly to fit any viewport, preserving its proportions and centering it while the wallpaper independently fills the viewport using cover behavior. Maintain exact registration at the reference size.

The page must remain sharp at device scale 2.

### Reconstruct the glass optically

Study the reference closely. Its material has substantial depth, dark outlines, luminous cyan bevels, changing transparency, directional highlights, deep blue shadows, and reflected light. A translucent CSS rectangle with a generic blur will miss much of its character.

Build the optical effect in layers.

1. Render the current background into a texture with correct cover positioning and color management.
2. Generate multiple blur levels using efficient separable Gaussian or equivalent filtering.
3. Construct rounded-rectangle, circle, and custom shape distance fields for the different glass surfaces.
4. Derive edge normals and curvature to refract the live background, especially near bevels and corners.
5. Combine sharp and blurred samples with measured transmission, absorption, tint, and brightness.
6. Add independently controlled outer outlines, inset shadows, thin reflective lips, directional specular highlights, internal reflections, ambient occlusion, and cast shadows.
7. Add subtle surface grain and dithering wherever the reference shows it.

Treat the main body, recessed list, lyrics wing, microphone, album rim, and playback controls as distinct materials. Calibrate each separately.

Use the clean wallpaper and reference to fit material parameters quantitatively. Mask text, artwork, and edges when measuring broad glass regions. Sample perpendicular cross-sections through edges to reconstruct their light and dark bands. Optimize blur radii, color transforms, gradient stops, bevel profiles, and shadow parameters against actual browser screenshots.

Keep background-dependent light and color responsive to the current source. Never bake recognizable mountains, sky, or wallpaper-specific scenery into the glass. Do not use per-pixel reference residuals to conceal rendering errors.

Use Blender on the RTX if it improves the result. Suitable uses include modeling curved glass buttons, developing physically plausible bevels, rendering original glyph materials, or baking background-independent normal, thickness, reflection, and occlusion maps. Preserve live refraction, transparency, and interaction in the browser.

**Apple Silicon compatibility is mandatory.** Chrome's ANGLE Metal backend can silently corrupt long shader functions, producing black areas or missing colors. Keep every shader function short. Split complex rendering into small helpers and passes. Implement repeated lighting and color operations as loops over data rather than large sequences of generated shader statements.

### Reproduce the playback controls precisely

Give the separate playback crop its own detailed comparison and refinement process.

Construct the overlapping outer capsule, central previous/next housing, and protruding circular playback button as independent glass forms. Reproduce their different depths, dark horizontal reflection bands, cyan upper rims, blue lower illumination, black outlines, and contact shadows.

Create original, accurately shaped vector paths for shuffle, previous, pause, play, next, repeat, and microphone. Match their proportions, rounded corners, stroke weights, spacing, and negative space.

Reproduce the luminous cyan-white glyph material, including the brighter upper surfaces, blue lower shading, narrow bevels, fine texture, and soft surrounding shadows. Measure individual glyphs against enlarged reference crops.

Each control must have independent state, lighting, and real HTML interaction.

### Reproduce typography and content

Identify the closest available rounded typeface by comparing actual browser-rendered glyphs with the reference. Try Nunito, suitable rounded system-style fonts, and other downloadable candidates. Compare character silhouettes, text widths, heights, baselines, spacing, and weight numerically and visually. Bundle the best-matching font locally.

Match the exact visible text, capitalization, punctuation, line breaks, opacity, alignment, shadows, and blur. Use real DOM text.

Pay special attention to the title, artist and album line, right-aligned durations, track numbers, and the gradually blurred lyrics above and below the current line.

The initial track is number 12, **want to wanna come back**, by Oklou, from **choke enough**. The elapsed time is `0:54` and the duration is `2:46`.

Reproduce the karaoke fill using clipped bright text over the dim text, with the initial fill stopping at the precise position shown within the second line of the active lyric.

## 4. The page has to work

Implement a real interactive player using a single synchronized playback state. There is no audio file. Use a monotonic browser clock to simulate playback, with elapsed time driving the progress display, current lyric, karaoke fill, and automatic scrolling.

### Playback and seeking

- Implement play, pause, previous, next, shuffle, and repeat. Each must visibly respond and reflect its state through its icon or lighting.
- Support clicking and dragging anywhere along the progress bar, including pointer capture during dragging and keyboard seeking.
- Keep the elapsed time, duration, progress fill, and lyric position synchronized during playback and seeking.
- Handle track boundaries, automatic advancement, shuffle history, and repeat behavior correctly.

### Track list and lyrics

- Make the track list genuinely scrollable. Clicking a song starts it and updates the highlighted row, title, duration, elapsed time, progress, and lyric state.
- Match the initial scroll position and visible rows exactly. Preserve partially obscured rows beneath the album.
- Make the lyric panel scrollable and automatically follow the song. The current lyric must progressively fill as the song advances.
- Clicking a lyric jumps to its corresponding time. Support manual scrolling and resume automatic following after a brief idle period.
- Use **only the lyric lines visible in the supplied reference**. Never search for additional lyrics, retrieve the song, or invent missing lyrics.
- The microphone button shows and hides the lyrics panel, with its visual state updating accordingly. Keep playback synchronized while lyrics are hidden.

### Live backgrounds

Pressing **B** opens a small glass menu with background choices, a local image/video picker, and a way to restore the original wallpaper. Support keyboard navigation, dismissal, and focus restoration.

Allow arbitrary image and video backgrounds through all three methods:

- Dropping a file onto the page.
- Choosing a file through the B menu.
- Calling `window.setAeroBackground(source)` with an image, canvas, or video element.

Update the glass in real time as videos play and canvases change, even when music playback is paused. Use current source pixels throughout the refraction, blur, reflection, and tint pipeline.

A white background must produce glass over white. A black background must produce glass over black. A moving video must visibly move through the glass. No part of the original mountain scenery may persist after replacement.

Handle media loading, resizing, source replacement, and failed loads gracefully. Release obsolete resources.

### Interaction, accessibility, and initial appearance

Use genuine HTML buttons, a range control or equivalent accessible slider, scrollable containers, and keyboard-operable track and lyric controls. Align their interactive areas precisely with the rendered artwork.

Provide meaningful screen-reader labels, accessible toggle states, and visible hover, pressed, and keyboard-focus feedback. Keep transitions quick and subtle.

The untouched page must hold the exact reference moment indefinitely. No extra text, loading overlays, debug controls, cursor, focus ring, unsolicited animation, or automatic playback should appear.

The first press of the large center button starts playback from the pictured moment.

The page must run entirely locally without a server or external runtime dependencies. Bundle scripts, shaders, fonts, textures, and required imagery appropriately for offline `file://` use. Prefer a self-contained `index.html` and retain editable source files in the workspace.

### Assumptions for unspecified behavior

Use these defaults while preserving everything established by the reference:

- Start frozen at `0:54` of `2:46`, displaying the pictured pause bars. Give the initial button the accessible action “Play.” First activation begins playback from that instant and retains the pause bars. Subsequent activations toggle normally.
- Start with lyrics visible, shuffle enabled, and repeat disabled, consistent with the pictured highlights.
- Measure the initial progress fill carefully. It appears approximately 35.3% across the rail, whereas 54 divided by 166 is approximately 32.5%. If confirmed, use a continuous monotonic mapping through the measured initial position and both endpoints, with the inverse mapping for seeking. Prevent any jump when playback begins.
- Use the visible track metadata exactly. Where earlier rows are completely hidden, supply reasonable local mock entries and durations so scrolling and track navigation work.
- Assign synthetic timings to the visible lyric excerpt, anchored to the exact initial highlight. Reuse that excerpt with adjusted timings for other mock tracks.
- Previous and next start the selected track. Shuffle uses a real queue and history. Repeat loops the current track when enabled. Seeking preserves the current playing or paused state.
- Background changes, opening the menu, and toggling lyrics do not change playback.

## 5. Verification and completion

Build a repeatable Playwright-based verification harness on the Ubuntu box. Use headless Chrome or Chromium with actual GPU acceleration. Check the active WebGL renderer and investigate any unexpected software fallback.

**Check both appearance and functionality during every refinement cycle.**

### A. Visual verification

1. Open a clean, untouched instance at 1920 × 1080 CSS pixels and device scale 2. Wait for fonts, textures, and rendering to settle.
2. Capture a lossless 3840 × 2160 PNG. Confirm that another screenshot taken later remains identical before interaction.
3. Generate a side-by-side comparison with the full reference, an absolute difference image, amplified differences, and enlarged corresponding crops.
4. Compare the playback area separately using the exact reference crop coordinates `(1050, 1730, 1020, 300)`.
5. Inspect the actual comparison images yourself. Examine the full composition and zoom into individual edges, letters, glyphs, shadows, gradients, highlights, and material transitions.
6. Measure differences using appropriate pixel errors, regional statistics, structural similarity, edge alignment, and color profiles. Use region-specific measurements so the large unchanged wallpaper cannot hide errors in the interface.
7. Identify the largest remaining visible discrepancy, determine its cause, fix it in the actual implementation, and capture a new screenshot.

Start by establishing exact wallpaper alignment, composition, and geometry. Then refine the optical materials, typography, overlap, controls, and smallest surface details. Revisit earlier stages whenever later changes reveal additional differences.

Use automated parameter searches where helpful. Keep useful comparison artifacts in your workspace. Never introduce a screenshot overlay or reference-derived correction layer to improve comparison scores.

### B. Functional verification

Use genuine browser mouse clicks, pointer movements, drags, wheel scrolling, and keyboard input. Capture and inspect screenshots of the resulting states. Programmatic state assertions should supplement these interactions.

Exercise every control and verify its visible result.

- Start playback, pause it, resume it, and confirm synchronized elapsed time, progress, lyric filling, and scrolling.
- Click and drag the progress bar to multiple positions, including both endpoints. Test keyboard seeking and releasing a drag outside the rail.
- Exercise previous, next, shuffle, repeat, automatic advancement, and track boundaries.
- Scroll the track list, select multiple songs, and verify the title, duration, selection, and playback changes.
- Scroll the lyrics manually, click individual lines, and verify seeking, highlighting, and automatic following.
- Hide and restore lyrics during playback.
- Open the B menu, use its choices, choose files, dismiss it, and restore the original background.
- Test file dropping and each supported element type through `window.setAeroBackground(source)`.
- Verify hover, pressed feedback, Tab navigation, Enter, Space, arrow keys, Escape, focus visibility, and accessible labels.
- Check hit targets around overlapping shapes and after resizing.

Test at least three substantially different viewport sizes, including the reference viewport, a smaller landscape viewport, and a portrait viewport. Include device scale 2. Verify centering, sharpness, responsive layout, scrolling, and pointer alignment.

Test the original wallpaper, pure white, pure black, a colorful high-contrast image, an updating canvas, and an actively playing video. Generate suitable local test media with ffmpeg or your own scripts if necessary. Inspect successive video frames to verify that the material responds continuously and contains no original scenery.

Check for console errors, shader failures, broken assets, incorrect transparency, stale frames, and unexpected network requests. Verify the final deliverable directly through `file://` with network access disabled.

If working from the Mac, copy screenshots and comparison images back using `scp` and inspect them there. If already on the box, inspect the generated images directly.

### Completion rule

Repeat the visual and functional verification cycle after every refinement. A visual improvement that breaks interaction, responsiveness, accessibility, or background replacement is unfinished work. A fully functioning page with a visible discrepancy is also unfinished work.

**Do not stop because the result is impressive, approximately correct, or difficult to improve further. Do not stop because a numerical similarity score is high. Never hand the task back because you are uncertain. Choose the most reasonable next fix, test it, and continue.**

Finish only when you have inspected the untouched comparison at full size and enlarged scale, cannot identify any remaining visible difference, and have verified every required interaction and background behavior.

When finished, give me the absolute Ubuntu box path to the final `index.html`, the locations of the final screenshots and comparisons, and a concise account of what you verified. Report test results accurately and distinguish any platform compatibility precautions from tests performed on actual hardware.
