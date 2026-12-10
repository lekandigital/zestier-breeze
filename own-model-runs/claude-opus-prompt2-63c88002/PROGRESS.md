# Progress (times from `date -u`)

## Status (2026-12-10T10:46Z) PAUSED at the owner's request; resume from "Next" below
- Last verified render: iter-30 (weighted 5.478, pill 4.45; c4ee5d9). Working tree clean. Disk 17 GB free at 10:45Z.
- iter-25 verified the batch a1dc4b7..2c01abc (7.047 -> 6.757); a registered transmission check (tools/transmit.py:
  each detail band regressed on the wallpaper's) then put the frame back to blur 2 (79da329); nav 0, rightcol 1.5 kept.
- iter-26 card tint (box-shadow behind the right-column card, tools/fit_shade.py) -> 6.684.
- iter-27/28 frame tints: signed colour blobs added last inside the element (tools/fit_blobs.py; up to 8 per material,
  slots 42-57), the pill crop weighted 10x for tints 5-8 -> 5.973 / 5.52 (pill 6.18 -> 4.53).
- iter-29/30 pill rim: outer-line blobs (top-rim dip x~1280, peak x~1326), inner-line blobs 1-4 with depth offsets
  (right-cap corner highlights; upper-left inner line at ~3.4 px; faint lower-left), darkL 0.15 (darker ring around
  the left cap) -> 5.478. Shader slots now 63 (58-61 inner blobs, 62 their depths, 41.z darkL).
- Kept as is, on purpose: the pill's right-end cloud texture (the brief wants the centre "mostly clear"; only blur
  level 2 would match the reference's smoothness: tried, flat-interior MAE 3.17 -> 2.95 at best); sidebar tints
  (they would patch the plate's clouds). Plate floor (wallpaper vs reference, bare strips): ~10 at the side edges,
  7.4 top, 18 bottom grass.

## Next (in order)
1. CSS fallback colours (diagnosed 10:44Z, not started). CSS vs WebGL, mean colour: pill (45-63,143-155,214-221) vs
   (6-24,103-116,197-206) = ~+40 R/G; frame above the pill +25; feed rows (182,221,238) vs (224,238,249) = -42 R;
   composer, sidebar, right column fine. Whole frame CSS vs WebGL MAE 14.4. Cause: in CSS every panel painted after
   the frame (pill, gear, composer, feed, rightcol, ...) samples the frame's tinted composite through backdrop-filter
   (the frame is a sibling painted first; .app is not a Backdrop Root), while tools/css_glass.py solves each body
   against the raw wallpaper mean (bg_mean). Planned fix: css_glass.py --calibrate: per material and end (top/bottom
   quarter, 5 px margin, other glass/content rects excluded), recompute the previous solve's (k, a, C), measure the
   CSS output O (shots/css.png) and the WebGL target T (shots/full.png), effective backdrop B' = (O - a C) / (k (1-a)),
   re-solve the body with bg = B' and target T; store B'/T in tools/css-calib.json (plain runs reuse it); iterate 2-3x
   (css shot between); dark theme from ?theme=dark and ?theme=dark&glass=css shots. Frame CSS is a 2-stop vertical
   gradient (no tints/flare): consider more stops. Then loop + check the css row of the pill sheet.
2. Remaining WebGL differences: gear 8.8, sidebar/account rims (8.6-10.8), right-bottom 8.6, left-edge (near floor).
3. Check sheets: regions, checker, css, dark (?theme=dark).
4. node tools/check_keys.mjs; harness capture into checks/final + crops.py; scroll h == viewport h at 1280x800.
5. Docs: NOTES known limits (pill right-end texture kept; tints/blobs WebGL-only, not in the CSS fallback; card tint
   and gap overlays WebGL on the wallpaper only), README (tools: fit_blobs, fit_shade, trial, transmit), memory, hand-off.

## Next commands
```sh
cd ~/Dev/aero-glass-demo-2026-12-09
sh tools/diskok.sh                                   # no Chromium shot below 1.2 GB free
tools/loop.sh 31 "note"                              # next iteration number is 31
python3 -I tools/trial.py "$PWD" 'base|' 'x|MATERIALS.pill = { ...MATERIALS.pill, darkL: 0.2 };'   # single-shot trials
python3 -I tools/fit_blobs.py --glass frame --k 4 --pad 2 --weight-box 1034,34,1407,94,10   # tint candidates
node tools/shoot.mjs --out shots/full.png            # one shot
python3 -I tools/fit_panels.py b10 --fresh           # drop fit (spots); apply: tools/apply_fit.py drop
python3 -I tools/texture.py                          # texture energy ref vs render
```

## Loop history (weighted MAE; see loop/history.csv)
- iter-24: 7.047; 25: 6.757 (batch verified); 26: 6.684; 27: 5.973; 28: 5.52; 29: 5.484; 30: 5.478 (pill 4.45).
- iter-12: 21.01 (placeholders for composer/feed/rightcol); iter-13: 7.93 (all fitted); iter-14: 7.95 (texture);
  iter-15: 7.95 (drops); iter-16: 7.35 (corner bloom + light, gear); iter-17: 7.34 (card spots); iter-18: 7.25 (icons).
- iter-00..10: pill phase, 17.74 -> 6.69 (pill region).
- iter-11: full layout with starter materials, weighted 13.64 (sidebar-top 32, account 44, right-top 30).

## Log
- 2026-12-10T10:46Z paused at the owner's request after iter-30 (5.478); CSS-fallback calibration planned (Next 1);
  scratchpad helpers copied into tools/ (diskok.sh, trial.py, transmit.py).
- 2026-12-10T10:40Z iter-25..29: batch verified (7.047 -> 6.757), frame blur 2 restored, card tint, frame tints (8),
  pill rim blobs -> 5.484. Disk back at 10:13Z.
- 2026-12-10T08:51Z 50-min disk wait ended at 567 MB (swap 16.96 GB, easing); new 2-h wait started; 2c01abc (two sidebar sparkles) also unverified.
- 2026-12-10T08:41Z nine commits of numerically measured, render-unverified fixes (see Status); disk 674 MB.
- 2026-12-10T08:19Z disk 158 MB (swap 17.5 GB): shots stopped; committed the pending batch as unverified.
- 2026-12-10T07:52Z disk back to 2.2 GB (swap files released); 08:00Z down to 995 MB (new swap file).
- 2026-12-10T07:23Z disk 713 MB and falling ~13 MB/min: other agent sessions' transcripts copied by sync jobs
[line omitted: private]
  Not mine to touch; this session avoids image reads (they bloat its own transcript, which is mirrored too).
- 2026-12-10T07:14Z disk 831 MB free, swap 18.6/19.5 GB (top RSS: VS Code 1.5 GB, Chrome, Cursor, agents);
  shots paused, nothing deleted.
- 2026-12-10T03:05:50Z disk check: 9.7 GB free (swap 11.6 GB). Proceeding with small loop outputs; pause with
  the pick-list below ~3 GB.
- 2026-12-10T03:06Z folder created; kit cloned (APFS clones) from the benchmark starter; sha256 of
  references/wallpaper match the lab originals.
- 2026-12-10T03:25Z..04:00Z pill phase (commits bc1228f, 29022f3, eb0beab).
- 2026-12-10T04:09Z iter-11: full layout renders with zero console messages in all three modes.
- 2026-12-10T04:20Z disk fell to 5.2 GB while macOS grew swap (20.5 GB); fits limited to batches of 4.
- 2026-12-10T04:30Z commit 685a030 (full layout, fitter, decorations).

## Notes / assumptions made while working
- Texture through frosted panels is matched by energy, not by pixels: the reference grass under the feed, the
  bottom-right card and the account is larger-bladed than the wallpaper grass, so pixel error rises a little.
- Drops are hand-constrained after the fit: gain 1 (clear bubble), faint = dimmed copy, grass = soft inside +
  light rim. The pixel fit alone (with outlier trimming) had made them milky beads.
- The reference's grass under the account card and the bottom-right card is not the wallpaper's grass
  (misregistered plate); those regions have a high floor, so their fits stop at the rim structure.
- Reference sample just below the compose button is the button's blue glow, not the sidebar glass.
- Lens arc: 1 px of a circle centred (1367.4, -60.1), r 248.1, drawn only right of the right column.
