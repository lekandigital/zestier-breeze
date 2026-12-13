# Music player

A glass music player over a mountain photo, 1920 × 1080 at 2× (3840 × 2160). Added 2026-12-12.

| Folder | What it is |
|---|---|
| [`references/`](references/) | `reference.png` is the original mockup. `background.png` is the photo behind it: a frame of Apple's "Through Himalayas" Aerial screensaver, cropped to match. `album-cover.png` is the cover from the mockup, and `reference-images/` has a close-up of the playback buttons. The photo is Apple's and the cover belongs to its owner. |
| [`prompts/`](prompts/) | The two prompts. Prompt 1 asks the model to write its own build prompt, which a fresh chat then runs, and it asks for a fully interactive page. Prompt 2 asks for the page directly. |
| [`results/`](results/) | What came out. |

| Result | Prompt | Time (US Eastern) | Difference from the original | Clearly off |
|---|---|---|---|---:|
| [`codex-gpt-6.3-astra-prompt2-01a26d3f/`](results/codex-gpt-6.3-astra-prompt2-01a26d3f/), GPT-6.3 Astra ultra, Codex in Plan mode | 2 | 2026-12-12, 9:33–9:58 PM, ended on its own | 1.78 of 255 | 1.5% |
| [`codex-gpt-6.3-astra-prompt1-01a26d41/`](results/codex-gpt-6.3-astra-prompt1-01a26d41/), GPT-6.3 Astra ultra, Codex in Plan mode | 1 | 2026-12-12, 9:33–10:19 PM: one chat wrote the build prompt, a fresh chat built the page; ended on its own, saying fine differences remain | **1.34 of 255** | **0.7%** |

**The prompt 1 page is the more complete one:** Play starts on the first click, the lyrics follow the song, and **B** changes the background.

**Known gaps in the prompt 2 page:** the first play takes two clicks, because the page opens showing the pause icon while it's stopped. The lyrics don't follow the song. Its only other background is a checkerboard; the comparison site can put any background behind it.

To compare a result with the original, open https://zestier-breeze-experiments-demo.vercel.app and pick *Music player*. Each result there has a note on how it was made. Neither used Blender: prompt 1 draws everything with plain WebGL 2 in one HTML file, and prompt 2 with three.js.
