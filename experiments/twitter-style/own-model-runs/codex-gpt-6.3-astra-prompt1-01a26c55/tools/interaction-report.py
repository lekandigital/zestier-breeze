"""Build the human-readable results with counts from the browser and offline comparison."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=root/'artifacts'/sys.argv[1]
def read(name):return json.loads((out/name).read_text())
v=read('verification.json')
m=v['metrics']
base=read('../ui1/metrics.json')
current=read('metrics.json')
metrics=read('proof/regions.json')
e=np.asarray(Image.open(out/'abs.png').convert('RGB'))
y,x,ch=np.unravel_index(e.argmax(),e.shape)
a=np.asarray(Image.open(out/'browser.png').convert('RGB'))
for label in ['native/browser.png','native/interactions/clean-reload.png','edge-cases/browser.png','secondary/browser.png','pointer/browser.png']:
    with Image.open(out/label)as im:assert np.array_equal(a,np.asarray(im.convert('RGB'))),label
for path,sha in v['publicFileHashes'].items():
    assert hashlib.sha256((root/'public'/path).read_bytes()).hexdigest()==sha
for size in ['native','small','portrait','mac-size']:
    log=read(size+'/interactions/log.json')
    assert not log['errors']
    for url in log['requests']: assert 'reference' not in url
    with Image.open(out/size/'browser.png') as im,Image.open(out/size/'interactions'/'clean-reload.png') as after:
        assert np.array_equal(np.asarray(im),np.asarray(after)),size
intro=f"""# Aero verification

The browser render differs from the reference. The clean reload changed **{v['cleanReloadDifferentPixels']:,} pixels** relative to the first capture. The two comparisons and the untouched controls, media, scheduling and submenu test captures also agree at native size.

[Full comparison](side.png) · [Browser capture](browser.png) · [Aligned overlay](overlay.png) · [Alternating frames](blink.png) · [Absolute difference](abs.png) · [Difference ×6](amp.png) · [Repeat capture](reload/side.png)

## Reproduction

The capture uses headless Playwright Chromium on Ubuntu with ANGLE Vulkan on a GeForce RTX 3090 Ti. The artboard is 1535 × 1024 CSS and output pixels, with scale 1, sRGB and zoom 100%. The [request log](capture.json) and [verification record](verification.json) cover both untouched loads. They include {len(v['requests'])} local requests per load, zero external requests and zero reference assets. The clean wallpaper matches the permitted file byte for byte. Only the offline comparison and calibration scripts read the visual references.

The earlier capture in [ui1](../ui1/side.png) preserves the starting artwork, before the visual refinements. Channel errors are measured from 0 to 255. SSIM is computed on RGB. Each row compares the indicated capture with the same design reference.

| Capture | MAE | RMSE | RGB SSIM | Peak channel error |
| --- | ---: | ---: | ---: | ---: |"""
rows=[intro]
def line(key,label):
    a=read('../'+key+'/metrics.json')['full']
    rows.append(f"| [{label}](../{key}/side.png) | {a['mae']:.4f} | {a['rmse']:.4f} | {a['ssim']:.6f} | {a['max']:.0f} |")
for key,label in [('ui1','Initial artwork'),('frost1','Frost and reeds'),('combined','Layered clouds and field'),('polished','Icons and lenses'),('caustics','Lower reflections'),('refined','First outline edit'),('detail','Revised outlines'),('dew','Dew and cirrus'),('shimmer','Leaf profile and small spheres'),(out.name,'Current build')]:
    line(key,label)
rows.append(f"""
The final comparison has **{m['differingPixels']:,} differing pixels out of {v['totalPixels']:,}**. {v['exactRGBPixels']:,} pixels agree in all three channels. MAE fell by {100*(1-m['mae']/base['full']['mae']):.1f}% and RMSE by {100*(1-m['rmse']/base['full']['rmse']):.1f}%. The 95th and 99th percentile absolute channel errors are {m['p95']:.0f} and {m['p99']:.0f}. When using the largest channel difference at each pixel, these percentiles are {m['p95PixelMax']:.0f} and {m['p99PixelMax']:.0f}. The largest single error is {e.max()} in the {'RGB'[ch]} channel at ({x}, {y}). It falls on the small X symbol in the navigation column.

## Remaining visible differences

The enlarged sheets show the reference, initial version, current render and absolute error amplified four times. Coordinates start at the top-left and refer to native pixels. The fourth column exaggerates the differences to make them easier to locate. The numbers are mean absolute RGB error within each crop.

