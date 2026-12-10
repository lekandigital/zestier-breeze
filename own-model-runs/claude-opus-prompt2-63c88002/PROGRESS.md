# Progress (times from `date -u`)

## Status (2026-12-10T04:36Z)
- Pill milestone done (iter-10: pill MAE 6.69 at 1x; mirror vs shader 0.89 inside the pill). `pill.html` is the
  pill-only page; `tools/pill-loop.sh NN "note"` re-checks it.
- Full layout built in `index.html` + `css/aero.css` (measured geometry, reflow variables, my own SVG icons,
  gear icon redrawn from the reference's measurements). Decorations: 11 water drops + bokeh disc (sphere glass),
  3 star glints (WebGL additive; CSS pseudo-element stars), the lens arc (clipped CSS ring), CSS-mode flare layer.
- Materials: one per element where the reference differs (nav, account, composer, feed, rightcol, card-clear,
  card-thumb, card-grass, button, compose, chip, post, avatar, avatar-ring, orb-light, drop, drop-grass,
  drop-faint, bokeh, bubble-blue). Fitted by `tools/fit_panels.py` (numpy mirror of the shader, blur levels,
  free transmission with a 15% floor so the checkerboard always shows, rim lines seeded from measured profiles,
  robust second pass). Applied with `tools/apply_fit.py <material>`.
- CSS fallback is generated from the same materials: `python3 -I tools/css_glass.py` (run after every apply).
- In progress: the second fit batch (frame, sidebar, feed, composer, ... drops); then apply all, set the corner
  radii the fits ask for (`note:` lines from apply_fit), regenerate the CSS, and run the full loop.

## Next commands
```sh
cd ~/Dev/aero-glass-demo-2026-12-09
FITFLAGS="--fresh" tools/fit-all.sh frame sidebar feed composer      # element fits (batches of 4)
for m in frame nav feed composer; do python3 -I tools/apply_fit.py $m; done
python3 -I tools/css_glass.py
node tools/boxes.mjs                                                  # after any geometry change
tools/loop.sh 12 "note"                                               # shots + checks + compare (loop/iter-12)
```

## Loop history (weighted MAE; see loop/history.csv)
- iter-00..10: pill phase, 17.74 -> 6.69 (pill region).
- iter-11: full layout with starter materials, weighted 13.64 (sidebar-top 32, account 44, right-top 30).

## Log
- 2026-12-10T03:05:50Z disk check: 9.7 GB free (swap 11.6 GB). Proceeding with small loop outputs; pause with
  the pick-list below ~3 GB.
- 2026-12-10T03:06Z folder created; kit cloned (APFS clones) from the benchmark starter; sha256 of
  references/wallpaper match the lab originals.
- 2026-12-10T03:25Z..04:00Z pill phase (commits bc1228f, 29022f3, eb0beab).
- 2026-12-10T04:09Z iter-11: full layout renders with zero console messages in all three modes.
- 2026-12-10T04:20Z disk fell to 5.2 GB while macOS grew swap (20.5 GB); fits limited to batches of 4.
- 2026-12-10T04:30Z commit 685a030 (full layout, fitter, decorations).

## Notes / assumptions made while working
- The reference's grass under the account card and the bottom-right card is not the wallpaper's grass
  (misregistered plate); those regions have a high floor, so their fits stop at the rim structure.
- Reference sample just below the compose button is the button's blue glow, not the sidebar glass.
- Lens arc: 1 px of a circle centred (1367.4, -60.1), r 248.1, drawn only right of the right column.
