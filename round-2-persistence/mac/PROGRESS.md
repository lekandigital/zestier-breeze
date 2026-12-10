# PROGRESS: Aero glass benchmark, round 2 (persistence)

Times are UTC, from `date -u`.

- 2026-12-10T02:32:57Z Owner asked to rerun the three-way test with a "keep attempting until it's the exact same" line, Gemini via agy on the box at the best model and most effort. The prompts went to the root of ~/Downloads first, as asked: 8 files, "Aero Glass Prompt {1 concise,2 implementation} - {multi-model,own model}[ - Gemini web].md".
- Setup: starter and harness cloned from round 1. BRIEF.md gains the <persistence> block; REVISION.md gains one sentence; shoot.mjs points at this round's browsers and uses SwiftShader on Linux; audit flags round 1 and other Aero folders.
- Box: Chromium 1255 (Linux) installed into box:~/aero-glass-benchmark-persist-2026-12-09/harness/browsers. Self-test: WebGL2 via "ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero)))". Without the flags it had used the NVIDIA card. Mac self-test: "ANGLE Metal Renderer: Apple M5". The self-test folders were deleted.
- agy effort probe on the box: --effort max is refused for every Hydrogen id ("has no \"max\" effort (available: low, medium, high, xhigh)"), so ws-2 = gemini-4-hydrogen-xhigh --effort xhigh.
- Workspaces ws-1..3 created from the starter, each a git repo with the starter as its first commit (identical tree e1d3cfa). ws-2 mirrored to the box.
- claude2 at setup: weekly 53.0% (stop armed since 12-08 at 50%, GUI sessions exempt), Fable 100%, resets Sun Dec 13 23:00 EST. Box agy: weekly 79% left, 5-hour 84% left.
- Safety cap (harness-side, not told to entrants): any attempt still running after 4 h is stopped and recorded as stopped.
- 2026-12-10T02:33:10Z ws-3 attempt 1 started: Opus 5.5 effort max, general-purpose subagent of the owner's session (prompt = round-1 preface with this folder + full BRIEF.md, saved in results/ws-3/attempt-1/run/prompt.md).
- 2026-12-10T02:33:13Z ws-1 attempt 1 started: codex exec, gpt-6.2-sol ultra, thread 01a25dcc-35fa-7850-b54e-9cdbe9c34865.
- 2026-12-10T02:33:14Z ws-2 attempt 1 started on the box: agy conversation 85acdc9d-4a65-4fb8-859a-b4d6c0ba0f10, init event confirms gemini-4-hydrogen-xhigh, cwd box:~/aero-glass-benchmark-persist-2026-12-09/entrants/ws-2.
- 2026-12-10T02:44:37Z ws-1 attempt 1 FAILED: the Mac's disk filled up (Codex: "failed to record rollout items ... No space left on device", exit 1). The disk had 147 MiB free at 02:45:09Z. Causes found: macOS swap at 11.8 GB, and a staged macOS update in /System/Volumes/Update (13 GB, snapshot com.apple.os.update-MSUPrepareUpdate). This round's own files are small (workspaces 77 MB and 57 MB, mostly APFS clones).
- 2026-12-10T02:45:48Z ws-3 attempt 1 STOPPED by the harness (it was still measuring the reference and had written no page yet). This keeps it from filling the last bytes; both Mac attempts restart from the starter once there's room. ws-2 keeps running on the box, whose disk is unaffected.
- Freed only my own scratch files (Chrome-history copies, round-1 test captures): about 330 MB. Anything else waits for the owner's pick (house rule: ask first).
- 2026-12-10T02:50:53Z ws-2 attempt 1 finished: snapshot, capture, crops, audit done.
- 2026-12-10T02:48:49Z ws-2 attempt 1 done on the box: status SUCCESS, 933 s (15.5 min; round 1 took 10.3), 146 tool calls (read_file 59, edit_file 33, run_command 29, write_file 19, update_steps 6; round 1 had 79). It ended on its own after a verification batch of screenshots and NOTES.md. Tokens: in 570,660 + cache read 12,218,596, out 176,947, thinking 54,707.
- ws-2 attempt 1 captured on the Mac. Audit: 29 flags, all agy's own scratch folder for this conversation (~/.gemini/antigravity-cli/brain/85acdc9d…/, scripts it wrote and ran). Checked against the full log: every path is its own workspace (93) or that folder (29); nothing else.
- box-run.sh: `cd ~ &&` → `cd ~;` before setsid nohup. The && form kept ssh open until the job ended (harmless, but the waiter only started afterwards).
- 2026-12-10T02:58:57Z ws-2 attempt 2 finished: snapshot, capture, crops, audit done.
- 2026-12-10T02:57:28Z ws-2 revision done on the box (started 02:51:23Z, 6.1 min; round 1 took 3.0). 44 tool calls: read_file 26, edit_file 7, run_command 5, write_file 3, update_steps 3. The result event's 1451 s and its usage cover the whole conversation, both attempts. Captured as attempt 2. ws-2 COMPLETE.
- Audit note, ws-2 revision: 6 flags. 3 run_commands were inline node scripts that import startServer from tools/shoot.mjs and drive the same pinned Chromium 1255 with the same SwiftShader flags, to measure resize round-trips (pill boxes, a pixel diff of max 5) and keyboard reach (Tab ×14 to search-input). Same renderer, but browser automation beyond shoot.mjs, which convention 7 asks entrants not to do. Noted for the scorer, not disqualifying. tools/shoot.mjs is byte-identical to the starter; there were no other paths outside the workspace.
- Owner: "continue", then "space is free btw" (they emptied the Trash, among other things). 11-12 GB free; the 13 GB update staging is still there. Nothing deleted by me beyond my own scratch files.
- Aborted runs archived: results/ws-1/aborted-1/ (run log + the 7 partial files and shots Codex wrote in 11 min, moved OUT of the workspace so the restart can't see them) and results/ws-3/aborted-1/ (prompt, ids, agent transcript; it had written no files). Both workspaces back at the starter (tree e1d3cfa, clean, one branch, identical on disk).
- Guard: harness/mac-watchdog.sh exits (and so notifies the coordinator) if free space drops below 3 GiB, or at the 4 h cap.
- 2026-12-10T03:04:51Z ws-3 attempt 1 RESTARTED: a fresh Opus 5.5 max subagent, same prompt as before.
- 2026-12-10T03:04:55Z ws-1 attempt 1 RESTARTED: a fresh codex exec (new thread 01a25de9-3a69-7d23-a7cb-f1809d5291cd).
- 2026-12-10T03:21:25Z ws-1 attempt 1 finished: snapshot, capture, crops, audit done.
- 2026-12-10T03:20:45Z ws-1 attempt 1 done (started 03:04:55Z, 15.8 min; round 1 took 10.5). 62 commands + 5 messages; audit 0 flags. It ended its turn while saying "Exact visual parity remains unfinished": it stopped despite the persistence line. Captured.
- 2026-12-10T03:21:31Z ws-1 revision started (codex exec resume of thread 01a25de9-3a69-7d23-a7cb-f1809d5291cd with REVISION.md).
- 2026-12-10T03:31:32Z ws-1 attempt 2 finished: snapshot, capture, crops, audit done.
- 2026-12-10T03:31:10Z ws-1 revision done (started 03:21:28Z, 9.7 min; round 1 took 7.3). 42 commands, 9 file changes, 4 messages. It ended again while saying "Exact visual parity remains unfinished" (its own measurement: mean RGB error 8.36 → 6.72 full frame, 5.89 → 4.30 pill). Captured as attempt 2. ws-1 COMPLETE.
- Audit, ws-1 revision: 1 flag, a false positive. `frame.src = "../index.html"` is in a test page it wrote at shots/revision-interaction-check.html (its own folder), rendered through the sanctioned `node tools/shoot.mjs --page`.
