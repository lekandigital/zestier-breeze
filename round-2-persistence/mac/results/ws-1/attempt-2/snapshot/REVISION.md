Revision round. This is your one revision pass.

The benchmark harness rendered your first attempt in its pinned Chromium (159.0.8154.6, GPU WebGL, 1535 × 1024, DPR 1). The results are in `review-1/` in this folder:

- `review-1/compare-pill.png`: the reference pill at the top. Below it is your pill, cropped from the full frame and enlarged to 1024 × 162 the same way. Below that is your pill over the checkerboard, and then your pill with WebGL turned off.
- `review-1/compare-full.png`: the reference and your page side by side, each at 50%.
- `review-1/full.png`, `checker.png`, `nowebgl.png` and `param-css.png`: full 1535 × 1024 frames.
- `review-1/keyboard-typed.png`, `resize-1180x820.png` and `resize-1920x1080.png`: the page after tabbing to the search field and typing, and after live resizes.
- `review-1/HARNESS.md`: what the harness measured, which covers errors, blocked requests, keyboard reach and resize stability.

Open these images and compare them with `reference/reference-full.png` and `reference/reference-pill.png`. Then revise the page to bring it closer to the brief. The `<persistence>` instructions in `BRIEF.md` apply to this round too: keep going until your page looks exactly like the reference images before you end your turn. The brief and conventions in `BRIEF.md` still apply, and `tools/shoot.mjs` is still available. When you finish, update `NOTES.md` with what you changed in this round.
