#!/usr/bin/env python3
"""Turns the captured frames into the site previews, one GIF per output and the README grid GIF (light and dark).

Usage: python3 -I encode.py <cap dir> <outputs.json> <reference.png> <out dir> [previews|gifs|grid|backgrounds|all] [bg,bg,...]
  <cap>/<bg>/<id>/NNN.jpg  frames 0,2,...,142 of the 24 fps, 6 s loop (so 12 fps)
  <cap>/original/<id>.jpg  the page as built
Writes <out>/previews/<bg>/<id>.mp4, <out>/previews/original/<id>.jpg, <out>/gifs/<id>.gif, <out>/grid-{light,dark}.gif
"""
import glob, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

cap, outputs_path, ref_path, out = sys.argv[1:5]
what = sys.argv[5] if len(sys.argv) > 5 else 'all'
only = sys.argv[6].split(',') if len(sys.argv) > 6 else None  # previews for these backgrounds only
data = json.load(open(outputs_path))
outputs = data['outputs'] if isinstance(data, dict) else data
LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/bg/list.js')
BACKGROUNDS = json.loads(open(LIST).read().split('AERO_BACKGROUNDS = ', 1)[1].rstrip().rstrip(';'))
BGS = [b['id'] for b in BACKGROUNDS]  # the site's previews
GIF_BG = 'hawaii'  # the GIFs in demo/
FONT_R = '/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf'
FONT_M = '/usr/share/fonts/truetype/ubuntu/Ubuntu-M.ttf'


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def frames(bg, oid):
    fs = sorted(glob.glob(f'{cap}/{bg}/{oid}/*.jpg'))
    if len(fs) == 72:
        return fs
    # A page that can't be captured frame by frame (it never finishes loading) is shown as its still.
    if not os.path.isdir(f'{cap}/{bg}/{oid}'):
        return []  # not captured over this background
    still = f'{cap}/original/{oid}.jpg'
    return [still] * 72 if os.path.exists(still) else []


