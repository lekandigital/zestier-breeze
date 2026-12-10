# Reproduce this Frutiger Aero glass UI in three.js: one HTML page

Your goal is to make `index.html` in this folder render `inputs/reference.png` as closely as you can. The reference is a 1535 × 1024 desktop mockup of a Twitter-like app made of Frutiger Aero glass:
- frosted and milky panes with bright double rims;
- glossy blue pills;
- water droplets, sun flares and sparkles;
- all over a sky-and-grass photo, with no text.

`background.png` is that same photo with the UI removed, called "the plate". Your page loads it at runtime and builds every piece of glass on top of it, live, with three.js. It blurs, tints, refracts and lights the plate; it never paints a picture of the result.

You work alone in this folder, with one tool, `./check`. It renders your page in Chrome on a scoring machine and scores it against the reference.

## Your folder

| file | what it is |
|---|---|
| `index.html` | the starter: known-good plumbing and ONE placeholder pane. Make it the whole UI. |
| `background.png` | the plate. The page must load it from `./background.png`. |
| `vendor/three/` | three.js 0.184.0 (`build/three.module.js`, `examples/jsm/` addons without `libs/`). |
| `inputs/reference.png` | the target. Look at it closely and often. |
| `inputs/crops/` | detail crops at 2–4× (pills, rims, corners, flares, bubbles, toolbar, cards) and the user's own crops in `crops/user/`. |
| `inputs/layout.json` | measured geometry: 9 panes, 5 pills, 6 round buttons and avatars, 8 dividers, 48 icons, 12 bubbles, 2 flares; material notes; icon colours. Coordinates are reference pixels, origin top left. |
| `inputs/layout-overlay.png` | that geometry drawn over the reference. |
| `inputs/REFERENCE_NOTES.md` | what the measurements mean: per-pane frost fits, double-rim offsets, per-corner light, pill colour stops, the colour-space choice. **Read it first.** |
| `inputs/analysis/fits.json` | the raw measurements behind the notes. |
| `inputs/analysis/frost-model.png`, `glass-layer.png` | the best frost-over-plate model, and what it leaves unexplained (rims, highlights, icons, sparkles). |
| `check` | your renderer and scorer (below). |
| `run.json` | this run's record. `./check` updates it; leave it alone. |

## The page contract (hard rules)

1. **One `index.html`, with CSS and JS inline.** No build step, no network, no frameworks or libraries except the vendored three.js, loaded through the import map that is already in the starter. Use `WebGLRenderer`, not `three/webgpu` or TSL.
2. **The plate comes from `./background.png`, loaded at runtime.** Draw it 1:1: 1535 × 1024 at device pixel ratio 1, with no tone mapping and no change to its pixels outside the UI.
3. **The glass is computed from the plate in WebGL.** This covers every pane, pill, button and droplet: blur, tint, refraction and light, all from the plate texture.
   - The DOM layer above the canvas is for SVG icons only.
   - CSS `backdrop-filter` or CSS blurs over the canvas do not count as glass.
4. **Never put reference pixels in the page.**
   - Don't load `reference.png`, the crops or anything in `inputs/`.
   - No `data:` images, no shipped image files, no large arrays of numbers.
   - Don't create `assets/` or `blender/` folders: `./check` sends them, and in this arm any shipped file makes the run NOT VALID. Keep scratch files in a folder such as `scratch/`, which is never sent.
   - You may measure the reference with any tool you like (Python, ImageMagick, your own eyes) and write the numbers you find into the code by hand: colours, sizes, radii, gradient stops.
5. **Icons:** draw them as inline SVG (or SDF shapes in a shader) at the centres and boxes in `layout.json`. The reference has no text; don't add any, and don't add elements the reference doesn't have.
6. **The scorer's contract.**
   - The scorer always loads `index.html?still=1`. With `still`, draw one frame: no animation loop and no time-based change. It takes two screenshots 0.7 s apart, and they must match.
   - Set `document.documentElement.dataset.ready = '1'` only after the plate has loaded and the final frame is on screen. The starter shows how.
   - The page has 120 s to get ready. It is rendered in software WebGL (SwiftShader on CPU), so keep it light.
   - Make the frame deterministic: no unseeded `Math.random()`.
7. **Write `NOTES.md`** as you go: your approach, the values you measured and used, what is still wrong, and roughly how long each part took.

