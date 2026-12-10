# Aero glass browser demo

Serve this folder with a static file server and open `index.html`. The demo uses local assets and the vendored Three.js module. It scales the 1535 × 1024 composition uniformly to fit smaller viewports.

The WebGL renderer samples the selected wallpaper over the entire desktop. Each glass shape uses a rounded rectangle defined by its HTML element. The shader bends the sample along the bevel normal and adds two rim reflections, directional highlights and surface tint. Frosted panes soften the same wallpaper sample. The search field and controls are HTML, with code-drawn SVG icons, bubbles and glints.

Open the gear menu to switch backgrounds or force CSS glass. The same options are available through `?bg=checker` and `?glass=css`. The CSS finish uses gradients, inset rims and backdrop blur. It also takes over when WebGL is unavailable or the context is lost. The checkerboard makes the bevel's displacement easiest to see in WebGL.

## Revision

- Tightened the pill's two rim lines, reshaped the highlights at both caps and tuned the bevel's texture displacement. The search magnifier has its own stroke weight.
- Reworked the header reflection, sharp rims on the clear panels, cloud wisps under the frosted panes and the grass visible through the lower glass. The shader derives the optical detail from the supplied wallpaper.
- Restyled the CSS rims and changed the amount of frosting so the fallback retains more of the wallpaper. The same controls and panel shapes work in both rendering modes.
- Made the search field the first tab stop, increased the contrast of its clear button and aligned the composer and timeline icons. The extended wallpaper fills the viewport margins when the aspect ratio differs from 1535 × 1024.

## Verification

- `node tools/shoot.mjs --out shots/revision-final.png --pill`
- `node tools/shoot.mjs --query bg=checker --out shots/revision-checker.png --pill`
- `node tools/shoot.mjs --query glass=css --out shots/revision-css.png --pill`
- `node tools/shoot.mjs --no-webgl --out shots/revision-no-webgl.png --pill`

I compared the full frame and the 1024 × 162 search crop against the reference and first-round harness captures in pinned Chromium. Mean absolute RGB error on the 0–255 channel scale fell from 8.36 to 6.72 for the full frame and from 5.89 to 4.30 for the enlarged pill. The CSS full-frame error fell from 14.45 to 10.12.

The search field retained its value and focus on form submission. The frame returned pixel-for-pixel to its original rendering after live resizing from 1535 × 1024 through 1180 × 820 and 1920 × 1080.

Exact visual parity remains unfinished. Individual cloud and grass details differ between the supplied wallpaper and the reference, and close inspection still shows differences in the rim highlights and icon contours. The reference PNGs serve as offline visual targets.
