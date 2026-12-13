# The Twitter-style page

The first mockup: a Twitter-style page made of frosted, glossy glass over a sky-and-grass wallpaper, 1535 × 1024. It's in [`round-1/starter/reference/`](round-1/starter/reference/), with the wallpaper and the close-up of the search bar the models were given.

Everything here happened from about 6:30 PM US Eastern on 9 December 2026, plus two runs of GPT-6.3 Astra on 12 December and two of Antigravity on 13 December. Compare any result with the original at https://zestier-breeze-experiments-demo.vercel.app, where each one also has a note on how it was made.

**The persistence rule.** Round 2 and both own-model prompts tell the model to keep going until its page looks exactly like the reference. No run got there. Where a run below *ended on its own*, the model stopped and said it was done while differences remained.

| Folder | What it is |
|---|---|
| [`prompts/`](prompts/) | The owner's two prompts: a concise "what's the best way to reproduce this" prompt and a long implementation prompt. Each comes in four versions: for several models or the model's own, as files on disk or for Gemini web. The `- box` versions have the model work on the owner's Ubuntu box. The newest ones, `- own model - box - install anything` (2026-12-12), also let it download and install anything; start with those. All four carry the "keep going until it looks exactly like the reference" persistence line. `gemini-web-upload-images/` holds the three images uploaded with the Gemini web versions. | `~/Downloads` The newest are the two `- interactive` files (2026-12-12): Prompt 1 and the build prompt GPT-6.3 Astra wrote from it, both changed so the page has to work as well as match. Use these for new Prompt 1 runs. |
| [`00-early-benchmark/`](00-early-benchmark/) | The first pass (18:46–19:13). Codex built the brief, ran first attempts, and made a GPT-6.2 Sol Ultra reference-matching demo with captures. | `misccomputerthings/aero-glass-benchmark` |
| [`round-1/`](round-1/) | **Round 1 of the three-way benchmark.** GPT-6.2 Sol (ultra), Gemini 4 Hydrogen (xhigh) and Claude Opus 5.5 (max) each build the same demo from the same starter. Each gets one first attempt and one screenshot-assisted revision. Every attempt is captured in one pinned Chromium build. Includes the blind review page (`review/index.html`), the harness and each entrant's workspace. `gemini-web/` holds the owner's Gemini web attempts, with the frutiger file both as downloaded and as two Codex sessions fixed it. See [`round-1/README.md`](round-1/README.md). | `~/Dev/aero-glass-benchmark-2026-12-09` |
| [`round-2-persistence/`](round-2-persistence/) | **Round 2:** the same test with one change, a `<persistence>` block in the brief. `mac/` is the main folder. `box/` is the box copy where the Gemini entrant runs. **This round is paused partway: ws-3 hasn't finished.** | `~/Dev/aero-glass-benchmark-persist-2026-12-09` and `box:~/aero-glass-benchmark-persist-2026-12-09` |
| [`repro-kit/`](repro-kit/) | **The three.js repro kit:** a separate, stricter method. The model works alone in a run folder. Its only tool is `./check`, which renders and scores against the reference. It gets a fixed check budget, and cheating is detected by the harness. `kit/` holds the prompts, rubric, harness and Blender recipe. `runs-mac/` and `box/` hold the six verified baseline runs and the board. See [`repro-kit/kit/README.md`](repro-kit/kit/README.md). | `~/Downloads/Context Dumps/2026-12-09/…`, `~/Dev/aero-glass-repro-runs`, `box:~/aero-glass-repro` |
| [`git-history/`](git-history/) | The commit logs of the round 1 and round 2 folders and of the repro kit. | local git |

`entrants/ws-N.git.bundle` files hold each entrant workspace's own git history. Restore one with `git clone ws-1.git.bundle ws-1`.

## Every attempt (times US Eastern, 2026-12-09)

**Early benchmark (`00-early-benchmark/`)**

| Model | Attempt | Time | Where |
|---|---|---|---|
| Claude Fable (`claude -p`) | first | 6:48 PM | Failed. An account guard blocked it and it made nothing; see `records/claude-initial.*`. |
| Gemini 4 Carbon High (`agy`) | first | 6:48 PM | Failed. The model isn't offered on this account and it made nothing; see `records/gemini-initial.*`. |
| GPT-6.2 Sol ultra (`codex exec`) | first | 6:48–6:54 PM | `../../archive/scratch/tmp/aero-codex.1LPt0OFK/` and `records/codex-initial.jsonl` |
| GPT-6.2 Sol ultra (Codex chat, built it itself) | first | 6:39–6:59 PM | `snapshots/first/` and `captures/first/` |
| GPT-6.2 Sol ultra (Codex chat) | revision | to 7:02 PM | `demo/` and `captures/revised/` |
| GPT-6.2 Sol ultra ("Reproduce with Sol Ultra") | first | 6:56–7:07 PM | Code: `rebuilt/sol-ultra-attempt-1-7.07pm/`. Screenshots: `sol-ultra-first/`. Log: `records/sol-ultra-initial.jsonl`. |
| GPT-6.2 Sol ultra ("Reproduce with Sol Ultra") | revision | 7:08–7:13 PM | Code: `rebuilt/sol-ultra-revision-7.13pm/`. Screenshots: `sol-ultra-final/`, `../../archive/scratch/tmp/aero-revision*/` and `../../archive/scratch/tmp/aero-sol-ultra-replay*/`. Log: `records/sol-ultra-revision.jsonl`. |

