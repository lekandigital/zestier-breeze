# Search glass shader comparison

**Mac verification is pending.** All results here come from Chromium 149.0.7827.55 on the Ubuntu box. The [search bar close-ups](pill-comparison.png) compare the saved page and the rebuilt page at 1800 × 999 and device scale 2.

## Direct comparisons

Each row covers 71,864,600 pixels across 18 before-and-after pairs. The maximum is the largest absolute difference in any 8-bit RGB channel.

| Renderer | Pairs | Changed pixels | Maximum | Pixels above 1 |
| --- | ---: | ---: | ---: | ---: |
| [NVIDIA RTX 3090 Ti](nvidia/metrics.csv) | 18 | 128 | 1 | 0 |
| [SwiftShader](swiftshader/metrics.csv) | 18 | 0 | 0 | 0 |
| [Forced CSS](css/metrics.csv) | 18 | 0 | 0 | 0 |

The full layout and `?view=pill` were captured at 1535 × 1024 at device scales 1 and 2. Each uses the wallpaper, checkerboard, a solid off-white frame and a synthetic rainbow frame. The last two replaced the image on the running page without changing the wallpaper setting. Two additional captures use the wallpaper at 1800 × 999, one at each scale.

The search field matched exactly on the original wallpaper and checkerboard in every pair. The renderer folders contain the full-resolution PNGs, differences amplified 255×, pixel counts, center RGB values and build hashes. The WebGL folders also contain the isolated view's raw canvas captures.

## Additional view-switch check

An extra SwiftShader run switched into the pill with keyboard shortcuts. At scale 2 on the plain frame, one pixel outside the search field differed by two red levels. The same difference occurred on the saved page alone when comparing the keyboard switch with a direct load. The search field itself matched exactly. Three direct loads at scale 2, in the order old, new, old, produced identical screenshots and raw canvas images for each background. See the [extra measurements](swiftshader/switched/dpr2.csv) and [repeat checks](swiftshader/switched/same-page.txt).

## Reproduction

Run from the demo directory with the saved `before-fix2` folder in place.

```sh
export PATH=~/.nvm/versions/node/v22.23.1/bin:~/.local/bin:$PATH
export TMPDIR="$PWD/tmp" PYTHONDONTWRITEBYTECODE=1
node build.mjs
./gpu-run python3 checks/fix2/compare.py nvidia css
python3 checks/fix2/compare.py swiftshader
```

[Lighting and source checks](source-checks.txt) · [Active search uniforms](pill-startup.txt) · [Interaction and offline tests](interaction/results.txt)