def preview(bg, o):
    fs = frames(bg, o['id'])
    if not fs:
        return f"{o['id']} {bg}: no frames"
    dst = f'{out}/previews/{bg}/{o["id"]}.mp4'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(fs):
            os.symlink(os.path.abspath(f), f'{td}/{i:03d}.jpg')
        run(['ffmpeg', '-v', 'error', '-y', '-framerate', '12', '-i', f'{td}/%03d.jpg', '-vf', 'scale=640:-2:flags=lanczos',
             '-c:v', 'libx264', '-crf', '27', '-preset', 'slow', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', dst])
    return f"{o['id']} {bg}: {os.path.getsize(dst) // 1024} KB"


def still(o):
    src = f'{cap}/original/{o["id"]}.jpg'
    dst = f'{out}/previews/original/{o["id"]}.jpg'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(src):
        Image.open(src).convert('RGB').resize((960, 640), Image.LANCZOS).save(dst, quality=84)


def gif(src_pattern_dir, dst, width, fps_step=1, lossy=60, colors=192):
    """GIF from numbered JPEGs in a folder (000.jpg ...), keeping every fps_step-th frame."""
    with tempfile.TemporaryDirectory() as td:
        fs = sorted(glob.glob(f'{src_pattern_dir}/*.jpg')) or sorted(glob.glob(f'{src_pattern_dir}/*.png'))
        for i, f in enumerate(fs[::fps_step]):
            os.symlink(os.path.abspath(f), f'{td}/{i:03d}{os.path.splitext(f)[1]}')
        ext = os.path.splitext(fs[0])[1]
        fps = 12 / fps_step
        vf = (f'scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors={colors}:stats_mode=full[p];'
              f'[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle')
        run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{td}/%03d{ext}', '-vf', vf, '-loop', '0', dst])
    run(['gifsicle', '-O3', f'--lossy={lossy}', '-b', dst])
    return os.path.getsize(dst)


def per_output_gif(o, bg=GIF_BG):
    fs = frames(bg, o['id'])
    if not fs:
        return
    dst = f'{out}/gifs/{o["id"]}.gif'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(fs):
            os.symlink(os.path.abspath(f), f'{td}/{i:03d}.jpg')
        size = gif(td, dst, 400, fps_step=1, lossy=80)
    return f"{o['id']}: {size // 1024} KB"


SHORT_MODEL = {'GPT-6.2 Sol ultra': 'GPT-6.2 Sol', 'Gemini 4 Hydrogen xhigh': 'Gemini 4 Hydrogen', 'Claude Opus 5.5 max': 'Claude Opus 5.5',
               'Claude Opus 5.5': 'Claude Opus 5.5', 'Gemini web': 'Gemini web'}
SHORT_GROUP = {'early': 'First pass', 'round1': 'Round 1', 'round2': 'Round 2', 'own': 'Own model'}


def short_attempt(o):
    a = o['attempt']
    a = a.replace(' (revision)', ' rev').replace(' (restart)', '').replace('prompt 1, own model', 'prompt 1').replace('prompt 2, own model', 'prompt 2')
    a = a.replace('attempt ', 'try ').replace('as downloaded', 'download').replace('fixed by Codex', 'fixed').replace('second download', '2nd download')
    runner = {'codex exec': 'codex exec', 'Codex chat': 'Codex chat', 'Reproduce with Sol Ultra': 'Sol Ultra chat', 'Codex chat 1': 'Codex chat 1',
              'Codex chat 2': 'Codex chat 2', 'Antigravity': 'Antigravity', 'Claude Code': 'Claude Code'}.get(o['runner'], '')
    if a == 'download':  # the two own-model Gemini web downloads differ only by time
        a = 'download ' + o['time'].replace('\u2013', '-')
    return ' · '.join(x for x in [runner, a] if x)


def grid(theme, cols=4, tile_w=232, fps_step=2, lossy=90, colors=160):
    pal = {'light': ((246, 248, 250), (31, 35, 40), (89, 99, 110)), 'dark': ((13, 17, 23), (230, 237, 243), (145, 152, 161))}[theme]
    bgc, ink, ink2 = pal
    tile_h = round(tile_w * 1024 / 1535)
    pad, lab = 10, 34
    items = [{'id': 'reference', 'ref': True}] + outputs
    rows = -(-len(items) // cols)
    W, H = cols * tile_w + (cols + 1) * pad, rows * (tile_h + lab) + (rows + 1) * pad - 4
    f1, f2 = ImageFont.truetype(FONT_M, 12), ImageFont.truetype(FONT_R, 11)
    ref = Image.open(ref_path).convert('RGB').resize((tile_w, tile_h), Image.LANCZOS)
    seqs = {o['id']: frames(GIF_BG, o['id']) for o in outputs}
    tiles = {}
    with tempfile.TemporaryDirectory() as td:
        n = len(range(0, 72, fps_step))
        for fi, k in enumerate(range(0, 72, fps_step)):
            canvas = Image.new('RGB', (W, H), bgc)
            d = ImageDraw.Draw(canvas)
            for idx, it in enumerate(items):
                r, c = divmod(idx, cols)
                x, y = pad + c * (tile_w + pad), pad + r * (tile_h + lab + pad)
                if it.get('ref'):
                    im = ref
                    t1, t2 = 'The reference', 'the mockup every attempt targets'
                else:
                    fs = seqs[it['id']]
                    key = fs[k] if fs else None
                    if key not in tiles:
                        tiles[key] = Image.open(key).convert('RGB').resize((tile_w, tile_h), Image.LANCZOS) if key else Image.new('RGB', (tile_w, tile_h), (40, 40, 40))
                    im = tiles[key]
                    t1 = f"{SHORT_GROUP[it['group']]} · {SHORT_MODEL.get(it['model'], it['model'])}"
                    t2 = short_attempt(it)
                    if 'still running' in (it.get('note') or ''):
                        t2 += ' · still running'
                canvas.paste(im, (x, y))
                d.text((x + 1, y + tile_h + 5), t1, font=f1, fill=ink)
                d.text((x + 1, y + tile_h + 20), t2, font=f2, fill=ink2)
            canvas.save(f'{td}/{fi:03d}.png')
            if fi % 12 == 0:
                tiles = {kk: vv for kk, vv in tiles.items() if kk is None}
        dst = f'{out}/grid-{theme}.gif'
        size = gif(td, dst, W, fps_step=1, lossy=lossy, colors=colors)
        # gif() assumes 12 fps for step 1; rewrite the frame delay for the real rate
        run(['gifsicle', '-b', f'--delay={round(100 * fps_step / 12)}', dst])
    return f'grid {theme}: {W}x{H}, {n} frames, {size / 1e6:.1f} MB'


def backgrounds_grid(theme, oid='o-astra-p2', cols=5, tile_w=190, fps_step=3, lossy=110, colors=160):
    """One page over every background made for judging the glass, as one GIF."""
    bgc, ink = {'light': ((246, 248, 250), (31, 35, 40)), 'dark': ((13, 17, 23), (230, 237, 243))}[theme]
    items = [b for b in BACKGROUNDS if b['group'] != 'From the first version']
    tile_h, pad, lab, f1 = round(tile_w * 1024 / 1535), 8, 20, ImageFont.truetype(FONT_M, 12)
    rows = -(-len(items) // cols)
    W, H = cols * tile_w + (cols + 1) * pad, rows * (tile_h + lab) + (rows + 1) * pad
    with tempfile.TemporaryDirectory() as td:
        for fi, k in enumerate(range(0, 72, fps_step)):
            canvas = Image.new('RGB', (W, H), bgc)
            d = ImageDraw.Draw(canvas)
            for i, b in enumerate(items):
                x, y = pad + i % cols * (tile_w + pad), pad + i // cols * (tile_h + lab + pad)
                canvas.paste(Image.open(frames(b['id'], oid)[k]).convert('RGB').resize((tile_w, tile_h), Image.LANCZOS), (x, y))
                d.text((x + 1, y + tile_h + 3), b['name'], font=f1, fill=ink)
            canvas.save(f'{td}/{fi:03d}.png')
        dst = f'{out}/backgrounds-{theme}.gif'
        size = gif(td, dst, W, fps_step=1, lossy=lossy, colors=colors)
        run(['gifsicle', '-b', f'--delay={round(100 * fps_step / 12)}', dst])
    return f'backgrounds {theme}: {W}x{H}, {size / 1e6:.1f} MB'


if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    with ThreadPoolExecutor(8) as ex:
        if what in ('previews', 'all'):
            list(ex.map(still, outputs))
            for r in ex.map(lambda a: preview(*a), [(bg, o) for bg in (only or BGS) for o in outputs]):
                print(r)
        if what in ('gifs', 'all'):
            for r in ex.map(per_output_gif, outputs):
                print(r)
    if what in ('backgrounds', 'all'):
        print(backgrounds_grid('light'))
        print(backgrounds_grid('dark'))
    if what in ('grid', 'all'):
        print(grid('light'))
        print(grid('dark'))