**About `00-early-benchmark/rebuilt/`.** Several Codex runs edited `sol-ultra-demo/` in place, one after another, so each overwrote the code of the one before it and only screenshots of the earlier stages were left. `rebuilt/` recreates that code from the Codex transcripts. `replay.py` starts from `starter/` and replays every patch and shell write in order, which gives the 7:07 PM first attempt and the 7:13 PM revision. `replay_own.py` continues from the 7:13 PM page through the two 9:31 PM own-model chats, with a snapshot before each of their captures. Its end state is byte-identical to `sol-ultra-demo/`. Every rebuilt page was rendered with the benchmark's own `tools/capture.mjs` in the same Chromium build. All 56 images (6 for each of the two early pages, 44 for the 9:31 PM iterations and final capture) match the original captures with 0 differing pixels. See [`00-early-benchmark/rebuilt/REBUILT.md`](00-early-benchmark/rebuilt/REBUILT.md).

**Round 1 (`round-1/results/ws-N/attempt-K/`: snapshot, captures, run log)**

| Model | Attempt 1 | Attempt 2 (revision) |
|---|---|---|
| ws-1: GPT-6.2 Sol ultra | 7:03–7:13 PM | 7:14–7:22 PM |
| ws-2: Gemini 4 Hydrogen xhigh | 7:03–7:13 PM | 7:14–7:17 PM |
| ws-3: Claude Opus 5.5 max | 7:17–8:04 PM | 8:05–8:31 PM |
| Gemini web, run by the owner in the browser | `round-1/gemini-web/`: `frutiger_…_webgl2_dom.original-gemini-download.html` (the download as Gemini made it), the same file as two Codex sessions fixed it 7:17–7:21 PM (`frutiger_…_webgl2_dom.html`), and `gemini-code-1796862194625.html` (7:23 PM) | |

