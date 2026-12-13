# Zestier Breeze

Bright, glossy glass interfaces in the spirit of Frutiger Aero, and a record of how close AI models get when asked to rebuild them as working web pages.

**See every result next to its original:** https://zestier-breeze-experiments-demo.vercel.app

<img src="demo/motion/o-astra-p1.avif" alt="GPT-6.3 Astra's Twitter-style page running over Apple's Hawaii Aerial screensaver: green cliffs, surf and blue sea moving behind frosted glass panels">

*The closest result to the first mockup, GPT-6.3 Astra's prompt 1 page, running in Chrome over Apple's Hawaii Aerial screensaver at full size. The page draws the glass itself; only its wallpaper was swapped. Every result, moving: [`demo/`](demo/).*

## What's here

| Folder | What it is |
|---|---|
| [`experiments/twitter-style/`](experiments/twitter-style/) | **The first mockup**, a Twitter-style page. Every attempt from 9 to 13 December 2026: the prompts, the benchmark harnesses, two rounds of three models, each model's own run of two prompts, and a reproduction kit. |
| [`experiments/music-player/`](experiments/music-player/) | **The second mockup**, a music player over a mountain photo, with its prompts and results. |
| [`experiments/spotify-style/`](experiments/spotify-style/) | **The third mockup**, a Spotify-style app over a meadow, with its prompts and results. |
| [`site/`](site/) | **The comparison site:** the page, the script that gives every result a moving background without changing its code, and the scripts that take the screenshots and measure them. |
| [`demo/`](demo/) | Every result running over a moving background, at full size, and one page over all 34 backgrounds. |
| [`archive/`](archive/) | The agents' transcripts, their working files and the git logs behind the experiments. |

## Best result for each mockup

Lower is closer. **Difference** is the average colour difference from the original, 0 to 255. **Clearly off** is the share of pixels where a colour channel is more than 12 of 255 away, about where a difference starts to be visible.

| Mockup | Best result | Difference | Clearly off |
|---|---|---:|---:|
| Twitter-style page | GPT-6.3 Astra ultra, prompt 1 ([folder](experiments/twitter-style/own-model-runs/codex-gpt-6.3-astra-prompt1-01a26c55/)) | **1.65** | 0.6% |
| Music player | GPT-6.3 Astra ultra, prompt 1 ([folder](experiments/music-player/results/codex-gpt-6.3-astra-prompt1-01a26d41/)) | **1.34** | 0.7% |
| Spotify-style page | GPT-6.3 Astra ultra, prompt 1 ([folder](experiments/spotify-style/results/codex-gpt-6.3-astra-prompt1-01a26d5b/)) | **4.79** | 12.9% |

On all three mockups, the prompt that has the model write its own build prompt first (prompt 1) beat the prompt that asks for the page directly (prompt 2).

Each picture below sweeps from the original mockup to the closest result and back, at full size, using the same screenshots as the comparison site. Click one to open it at full resolution.

**Twitter-style page:** the original, then GPT-6.3 Astra ultra, prompt 1

<img src="demo/compare/twitter.avif" alt="The Twitter-style mockup and GPT-6.3 Astra's prompt 1 page, a divider sweeping between them">

**Music player:** the original, then GPT-6.3 Astra ultra, prompt 1

<img src="demo/compare/player.avif" alt="The music player mockup and GPT-6.3 Astra's prompt 1 page, a divider sweeping between them">

**Spotify-style page:** the original, then GPT-6.3 Astra ultra, prompt 1

<img src="demo/compare/spotify.avif" alt="The Spotify-style mockup and GPT-6.3 Astra's prompt 1 page, a divider sweeping between them">

## How the models built them

- **Nearly all of them draw the glass in the browser**, with three.js or plain WebGL and shaders they wrote themselves. The text, buttons and icons are ordinary HTML, CSS and SVG on top, usually with a CSS version for when WebGL fails.
- **Only Antigravity used Blender,** on prompt 1 both times. On 9 December it modelled the glass slabs and droplets in Blender and rendered how light bends through them, then combined those images in three.js. On 13 December it rendered maps for the water droplets and a lens flare, which its three.js glass bends the background through. The GPT-6.3 Astra runs checked whether Blender was installed and never used it, and Claude's prompt 2 run planned a Blender study it never ran.
- **The closest ones measured themselves.** Claude's own-prompt runs and the GPT-6.3 Astra runs wrote their own comparison tools, fitted the glass's settings to the mockup numerically in Python, redrew icons and letters to match, and checked each round with a fresh screenshot.
- **None reached an exact match.** Each one that ended on its own said differences remained, usually in the grass, the thin highlights and small text.

