# Prompt: Real-Time Refractive Aero Glass Twitter/X Page (Three.js + Blender + HTML)

Build a single-page, no-server web application that **both** looks pixel-identical to the untouched reference mockup **and** functions as a completely working interactive browser page. Neither visual fidelity nor full interactivity is optional, and visual appearance must **never** take priority over real controls, responsive resizing, or real-time dynamic backgrounds.

---

## 1. Strict Sandbox & Isolation Rules (Read First)

- **Do NOT inspect, open, list, or read any earlier attempts**, either locally or online:
  - On the box, NEVER touch:
    - Any `~/aero-glass-*` folder except the new working folder you create for this run
    - Any `~/zestier-breeze*`, `~/music-player-*`, or `~/spotify-glass-*` folder
    - `~/aero-tools`
    - Anything inside `~/aero-twitter-glass-lab` **except** the three allowed files listed in Section 3
  - Online, NEVER open or inspect `lekandigital/aero-*` or `lekandigital/zestier-breeze*` GitHub repositories or their deployed sites.
- **Read-only system caches / sandbox**:
  - You are already running on the Ubuntu box (`o-MacPro`, user `o`, home `/home/o`) inside a sandbox showing only the allowed reference files, tools, and your own work.
  - `~/.local/bin` and `~/.cache/ms-playwright` are **read-only**. If you need to install additional Playwright browsers, set `PLAYWRIGHT_BROWSERS_PATH` to a directory inside your own working folder (or reuse existing binaries via Playwright `executablePath` / `/usr/bin/google-chrome-stable` without modifying `~/.cache/ms-playwright`).
  - Do **not** use `sudo`, do **not** change anything system-wide, and do **not** stop, restart, or kill any process or service you did not start.

---

## 2. Box Environment, Working Folder, Disk & GPU Rules

- **Create your own working folder** right away using the current model name and timestamp:
  `~/aero-glass-box-<model>-<YYYYMMDD-HHMM>/`
  Keep all source files, virtual environments, `node_modules`, Blender files, renders, test screenshots, and final output inside this folder.
- **Shell environment**: Non-login shells do not load profile PATHs, so begin shell commands with:
  ```bash
  export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH
  ```
- **Available hardware & preinstalled tools**:
  - Ubuntu 22.04, 32 CPU cores, 94 GB RAM, NVIDIA GeForce RTX 3090 Ti (24 GB VRAM), headless (no X display; run Blender with `-b` and Chrome/Playwright headless with GPU WebGL enabled).
  - Blender 5.1.2 (`blender`), Node.js v22.23.1 (`node`, `npm`), Python 3.10.12 (`python3`), `ffmpeg`, ImageMagick (`convert`), `google-chrome-stable`, and Playwright Chromium in `~/.cache/ms-playwright`.
- **Installing tools/assets**: You have full permission to download and install anything you need inside your working folder (e.g., `npm` packages like `three`, `vite`, `vite-plugin-singlefile`, `playwright`, Python venv packages like `pillow`/`numpy`/`scikit-image`, fonts, 3D tools, etc.).
- **Disk budget (CRITICAL)**: The box currently has **~20 GB free** (NOT 67 GB). Run `df -h ~` before any large download or installation and **always leave at least 8 GB free**.
- **GPU sharing**: Always run `gpu-claim` before any GPU render (e.g., Blender Cycles OptiX/CUDA) and `gpu-release` immediately afterward:
  ```bash
  gpu-claim
  # ... blender -b ... -- --cycles-device OPTIX
  gpu-release
  ```

---

## 3. Target References & Wallpaper (Read-Only)

Read these exact files (do not modify anything in `~/aero-twitter-glass-lab`):

- **Full mockup target**: `~/aero-twitter-glass-lab/public/reference.png` (1535 x 1024)
- **Search pill bevel/glass target**: `~/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png` (1024 x 162)
- **Clean default wallpaper**: `~/aero-twitter-glass-lab/public/aero-bg.png` (1535 x 1024)

**CRITICAL RULE**: `reference.png` and `e7-glass-pill-search-bar.png` are **visual targets only** — **never** include them, crop them, sample colors from them as textures, or embed them in the page. Only `aero-bg.png` is used as the default background wallpaper, and scenery from `aero-bg.png` (grass, clouds, sky) must **never** be painted or baked onto glass panels, droplets, bevels, or glints when another background is active.

---

## 4. Recommended Architecture: Three.js WebGL2 + Blender Neutral Optical Maps + Aligned HTML/SVG

