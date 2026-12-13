# Build a working Aero glass page that looks exactly like the reference

## 1. Your mission

Build a working, interactive browser page that looks exactly like the supplied reference image, including its translucent glass, reflections, refraction, lighting, icons, shadows, bubbles, and wallpaper.

You are responsible for implementing the page, rendering it, inspecting the results, and repeatedly improving it until you are confident there is no visible difference between your page and the reference, and every control on it works.

**Looking exactly like the reference and working as a page are equally required.** Spend as much time as necessary on both, down to the smallest visible details. You have access to a powerful Ubuntu workstation and permission to use any combination of tools that helps you achieve this.

I encourage Three.js for the glass rendering and transparency, combined with HTML, CSS, SVG, and custom shaders. You can also use Blender, including GPU-rendered assets and baked maps, wherever that improves the result. Choose the approach that produces the most accurate browser rendering.

Do the actual work during this session. Do not stop after proposing an approach, producing a prototype, or achieving a convincing approximation.

Do not ask me questions. Make reasonable decisions independently and keep working.

## The page has to work

It has to look exactly like the reference **and** be a working page. Neither one is optional, and you can't trade one for the other.

- **Everything that looks clickable works.** Use real HTML controls, lined up exactly with the artwork. Nothing in the interface may be just a picture.
  - **Search:** typing, a visible cursor, Enter to submit and Escape to clear.
  - **Sidebar:** each item can be selected, and the blue highlight moves to it. The compose button opens the composer.
  - **Composer:** you can write a post, and the post button adds it to the feed. The toolbar icons and the audience picker each do their job.
  - **Feed:** like and repost switch on and off. Reply, share and the "..." menus open and close.
  - **Right side:** the "..." menus, the inset card and the down arrow respond.
  - **Settings gear:** opens a small glass menu with the background choices.
