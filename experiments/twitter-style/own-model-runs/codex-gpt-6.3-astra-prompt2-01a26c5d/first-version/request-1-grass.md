Please make one fix to the Aero page you built in this chat, ~/aero-glass-box-gpt-6-20261212-1728/index.html.

The glass bar at the bottom right has grass at the bottom of it, and it shouldn't. It's the bar that turns red in the first attached screenshot, where your page has a rainbow behind it. The same green blades show along the rest of the bottom edge, around the account bar at the bottom left, through the main panel and up the right edge. The second screenshot has a plain, nearly white background, and the blades are still there. Neither background contains any grass, so the page is drawing it. The blades look like the ones in src/reflections.js. The third image is a close-up of the bar from both screenshots.

Remove the grass so the page never draws any itself. The only grass anyone should ever see is what's in the wallpaper behind the glass. This has to hold for every background, in both the WebGL version and the CSS fallback. The screenshots were made by another page that swaps the wallpaper image for video frames while your page is running, so don't rely on the page knowing which background is showing.

Keep everything else exactly as it is: the glass, colors, layout, icons, highlights, light streaks, sparkles, bubbles, controls and shortcuts. Don't retune or redesign anything.

Update the page in the same folder and rebuild index.html as a single self-contained file. A copy of the version before this fix is in ~/aero-glass-runs-2026-12-12-prompt2/before-fix1. Compare before and after on the original wallpaper, the checkerboard and a plain background, in both the WebGL and CSS versions. Confirm that the blades are gone and that nothing else changed. Add before and after screenshots to the checks folder, and update the README if it mentions the blades.
