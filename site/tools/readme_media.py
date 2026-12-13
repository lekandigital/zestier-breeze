#!/usr/bin/env python3
"""Makes the README pictures in demo/, all at full size as animated AVIF. AVIF keeps full colour (GIF has 256) and keeps
the frosted glass's soft gradients smooth, where WebP at three times the size still shows 8-pixel blocks.

  motion/<id>.avif      each result over the Hawaii Aerial, 6 s at 12 fps, from capture.mjs frames
  compare/<design>.avif the original mockup and the closest result, a divider sweeping between them
  backgrounds.avif      one page over every background, a still of each

Usage: python3 -I readme_media.py <cap dir> <backgrounds cap dir> <built site> <demo dir> [motion|compare|backgrounds|all] [ids]
  <cap dir>/hawaii/<id>/NNN.jpg and <cap dir>/original/<id>.jpg come from capture.mjs (with DESIGNS set);
  <backgrounds cap dir>/<bg>/o-astra-p2/000.jpg are the frames behind backgrounds.html;
  <built site> is the output of build_site.py (outputs.json, shots/, ref/, bg/list.js).
"""
import glob, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

cap, bgcap, site, demo = sys.argv[1:5]
what = sys.argv[5] if len(sys.argv) > 5 else 'all'
only = sys.argv[6].split(',') if len(sys.argv) > 6 else None
data = json.load(open(f'{site}/outputs.json'))
outputs = data['outputs']
designs = {d['id']: d for d in data['designs']}
WIDTH = {'twitter': 1535, 'player': 1920, 'spotify': 1776}   # what the README shows; Twitter is its native size
QUALITY, SPEED = 82, 6
FRAME_MS = 83                                          # 12 fps
FONT = next(f for f in ['/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf', '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf',
                        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(f))


def save(frames, dst, ms=FRAME_MS):
    frames[0].save(dst, save_all=len(frames) > 1, append_images=frames[1:], duration=ms, loop=0,
                   quality=QUALITY, speed=SPEED, max_threads=8)


def size_of(design):
    d = designs[design]
    w = WIDTH[design]
    return w, round(d['h'] * w / d['w'])


def mb(p):
    return f'{os.path.getsize(p) / 1e6:.1f} MB'


def motion(o):
    w, h = size_of(o['design'])
    dst = f'{demo}/motion/{o["id"]}.avif'
    frames = sorted(glob.glob(f'{cap}/hawaii/{o["id"]}/*.jpg'))
    if len(frames) == 72 and moves(frames[0], frames[-1]):
        save([Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS) for f in frames], dst)
        return f'{o["id"]}: {w}x{h}, 72 frames, {mb(dst)}'
    still = f'{cap}/original/{o["id"]}.jpg'          # a page that can't take a moving background is shown over its own wallpaper
    save([Image.open(still).convert('RGB').resize((w, h), Image.LANCZOS)], dst)
    return f'{o["id"]}: {w}x{h}, still ({len(frames)} frames captured), {mb(dst)}'


def moves(a, b):
    """False when the page ignored the background: its first and last frames are the same."""
    d = ImageChops.difference(Image.open(a).convert('L'), Image.open(b).convert('L'))
    return ImageStat.Stat(d).mean[0] > 0.5


def font(w, px):
    return ImageFont.truetype(FONT, max(12, round(px * w / 1535)))


def pill(img, text, where, w):
    """A dark rounded label in a corner of img (top-left, top-right or bottom-left)."""
    d = ImageDraw.Draw(img, 'RGBA')
    f = font(w, 24)
    m, px, py = round(18 * w / 1535), round(14 * w / 1535), round(8 * w / 1535)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    bw, bh = r - l + 2 * px, b - t + 2 * py
    x = m if where != 'top-right' else img.width - m - bw
    y = m if where.startswith('top') else img.height - m - bh
    d.rounded_rectangle((x, y, x + bw, y + bh), radius=bh // 2, fill=(12, 20, 36, 185))
    d.text((x + px - l, y + py - t), text, font=f, fill=(255, 255, 255, 255))


def ease(t):
    return t * t * (3 - 2 * t)


def compare(design):
    """The original on the left of a divider and the closest result on the right; the divider sweeps across and back."""
    best = min((o for o in outputs if o['design'] == design), key=lambda o: o['diff'])
    w, h = size_of(design)
    orig = Image.open(f'{site}/ref/{design}.webp').convert('RGB').resize((w, h), Image.LANCZOS)
    res = Image.open(f'{site}/shots/{best["id"]}.webp').convert('RGB').resize((w, h), Image.LANCZOS)
    pill(orig, 'Original mockup', 'top-left', w)
    pill(res, f'{best["model"]}, {best["label"]}', 'top-right', w)
    xs = [w] * 12                                                       # 1 s of the original
    xs += [round(w * (1 - ease(i / 29))) for i in range(30)]           # 2.5 s sweep to the result
    xs += [0] * 18                                                      # 1.5 s of the result
    xs += [round(w * ease(i / 29)) for i in range(30)]                 # 2.5 s back
    lw = max(2, round(3 * w / 1535))
    out = []
    for x in xs:
        f = res.copy()
        if x > 0:
            f.paste(orig.crop((0, 0, x, h)), (0, 0))
        if 0 < x < w:
            d = ImageDraw.Draw(f, 'RGBA')
            d.rectangle((x - lw // 2 - 1, 0, x + lw - lw // 2, h), fill=(0, 0, 0, 60))
            d.rectangle((x - lw // 2, 0, x - lw // 2 + lw - 1, h), fill=(255, 255, 255, 235))
        out.append(f)
    dst = f'{demo}/compare/{design}.avif'
    save(out, dst)
    return f'compare {design} ({best["id"]}, {best["diff"]}): {w}x{h}, {len(xs)} frames, {mb(dst)}'


def backgrounds(oid='o-astra-p2', hold_ms=1400):
    js = open(f'{site}/bg/list.js').read()
    bgs = re.findall(r'"id":\s*"([a-z0-9-]+)",\s*"name":\s*"([^"]+)"', js) or re.findall(r"id:\s*'([a-z0-9-]+)',\s*name:\s*'([^']+)'", js)
    assert bgs, 'no backgrounds found in bg/list.js'
    o = next(o for o in outputs if o['id'] == oid)
    w, h = size_of(o['design'])
    shots = [(f'{bgcap}/original/{oid}.jpg', "The page's own wallpaper")] + [(f'{bgcap}/{b}/{oid}/000.jpg', n) for b, n in bgs]
    files = []
    for src, name in (s for s in shots if os.path.exists(s[0])):
        f = Image.open(src).convert('RGB').resize((w, h), Image.LANCZOS)
        pill(f, name, 'bottom-left', w)
        files.append(f)
    dst = f'{demo}/backgrounds.avif'
    save(files, dst, hold_ms)
    return f'backgrounds ({oid}): {w}x{h}, {len(files)} of {len(shots)} backgrounds, {mb(dst)}'


if what in ('motion', 'all'):
    os.makedirs(f'{demo}/motion', exist_ok=True)
    todo = [o for o in outputs if not only or o['id'] in only]
    with ThreadPoolExecutor(4) as ex:
        for line in ex.map(motion, todo):
            print(line, flush=True)
if what in ('compare', 'all'):
    os.makedirs(f'{demo}/compare', exist_ok=True)
    for d in designs:
        print(compare(d), flush=True)
if what in ('backgrounds', 'all'):
    print(backgrounds(), flush=True)
