# Aero glass demo — the owner's brief (pasted 2026-12-09, verbatim)

Use **plain HTML, CSS, and vanilla JavaScript, with Three.js encouraged for the glass**. Start with the search pill. Its clear center, thin double rim, and asymmetric highlights are easier to judge in isolation. Then reuse the material across the full mockup, with clearer glass for the navigation and milkier glass for the content panels.

## Your brief

Work in a fresh folder with both reference images, the repo’s clean wallpaper, and a locally pinned copy of Three.js `0.180.0`. Keep previous lab implementations out of it. [Full reference](/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png) · [Search pill](/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png) · [Clean wallpaper](/Users/lekan/Dev/aero-twitter-glass-lab/public/aero-bg.png)

> Build a standalone browser demo of the supplied Aero glass mockup. Start with the search pill, then apply the same glass system to the full 1535 × 1024 layout. Keep the search field and controls in HTML. Use the supplied wallpaper as the shared background and both reference images as visual targets only. Three.js is encouraged for live refraction. Aim for a clear blue center, thin double rim, directional highlights, and visible bending of the wallpaper near the bevel. Include a CSS fallback and a way to swap the wallpaper for the supplied checkerboard.
>
> <persistence>
> - You are an agent: keep going until your demo looks exactly like the reference images before you end your turn and hand back.
> - Work in a loop. Screenshot your page at 1535 × 1024, compare it side by side with the references (the whole frame, and the pill enlarged to the size of the pill reference), fix the biggest difference you can see, and screenshot again. Repeat.
> - Only end your turn when you are sure a careful side-by-side comparison shows no visible difference left. "Close", "good enough" and "a working first version" are not done.
> - Never stop or hand back because you hit a problem or are unsure. Work out the most reasonable fix, note the assumption, and keep going.
> </persistence>

The Three.js approach I’d favor is **one canvas that samples the wallpaper texture**. Use the rounded edge of each panel to control how far the shader shifts the wallpaper sample, leaving the center mostly clear. Layer the HTML controls above it so the magnifier and text stay sharp. CSS `backdrop-filter`, gradients, and inset highlights make a good fallback and visual comparison. Blender fits as an optional lighting study with a beveled capsule over a checkerboard. Keep that study separate from the browser demo. [Three.js shader docs](https://threejs.org/docs/pages/ShaderMaterial.html) · [CSS backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter)

## Check your work

- **Screenshots.** Use one Chromium build at 1535 × 1024 and DPR 1. Crop the rendered pill from the full frame and enlarge it to 1024 × 162 to compare it side by side with the pill reference. Check the checkerboard version and the forced CSS fallback too.
- **Priorities.** Pill fidelity matters most (40%), then the full layout and panel materials (25%), live refraction (20%), and keyboard search, resizing, and fallback (15%). On the checkerboard, grid lines should visibly bend near the rim while the search icon stays sharp.

---

The approved plan for this build: `~/.claude/plans/pasted-content-id-0155-aero-happy-pie-of-63c88002-3e8e-46cd-83ac-5b7151a67a2e.md`.
The kit (reference images, wallpaper, checkerboard, Three.js 0.180.0, `tools/shoot.mjs`) was cloned unchanged from `~/Dev/aero-glass-benchmark-2026-12-09/starter/`.
