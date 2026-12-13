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
base=read('../base/metrics.json')
current=read('metrics.json')
metrics=read('detail/regions.json')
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
assert np.array_equal(a,np.asarray(Image.open(out/'focus/browser.png').convert('RGB')))
glass=read('focus/contrast.json')
assert len(glass)==7 and all(max(v)==0 for v in glass.values())
compare=read('comparison.json')['regions']
base=base['full']
live=read('live-parity.json')
tests=[r['outsideInk'] for group in live.values() for r in group.values()]
assert tests and not any(tests)
assert not any(q[0]<q[1] or q[2]<q[3] for q in compare.values())

rows=[f"""# Aero glass verification

[Full resolution comparison](side.png) · [Browser capture](browser.png) · [4× overview](proof/summary.png) · [6× details](proof/remaining.png) · [Difference ×8](difference-8x.png) · [Overlay](overlay.png) · [Alternating frames](blink.png)

The current page differs from the target in **{m['differingPixels']:,} of {v['totalPixels']:,} pixels**. The largest error is {int(m['max'])} in the {'RGB'[ch]} channel at ({x}, {y}). A clean reload changed **{v['cleanReloadDifferentPixels']:,} pixels**. Open the reference on the left of the full comparison. The enlarged sheets show the reference, the saved build, the updated build, and the difference from the target amplified eight times.

The capture used Playwright Chromium on Ubuntu, ANGLE Vulkan and the RTX 3090 Ti at 1535 × 1024, DPR 1, zoom 100%, with sRGB output. The larger screen checks ran at 1800 × 1001 CSS pixels with DPR 2. These tests do not cover Apple Metal.

## Clear search glass

The search field now draws its contrast in the white letters' shadows. [Old and new focus](proof/search-focus.png) and [all eight backgrounds](focus/contact.png) show the result. The latter compares idle, focused and typed states. The unobscured interior at x 1205–1362, y 50–74 showed **zero channel change** on focus, typing or blur over the original, checker, white, black, yellow, red and multicolour backgrounds. [Raw measurements](focus/contrast.json) exclude the moving video. The search-only version matched the [saved capture](../base/browser.png) byte for byte at rest.

## Visual comparison

All channel errors use 8-bit RGB. The comparison is against the same supplied reference throughout. No regression in mean or RMS error was found in the {len(compare)} named regions. The regional and full measurements also cover the [second load](reload/metrics.json).

| Capture | Mean absolute error | RMS error | RGB SSIM | 99th percentile | Peak |
| --- | ---: | ---: | ---: | ---: | ---: |"""]
for key,label in [('base','Saved before fix4'),('search','Search focus'),('bend','Wallpaper registration'),('loft','Compass cloud'),('sun','Blade illumination'),('ink','Symbols'),('dew','Meadow bubbles'),('polish','Optical rims'),('vapor','Sky and bubbles'),('hillside','Grass highlights'),('fringe','Corner glints and feed controls'),('air','Exposed sky'),('pin','Grain, buttons and stars'),('cast','Side lighting'),(out.name,'Verified result')]:
    q=read('../'+key+'/metrics.json')['full']
    rows.append(f"| [{label}](../{key}/side.png) | {q['mae']:.4f} | {q['rmse']:.4f} | {q['ssim']:.6f} | {q['p99']:.0f} | {q['max']:.0f} |")
rows.extend(['','### Selected regions','',f'See [comparison data](comparison.json) for the rest, and [regional statistics](metrics.json) for luminance, sharpness, edge offsets, and percentiles.','','| Region | Saved mean | Final mean | Saved RMS | Final RMS |','| --- | ---: | ---: | ---: | ---: |'])
for key,link in [('gap','grass-detail'),('account face','account'),('west edge','upper'),('east edge','upper'),('west floor','grass'),('lower strip','strip'),('side glass','lower'),('channel','grass'),('compass cloud','cloud'),('nav corner','rims'),('nav foot','rims'),('lower feed left','rims'),('lower feed right','rims'),('outer arc','rims'),('tools','icons'),('globe','icons'),('gear glyph','icons'),('X','icons'),('feather','icons'),('west dew','tiny'),('glass bubble','tiny'),('east bubble','tiny')]:
    r=compare[key]
    rows.append(f'| [{key}](proof/{link}.png) | '+' | '.join(f'{q:.3f}' for q in r[:4])+' |')
rows.append("""
## Remaining differences under magnification

[Sixfold enlargement](proof/remaining.png) uses nearest-neighbor sampling to preserve every source value. The [grass detail](proof/grass-detail.png) shows the grain at the west bank, the crossing tip above the account and the near field. The first [registration trial](../grass/West-warp.png) shows, from the left, the target, saved build, a warp of the clean photograph, and a warp of the project's retouch. The clean photograph has additional stems. A smooth warp can relocate them but cannot change their number. The page therefore bends the independently graded landscape, then models individual blade surfaces and reflections.

The different stems and different grain leave faint texture differences in the lawn. The soft edge of the cloud beside the compass still scatters light differently at small scales. The narrow reflections at the ends of the bevels have slightly different widths. Some curved and slanted icon edges have different subpixel coverage. See the [navigation](detail/glyphs/navigation.png), [toolbar](detail/glyphs/toolbar.png), [details](detail/glyphs/details.png), [feed](detail/actions/row1.png), and [search](detail/pill.png) enlargements.

I tested whether the remaining error could be removed by adjusting focus or alignment. The [contrast study](proof/focus.png) compares the current result with matching the target's fine contrast and fitting it for lowest RMS error. In a second [registration study](proof/camera.json), each crop was allowed its own horizontal shift, vertical shift and high-frequency gain. These trials used offline captures only. They show what those adjustments can and cannot resolve. They cannot prove a global optimum across all possible renderers.

| Crop | Actual RMS | Lowest trial RMS |
| --- | ---: | ---: |""")
for k,q in read('proof/camera.json').items():
 rows.append(f"| {k} | {q['currentRMS']:.3f} | {q['bestTrialRMS']:.3f} |")