Use a **single-file, zero-server browser build** driven by a three-layer architecture:

### A. Self-Contained No-Server Packaging (`file://` Safe)
- Develop clean modular source files inside your working folder (`src/`, `blender/`, `scripts/`), and compile a **standalone self-contained `index.html`** (e.g. via Vite + `vite-plugin-singlefile` or a small bundle script) with all JS, CSS, Three.js, GLSL shaders, inline SVG icons, Blender-baked neutral maps, and `aero-bg.png` inlined as `data:` URIs.
- **Why**: In Chromium opened directly via `file://` without a server, `<script type="module" src="...">`, `fetch()`, and `<img src="./aero-bg.png">` uploaded to WebGL `texImage2D` fail with CORS / tainted-canvas `SecurityError`. Inlining assets into `data:` URIs inside one self-contained `index.html` guarantees zero network calls, zero server requirement, and flawless `file://` + HTTP execution.

### B. Three.js WebGL2 Real-Time Glass & Refraction Engine
Render the background and all glass surfaces in WebGL2 (`antialias: true`, pixel ratio capped cleanly at `Math.min(window.devicePixelRatio, 2)` or exact `devicePixelRatio` for razor-sharp Retina scale 2):
1. **Live Background Texture & Real-Time Blur Pyramid**:
   - Accept any `HTMLImageElement`, `HTMLCanvasElement`, or `HTMLVideoElement` (and dropped `File`/`Blob` media). Draw/sample with exact `cover` aspect-ratio framing across the full viewport.
   - Re-upload when static images load/resize and every `requestAnimationFrame` when a `<video>` is playing or a `<canvas>` animates.
   - Build a **4–5 level dual-Kawase (or separable mip) blur pyramid** (`1/2`, `1/4`, `1/8`, `1/16`) from the live background texture in real time. Each glass surface samples the exact blur level matching its optical frost depth:
     - **Near-clear lens glass** (left sidebar, bottom-left card, bottom-right card, floating droplets): crisp background refraction + minimal frost blur.
     - **Medium frosted cyan/white glass** (outer frame edges, right tall card, search pill, inset card): medium blur + subtle luminance lift + beveled refraction.
     - **Thick milky Aero acrylic** (composer inner textarea box, feed card): high blur radius + clean neutral porcelain-white frost tint that softly transmits underlying hues (e.g. green grass at the bottom of the feed fades cleanly through without ever painting fake grass).
     - **3D glossy Aero gel capsules** (active sidebar highlight pill, bottom compose quill pill, post button): rich royal/sky-blue gradient shader with upper glossy specular shelf, subtle bottom rim bounce, and soft translucent shadow.
2. **Exact DOM-Synchronized Geometry**:
   - Render each glass card, inset panel, pill, circular button, and floating water droplet as individual (or cleanly layered back-to-front) Three.js meshes whose screen-space bounds are read directly from the centered responsive stage / DOM elements (`getBoundingClientRect()`), so HTML controls and WebGL glass optics align to **sub-pixel precision** at every window size and DPR 2.
   - Use analytical rounded-rectangle signed distance fields (SDFs) + physical normal/thickness profiles in the fragment shader so edges, dual-ring bevels (matching `e7-glass-pill-search-bar.png`), inner grooves, Fresnel rim caustics, and Snell refraction stay mathematically sharp at any zoom or DPR 2.
