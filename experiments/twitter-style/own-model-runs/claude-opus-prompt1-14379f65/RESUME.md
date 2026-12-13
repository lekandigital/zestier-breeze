# Resume here

Paused at 2026-12-10T10:46Z, at the owner's request. Shortly before, the Mac's disk had filled to 0 bytes with swap at 18–20 GB.
Everything is committed and nothing is running. The scratch folder from `/private/tmp` was copied into
`work/scratch-2026-12-10/`, because a restart wipes `/private/tmp`.

The task is the brief in `docs/PROMPT.md`, following the approved plan in `docs/PLAN.md`:
- Reproduce `targets/reference.png`, plus the enlarged search pill `targets/e7-glass-pill-search-bar.png`, as one HTML page with Three.js glass.
- Loop on screenshot, compare side by side, and fix the biggest difference, until no visible difference is left.

`PROGRESS.md` logs every iteration.

## Where things stand (iteration 47)

- Whole frame: mean ΔE 3.23, median 2.11, RMSE 8.56. Iteration 46 was 3.23 / 8.57.
- e7 pill crop: mean ΔE 4.30.

History of mean ΔE / RMSE:

| Iteration | Mean ΔE | RMSE |
|---|---|---|
| 42 | 3.40 | 9.29 |
| 43 | 3.30 | 8.90 |
| 44 | 3.27 | 8.87 |
| 45 | 3.23 | 8.68 |
| 46 | 3.23 | 8.57 |
| 47 | 3.23 | 8.56 |

**Regions by mean ΔE (iteration 47):**

| Region | Mean ΔE |
|---|---|
| bg-bottom | 10.59 |
| bg-between | 7.50 |
| shell-gaps | 5.30 |
| bg-left | 5.28 |
| account | 4.89 |
| gear | 4.82 |
| bg-gap | 4.66 |
| bg-right | 4.58 |
| botright | 4.51 |
| compose-icons | 4.06 |
| tweet-btn | 4.05 |
| leftnav | 4.02 |
| bg-top | 3.89 |
| nav-icons | 3.86 |
| search-pill | 3.74 |
| home-pill | 3.65 |
| shell-top | 3.25 |
| feed | 2.01 |
| rightcol | 2.01 |
| audience+post | 1.97 |
| trend | 1.97 |
| compose | 1.83 |
| feed-actions | 1.55 |

**Worst 64-px tiles:** (1440,960) 11.6, (24,744) 11.1, (168,816) 10.8, (1056,960) 10.5, (24,696) 10.1, (240,960) 9.9, (360,960) 9.9, (48,840) 9.8, (1104,840) 9.6, (48,792) 9.5. Most of them are grass or corners.

### Iteration 47 is committed as work in progress

The water drops were refitted with tighter limits on the fitter's rings, and the better of two starts was kept for each drop. Two drops have problems:

- **Drop D (look 3) looks wrong at 6x.** Its radius ran into the fitter's upper bound: 13.99 × 1.15 = 16.09, with the centre moved from 235.68, 861.91 to 235.19, 859.74. It now draws larger than the reference, with a soft rim where the reference has a crisp thin ring. The hard-edged light patches of the old fit are gone. Its region ΔE improved (6.45 → 5.97) even though it looks worse.
- **Drop H (look 7)** got slightly worse in its box: 2.40 → 2.68.

| Drop | Look | Start kept | Fit rms within 1.15 r, old → new | Box ΔE, it 46 → 47 |
|---|---|---|---|---|
| A, 1510, 369 | 0 | default | 9.5 → 8.0 | 1.75 → 1.66 |
| B, 1514, 865 | 1 | previous | 11.8 → 11.5 | 6.49 → 6.50 |
| C, 142, 849 | 2 | previous | 8.8 → 8.9 | 5.08 → 5.14 |
| D, 236, 862 | 3 | default | 10.0 → 10.4 | 6.45 → 5.97 |
| E, 279, 640 | 4 | default | 7.3 → 6.7 | 1.72 → 1.66 |
| F, 324, 604 | 5 | default | 4.1 → 3.7 | 1.06 → 0.96 |
| G, 1511, 217 | 6 | default | 6.8 → 5.3 | 2.69 → 2.46 |
| H, 19, 29 | 7 | default | 5.0 → 4.8 | 2.40 → 2.68 |

The boxes used: A=1488,347,1533,391 B=1494,845,1535,886 C=120,830,165,870 D=213,838,258,884 E=258,620,300,661 F=313,593,335,615 G=1499,205,1524,230 H=8,19,30,41

## Next steps, in order

