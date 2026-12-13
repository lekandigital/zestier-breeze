# Wallpaper and glass calibration

All measurements in these studies are offline. The renderer loads the permitted clean wallpaper at its original resolution. It has no access to the mockup, enlarged search image, measurement scripts, intermediate captures or comparisons.

## What the renderer uses

* `public/wall.glsl` and `public/meadow.glsl` register and grade the photograph. The existing scene contains individually drawn foreground blades, light, mist and cloud lobes. The new `bend.glsl` stage bends this version of the photograph. Its cubic spline knots store two displacement coordinates each. They carry no color, opacity, or pixel intensities. The knot spacing on the lawn is 12–16 artboard pixels. The base photograph stays byte-identical.
* `public/breeze.glsl` applies a second set of coordinate displacements in the panels pass before the controls are added. These wisps pass behind the icons. The independent `Loft` and `SunLoft` parameters describe the displaced cloud and light scattering behind the compass.
* `public/sun.glsl` applies directional sunlight, shadow and specular reflection along the curved faces of individual leaves. Each record contains an axis, longitudinal and transverse spread, bow and coefficients for the incoming light. The glints, blades and scattering layers are independent of the geometry of the panel rims.
* `public/polish.glsl` projects reflection and absorption profiles in bevel coordinates. It follows the circular corners and the long sides. A mask keeps the lower rail off passing avatar faces. The highlight at the original Home position follows the state of the selected lens. `public/accents.glsl` contains separate light sources for the beads and diffraction streaks.
* `public/main.js` binds the original photograph to the final wallpaper pass for fine grain. The shader compares a sample with the four surrounding samples in that same clean photo and limits contrast at sharp edges. The alternate background rendering loop bypasses all scenery stages. Its output remains available at full device resolution.
* The material tables in `public` are the editable parameters. Shader loops read their bounds from the tables at runtime. The current artwork is ready to use without rebuilding.

## What the studies test

[West bank](../../artifacts/fix4/grass/West-warp.png), [east bank](../../artifacts/fix4/grass/East-warp.png), [bottom](../../artifacts/fix4/grass/Low-warp.png) and [lower panel](../../artifacts/fix4/grass/Bank-warp.png) compare four images in order. They show the mockup, the prior page, the trial deformation of the unpainted photo and the trial deformation of the graded photo. The bottom study is stacked vertically. The other three run left to right. See [registration measurements](../../artifacts/fix4/grass/warp.log) for the weighted error within each material. The predicted results differ from the final browser capture because the offline warp test approximates the glass transmission and skips some foreground lights. The minimum sampled Jacobian determinants are all positive.

The CPU fitting scripts use images from earlier stages of the project. Run them from the project root. Their generated studies go into `artifacts/fix4/grass`. The actual page and its editable tables are under `public`. Replaying an earlier study is unnecessary for normal use.

| Script | Work |
| --- | --- |
| `warp.py` and `breeze.py` | Optimize geometric knot offsets with travel and compression penalties |
| `guides.py`, `fins.py`, `ridge.py` | Author blade axes and calibrate their illumination against separate passes |
| `returns.py` | Check the cast shadow just outside the bevels and two ground glints |
| `grain.py` and `emulsion.py` | Measure texture frequencies, contrast and coherence with the clean wallpaper |
| `../report4.py`, `../focus-proof.py` and `../evidence4.py` | Produce browser comparisons and evaluate subpixel registration and focus trials |

The three leaf studies call a small CPU renderer. To recompile it run

```sh
g++ -O3 -ffast-math -fPIC -shared tools/field4/leaf.cc -o artifacts/fix4/grass/leaf.so
```

For the other optics see [rim studies](../../artifacts/fix4/borders/calibrated/README.md), [clouds](../../artifacts/fix4/cloud/), [bubbles](../../artifacts/fix4/spheres/) and [icon sources](../icons4/README.md). The installation helpers in these study directories correspond to intermediate revisions. Applying one can roll back a later adjustment. Use the [current verification command](../../README.md#verification) for a fresh capture of the delivered page.