3. **Apple Silicon Chrome (ANGLE Metal) Shader Compatibility (CRITICAL)**:
   - Chrome on Apple Silicon (ANGLE's Metal backend) silently garbles very long shader functions — areas turn black or lose colors with **no shader compile error**.
   - **Follow these strict GLSL rules**:
     - Keep **every GLSL helper function and `main()` short** (aim for <= 25–35 lines per function, <= ~70 lines per shader file).
     - **Never** unroll dozens of SDF panels, glints, or blur taps in one giant monolithic shader. Instead, draw separate Three.js meshes per panel/layer using a clean parameterized panel shader, and put any repeated lighting highlights, corner glints, or blur sample taps in **small bounded `for` loops over uniform arrays / data structures**.
     - Avoid deep branching, huge inline expressions, and dynamic non-constant sampler indexing.

### C. Blender 5.1.2 (RTX 3090 Ti) — Neutral Optical Maps Only
Use Blender (`blender -b` on OptiX/CUDA inside `gpu-claim` / `gpu-release`) where true 3D optics help most — **strictly as background-agnostic neutral maps** (normals, thickness, Fresnel/bevel masks, monochrome white-on-black specular/caustic glints):
- **3D Water Droplets & Dew Bubbles**: Model the organic flattened hemispherical water droplets and meniscus bubbles seen along the sidebar edge, bottom-left grass/card zone, and far-right edge in `reference.png`. Bake **tangent-space normal maps + thickness/alpha masks + neutral specular glint masks** into PNG data maps. In Three.js, these droplets refract the live background texture dynamically using Snell's law so they work cleanly over white, black, colorful, or video backgrounds.
- **Optional Pill / Lens-Flare Optical Maps & Look-Dev Validation**: Model a 3D beveled pill profile matching `e7-glass-pill-search-bar.png` and neutral starburst corner glints / top-edge lens flare in Blender Cycles to either bake high-precision neutral normal/caustic-intensity maps or validate the analytical GLSL bevel/Fresnel curve against a Cycles glass reference render.
- **Never** bake `aero-bg.png` sky, clouds, or grass RGB into any Blender map.

### D. Aligned Interactive HTML/SVG Layer
- Overlay a pointer-accurate semantic HTML + inline SVG UI stage centered inside the viewport (matching the `1535 x 1024` layout geometry).
- Every clickable element in `reference.png` is a real `<button>`, `<input>`, or `<textarea>` with crisp vector SVG icons, `aria-label`, `aria-expanded` / `aria-pressed` / `aria-haspopup`, and clean `:focus-visible` outlines.
- Hover, active press, and focus states drive smooth, subtle micro-motion (`~120–180ms` ease-out) both in CSS and in Three.js glass uniforms (`uHover`, `uPress`, `uFocus`).

---

## 5. Visual Inventory & Reasonable Assumptions

Because the initial state must match `reference.png` without asking clarifying questions, adopt these concrete assumptions and design choices:

### Layout & Untouched Visual Fidelity (`1535 x 1024` Reference Proportions)
- **Stage & Scaling**: Fit the UI stage (`1535 x 1024` reference coordinate space) centered in any viewport (`min(vw / 1535, vh / 1024)` scaling, with wallpaper filling 100% of the window via `cover` and glass cards retaining clean margins even on narrow, square, or ultrawide windows).
- **Left Column (`~x=27..359`)**:
  - **Main Left Sidebar (`~y=26..832`)**: Crystal-clear glass card with glowing white/cyan beveled edges, soft top light bloom, and 12 vertically aligned white icons on the left (`Twitter classic bird` logo at top, then 11 nav slots: `Home` inside the glossy cobalt-blue 3D Aero active pill, `Search`, `Notifications`, `Messages`, `Grok` diagonal-slashed circle, `Bookmarks`, `Lists/Articles`, `Communities`, `X` double-line logo, `Profile`, `More ...`), plus the glossy sky-blue **Compose** 3D pill with white feather/quill icon at the bottom (`~y=740..799`).
  - **Bottom-Left Profile Card (`~y=885..989`)**: Separate clear frosted glass card with circular glass avatar ring on left and white `...` button on right.
- **Main Outer Right Glass Container (`~x=382..1484, y=24..1001`)**:
  - Large rounded glass shell wrapping top bar + center column + right column, featuring top-edge starburst lens flares (above the composer and near top-right gear) and subtle curved rim glint at top-right.
  - **Top Bar (`~y=41..83`)**: Beveled glass **Search pill** (`~x=1044..1396`, matching `e7-glass-pill-search-bar.png` with white magnifying glass on left) + circular glass **Settings gear** button (`~x=1414..1458`).
  - **Center Column (`~x=396..1094`)**:
    - **Composer (`~y=96..257`)**: Rounded glass card containing a bright milky-frosted inner text box (`~y=104..186`), 6 dark-slate outline toolbar icons (`Media/Image`, `Square/GIF`, `Poll`, `Emoji`, `Schedule`, `Location`), white-frost **Audience picker pill** (globe icon + down chevron), and glossy periwinkle-blue **Post pill button** (no text).
    - **Feed Container (`~y=271..972`)**: Tall milky-frosted glass card divided by thin horizontal lines at `~y=408`, `~y=577`, and `~y=789` into **3 full post slots** (each with circular glass avatar top-left, dark `...` top-right, and 5 evenly spaced dark-slate outline icons along bottom: `Reply`, `Repost`, `Like`, `Analytics/Views`, `Share`) plus **1 partial 4th post slot** at the bottom showing its `...` button over soft translucent grass-tinted frost.
  - **Right Column (`~x=1109..1465`)**:
    - **Tall Right Card (`~y=102..824`)**: Frosted glass card containing an **inset rounded cyan-blue glass card** (`~x=1131..1441, y=175..308`, with an inner rounded-square glass thumbnail on the left and subtle diagonal specular glint on its top-right), 4 horizontal sections separated by thin lines below it each with a `...` menu button on the right, and a circular glass **down-arrow (`v`)** button near the bottom-right (`~y=760..804`).
    - **Bottom-Right Card (`~y=847..977`)**: Separate translucent rounded glass card.

### Reasonable Interactive Assumptions (Preserving Untouched Initial Look)
1. **Zero Initial Text / Cursor / Focus Ring**: On initial load, inputs have **no** placeholder text, **no** visible caret (`caret-color: transparent` when blurred), **no** fake usernames/tweet text/trend labels, and **no** focus ring (`:focus-visible` only, never `autofocus`). All labels exist cleanly in `aria-label` / SR-only metadata until interacted with.
2. **Search**: Clicking inside the Search pill shows a visible caret and lets the user type crisp readable text (adaptive contrast over light/dark backgrounds or readable glass backing). Pressing `Enter` submits the search (highlighting matching feed items and/or opening a clean dismissible Aero glass search-results popover); pressing `Escape` clears the text, closes the popover, and restores the clean pill.
3. **Sidebar & Compose Button**: Clicking any of the 11 nav icons smoothly slides/moves the glossy cobalt-blue 3D highlight pill to that item and updates active state (`aria-current="page"`). Clicking the **Compose** quill pill opens a sleek Aero glass Compose modal/sheet (focused ready to type, with working toolbar icons, audience picker, Post button, and Escape/Close) **and** the inline composer at the top of the feed also works directly anytime. Clicking the bottom-left `...` (or profile card) toggles a compact Aero glass account options menu.
4. **Composer Controls**:
   - Typing in the composer `<textarea>` reveals a visible caret and text. Clicking **Post** adds a new post card to the top of the feed (with the typed text, any selected attachments/poll/emoji/schedule/location tag, avatar, `...` menu, and working action buttons) and clears the draft. (If clicked when empty, subtly pulses and focuses the textarea.)
   - Each of the **6 toolbar icons** performs a real interactive action: **Media** opens a local image picker / sample attachment selector; **GIF** opens a small glass GIF tag/chip picker; **Poll** toggles inline poll option inputs; **Emoji** opens a compact glass emoji grid that inserts into the draft; **Schedule** opens a date/time schedule popover; **Location** opens a compact location selector popover.
   - **Audience picker** toggles a glass dropdown (`Everyone`, `Accounts you follow`, `Only accounts you mention`) and remembers the choice.
5. **Feed Actions**:
   - **Like** and **Repost** toggle crisp glowing active states on and off.
   - **Reply** opens/closes an inline glass reply box beneath that post where submitting appends a reply preview.
   - **Analytics/Views** opens/closes a compact glass metrics popover.
   - **Share** opens/closes a compact glass share menu (Copy link, Bookmark, Share).
   - **`...`** opens/closes a compact glass post menu (Pin, Mute, Hide/Delete).
6. **Right Column**:
   - Each of the 4 **`...`** buttons opens/closes a compact glass item options menu (`Not interested`, `Show less`, `Settings`).
   - Clicking the **inset card** toggles a crisp glass featured-preview / detail drawer or expanded spotlight state.
   - Clicking the **down-arrow (`v`)** button expands/cycles additional items inside the right card and rotates the chevron cleanly.
7. **Settings Gear & Background System**:
   - Clicking the top-right **gear button** opens/closes a small Aero glass menu containing offline-ready presets:
     - **Aero Meadow** (`aero-bg.png` default)
     - **Pure White**
     - **Pure Black**
     - **Colorful Spectrum** (vibrant multi-hue procedural/canvas background)
     - **Live Video** (an offline looping procedural/embedded WebM/Canvas video background that plays continuously so refraction updates live)
     - **Upload Image / Video...** (`<input type="file" accept="image/*,video/*">`)
   - Full-page **drag-and-drop** of any image or video file switches the background immediately.
   - Expose **`window.setAeroBackground(source)`** accepting an `HTMLImageElement`, `HTMLCanvasElement`, or `HTMLVideoElement` (plus gracefully handling string URLs or `File`/`Blob` objects if passed), automatically managing texture updates every frame for `<video>` and `<canvas>` sources.

---

## 6. Mandatory Iterative Loop (Looks + Works Until Zero Difference)

Work in a tight, disciplined loop. **Never stop because something looks "close" or "good enough"**, and never hand back control out of uncertainty — pick the most reasonable fix and iterate until **no visible difference** remains and **every control works**.

Run **both** halves every time around the loop:

### Loop Step 1 — Looks (Pixel & Crop Comparison)
1. Render the untouched page in headless Chromium (`1535x1024`, DPR 1 and DPR 2) over `aero-bg.png` (testing direct `file://` load as well).
2. Use Python (`Pillow` / `numpy`) and/or ImageMagick (`convert`) to compute pixel diffs, edge alignments, and generate:
   - Side-by-side full-frame comparisons (`output.png` vs `reference.png`)
   - Amplified difference heatmaps
   - Enlarged 3x–4x side-by-side crops of: the search pill (against both `reference.png` and `e7-glass-pill-search-bar.png`), the left sidebar + blue gel pills, the composer + 6 toolbar icons + audience/post pills, the feed posts + 5 action icons, the right tall card + inset card + down arrow, the bottom-left/bottom-right cards over grass, and the floating droplets/flares.
3. Inspect the generated comparison images visually (`read_file`), identify the single biggest visible difference (geometry, corner radius, border highlight intensity, blur depth, tint gradient, icon stroke weight, droplet placement, lens flare intensity), fix it, and repeat.

### Loop Step 2 — Works (Real Browser Interaction & Stress Matrix)
Write an automated Playwright verification suite (and view screenshots of every tested state!) checking:
1. **Untouched initial state**: zero console errors, zero page errors, zero WebGL errors, zero visible text/placeholders/carets/focus rings.
2. **Every control via real clicks & keystrokes**:
   - Search: click, type text (visible caret + text), `Enter` (submits), `Escape` (clears & closes).
   - Sidebar: click through nav items (blue pill highlight moves cleanly), click Compose pill (opens composer modal), click bottom-left `...` (opens menu).
   - Composer: type a post, test every one of the 6 toolbar icons (Media, GIF, Poll, Emoji, Schedule, Location), test Audience picker menu, click Post (verifying new post appears in feed).
   - Feed: toggle Like & Repost on/off, open/close Reply, Analytics, Share, and `...` menus.
   - Right side: open/close each `...` menu, click the inset card, click the down arrow.
   - Gear menu: open/close, switch backgrounds from menu, verify file drag-and-drop (`DataTransfer` / file input), and call `window.setAeroBackground(source)` directly with an `HTMLImageElement`, an `HTMLCanvasElement`, and a playing `HTMLVideoElement`.
   - Keyboard navigation: `Tab` through interactive controls and inspect visible `:focus-visible` states + verify `aria-label` on every control.
3. **Viewport, DPI & Background Matrix (inspect screenshots of every case)**:
   - **3+ window sizes**: e.g. `1535x1024`, `1920x1080`, and `1024x768` (plus a narrow/portrait window like `800x1000`), verifying centered layout, full-bleed wallpaper, and zero clipped or misaligned controls.
   - **Device scale 2**: `deviceScaleFactor: 2`, checking sharp rendering and exact control alignment.
   - **Pure White, Pure Black, and Vibrant Colorful backgrounds**: confirm glass bends, blurs, and tints dynamically, with **zero** grass/clouds/sky scenery leaking from `aero-bg.png`.
   - **Playing `<video>` background**: capture two frames separated by `~300–500ms` of playback and confirm pixel differences inside the refracted/blurred glass panels match live video motion.
   - **Direct `file://` URL verification**: load `file:///.../index.html` cleanly with zero server and zero console/CORS/tainted-canvas errors.

---

## 7. Completion Criteria

Stop **only** when:
1. Visual comparisons show **no remaining visible difference** between the untouched page and `reference.png` / `e7-glass-pill-search-bar.png`.
2. **Every** interactive control, keyboard shortcut, focus/hover/press state, window size, DPR 2 check, white/black/colorful background, drag-and-drop, `window.setAeroBackground(...)` source type, and playing `<video>` test passes cleanly after your final edit.
3. Every shader function is kept compact and looped cleanly for Apple Silicon Chrome ANGLE Metal safety.
4. Free disk space on `~` remains >= 8 GB and no forbidden files were accessed.

When finished, report the **exact box path** of your final standalone `index.html` page (along with a concise summary of verification results).
