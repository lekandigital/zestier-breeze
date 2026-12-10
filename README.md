# Aero glass benchmark: everything from 2026-12-09

Can a frontier model rebuild a Frutiger Aero glass mockup as a plain browser page, with three.js for the glass? This repo holds every output from one evening of trying to find out (from about 18:30 US Eastern on 2026-12-09):

- the prompts
- the benchmark harnesses and every model attempt, with their captures
- the reproduction kit and its baseline runs
- the agents' working files
- the agent transcripts behind all of it: Codex, Claude Code and Antigravity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/grid-dark.gif">
  <img alt="Every Aero glass output from the evening, each page running over the same moving background of glass bubbles rising over the benchmark wallpaper" src="demo/grid-light.gif">
</picture>

**Compare them live: https://aero-glass-compare.vercel.app.** Every page runs in your browser over a moving background: glass bubbles rendered in Blender, NASA's Earth footage from the ISS, a scrolling checkerboard, or a GIF or video of your own. Open any two side by side. One GIF per output is in [`demo/`](demo/), and how the site and GIFs were made is in [`site/`](site/).

**Last refreshed 2026-12-10 11:29 UTC (6:29 AM US Eastern).** Everything was paused at the owner's request at about 5:50 AM US Eastern on 2026-12-10, and nothing is running. Three runs never stopped on their own and are paused partway through: round 2's ws-3 (Claude Opus 5.5) attempt 1, and Claude's own-model prompt runs 1 and 2. Every other run has ended. The live site and the GIFs still show the pages as they were at 12:03 AM US Eastern. They don't include those three runs' later work or the Antigravity prompt 1 run's 12:06–1:05 AM pass.

**The persistence rule.** Round 2 and both own-model prompts tell the model to keep going until its page looks exactly like the reference. No run got there. Where a run below *ended on its own*, the model stopped and said it was done while differences remained.

> **Scoring blind?** `round-1/results/BLIND-KEY.md` and `round-1/results/blind-key.json` say which letter is which model. So do the transcripts and the per-workspace READMEs. Score on `round-1/review/index.html` first.

## Every attempt (times US Eastern, 2026-12-09)

**Early benchmark (`00-early-benchmark/`)**

| Model | Attempt | Time | Where |
|---|---|---|---|
| Claude Fable (`claude -p`) | first | 6:48 PM | Failed. An account guard blocked it and it made nothing; see `records/claude-initial.*`. |
| Gemini 4 Carbon High (`agy`) | first | 6:48 PM | Failed. The model isn't offered on this account and it made nothing; see `records/gemini-initial.*`. |
| GPT-6.2 Sol ultra (`codex exec`) | first | 6:48–6:54 PM | `scratch/tmp/aero-codex.1LPt0OFK/` and `records/codex-initial.jsonl` |
| GPT-6.2 Sol ultra (Codex chat, built it itself) | first | 6:39–6:59 PM | `snapshots/first/` and `captures/first/` |
| GPT-6.2 Sol ultra (Codex chat) | revision | to 7:02 PM | `demo/` and `captures/revised/` |
| GPT-6.2 Sol ultra ("Reproduce with Sol Ultra") | first | 6:56–7:07 PM | Code: `rebuilt/sol-ultra-attempt-1-7.07pm/`. Screenshots: `sol-ultra-first/`. Log: `records/sol-ultra-initial.jsonl`. |
| GPT-6.2 Sol ultra ("Reproduce with Sol Ultra") | revision | 7:08–7:13 PM | Code: `rebuilt/sol-ultra-revision-7.13pm/`. Screenshots: `sol-ultra-final/`, `scratch/tmp/aero-revision*/` and `scratch/tmp/aero-sol-ultra-replay*/`. Log: `records/sol-ultra-revision.jsonl`. |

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

