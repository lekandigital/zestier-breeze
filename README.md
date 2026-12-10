# Aero glass benchmark: everything from 2026-12-09

Can a frontier model rebuild a Frutiger Aero glass mockup as a plain browser page, with three.js for the glass? This repo holds every output from one evening of trying to find out (about 18:30 to 21:45 US Eastern, 2026-12-09):

- the prompts
- the benchmark harnesses and every model attempt, with their captures
- the reproduction kit and its baseline runs
- the agents' working files
- the agent transcripts behind all of it: Codex, Claude Code and Antigravity

**Snapshot taken 2026-12-10 03:13 UTC (22:13 US Eastern).** Round 2 and the own-model prompt runs were still going at that time. Their folders and transcripts show where each run had got to.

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

**About `00-early-benchmark/rebuilt/`.** The two "Reproduce with Sol Ultra" attempts edited `sol-ultra-demo/` in place. Each attempt overwrote the one before it, and the 9:31 PM Codex own-model runs overwrote the last one, so only their screenshots were left on disk. `rebuilt/replay.py` recreates both pages from the Codex transcripts. It starts from `starter/` and replays every patch and shell write the run made, in order. Each rebuilt page was rendered with the benchmark's own `tools/capture.mjs` in the same Chromium build, and every render matches the original captures with 0 differing pixels (6 of 6 images each). See [`00-early-benchmark/rebuilt/REBUILT.md`](00-early-benchmark/rebuilt/REBUILT.md).

**Round 1 (`round-1/results/ws-N/attempt-K/`: snapshot, captures, run log)**

| Model | Attempt 1 | Attempt 2 (revision) |
|---|---|---|
| ws-1: GPT-6.2 Sol ultra | 7:03–7:13 PM | 7:14–7:22 PM |
| ws-2: Gemini 4 Hydrogen xhigh | 7:03–7:13 PM | 7:14–7:17 PM |
| ws-3: Claude Opus 5.5 max | 7:17–8:04 PM | 8:05–8:31 PM |
| Gemini web, run by the owner in the browser | `round-1/gemini-web/`: `frutiger_…_webgl2_dom.html` (7:21 PM, as Codex fixed it 7:17–7:21) and `gemini-code-1796862194625.html` (7:23 PM) | |

