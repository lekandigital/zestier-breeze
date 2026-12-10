# Reference notes

Everything here was measured on `reference.png` (1535 × 1024). Coordinates are reference pixels: origin top left, x to the right, y down. The full geometry is in `layout.json`, the full measurements in `analysis/fits.json`. These notes say what the numbers mean and add what they leave out.

## What the image is

A Frutiger Aero take on a Twitter-like desktop UI. Glass panes, glossy pills, water droplets and sun flares float over a sky-and-grass photo, and there is no text anywhere. `../background.png` is the same photo with the UI removed (the "plate"). Your page draws the glass over it at runtime.

The reference was painted over a slightly different copy of the photo. Outside the UI it differs from the plate by about ΔE 4.6 on average (median 3.3, 90th percentile 9.9), with no overall colour cast. Don't try to repaint the sky or the grass: the scorer only judges what glass can change. Its frost scores count anything as close as the best possible frost-over-plate model as 100%.

## Inventory

### Panes (rounded rectangles; edges are the outer rim lines, ±1 px; radii ±2 px)

| id | x, y, w, h | r | material | inside |
|---|---|---|---|---|
| sidebar | 27, 27, 335, 805 | 32 | clear | — |
| profile | 31, 886, 331, 102 | 26 | clear | — |
| main (the shell) | 383, 25, 1101, 976 | 31 | shell-clear | — |
| composer | 397, 96, 696, 161 | 24 | milky | main |
| feed | 397, 271, 696, 730 | 21 | milky-fade | main |
| right | 1109, 102, 356, 731 | 22 | milky | main |
| right-top-card | 1131, 178, 311, 130 | 20 | milky-inner | right |
| right-thumb | 1141, 190, 104, 107 | 15 | inner-tile | right-top-card |
| right-bottom | 1109, 847, 356, 130 | 22 | clear-over-grass | main |

`layout.json` → `materials` describes each material in words. In short:
- **clear**: lightly frosted sky with a bright double rim.
- **shell-clear**: almost clear, a faint white veil, and the flares sit on its top rim.
- **milky**: a strong white to ice-blue fill over a heavily blurred backdrop.
- **milky-fade**: the same, but the fill fades so the blurred grass shows in the lower third.
- **milky-inner**: a brighter nested card.
- **inner-tile**: a clear tile with its own rim.

### Pills and round buttons

| id | x, y, w, h | r | style | colour stops, top / middle / bottom |
|---|---|---|---|---|
| search | 1046, 42, 348, 41 | 20.5 | clear blue glass, white magnifier at the left | #2c80d2 / #1772cb / #227ccf |
| home | 55, 122, 282, 47 | 23.5 | glossy saturated blue, white home icon | #3c9cf4 / #196ce7 / #0b6de9 |
| compose | 55, 741, 276, 57 | 28.5 | glossy blue, more cyan at the top, white feather | #26b3f1 / #0e8ee2 / #017bda |
| audience | 836, 195, 132, 39 | 19.5 | white glass, blue globe, small chevron | #eaf2fb / #d3e3f8 / #d7e6f9 |
| post | 982, 195, 90, 41 | 20.5 | light periwinkle glossy, no label | #a7d3fb / #8fbefa / #8ab8f9 |

The stops are band means over each pill's middle (ends excluded). The glossy pills also have a bright specular band across the upper part, a darker base and a light rim.

There are two round glass buttons:
- the gear: centre (1434.5, 62.5), r 22, clear glass;
- the more-chevron: centre (1420.5, 793), r 17, white glass.

Four avatars are faint glass discs:
- three in the feed at x 451.5, at y 324, 457 and 627.5, each r 32;
- the profile avatar at (86.5, 935.5), r 30.5.

### Bubbles, flares, sparkles

- **Twelve droplets** (`layout.json` → `bubbles`). Most are clear water. The one at (309, 257.5), r 13, is an opaque glossy blue ball, like a notification badge. Two at (1430, 139) and (1447, 163) are faint, seen through the right pane.
- **Two flares:**
  - a white **sun starburst** on the shell's top rim at (937, 26), about 70 px, with a soft vertical glow down into the shell;
  - a **corner star** at (1471, 29), about 90 px, with long diagonal streaks. A faint halo arc sweeps from about (1457, 107) to (1535, 154).
- **Sparkles:** small 4-point glints and bokeh specks, mostly on the grass (near (140, 811), (300, 982) and (1476, 987)), with a few on rims and in the sky at the right edge.

### Icons, dividers

There are 48 line icons; their centres and boxes are in `layout.json` → `icons`. Groups:
- the bird logo;
- 11 nav icons: home, search, notifications, messages, explore, bookmarks, lists, communities, X logo, profile, more;
- 6 composer tools: image, GIF, poll, emoji, schedule, location;
- the audience globe and chevron;
- 3 × 5 feed actions: reply, repost, like, views, share;
- 4 feed "…" and 4 right-column "…";
- the right chevron, the search magnifier, the gear, the compose feather, and the profile "…".

Colours:

| icons | colour |
|---|---|
| nav icons | #fcfcfd, white with a slight glow |
| composer tools | #1763e1 |
| feed actions | #4a72a7 |
| "…" dots | #3e6ea0 |

There are 8 hairline dividers:
- feed: y 408, 577 and 790, x 402–1081;
- right column: y 323, 423, 531, 635 and 765, x 1136–1438.

## Frost, measured (`analysis/fits.json` → `frost`)

Each pane interior (thirds for the big panes), with icons, rims, pills and bubbles masked out, was fitted as

    reference ≈ g · blur_σ(plate) + (1 − g) · fill(x, y)