**Repro kit:** no model runs yet. There are only seven scripted baselines from 7:51–8:03 PM: plate-only, three-smoke ×2, css-naive, cheat-reference, cheat-painted-plate and cheat-base64. They're in `repro-kit/runs-mac/` and `repro-kit/box/runs/`.

The planning chats made no pages; their transcripts are in `transcripts/`. That covers the Codex chats at 6:35 PM, 6:39–6:55 PM and 7:08 PM (the Gemini web rewrite), the harness smoke test at 6:45–6:58 PM, and the Claude repro kit session.

## What's where

| Folder | What it is | Where it came from |
|---|---|---|
| [`prompts/`](prompts/) | The owner's two prompts: a concise "what's the best way to reproduce this" prompt and a long implementation prompt. Each comes in four versions: for several models or the model's own, as files on disk or for Gemini web. All four carry the "keep going until it looks exactly like the reference" persistence line. `gemini-web-upload-images/` holds the three images uploaded with the Gemini web versions. | `~/Downloads` |
| [`00-early-benchmark/`](00-early-benchmark/) | The first pass (18:46–19:13). Codex built the brief, ran first attempts, and made a GPT-6.2 Sol Ultra reference-matching demo with captures. | `misccomputerthings/aero-glass-benchmark` |
| [`round-1/`](round-1/) | **Round 1 of the three-way benchmark.** GPT-6.2 Sol (ultra), Gemini 4 Hydrogen (xhigh) and Claude Opus 5.5 (max) each build the same demo from the same starter. Each gets one first attempt and one screenshot-assisted revision. Every attempt is captured in one pinned Chromium build. Includes the blind review page (`review/index.html`), the harness and each entrant's workspace. `gemini-web/` holds the owner's Gemini web attempts, with the frutiger file both as downloaded and as two Codex sessions fixed it. See [`round-1/README.md`](round-1/README.md). | `~/Dev/aero-glass-benchmark-2026-12-09` |
| [`round-2-persistence/`](round-2-persistence/) | **Round 2:** the same test with one change, a `<persistence>` block in the brief. `mac/` is the main folder. `box/` is the box copy where the Gemini entrant runs. **This round is paused partway: ws-3 hasn't finished.** | `~/Dev/aero-glass-benchmark-persist-2026-12-09` and `box:~/aero-glass-benchmark-persist-2026-12-09` |
| [`repro-kit/`](repro-kit/) | **The three.js repro kit:** a separate, stricter method. The model works alone in a run folder. Its only tool is `./check`, which renders and scores against the reference. It gets a fixed check budget, and cheating is detected by the harness. `kit/` holds the prompts, rubric, harness and Blender recipe. `runs-mac/` and `box/` hold the six verified baseline runs and the board. See [`repro-kit/kit/README.md`](repro-kit/kit/README.md). | `~/Downloads/Context Dumps/2026-12-09/…`, `~/Dev/aero-glass-repro-runs`, `box:~/aero-glass-repro` |
| [`own-model-runs/`](own-model-runs/) | The owner's 9:30 PM "own model" prompt runs: Claude Opus 5.5 (prompts 1 and 2), Antigravity Gemini (prompts 1 and 2) and two Gemini web downloads. The Codex own-model run edited `00-early-benchmark/sol-ultra-demo/` in place. `antigravity-gemini-4ce8423a-box/` is that Antigravity run's box working copy, capture tools and Blender bake. | `~/Dev/aero-glass-own-model-2026-12-09`, `~/Dev/aero-glass-demo-2026-12-09`, `misccomputerthings/aero-glass-repro` and `misccomputerthings/aero-glass-demo`, `box:~/aero-glass-repro-box`, `box:~/aero-tools` and `box:/tmp/aero_blender_bake`, plus `~/Downloads` |
| [`scratch/tmp/`](scratch/tmp/) | The agents' working files in `/tmp`: shader trials, optics checks, revision and replay folders, pill comparisons, decor passes. | `/private/tmp/aero-*` and `/private/tmp/optical-glass-check.*` |
| [`scratch/claude-*/`](scratch/) | The Claude Code sessions' scratch folders. `claude-benchmark-session/` holds the prompt and transcript tools, probes and test pages from the session that ran rounds 1 and 2. `claude-repro-kit-session/` holds the measurement, capture, bake, shader and scoring trials behind the repro kit. `claude-own-model-prompt1/` and `claude-own-model-prompt2/` hold the working files of Claude's own-model prompt runs. | Claude Code session scratchpads in `/private/tmp` |
| [`transcripts/`](transcripts/) | Every agent session that worked on this (see below). | Codex, Claude Code, Antigravity |
| [`git-history/`](git-history/) | The commit logs of the round 1 and round 2 folders and of the repro kit. | local git |
| [`demo/`](demo/) | One GIF per output over a moving background, and the grid of all of them shown above (light and dark). Captured frame by frame in headless Chromium on the box. | made for this repo on 2026-12-10 |
| [`site/`](site/) | The comparison site at https://aero-glass-compare.vercel.app: the page, the script that gives each output a moving background without changing its code, the background loops (Blender bubbles, NASA Earth footage, checkerboard), and the scripts that build, capture and check it all. | made for this repo on 2026-12-10 |

