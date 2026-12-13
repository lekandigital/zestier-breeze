# Small glass symbols

`drawing.json` holds the paths and lighting of the 22 navigation, settings and composer glyphs. These paths began with the corresponding emblems in `public/icons.svg`. Edits for the 22 glyphs now belong in this file. Each box lists center x, center y, width and height in CSS pixels. Each path uses absolute SVG moves, lines, quadratic curves, cubic curves and close commands in coordinates relative to the center.

From the project root, run

```sh
python3 tools/icons4/render.py
python3 artifacts/fix4/glyphs/proof.py
```

The first command exports `icons.png` and `icons@2x.png` into `artifacts/fix4/glyphs/`. The renderer requires NumPy, Pillow, OpenCV and Pycairo. It retains dividers and untouched symbols from the existing transparent atlases in `public/assets/`. It draws each replacement path at six samples per CSS pixel per axis, then applies the stroke taper, illumination, bloom, contact shadow and sampling filter appropriate to each output scale. No browser shader changes are needed. To apply a reviewed build, copy only the two exported sprite files to `public/assets/`.

The second command is an offline comparison. It verifies that both sprite sheets remain unchanged outside the 22 symbol boxes, estimates glass behind the earlier icons and checks the new symbols against both the previous Chrome screenshot and the old symbols on the same glass. It uses the independently adjusted cloud estimate for the bell, envelope, compass and bookmark. `metrics.json` lists mean absolute error, root mean square error, 95th percentile and maximum channel error, each measured in 8-bit units. `toolbar.png`, `details.png` and `navigation.png` show enlarged comparisons. Browser screenshots remain authoritative.

The calibration scripts live under `artifacts/fix4/glyphs/`. `extract.py` converts the original page vectors to local path coordinates. `tune.py` evaluates bounded changes to individual drawing and optical parameters. `select.py` assembles the reviewed versions from the saved iterations. Export does not depend on the calibration scripts, screenshots or reference images.

## Feed actions and menus

`actions.json` holds the three sets of feed actions, the nine dot menus and the arrow under the topics list. A path can specify one constant pen width or a list of widths along its Bézier joints. Stroke color, contact shading, bloom and the optical filter are adjustable independently for each placement. The middle activity chart retains its original three-pixel offset.

After the navigation, settings and composer symbols have been installed, run

```sh
python3 tools/icons4/actions.py
python3 artifacts/fix4/actions/verify.py
python3 artifacts/fix4/actions/proof.py tools/icons4/actions.json
```

The new files appear in `artifacts/fix4/actions/`. The verification script checks both scales against the actual sprite bounds and the unchanged atlas regions. It also previews the green repost filter. The enlarged CPU comparisons are `actions-row1.png`, `actions-row2.png`, `actions-row3.png` and `actions-menus.png`. To review the installed version using a full-size browser screenshot, supply its path to `python3 artifacts/fix4/actions/actual.py`.

The two exporters only replace their own symbol boxes. Retain both atlas scales when copying reviewed exports into `public/assets/`. After both sets have been installed, editing just one set preserves all other symbols.

## Final refinements

The final compass, circled More and photo icons are defined in `needle.json`. It takes precedence over the corresponding three symbols in `drawing.json`. The revised curves use tapered strokes, and the darkening under the three dots is cast by the dots themselves. No page texture enters the calculation. Run `python3 tools/icons4/needle.py` for only these three symbols.

To rebuild all 47 symbols together, run `python3 tools/icons4/rebuild.py` from the project root. The two resulting transparent sheets appear under `artifacts/fix4/needle/rebuilt/`. This command retains the existing separator lines and other unchanged regions from the current atlas.
