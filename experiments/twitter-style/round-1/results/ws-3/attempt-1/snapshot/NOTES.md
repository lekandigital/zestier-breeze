# Aero glass: notes

Open `index.html` from a static server. Everything is local: Three.js comes from `vendor/`, the backgrounds from `assets/`, and the icons are inline SVG drawn by hand. Nothing is fetched from the network.

## Files

- `index.html`: the whole layout in HTML (sidebar, account card, main frame with search pill, settings button, composer, feed, trends and widget), an SVG icon sprite, and decorative beads, glints and flares as empty `<span>`s.
- `css/style.css`: layout in design pixels (1535 × 1024, measured from the mockup), plus the complete CSS glass fallback.
- `js/main.js`: boot. Fits the stage to the window, chooses WebGL or CSS, wires the switches and sets `window.benchReady`.
- `js/glass-webgl.js`: the Three.js renderer (WebGL2, raw GLSL 3 shaders).
- `js/materials.js`: one preset per glass type (`pill`, `frame`, `sidebar`, `frost`, …), with every parameter documented at the top.

## Switches

| Switch | Effect |
| --- | --- |
| `?bg=checker` | supplied checkerboard instead of the wallpaper |
| `?glass=css` | force the CSS fallback |
| `B` key | swap wallpaper and checkerboard (also updates the URL) |
| `G` key | swap WebGL and CSS glass |
| `?refract=in` / `?refract=out` | debug only: force the bevel to magnify inward or pull in the outside |

The `B` and `G` keys are ignored while typing in the search field or composer.

## Approach (WebGL)

**The DOM describes the glass.** Every element with `data-glass="<material>"` is a pane. The renderer reads its box with `getBoundingClientRect()` and its radius from the computed `border-radius`, so the HTML stays the single source of layout. The search field, buttons and icons stay real, focusable HTML above a transparent `<canvas>`. `data-bench="search-pill"` sits on the pill's outer `<label>`.

**Compositing by depth.** Panes are grouped by how deeply they nest inside other panes:

- level 1: frame, sidebar, account card, beads
- level 2: the panes inside those: pill, settings button, composer, feed, trends, widget, nav buttons
- level 3: composer chips, post avatars, trend card
- level 4: the trend card's thumbnail

The wallpaper is cover-fitted into a half-float render target. Then, for each level:

1. A Gaussian pyramid of the finished image so far is built (about 2.5, 8 and 20 px).
2. That level's panes are drawn on top with premultiplied blending.

Every pane therefore refracts and frosts what is really underneath it, including the glass it sits on. For example, the pill bends the frame's header band, not the raw wallpaper.

**Pane shader** (`shadeBox`):

- A rounded-box SDF gives the distance to the rim and the outward normal. A bevel profile (`edge²`) tilts that normal near the rim.
- **Refraction:** the background is sampled with an offset along the normal that grows toward the rim. The default sign magnifies what lies inside, as thick convex glass does, so the wallpaper visibly bends at the bevel. On the checkerboard the squares curve and stretch along every rim. R, G and B are offset by slightly different amounts (dispersion).
- **Body:** a vertical tint or milk gradient, optionally fading horizontally (the frame's cyan header fades out toward the search pill), and extra saturation.
- **Lighting:** soft light just inside the rim, a caustic glow above the bottom rim, a bevel reflection of the sky, and two directional glints (key light upper-left, fill light lower-right).
- **Thin double rim:** a 1 px outer line at the glass edge and an inner line at the bevel's inner edge. Their brightness depends on direction, and the inner line can be weaker on flat edges, as in the mockup's pill.
- **Outside the pane:** a drop shadow, a light halo and a faint dark hairline.
- **Corner fix:** every effect that depends on the rim normal is limited to one corner radius of the rim. Past that, the SDF normal flips across the shape's medial axis and would draw seams in tall panes.

**Beads** (`shadeBead`) invert the image through the drop like a lens, with a dark ring, a crescent and glints.

**Final pass:** screen-blended flares and star glints, positioned by the decorative spans. The flares in the header are clipped at the frame's top rim. A light dither is added last.

**Search pill:** a deep blue centre (`overTop`/`overBot` ≈ rgb 0, 80, 176 at 40%), a 15 px bevel with 12 px of refraction, an inner rim line 3.2 px inside the outer one, light gathered at the rounded ends, and a glow along the bottom. In the `--pill` crop it compares closely with `reference-pill.png`.

**When it renders.** The renderer draws only when something changes: load, resize, background swap, or hover and focus changes. Hovered and focused panes brighten, and their rims light up. Nav rows other than the active one show glass only while hovered.

## CSS fallback

The fallback is used when:

- the page is opened with `?glass=css`;
- a WebGL2 context can't be created;
- anything in the WebGL start-up throws;
- the WebGL context is lost later.

It is also what shows for the instant before WebGL draws its first frame (`data-glass="pending"`).

Each glass element paints itself with two pseudo-elements kept under its content:

- `::before` is the pane: `backdrop-filter` blur and saturation, the tint gradient, and the outer rim line and clear band as inset shadows. The inner rim line is an `outline` pulled inside with a negative `outline-offset`. It follows the rounded corners and leaves the band between the two lines see-through. Two stacked inset shadows can't do that.
- `::after` carries the directional highlights: radial gradients masked to a ring around the edge.

Using pseudo-elements avoids nested backdrop-root problems. Every variable the pseudo-elements read is reset on each `[data-glass]`, so children never inherit their parent's fill or shadow.

Beads are radial gradients, and glints and flares are gradients with `mix-blend-mode: screen`. The fallback has the same layout, rims and colours, but no refraction.

## Checks done

All checks used `node tools/shoot.mjs`:

- **Default view** (WebGL), with `--pill`: `benchReady` was seen and the first frame took about 0.5–1 s. There were no console errors, page errors, blocked or failed requests.
- **`?bg=checker`:** the bevel bending is visible on every pane.
- **`?glass=css` and `--no-webgl`:** both give the same CSS rendering, with no errors.
- **`--width 1200 --height 800` and `--width 1920 --height 1080`:** the stage scales to fit, and the WebGL glass follows it.

## Unfinished / known gaps

- The CSS fallback does not refract. An SVG displacement filter used as a `backdrop-filter` would work in Chromium only, so I left it out.
- Hover and focus states are implemented but were not checked visually. The screenshot tool can't interact with the page.
- **Wallpaper differences.** The mockup's background differs from the supplied wallpaper in places: cloud shapes behind the sidebar, and darker grass under the account card. Those areas can't match exactly.
- **Effects only approximated:**
  - the light haze between the sidebar and the frame;
  - the mockup's large six-ray stars, drawn here as four-ray glints;
  - a faint decorative arc near the left edge, which was left out.
- The posts, trends and widget are empty placeholders, as in the mockup. Only the search field and composer accept text.
