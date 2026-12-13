# Reproduce the Spotify Aero glass player exactly in a working browser page

## 1. Goal

Build, run, refine and verify a working browser reproduction of the supplied Spotify mockup. Do the work on my Ubuntu box. You are responsible for the complete implementation, visual comparison, interaction testing and refinement.

The finished page must look **exactly like the reference**, including the transparency, refraction, lighting, reflections, typography, shadows, icons, spacing and small imperfections that give the glass its particular appearance.

It must also be a fully interactive page with replaceable live backgrounds, responsive sizing and accessible controls. Visual accuracy, functionality, background replacement and resizing are equally mandatory.

I encourage Three.js for the glass rendering. Use HTML, CSS, JavaScript, WebGL, Blender, or any combination that produces the best result. You have permission to download and install anything you need within your working folder.

**Keep working until you cannot see any difference from the reference and every control works.** Screenshot the page, compare it with the reference, identify the biggest remaining difference, correct it, test the interactions again and repeat. Do not stop at a promising first version, a close approximation or a high similarity score. If you can still name a visible difference, keep going.

Do not ask me questions. Make reasonable decisions independently and carry the work through to completion.

## 2. Environment, references and rules

### Ubuntu box

From the Mac, `ssh box` logs you in without a password as user `o`, whose home is `/home/o`. Use `scp` or `rsync` with `box:<path>` to transfer files. If `hostname` already reports `o-MacPro`, you are on the Ubuntu box and should work there directly.

SSH commands do not load a login profile. Start each shell command on the box with:

```bash
export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH
```

The box has Ubuntu 22.04, 32 CPU cores, 94 GB RAM and an NVIDIA RTX 3090 Ti with 24 GB VRAM. There is no display. Run browsers headlessly and Blender with `-b`. Headless Chromium uses the RTX for WebGL.

Installed tools include:

- Blender 5.1.2, with Cycles rendering through OptiX or CUDA
- Node 22 and Python 3.10
- ffmpeg and ImageMagick, including `convert`
- `google-chrome-stable` and Playwright Chromium builds in `~/.cache/ms-playwright`

You may download and install any additional applications, packages, Blender add-ons, models, textures, fonts or other resources you need. Use a local Python environment, npm installation or downloaded binaries inside your working folder.

Create a new, uniquely named working folder:

```text
~/spotify-glass-box-<model>-<YYYYMMDD-HHMM>/
```

Substitute your model name and the actual starting date and time. Keep all your project files, dependencies, experiments, renders, test scripts and comparison artifacts there.

The box has approximately 50 GB of free disk space. Check `df -h ~` before large downloads and leave at least 20 GB free.

Other services and agents share the machine. Do not stop, restart or kill anything you did not start. Do not use `sudo` or change anything system-wide. Run `gpu-claim` before GPU rendering and `gpu-release` afterward, including when rendering fails. Release the GPU between rendering batches when you are doing other work.

If operating from the Mac, copy the screenshots and comparison images back with `scp` and inspect them visually there. Perform implementation, rendering, measurement and browser testing on the Ubuntu box.

### Reference files

These are the original Mac paths:

```text
/Users/lekan/Dev/spotify-glass-lab/public/reference.jpeg
/Users/lekan/Dev/spotify-glass-lab/public/reference-images/player-bar.png
```

The same files and the permitted page assets are already on the box:

```text
~/spotify-glass-lab/public/reference.jpeg
~/spotify-glass-lab/public/reference-images/player-bar.png
~/spotify-glass-lab/public/background.jpeg
~/spotify-glass-lab/public/images/
~/spotify-glass-lab/public/images/positions.json
```

Read these files without modifying anything in the source folder.

| File | Purpose |
|---|---|
| `reference.jpeg` | Full target, 2368 × 1750 pixels, corresponding to an 1184 × 875 CSS pixel viewport at device scale 2 |
| `reference-images/player-bar.png` | Full-width player target, 2368 × 230 pixels, starting at x=0, y=1520 in the full target |
| `background.jpeg` | Clean, aligned 2368 × 1750 wallpaper intended for the page |
| `images/` | Permitted album art, playlist covers, artist photo, profile photo and now-playing cover |
| `images/positions.json` | Exact native-resolution positions and dimensions of the supplied crops |

**The two reference images are measurement and comparison targets only.** Never put them in the page, either whole or in pieces. Do not use them as textures, backgrounds, overlays, concealed images, encoded pixel data, residual correction images or screenshot-based interface layers. Do not extract interface artwork from them for display.