**Round 2, persistence (`round-2-persistence/mac/results/`; Gemini's workspace is in `box/`)**

| Model | Attempts |
|---|---|
| ws-2: Gemini 4 Hydrogen xhigh, on the box | attempt 1: 9:33–9:48 PM<br>attempt 2: 9:51–9:57 PM |
| ws-1: GPT-6.2 Sol ultra | first try: 9:33 PM, aborted when the Mac's disk filled (`aborted-1/`)<br>attempt 1, restarted: 10:04–10:20 PM<br>attempt 2: started 10:21 PM |
| ws-3: Claude Opus 5.5 max | first try: 9:33 PM, aborted with no files (`aborted-1/`)<br>attempt 1, restarted: 10:04 PM |

**Own-model prompt runs (`own-model-runs/`), from the owner's 9:30 PM prompts**

| Model | Prompt | Time | Where |
|---|---|---|---|
| GPT-6.2 Sol ultra (Codex chat 1, plus 2 helper sessions) | 1, own model | 9:31–9:55 PM | It edited `00-early-benchmark/sol-ultra-demo/` in place. Captures are in `00-early-benchmark/captures/reference-match/` (9:34–9:54 PM). |
| GPT-6.2 Sol ultra (Codex chat 2) | 1, own model | 9:33–9:43 PM | Same folder |
| Claude Opus 5.5 | 1, own model | from 9:30 PM | `claude-opus-prompt1-14379f65/` (plus its `.git.bundle`) |
| Claude Opus 5.5 | 2, own model | from 9:31 PM | `claude-opus-prompt2-63c88002/` (plus its `.git.bundle`) |
| Gemini 4 Hydrogen xhigh (Antigravity) | 1, own model | 9:34–10:21 PM | `antigravity-gemini-4ce8423a/` |
| Gemini 4 Hydrogen xhigh (Antigravity) | 2, own model | 9:34–10:20 PM | `antigravity-gemini-d16f55e8/` |
| Gemini web, run by the owner | – | downloaded 9:45 and 9:48 PM | `gemini-web/` |

**Repro kit:** no model runs yet. There are only seven scripted baselines from 7:51–8:03 PM: plate-only, three-smoke ×2, css-naive, cheat-reference, cheat-painted-plate and cheat-base64. They're in `repro-kit/runs-mac/` and `repro-kit/box/runs/`.

The planning chats made no pages; their transcripts are in `transcripts/`. That covers the Codex chats at 6:35 PM, 6:39–6:55 PM and 7:08 PM (the Gemini web rewrite), the harness smoke test at 6:45–6:58 PM, and the Claude repro kit session.

## What's where

| Folder | What it is | Where it came from |
|---|---|---|
| [`prompts/`](prompts/) | The owner's two prompts: a concise "what's the best way to reproduce this" prompt and a long implementation prompt. Each comes in four versions: for several models or the model's own, as files on disk or for Gemini web. All four carry the "keep going until it looks exactly like the reference" persistence line. `gemini-web-upload-images/` holds the three images uploaded with the Gemini web versions. | `~/Downloads` |
| [`00-early-benchmark/`](00-early-benchmark/) | The first pass (18:46–19:13). Codex built the brief, ran first attempts, and made a GPT-6.2 Sol Ultra reference-matching demo with captures. | `misccomputerthings/aero-glass-benchmark` |
| [`round-1/`](round-1/) | **Round 1 of the three-way benchmark.** GPT-6.2 Sol (ultra), Gemini 4 Hydrogen (xhigh) and Claude Opus 5.5 (max) each build the same demo from the same starter. Each gets one first attempt and one screenshot-assisted revision. Every attempt is captured in one pinned Chromium build. Includes the blind review page (`review/index.html`), the harness and each entrant's workspace. `gemini-web/` holds the owner's Gemini web attempt, with the frutiger file as two Codex sessions fixed it. See [`round-1/README.md`](round-1/README.md). | `~/Dev/aero-glass-benchmark-2026-12-09` |
| [`round-2-persistence/`](round-2-persistence/) | **Round 2:** the same test with one change, a `<persistence>` block in the brief. `mac/` is the main folder. `box/` is the box copy where the Gemini entrant runs. **This round was still running when this snapshot was taken.** | `~/Dev/aero-glass-benchmark-persist-2026-12-09` and `box:~/aero-glass-benchmark-persist-2026-12-09` |
| [`repro-kit/`](repro-kit/) | **The three.js repro kit:** a separate, stricter method. The model works alone in a run folder. Its only tool is `./check`, which renders and scores against the reference. It gets a fixed check budget, and cheating is detected by the harness. `kit/` holds the prompts, rubric, harness and Blender recipe. `runs-mac/` and `box/` hold the six verified baseline runs and the board. See [`repro-kit/kit/README.md`](repro-kit/kit/README.md). | `~/Downloads/Context Dumps/2026-12-09/…`, `~/Dev/aero-glass-repro-runs`, `box:~/aero-glass-repro` |
| [`own-model-runs/`](own-model-runs/) | The owner's 9:30 PM "own model" prompt runs: Claude Opus 5.5 (prompts 1 and 2), Antigravity Gemini (prompts 1 and 2) and two Gemini web downloads. The Codex own-model runs edited `00-early-benchmark/sol-ultra-demo/` in place. | `~/Dev/aero-glass-own-model-2026-12-09`, `~/Dev/aero-glass-demo-2026-12-09`, `misccomputerthings/aero-glass-repro` and `misccomputerthings/aero-glass-demo`, plus `~/Downloads` |
| [`scratch/tmp/`](scratch/tmp/) | The agents' working files in `/tmp`: shader trials, optics checks, revision and replay folders, pill comparisons, decor passes. | `/private/tmp/aero-*` and `/private/tmp/optical-glass-check.*` |
| [`scratch/claude-*/`](scratch/) | The Claude Code sessions' scratch folders. `claude-benchmark-session/` holds the prompt and transcript tools, probes and test pages from the session that ran rounds 1 and 2. `claude-repro-kit-session/` holds the measurement, capture, bake, shader and scoring trials behind the repro kit. `claude-own-model-prompt1/` holds Claude's own-model prompt 1 working files. | Claude Code session scratchpads in `/private/tmp` |
| [`transcripts/`](transcripts/) | Every agent session that worked on this (see below). | Codex, Claude Code, Antigravity |
| [`git-history/`](git-history/) | The commit logs of the round 1 and round 2 folders and of the repro kit. | local git |

`entrants/ws-N.git.bundle` files hold each entrant workspace's own git history. Restore one with `git clone ws-1.git.bundle ws-1`.

## Transcripts

| Folder | Sessions |
|---|---|
| `transcripts/codex/` | 39 Codex sessions:<br>• the first "could a frontier model reproduce it" chats<br>• the benchmark plan<br>• the Sol Ultra reproduction<br>• the Gemini web prompt rewrite<br>• the frutiger fix<br>• the own-model prompt runs<br>• every `codex exec` entrant run from rounds 1 and 2 |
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
- Round 1's own git history: at 134 MB it's over GitHub's per-file limit, so only its log is in `git-history/`. The round 2 history and the own-model runs' histories are included as `.git.bundle` files.