The comparison site has a short note on how each result was made, taken from the model's own chat or notes.

## Every result

Sorted by difference within each mockup. Ended times are US Eastern. *Paused* means Lekan stopped the run before it said it was done.

### Twitter-style page

| Model | Run | Made with | Ended (US Eastern) | Difference | Clearly off | Code |
|---|---|---|---|---:|---:|---|
| GPT-6.3 Astra ultra | Prompt 1 | three.js with fitted data, no Blender | Finished, 12 Dec 10:40 PM | **1.65** | 0.6% | [folder](experiments/twitter-style/own-model-runs/codex-gpt-6.3-astra-prompt1-01a26c55/) |
| Claude Opus 5.5 max | Round 2, attempt 1, unfinished | three.js, fitted settings, no Blender | Paused, 10 Dec 1:52 AM | **4.57** | 16.8% | [folder](experiments/twitter-style/round-2-persistence/box/entrants/ws-3/) |
| Claude Opus 5.5 | Prompt 1, paused | three.js, fitted with its own tools, no Blender | Paused, 10 Dec 5:46 AM | **4.89** | 19.7% | [folder](experiments/twitter-style/own-model-runs/claude-opus-prompt1-14379f65/) |
| Claude Opus 5.5 | Prompt 2, paused | three.js, shader fitted in Python, no Blender | Paused, 10 Dec 5:46 AM | **6.04** | 25.6% | [folder](experiments/twitter-style/own-model-runs/claude-opus-prompt2-63c88002/) |
| GPT-6.3 Astra ultra | Prompt 2 | three.js in one file, no Blender | Finished, 12 Dec 7:43 PM | **6.29** | 24.1% | [folder](experiments/twitter-style/own-model-runs/codex-gpt-6.3-astra-prompt2-01a26c5d/) |
| GPT-6.2 Sol ultra | Prompt 1 | Plain WebGL, CSS fallback, no Blender | Finished, 9 Dec 9:55 PM | **7.94** | 31.5% | [folder](experiments/twitter-style/00-early-benchmark/sol-ultra-demo/) |
| GPT-6.2 Sol ultra | Round 2, attempt 1 | three.js, no Blender | Finished, 9 Dec 10:20 PM | **8.36** | 33.1% | [folder](experiments/twitter-style/round-2-persistence/mac/results/ws-1/attempt-1/snapshot/) |
| GPT-6.2 Sol ultra | Prompt 1, partway through | Plain WebGL, CSS fallback, no Blender | As it was, 9 Dec 9:42 PM | **8.43** | 33.3% | [folder](experiments/twitter-style/00-early-benchmark/rebuilt/codex-own-model-9.31pm/iteration-03-9.42pm/) |
| GPT-6.2 Sol ultra | Round 1, revision | WebGL 2, CSS fallback, no Blender | Finished, 9 Dec 7:22 PM | **9.37** | 39.3% | [folder](experiments/twitter-style/round-1/results/ws-1/attempt-2/snapshot/) |
| GPT-6.2 Sol ultra | Round 2, revision | three.js, no Blender | Finished, 9 Dec 10:31 PM | **10.12** | 40.9% | [folder](experiments/twitter-style/round-2-persistence/mac/results/ws-1/attempt-2/snapshot/) |
| GPT-6.2 Sol ultra | Round 1, attempt 1 | WebGL 2, CSS fallback, no Blender | Finished, 9 Dec 7:13 PM | **10.56** | 48.6% | [folder](experiments/twitter-style/round-1/results/ws-1/attempt-1/snapshot/) |
| GPT-6.2 Sol ultra | First tries, second chat, revision | Plain WebGL, CSS fallback, no Blender | Finished, 9 Dec 7:13 PM | **11.87** | 51.5% | [folder](experiments/twitter-style/00-early-benchmark/rebuilt/sol-ultra-revision-7.13pm/) |
| GPT-6.2 Sol ultra | First tries, second chat, attempt 1 | Plain WebGL, CSS fallback, no Blender | Finished, 9 Dec 7:07 PM | **11.90** | 51.6% | [folder](experiments/twitter-style/00-early-benchmark/rebuilt/sol-ultra-attempt-1-7.07pm/) |
| Claude Opus 5.5 max | Round 1, attempt 1 | three.js, hand-written shaders, no Blender | Finished, 9 Dec 8:04 PM | **12.00** | 58.9% | [folder](experiments/twitter-style/round-1/results/ws-3/attempt-1/snapshot/) |
| Claude Opus 5.5 max | Round 1, revision | three.js, hand-written shaders, no Blender | Finished, 9 Dec 8:31 PM | **12.04** | 58.9% | [folder](experiments/twitter-style/round-1/results/ws-3/attempt-2/snapshot/) |
| GPT-6.2 Sol ultra | First tries, chat, revision | three.js, CSS fallback, no Blender | Finished, 9 Dec 7:02 PM | **12.38** | 56.0% | [folder](experiments/twitter-style/00-early-benchmark/demo/) |
| Gemini 4 Hydrogen xhigh | Prompt 1 | Blender and three.js | Finished, 10 Dec 1:05 AM | **13.15** | 62.1% | [folder](experiments/twitter-style/own-model-runs/antigravity-gemini-4ce8423a/) |
| Gemini 4 Hydrogen xhigh | Round 2, revision | three.js, no Blender | Finished, 9 Dec 9:57 PM | **14.58** | 59.5% | [folder](experiments/twitter-style/round-2-persistence/mac/results/ws-2/attempt-2/snapshot/) |
| Gemini 4 Hydrogen xhigh | Prompt 2 | three.js, no Blender | Finished, 10 Dec 12:06 AM | **15.09** | 64.6% | [folder](experiments/twitter-style/own-model-runs/antigravity-gemini-d16f55e8/) |
| GPT-6.2 Sol ultra | First tries, chat, attempt 1 | three.js, CSS fallback, no Blender | Finished, 9 Dec 6:59 PM | **15.52** | 73.8% | [folder](experiments/twitter-style/00-early-benchmark/snapshots/first/) |
| Gemini 4 Hydrogen xhigh | Round 2, attempt 1 | three.js, no Blender | Finished, 9 Dec 9:48 PM | **15.56** | 61.5% | [folder](experiments/twitter-style/round-2-persistence/mac/results/ws-2/attempt-1/snapshot/) |
| Gemini 4 Hydrogen xhigh | Prompt 1, interactive, 13 Dec | Blender maps and three.js in one file | Finished, 13 Dec 10:01 AM | **15.62** | 68.5% | [folder](experiments/twitter-style/own-model-runs/antigravity-gemini-4-hydrogen-prompt1-072da3a9/) |
| Gemini 4 Hydrogen xhigh | Prompt 2, 13 Dec | three.js, no Blender | Finished, 13 Dec 9:56 AM | **15.97** | 62.5% | [folder](experiments/twitter-style/own-model-runs/antigravity-gemini-4-hydrogen-prompt2-af1ffcf4/) |
| Gemini 4 Hydrogen xhigh | Round 1, revision | three.js, no Blender | Finished, 9 Dec 7:17 PM | **16.33** | 66.3% | [folder](experiments/twitter-style/round-1/results/ws-2/attempt-2/snapshot/) |
| Gemini 4 Hydrogen xhigh | Round 1, attempt 1 | three.js, no Blender | Finished, 9 Dec 7:13 PM | **18.20** | 69.2% | [folder](experiments/twitter-style/round-1/results/ws-2/attempt-1/snapshot/) |
| Gemini web | Second download | three.js, shows its CSS fallback | Finished, 9 Dec 9:48 PM | **19.05** | 74.8% | [folder](experiments/twitter-style/own-model-runs/gemini-web/gemini-code-1796870891121.html) |
| GPT-6.2 Sol ultra | First tries, unfinished | Plain WebGL and CSS, no Blender | Stopped, 9 Dec 6:54 PM | **51.89** | 99.2% | [folder](archive/scratch/tmp/aero-codex.1LPt0OFK/) |
| Gemini web | Search bar only, second download | three.js, search bar only | Finished, 9 Dec 7:23 PM | **53.61** | 87.7% | [folder](experiments/twitter-style/round-1/gemini-web/gemini-code-1796862194625.html) |
| Gemini web | Search bar only, fixed by Codex | Plain WebGL 2, search bar only | Finished, 9 Dec 7:21 PM | **56.84** | 94.0% | [folder](experiments/twitter-style/round-1/gemini-web/frutiger_aero_optical_glass_search_pill_webgl2_dom.html) |
| Gemini web | First download | Plain WebGL | Finished, 9 Dec 9:45 PM | **74.29** | 94.7% | [folder](experiments/twitter-style/own-model-runs/gemini-web/frutiger_aero_optical_glass_studio.html) |
| Gemini web | Search bar only, as downloaded | Plain WebGL 2, search bar only | Finished, 9 Dec 7:16 PM | **185.16** | 100.0% | [folder](experiments/twitter-style/round-1/gemini-web/frutiger_aero_optical_glass_search_pill_webgl2_dom.original-gemini-download.html) |