| Area and evidence | Origin | Initial | Current | Where to look |
| --- | --- | ---: | ---: | --- |""")
for name,key,point,observation in [
    ('Leaf above account','tiny','70, 861','The white tip is slightly narrower and the thin ridge breaks into brighter points.'),
    ('Bottom field','bank','660, 989','The highlights line up more closely, but the crossing grass blades and background texture are smoother.'),
    ('Far-right leaf','bank','1390, 978','The glint follows the curved rib. Its top edge and far tip have different falloff.'),
    ('West cumulus','sky','174, 447','The cloud has a softer scalloped edge. Its central plume differs in the smaller gaps through to the sky.'),
    ('East cloud','sky','1448, 460','The thin wisps by the vertical edge remain slightly smoother.'),
    ('Navigation bevel','bevel','308, 19','The short reflection splits differently where the round corner becomes vertical.'),
    ('Inset bevel','bevel','1211, 246','The fine white inner line has different subpixel coverage around the bend.'),
    ('Bright flare','sparkle','1401, 0','The beam widths and light scatter around the upper-right corner vary.'),
    ('Green bubble','tiny','132, 840','The small reflected blade through the sphere and the shape of the light along its lower rim differ.'),
    ('Right bubble','tiny','1500, 855','The lower glint is softer and the transmitted green is more uniform.'),
    ('Search','pill','1334, 33','The secondary band at the right end has slightly different brightness.'),
    ('Compass','strokes','64, 349','The inner arrow and circular outline have small antialiasing differences.'),
    ('Feather','strokes','135, 749','The inside notch and lower stem retain small subpixel differences.'),
    ('X symbol','tiny','79, 576','The diagonal stroke intersection and inner cutout differ by a fraction of a pixel.')]:
    q=metrics[point]
    rows.append(f"| [{name}](proof/{key}.png) | {point} | {q['before']:.3f} | {q['after']:.3f} | {observation} |")
rows.append("""
The comparison sheets document residual error. They cannot establish that no other hand-drawn reconstruction could improve it. The mockup flattens illumination, cloud shapes, grain, defocus and antialiasing into a single view. Those layers have to be inferred. The permitted wallpaper has different blade and cloud shapes. The small-scale surface noise in the shaders is generated independently. Replacing individual pixels with values from the mockup would bypass the live optics and the source restrictions.

The [focus study](proof/focus.png) compares the current capture with two offline trials. One matches the target's local fine contrast. The other minimizes the squared RGB error by adjusting that same frequency band. Matching contrast increased RMSE in all seven crops. The least-squares version softened the clouds and grass, moving them further from the target's fine contrast. See the [measurements](proof/focus.json). These trials explain why changing the final blur cannot restore the missing contours. Neither trial was used as a page asset.

Changing individual curved blades, lobe widths and optical depths reduced more error than increasing sharpness across the whole image. The first outline edit raised peak error to 119 on the compass. The revised path brought it down. The first lower-right reflection trial increased error in the leaf crop and was replaced by a narrower lit face with a fitted shaded underside. These experiments are retained in the comparison folders linked above. See also [the enlarged pill registration](../../search/fix3-"""+out.name+"""/detail-target-browser.png), [all-region metrics](metrics.json) and [crop measurements](proof/regions.json).

## Interactions

The [control checklist](../../../CONTROLS.md) maps each control to the action and check. Captures use real HTML controls, mouse clicks, browser file chooser events, keyboard input and drag events carrying local files. The initial page has no visible text. The tests cover the empty and populated states. Each viewport returned to the same untouched pixels after reload.

| CSS viewport | Device scale | UI states | Background samples | Interactions |
| --- | ---: | ---: | --- | --- |""")
for name in ['native','mac-size','portrait','small']:
    d=read(name+'/log.json')['status']
    states=read(name+'/interactions/interactions.json')
    rows.append(f"| {d['width']//d['dpr']} × {d['height']//d['dpr']} | {d['dpr']} | {len(states)} | [Media]({name}/contact.jpg) | [Gallery]({name}/interactions/contact-0.jpg) |")
rows.append(f"""
The [pointer checks](pointer/states.png) cover {len(read('pointer/centres.json'))} labeled hit centers. The [composer](composer/overview.png) has {len(read('composer/report.json')['shots'])} captured states. The [secondary gallery](secondary/contact.jpg) contains {len(read('secondary/cases.json'))} nested menu and filter checks. The [scheduling tests](edge-cases/cases.json) verify that a delivery during a note, search or reply preserves the editor. The [native header](proof/native-backgrounds.png) and [2× header](proof/mac-size-backgrounds.png) show the lenses on the original, checkerboard, solid colors, a pattern, a dropped file and video.

## Video and parent API

Each ten-second run supplied the same playing 1920 × 1080 VP9 video element 240 times. The browser can coalesce draws for the same frame and issue extra draws when the UI changes. The callback count can differ from the number of API calls at either end of a measurement interval. Dropped frames come from browser playback quality. Completion is measured with a GPU fence polled every 4 ms from the test harness.

| View | Workload | Calls | Video callbacks | Draws | Dropped | GPU completion p95 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |""")
for size in ['native','mac-size']:
    for label,path in [('Open menu and post','performance'),('Typing, menus, likes and posting','interaction-performance')]:
        file=size+'/'+path+'.json'
        d=read(file)
        assert d['n']==240 and not d['glError']
        rows.append(f"| {size} | [{label}]({file}) | {d['n']} | {d['videoCallbacks']} | {d['draws']} | {d['dropped']} | {d['completeMs']['p95']:.1f} ms |")
    file=('host' if size=='native' else 'host-mac-size')+'/report.json'
    d=read(file)
    rows.append(f"| {size} | [Parent-owned video]({file}) | {d['calls']} | {d['callbacks']} | {d['draws']} | {d['drops']} | — |")
rows.append("""
Repeated timing runs can vary. During earlier trials one video frame was occasionally reported dropped while editing, even with the same source and call cadence. The rows above use the most recent completed runs. The Mac-sized runs use Ubuntu with the same viewport dimensions and output density. Apple hardware and ANGLE Metal were not tested in this session. Tiny on-page controls and text scale down with the desktop artboard on narrow windows. Menus retain a separate viewport-relative size.

Run `tools/check-interactive` from the project directory to capture a new set. The application requires only the files in `public`. Keep all comparison and fitting files outside that directory.
""")
(out/'REPORT.md').write_text('\n'.join(rows))
print(out/'REPORT.md')