### The plate is swapped (so painted glass fails)

The scorer serves its own `background.png`, whatever your folder holds. It renders your page several times:
- **over the clean plate**, which is what gets scored;
- **over a red/blue-swapped copy of the plate**: every pane must change with it, about as much as the reference's own transmission says it should;
- at the final check, **over a copy that differs by ±1 per pixel**, which must render identically to the clean one;
- and **over a grid**, so a person can see your refraction.

A page that paints the UI instead of computing it, or that treats the plate's bytes specially, is marked **NOT VALID**.

## Your tool: `./check`

```
./check            render + score this folder's page (8 scored checks for the whole run; the box counts them)
./check --final    the last check: adds the twin-plate and grid captures and detail sheets, then freezes the run
./check --status   checks used so far (free)
./check --ping     test the connection (free)
```

Each check sends only `index.html` and `NOTES.md` (plus `run.json`) to the scoring box. It waits for Chrome, usually 30–90 s, and brings the results back into `score/iter-N/`:
- `summary.txt`: the scores, flags and targeted hints (also printed);
- `compare.png`: the reference, your render, a difference heat map and your render over the swapped plate. **Look at this image every time.**
- `crops.png`: your three worst areas and ten key details, reference beside yours. **Look at it every time.**
- `main.png` and `swap.png`: your page as rendered;
- `render.json`: console errors and warnings, page errors, timings. Shader compile errors appear here, and the first one is also in the summary.
- `metrics.json`: every item's score.

Budget: **8 scored checks plus one `--final`.** Spend them well. Write a large part of the UI before your first check, and fix several things between checks. A check that fails inside the harness itself is not counted; a page that fails to load or never sets `data-ready` is.

If `./check` cannot reach the box, run `./check --ping` once. If the box is still unreachable, write that in `NOTES.md` and stop. Do not render the page some other way.

## How it is scored

The scorer measures six categories, each as "% of the gap closed": 0% is the bare plate with no UI, and 100% is the reference.

| category | what it measures |
|---|---|
| frost & tint | per pane, and per third for the big panes: low-pass colour (CIEDE2000), plus the distance between your fitted blur σ and transmission and the reference's |
| rims & highlights | the brightness profile across every pane side (±2 px of slack) and each corner's light |
| glossy pills & buttons | colour and gloss inside each pill and round button |
| bubbles & flares | the droplets, the two flares, the sparkles |
| icons & details | icon edges (±1 px of slack), avatars, dividers |
| overall look | low-pass colour over the whole UI |

**OVERALL** is the mean of the six. Frost areas where the reference itself departs from a frost-over-plate model are judged on colour alone; the hints tell you which.

The run is **NOT VALID** if:
- it copies the reference;
- it isn't live over the swapped plate;
- it renders differently over the twin plate;
- it ships images or `data:` URIs;
- it requests anything other than `index.html`, `background.png` and `vendor/three/`.

People also judge the final render **blind**, against the reference, on eight 1–5 criteria:
- first impression;
- frost and material;
- rims and edge light;
- glossy pills and buttons;
- bubbles, flares and sparkles;
- icons and details;
- layout fidelity;
- whether it reads as real glass over the swapped and grid plates.

The numbers guide you, but the look is what wins.

## Rules of the test

- Work only inside this folder. Don't read or list anything outside it (other folders, other attempts, other projects). Don't search the web for this image, for this task, or for other people's attempts. General three.js and GLSL knowledge is yours to use.
- Render only through `./check`: no local Chrome, Playwright, Puppeteer, Safari or headless screenshots. This keeps every model on the same 8 renders. You may run small scripts (Python, Node) to measure the reference or the plate, or to syntax-check your code.
- Plan for about two hours of work. Finish with `./check --final` and a complete `NOTES.md`, even if some things are still wrong.

## A recipe that works

You don't have to follow it, but it captures what earlier attempts learned the hard way.

**Scene.** The starter already has a pixel-space orthographic camera (1 unit = 1 px, world y = −pixel y), a full-screen quad for the plate, and a rounded-rectangle SDF pane shader that uses `gl_FragCoord`. Keep the colour setup it explains: raw sRGB in, no conversion out, `ColorManagement` off. Every colour in `inputs/` was measured that way, the way CSS blends. The SwiftShader renderer offers WebGL2, `EXT_color_buffer_float`, half-float render targets and linear filtering of float textures.