### Music player

| Model | Run | Made with | Ended (US Eastern) | Difference | Clearly off | Code |
|---|---|---|---|---:|---:|---|
| GPT-6.3 Astra ultra | Prompt 1 | Plain WebGL 2 in one file, no Blender | Finished, 12 Dec 10:19 PM | **1.34** | 0.7% | [folder](experiments/music-player/results/codex-gpt-6.3-astra-prompt1-01a26d41/) |
| GPT-6.3 Astra ultra | Prompt 2 | three.js, no Blender | Finished, 12 Dec 9:58 PM | **1.78** | 1.5% | [folder](experiments/music-player/results/codex-gpt-6.3-astra-prompt2-01a26d3f/) |

### Spotify-style page

| Model | Run | Made with | Ended (US Eastern) | Difference | Clearly off | Code |
|---|---|---|---|---:|---:|---|
| GPT-6.3 Astra ultra | Prompt 1 | three.js, no Blender | Finished, 12 Dec 10:48 PM | **4.79** | 12.9% | [folder](experiments/spotify-style/results/codex-gpt-6.3-astra-prompt1-01a26d5b/) |
| GPT-6.3 Astra ultra | Prompt 2 | three.js, no Blender | Finished, 12 Dec 10:39 PM | **5.05** | 13.9% | [folder](experiments/spotify-style/results/codex-gpt-6.3-astra-prompt2-01a26d57/) |

