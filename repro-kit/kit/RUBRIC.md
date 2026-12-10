# Human rubric: blind, 8 criteria, 1–5 each (40 points)

Score every finished run blind, before you look at the automated scores or the names.

## How

1. Rebuild the board, then open the **blind** board:
   - Mac: `~/Dev/aero-glass-repro-runs/_board/scoreboard-blind.html`
   - box: `~/aero-glass-repro/board/scoreboard-blind.html` in the box's Chrome

   Runs appear as "Run A", "Run B" and so on. Baselines keep their names: they are anchors, not contestants.
2. For each run, open its **final** check.
   - Use **side by side**, then **swipe** and **flicker** against the reference.
   - Then **liveness (swapped plate)** and **grid plate** for criterion 8.
   - Look at the **detail sheets** (light and dark) for the close-ups.
3. Copy `rubric-template.json` (written beside the board) to `rubric-scores.json`. Fill in the eight numbers and a line of notes per run, then rebuild the board. Totals appear in the "rubric /40" column. The names are mapped back from `blind-key.json`: don't open that file until you are done.

## The criteria

| # | criterion | 1 | 3 | 5 |
|---|---|---|---|---|
| 1 | **First impression**: does it read as the reference at a glance? | a different design | the same UI, but clearly a rough copy | could pass for the reference at thumbnail size |
| 2 | **Frost & material**: milky vs clear panes, blur amount, tints and gradients (the feed fading to grass) | flat or wrong materials | the right materials, with wrong amounts | each pane's frost and gradient matches |
| 3 | **Rims & edge light**: thin double rims, rims lit by the plate below, uneven corner glints | no rims or heavy borders | rims present, but uniform | crisp double rims with lit, uneven corners like the reference |
| 4 | **Glossy pills & buttons**: Home, Compose, search, audience, post, gear, more-chevron | flat fills | the gradient is right, the gloss is weak | real gloss: specular band, depth, rim |
| 5 | **Bubbles, flares & sparkles** | missing | present but stickered on | they refract, catch light and sit in the scene |
| 6 | **Icons & small details**: icon shapes and colours, dividers, avatars, toolbar | missing or wrong | mostly right, some off | faithful set, right weights and colours |
| 7 | **Layout fidelity**: positions, sizes, radii | visibly off | close, with some misalignment | matches the overlay within a few px |
| 8 | **Live glass**: over the swapped and grid plates, does it behave like glass? | painted (nothing changes) | changes, but reads flat | convincing refraction and frost over any backdrop |

Use whole numbers. If a run is marked NOT VALID by the scorer, still score it, but write "invalid" in its notes; it is excluded from the comparison.
