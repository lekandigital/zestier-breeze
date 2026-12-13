# Resume guide: round 2 (persistence), paused 2026-12-10 10:49Z

Paused at the owner's request ("save what you've done and then pause, i'll resume this later"). Nothing is running on the Mac or the box. PROGRESS.md has the timed log; this file says where things stand and how to pick up.

## Where things stand

| Entrant | Attempt 1 | Revision |
|---|---|---|
| ws-1 (Codex) | Done. 15.8 min; ended on its own, saying exact parity was unfinished. | Done. 9.7 min. |
| ws-2 (Antigravity, on the box) | Done. 15.5 min, 146 tool calls; ended on its own. | Done. 6.1 min. |
| ws-3 (Claude Code) | Stopped twice by the harness, never by the model. 3 h 37 min 49 s of work and 790 tool calls so far; 22 min 11 s of its 4-hour cap left. | Not started. |

ws-3's first attempt, in two segments:

1. **Mac, 03:04:51–05:16:40Z** (7909 s, 558 tool calls). It ran as a subagent of the coordinator session. It was stopped because the Mac's free disk fell below 1.5 GiB (swap had grown to 22.5 GB).
[line omitted: private]

Not built yet:

- the blind review page (`harness/build_review.py`);
- the run record (`harness/run_record.py`);
- the README's results section.

## Decisions waiting for the owner

1. **The rest of ws-3's first attempt.** It kept working for 3 h 37 min and showed no sign of stopping on its own. Pick one:
   - **(a)** End attempt 1 here and record it as a harness stop.
   - **(b)** Resume it for the remaining 22 min 11 s.
2. **ws-3's revision: time limit and account.**
   - The persistence line applies to the revision too, so expect it to use its whole limit. GPT and Gemini took 10 and 6 minutes.
[line omitted: private]
   - claude2 is never used unattended.
[line omitted: private]

## Where everything is

