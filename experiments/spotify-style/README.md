# Spotify-style page

A glass version of the Spotify desktop app over a meadow, 1184 × 875 at 2× (2368 × 1750). Added 2026-12-12.

| Folder | What it is |
|---|---|
| [`references/`](references/) | `reference.jpeg` is the original mockup. `background.jpeg` is the closest clean background of 35 candidates: 4.6 of 255 average difference in the parts that text and buttons don't cover. `images/` has the covers and photos cut from the mockup, with their places in `positions.json`. The album art and the Spotify logo belong to their owners. |
| [`prompts/`](prompts/) | The two prompts. Prompt 1 asks the model to write its own build prompt and asks for a fully interactive page. Prompt 2 asks for the page directly. |
| `Background comparison.jpg` | The mockup next to the closest backgrounds. |
| [`results/`](results/) | What came out. |

| Result | Prompt | Time (US Eastern) | Difference from the original | Clearly off |
|---|---|---|---|---:|
| [`codex-gpt-6.3-astra-prompt1-01a26d5b/`](results/codex-gpt-6.3-astra-prompt1-01a26d5b/), GPT-6.3 Astra ultra, Codex in Plan mode | 1 | 2026-12-12, 10:00–10:48 PM: one chat wrote the build prompt, a fresh chat built the page; ended on its own after 13 rounds, saying fine differences remain | **4.79 of 255** | **12.9%** |
| [`codex-gpt-6.3-astra-prompt2-01a26d57/`](results/codex-gpt-6.3-astra-prompt2-01a26d57/), GPT-6.3 Astra ultra, Codex in Plan mode | 2 | 2026-12-12, 10:00–10:39 PM, ended on its own | 5.05 of 255 | 13.9% |

The prompt 1 page is in `page/`: open `page/index.html`, which needs only the `aero.js` beside it. Its source is in `src/`, and `tests/` has its 17 interaction tests. Press **B** to change its background. The prompt 2 page is `index.html` in its folder; **G** shows a checkerboard behind the glass and **C** its CSS version. Both draw the glass with three.js and neither used Blender.

To compare them with the original, open https://zestier-breeze-experiments-demo.vercel.app and pick *Spotify-style page*.
