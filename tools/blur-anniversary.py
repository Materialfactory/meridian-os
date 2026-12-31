#!/usr/bin/python3
"""Smears the three logos of the boot screen "Anniversary" sideways, once for every speed: too much work while the computer starts. See make-anniversary.js"""
import sys
import numpy as np
from PIL import Image
OUT = sys.argv[1] + '/'
for name in ('m', 'wave', 'circle'):
    a = np.asarray(Image.open(OUT + name + '.png').convert('RGBA').resize((640, 480), Image.LANCZOS)).astype(float)
    a[..., :3] *= a[..., 3:] / 255
    for i, far in enumerate((40, 90, 180, 330, 560)):   # as BLUR in bootdraw.py
        pad = np.zeros((480, 640 + 2 * far, 4))
        pad[:, far:far + 640] = a
        for q in (far * 2 // 3, far // 2):   # the average over the way, twice for soft ends
            c = np.cumsum(np.pad(pad, ((0, 0), (q, 0), (0, 0))), axis=1)
            pad = np.roll((c[:, q:] - c[:, :-q]) / q, -(q // 2), axis=1)
        pad = np.clip(pad, 0, 255)
        o = pad[..., 3:]
        pad[..., :3] = np.where(o > 0, pad[..., :3] * 255 / np.maximum(o, 1e-6), 0)
        im = Image.fromarray(np.clip(pad + .5, 0, 255).astype(np.uint8))
        im.resize((im.width // (2 if i < 2 else 4), 480), Image.BOX).save('%s%s%d.png' % (OUT, name, i), optimize=True)
