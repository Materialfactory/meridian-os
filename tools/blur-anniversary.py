#!/usr/bin/python3
"""Smears the three logos of the boot screen "Meridian" sideways and downwards, once for every speed: too much work while the computer starts. See make-anniversary.js"""
import sys
import numpy as np
from PIL import Image
OUT = sys.argv[1] + '/'
# with a name behind the folder: only that one, and only sideways; with "down" behind it only downwards
for name, down in [(sys.argv[2], sys.argv[3:] == ['down'])] if len(sys.argv) > 2 else [(n, d) for n in ('m', 'wave', 'circle') for d in (False, True)]:
    a = np.asarray(Image.open(OUT + name + '.png').convert('RGBA').resize((640, 480), Image.LANCZOS)).astype(float)
    a[..., :3] *= a[..., 3:] / 255
    if down:   # the same, lying on its side
        a = a.transpose(1, 0, 2)
    high, wide = a.shape[:2]
    for i, far in enumerate((40, 90, 180, 330, 560)):   # as BLUR in bootdraw.py
        pad = np.zeros((high, wide + 2 * far, 4))
        pad[:, far:far + wide] = a
        for q in (far * 2 // 3, far // 2):   # the average over the way, twice for soft ends
            c = np.cumsum(np.pad(pad, ((0, 0), (q, 0), (0, 0))), axis=1)
            pad = np.roll((c[:, q:] - c[:, :-q]) / q, -(q // 2), axis=1)
        pad = np.clip(pad, 0, 255)
        o = pad[..., 3:]
        pad[..., :3] = np.where(o > 0, pad[..., :3] * 255 / np.maximum(o, 1e-6), 0)
        im = Image.fromarray(np.clip(pad + .5, 0, 255).astype(np.uint8))
        im = im.resize((im.width // (2 if i < 2 else 4), high), Image.BOX)
        (im.transpose(Image.TRANSPOSE) if down else im).save('%s%s%s%d.png' % (OUT, name, 'v' if down else '', i), optimize=True)