Use the provided clean wallpaper and all appropriate supplied covers and photos. Copy them into your work folder. The clean wallpaper is already close to the target. You may retouch a copy to correct actual wallpaper discrepancies while keeping it a clean, replaceable background.

The sun, sky, clouds, grass and many droplets already exist in that wallpaper. Do not duplicate those features in permanent interface layers.

### Fresh attempt only

Start from scratch. Do not inspect earlier implementations, screenshots, source files, tools or results from previous attempts.

On the box, avoid every `~/spotify-glass-*` folder except the specified reference files and your own newly created folder. Also avoid:

```text
~/music-player-*
~/aero-glass-box-*
~/aero-glass-runs-*
~/aero-glass-benchmark
~/aero-glass-mirrors
~/aero-glass-benchmark-persist-2026-12-09
~/aero-glass-demo-2026-12-10
~/aero-glass-repro
~/aero-glass-repro-box
~/aero-tools
~/aero-twitter-glass-lab
```

Do not visit, search for or inspect the `lekandigital/aero-*` GitHub repositories or their sites.

## 3. Recommended implementation

### Measure the reference first

Open the full target, the player crop and the clean wallpaper. Study them at native resolution and enlarged. Inspect the supplied artwork and `positions.json`.

Use Python, Pillow, NumPy, OpenCV, ImageMagick or your own scripts to measure component bounds, corner profiles, text baselines, icon centers, stroke widths, color variation, shadows, blur radii, highlights and transparency.

Establish a common 2368 × 1750 design coordinate system. Convert native measurements consistently into CSS pixels and physical rendering pixels.

Use these approximate native-pixel landmarks as starting points and refine them against the actual image:

| Element | Approximate target geometry |
|---|---|
| Sidebar | x=25–520, y=154–1522 |
| Main album panel | x=553–2342, y=154–1522 |
| Search pill | x=710–1495, y=47–126 |
| Album cover glass frame | x=595–1016, y=205–629 |
| Album play button | Center near (673,742), diameter 144 |
| Song table | Starts near (581,847) |
| Selected track | x=590–2280, y=934–1047 |
| Player glass | x=19–2349, y=1545–1734 |

Measure the actual text and icon positions individually. Preserve the reference's tight spacing and asymmetric details.

### Build a live glass renderer

Use a layered architecture with a shared background texture, a GPU-rendered glass layer and real HTML content and controls aligned above it.

My recommended starting point is Three.js with an orthographic screen-space renderer, custom WebGL2 shaders and high-resolution render targets. Use CSS and SVG for appropriate details. Use Blender when it can improve a specific material or optical effect.

- Render the active wallpaper, image, canvas or video using a consistent cover transform.
- Generate sharp and progressively blurred background textures using efficient separable blur passes or a controlled blur pyramid.
- Define panel silhouettes, rounded rectangles, pills, circles and beveled edges using analytic distance fields or independently generated geometry and normal maps.
- Calculate surface normals and refracted background coordinates. Give thicker curved edges stronger displacement and preserve appropriate detail through flatter interiors.
- Combine live refraction, blur, colored transmission, edge reflections, inner shadows, contact shadows, rim lighting and specular highlights.
- Use separate measured material settings for the sidebar, main panel, navigation selection, search field, buttons, track highlight, scrollbars and player.
- Keep the background sampling aligned across every layer during scrolling, resizing and background changes.

Compare the reference with the clean wallpaper to infer material behavior. Measure color profiles through panel interiors and across boundaries. Fit smooth optical parameters and lighting shapes to those measurements.

The reference has unusually clear areas, softly diffused regions and strong localized highlights. Preserve those differences. Avoid applying one uniform translucent fill and blur to everything.

If useful, use Blender on the RTX to model beveled glass, optical surfaces or reflections. Render transparent lighting passes, normals, displacement, thickness, roughness or other reusable maps. Bake only background-independent material information. The final glass must respond to arbitrary live scenery.

### Give the player bar its own material treatment

Treat the supplied player crop as a separate, equally important visual target.

Study its deep teal and blue transmission, green tones on the left, dark central body, rounded transparent perimeter, double rim, soft lower glow, curved reflected bands, upper-right highlight, small droplets, bright points and central star-like reflection.

Reconstruct these effects with measured gradients, curved geometry, procedural light shapes and live background sampling. Preserve the dimensional appearance of its white pause button, slider knobs and translucent controls.

Compare the player independently at high magnification throughout development. A generic frosted rectangle will not reproduce it.

