# Every output over a moving background

Live versions you can use, with more backgrounds and side-by-side compare: **https://zestier-breeze-experiments-demo.vercel.app**

Each GIF is the page itself, captured in headless Chromium, over *Hawaii*, one of the Apple TV Aerial screensavers (footage by Apple). The pages' code is unchanged; a small script ([`../site/src/motion.js`](../site/src/motion.js)) swaps the wallpaper for the moving picture and asks the page to redraw. How the GIFs are made: [`../site/README.md`](../site/README.md).

Times are US Eastern on 2026-12-09. Runs marked *still running* are snapshots from 12:03 AM US Eastern on 2026-12-10.

## First pass, before the benchmark

| | |
|---|---|
| <img src="gifs/e-codex-exec.gif" width="420" alt="GPT-6.2 Sol ultra, first"><br>**GPT-6.2 Sol ultra** · codex exec · first · 6:48–6:54 PM<br>*unfinished: app.js and layout.css were never written* | <img src="gifs/e-chat-first.gif" width="420" alt="GPT-6.2 Sol ultra, first"><br>**GPT-6.2 Sol ultra** · Codex chat · first · 6:39–6:59 PM |
| <img src="gifs/e-chat-rev.gif" width="420" alt="GPT-6.2 Sol ultra, revision"><br>**GPT-6.2 Sol ultra** · Codex chat · revision · to 7:02 PM | <img src="gifs/e-sol-1.gif" width="420" alt="GPT-6.2 Sol ultra, first"><br>**GPT-6.2 Sol ultra** · Reproduce with Sol Ultra · first · 6:56–7:07 PM<br>*rebuilt from the transcript* |
| <img src="gifs/e-sol-2.gif" width="420" alt="GPT-6.2 Sol ultra, revision"><br>**GPT-6.2 Sol ultra** · Reproduce with Sol Ultra · revision · 7:08–7:13 PM<br>*rebuilt from the transcript* |  |

## Round 1

| | |
|---|---|
| <img src="gifs/r1-gpt-1.gif" width="420" alt="GPT-6.2 Sol ultra, attempt 1"><br>**GPT-6.2 Sol ultra** · codex exec · attempt 1 · 7:03–7:13 PM | <img src="gifs/r1-gpt-2.gif" width="420" alt="GPT-6.2 Sol ultra, attempt 2 (revision)"><br>**GPT-6.2 Sol ultra** · codex exec · attempt 2 (revision) · 7:14–7:22 PM |
| <img src="gifs/r1-gemini-1.gif" width="420" alt="Gemini 4 Hydrogen xhigh, attempt 1"><br>**Gemini 4 Hydrogen xhigh** · agy · attempt 1 · 7:03–7:13 PM | <img src="gifs/r1-gemini-2.gif" width="420" alt="Gemini 4 Hydrogen xhigh, attempt 2 (revision)"><br>**Gemini 4 Hydrogen xhigh** · agy · attempt 2 (revision) · 7:14–7:17 PM |
| <img src="gifs/r1-claude-1.gif" width="420" alt="Claude Opus 5.5 max, attempt 1"><br>**Claude Opus 5.5 max** · Claude Code subagent · attempt 1 · 7:17–8:04 PM | <img src="gifs/r1-claude-2.gif" width="420" alt="Claude Opus 5.5 max, attempt 2 (revision)"><br>**Claude Opus 5.5 max** · Claude Code subagent · attempt 2 (revision) · 8:05–8:31 PM |
| <img src="gifs/r1-gemweb-orig.gif" width="420" alt="Gemini web, as downloaded"><br>**Gemini web** · owner, in the browser · as downloaded · before 7:17 PM<br>*crashes on load* | <img src="gifs/r1-gemweb-fixed.gif" width="420" alt="Gemini web, fixed by Codex"><br>**Gemini web** · owner, in the browser · fixed by Codex · 7:17–7:21 PM |
| <img src="gifs/r1-gemweb-code.gif" width="420" alt="Gemini web, second download"><br>**Gemini web** · owner, in the browser · second download · 7:23 PM |  |

## Round 2, with the persistence line