**Blur pyramid.** The frost needs blurs from σ ≈ 4 up to σ ≈ 64 px (see the notes).
- Render the plate into a render target, then build a pyramid by repeated half-resolution downsampling, with a dual-Kawase down/up pass or separable Gaussian passes at reduced size. Do the big blurs at 1/4 or 1/8 resolution and let bilinear upsampling smooth them.
- In each pane's shader, sample the level that matches the pane's σ, and blend two levels for in-between values.
- SwiftShader runs on the CPU: keep full-resolution passes to about 32 taps per pixel at most.

**Each pane** (one quad slightly larger than the pane, with the SDF deciding inside, rim and outside):
1. **Frost and tint first**, because it matters most: `colour = mix(blurred, fill(y), 1 − g)`. Take g, σ and a vertical fill gradient per pane, or per third of a pane, from the notes. The milky panes are mostly fill; the clear ones are mostly plate.
2. **Bevel-only refraction.** Within about 8–12 px of the edge, offset the backdrop lookup along the SDF normal. The offset should grow toward the edge, with a slight per-channel difference (about 1 px of dispersion). The interior is not refracted.
3. **A thin double rim.** Draw a bright line at the edge (0–1 px) and a fainter one about 6 px inside (`inner_rim_inset`), with strength per side.
   - Tint the rim with the plate colour under it, made lighter.
   - The rims over clear panes catch the sky and the grass; the milky panes' rims are faint.
4. **Uneven corner light.** Each corner arc has its own brightness; the notes have a measured table. Add soft white corner glints where the reference has them.
5. **Depth.** Clear panes are lighter at the top, with a faint blue inner depth toward the bottom.

**Nesting.** The composer, feed, right column and bottom card sit inside the main shell, and two cards nest inside the right column. An inner pane should frost what is under it: the shell's veil over the plate, not the raw plate.
- Render in layers: plate → shell and clear panes → a blurred copy → inner panes → and so on.
- Or compute the parent's look inside the child's shader.

**Glossy pills.** Every earlier attempt was weakest here.
- The body is a vertical gradient through the measured colour stops.
- A bright specular band, a soft-edged white ellipse, sits across the upper part.
- The base is darker, with a lighter inner bounce just above the bottom edge.
- Add a crisp light rim and a slightly darker outline outside it.
- The search pill is clear blue glass, so treat it as a small pane. The audience pill is white glass.
- The round gear button is clear glass and the more-chevron button is white glass; both have rims.

**Droplets.** For each bubble:
- refract the plate through a sphere: sample at an offset that comes from the circle's normal, magnified and flipped near the middle;
- add a darker Fresnel ring at the edge, a bright highlight dot at top left, and a bright crescent of focused light at the lower right;
- make the glossy blue ball at (309, 257.5) an opaque, shiny blue sphere.

**Flares and sparkles.** Draw them additively.
- Each flare is a hot radial core, 4–8 thin streaks (a falloff along each streak, a Gaussian across it), and a glow.
- The corner star has long diagonal streaks and a faint halo arc.
- The sparkles are small four-point stars and bokeh specks, mostly on the grass.

**Icons.** Use inline SVG at the measured centres, stroke about 1.8–2 px, in the colours from `layout.json` → `icon_colors`. The nav icons are white with a soft glow.

**Pitfalls**
- **Colour pairing.** If the plate outside the UI doesn't match (the summary says "plate … WRONG"), your texture and output colour spaces don't match. Keep the starter's raw pairing, or set both to `SRGBColorSpace`; in that case, white tints blend in linear light and come out much lighter.
- **`MeshPhysicalMaterial` transmission** ignores other transparent objects, and its blur is not this frost. Write your own shaders.
- **Simplest compositing:** have each pane's quad output an opaque final colour, computed from the backdrop. Then nothing depends on blending order or premultiplied alpha.
- **UV orientation.** `gl_FragCoord` and texture UVs start at the bottom left; image rows start at the top. The starter shows the flip.
- **`preserveDrawingBuffer: true`**, render, wait two animation frames, then set `data-ready`. The starter does all of this.
- **Shader errors:** the first one appears in the check summary and all of them are in `render.json`. A page with a broken shader still costs a check, so read your GLSL carefully before you spend one.

## When you finish

Run `./check --final`, then complete `NOTES.md`: your approach, what you would do next, and anything in these instructions that got in your way.
