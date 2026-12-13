# Offline verification

Chrome reported `ANGLE (NVIDIA, Vulkan 1.4.312 (NVIDIA NVIDIA GeForce RTX 3090 Ti (0x00002203)), NVIDIA)`. The two untouched 3840 × 2160 PNGs have the same SHA-256 digest. The Playwright context was offline and loaded the HTML directly from disk. The harness captured no page errors, shader failures or network requests.

## Image comparisons

[Full resolution](side-by-side.png) · [Overview](overview.png) · [Absolute difference](difference.png) · [8× difference](amplified.png) · [Playback crop](playback-pair.png)

The reference is on the left. Mean error uses 8-bit RGB levels, and SSIM uses luminance. The designated interface rectangle includes both the plaque and the overlapping controls.

| Region | Mean absolute error | SSIM |
|---|---:|---:|
| Full frame | 1.251 | 0.98905 |
| Player area | 1.247 | 0.98790 |
| Track recess | 1.103 | 0.98859 |
| Header | 1.722 | 0.98030 |
| Current lyric | 3.151 | 0.95962 |
| Microphone | 1.691 | 0.98506 |
| Playback crop | 1.518 | 0.98293 |
| Progress rail | 0.725 | 0.99481 |

## Browser checks

[Input and focus screenshots](states-1.png) · [Background screenshots](states-2.png) · [Recovery and resize screenshots](states-3.png)

- Initial moment and accessibility tree
- Hover, press, playback progression, karaoke, follow, pause
- Resume and live lyrics toggle
- Mapped seek, captured drag outside both endpoints, release, keyboard seek
- Shuffle cycle, history and forward queue
- Sequential wrap, repeat and automatic advancement
- Previous from initial shuffled track, forward history, transport key seeking
- Wheel scroll, multiple track selections and metadata
- Lyrics manual scrolling, idle follow, click seek while paused and playing
- Tab, visible focus, Enter, Space, B menu navigation and focus restoration
- Menu backgrounds, white and black transmission, restore
- File chooser, drop and element API for images and video
- Stale decode ignored and invalid file reported without losing background
- Live canvas resizing, failed replacement preserves current source, paused media sync
- Viewport resize and overlap hits, seeking, scrolling at 1280 × 720, DPR 1
- Viewport resize and overlap hits, seeking, scrolling at 390 × 844, DPR 2

The frozen view is reproducible. Some differences persist in letter contours, grain, reflections and the reconstructed rim when magnified. Hardware testing covered Linux with the NVIDIA GPU. Apple Silicon was not exercised.

Build SHA-256 is `a1bcdc7319fda02eef537158c745a15317541fe1baaaf76028d65011ec7cb357`.
