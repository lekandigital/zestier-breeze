# Aero glass browser demo

Serve this folder with a static file server and open `index.html`. The demo uses local assets and the vendored Three.js module. It scales the 1535 × 1024 composition uniformly to fit smaller viewports.

The WebGL renderer samples the selected wallpaper over the entire desktop. Each glass shape uses a rounded rectangle defined by its HTML element. The shader bends the sample along the bevel normal and adds two rim reflections, directional highlights and surface tint. Frosted panes soften the same wallpaper sample. The search field and controls are HTML, with code-drawn SVG icons, bubbles and glints.

Open the gear menu to switch backgrounds or force CSS glass. The same options are available through `?bg=checker` and `?glass=css`. The CSS finish uses gradients, inset rims and backdrop blur. It also takes over when WebGL is unavailable or the context is lost. The checkerboard makes the bevel's displacement easiest to see in WebGL.

## Verification

- `node tools/shoot.mjs --out shots/final.png --pill`
- `node tools/shoot.mjs --query bg=checker --out shots/checker.png --pill`
- `node tools/shoot.mjs --query glass=css --out shots/css.png --pill`
- `node tools/shoot.mjs --no-webgl --out shots/no-webgl.png --pill`

The full frame and the 1024 × 162 search crop were compared against their corresponding reference images through successive pinned Chromium captures. The reference PNGs are used only for comparison. Exact visual parity remains unfinished. The reference has individual cloud and grass details that differ from the supplied wallpaper, and some of the rim highlights and icon contours still differ at close inspection.