### Reconstruct typography and interface artwork

Use real HTML text with appropriate locally bundled fonts. Find the closest matching font families and weights by comparing glyph shapes, line widths, baselines and letter spacing. Adjust individual typography styles as necessary.

Recreate the Spotify mark and interface icons with carefully drawn SVG paths or suitable independently sourced vector assets. Match the reference's silhouettes, optical alignment, stroke thickness, rounded joins, subtle gradients and shadows.

Use the supplied `album-cover.png`, `now-playing-cover.png`, `artist-photo.png`, `profile-photo.png` and seven playlist covers at their measured positions. Preserve their original details and apply the surrounding frames and glass treatments separately.

All controls must exist as real interactive HTML elements. Decorative rendering layers must not intercept their pointer events.

### Browser compatibility and delivery

Produce a static browser page that opens directly from `file://` with no server and no runtime network dependency. Bundle Three.js, JavaScript, fonts and required assets locally. Use a browser-compatible bundle and embedded resources where necessary to avoid local-file module, font and WebGL texture restrictions.

Make the page work correctly in Chrome on Apple silicon too. ANGLE's Metal backend can silently corrupt very long shader functions, producing black areas or missing colors. Keep each shader function short. Put repeated lighting, reflection and color operations in loops over compact data arrays or textures. Split complex work across passes where appropriate. Avoid enormous generated shader bodies.

Use consistent color-space handling and physical-pixel rendering. Check shader compilation, WebGL errors and actual rendered output.

## 4. Working page requirements and assumptions

Implement one coherent application state shared by all controls. Every element that looks clickable must work and produce the appropriate visible result.

### Exact untouched state

The first frame must reproduce the reference before any interaction.

- Home is selected. The album is Rihanna's *A Girl Like Me*, with the pictured title, artist, year and metadata.
- The visible songs, counts, durations, playlist names and labels match the reference exactly.
- “We Ride” is selected, and its equalizer bars hold the pictured positions.
- The player reads `0:42` of `3:56`. Match the pictured progress and volume knob positions.
- The album button displays its black play triangle. The player displays its white pause button with black pause bars.
- The clock and animation remain frozen. Either play button's first press starts the song from the captured moment.
- No additional text, loading decorations, caret, focus ring, tutorial, test controls or unintended motion appear.

Treat this as a deliberate initial playback state. After the first playback action, synchronize both play buttons, the timer, equalizer and progress display normally.

### Interaction requirements

| Area | Required behavior |
|---|---|
| Search | Real editable input, visible caret while editing, normal typing, Enter submits and displays matching results, Escape clears. |
| Top bar | Back and forward navigate internal history. Upgrade, notifications and profile open functional local interfaces. Each window button responds. |
| Sidebar | Home, Search and Your Library change selection and content. The playlist region scrolls independently. Playlist clicks open their contents. |
| Playlists | The plus creates a playlist. The chevron expands or collapses the section. Custom scrollbars support dragging and wheel scrolling. |
| Album | Green play starts or pauses playback. Plus changes library membership. Download produces a local album download. The overflow menu offers working actions. |
| Song list | Independent scrolling, clickable rows, synchronized selection and player updates. Saved indicators and row menus work independently of row playback. |
| Player | Play/pause, previous, next, shuffle, repeat, seeking, volume, mute, saved state, add-to-playlist, device control and fullscreen all function. |
| Additional links | Clickable covers, artist names, profile elements and any other apparent actions open appropriate local views or menus. |

Use a timer in place of music. There is no song file. Make track advancement, seeking, repeat modes, shuffle order and elapsed time behave consistently.

Assume a local mock application with all twelve album tracks and enough playlist and song data for meaningful scrolling, navigation and searching. Preserve the reference's visible ordering and text. Supply plausible local data for content outside the pictured area.

For actions that normally require Spotify services, implement meaningful local equivalents. Use a local album artwork and track-list download, a simulated device selector and reversible in-page window states. Make minimizing and closing recoverable. Use the browser Fullscreen API where available.

Menus must have functioning choices, dismissal behavior and sensible keyboard navigation.

### Live background replacement

Pressing **B** opens a small glass background menu. Typing `b` in the search field or another editable field must enter the character normally.

Support all of the following:

- Dragging and dropping any browser-decodable image or video onto the page.
- Choosing an image or video through the background menu.
- Restoring the supplied default wallpaper.
- Calling `window.setAeroBackground(source)` with an image, canvas or video element.

