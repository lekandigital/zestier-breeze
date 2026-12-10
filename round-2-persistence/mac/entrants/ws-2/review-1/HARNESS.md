# Harness report for your first attempt

Rendered with Chromium 159.0.8154.6 (GPU: ANGLE (Apple, ANGLE Metal Renderer: Apple M5, Unspecified Version)), DPR 1, served from this folder.

## Scenarios
- **Default (1535x1024, wallpaper)**: benchReady seen; WebGL contexts: canvas:webgl2:ok, canvas:webgl2:ok; search pill box: x 1046, y 42, 348x41; page size 1535x1024.
- **?bg=checker**: benchReady seen; WebGL contexts: canvas:webgl2:ok, canvas:webgl2:ok; search pill box: x 1046, y 42, 348x41; page size 1535x1024.
- **?glass=css**: benchReady seen; WebGL contexts: none; search pill box: x 1046, y 42, 348x41; page size 1535x1024.
- **WebGL turned off in Chromium**: benchReady seen; WebGL contexts: canvas:webgl2:null, canvas:webgl:null, canvas:experimental-webgl:null; search pill box: x 1046, y 42, 348x41; page size 1535x1024.
- **Fresh load at 1280x800**: benchReady seen; WebGL contexts: canvas:webgl2:ok, canvas:webgl2:ok; search pill box: x 858, y 33, 272x32; page size 1280x800.

## Keyboard
- Tab presses from page start to the search field: 14.
- Focus order: button#nav-home-pill[Home] → button[Explore] → button[Notifications] → button[Messages] → button[Grok] → button[Bookmarks] → button[Lists] → button[Communities] → button[Premium] → button[Profile] → button[More] → button#compose-pill-btn[New Post] → button[Account options] → input#search-input[Search]
- Typed "aero glass": field value afterwards = "aero glass".
- After Enter: URL unchanged, focus on input#search-input[Search].

## Live resize (1535x1024 → 1180x820 → 1920x1080 → back)
- resize-1180x820: pill box x 804, y 49, 268x32, page size 1180x820
- resize-1920x1080: pill box x 1254, y 44, 367x43, page size 1920x1080
- resize-back: pill box x 1046, y 42, 348x41, page size 1535x1024
- After returning to 1535x1024, 0.00% of pixels differ from the first load by more than 8/255.

## Files
- `compare-pill.png`: the reference pill above your pill crops.
- `compare-full.png`: the reference and your page, each at 50%.
- `full.png`, `checker.png`, `nowebgl.png`, `param-css.png`: full 1535x1024 frames.
- `keyboard-typed.png`: after tabbing to the search field and typing.
- `resize-1180x820.png`, `resize-1920x1080.png`: after a live resize.