**Round 2, persistence (`round-2-persistence/mac/results/`; Gemini's workspace is in `box/`)**

| Model | Attempts |
|---|---|
| ws-2: Gemini 4 Hydrogen xhigh, on the box | attempt 1: 9:33–9:48 PM, ended on its own<br>attempt 2: 9:51–9:57 PM, ended on its own |
| ws-1: GPT-6.2 Sol ultra | first try: 9:33 PM, aborted when the Mac's disk filled (`aborted-1/`)<br>attempt 1, restarted: 10:04–10:20 PM, ended on its own, saying exact parity wasn't reached<br>attempt 2 (revision): 10:21–10:31 PM, ended on its own |
| ws-3: Claude Opus 5.5 max | first try: 9:33 PM, aborted with no files (`aborted-1/`)<br>attempt 1, restarted: 10:04 PM–12:16 AM on the Mac (stopped by the harness when the Mac's disk ran low), then 12:26–1:52 AM on the box (stopped when the box account hit its usage limit). **Paused:** 3 h 37 min of work, never stopped on its own, 22 min of its 4-hour cap left. Its revision hasn't started. |

**Own-model prompt runs (`own-model-runs/`), from the owner's 9:30 PM prompts**

| Model | Prompt | Time | Where |
|---|---|---|---|
| GPT-6.2 Sol ultra (one Codex chat, plus 3 helper agents) | 1, own model | 9:31–9:55 PM, ended on its own after 7 screenshot passes | Its end state is `00-early-benchmark/sol-ultra-demo/`, which it edited in place. The code at each of its iterations (9:34–9:52 PM) is rebuilt in `00-early-benchmark/rebuilt/codex-own-model-9.31pm/`. Captures: `00-early-benchmark/captures/reference-match/`. |
| ↳ the same chat at 9:42 PM | 1, own model | 9:42 PM | Not a second chat: an earlier version of this README called it "Codex chat 2". Session `21-33-35` (9:33–9:43 PM) is one of the chat's helper agents, which edited the same folder at the same time. The page as it stood when that helper finished is rebuilt in `00-early-benchmark/rebuilt/codex-own-model-9.31pm/iteration-03-9.42pm/`. |
| Claude Opus 5.5 | 1, own model | 9:30 PM–5:46 AM, **paused** at iteration 47; never stopped on its own (the Mac's full disk halted it at 9:44 PM and again at 4:09 AM) | `claude-opus-prompt1-14379f65/` (plus its `.git.bundle`) |
| Claude Opus 5.5 | 2, own model | 9:31 PM–5:46 AM, **paused** at iteration 30; never stopped on its own (it waited out a full disk twice, 2:24–2:52 AM and 3:51–5:13 AM) | `claude-opus-prompt2-63c88002/` (plus its `.git.bundle`) |
| Gemini 4 Hydrogen xhigh (Antigravity) | 1, own model | 9:34–10:21 PM, then went quiet while waiting on its own capture job; after the owner's "continue" at 12:06 AM it ran 18 more iterations with Blender on the box and ended on its own at 1:05 AM | `antigravity-gemini-4ce8423a/`; its box working copy, tools and Blender bake are in `antigravity-gemini-4ce8423a-box/` |
| Gemini 4 Hydrogen xhigh (Antigravity) | 2, own model | 9:34–10:20 PM, then went quiet while waiting on its own verification job; after the owner's "continue" at 12:05 AM it wrote a final summary and ended on its own | `antigravity-gemini-d16f55e8/` |
| Gemini web, run by the owner | – | downloaded 9:45 and 9:48 PM | `gemini-web/` |
| GPT-6.3 Astra ultra (Codex in Plan mode, on the box) | 1, own model, "install anything" version | **2026-12-12**, from 5:17 PM: one chat wrote the build prompt, a fresh chat built the page from it, then follow-ups in that chat made it work on an Apple M5 Mac, cleared the search bar, made every control work, and (9:56–10:40 PM) brought it closer to the mockup, from 2.41 to 1.65 | `codex-gpt-6.3-astra-prompt1-01a26c55/`. The page is `public/`, which needs a web server. `prompts/` has the prompt, the prompt it wrote, its plan and each follow-up. `first-version/` is the page before its controls worked, and `before-round-4/` the page before that last round. |
| GPT-6.3 Astra ultra (Codex in Plan mode, on the box) | 2, own model, "install anything" version | **2026-12-12**, 5:26–5:54 PM: planned for 2 minutes, then built; ended on its own, saying small differences remain | `codex-gpt-6.3-astra-prompt2-01a26c5d/`. Open its `index.html`, which needs no other file. The folder is as the model left it, without `node_modules/` and caches (`package-lock.json` restores them). Two follow-ups that evening in the same chat (max effort, Plan mode): 7:05–7:10 PM removed 28 grass blades the page drew along its bottom edge over any background, and 7:23–7:43 PM fixed the search bar, which Chrome on an Apple M5 Mac drew dark red because Metal miscompiled its very long shader function. The page as first delivered and both requests are in `first-version/`. |
| Gemini 4 Hydrogen xhigh (Antigravity in plan mode, on the box) | 1, own model, "install anything" and interactive versions | **2026-12-13**, 9:23–10:01 AM: the same two steps as GPT-6.3 Astra. One chat wrote the build prompt in 3 minutes; a fresh chat planned for 2 minutes, then built for 23, using Blender for the droplet and flare maps, and ended on its own. Every control works, checked on an Apple M5 Mac | `antigravity-gemini-4-hydrogen-prompt1-072da3a9/`. Open `dist/index.html`, which needs no other file. `prompts/` has the prompt, the prompt it wrote, its plan and its walkthrough. The folder is as the model left it, without `node_modules/` (`package-lock.json` restores it). |
| Gemini 4 Hydrogen xhigh (Antigravity in plan mode, on the box) | 2, own model, "install anything" version | **2026-12-13**, 9:36–9:56 AM: planned for 2 minutes, then built for 18, at the same time as prompt 1 but in its own sandbox; ended on its own | `antigravity-gemini-4-hydrogen-prompt2-af1ffcf4/`. The page is `index.html`, which needs a web server because it loads its scripts as modules. `prompts/` has the prompt, its plan and its walkthrough. |

**Repro kit:** no model runs yet. There are only seven scripted baselines from 7:51–8:03 PM: plate-only, three-smoke ×2, css-naive, cheat-reference, cheat-painted-plate and cheat-base64. They're in `repro-kit/runs-mac/` and `repro-kit/box/runs/`.

The planning chats made no pages; their transcripts are in `../../archive/transcripts/`. That covers the Codex chats at 6:35 PM, 6:39–6:55 PM and 7:08 PM (the Gemini web rewrite), the harness smoke test at 6:45–6:58 PM, and the Claude repro kit session.