The API must accept existing `HTMLImageElement`, `HTMLCanvasElement` and `HTMLVideoElement` sources. Update changing canvases and playing videos continuously, including through blurred and refracted regions. Handle source dimensions, aspect ratio, video readiness, replacement and resource cleanup correctly.

Every glass surface must bend, blur and tint the active background in real time. No grass, clouds, sky, original sun, scenery reflections or other wallpaper-specific content may remain after replacement.

### Resizing and accessibility

Fit the full composition into any window, centered, preserving its proportions and filling the rest of the viewport with the wallpaper. Keep rendering, hit targets and background sampling aligned using the same coordinate transform.

Render sharply at device scale 2. Recalculate drawing-buffer resolution and geometry on resize. Avoid stretching a low-resolution rasterization of the interface.

Provide visible hover, pressed and keyboard-focus states. Keep motion quick and subtle. Use semantic controls, accessible names, keyboard activation, appropriate range controls and accurate state announcements for screen readers.

## 5. Verification and continuous refinement

Build automated comparison and interaction scripts early so that you can repeat the complete verification process after every refinement.

### Check visual fidelity on every pass

1. Launch a fresh headless Chrome or Chromium session on the box at 1184 × 875 CSS pixels and device scale 2. Confirm the actual screenshot is 2368 × 1750.
2. Load the final local page, wait for fonts, textures and rendering to settle, and capture the untouched state without triggering hover or focus.
3. Compare it side by side with `reference.jpeg`. Inspect both images at native resolution and enlarged.
4. Crop the screenshot at x=0, y=1520, width=2368, height=230. Compare that separately with `player-bar.png`.
5. Generate aligned absolute differences, amplified difference maps, overlays, regional error measurements and enlarged comparison crops. Use pixel errors, perceptual metrics and edge comparisons to locate discrepancies.
6. Inspect every region visually, including the smallest typography, thin boundaries, shadows, highlights, transparent corners, icons, scrollbar details and reflections.
7. Identify the largest remaining visible discrepancy, determine its cause, correct the implementation and repeat.

Use numerical measurements to guide the work. Inspect the actual pictures yourself. A favorable aggregate score can conceal a visibly wrong button, font, reflection or alignment.

Keep successive screenshots and measurements so you can detect regressions. Never use the comparison data as an image layer in the delivered page.

### Check functionality on every pass

Use Playwright or equivalent browser automation with real mouse movements, clicks, dragging, wheel events and keyboard input. Exercise every visible control, including the controls revealed by menus and secondary views. Inspect screenshots of the resulting states and verify that each action actually does what it should.

Include these scenarios:

- Test each play button independently from a fresh load and confirm playback advances from `0:42`.
- Exercise search typing, caret display, Enter, Escape, normal `b` input and the B shortcut outside text fields.
- Test navigation history, sidebar selection, playlist creation and opening, both scrolling regions and draggable scrollbars.
- Exercise album actions, song selection, row menus, saved states and every player icon.
- Verify seeking, volume dragging, muting, track boundaries, previous/next, shuffle and repeat.
- Check hover, pressed states, keyboard focus, keyboard activation and menu dismissal.
- Test at least three window sizes, including the exact reference viewport, a wider desktop viewport and a narrow portrait viewport. Include device scale 2 and test live resizing.
- Test solid white, solid black and colorful patterned backgrounds, a changing canvas and a playing video. Check multiple video frames for real movement through the glass.
- Exercise file dropping, file selection, every supported `window.setAeroBackground(source)` source type and restoration of the default wallpaper.
- Inspect the background tests for stale scenery, frozen reflections, sampling misalignment, black shader regions, missing colors and broken transparency.
- Check browser console output, runtime exceptions, missing resources, shader errors and control accessibility.

After changes, repeat both the visual and functional checks. Fix regressions immediately. Do not sacrifice interaction, responsiveness, sharpness, transparency or background replacement to improve a screenshot.

### Completion condition

Keep going until the untouched page is visually indistinguishable from both supplied targets, every control works, resizing works, and arbitrary live backgrounds render correctly.

If a technique reaches its limits, change techniques. Use the GPU, Blender, additional dependencies, measurement scripts or a different rendering architecture as needed. Do not stop because you are unsure of the next improvement. Choose the most reasonable correction and test it.

Finish with a clean, directly openable `index.html` and its required local assets. Keep the reference images and testing artifacts outside the runtime deliverable.

**When completely finished, give me the absolute Ubuntu box path to the final page**, together with a concise account of the visual and interaction checks performed and the paths to the final comparison screenshots.
