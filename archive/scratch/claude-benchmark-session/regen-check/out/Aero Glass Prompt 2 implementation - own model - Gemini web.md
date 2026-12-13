Build a runnable browser demo of the attached Aero glass mockup.

- reference.png is the full 1535 × 1024 layout target.
- e7-glass-pill-search-bar.png is the close-up target for the search pill.
- aero-bg.png is the clean wallpaper to use behind the glass.

Use the first two images as visual references only. Build with plain HTML, CSS, and vanilla JavaScript. Deliver one complete index.html that runs without a build step. Attach it if possible, or return the complete file in a single code block.

Build the search pill first and make it viewable in isolation. Match the clear, lightly blue center, thin double rim, asymmetric highlights, and visible bending of the wallpaper near the bevel. Keep the magnifier and text sharp. Use a real HTML input with keyboard focus and Enter submission.

Reuse the same glass system across the full mockup. Match the layout at 1535 × 1024 and keep it usable when resized. Use clearer glass for navigation and milkier glass for content panels.

Three.js 0.180.0 is encouraged for live refraction. One option is a shared WebGL canvas that samples the wallpaper, with displacement strongest near the rounded edges and minimal through the center. Keep the interactive controls in HTML above the effect. Blender is optional for a lighting study. The deliverable is the browser demo.

Include controls to switch between the isolated pill and the full mockup, load aero-bg.png from disk, switch to a generated checkerboard, and force the CSS fallback. Activate the CSS fallback automatically if WebGL or Three.js is unavailable. Use the same checkerboard in both modes so I can compare how the grid bends near the rim.

<persistence>
- Keep going until the page looks exactly like reference.png and e7-glass-pill-search-bar.png before you end your turn and hand the file back.
- Work in a loop. If you can run or preview the page, compare what it shows with the references side by side. If you can't, go through the references region by region (the pill's center, rims and highlights, each panel, the icons, the bubbles and flares) and check that your code draws each one the same way. Fix the biggest difference, then check again. Repeat.
- Only end your turn when you are sure nothing visible differs from the references. "Close", "good enough" and "a working first version" are not done.
- Never stop or hand back a partial file because you are unsure. Choose the most reasonable fix and keep going. When I send you a screenshot of your page, keep going the same way until it matches.
</persistence>
