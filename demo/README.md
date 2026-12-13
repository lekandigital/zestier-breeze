# Every result, moving

Each picture is the model's own page running in Chrome over *Hawaii*, one of Apple's Aerial screensavers (footage by Apple), at the mockup's full size. Click a picture to open it at full resolution. The pages' code is unchanged: a small script ([`../site/src/motion.js`](../site/src/motion.js)) swaps the wallpaper for the moving picture and asks the page to redraw.

To use the pages yourself, over any background and next to the original: **https://zestier-breeze-experiments-demo.vercel.app**

Times are US Eastern. **Difference** is the average colour difference from the original mockup, 0 to 255, and **clearly off** the share of pixels more than 12 of 255 away; both are measured on the page over its own wallpaper, not over the Aerial.

Contents: [Twitter-style page](#twitter-style-page) · [Music player](#music-player) · [Spotify-style page](#spotify-style-page) · [One page over every background](#one-page-over-every-background)

## Twitter-style page

### First pass, before the benchmark

#### GPT-6.2 Sol ultra · first tries, unfinished

Codex · 9 December, 6:48–6:54 PM · stopped · Plain WebGL and CSS, no Blender · difference **51.89**, 99.2% clearly off · [code](../archive/scratch/tmp/aero-codex.1LPt0OFK/)

<img src="motion/e-codex-exec.avif" alt="GPT-6.2 Sol ultra, first tries, unfinished, over the Hawaii Aerial screensaver">

*Unfinished: app.js and layout.css were never written. It never finishes loading, so this is a still.*

#### GPT-6.2 Sol ultra · first tries, chat, attempt 1

Codex chat · 9 December, 6:39–6:59 PM · finished · three.js, CSS fallback, no Blender · difference **15.52**, 73.8% clearly off · [code](../experiments/twitter-style/00-early-benchmark/snapshots/first/)

<img src="motion/e-chat-first.avif" alt="GPT-6.2 Sol ultra, first tries, chat, attempt 1, over the Hawaii Aerial screensaver">

#### GPT-6.2 Sol ultra · first tries, chat, revision

Codex chat · 9 December, to 7:02 PM · finished · three.js, CSS fallback, no Blender · difference **12.38**, 56.0% clearly off · [code](../experiments/twitter-style/00-early-benchmark/demo/)

<img src="motion/e-chat-rev.avif" alt="GPT-6.2 Sol ultra, first tries, chat, revision, over the Hawaii Aerial screensaver">

#### GPT-6.2 Sol ultra · first tries, second chat, attempt 1

Codex chat · 9 December, 6:56–7:07 PM · finished · Plain WebGL, CSS fallback, no Blender · difference **11.90**, 51.6% clearly off · [code](../experiments/twitter-style/00-early-benchmark/rebuilt/sol-ultra-attempt-1-7.07pm/)

<img src="motion/e-sol-1.avif" alt="GPT-6.2 Sol ultra, first tries, second chat, attempt 1, over the Hawaii Aerial screensaver">

*Rebuilt from the chat’s transcript.*

#### GPT-6.2 Sol ultra · first tries, second chat, revision

Codex chat · 9 December, 7:08–7:13 PM · finished · Plain WebGL, CSS fallback, no Blender · difference **11.87**, 51.5% clearly off · [code](../experiments/twitter-style/00-early-benchmark/rebuilt/sol-ultra-revision-7.13pm/)

<img src="motion/e-sol-2.avif" alt="GPT-6.2 Sol ultra, first tries, second chat, revision, over the Hawaii Aerial screensaver">

*Rebuilt from the chat’s transcript.*

### Round 1

#### GPT-6.2 Sol ultra · round 1, attempt 1

Codex · 9 December, 7:03–7:13 PM · finished · WebGL 2, CSS fallback, no Blender · difference **10.56**, 48.6% clearly off · [code](../experiments/twitter-style/round-1/results/ws-1/attempt-1/snapshot/)

<img src="motion/r1-gpt-1.avif" alt="GPT-6.2 Sol ultra, round 1, attempt 1, over the Hawaii Aerial screensaver">

#### GPT-6.2 Sol ultra · round 1, revision

Codex · 9 December, 7:14–7:22 PM · finished · WebGL 2, CSS fallback, no Blender · difference **9.37**, 39.3% clearly off · [code](../experiments/twitter-style/round-1/results/ws-1/attempt-2/snapshot/)

<img src="motion/r1-gpt-2.avif" alt="GPT-6.2 Sol ultra, round 1, revision, over the Hawaii Aerial screensaver">

#### Gemini 4 Hydrogen xhigh · round 1, attempt 1

Antigravity · 9 December, 7:03–7:13 PM · finished · three.js, no Blender · difference **18.20**, 69.2% clearly off · [code](../experiments/twitter-style/round-1/results/ws-2/attempt-1/snapshot/)

<img src="motion/r1-gemini-1.avif" alt="Gemini 4 Hydrogen xhigh, round 1, attempt 1, over the Hawaii Aerial screensaver">

#### Gemini 4 Hydrogen xhigh · round 1, revision

Antigravity · 9 December, 7:14–7:17 PM · finished · three.js, no Blender · difference **16.33**, 66.3% clearly off · [code](../experiments/twitter-style/round-1/results/ws-2/attempt-2/snapshot/)

<img src="motion/r1-gemini-2.avif" alt="Gemini 4 Hydrogen xhigh, round 1, revision, over the Hawaii Aerial screensaver">

#### Claude Opus 5.5 max · round 1, attempt 1

Claude Code subagent · 9 December, 7:17–8:04 PM · finished · three.js, hand-written shaders, no Blender · difference **12.00**, 58.9% clearly off · [code](../experiments/twitter-style/round-1/results/ws-3/attempt-1/snapshot/)

<img src="motion/r1-claude-1.avif" alt="Claude Opus 5.5 max, round 1, attempt 1, over the Hawaii Aerial screensaver">

#### Claude Opus 5.5 max · round 1, revision

Claude Code subagent · 9 December, 8:05–8:31 PM · finished · three.js, hand-written shaders, no Blender · difference **12.04**, 58.9% clearly off · [code](../experiments/twitter-style/round-1/results/ws-3/attempt-2/snapshot/)

<img src="motion/r1-claude-2.avif" alt="Claude Opus 5.5 max, round 1, revision, over the Hawaii Aerial screensaver">

#### Gemini web · search bar only, as downloaded

Run by Lekan in the browser · 9 December, before 7:17 PM · finished · Plain WebGL 2, search bar only · difference **185.16**, 100.0% clearly off · [code](../experiments/twitter-style/round-1/gemini-web/frutiger_aero_optical_glass_search_pill_webgl2_dom.original-gemini-download.html)

<img src="motion/r1-gemweb-orig.avif" alt="Gemini web, search bar only, as downloaded, over the Hawaii Aerial screensaver">

*Crashes on load. This is a still of what it shows.*

#### Gemini web · search bar only, fixed by Codex

Run by Lekan in the browser · 9 December, 7:17–7:21 PM · finished · Plain WebGL 2, search bar only · difference **56.84**, 94.0% clearly off · [code](../experiments/twitter-style/round-1/gemini-web/frutiger_aero_optical_glass_search_pill_webgl2_dom.html)

<img src="motion/r1-gemweb-fixed.avif" alt="Gemini web, search bar only, fixed by Codex, over the Hawaii Aerial screensaver">

#### Gemini web · search bar only, second download

Run by Lekan in the browser · 9 December, 7:23 PM · finished · three.js, search bar only · difference **53.61**, 87.7% clearly off · [code](../experiments/twitter-style/round-1/gemini-web/gemini-code-1796862194625.html)

<img src="motion/r1-gemweb-code.avif" alt="Gemini web, search bar only, second download, over the Hawaii Aerial screensaver">

### Round 2, with the persistence line

#### Gemini 4 Hydrogen xhigh · round 2, attempt 1

Antigravity, on the box · 9 December, 9:33–9:48 PM · finished · three.js, no Blender · difference **15.56**, 61.5% clearly off · [code](../experiments/twitter-style/round-2-persistence/mac/results/ws-2/attempt-1/snapshot/)

<img src="motion/r2-gemini-1.avif" alt="Gemini 4 Hydrogen xhigh, round 2, attempt 1, over the Hawaii Aerial screensaver">

#### Gemini 4 Hydrogen xhigh · round 2, revision

Antigravity, on the box · 9 December, 9:51–9:57 PM · finished · three.js, no Blender · difference **14.58**, 59.5% clearly off · [code](../experiments/twitter-style/round-2-persistence/mac/results/ws-2/attempt-2/snapshot/)

<img src="motion/r2-gemini-2.avif" alt="Gemini 4 Hydrogen xhigh, round 2, revision, over the Hawaii Aerial screensaver">

#### GPT-6.2 Sol ultra · round 2, attempt 1

Codex · 9 December, 10:04–10:20 PM · finished · three.js, no Blender · difference **8.36**, 33.1% clearly off · [code](../experiments/twitter-style/round-2-persistence/mac/results/ws-1/attempt-1/snapshot/)

<img src="motion/r2-gpt-1.avif" alt="GPT-6.2 Sol ultra, round 2, attempt 1, over the Hawaii Aerial screensaver">

#### GPT-6.2 Sol ultra · round 2, revision

Codex · 9 December, 10:21–10:31 PM · finished · three.js, no Blender · difference **10.12**, 40.9% clearly off · [code](../experiments/twitter-style/round-2-persistence/mac/results/ws-1/attempt-2/snapshot/)

<img src="motion/r2-gpt-2.avif" alt="GPT-6.2 Sol ultra, round 2, revision, over the Hawaii Aerial screensaver">

#### Claude Opus 5.5 max · round 2, attempt 1, unfinished

Claude Code subagent · 9 December 10:04 PM–1:52 AM · paused · three.js, fitted settings, no Blender · difference **4.57**, 16.8% clearly off · [code](../experiments/twitter-style/round-2-persistence/box/entrants/ws-3/)

<img src="motion/r2-claude-1.avif" alt="Claude Opus 5.5 max, round 2, attempt 1, unfinished, over the Hawaii Aerial screensaver">

*Paused before it finished: the box account hit its usage limit.*

### Each model's own run of the two prompts

#### GPT-6.2 Sol ultra · prompt 1, partway through

Codex chat · 9 December, 9:42 PM · partway · Plain WebGL, CSS fallback, no Blender · difference **8.43**, 33.3% clearly off · [code](../experiments/twitter-style/00-early-benchmark/rebuilt/codex-own-model-9.31pm/iteration-03-9.42pm/)

<img src="motion/o-codex-chat2.avif" alt="GPT-6.2 Sol ultra, prompt 1, partway through, over the Hawaii Aerial screensaver">

*The same chat’s page at 9:42 PM, rebuilt from its transcript.*

#### GPT-6.2 Sol ultra · prompt 1

Codex chat · 9 December, 9:31–9:55 PM · finished · Plain WebGL, CSS fallback, no Blender · difference **7.94**, 31.5% clearly off · [code](../experiments/twitter-style/00-early-benchmark/sol-ultra-demo/)

<img src="motion/o-codex-chat1.avif" alt="GPT-6.2 Sol ultra, prompt 1, over the Hawaii Aerial screensaver">

#### Claude Opus 5.5 · prompt 1, paused

Claude Code · 9 December 9:30 PM–5:46 AM · paused · three.js, fitted with its own tools, no Blender · difference **4.89**, 19.7% clearly off · [code](../experiments/twitter-style/own-model-runs/claude-opus-prompt1-14379f65/)

<img src="motion/o-claude-p1.avif" alt="Claude Opus 5.5, prompt 1, paused, over the Hawaii Aerial screensaver">

*Paused by Lekan at iteration 47. It never said it was done.*

#### Claude Opus 5.5 · prompt 2, paused

Claude Code · 9 December 9:31 PM–5:46 AM · paused · three.js, shader fitted in Python, no Blender · difference **6.04**, 25.6% clearly off · [code](../experiments/twitter-style/own-model-runs/claude-opus-prompt2-63c88002/)

<img src="motion/o-claude-p2.avif" alt="Claude Opus 5.5, prompt 2, paused, over the Hawaii Aerial screensaver">

*Paused by Lekan at iteration 30. It never said it was done.*

#### Gemini 4 Hydrogen xhigh · prompt 1

Antigravity · 9 December, 9:34–10:21 PM · finished · Blender and three.js · difference **13.15**, 62.1% clearly off · [code](../experiments/twitter-style/own-model-runs/antigravity-gemini-4ce8423a/)

<img src="motion/o-agy-p1.avif" alt="Gemini 4 Hydrogen xhigh, prompt 1, over the Hawaii Aerial screensaver">

#### Gemini 4 Hydrogen xhigh · prompt 2

Antigravity · 9 December, 9:34–10:20 PM · finished · three.js, no Blender · difference **15.09**, 64.6% clearly off · [code](../experiments/twitter-style/own-model-runs/antigravity-gemini-d16f55e8/)

<img src="motion/o-agy-p2.avif" alt="Gemini 4 Hydrogen xhigh, prompt 2, over the Hawaii Aerial screensaver">

#### Gemini web · first download

Run by Lekan in the browser · 9 December, 9:45 PM · finished · Plain WebGL · difference **74.29**, 94.7% clearly off · [code](../experiments/twitter-style/own-model-runs/gemini-web/frutiger_aero_optical_glass_studio.html)

<img src="motion/o-gemweb-945.avif" alt="Gemini web, first download, over the Hawaii Aerial screensaver">

#### Gemini web · second download

Run by Lekan in the browser · 9 December, 9:48 PM · finished · three.js, shows its CSS fallback · difference **19.05**, 74.8% clearly off · [code](../experiments/twitter-style/own-model-runs/gemini-web/gemini-code-1796870891121.html)

<img src="motion/o-gemweb-948.avif" alt="Gemini web, second download, over the Hawaii Aerial screensaver">

*Its WebGL fails at the start, so it shows its CSS fallback.*

#### GPT-6.3 Astra ultra · prompt 2

Codex, Plan mode · 12 December, 5:26–5:54 PM, two fixes by 7:43 PM · finished · three.js in one file, no Blender · difference **6.29**, 24.1% clearly off · [code](../experiments/twitter-style/own-model-runs/codex-gpt-6.3-astra-prompt2-01a26c5d/)

<img src="motion/o-astra-p2.avif" alt="GPT-6.3 Astra ultra, prompt 2, over the Hawaii Aerial screensaver">

#### GPT-6.3 Astra ultra · prompt 1

Codex, Plan mode · 12 December, 5:17–10:40 PM, with four follow-ups · finished · three.js with fitted data, no Blender · difference **1.65**, 0.6% clearly off · [code](../experiments/twitter-style/own-model-runs/codex-gpt-6.3-astra-prompt1-01a26c55/public/)

<img src="motion/o-astra-p1.avif" alt="GPT-6.3 Astra ultra, prompt 1, over the Hawaii Aerial screensaver">

## Music player

#### GPT-6.3 Astra ultra · prompt 2

Codex, Plan mode · 12 December, 9:33–9:58 PM · finished · three.js, no Blender · difference **1.78**, 1.5% clearly off · [code](../experiments/music-player/results/codex-gpt-6.3-astra-prompt2-01a26d3f/)

<img src="motion/player-astra-p2.avif" alt="GPT-6.3 Astra ultra, prompt 2, over the Hawaii Aerial screensaver">

#### GPT-6.3 Astra ultra · prompt 1

Codex, Plan mode · 12 December, 9:33–10:19 PM · finished · Plain WebGL 2 in one file, no Blender · difference **1.34**, 0.7% clearly off · [code](../experiments/music-player/results/codex-gpt-6.3-astra-prompt1-01a26d41/)

<img src="motion/player-astra-p1.avif" alt="GPT-6.3 Astra ultra, prompt 1, over the Hawaii Aerial screensaver">

## Spotify-style page

#### GPT-6.3 Astra ultra · prompt 1

Codex, Plan mode · 12 December, 10:00–10:48 PM · finished · three.js, no Blender · difference **4.79**, 12.9% clearly off · [code](../experiments/spotify-style/results/codex-gpt-6.3-astra-prompt1-01a26d5b/page/)

<img src="motion/spotify-astra-p1.avif" alt="GPT-6.3 Astra ultra, prompt 1, over the Hawaii Aerial screensaver">

#### GPT-6.3 Astra ultra · prompt 2

Codex, Plan mode · 12 December, 10:00–10:39 PM · finished · three.js, no Blender · difference **5.05**, 13.9% clearly off · [code](../experiments/spotify-style/results/codex-gpt-6.3-astra-prompt2-01a26d57/)

<img src="motion/spotify-astra-p2.avif" alt="GPT-6.3 Astra ultra, prompt 2, over the Hawaii Aerial screensaver">

*Its three.js glass loads the meadow in a way the background script can't swap yet, so this is the page over its own wallpaper.*

## One page over every background

GPT-6.3 Astra's prompt 2 page on the Twitter-style mockup, over its own wallpaper and then each background on the comparison site, 1.4 seconds each: 22 Aerial screensavers (footage by Apple), 8 test patterns, the Blender bubbles, NASA's Earth from the ISS and the checkerboard. They show how the glass handles different colours, shapes, text, near white and near black.

<img src="backgrounds.avif" alt="The same glass page over 34 different backgrounds, one after another">