| | |
|---|---|
| <img src="gifs/r2-gemini-1.gif" width="420" alt="Gemini 4 Hydrogen xhigh, attempt 1"><br>**Gemini 4 Hydrogen xhigh** · agy, on the box · attempt 1 · 9:33–9:48 PM | <img src="gifs/r2-gemini-2.gif" width="420" alt="Gemini 4 Hydrogen xhigh, attempt 2 (revision)"><br>**Gemini 4 Hydrogen xhigh** · agy, on the box · attempt 2 (revision) · 9:51–9:57 PM |
| <img src="gifs/r2-gpt-1.gif" width="420" alt="GPT-6.2 Sol ultra, attempt 1 (restart)"><br>**GPT-6.2 Sol ultra** · codex exec · attempt 1 (restart) · 10:04–10:20 PM | <img src="gifs/r2-gpt-2.gif" width="420" alt="GPT-6.2 Sol ultra, attempt 2 (revision)"><br>**GPT-6.2 Sol ultra** · codex exec · attempt 2 (revision) · 10:21–10:31 PM |
| <img src="gifs/r2-claude-1.gif" width="420" alt="Claude Opus 5.5 max, attempt 1 (restart)"><br>**Claude Opus 5.5 max** · Claude Code subagent · attempt 1 (restart) · from 10:04 PM<br>*still running; snapshot of 12:03 AM on 10 December* |  |

## Own-model prompts

| | |
|---|---|
| <img src="gifs/o-codex-chat2.gif" width="420" alt="GPT-6.2 Sol ultra, prompt 1, own model, mid-run"><br>**GPT-6.2 Sol ultra** · Codex chat · prompt 1, own model, mid-run · 9:42 PM<br>*the same chat's page at 9:42 PM, when one of its helper agents finished; rebuilt from the transcript* | <img src="gifs/o-codex-chat1.gif" width="420" alt="GPT-6.2 Sol ultra, prompt 1, own model"><br>**GPT-6.2 Sol ultra** · Codex chat · prompt 1, own model · 9:31–9:55 PM |
| <img src="gifs/o-claude-p1.gif" width="420" alt="Claude Opus 5.5, prompt 1, own model"><br>**Claude Opus 5.5** · Claude Code · prompt 1, own model · from 9:30 PM<br>*still running; snapshot of 12:03 AM on 10 December* | <img src="gifs/o-claude-p2.gif" width="420" alt="Claude Opus 5.5, prompt 2, own model"><br>**Claude Opus 5.5** · Claude Code · prompt 2, own model · from 9:31 PM<br>*still running; snapshot of 12:03 AM on 10 December* |
| <img src="gifs/o-agy-p1.gif" width="420" alt="Gemini 4 Hydrogen xhigh, prompt 1, own model"><br>**Gemini 4 Hydrogen xhigh** · Antigravity · prompt 1, own model · 9:34–10:21 PM | <img src="gifs/o-agy-p2.gif" width="420" alt="Gemini 4 Hydrogen xhigh, prompt 2, own model"><br>**Gemini 4 Hydrogen xhigh** · Antigravity · prompt 2, own model · 9:34–10:20 PM |
| <img src="gifs/o-gemweb-945.gif" width="420" alt="Gemini web, download"><br>**Gemini web** · owner, in the browser · download · 9:45 PM | <img src="gifs/o-gemweb-948.gif" width="420" alt="Gemini web, download"><br>**Gemini web** · owner, in the browser · download · 9:48 PM<br>*WebGL fails at start; shows its CSS fallback* |

## One page over 30 backgrounds

GPT-6.3 Astra's page (prompt 2, 12 December) over 22 Aerial screensavers (footage by Apple) and 8 test patterns, to show how the glass handles different colours, shapes, text, near white and near black.

<picture><source media="(prefers-color-scheme: dark)" srcset="backgrounds-dark.gif"><img src="backgrounds-light.gif" alt="The same Aero glass page over 30 different moving backgrounds"></picture>

## The grid

All of them at once, as in the main README: [`grid-light.gif`](grid-light.gif) and [`grid-dark.gif`](grid-dark.gif).
