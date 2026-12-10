# Notes: findings, assumptions and known limits

Measured on `reference/reference-full.png` at 1 ×; all screenshots come from the pinned Chromium 159 at
1535 × 1024, DPR 1.

## What the reference turned out to contain

- **One flare lights everything.** The "asymmetric directional highlights" are one flare at about (940, 30),
  clipped to the frame. The pill's top rim follows the same falloff as the frame around it, so the pill is not
  clearer glass than the frame: one flare field feeds every material.
- **Children see the raw background,** not their parent's glass: the right column's inner card is darker and
  bluer than the column around it.
- **The wallpaper plate has a depth of field.** In bare areas the reference is sharp above y ≈ 520 and blurs below
  it: sigma (wallpaper px) = 0.0037 × max(0, y − 520). Band by band, from gradient energy: 0.8 px at 600–800,
  1.3 at 800–900, 1.4 at 900–960, 1.8 at 960–1024. The renderer blurs its plate the same way (variable-sigma pass);
  the CSS fallback uses a blurred copy masked in from 50.8 % down.
- **The plate is not exactly the supplied wallpaper.** In bare areas the reference differs from `wallpaper.png` by
  5–14 levels (MAE): the sky is darker at the top right, the grass blades are larger, and the 20 px gap between the
  sidebar and the frame is 30–40 levels brighter with no cloud at y ≈ 600. Per the plan this is not chased; those
  regions keep a floor of about 7–12 MAE that no material can remove.
- **Rims are thin lines over clear glass.** The sidebar's rim is an outer line, a darker gap, a thin bright line
  about 7 px in, then a soft band fading inward. The frame's top and bottom edges carry lines at about 0.5, 2.7
  and 5.7 px in (strongest at the top-left); its left edge has only the outer line.
- **Each drop is different.** b3 (sidebar) is a saturated blue bead with a dark-blue outline; b10 a clear soap
  bubble; b1 and b9 each their own mix. They have separate materials.

## How the materials were matched

Each surface's material is fitted to the reference by `tools/fit_panels.py`: a numpy mirror of the shader, with
the non-linear shape parameters found by coordinate descent and the colours by ridge least squares. Lessons that
changed the results:

- **The fitter must draw exactly what the renderer draws.** Two mismatches cost real error until fixed:
  (1) a colour the fit does not solve was counted as zero, while the renderer draws it with the base material's
  value (a drop's white haze), so a fitted bead rendered as a bright cyan sphere (its MAE 18 → 6.8 once fixed);
  (2) the shader adds the outer glow as light and WebGL clamps fragment colours at 0, so a negative glow cannot
  darken anything: the solve now holds it at 0 or above, and darkening outside an edge uses the dark ring.
- **Squared error prefers milk where texture cannot be matched.** Near a rim, the grass behind the glass cannot
  be predicted pixel for pixel (the plate differs), and a uniform haze minimises squared error there, so free fits
  turned the reference's crisp lines into a milky band. The sidebar's thin line came back once the model had a
  separate term for the soft band (the material's glows only run from the top and bottom edges).
- **Degenerate colour solutions.** A free haze weight let one fit trade a −267 red bias for a magenta haze: the
  same picture in WebGL, a purple button in the CSS fallback. The haze is now held near the physical solution.

## Known differences that remain

- **Frame rim lines.** The frame shows the outer line and a softer inner structure; the reference's three thin
  lines at the top-left are not reproduced. A constrained fit was tried and reverted: it scored worse and lost the
  lines entirely.
- **Gaps between panels.** The 13 px strip between the composer and the feed, and the gap between the composer and
  the right column, are 17–25 levels darker than in the reference. The frame's material is fitted mostly on its
  open strips, so these interior gaps are extrapolated.
- **The gear's second ring, and the glass around the gear.** The reference's inner ring sits 2–2.5 px in at the
  bottom, 3–3.5 px on the upper diagonals and ~4.5 px at the top (measured on radial profiles). The material can
  now place a ring deeper on one side (innerPosY, line2PosY: depth terms in the normal's y), but a refit with them
  free did not improve the gear (rim 9.75 -> 9.34, inner band 6.1 -> 6.5), so the old fit stays. Most of the gear
  region's error is the frame glass around it: within 30 px the reference is ~18 levels less green and ~14 less
  blue than ours (MAE ~14), a local darkening the frame's planar body cannot follow.
- **CSS fallback.** It approximates each material with one `backdrop-filter` and a tinted gradient. Materials whose
  fitted body is brighter than white before the haze mix (the feed, bias ≈ 306) come out flatter than in WebGL,
  and refraction is WebGL-only (the CSS mode draws its own simpler flare and star glints).
