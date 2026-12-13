#!/usr/bin/env python3
"""Test backgrounds made for this page: hard edges, fine detail, strong colour, plain white and near black.
Each is a 6 s seamless loop at 1536x1024, 24 fps. Usage: python3 -I patterns.py <out dir> [name ...]   (writes <name>.webm, .mp4, .jpg)"""
import colorsys, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, N, TAU = 1536, 1024, 144, 2 * math.pi
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
F = '/usr/share/fonts/truetype/'
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def shapes(t):
    """Bold flat shapes in red, yellow, blue, green and black on cream."""
    S = 2; im = Image.new('RGB', (W * S, H * S), hx('f6eedd')); d = ImageDraw.Draw(im)
    C = [hx(c) for c in ('e4312b', 'f7b500', '1457c9', '111111', '0c9a5b', 'f06aa6', 'ff7a1a')]
    for k in range(17):
        a = TAU * (t + k / 17); kx, ky = 1 + k % 2, 1 + (k // 2) % 2
        x = (W * ((k * 0.7549 + .05) % 1) + 90 * math.sin(kx * a)) * S; y = (H * ((k * 0.5698 + .1) % 1) + 80 * math.cos(ky * a)) * S
        r = (70 + 22 * (k % 5)) * S; c = C[k % 7]; rot = TAU * t * (1 if k % 2 else -1) + k
        kind = k % 5
        if kind == 0: d.ellipse([x - r, y - r, x + r, y + r], fill=c)
        elif kind == 1: d.polygon([(x + r * 1.2 * math.cos(rot + i * TAU / 3), y + r * 1.2 * math.sin(rot + i * TAU / 3)) for i in range(3)], fill=c)
        elif kind == 2: d.polygon([(x + r * 1.15 * math.cos(rot / 2 * 2 + i * TAU / 4), y + r * 1.15 * math.sin(rot + i * TAU / 4)) for i in range(4)], fill=c)
        elif kind == 3: d.pieslice([x - r * 1.2, y - r * 1.2, x + r * 1.2, y + r * 1.2], math.degrees(rot), math.degrees(rot) + 180, fill=c)
        else: d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=int(r * .32))
    return im.resize((W, H), Image.LANCZOS)


def edge(v, w=1.0):  # antialiased 0/1 from a signed distance in px
    return np.clip(v / w + .5, 0, 1)


def stripes(t):
    """Black and white diagonal stripes."""
    P = 128; u = ((X + Y) / math.sqrt(2) + P * 2 * t) % P
    m = edge(np.minimum(np.minimum(np.abs(u), np.abs(u - P)), np.abs(u - P / 2)) * np.where(u < P / 2, 1, -1))
    return Image.fromarray((14 + m[..., None] * 238).repeat(3, 2).astype(np.uint8))


def rings(t):
    """Coloured rings growing from the middle."""
    C = np.array([hx(c) for c in ('ff3b30', 'ffffff', '007aff', 'ffd60a', '1c1c1e', '30d158')], np.float32); w = 46
    u = (np.hypot(X - W * .5, Y - H * .5) / w - 6 * t) % 6; i = u.astype(int) % 6; f = np.clip((u - np.floor(u)) * w, 0, 1)[..., None]
    return Image.fromarray((C[(i - 1) % 6] * (1 - f) + C[i] * f).astype(np.uint8))


LINES = ('Glass is easiest to judge over something you can read.|If the letters bend near the edge of a panel, the refraction is real.|If they only go soft, it is a blur.|'
         'Small type shows where a panel turns milky, and whether the words behind it still get in the way of the words on top.|'
         'A clear middle keeps straight lines straight. A bevel pulls them sideways, then lets them go.|Look at the rim of the search pill while this page scrolls past.').split('|')
_text = None


def text(t):
    """A page of black text on white, scrolling up."""
    global _text
    if _text is None:
        T = 512; im = Image.new('RGB', (W, T), 'white'); d = ImageDraw.Draw(im)
        big, hd, body = (ImageFont.truetype(F + p, s) for p, s in (('dejavu/DejaVuSerif-Bold.ttf', 84), ('dejavu/DejaVuSans-Bold.ttf', 30), ('dejavu/DejaVuSerif.ttf', 22)))
        d.text((48, 18), 'READING THROUGH GLASS', font=big, fill='black'); d.rectangle([48, 140, W - 48, 146], fill='black')
        words = ' '.join(LINES).split(); n = 0
        for c in range(4):
            x, y, cw = 48 + c * 368, 170, 336
            d.text((x, y), ('Bend', 'Blur', 'Rim', 'Light')[c], font=hd, fill=(190, 20, 20)); y += 46
            while y < T - 24:
                line = ''
                while d.textlength(line + ' ' + words[n % len(words)], font=body) < cw: line += (' ' if line else '') + words[n % len(words)]; n += 1
                d.text((x, y), line, font=body, fill=(20, 20, 20)); y += 31
        _text = np.concatenate([np.asarray(im)] * 2)
    return Image.fromarray(np.roll(_text, -round(512 * t), 0))