The screenshots were taken in Chrome on an Apple M5 Mac at each mockup's own size: 1535 × 1024 for the Twitter-style page, 1920 × 1080 at 2× for the music player and 1184 × 875 at 2× for the Spotify-style page. Most of each picture is background, so a small number doesn't always mean the glass looks right. The slider on the site shows that best. The numbers are in [`site/tools/diffs.json`](site/tools/diffs.json) and [`site/tools/offs.json`](site/tools/offs.json), the notes in [`site/tools/manifest.json`](site/tools/manifest.json).

## The prompts

Each mockup was given to the models with two prompts by Lekan:

- **Prompt 1** asks the model for the best way to rebuild the picture, has it write a build prompt, and a fresh chat runs that. The newest versions also ask for every control to work.
- **Prompt 2** asks for the page directly, with a long description of how the glass should behave.

Both tell the model to keep going until the page looks exactly like the picture, and the newest let it install anything it needs. They're in each experiment's `prompts/` folder.

> **Scoring blind?** `experiments/twitter-style/round-1/results/BLIND-KEY.md` and `blind-key.json` say which letter is which model. So do the transcripts and the per-workspace READMEs. Score on `experiments/twitter-style/round-1/review/index.html` first, or use *Hide names* on the site.

## Transcripts

| Folder | Sessions |
|---|---|
| [`archive/transcripts/codex/`](archive/transcripts/codex/) | The Codex sessions of 9 December: the first "could a model rebuild this" chats, the benchmark plan, the Sol Ultra reproduction, the Gemini web prompt rewrite and fix, the own-model runs, and every `codex exec` run in rounds 1 and 2. |
| [`archive/transcripts/claude-code/`](archive/transcripts/claude-code/) | The Claude Code sessions: the repro kit, the session that ran rounds 1 and 2 with its subagents (the Claude entrants), the own-model runs, and the session that built this repo. |
| [`archive/transcripts/antigravity/`](archive/transcripts/antigravity/) | The Antigravity conversations, with their logs, media and plans. |

Each Codex and Claude transcript is a `.jsonl` file with a readable `.md` next to it. Inline screenshots are saved in the matching `.images/` folder.

**How they were cleaned for publishing.** The agents' work was kept: prompts, replies, reasoning summaries, tool calls and tool output. Removed: text the tools add to every session (system reminders, the owner's private notes and memory files, global instructions, Codex developer instructions), Claude Code's internal telemetry, encrypted reasoning and signatures, any line about the owner's unrelated private work (shown as `[line omitted: private]`), email addresses and anything that looked like a credential. Where a session looked through folders outside this project, only the lines about this project were kept (`[N unrelated lines omitted]`).

## Not included

- **The chats of the 12 December GPT-6.3 Astra runs and the 13 December Antigravity runs.** They still need the same cleaning. Each result folder has the model's prompts and plan, and its README, checks or walkthrough.
- **The June–July 2026 attempts** at the first mockup, and their chats.
- **The moving backgrounds and card previews**, which are Apple's footage and too large for git. [`site/tools/make_bg.sh`](site/tools/make_bg.sh) and [`site/tools/capture.mjs`](site/tools/capture.mjs) rebuild them.
- Installed packages (`node_modules/`), downloaded browsers, the Antigravity conversation databases and the Gemini web chats. Round 1's own git history is too big for GitHub, so only its log is in [`archive/git-history/`](archive/git-history/).

The mockups' album art, photos and logos belong to their owners, and the Aerial screensavers' footage to Apple.
