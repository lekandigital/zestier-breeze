# Aero glass benchmark, round 2: the persistence line

**Status, 2026-12-10 10:49Z: paused by the owner.** ws-1 and ws-2 are complete. ws-3 is partway through its first attempt: 3 h 37 min of work so far, and it was stopped twice by the harness, not by itself. To pick up, read [RESUME.md](RESUME.md).

Round 1 is in `~/Dev/aero-glass-benchmark-2026-12-09`. This round reruns the same three-way test, at the owner's request on 2026-12-10, with one addition to the brief: a "keep going until it looks exactly like the reference" block. It is written the way persist-until-done agent prompts are usually written: OpenAI's `<persistence>` block, Anthropic's "don't stop early" guidance, and the owner's own Codex goal wording.

## What changed from round 1

- **The brief (`starter/BRIEF.md`).** It gains this block right after the brief paragraph. The text is identical to the block in the owner's prompt files (`~/Downloads/Aero Glass Prompt 2 implementation - *.md`).

  ```
  <persistence>
  - You are an agent: keep going until your demo looks exactly like the reference images before you end your turn and hand back.
  - Work in a loop. Screenshot your page at 1535 × 1024, compare it side by side with the references (the whole frame, and the pill enlarged to the size of the pill reference), fix the biggest difference you can see, and screenshot again. Repeat.
  - Only end your turn when you are sure a careful side-by-side comparison shows no visible difference left. "Close", "good enough" and "a working first version" are not done.
  - Never stop or hand back because you hit a problem or are unsure. Work out the most reasonable fix, note the assumption, and keep going.
  </persistence>
  ```

- **The revision prompt (`harness/REVISION.md`).** It gains one sentence: the `<persistence>` instructions apply to that round too.
- **Gemini runs on the box,** as the owner asked ("use the best antigravity gemini model on most effort … its cli is authenticated on the box").
  - The box's `agy` 1.5.27 offers Gemini 4 Hydrogen at low, medium, high and xhigh. It offers no Carbon.
  - It refuses `--effort max` ("gemini-4-hydrogen has no "max" effort").
  - So the best model at the most effort is `gemini-4-hydrogen-xhigh` with `--effort xhigh`, the same setting as round 1.
- **The box's screenshot tool renders WebGL in software.** On Linux, `tools/shoot.mjs` adds `--use-angle=swiftshader --enable-unsafe-swiftshader`, so it never touches the box's GPUs. Without the flags, Chromium picked the NVIDIA card.
  - It is the same Chromium build, 159.0.8154.6 (playwright build 1255).
  - The Mac entrants still get ANGLE Metal on the M5.
  - Every capture the review page uses is made on the Mac, the same way for all three.
- **Its own folder.** This round has its own starter copy, harness and browser copy, so no entrant's tool points into round 1's folder.
  - The audit also flags any path into round 1, the lab, the Repro Kit, the Gemini web files, `misccomputerthings` or the box outside `entrants/ws-2`.

Everything else is unchanged:
- the starter files;
- Three.js 0.180.0;
- the conventions;
- first attempt plus one screenshot-assisted revision;
- the capture and crops;
- blind letters (new letters for this round).

## Lineup

| Workspace | Model | Effort | Runner |
|---|---|---|---|
| `entrants/ws-1` | GPT-6.2 Sol | ultra | Codex CLI 0.172.0 `codex exec` on the Mac (`harness/run-codex.sh`) |
| `entrants/ws-2` | Gemini 4 Hydrogen (`gemini-4-hydrogen-xhigh`) | xhigh (highest offered) | Antigravity CLI `agy` 1.5.27 on the box (`harness/box-run.sh` → `harness/run-agy-box.sh`) |
[line omitted: private]

## Run it

```
harness/run-codex.sh 1            # ws-1 first attempt (Mac)
harness/box-run.sh 1              # ws-2 first attempt: mirror to the box, run detached, wait, mirror back
harness/finish-attempt.sh ws-N 1  # freeze, capture, crops, review-1/ + REVISION.md, audit
harness/run-codex.sh 2            # revision (Codex resumes its thread)
harness/box-run.sh 2              # revision (agy continues its conversation)
python3 -I harness/build_review.py   # blind review page: review/index.html
python3 -I harness/run_record.py     # run-record table
```

`ws-3` is started and resumed from the owner's session, with the round-1 preface (folder path updated) plus the full `BRIEF.md`.

## Where things are

- `PROGRESS.md`: the UTC log.
- `results/ws-N/attempt-K/`:
  - `run/`: command, log, timings, audit;
  - `snapshot/`: the frozen workspace;
  - `capture/`: the harness frames and crops.
- `results/BLIND-KEY.md`: the blind letters. Don't open it before scoring.
- The box mirror is `box:/home/o/aero-glass-benchmark-persist-2026-12-09/`. It holds ws-2, its run folders and the Linux Chromium.
