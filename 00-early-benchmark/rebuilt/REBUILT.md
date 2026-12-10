# Rebuilt GPT-6.2 Sol ultra pages

`../sol-ultra-demo/` was edited in place by several Codex runs, one after another. Each run overwrote the code of the one before it, so only the latest code was left on disk. Screenshots of every stage survived, but their code did not. This folder rebuilds that code from the Codex transcripts, and every rebuilt page has been checked against the original screenshots.

All times are US Eastern on 2026-12-09.

## 1. "Reproduce with Sol Ultra" (6:56–7:13 PM)

- `sol-ultra-attempt-1-7.07pm/` is the first attempt (6:56–7:07 PM). Its original screenshots are in `../sol-ultra-first/`.
- `sol-ultra-revision-7.13pm/` is the revision (7:08–7:13 PM). Its original screenshots are in `../sol-ultra-final/`.

[`replay.py`](replay.py) starts from the untouched `../starter/`. It replays every step that wrote a page file, in timestamp order, taken from the Codex rollouts of that run (`18-56-01`, `18-56-36`, and the helpers `18-56-50`, `18-56-56`, `18-57-00`). That's 13 patches and 3 shell writes, and all of them applied cleanly. The replay stops at 00:08 UTC for the first attempt and at 00:14 UTC for the revision:

```
CUTOFF=2026-12-10T00:14:00 python3 replay.py out-dir
```

## 2. The own-model prompt runs (9:31–9:55 PM)

One Codex chat worked on `../sol-ultra-demo/`, together with three helper agents it started. They edited the same files at the same time:

- The chat (`21-30-57`) ran from 9:31 to 9:55 PM.
- Its helpers, named by Codex: Helmholtz (`21-31-14`, "repo"), Huygens (`21-31-16`, "optics") and Archimedes (`21-33-35`, "decor", 9:33–9:43 PM).

An earlier version of this note called `21-33-35` a second chat. Its session metadata shows it is a helper forked from `21-30-57` (`thread_source: subagent`, `parent_thread_id` = the chat). The two user messages in it are copies of the chat's own.

Their edits interleave. The chat kept going after Archimedes finished, so the page as it stood at that moment was overwritten.

[`replay_own.py`](replay_own.py) starts from `sol-ultra-revision-7.13pm/` and replays the page edits from all four sessions in timestamp order: 32 patches and 1 shell write. It saves a snapshot just before each of the runs' own captures in `../captures/reference-match/iteration-NN/`. Those folders are in `codex-own-model-9.31pm/`:

| Folder | Code as it stood at | Matches captures in |
|---|---|---|
| `iteration-00-9.34pm/` | 9:34:25 PM | `iteration-00/` |
| `iteration-01-9.36pm/` | 9:36:00 PM | `iteration-01/` |
| `iteration-02-9.39pm/` | 9:38:54 PM | `iteration-02/` |
| `iteration-03-9.42pm/` | 9:42:25 PM. This is also the page when the **Archimedes helper finished** (9:43:37 PM): no edits landed between 9:42:17 and 9:44:01. | `iteration-03/` |
| `iteration-04-9.49pm/` | 9:48:45 PM | `iteration-04/` |
| `iteration-05-9.50pm/` | 9:50:30 PM | `iteration-05/` |
| `iteration-06-9.52pm/` | 9:52:30 PM | `iteration-06/` |

The end of the chat (9:55 PM) is `../sol-ultra-demo/` itself. The replay's end state is byte-identical to it in all four files (`index.html`, `styles.css`, `glass.js`, `app.js`). That also confirms the 7:13 PM rebuild independently, because the chain only lands on the right result if it starts from the right page.

To run it:

```
python3 replay_own.py out-dir it03=2026-12-10T02:42:25 ...
```

`assets/aero-bg-graded.png` is a binary that chat 1 generated at 9:48 PM. The replay copies it from `../sol-ultra-demo/assets/`, which holds the final version. Only iterations 04 to 06 use it.

## Verification

Each rebuilt page was rendered with the benchmark's own `../tools/capture.mjs`, in the same Chromium 141.0.7390.37 build with SwiftShader. The renders are in each folder's `verify-render/`.

- **7:07 and 7:13 PM:** all 6 images match the original captures with 0 differing pixels: wallpaper, checkerboard and forced CSS, each as a full frame and a pill crop. The keyboard, resize, pill-bounds and error results in `capture.json` are identical too.
- **9:34–9:52 PM:** all 44 images across the 7 iterations and the final capture match with 0 differing pixels. In `capture.json`, the only fields that differ are two timing measurements: `networkSettled` and the frame-to-frame `changedPixelFraction`. Neither depends on the code. The capture-tool edits made during these runs, at 9:45 and 9:48 PM, add a screenshot timeout and a ready-flag wait that only pages with the flag use, so the current tool renders the earlier iterations the same way.
