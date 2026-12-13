# Aero Glass demo

Serve this folder with a static server and open `index.html`. The benchmark command for the full view and search pill crop is `node tools/shoot.mjs --pill`.

The 1535 × 1024 desktop layout follows the supplied mockup. Its search input, composer, navigation, and buttons are HTML. The two reference images are used for visual comparison. The page loads the supplied wallpaper or checkerboard from `assets/`.

The glass uses a single WebGL 2 canvas behind the controls. Each pane reads its bounds and corner radius from the corresponding HTML element. The fragment shader samples the shared background using the same centered cover geometry as CSS. Near the rounded bevel it displaces the sample along the surface normal, then adds two rim highlights. Material settings vary the frost, tint, and directional light across the clear search pill, the pale cards, and the blue buttons. The canvas redraws when the layout or background changes.

When WebGL 2 is unavailable or its context is lost, CSS gradients, inset shadows, and backdrop blur preserve the translucent faces and double rims. The CSS fallback approximates the lighting and leaves the checkerboard lines straight.

- `?bg=checker` switches to the supplied 16 px checkerboard, where the bevel displacement is easiest to see.
- `?glass=css` forces the CSS fallback. Both switches are also available from the gear button and can be combined.
- `node tools/shoot.mjs --no-webgl` exercises automatic fallback.

The search and composer use local preview state. Search matches control names and posts added in the current session. Publishing adds text to the preview timeline. The surrounding social controls show interaction states or local notices. They have no service or persistence.

## Revision after the first harness review

The search pill has a clearer blue face, a brighter upper-left reflection, and a return rim that fades along the straights. Its bevel bends the background smoothly at the rounded caps. The CSS pill uses a similarly directional rim and a more transparent center.

The larger panes let more cloud and grass detail through the frost. Their rims, blue controls, bubbles, and glints use the reference's more localized highlights. The desktop positions still match the 1535 × 1024 layout.

The search field is the first tab stop. Enter submits the search and keeps focus in the field.

Verified with the benchmark's Chromium 159 at 1535 × 1024. Wallpaper, checkerboard, forced CSS, and automatic fallback reached `benchReady` with clean logs. The two CSS fallback captures were identical. A live resize through 1180 × 820 and 1920 × 1080 returned to the original pill box and WebGL frame.