- **The background can be changed** to any image or video: drop a file on the page, choose one from the gear menu, or call `window.setAeroBackground(source)` with an image, canvas or video element. The glass bends, blurs and tints whatever is behind it, in real time. Scenery from the original wallpaper (grass, clouds, sky) is never painted over another background.
- **It fits any window,** centered, with the wallpaper filling the rest, and it's sharp at device scale 2.
- **Hover, press and keyboard focus are visible,** and every control has a label for screen readers. Motion is quick and subtle.
- **It starts out identical to the reference.** Before anyone touches it, the page shows no extra text, placeholder, cursor or focus ring.
- **It draws correctly on a Mac too.** Chrome on an Apple chip (ANGLE's Metal backend) garbles very long shader functions: areas turn black or lose colors, with no error. Keep each shader function short and put repeated light and color steps in loops over data.
- **No server.** It's a mockup, so everything stays in the page.

Check both halves every time around the loop:

1. **Looks.** Compare the untouched page with the reference, side by side and enlarged, and fix the biggest difference you can see.
2. **Works.** Use every control with real mouse clicks and key presses in the browser, and look at a screenshot of what happened. Also test at least three window sizes, device scale 2, a white, a black and a colorful background, and a playing video.

You're done only when you can't see any difference from the reference and every control works. If you can still name a visible difference, it isn't done: keep going.

## 2. Work environment and restrictions

### The Ubuntu workstation

Perform all implementation, computation, rendering, installation, and browser testing on my Ubuntu box.

- From the Mac, `ssh box` logs you in without a password as user `o`, whose home directory is `/home/o`.
- If `hostname` returns `o-MacPro`, you are already on the box.
- Use `scp` or `rsync` with `box:<path>` to transfer files when necessary.
- SSH commands do not load a login profile. Begin every remote shell command with:

```bash
export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH
```

The workstation has Ubuntu 22.04, 32 CPU cores, 94 GB RAM, and an NVIDIA RTX 3090 Ti with 24 GB VRAM. It has no display.

Available tools include:

- Blender 5.1.2 via `blender`, with Cycles GPU rendering through OptiX or CUDA. Run it headlessly with `-b`.
- Node.js 22 and Python 3.10.
- FFmpeg and ImageMagick, including `convert`.
- `google-chrome-stable` and Playwright Chromium builds in `~/.cache/ms-playwright`.
- GPU-accelerated WebGL in headless Chromium.

You have my permission to download and install anything useful, including applications, packages, binaries, Blender add-ons, models, materials, environments, textures, fonts, and icon libraries. Use local installations inside your working directory, such as a Python virtual environment or local npm packages.

Create a new working directory following this exact naming pattern:

```text
~/aero-glass-box-<model>-<YYYYMMDD-HHMM>/
```

Substitute your model name and the current date and time. Keep your source code, dependencies, generated assets, scripts, screenshots, and comparisons within that directory.

The box has approximately 67 GB free. Check `df -h ~` before large downloads or renders and maintain at least 20 GB of free space.

This is a shared workstation.

- Never stop, restart, or kill services or processes you did not start.
- Do not use `sudo` or make system-wide changes.
- Run `gpu-claim` before GPU rendering work and `gpu-release` afterward, including GPU-accelerated browser rendering. Ensure release happens on failures as well.
- Run browsers headlessly.
- If you are controlling the box from the Mac, copy screenshots and comparison images back with `scp` so you can actually inspect them.

### Start completely fresh

Do not open, inspect, search, or reuse any previous attempts.

The following directories are off limits:

```text
~/aero-glass-benchmark
~/aero-glass-mirrors
~/aero-glass-benchmark-persist-2026-12-09
~/aero-glass-demo-2026-12-10
~/aero-glass-repro
~/aero-glass-repro-box
~/aero-tools
```

Everything inside `~/aero-twitter-glass-lab` is also off limits except the three explicitly permitted files below.

Do not visit, search, clone, or inspect the `lekandigital/aero-*` GitHub repositories or their deployed websites. General technical research and unrelated third-party resources are permitted.

### Permitted reference files

Read these files directly on the box. Do not modify anything in their source directory.

| File | Purpose |
|---|---|
| `~/aero-twitter-glass-lab/public/reference.png` | Authoritative full mockup, 1535 × 1024 |
| `~/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png` | Enlarged search pill detail, 1024 × 162 |
| `~/aero-twitter-glass-lab/public/aero-bg.png` | Clean wallpaper, 1535 × 1024 |

The corresponding reference paths on the Mac are:

```text
/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png
/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png
```

**The two reference images are strictly visual targets.** Never display them in the page, embed them, use crops as assets, sample them in the page’s shaders, or reconstruct them through pixel arrays, difference textures, or equivalent shortcuts.

You may use them for offline analysis, measurements, material fitting, and comparison. You may independently recreate their shapes, gradients, highlights, and other visual features.

The clean `aero-bg.png` wallpaper is explicitly permitted as a page asset. Copy it into your working directory and use it as the foundation of the scene.

Keep the reference targets and all comparison artifacts outside the directory served by the browser.

## 3. Recommended implementation

### Establish a precise coordinate system

First inspect all three permitted images visually at native resolution. Analyze their geometry, color profiles, transparency, and lighting before implementing the materials.

Design on a **1535 × 1024 CSS-pixel artboard**, with an exact one-to-one mapping between artboard coordinates and screenshot pixels when the window is that size at device pixel ratio 1. Scale the artboard to fit other windows.

Use the following approximate measurements as starting points. Refine them against the actual image.

| Element | X | Y | Width | Height |
|---|---:|---:|---:|---:|
| Left navigation glass | 27 | 26 | 336 | 807 |
| Lower-left account glass | 30 | 886 | 333 | 103 |
| Main outer glass frame | 382 | 24 | 1104 | 978 |
| Search pill | 1046 | 42 | 349 | 42 |
| Settings button | 1412 | 41 | 46 | 45 |
| Composer panel | 397 | 97 | 698 | 162 |
| Central feed | 397 | 271 | 698 | 731 |
| Right sidebar | 1109 | 102 | 357 | 732 |
| Upper-right inset card | 1130 | 177 | 314 | 133 |
| Lower-right glass panel | 1109 | 847 | 357 | 131 |
| Selected navigation pill | 54 | 122 | 284 | 49 |
| Blue compose button | 54 | 740 | 276 | 60 |

Use absolute coordinates for the primary layout. Preserve fractional positions where they improve antialiasing and alignment. Avoid browser defaults that introduce unwanted spacing, colors, or text.

Reproduce the empty areas intentionally. The mockup contains no visible post text, usernames, placeholder copy, counters, or profile photographs. Preserve the empty circular avatars and blank content regions.

### Build a layered glass renderer

My recommended starting point is a hybrid of Three.js/WebGL, HTML, and SVG, using a custom orthographic renderer with precise control over each glass surface.

Use the clean wallpaper as a texture at its native resolution. Compare exposed wallpaper regions against the reference and correct any differences in registration, color grading, contrast, lighting, and sharpness. The supplied wallpaper and the full mockup have the same dimensions, but their exposed colors differ.

Create reusable, independently adjustable material definitions for:

- Clear blue outer glass.
- Thick beveled navigation glass.
- Pale, heavily frosted feed glass.
- Lighter translucent sidebar glass.
- Clear green-tinted lower panels.
- Deep blue glossy navigation pills.
- The transparent blue search capsule.
- Small circular glass controls, bubbles, and inset surfaces.

For each rounded rectangle, capsule, or circle, consider using a signed distance field in a fragment shader. Derive the local edge normal and bevel profile from the distance field. Use these to control refraction, specular highlights, rim thickness, and the transition between the glass interior and its edges.

Implement the optical effects independently so each can be tuned against measurements:

1. Sample the already composited scene behind the surface.
2. Apply spatially controlled blur using precomputed blur levels or separable Gaussian passes.
3. Displace the background sampling coordinates near curved and beveled edges to reproduce refraction.
4. Apply the measured transmission, tint, saturation, and frosted scattering.
5. Add directional reflections, Fresnel-like edge highlights, internal dark edges, secondary fine rims, and soft contact shadows.
6. Add localized glints and reflected light where the reference shows them.

Render nested glass in successive passes using framebuffer textures. An inset card must see the glass and lighting behind it. Sampling the original wallpaper independently for every surface would lose the optical layering.

Keep color management explicit. Verify texture orientation, sRGB conversion, alpha compositing, tone mapping, and pixel-center alignment before spending time on detailed material tuning.

The appearance in the reference is stylized and highly art-directed. Allow asymmetric reflections, position-dependent tint, uneven edge lighting, and locally varying material parameters. Physical correctness is useful where it produces the desired appearance.

Use CSS gradients, SVG filters, and shadows alongside the shader where they offer more precise control.

### Give the search pill exceptional attention

Treat the search bar as an individual calibration target. Reproduce it in isolation against the correct surrounding glass, then validate it again within the complete page.

The enlarged detail file is JPEG-encoded despite its `.png` extension. It includes padding around the pill. Register its visible outer rim and magnifying glass against the full mockup before comparing proportions. The full mockup is authoritative for final position, scale, sharpness, and color.

Reproduce all of the following:

- A capsule approximately 349 × 42 pixels with fully rounded ends.
- A deep, saturated, transparent blue interior.
- Brighter illumination entering from the upper-left side.
- A fine white upper rim with changing intensity across its length.
- Curved highlights and secondary reflections around both endcaps.
- A broader blue-cyan reflection along the bottom interior.
- A thin luminous lower boundary and subtle external shadow.
- A separately drawn white magnifier at approximately `(1080, 62)`, with the correct stroke, handle angle, antialiasing, and soft shadow.
- An otherwise empty field.

Use these measured full-mockup colors as initial calibration points. They describe the final composited appearance.

| Position | Color |
|---|---|
| `(1110, 42)` | `#f6fcfe` |
| `(1110, 62)` | `#247dd3` |
| `(1215, 42)` | `#a9d5f6` |
| `(1215, 62)` | `#0968c6` |
| `(1215, 80)` | `#4592da` |
| `(1215, 83)` | `#a8d6f7` |
| `(1340, 62)` | `#0f6dc5` |
| `(1340, 83)` | `#c3edfc` |

Measure additional vertical and horizontal profiles across the center, both ends, and the magnifier. Match the width and intensity of individual highlight bands. Check the way the lower reflection rises toward the curved ends.

### Reconstruct the remaining details

Use carefully drawn SVG paths or suitable locally installed icon sets, modifying individual shapes whenever necessary.

Match the white bird logo, navigation symbols, blue toolbar icons, settings gear, feather button, action icons, ellipses, and chevrons. Pay attention to stroke width, corner rounding, optical alignment, opacity, shadows, and antialiasing.

Reproduce the uneven vertical spacing of the feed rows, their thin dividers, the empty avatar circles, the right sidebar separators, the inset square, the small circular buttons, and every other visible detail.

Recreate the bright starbursts, edge glints, bubbles, and small reflected highlights individually. Match their positions, radii, brightness, direction, falloff, and internal reflections.

Use Blender where it gives a better result. For example, model beveled glass with an orthographic camera and a controlled lighting environment, render individual glass elements or bubbles with Cycles on the RTX, and export transparent layers, normal maps, refraction maps, or reflection passes for browser compositing.

All rendered assets must be independently generated. The final deliverable must remain a functioning browser page.

## 4. Measurement, refinement, and acceptance

Build a repeatable automated screenshot and comparison workflow early in the process.

Use Playwright with headless Chromium or Chrome on the Ubuntu box. Confirm hardware WebGL rendering is working when using Three.js.

Set the capture environment to:

- 1535 × 1024 viewport.
- Device pixel ratio 1.
- Browser zoom 100%.
- sRGB output.
- Lossless PNG screenshots.
- For comparisons with the reference: the untouched page, with no browser chrome, scrollbars, animations, or nondeterministic effects.

Wait for assets, fonts, shaders, render targets, and the final composited frame to finish before capturing.

Use Python with Pillow, NumPy, OpenCV, SciPy, scikit-image, ImageMagick, or any other useful tools to measure the differences. Install them locally as needed.

Generate comparison artifacts for every meaningful iteration:

- Full-resolution side-by-side reference and browser screenshot.
- An aligned overlay and alternating-frame comparison.
- Absolute RGB difference images, including amplified versions that expose subtle errors.
- Enlarged corresponding crops of individual components.
- Per-region color, brightness, edge position, and sharpness measurements.
- Numerical metrics such as MAE, RMSE, SSIM, and high-percentile pixel error.

Actually open and visually inspect the comparison images. Numerical scores alone cannot establish that the page looks identical.

Use automated parameter fitting where helpful. Optimize geometry, blur radii, transmission, gradient stops, edge profiles, shadow parameters, and reflection intensities against relevant regions. Restrict optimization to meaningful rendering parameters and independently generated visual elements.

Follow this refinement loop continuously:

1. Render the current browser page on the box.
2. Capture a fresh screenshot.
3. Compare it side by side with the reference.
4. Identify the largest remaining visible discrepancy.
5. Determine its cause and adjust the implementation.
6. Render again and verify the improvement.
7. Check for regressions elsewhere.
8. Repeat.

Begin with wallpaper alignment, overall geometry, and large-area glass appearance. Then refine the material boundaries, search pill, controls, icons, reflections, and smallest decorative details.

If an approach stops improving, investigate the cause and change techniques. Use a more expressive shader, additional compositing passes, custom SVG geometry, Blender renders, or another suitable method.

**Do not impose an arbitrary iteration limit, time budget, or similarity-score threshold.** A high global similarity score can conceal obvious local mistakes.

Continue until the entire page and each individual component have no visible discrepancies when inspected at native resolution and under magnification. Examine every region, including all four corners, panel boundaries, the bottom grass, the top highlights, and the search pill.

Before finishing, perform a clean browser reload, capture another screenshot, and repeat the complete comparison. Verify that the page renders consistently and that neither reference target is present in the page or loaded by it.

Never stop simply because you are unsure how to improve something. Choose the most reasonable next experiment, run it, inspect the evidence, and continue.

“Close,” “good enough,” and “visually similar” do not satisfy the requested outcome. Be truthful about the measured result. Only claim literal pixel equality if the pixel comparison establishes it.

## 5. Assumptions and final deliverables

Assume the following unless the supplied images establish otherwise:

- This is a working front end for the supplied desktop mockup. It needs no server, but every control works inside the page.
- Interaction, resizing and changeable backgrounds are requirements, on the same level as matching the reference.
- The full mockup determines the final appearance. The enlarged pill image provides additional optical detail.
- The clean wallpaper may be used directly.
- Independently generated assets and baked Blender passes are acceptable for small details. The glass itself has to be rendered live so it can react to other backgrounds and to interaction.
- The page should be reproducible using local assets without depending on external network requests.
- You have permission to make all routine technical decisions independently.

Keep the implementation organized inside your new working directory, including the final browser page, its assets, editable source files, rendering scripts, comparison scripts, and verification artifacts.

When the visual verification is complete, provide:

1. The absolute Ubuntu path to the final `index.html`.
2. The command required to serve or open it.
3. The path to the final browser screenshot and side-by-side comparison.
4. A list of every control, what it does, and how you tested it.
5. A brief explanation of the rendering approach and final verification results.

**Start by inspecting the three permitted images on the Ubuntu box. Then implement, render, compare, and refine the page continuously until the page matches the reference and everything on it works.**
