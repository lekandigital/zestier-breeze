I tested the new build on my Mac. The black patch is gone, the page fits my window, picking files and the B and Escape keys work, and video plays at 24 fps. One thing is still wrong.

The search bar at the top right stays solid blue over every background. The attached screenshot shows it over a rainbow and over New York at night. It should be clear glass, like the rest of the page: you should see what's behind it, bent at the edges and lightly blurred, with its colors coming through. In the mockup the bar is blue only because there's blue sky behind it.

It comes from the `#ifdef LIVE` branch of `searchGlass()` in `search.glsl`, where the body starts from a fixed blue, `vec3(2.,65.,139.)+t*vec3(58.,83.,106.)`. The light and edge terms added after it are also tuned for a blue body, so check that they still look right over red, yellow, white and black. Over a background like the original sky, the bar should look the way it does in the mockup. Keep the rim, the highlights and the magnifier, and make sure the white magnifier stays readable on white.

The settings gear next to it should follow the same rule, if it has a fixed blue body too. The elements that are meant to be blue stay blue: the selected sidebar item, the compose button, the post button and the notification dot.

Change only how these look over other backgrounds. With the original wallpaper, the page should stay exactly as it is now at every pixel. Keep the shader functions short, as you did in the last round, so they still draw correctly on Metal. A copy of the current version is in ~/aero-glass-runs-2026-12-12/before-fix2. Check the bar up close over the checkerboard, white, black, red, yellow and a playing video before you finish.