`entrants/ws-N.git.bundle` files hold each entrant workspace's own git history. Restore one with `git clone ws-1.git.bundle ws-1`.

## Transcripts

| Folder | Sessions |
|---|---|
| `transcripts/codex/` | 46 Codex sessions:<br>• the first "could a frontier model reproduce it" chats<br>• the benchmark plan<br>• the Sol Ultra reproduction<br>• the Gemini web prompt rewrite<br>• the frutiger fix<br>• the own-model prompt runs<br>• every `codex exec` entrant run from rounds 1 and 2 |
| `transcripts/claude-code/` | 7 Claude Code transcripts and 7 subagent transcripts:<br>• the repro kit session<br>• the benchmark session that ran rounds 1 and 2, with its subagents (the Claude entrant runs)<br>• the own-model prompt runs<br>• the session that found the prompts and built this repo |
| `transcripts/antigravity/` | 5 Antigravity conversations, with their logs (`.system_generated/logs/transcript_full.jsonl`), media and plans:<br>• the round 1 Gemini run (Mac CLI)<br>• the own-model runs (Mac IDE)<br>• the round 2 Gemini runs (box CLI) |

Each Codex and Claude transcript is a `.jsonl` file with a readable `.md` view next to it. Inline screenshots are saved as files in the matching `.images/` folder.

**How the transcripts were cleaned for publishing.** The agents' content was kept: prompts, replies, reasoning summaries, tool calls and tool output. The following were removed:

- Text the tools inject into every session: system reminders, the owner's private notes and memory files, global instructions files and Codex developer instructions.
- Claude Code's internal telemetry records, and opaque encrypted reasoning and signatures.
- Any line that mentioned the owner's unrelated private work. These show as `[line omitted: private]`.
- Email addresses and anything that looked like a credential.

Where a session surveyed folders outside this project (`~/Downloads`, `~/Dev`, the agents' session stores), only the output lines about Aero were kept, and the rest show as `[N unrelated lines omitted]`. Only the Aero turns of the benchmark session were kept: one unrelated turn (9:08–9:13 PM) was dropped. The same cleaning was applied to the raw run transcripts inside `round-1/`, `round-2-persistence/` and `repro-kit/`.

## Not included

- Downloaded browser builds (`harness/browsers/`, `/tmp` browser caches) and `node_modules/`. They are reproducible from each `package.json` and the harness READMEs.
- The Antigravity conversation databases. Their readable logs are included instead.
- The Gemini web chats themselves. They live on Google's site; the HTML files the owner downloaded from them are included.
- Round 1's own git history: at 134 MB it's over GitHub's per-file limit, so only its log is in `git-history/`. The round 2 history and the own-model runs' histories are included as `.git.bundle` files.
