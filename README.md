# Aero glass benchmark: everything from 2026-12-09

Can a frontier model rebuild a Frutiger Aero glass mockup as a plain browser page, with three.js for the glass? This repo holds every output from one evening of trying to find out (about 18:30 to 21:45 US Eastern, 2026-12-09):

- the prompts
- the benchmark harnesses and every model attempt, with their captures
- the reproduction kit and its baseline runs
- the agents' working files
- the agent transcripts behind all of it: Codex, Claude Code and Antigravity

**Snapshot taken 2026-12-10 03:13 UTC (22:13 US Eastern).** Round 2 and the own-model prompt runs were still going at that time. Their folders and transcripts show where each run had got to.

> **Scoring blind?** `round-1/results/BLIND-KEY.md` and `round-1/results/blind-key.json` say which letter is which model. So do the transcripts and the per-workspace READMEs. Score on `round-1/review/index.html` first.

## What's where

| Folder | What it is | Where it came from |
|---|---|---|
| [`prompts/`](prompts/) | The owner's two prompts: a concise "what's the best way to reproduce this" prompt and a long implementation prompt. Each comes in four versions: for several models or the model's own, as files on disk or for Gemini web. All four carry the "keep going until it looks exactly like the reference" persistence line. `gemini-web-upload-images/` holds the three images uploaded with the Gemini web versions. | `~/Downloads` |
| [`00-early-benchmark/`](00-early-benchmark/) | The first pass (18:46–19:13). Codex built the brief, ran first attempts, and made a GPT-6.2 Sol Ultra reference-matching demo with captures. | `misccomputerthings/aero-glass-benchmark` |
| [`round-1/`](round-1/) | **Round 1 of the three-way benchmark.** GPT-6.2 Sol (ultra), Gemini 4 Hydrogen (xhigh) and Claude Opus 5.5 (max) each build the same demo from the same starter. Each gets one first attempt and one screenshot-assisted revision. Every attempt is captured in one pinned Chromium build. Includes the blind review page (`review/index.html`), the harness and each entrant's workspace. `gemini-web/` holds the owner's Gemini web attempt, with the frutiger file as two Codex sessions fixed it. See [`round-1/README.md`](round-1/README.md). | `~/Dev/aero-glass-benchmark-2026-12-09` |
| [`round-2-persistence/`](round-2-persistence/) | **Round 2:** the same test with one change, a `<persistence>` block in the brief. `mac/` is the main folder. `box/` is the box copy where the Gemini entrant runs. **This round was still running when this snapshot was taken.** | `~/Dev/aero-glass-benchmark-persist-2026-12-09` and `box:~/aero-glass-benchmark-persist-2026-12-09` |
| [`repro-kit/`](repro-kit/) | **The three.js repro kit:** a separate, stricter method. The model works alone in a run folder. Its only tool is `./check`, which renders and scores against the reference. It gets a fixed check budget, and cheating is detected by the harness. `kit/` holds the prompts, rubric, harness and Blender recipe. `runs-mac/` and `box/` hold the six verified baseline runs and the board. See [`repro-kit/kit/README.md`](repro-kit/kit/README.md). | `~/Downloads/Context Dumps/2026-12-09/…`, `~/Dev/aero-glass-repro-runs`, `box:~/aero-glass-repro` |
| [`scratch/tmp/`](scratch/tmp/) | The agents' working files in `/tmp`: shader trials, optics checks, revision and replay folders, pill comparisons, decor passes. | `/private/tmp/aero-*` |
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
