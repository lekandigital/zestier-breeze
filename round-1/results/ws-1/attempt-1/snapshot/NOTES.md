# Aero Glass demo

Serve this folder with a static server and open `index.html`. The benchmark command for the full view and search pill crop is `node tools/shoot.mjs --pill`.

The 1535 × 1024 desktop layout follows the supplied mockup. Its search input, composer, navigation, and buttons are HTML. The two reference images are used for visual comparison. The page loads the supplied wallpaper or checkerboard from `assets/`.

The glass uses a single WebGL 2 canvas behind the controls. Each pane reads its bounds and corner radius from the corresponding HTML element. The fragment shader samples the shared background using the same centered cover geometry as CSS. Near the rounded bevel it displaces the sample along the surface normal, then adds two rim highlights. Material settings vary the frost, tint, and directional light across the clear search pill, the pale cards, and the blue buttons. The canvas redraws when the layout or background changes.

When WebGL 2 is unavailable or its context is lost, CSS gradients, inset shadows, and backdrop blur preserve the translucent faces and double rims. The CSS fallback approximates the lighting and leaves the checkerboard lines straight.

- `?bg=checker` switches to the supplied 16 px checkerboard, where the bevel displacement is easiest to see.
- `?glass=css` forces the CSS fallback. Both switches are also available from the gear button and can be combined.
- `node tools/shoot.mjs --no-webgl` exercises automatic fallback.

The search and composer use local preview state. Search matches control names and posts added in the current session. Publishing adds text to the preview timeline. The surrounding social controls show interaction states or local notices. They have no service or persistence.
