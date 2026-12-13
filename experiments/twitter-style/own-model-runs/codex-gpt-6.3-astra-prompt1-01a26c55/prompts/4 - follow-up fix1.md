The page you built in this chat, ~/aero-glass-box-gpt-6-20261212-1720/public/, matches the mockup very well. Please make three changes. The first one matters most. The attached screenshot shows the page in Chrome on my Mac, in an 1800 × 1001 window at device scale 2.

1. I need to be able to change the background.
I want to put other images and moving videos behind the glass and see how it looks over each one.
- Add a function, `window.setAeroBackground(source)`, that takes an image, canvas or video element, uses it as the background for all the glass and redraws. Another page will call it with video frames, so it has to be fast enough to call 24 times a second with the same video. `setAeroBackground(null)` goes back to the original wallpaper.
- Let me do it by hand too. Dropping an image or video file onto the page uses it as the background, and clicking the settings gear opens a file picker for the same thing. Videos play on a loop without sound. The B key switches to the checkerboard in ~/aero-twitter-glass-lab/public/checkerboard.png and back, and Escape goes back to the original wallpaper.
- The glass has to bend, blur and tint whatever is behind it now. The painted grass, clouds and sky, and any shading tuned to the original scenery, should show only over the original wallpaper. Over anything else, the only scenery should be what's in the new background. Keep the glass itself, its rims, highlights, sparkles and bubbles.

2. There's a black patch on the right edge on my Mac.
It covers about x 1475 to 1534 and y 690 to 1023, and you won't see it on the box. It happens on an Apple M5 in regular Chrome and Chrome Canary, both using ANGLE's Metal backend. There's no shader error. I tested it on the Mac: it comes from the `if(x>1466.)` block in `foreground()` in `meadow.glsl`, in the `wall` pass. If `grass` stops being changed after line 150, the area draws correctly. If it stops after line 165 or later, it's black. No single line looks wrong, so Metal's compiler seems to break when one function chains too many steps. Another page had the same problem, and moving the repeated color steps into loops over data fixed it. Restructure this block with a wide margin, and do the same for any other shader function that's nearly as long.

3. It doesn't fit the window.
The page is fixed at 1535 × 1024 and drawn at device scale 1. In my window the bottom is cut off and there's a plain blue strip on the right. Scale the interface to fit any window, keep it centered, extend the wallpaper to fill the rest with no hard edge, and render sharply at device scale 2.

Keep the look exactly as it is. At 1535 × 1024 and device scale 1, with the original wallpaper the page should match the current one at every pixel, or within 1/255 where rounding makes that impossible.

The rest of the interface can stay a picture. The other icons and buttons don't need to do anything.

Work in the same folder. A copy of the page before these changes is in ~/aero-glass-runs-2026-12-12/before-fix1. Test several window sizes and device scale 2. Test the checkerboard, a plain white, a plain black and a very colorful background, a dropped image, a dropped video and 24 calls a second with a playing video. Look at the screenshots yourself before you finish. Don't claim the black patch is fixed on the Mac, since you can't test there. The new build will be tested on the Mac, and you'll get the results here if anything is still wrong.
