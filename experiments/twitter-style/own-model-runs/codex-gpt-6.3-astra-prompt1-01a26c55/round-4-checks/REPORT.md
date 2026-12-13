# Aero glass verification

[Full resolution comparison](side.png) · [Browser capture](browser.png) · [4× overview](proof/summary.png) · [6× details](proof/remaining.png) · [Difference ×8](difference-8x.png) · [Overlay](overlay.png) · [Alternating frames](blink.png)

The current page differs from the target in **1,530,406 of 1,571,840 pixels**. The largest error is 34 in the R channel at (2, 790). A clean reload changed **0 pixels**. Open the reference on the left of the full comparison. The enlarged sheets show the reference, the saved build, the updated build, and the difference from the target amplified eight times.

The capture used Playwright Chromium on Ubuntu, ANGLE Vulkan and the RTX 3090 Ti at 1535 × 1024, DPR 1, zoom 100%, with sRGB output. The larger screen checks ran at 1800 × 1001 CSS pixels with DPR 2. These tests do not cover Apple Metal.

## Clear search glass

The search field now draws its contrast in the white letters' shadows. [Old and new focus](proof/search-focus.png) and [all eight backgrounds](focus/contact.png) show the result. The latter compares idle, focused and typed states. The unobscured interior at x 1205–1362, y 50–74 showed **zero channel change** on focus, typing or blur over the original, checker, white, black, yellow, red and multicolour backgrounds. [Raw measurements](focus/contrast.json) exclude the moving video. The search-only version matched the [saved capture](../base/browser.png) byte for byte at rest.

## Visual comparison

All channel errors use 8-bit RGB. The comparison is against the same supplied reference throughout. No regression in mean or RMS error was found in the 64 named regions. The regional and full measurements also cover the [second load](reload/metrics.json).

| Capture | Mean absolute error | RMS error | RGB SSIM | 99th percentile | Peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Saved before fix4](../base/side.png) | 2.4117 | 3.9520 | 0.959580 | 15 | 68 |
| [Search focus](../search/side.png) | 2.4117 | 3.9520 | 0.959580 | 15 | 68 |
| [Wallpaper registration](../bend/side.png) | 2.3625 | 3.8517 | 0.961293 | 15 | 68 |
| [Compass cloud](../loft/side.png) | 2.3368 | 3.8082 | 0.961581 | 15 | 68 |
| [Blade illumination](../sun/side.png) | 2.2229 | 3.5900 | 0.965059 | 14 | 68 |
| [Symbols](../ink/side.png) | 2.2097 | 3.5495 | 0.965221 | 13 | 65 |
| [Meadow bubbles](../dew/side.png) | 2.2024 | 3.5265 | 0.965401 | 13 | 65 |
| [Optical rims](../polish/side.png) | 1.9534 | 2.9808 | 0.968943 | 11 | 65 |
| [Sky and bubbles](../vapor/side.png) | 1.8763 | 2.8301 | 0.969978 | 10 | 51 |
| [Grass highlights](../hillside/side.png) | 1.8228 | 2.7271 | 0.971000 | 10 | 51 |
| [Corner glints and feed controls](../fringe/side.png) | 1.8065 | 2.6809 | 0.971355 | 9 | 51 |
| [Exposed sky](../air/side.png) | 1.7775 | 2.6365 | 0.971733 | 9 | 51 |
| [Grain, buttons and stars](../pin/side.png) | 1.6794 | 2.5380 | 0.975485 | 9 | 39 |
| [Side lighting](../cast/side.png) | 1.6492 | 2.4632 | 0.976064 | 9 | 39 |
| [Verified result](../final/side.png) | 1.6480 | 2.4594 | 0.976072 | 9 | 34 |

### Selected regions

See [comparison data](comparison.json) for the rest, and [regional statistics](metrics.json) for luminance, sharpness, edge offsets, and percentiles.

