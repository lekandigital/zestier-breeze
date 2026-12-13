The search bar at the top right is broken on my Mac: it's dark red and black instead of blue glass. Please fix that. The first attached image is the whole page in Chrome on the Mac, and the second is a close-up of the bar. Your last change (removing the grass) is fine and should stay.

You won't see this on the box. There the bar is blue on both the NVIDIA card and SwiftShader. These are the results from the Mac (Apple M5, macOS, regular Chrome and Chrome Canary 161, both using ANGLE's Metal backend):

- It happens at device scale 1 and 2, over the wallpaper and over the checkerboard. No extensions or settings are involved, and there's no shader error in the page.
- The red channel is right and green and blue are zero. At a pixel in the middle of the bar, SwiftShader gives (7, 104, 197) and Metal gives (8, 0, 0).
- `?renderer=css` is fine on the Mac.
- It comes from `capsule()` in `src/glass.glsl`. I cut the function short with an early `return c;` at different lines and reloaded on the Mac each time. Up to and including line 67 of the function, the bar is blue. From line 68 on (`c+=vec3(.092,.053,.024)*glow(uv,vec2(.956,.933),vec2(.013,.054));`), it's red.
- That line isn't wrong by itself. The full function without it is still red, and so is the full function without line 20. Without lines 20, 30, 68, 69, 70 and 71 together, the bar is blue again.
- Clamping `c` halfway through doesn't help. Returning straight after `capsule()` in `main()` doesn't help either.

So it looks like Metal's compiler gets the function wrong once it has too many chained steps.

Restructure the search bar's shading so it compiles correctly on Metal, with a wide margin. Trimming a few lines would only move it just under the limit. Check the other long functions (`header`, `railLight`, `milk`, and the `SURFACE_COPY` and `SURFACE_SHELL` parts of `main`) and restructure any that are nearly as long, since they share the same shader. How you do it is up to you.

Keep everything else exactly as it is. On the box, the new page should match the current one at every pixel, or within 1/255 where rounding makes that impossible: wallpaper, checkerboard, plain and rainbow backgrounds, the `?view=pill` view and device scale 2. Keep the CSS fallback untouched. Keep uploading the wallpaper texture the way you do now, because another page swaps it for video frames while yours is running.

Update the page in the same folder and rebuild index.html as a single self-contained file. The version before this fix is in ~/aero-glass-runs-2026-12-12-prompt2/before-fix2. Save your comparison under checks/fix2. Don't claim it's fixed on the Mac, since you can't test there. The new build will be tested on the Mac, and you'll get the results here if anything is still wrong.