rows.append(f"""
## Browser checks

The [custom background comparison](live-parity.json) covers {len(tests)} paired captures across four sizes. All differences from the saved build are confined to the revised icon shapes and their two-pixel filtering margin. The test uses the edited symbols' alpha and color bounds. The scenery changed only on the supplied wallpaper.

[Download the page files](aero-glass.zip) to run the page on a separate computer. Serve the extracted directory over HTTP.

The clean wallpaper is byte-identical to the permitted PNG. The [audited requests and asset hashes](verification.json) show {len(v['requests'])} local requests per untouched capture, no external requests and no reference assets. The calibration studies, captures and comparison tools reside outside the served directory.

The [control checklist](../../../CONTROLS.md) maps each control to the action and check. Captures use real HTML controls, mouse clicks, browser file chooser events, keyboard input and drag events carrying local files. The initial page has no visible text. The tests cover the empty and populated states. Each viewport returned to the same untouched pixels after reload.

| CSS viewport | Device scale | UI states | Background samples | Interactions |
| --- | ---: | ---: | --- | --- |""")
for name in ['native','mac-size','portrait','small']:
    d=read(name+'/log.json')['status']
    states=read(name+'/interactions/interactions.json')
    rows.append(f"| {d['width']//d['dpr']} × {d['height']//d['dpr']} | {d['dpr']} | {len(states)} | [Media]({name}/contact.jpg) | [Gallery]({name}/interactions/contact-0.jpg) |")
early=out/'inspection/portrait-first'
if early.exists():
    f,g=[np.asarray(Image.open(early/n).convert('RGB'),dtype=np.int16) for n in ('browser.png','clean-reload.png')]
    delta=np.abs(f-g)
    rows.append(f"""
An earlier portrait check caught {int((delta.max(2)>0).sum())} icon-edge pixels that varied by up to {int(delta.max())} level per channel between its [initial image](inspection/portrait-first/browser.png) and [reload](inspection/portrait-first/clean-reload.png). This happened at 800 × 1200 with DPR 2 and a fractional scale. The repeated run matched exactly. The native comparison was stable.
""")
rows.append(f"""
The [pointer checks](pointer/states.png) cover {len(read('pointer/centres.json'))} labeled hit centers. The [composer](composer/overview.png) has {len(read('composer/report.json')['shots'])} captured states. The [secondary gallery](secondary/contact.jpg) contains {len(read('secondary/cases.json'))} nested menu and filter checks. The [scheduling tests](edge-cases/cases.json) verify that a delivery during a note, search or reply preserves the editor. The [native header](detail/native-backgrounds.png) and [2× header](detail/mac-size-backgrounds.png) show the lenses on the original, checkerboard, solid colors, a pattern, a dropped file and video.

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
for tag in ['repeat/native','repeat/mac-size']:
    file=tag+'/interaction-performance.json'
    if (out/file).exists():
        d=read(file)
        rows.append(f"| {tag} | [Repeat interactions]({file}) | {d['n']} | {d['videoCallbacks']} | {d['draws']} | {d['dropped']} | {d['completeMs']['p95']:.1f} ms |")
if (out/'playback/current-next.json').exists():
    for tag in ['saved-first','saved-next','current-first','current-next']:
        file='playback/'+tag+'.json'
        d=read(file)
        rows.append(f"| mac-size | [Paired test {tag}]({file}) | {d['n']} | {d['videoCallbacks']} | {d['draws']} | {d['dropped']} | {d['completeMs']['p95']:.1f} ms |")
    rows.append("""
In the separate interaction runs Chromium reported zero to two playback drops per 240 calls. These occurred around the first post, roughly 0.8 seconds after measurement started. In a paired trial on the same Ubuntu machine the saved page dropped one frame in the initial run and the current page dropped zero. Both completed the subsequent run in the same tab without drops. The trials do not isolate a single underlying cause. For the additional checks run `tools/with-gpu python3 tools/active-video.py fix4/NAME/repeat` and `tools/with-gpu python3 tools/playback4.py fix4/NAME`, substituting the capture directory for NAME. The paired test serves the saved copy on a temporary local port.
""")
rows.append("""
The draw count can exceed the number of API calls during interaction. The page redraws after changes to the controls and can coalesce identical video frames. Browser callback counts depend on the start and end of the sampling interval.

Run `tools/check-fix4` from the project root for a new report. Serve only the contents of `public`.
""")
(out/'REPORT.md').write_text('\n'.join(rows))
print(out/'REPORT.md')
