#!/usr/bin/env python3
"""Crop helpers for looking at the reference and my renders up close.

  crop.py img x y w h scale out.png            one crop, enlarged
  crop.py --pair a.png b.png x y w h scale out  a above b (same box), enlarged
  crop.py --uidiff ref.png bg.png out.png       |ref - bg| amplified (the UI layer)
"""
import sys
import numpy as np
from PIL import Image


def load(p):
    return Image.open(p).convert('RGB')


def crop(img, x, y, w, h, s):
    c = img.crop((x, y, x + w, y + h))
    return c.resize((int(w * s), int(h * s)), Image.NEAREST if s >= 3 else Image.LANCZOS)


def main(a):
    if a[0] == '--uidiff':
        r = np.asarray(load(a[1])).astype(float)
        b = np.asarray(load(a[2])).astype(float)
        d = np.abs(r - b).mean(2)
        d = np.clip(d * 3, 0, 255).astype(np.uint8)
        Image.fromarray(d).save(a[3])
        return
    if a[0] == '--pair':
        A, B = load(a[1]), load(a[2])
        x, y, w, h = map(int, a[3:7]); s = float(a[7])
        ca, cb = crop(A, x, y, w, h, s), crop(B, x, y, w, h, s)
        if ca.width >= ca.height * 1.6:
            out = Image.new('RGB', (ca.width, ca.height * 2 + 6), (255, 0, 255))
            out.paste(ca, (0, 0)); out.paste(cb, (0, ca.height + 6))
        else:
            out = Image.new('RGB', (ca.width * 2 + 6, ca.height), (255, 0, 255))
            out.paste(ca, (0, 0)); out.paste(cb, (ca.width + 6, 0))
        out.save(a[8])
        return
    img = load(a[0])
    x, y, w, h = map(int, a[1:5]); s = float(a[5])
    crop(img, x, y, w, h, s).save(a[6])


if __name__ == '__main__':
    main(sys.argv[1:])
