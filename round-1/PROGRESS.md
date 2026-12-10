# Progress log (UTC from `date -u`)

## Status
- ALL SIX ATTEMPTS COMPLETE and captured. Blind review page: review/index.html (rebuild with `python3 -I harness/build_review.py`). Blind key: results/BLIND-KEY.md (open only after scoring).
- Not done: scoring (owner), optional Blender lighting study (outside the scored runs).

## Log
- 2026-12-09T23:49:46Z root created; playwright-core 1.65.2 + Chromium 159.0.8154.6 (build 1255) pinned in harness/.
- three@0.180.0 tarball sha512 matched registry integrity; build/ + examples/jsm/ vendored in starter.
- prep_assets.py: checkerboard (16 px) + reference geometry (pill crop box x 1034.45 y 34.40 372.63x59.10, RMSE 3.09/255).
- shoot.mjs, capture.mjs, crops.py smoke-tested on a throwaway page in the scratchpad (all scenarios ok, crops aligned).
- Fairness probes: Codex memories feature is off; codex browser/computer-use/plugins/image-gen/web-search disabled by flags for runs; Claude gets --no-chrome + WebSearch/WebFetch denied; agy relies on the brief.
- Gemini 4 Carbon not offered to this account (agy models = Hydrogen low..xhigh); substitute gemini-4-hydrogen-xhigh. Gemini CLI 0.26.0 needs GOOGLE_CLOUD_PROJECT for this account, not used.
- 2026-12-10T00:03:04Z three identical workspaces created (entrants/ws-1..3, each a git repo with the starter as first commit).
- 2026-12-10T00:03:09Z ws-1 attempt 1 started (codex thread 01a25d42-d1c8-7911-a20a-314731ac460c).
- 2026-12-10T00:03:10Z ws-2 attempt 1 started (agy conversation 52289339-2851-4f2c-b49f-27f5ba295cc5, model gemini-4-hydrogen-xhigh confirmed in init event). agy's own browser_* tools are loaded (no flag to remove them); the brief tells it to use tools/shoot.mjs only.
- harness/audit.py, finish-attempt.sh, build_review.py + review-template.html written and tested (fake data in scratchpad; light + dark render clean).
- 2026-12-10T00:13:49Z ws-2 attempt 1 finished: snapshot, capture, crops, audit done.
- 2026-12-10T00:14:31Z ws-1 attempt 1 finished: snapshot, capture, crops, audit done.
- 2026-12-10T00:13:26Z ws-2 attempt 1 done (started 00:03:10Z, ~10 min; 79 tool calls; 399k tokens incl. 57k thinking; audit 0 flags). Files: index.html, styles.css, src/, NOTES.md.
- 2026-12-10T00:13:41Z ws-1 attempt 1 done (started 00:03:09Z, ~10.5 min; 34 commands; 2.45M input tokens (2.38M cached), 28k output incl. 7.7k reasoning). Files: index.html, style.css, app.js, glass.js, icons.js, NOTES.md. stderr: Codex's own command policy rejected 2 cleanup commands (rm -f of its temp probe files). Audit: 3 flags, all false positives (probe pages in its own shots/ linking ../index.html).
- Both captures valid (pill boxes at x 1046 y 42; keyboard reach 15 and 16 Tabs; resize round trip 0.00% changed). review-1/ + REVISION.md written to both workspaces.
- 2026-12-10T00:14:01Z ws-2 revision started (same agy conversation 52289339…).
- 2026-12-10T00:14:41Z ws-1 revision started (same codex thread 01a25d42…).
- 2026-12-10T00:17:17Z owner: "just do opus 5.5 highest setting". ws-3 switched from Fable 5.2 max to Opus 5.5 max, run as a subagent of this session (claude -p is blocked on claude2). By-hand launcher removed.
- 2026-12-10T00:17:56Z ws-2 attempt 2 finished: snapshot, capture, crops, audit done.
- 2026-12-10T00:17:04Z ws-2 revision done (started 00:14:01Z, ~3 min; 29 tool calls; audit 0 flags). Captured as attempt 2. ws-2 COMPLETE.
- 2026-12-10T00:17:17Z ws-3 attempt 1 started: Opus 5.5 effort max, general-purpose subagent of this session (prompt = folder preface + full BRIEF.md). Transcript path + agent id in results/ws-3/attempt-1/run/.
- 2026-12-10T00:22:27Z ws-1 attempt 2 finished: snapshot, capture, crops, audit done.
- 2026-12-10T00:22:00Z ws-1 revision done (started 00:14:41Z, ~7.3 min; 34 commands, 7 file changes, 1 collab "wait" call with no receivers (a pause, no helper agent); 8.34M input tokens (8.19M cached), 44.8k output incl. 14k reasoning). Audit: 1 flag, false positive (iframe probe in its own shots/ linking ../index.html). Captured as attempt 2: 0 errors, 0 blocked, search now 1 Tab from page start (was 16). ws-1 COMPLETE.
- 2026-12-10T01:05:07Z ws-3 attempt 1 finished: snapshot, capture, crops, audit done.
- 2026-12-10T01:04:42Z ws-3 attempt 1 done (started 00:17:17Z, ~47 min; 184 tool calls: Bash 95, Read 75, Write 6, Edit 8; all 327 assistant replies from claude-opus-5-5; subagent tokens 219,556 per the agent's own report). Audit: 3 flags, false positives (relative ../assets and ../vendor paths in its own css/js). Capture: 0 errors, 0 blocked, pill x 1045.5 y 42 349x42, 15 Tabs to search, resize round trip 0.00%. Transcript copied to results/ws-3/attempt-1/run/transcript.jsonl.
- 2026-12-10T01:05:19Z ws-3 revision started (REVISION.md text sent to the same agent, which resumed with its context).
- audit.py: Claude usage now de-duplicated by reply id (transcripts repeat usage per content block).
- 2026-12-10T01:31:57Z ws-3 attempt 2 finished: snapshot, capture, crops, audit done.
- 2026-12-10T01:31Z ws-3 revision done (agent-measured 26.1 min, 87 tool calls: Bash 66, Read 21; context compacted once mid-revision; audit 0 flags). Captured as attempt 2: 0 errors, 0 blocked, one WebGL context (was two). ws-3 COMPLETE.
- audit.py: revision split now matches "Revision round." anywhere in a user text message (the subagent got it wrapped as "The coordinator sent a message while you were working: ...").
- Final review page built (6 attempts, light + dark render with no console errors). README run record added (harness/run_record.py).
- 2026-12-10T02:28:23Z Owner's Gemini web attempt moved here (only moved, unchanged) into gemini-web/: gemini-code-1796862194625.html (Chrome download 19:23 EST from a sandboxed blob, Gemini canvas naming) and frutiger_aero_optical_glass_search_pill_webgl2_dom.html (Chrome download 19:17 EST from blob:https://gemini.google.com; two Codex sessions edited it in place 19:17-19:21 to fix a startup crash and rim speckles, so this is the fixed copy). Not part of the blind review.