| Region | Saved mean | Final mean | Saved RMS | Final RMS |
| --- | ---: | ---: | ---: | ---: |
| [gap](proof/grass-detail.png) | 6.038 | 2.832 | 8.208 | 3.824 |
| [account face](proof/account.png) | 4.092 | 2.159 | 6.277 | 3.016 |
| [west edge](proof/upper.png) | 5.488 | 3.003 | 7.606 | 4.208 |
| [east edge](proof/upper.png) | 4.944 | 2.964 | 7.031 | 4.184 |
| [west floor](proof/grass.png) | 4.614 | 2.175 | 6.534 | 3.124 |
| [lower strip](proof/strip.png) | 4.685 | 2.213 | 6.845 | 3.174 |
| [side glass](proof/lower.png) | 1.976 | 1.516 | 2.664 | 2.027 |
| [channel](proof/grass.png) | 6.013 | 2.494 | 8.450 | 3.418 |
| [compass cloud](proof/cloud.png) | 8.154 | 1.016 | 10.529 | 1.429 |
| [nav corner](proof/rims.png) | 4.353 | 2.631 | 6.880 | 3.599 |
| [nav foot](proof/rims.png) | 6.574 | 2.253 | 8.895 | 3.142 |
| [lower feed left](proof/rims.png) | 4.999 | 2.408 | 7.926 | 3.482 |
| [lower feed right](proof/rims.png) | 4.822 | 1.977 | 7.760 | 2.691 |
| [outer arc](proof/rims.png) | 6.450 | 2.788 | 8.874 | 3.789 |
| [tools](proof/icons.png) | 2.525 | 1.836 | 4.689 | 3.009 |
| [globe](proof/icons.png) | 4.280 | 2.565 | 7.640 | 4.206 |
| [gear glyph](proof/icons.png) | 5.446 | 3.052 | 8.518 | 4.283 |
| [X](proof/icons.png) | 4.599 | 3.136 | 7.383 | 4.371 |
| [feather](proof/icons.png) | 3.943 | 3.058 | 6.386 | 4.117 |
| [west dew](proof/tiny.png) | 7.357 | 3.162 | 9.714 | 4.294 |
| [glass bubble](proof/tiny.png) | 8.516 | 3.317 | 11.343 | 4.553 |
| [east bubble](proof/tiny.png) | 8.318 | 3.903 | 11.385 | 5.373 |

## Remaining differences under magnification

[Sixfold enlargement](proof/remaining.png) uses nearest-neighbor sampling to preserve every source value. The [grass detail](proof/grass-detail.png) shows the grain at the west bank, the crossing tip above the account and the near field. The first [registration trial](../grass/West-warp.png) shows, from the left, the target, saved build, a warp of the clean photograph, and a warp of the project's retouch. The clean photograph has additional stems. A smooth warp can relocate them but cannot change their number. The page therefore bends the independently graded landscape, then models individual blade surfaces and reflections.

The different stems and different grain leave faint texture differences in the lawn. The soft edge of the cloud beside the compass still scatters light differently at small scales. The narrow reflections at the ends of the bevels have slightly different widths. Some curved and slanted icon edges have different subpixel coverage. See the [navigation](detail/glyphs/navigation.png), [toolbar](detail/glyphs/toolbar.png), [details](detail/glyphs/details.png), [feed](detail/actions/row1.png), and [search](detail/pill.png) enlargements.

I tested whether the remaining error could be removed by adjusting focus or alignment. The [contrast study](proof/focus.png) compares the current result with matching the target's fine contrast and fitting it for lowest RMS error. In a second [registration study](proof/camera.json), each crop was allowed its own horizontal shift, vertical shift and high-frequency gain. These trials used offline captures only. They show what those adjustments can and cannot resolve. They cannot prove a global optimum across all possible renderers.

| Crop | Actual RMS | Lowest trial RMS |
| --- | ---: | ---: |
| West bank at the navigation corner | 4.370 | 4.359 |
| Two blades above the account | 4.255 | 4.236 |
| Dew and the bottom seam | 3.382 | 3.378 |
| Lower-right corner of the frame | 3.851 | 3.849 |
| Cloud behind the compass | 2.353 | 2.350 |
| End of the inner glint | 3.502 | 3.501 |
| Toolbar photo and corner | 2.512 | 2.512 |
| Feather cutout | 3.324 | 3.324 |

## Browser checks

The [custom background comparison](live-parity.json) covers 24 paired captures across four sizes. All differences from the saved build are confined to the revised icon shapes and their two-pixel filtering margin. The test uses the edited symbols' alpha and color bounds. The scenery changed only on the supplied wallpaper.

[Download the page files](aero-glass.zip) to run the page on a separate computer. Serve the extracted directory over HTTP.

The clean wallpaper is byte-identical to the permitted PNG. The [audited requests and asset hashes](verification.json) show 39 local requests per untouched capture, no external requests and no reference assets. The calibration studies, captures and comparison tools reside outside the served directory.

The [control checklist](../../../CONTROLS.md) maps each control to the action and check. Captures use real HTML controls, mouse clicks, browser file chooser events, keyboard input and drag events carrying local files. The initial page has no visible text. The tests cover the empty and populated states. Each viewport returned to the same untouched pixels after reload.

