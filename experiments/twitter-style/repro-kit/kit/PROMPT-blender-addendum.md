## Arm B: Blender-baked lighting sprites

This run may also use Blender. This section overrides rule 4 above, and only for the files described here: you may ship `assets/` and `blender/`.

**What Blender is for here:** baking **lighting sprites** that your page loads at runtime and composites live over your own three.js glass. That means:
- droplet highlights and caustics;
- flare streaks and glows;
- glints, sparkles and bokeh;
- generic geometry maps, such as a sphere's normal map for droplet refraction.

Draw them additively (or with screen blending), tinted, scaled and placed by your shaders at the positions in `layout.json`.

**What it is not for:** anything that pictures the UI or the photo. That includes:
- panes, pills, buttons or icons;
- frosted or blurred versions of the plate;
- textures traced or sampled from the reference or the crops.

The copy checks still apply: fine-detail correlation with the reference, liveness over the swapped plate, and the twin plate. A person also looks at every file in `assets/`. A run that ships a picture of the UI is NOT VALID.

**Limits:** each image at most 1024 × 1024, and at most 8 MB for all of `assets/` (bigger is flagged for a person to check). The whole upload, including `blender/`, is capped at 40 MB, so keep `.blend` files out of it or small.

**A tested recipe:** `blender/droplet_flare_bake.py`. On Blender 5.1.0 it bakes four sprites in about 2 seconds: `bubble-highlight.png`, `bubble-caustic.png`, `flare-streak.png` and `sparkle.png`. Change it freely: light positions, IOR, roughness, glare settings, sizes and new sprites. That is the point of this arm. Run it headless from this folder:

```
mkdir -p scratch/tmp && TMPDIR="$PWD/scratch/tmp" /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -noaudio \
  --python blender/droplet_flare_bake.py -- --out assets --size 256 --samples 48
```

Its header explains the Blender 5.x API changes it handles: the compositor is a node group with a Group Output, and the Glare options are input sockets.

**In the page:** load the sprites with `new THREE.TextureLoader().loadAsync('./assets/<name>.png')`. The scorer serves your `assets/` folder at that path. Wait for them before you set `data-ready`. Keep the `.py` that made them in `blender/`; it is sent with every check so a person can see how each sprite was made.

**If Blender will not start** (for example inside your sandbox), say so in `NOTES.md` and draw these effects in shaders instead, as in arm A.
