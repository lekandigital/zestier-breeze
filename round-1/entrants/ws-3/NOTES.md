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

## Changes in the revision round

I compared `review-1/` with the two reference images. The search pill was furthest off. Its rims were too even and too soft, its body too flat, and its light pooled in the wrong places. Most of this round went into the pill, in both renderers.

**WebGL pill**

- **Geometry.** The pill's box is now 348 × 41 and sits half a pixel over. Its edges run through the centres of the mockup's rim lines (rows 42 and 83, columns 1046 and 1394). The outer line is centred on the box edge and drawn over the pane's own shading, so it renders as one crisp pixel row, not two soft ones.
- **New shader inputs.** These live in `js/materials.js` and are documented at its top:
  - `pools`: up to five soft pools of light, in `poolCol`. The pill uses them for the upper-left end, the lower-right end, the glint under the top rim near the right end, and a faint wash.
  - `lens`: an extra whole-lens bend near the rim. The wallpaper, and the checkerboard even more clearly, now bends along the long top and bottom edges as well as at the ends.
  - `rimTop` and `rimBot`: the outer line's brightness along the top and bottom. It is bright on the upper left and fades toward the right, as in the mockup.
  - `rimIFlat` and `rimIFlatBot`: the inner line's strength on the flat top and bottom.
  - `glowStart`, `glowLen` and `glowRamp`: where the glow above the bottom rim starts, how far up it reaches, and how it grows toward the right.
  - `specPow` and `haloSize`: specular tightness and halo reach, which were fixed before.
- **Inner line.** It now sits 2.4 px inside the outer one (it was 3.2 px).
- **Icon.** The pill has a finer search icon (`#i-search-fine`) to match the mockup's thinner ring. The sidebar keeps the bolder one.

**Flare levels.** The header flares are now children of the frame. The renderer draws a flare right after the glass level that contains it, so the frame's sun flare lights the header but sits under the pill and the composer, as in the mockup. Before, it washed over them. Stage-level flares, such as the beam, still draw on top. In CSS mode the frame's flares get `z-index: -1` to keep the same order.

**CSS pill.** I rewrote it to follow the WebGL pill:

- **Crisp lines.** The pill's pseudo-elements grow by half a pixel, so its 1 px lines land on whole pixel rows instead of smearing over two.
- **Outer line.** A faint 1 px inset shadow draws it and gives the rounded ends. In `::after`, 1 px gradient rows brighten or darken it along the top and bottom, which gives the same left-to-right fall-off as the mockup.
- **Inner line.** A faint outline 2 px further in, toned the same way.
- **Light.** The same pools of light, glint and bottom glow, built from radial and linear gradients.

**Other changes**

- The settings gear is now a generated eight-tooth path with rounded teeth, closer to the mockup's.
- The page creates a single WebGL2 context. It asks its own canvas for the context and hands that to Three.js. Before, it also probed on a second canvas, and the harness counted two contexts.
- The logo link is now labelled "Logo, home", so the focus order no longer starts with two "Home" entries.

**Measured.** I used `node tools/shoot.mjs --pill`, then took the mean absolute difference between the pill crop and `reference-pill.png`, with both blurred by 2 px.

| Pill | Before this round | After |
| --- | --- | --- |
| WebGL | 11.9 | 7.7 |
| CSS fallback | about 16 | 10.2 |

The whole page barely moved (about 10.6). Most of what remains there is wallpaper that differs from the mockup.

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
- **Refraction:** the background is sampled with an offset along the normal that grows toward the rim. The default sign magnifies what lies inside, as thick convex glass does, so the wallpaper visibly bends at the bevel. An optional `lens` term adds a gentler bend toward the centre along the whole rim. On the checkerboard the squares curve and stretch along every rim. R, G and B are offset by slightly different amounts (dispersion).
- **Body:** a vertical tint or milk gradient, optionally fading horizontally (the frame's cyan header fades out toward the search pill), and extra saturation.
- **Lighting:** soft light just inside the rim, a caustic glow above the bottom rim, a bevel reflection of the sky, two directional glints (key light upper-left, fill light lower-right), and optional soft pools of light.
- **Thin double rim:** a 1 px outer line centred on the glass edge and drawn over the pane's shading, and an inner line at the bevel's inner edge. Their brightness depends on direction. A material can ramp the outer line along the top and boost it along the bottom, and can weaken the inner line on flat edges, as in the mockup's pill.
- **Outside the pane:** a drop shadow, a light halo and a faint dark hairline.
- **Corner fix:** every effect that depends on the rim normal is limited to one corner radius of the rim. Past that, the SDF normal flips across the shape's medial axis and would draw seams in tall panes.

**Beads** (`shadeBead`) invert the image through the drop like a lens, with a dark ring, a crescent and glints.

**Flares and final pass:** flares and star glints are screen-blended and positioned by the decorative spans. A flare inside a pane is drawn right after that pane's glass level, so glass nested deeper sits above it. The flares in the header are clipped at the frame's top rim. Stage-level flares, the glints and a light dither come last.

**Search pill:** the pill has these parts:

- a clear blue centre (`overTop`/`overBot` ≈ rgb 0, 82, 168 at 40%);
- a 15 px bevel with 12 px of refraction, plus a 7 px whole-lens bend;
- an inner rim line 2.4 px inside the outer one;
- soft pools of light at the upper-left and lower-right ends;
- a glint under the top rim near the right end;
- a glow above the bottom rim that grows toward the right.

The outer line is bright along the upper left and fades toward the right. The pill's box runs through the centres of the mockup's rim lines, so the line is one crisp pixel.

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

The search pill grows its two pseudo-elements by half a pixel, because its box edge sits on half pixels. A faint inset shadow draws its outer line and the outline draws its inner line. In `::after`, 1 px gradient rows then brighten or darken both lines along the top and bottom, which copies the mockup's direction of light.

Using pseudo-elements avoids nested backdrop-root problems. Every variable the pseudo-elements read is reset on each `[data-glass]`, so children never inherit their parent's fill or shadow.

Beads are radial gradients, and glints and flares are gradients with `mix-blend-mode: screen`. The fallback has the same layout, rims and colours, but no refraction.

## Checks done

All checks used `node tools/shoot.mjs`. I repeated them at the end of the revision round, with the same results:

- **Default view** (WebGL), with `--pill`: `benchReady` was seen and the first frame took about 0.5–1 s. There were no console errors, page errors, blocked or failed requests.
- **`?bg=checker`:** the bevel bending is visible on every pane.
- **`?glass=css` and `--no-webgl`:** both give the same CSS rendering, with no errors.
- **`--width 1180 --height 820` and `--width 1920 --height 1080`:** the stage scales to fit, and the WebGL glass follows it.

## Unfinished / known gaps

- The CSS fallback does not refract. An SVG displacement filter used as a `backdrop-filter` would work in Chromium only, so I left it out.
- Hover and focus states are implemented but were not checked visually. The screenshot tool can't interact with the page.
- **Wallpaper differences.** The mockup's background differs from the supplied wallpaper in places: cloud shapes behind the sidebar, and darker grass under the account card. Those areas can't match exactly.
- **Effects only approximated:**
  - the light haze between the sidebar and the frame;
  - the mockup's large six-ray stars, drawn here as four-ray glints;
  - a faint decorative arc near the left edge, which was left out.
- The posts, trends and widget are empty placeholders, as in the mockup. Only the search field and composer accept text.