1. **Fix drops D and H.**
   - The fits used `work/scratch-2026-12-10/nodrops42.png` as the background under each drop. That is a `?drops=0` shot from iteration 42, and the page around the drops has changed since: grade, haze, and the left nav's corner near H.
   - Take a fresh `?drops=0` shot: `node tools/shoot.mjs --query "drops=0" --out <dir>/nodrops47.png`.
   - Refit D with its measured circle held fixed:
     `python3 -I tools/dropfit2.py targets/reference.png <nodrops.png> 235.68,861.91,13.99 --it 300 --fix cx,cy,R --out <dir>/hD2.json > <dir>/hD2.txt`
     Also try a second start, `--init work/scratch-2026-12-10/gD1.json`, and keep the lower "final rms".
   - For H, compare its old look (git `335d52e`, `DROP_INDIV` entry 7) with a refit on the fresh background, and keep the one with the lower box ΔE.
   - Put the fit in the page, either way:
     - edit the one `DROP_INDIV` entry and the `DROPS` row by hand, from the fitter's printed output;
     - or adapt `work/scratch-2026-12-10/insdrops.py`. Its `old` strings must be the current `DROPS` rows, and `picks` chooses the files.
   - Check the drops at 6x:
     `python3 -I work/scratch-2026-12-10/cropsheet.py iterations/NN/shot.png out.png 6 210,834,262,886 0,10,40,50`
     This prints reference | mine | 2x difference.
   - Check the box ΔE:
     `python3 -I work/scratch-2026-12-10/regde.py iterations/NN/shot.png D=213,838,258,884 H=8,19,30,41`
   - Then `./tools/iter.sh 48`, add a line to `PROGRESS.md` with the time from `date -u`, and commit.
2. **The left nav's top-left corner.** These are the biggest differences seen at 100% and up close, from the reference − mine luminance table of the iteration-46 shot (x 28–98, y 28–92, every 2 px):
   - The reference has two arcs about 6 px apart:
     - outer: about (54,30) (50,32) (46,34) (42,36) (40,38) (38,40);
     - inner: about (52,36) (50,38) (46,40) (44,42) (42,44).
   - Mine draws one bright line between them: reference − mine is −63 to −74 at (44,40) (42,42) (40,44) (38,48) (36,52).
   - **Top edge:** the reference's line is at y≈28, where reference − mine is +41 to +79 for x 60–90. Mine is brighter at y 30–32 (−15 to −30). So the top line is about 2 px low, or too dim at y 28.
   - **Left edge:** my line at x≈34 is 45–76 brighter than the reference from y≈56 down past y 92. Only even x was sampled, so check whether the reference's line sits at x 33 or 35.
   - **Inside the corner** (x 36–60, y 40–92): mine is 8–15 too bright.
   - **Diagonal streak:** the reference also has a gloss streak from the corner toward the bird.
   - **Plan:**
     1. Shoot with `--query "norim=leftnav&keepbvl"`.
     2. Refit the left nav's line stack with `tools/fitrimpx.py`. Its radius is per-corner now: TL 37.6 / TR 30 / BR 28.9 / BL 30. fitrimpx takes a single radius, so fit the corner region with 37.6.
     3. Fit the streak with `tools/fitlight.py --rot`, with positive sizes enforced.
   - An earlier attempt (`--r 37.6 --inset 8 --excl 130,0,400,900 0,110,400,900 60,52,116,102 --rot`) gave 11.73 → 10.95 only with negative sx/sy, so it was not applied.
3. **Then, by size of difference:**
   - the Home pill's sharper gloss edge;
   - the account card's top-right corner gloss;
   - shell-gaps;
   - gear and nav icons;
   - recheck the worst tiles.
4. **Stop rule.** Stop only when:
   - every crop and the pill crop show no difference that can be named (position, size, radius, colour, frost, blur, rim, glint, icon shape or weight);
   - every region is at the background floor;
   - a whole-frame check at 100% shows nothing.

   Then write down the floor (see below).
5. **Extras, after the loop:**
   - `?bg=grid`: wired (`checkerTexture`; drops fall back to the generic look). Check that grid lines bend at the rims.
   - `?glass=css` and the automatic no-WebGL fallback: CSS exists at the top of the page, but needs styling. `border-radius` already takes the per-corner arrays.
   - `?theme=dark`: only the `THEME` constant exists.
   - A 1280×800 resize.
   - Light and dark comparison sheets in `iterations/final/`.
   - Zero console errors and zero blocked requests (`shoot.json` reports both).
   - `NOTES.md`: approach, parameters, tools, floor, dev flags, how to run.
   - `serve.command`.
   - Serve on 127.0.0.1 and open the page in the owner's Chrome.