def rainbow(t):
    """Every hue at full strength, in slow soft waves."""
    a = TAU * t; h = (X / W * .9 + Y / H * .45 + .16 * np.sin(Y / H * 4 + a) + .12 * np.cos(X / W * 5 - a) + t) % 1
    v = .93 + .07 * np.sin(X / 210 + Y / 170 + a); k = (np.array([5, 3, 1])[None, None] + h[..., None] * 6) % 6
    return Image.fromarray((255 * v[..., None] * (1 - .88 * np.clip(np.minimum(k, 4 - k), 0, 1))).astype(np.uint8))


def neon(t):
    """Glowing neon lines on black."""
    a = TAU * t; out = np.zeros((H, W, 3), np.float32) + np.array([5, 5, 12])
    for k, c in enumerate(('ff2d95', '00e5ff', 'b6ff00', 'ff9500', '9d4dff', '00ffa3')):
        A, p = 150 + 20 * k, k * 1.1; w = TAU / W * (1 + k % 3); s = 1 if k % 2 else -1
        y = H * (k + .7) / 6.3 + A * np.sin(w * X[0] + s * a + p) * .6 + 40 * np.sin(2 * w * X[0] - s * a)
        dy = np.gradient(y); dist = np.abs(Y - y[None]) / np.sqrt(1 + dy[None] ** 2); col = np.array(hx(c), np.float32)
        out += col * (np.exp(-dist / 26) * .5)[..., None] + (col * .45 + 140) * (edge(3.5 - dist))[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def white(t):
    """Nearly plain white, with faint grey shapes and hairlines."""
    a = TAU * t; v = np.full((H, W), 250, np.float32)
    for k in range(5):
        x, y, r = W * (.12 + .2 * k) + 70 * math.sin(a + k), H * (.3 + .42 * (k % 2)) + 60 * math.cos(a + 2 * k), 150 + 25 * k
        v -= 13 * np.clip((r - np.hypot(X - x, Y - y)) / 70, 0, 1)
    g = np.minimum((X + 96 * t) % 96, 96 - (X + 96 * t) % 96); v -= 34 * edge(.75 - g)
    return Image.fromarray(np.clip(v, 0, 255)[..., None].repeat(3, 2).astype(np.uint8))


def tiles(t):
    """Squares of 24 different colours sliding past."""
    P = 128; C = []
    for j in range(4):
        for i in range(6): C.append([255 * c for c in colorsys.hsv_to_rgb(((i * 5 + j * 7) % 24) / 24, (1, .55, .9, .35)[(i + j) % 4], (.95, 1, .55, .3)[(i + 2 * j) % 4])])
    C = np.array(C, np.float32).reshape(4, 6, 3); u, v = (X + 768 * t) / P, (Y + 512 * t) / P
    return Image.fromarray(C[np.floor(v).astype(int) % 4, np.floor(u).astype(int) % 6].astype(np.uint8))


ALL = dict(shapes=shapes, stripes=stripes, rings=rings, text=text, rainbow=rainbow, neon=neon, white=white, tiles=tiles)


def frame(a):
    return np.asarray(ALL[a[0]](a[1] / N)).tobytes()


if __name__ == '__main__':
    out = sys.argv[1]
    with Pool(16) as pool:
        for n in sys.argv[2:] or ALL:
            enc = {'webm': ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '32', '-row-mt', '1', '-g', '12', '-deadline', 'good', '-cpu-used', '2'],
                   'mp4': ['-c:v', 'libx264', '-crf', '22', '-preset', 'slow', '-g', '12', '-movflags', '+faststart']}
            ps = [subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-pix_fmt', 'yuv420p', *o, f'{out}/{n}.{e}'], stdin=subprocess.PIPE) for e, o in enc.items()]
            for i, b in enumerate(pool.imap(frame, [(n, i) for i in range(N)], 4)):
                for p in ps: p.stdin.write(b)
                if i == 36: Image.frombytes('RGB', (W, H), b).resize((480, 320), Image.LANCZOS).save(f'{out}/{n}.jpg', quality=85)
            for p in ps: p.stdin.close(); assert p.wait() == 0
            print(n, *(os.path.getsize(f'{out}/{n}.{e}') // 1024 for e in enc), 'KB', flush=True)
