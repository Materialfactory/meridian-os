#!/usr/bin/env python3
"""tools/make-blend-wallpapers.py [--draft DIR]: the "Blend" wallpapers, wide soft fields of light that melt into each other.
Every field is a stretched, turned glow; a slow bend of the whole picture keeps them from looking like plain circles."""
import json, os, sys
import numpy as np
from PIL import Image

W, H = 2560, 1600
# name: background corners (upper left, upper right, lower left, lower right), then fields (x, y, width, height, turn, colour, strength)
SETS = {
    'Dawn': (('#2f74c4', '#0a1a6e', '#bcd8f6', '#13267f'), [(.02, 1.02, .42, .34, -20, '#f3f8ff', .95), (.42, 1.0, .40, .30, 12, '#74a4fb', .9), (.12, .30, .30, .46, 28, '#5aa2dd', .65), (.70, .36, .36, .50, -35, '#123090', .7), (.93, .88, .22, .30, 0, '#0c1f74', .7)]),
    'Neon': (('#6b8ff2', '#4a86f6', '#6cb9ec', '#c46cf0'), [(.24, .24, .27, .22, 8, '#5fe0ff', 1.0), (.66, .16, .30, .30, -18, '#8a55ea', .95), (.20, .72, .26, .22, 10, '#8a58ee', .95), (.60, .74, .30, .24, -14, '#2a58c4', .95), (1.03, .66, .17, .30, 0, '#ff8cf4', 1.0), (.46, 1.04, .44, .14, 0, '#50a8e6', .8)]),
    'Dusk': (('#4a3d60', '#10122a', '#a0788a', '#261d3c'), [(.05, .70, .32, .24, -8, '#c4bca4', .95), (.30, .30, .38, .26, 38, '#74718a', .7), (.46, .72, .34, .22, -12, '#7c6684', .65), (.76, .42, .30, .44, -30, '#30335e', .7), (.34, 1.05, .44, .17, 0, '#40294a', .9), (.0, 1.02, .14, .14, 0, '#c08a90', .8)]),
    'Midnight': (('#1a3a52', '#01041c', '#4a5264', '#04102e'), [(.0, .80, .36, .24, -4, '#5e686e', .9), (.44, .86, .40, .24, 6, '#38496e', .85), (.40, .22, .40, .34, 25, '#04143a', .8), (.86, .20, .34, .40, 0, '#01041e', .9), (.72, .98, .30, .16, 0, '#1b3264', .7)]),
    'Coral': (('#ff9a76', '#6a3fc0', '#ffd7a8', '#d8487e'), [(.12, .86, .36, .30, -12, '#ffe6bf', .95), (.42, .34, .34, .30, 24, '#ff7a86', .85), (.84, .14, .32, .34, -20, '#4c3bb8', .95), (.70, .80, .34, .28, 14, '#c93f8e', .85), (1.0, .56, .18, .28, 0, '#ff9c8a', .8)]),
    'Lagoon': (('#0f5f78', '#052c46', '#8fe6c8', '#0b4a6a'), [(.08, .94, .38, .28, -14, '#c8f7dc', .9), (.36, .44, .34, .28, 22, '#26b4a8', .8), (.74, .76, .34, .28, -16, '#1488a6', .85), (.88, .18, .34, .36, 0, '#04203c', .95), (.56, .02, .26, .20, 0, '#0c7488', .7)]),
}


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255.


# colours are mixed in Oklab, the way the eye sees steps: no grey or dark seam where two of them meet
A = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
B = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])


def lab(c):
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.cbrt(c @ A.T) @ B.T


def srgb(v):
    c = np.clip((v @ np.linalg.inv(B).T) ** 3 @ np.linalg.inv(A).T, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


def draw(name, w, h):
    corners, fields = SETS[name]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = (x + .5) / w, (y + .5) / h
    a = 1.6   # as wide as it is high times this
    n = sum(map(ord, name))
    bx = x + .045 * np.sin(3.1 * y + n) + .02 * np.sin(5.3 * x + 4.1 * y + 2 * n)
    by = y + .060 * np.sin(2.7 * x + 1.7 * n) + .02 * np.sin(4.7 * y - 3.9 * x + n)
    s = lambda t: t * t * (3 - 2 * t)
    u, v = s(np.clip(bx, 0, 1))[..., None], s(np.clip(by, 0, 1))[..., None]
    c = [lab(rgb(k)) for k in corners]
    im = (c[0] * (1 - u) + c[1] * u) * (1 - v) + (c[2] * (1 - u) + c[3] * u) * v
    total = np.full((h, w, 1), .30)
    im = im * total
    for fx, fy, fw, fh, turn, colour, k in fields:
        t = np.radians(turn)
        dx, dy = (bx - fx) * a, by - fy
        p, q = (dx * np.cos(t) + dy * np.sin(t)) / (fw * a), (dy * np.cos(t) - dx * np.sin(t)) / (fh * 1.3)
        g = (k * np.exp(-.62 * (p * p + q * q)))[..., None]   # every point is a share of all the colours: nothing has an edge
        im += lab(rgb(colour)) * g
        total += g
    im = srgb(im / total)
    r = np.random.default_rng(n)   # a grain finer than one step of colour, so no bands show, also after the picture is packed
    return Image.fromarray(np.clip(im * 255 + r.normal(0, 1.7, (h, w, 1)) + r.uniform(0, 1, (h, w, 3)), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    draft = sys.argv[2] if sys.argv[1:2] == ['--draft'] else None
    for name in SETS:
        if draft:
            draw(name, 960, 600).save('%s/%s.png' % (draft, name))
            continue
        top = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../files/usr/share/wallpapers/Meridian' + name)
        os.makedirs(top + '/contents/images', exist_ok=True)
        im = draw(name, W, H)
        im.save(top + '/contents/images/2560x1600.jpg', quality=94, subsampling=0)
        im.resize((400, 250), Image.LANCZOS).save(top + '/contents/screenshot.png')
        with open(top + '/metadata.json', 'w') as f:
            json.dump({'KPlugin': {'Id': 'Meridian' + name, 'Name': name, 'Authors': [{'Name': 'Meridian OS'}], 'License': 'CC-BY-SA-4.0'}}, f)