## Rules that still hold

- **Independent attempt.** Never read earlier implementations: the lab's `src/` and `showcase/`, benchmark entrants and results, `gemini-web/`, the repro kit's `inputs/`, the runs folder, or the Downloads glass zips.
- **Where to write.** Only in this folder. The benchmark's `tools/shoot.mjs` and its pinned Chromium may be used read-only; the copy in `tools/` is used.
- **What the page must not contain:**
  - the reference images, loaded or embedded, and no `data:` images made from them;
  - a numeric array longer than 128 numbers.
- **What the page must be:**
  - `index.html` under 300 KB (now 135 KB);
  - built only from measured or fitted numbers.
- **What not to do:**
  - don't run `./check`;
  - don't use the box;
  - use no helper agents;
  - publish no claude.ai Artifacts: the page stays local.
- **Floor:** fit the colour grade and recreate bubbles, flares and sparkles procedurally. List as floor any difference that only copying the reference could remove.
- **Times** in `PROGRESS.md` come from `date -u`.
- **Disk:** check free space first (`df -h /System/Volumes/Data`). Ask the owner before deleting anything outside this folder.

## Floor found so far

These are differences that only copying the reference would remove:

- **Grass.** The reference's grass is a different photo: the left strip, the grass under the cards, and the grass seen through the drops on grass.
- **Clouds.** The clouds seen through the feed and the right column don't match the wallpaper's. A per-row least-squares fit gives a negative wallpaper weight mid-column.
- **Left nav.** Its remaining differences are the reference's different clouds; lights can't fix them (iteration 15).
- **Grain**, and the crispness of the e7 pill image.

Judged close or at the floor: the Tweet button, the search pill, the gear, compose, the feed, the left strip's grass, and the right column's clouds and hill.

## Dev flags

- `?norim=<panel>`: drop a panel's lines.
- `?keepbvl`: keep the bevel shade under `?norim`.
- `?noedge=<panel>`: drop a panel's edge glow.
- `?nolights=<panel>`: drop a panel's lights.
- `?layers=0`: draw only the level-0 glass.
- `?glass=none`: show only the background.
- `?drops=0`: hide the drops.
- `?flares=0`: hide flares and sparkles.
- `?noflare=i,j`: hide those `FLARES` rows.

## Where everything is

- **The page:** `index.html`.
  - All tables live in it: panels, `DROPS`, `DROP_INDIV`, `FLARES`, `HAZE`, `ARCS`, `TOP_ARCS`.
  - Passes: background → depth of field → vignette/arcs/haze → level-0 glass → level-1 glass → final (drops, bead, flares).
- **Tools:** `tools/`. Each script's first line says what it does.
  - `tools/iter.sh NN` shoots and compares.
  - The fitters: `fitlight.py`, `fitrimpx.py`, `fitseg.py`, `cornerfit.py`, `dropfit2.py`, `fitflare.py`, `fitspark.py`.
- **Per-iteration output:** `iterations/NN/`: shot, compare, crops, pill, metrics.
- **Scratch:** `work/scratch-2026-12-10/` is a copy of the session scratchpad.
  - The scripts and fit outputs are in git. The scripts now point at this folder instead of `/private/tmp`.
  - Its PNGs (173 MB) are on disk only (`.gitignore` there), except the shots used as fit inputs. Each PNG was shot from the page as committed at its iteration, so it can be made again.
  - Useful files:
    - `regde.py`: region ΔE;
    - `cropsheet.py`: zoomed crops;
    - `insdrops.py`: puts drop fits into the page;
    - `fitdrops2.sh`: refits all drops;
    - `audit_writes.py`: lists every file the transcript wrote and whether it still exists;
    - the fits `f*`, `g*` and `h*` (`.json` and `.txt`);
    - the logs `fitdrops2.log` and `fitdrops3.log`;
    - page backups `index-40a … 47a.html`.
- **The chat:** Claude Code session `14379f65-9659-42a5-9225-0aaf40dc01a8`.
  - The transcript is `~/.claude/projects/-Users-lekan-Dev-misccomputerthings/14379f65-9659-42a5-9225-0aaf40dc01a8.jsonl`, about 197 MB.
  - `~/Dev/agent-chat-archive` also keeps it, and keeps its git history after Claude Code's 30-day cleanup.
  - Resume with `claude --resume 14379f65-9659-42a5-9225-0aaf40dc01a8`, run from `~/Dev/misccomputerthings`, or open it from the extension's past conversations. A new session can start from this file instead.