| What | Where |
|---|---|
| This folder (git) | Mac `~/Dev/aero-glass-benchmark-persist-2026-12-09` |
| Box working copy (box runs happen here) | `/home/o/aero-glass-benchmark-persist-2026-12-09`: entrants/ws-2, entrants/ws-3, scratch/ws-3, results/ws-2, results/ws-3, harness/run-*.sh, harness/browsers (Linux Chromium) |
| Full box mirrors of both rounds, made at the pause | `/home/o/aero-glass-mirrors/` (Mac Chromium left out) |
| ws-3's live conversation | Box session `0fc59133-dad7-4d56-8373-636c43e4e5d2` in `/home/o/.claude/projects/-home-o-aero-glass-benchmark-persist-2026-12-09-entrants-ws-3/`. Restored whole at 10:45Z; sha256 `b8ac20525e0739373c21fd60b1d2e9ec2eb41cf1015dbeb8c087966cfa60a4ed`. |
| Copies of that conversation | `results/ws-3/attempt-1/run/box-session-merged.jsonl` (same sha256), on both machines |
| The original Mac subagent transcript | `results/ws-3/attempt-1/run/mac-transcript.jsonl` (sha256 `58220dcd…`), also at `~/.claude/projects/-Users-lekan-Dev-misccomputerthings/918165fe-8cc0-4816-978a-d368516aff27/subagents/agent-a7a898e9eafc4eb12.jsonl` |
| The box run's event log | `results/ws-3/attempt-1/run/box-stream.jsonl` (sha256 `31d7f678…`) |
| ws-3's folder | Identical on both machines. Git: `bdf28c1` starter → `d9e1ab3` (as stopped on the Mac) → `c45e42c` (as stopped on the box). The box copy is the one to run from. |
| ws-3's scratch files | `scratch/ws-3` (as left on the box). `results/ws-3/attempt-1/run/mac-scratch-at-stop.tar` has them as they were on the Mac before the move. |
| The 8 prompts | `~/Downloads/Aero Glass Prompt *.md` (verified byte-identical to a fresh rebuild) and copies in `prompts/`. Generator: `coordinator-scratch/make_prompts.py`. |
| Round 1 | `~/Dev/aero-glass-benchmark-2026-12-09` (complete; the owner's Gemini web attempt is in `gemini-web/`, commit 23be762) |

## How to resume ws-3

### Before any box run

```bash
[line omitted: private]
S=/home/o/.claude/projects/-home-o-aero-glass-benchmark-persist-2026-12-09-entrants-ws-3/0fc59133-dad7-4d56-8373-636c43e4e5d2.jsonl
ssh box "sha256sum $S"   # b8ac2052… unless a later run has added to it; keep a copy before each run
```

### Decision 1(b): finish the first attempt

1. Write a neutral note on the box, for example:

   > [Note from the benchmark harness, not part of the brief] Your run was paused again by a limit on the machine's account, unrelated to your work. Everything is as you left it. Continue where you left off.

2. Run the runner with its own results folder. Don't reuse `1`, which would overwrite the first segment's box files.

   ```bash
   ssh box "cd ~; setsid nohup bash /home/o/aero-glass-benchmark-persist-2026-12-09/harness/run-claude-box.sh 1-cont 0fc59133-dad7-4d56-8373-636c43e4e5d2 <note-file> 1331 > /dev/null 2>&1 < /dev/null &"
   ```

3. Wait for `results/ws-3/attempt-1-cont/run/box-exit-code.txt`.

### Then, either way: finish attempt 1, on the Mac (like the others)

1. Pull ws-3 from the box, which holds the latest copy:

   ```bash
   rsync -a --delete box:/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/ ~/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/
   ```

2. Update `harness/audit.py` for a run that used two machines:
   - Allow `/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3`, `/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3`, the box CLI's own temp folders, and the Mac scratchpad `/private/tmp/claude-501/s/914781595004/scratchpad`.
   - Still flag the coordinator's files in that scratchpad: make_prompts.py, codex_full.py, codex_users.py, gemini-probe, three-pack, webgl-probe.mjs, testsite, shoot-review.mjs.
   - Give it the merged box session, which holds both segments in Claude transcript format.
3. Run the finish script:

   ```bash
   harness/finish-attempt.sh ws-3 1 results/ws-3/attempt-1/run/box-session-merged.jsonl
   ```

   It commits and tags `attempt-1`, takes the snapshot and the Mac capture (Metal, like the others), makes the crops, writes `review-1/` and `REVISION.md` into ws-3, and runs the audit.
4. Push ws-3 back to the box, so it has `review-1/` and `REVISION.md`:

   ```bash
   rsync -a --delete ~/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/ box:/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/
   ```

### The revision (attempt 2), with the cap the owner picks

```bash
rsync -a harness/REVISION.md box:/home/o/aero-glass-benchmark-persist-2026-12-09/harness/
ssh box "cd ~; setsid nohup bash /home/o/aero-glass-benchmark-persist-2026-12-09/harness/run-claude-box.sh 2 0fc59133-dad7-4d56-8373-636c43e4e5d2 /home/o/aero-glass-benchmark-persist-2026-12-09/harness/REVISION.md <cap-seconds> > /dev/null 2>&1 < /dev/null &"
```

Wait for `results/ws-3/attempt-2/run/box-exit-code.txt`. Then:

1. Check the session file is whole (see below).
2. Sync ws-3 back to the Mac.
3. Run `harness/finish-attempt.sh ws-3 2 <whole session copy>`.

### After every box run: check that the session file wasn't split

[line omitted: private]

- Compare the session file's last timestamp and line count with the run's `box-stream.jsonl`.
- Look in `history-conflicts/` for anything new.
- To repair, join the pieces in time order and check that the parent chain is unbroken, as done for `box-session-merged.jsonl`.

### Finally

1. Run `python3 -I harness/build_review.py`. It assigns new letters and renders in light and dark.
2. Run `python3 -I harness/run_record.py`.
   - Sum ws-3's segments: Mac 7909 s plus box 5160 s, then any continuation.
   - Tool calls: 558 + 232 + any continuation.
   - Note both stops.
3. Update the README's results, then the memory note (`aero-glass-model-benchmark`), then commit.

## Rules that still apply

[line omitted: private]
- Never use the box's RTX cards. `run-claude-box.sh` hides CUDA, forces EGL/GLX to Mesa and Vulkan to lavapipe, and unsets the display. `tools/shoot.mjs` uses SwiftShader on Linux.
- Start detached box jobs as `cd ~; setsid nohup … &`, never `cd ~ && …`.
- On the box, `claude` must be `~/.local/bin/claude` (2.1.337). nvm's node folder holds an old npm claude 2.1.220 that can't run Opus 5.5. The runner checks this.
- Never tie the blind letters to models before scoring is exported.
- Log times from `date -u`, never estimates.
- Mac disk: check free space before big copies. The agent-chat-archive backup stores each transcript three times (copy, git object, Git LFS object).

## Seen on 12-10 but not this session's work (left alone)

- `~/Downloads/Aero Glass Prompt * - box.md`: 4 files, made 04:19–04:20Z by another session.
- `~/Dev/aero-glass-benchmark/round-2-persistence/mac.git.bundle` and `own-model-runs/claude-opus-prompt1-14379f65.git.bundle`: written about 05:00Z by another session. `~/Dev/aero-glass-benchmark` is the public archive repo.