| CSS viewport | Device scale | UI states | Background samples | Interactions |
| --- | ---: | ---: | --- | --- |
| 1535 × 1024 | 1 | 51 | [Media](native/contact.jpg) | [Gallery](native/interactions/contact-0.jpg) |
| 1800 × 1001 | 2 | 37 | [Media](mac-size/contact.jpg) | [Gallery](mac-size/interactions/contact-0.jpg) |
| 800 × 1200 | 2 | 37 | [Media](portrait/contact.jpg) | [Gallery](portrait/interactions/contact-0.jpg) |
| 640 × 414 | 1 | 37 | [Media](small/contact.jpg) | [Gallery](small/interactions/contact-0.jpg) |

An earlier portrait check caught 26 icon-edge pixels that varied by up to 1 level per channel between its [initial image](inspection/portrait-first/browser.png) and [reload](inspection/portrait-first/clean-reload.png). This happened at 800 × 1200 with DPR 2 and a fractional scale. The repeated run matched exactly. The native comparison was stable.


The [pointer checks](pointer/states.png) cover 56 labeled hit centers. The [composer](composer/overview.png) has 16 captured states. The [secondary gallery](secondary/contact.jpg) contains 26 nested menu and filter checks. The [scheduling tests](edge-cases/cases.json) verify that a delivery during a note, search or reply preserves the editor. The [native header](detail/native-backgrounds.png) and [2× header](detail/mac-size-backgrounds.png) show the lenses on the original, checkerboard, solid colors, a pattern, a dropped file and video.

## Video and parent API

Each ten-second run supplied the same playing 1920 × 1080 VP9 video element 240 times. The browser can coalesce draws for the same frame and issue extra draws when the UI changes. The callback count can differ from the number of API calls at either end of a measurement interval. Dropped frames come from browser playback quality. Completion is measured with a GPU fence polled every 4 ms from the test harness.

| View | Workload | Calls | Video callbacks | Draws | Dropped | GPU completion p95 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| native | [Open menu and post](native/performance.json) | 240 | 240 | 240 | 0 | 14.6 ms |
| native | [Typing, menus, likes and posting](native/interaction-performance.json) | 240 | 240 | 248 | 0 | 17.4 ms |
| native | [Parent-owned video](host/report.json) | 240 | 240 | 240 | 0 | — |
| mac-size | [Open menu and post](mac-size/performance.json) | 240 | 240 | 240 | 0 | 22.1 ms |
| mac-size | [Typing, menus, likes and posting](mac-size/interaction-performance.json) | 240 | 238 | 247 | 1 | 18.4 ms |
| mac-size | [Parent-owned video](host-mac-size/report.json) | 240 | 240 | 240 | 0 | — |
| repeat/native | [Repeat interactions](repeat/native/interaction-performance.json) | 240 | 239 | 250 | 1 | 18.1 ms |
| repeat/mac-size | [Repeat interactions](repeat/mac-size/interaction-performance.json) | 240 | 238 | 247 | 2 | 21.5 ms |
| mac-size | [Paired test saved-first](playback/saved-first.json) | 240 | 239 | 250 | 1 | 25.6 ms |
| mac-size | [Paired test saved-next](playback/saved-next.json) | 240 | 240 | 246 | 0 | 22.3 ms |
| mac-size | [Paired test current-first](playback/current-first.json) | 240 | 239 | 248 | 0 | 21.8 ms |
| mac-size | [Paired test current-next](playback/current-next.json) | 240 | 240 | 250 | 0 | 22.5 ms |

In the separate interaction runs Chromium reported zero to two playback drops per 240 calls. These occurred around the first post, roughly 0.8 seconds after measurement started. In a paired trial on the same Ubuntu machine the saved page dropped one frame in the initial run and the current page dropped zero. Both completed the subsequent run in the same tab without drops. The trials do not isolate a single underlying cause. For the additional checks run `tools/with-gpu python3 tools/active-video.py fix4/NAME/repeat` and `tools/with-gpu python3 tools/playback4.py fix4/NAME`, substituting the capture directory for NAME. The paired test serves the saved copy on a temporary local port.


The draw count can exceed the number of API calls during interaction. The page redraws after changes to the controls and can coalesce identical video frames. Browser callback counts depend on the start and end of the sampling interval.

Run `tools/check-fix4` from the project root for a new report. Serve only the contents of `public`.
