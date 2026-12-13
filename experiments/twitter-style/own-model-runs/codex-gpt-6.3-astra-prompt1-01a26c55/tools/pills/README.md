# Blue glass controls

Both material emitters run on the CPU. From the project root, run the following commands to recreate the checked-in shaders using the selected optical parameters.

```sh
python3 -B tools/pills/emit.py
python3 -B tools/search/emit.py
```

The button renderer uses its selected parameters in `tools/pills/fitted/`. The capsule renderer uses `artifacts/search/fit.json`. These files contain geometric and optical coefficients for glass, light sources, shadow, stroke and reflectance. Each emitter creates editable GLSL. The page only reads the GLSL. It does not need Python, source images used for analysis, or access to the artifacts folder.

## Inspection

Pass a Chromium capture and a comparison label. The commands save component measurements and enlarged comparisons under `artifacts/pills/` and `artifacts/search/`.

```sh
python3 -B tools/pills/check.py artifacts/final/browser.png final
python3 -B tools/search/check.py artifacts/final/browser.png final
```

In each zoom view the three strips are the target, the page and the amplified absolute RGB difference. The search detail comparison places the JPEG above the registered full mockup and browser capture. The unscaled full mockup governs scoring. All measurements use zero-based native image indices.

## Optical calibration

The offline Python scripts use NumPy, PyTorch on CPU, Pillow, SciPy and scikit-image. The fitting commands below start from physical geometry and light parameters and calculate new candidate values. They do not update the page. Inspect each candidate image before selecting new coefficients and regenerating a shader.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B tools/pills/fit.py home tools/pills/home.json
python3 -B tools/pills/fit.py post tools/pills/post.json
python3 -B tools/search/fit.py artifacts/two/panels/browser.png candidate
```

The two button fits use the pre-control capture at `artifacts/two/panels/browser.png`. They exclude the white icon regions because those glyphs are separate SVG elements. The search magnifier is constructed in the shader and included in calibration. The resulting visual matches are approximate. Both materials include small hand-tuned adjustments to spatial falloff for the surrounding glass.