Here g is one transmission for all three channels, and the fill varies linearly across the item. All numbers are sRGB values (0–255, gamma-encoded), the way CSS blends:
- **σ** is the Gaussian blur of the plate, in px;
- **g** is how much of the blurred plate shows (0 = opaque fill, 1 = clear glass);
- **r²** is how much of the colour variation the model explains. Below 0.5 the fit is unreliable: match those areas by eye;
- **floor** is the ΔE left over even by this best fit.

| item | σ | g | fill, top → bottom | r² | floor |
|---|---|---|---|---|---|
| sidebar, top third | 64 | 1.00 | no fill: the blurred plate plus a lift of +111/+94/+39 RGB at the top that fades out by the bottom | 0.69 | 3.8 |
| sidebar, middle third | 8 | 0.64 | #009bef → #92e3ed | 0.77 | 2.4 |
| sidebar, bottom third | 8 | 0.61 | #49bdde → #64c2a3 | 0.86 | 3.5 |
| profile | — | — | mean #529d50 | 0.22 | 3.4 |
| main (gutters and header band) | — | — | mean #489bce | 0.34 | 8.7 |
| composer (all thirds) | — | — | means #e5effa, #e2eefa, #ddedfa | < 0.5 | ≈1.3 |
| feed, top third | — | 0.00 | #e0effb → #d9edfa (opaque) | 0.67 | 1.3 |
| feed, middle third | 32 | 0.21 | #f8f8fb → #e2eef8 | 0.51 | 1.0 |
| feed, bottom third | 64 | 0.07 | #f0f7ff → #b0dbc9 | 0.86 | 1.9 |
| right, top third | 4 | 0.15 | #e4f2fc → #c3e5f9 | 0.58 | 1.7 |
| right, middle third | 48 | 0.64 | #ffffff → #fffff8 | 0.71 | 1.6 |
| right, bottom third | 12 | 0.18 | #e5f2fa → #dbeef7 | 0.78 | 1.6 |
| right-top-card | 32 | 0.25 | #fbfffd → #b1e4f7 | 0.74 | 1.2 |
| right-thumb | 64 | 0.70 | #ffffff | 0.98 | 0.3 |
| right-bottom | 32 | 1.00 | no fill: the blurred plate plus a lift growing from +16/+5/+53 at the top to +48/+44/+68 at the bottom | 0.57 | 2.3 |

The exact fill values at each item's top, centre and bottom are in `fits.json`.
- `analysis/frost-model.png` shows this model painted over the plate.
- `analysis/glass-layer.png` shows what the model does not explain (128 = nothing; the difference is doubled): rims, highlights, icons, sparkles and fine frost texture.

## Rims and corner light

Rims are **double**. Every pane has a bright line at its outer edge (offset 0–1 px) and a second line about 5–7 px inside (`inner_rim_inset` 6 in `layout.json`). Their strength varies by side. `fits.json` → `rims` lists the two strongest peaks per side, as offset px from the edge and +L* over the pane's inside. For example:
- sidebar right edge: +19.5 L* at 1 px and +10.9 at 6 px;
- profile top edge: +32.4 at 0 px and +22.2 at 5 px.

Corners are **unevenly lit**. The table gives the brightest part of each corner's rim band (95th percentile L*), above the pane's own inside:

| pane | inside L* | top-left | top-right | bottom-left | bottom-right |
|---|---|---|---|---|---|
| sidebar | 71 | +17.7 | +25.9 | +12.7 | +21.2 |
| profile | 57 | +30.0 | +39.4 | +22.1 | +28.0 |
| main | 57 | +27.6 | (flare) | +5.9 | +24.8 |
| composer | 94 | +2.1 | +3.3 | +3.0 | +1.5 |
| feed | 93 | +4.7 | +4.9 | −11.5 | −13.1 |
| right | 91 | +6.3 | +6.0 | +4.6 | −0.2 |
| right-top-card | 83 | +15.0 | +12.1 | +10.4 | +12.3 |
| right-thumb | 86 | +10.5 | +7.2 | +8.6 | +5.4 |
| right-bottom | 61 | +30.7 | +24.1 | +27.9 | +24.0 |

The rims over the clear panes take colour from what is under them: they are bluer over the sky and greener over the grass. The milky panes' rims are faint, because the pane is already near white.

## What an earlier lab learned (CSS, one panel, for orientation only)

An earlier set of CSS experiments tuned only the sidebar. Its best version (Save 76) used:
- rims whose colour was sampled from the wallpaper under them;
- per-corner light, TL 1.38 / TR 0.64 / BL 0.26 / BR 0.5, with soft white corner caps TL 0.96 / TR 0.52 / BL 0.28 / BR 0.22;
- a backdrop filter with saturate ≈ 126% and brightness ≈ 109%;
- a faint inner blue depth at the bottom (`inset 0 -16px 28px` of rgba(0, 68, 170, …));
- a matte overlay noise plus a "screen" gloss of diagonal white gradients (168° and 118°).

Every attempt was weakest on the glossy pills, and the measured table above beats these presets where they disagree. On this reference, the sidebar's top-right corner is brighter than its top-left.

## Colour space

Measure and blend in sRGB, the way CSS does and the way these numbers were taken. The starter samples the plate raw (`NoColorSpace`), uses hex colours as written (`ColorManagement` off) and converts nothing on output (`LinearSRGBColorSpace`).

If you switch to `SRGBColorSpace` for both the texture and the output, three.js blends in linear light instead, and white tints come out much lighter over deep blue. Whichever you choose, keep the texture and output settings paired, or the plate itself shifts.
