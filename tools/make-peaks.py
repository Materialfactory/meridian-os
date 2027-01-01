#!/usr/bin/python3
"""The outline of the M and the lights that run along it, for make-peaks.js and make-m.js.
  make-peaks.py shape TMP          the outline as points, in units of the logo's 48 x 48 box (needs shapely)
  make-peaks.py light TMP OUTDIR   the lights as a small film: they are behind the mountains, so a light disappears there and comes out again
  make-peaks.py shape-m TMP, light-m TMP OUTDIR   the same for the boot screen of 3.1: the line runs a little outside the white M, and no mountains"""
import json, sys
import numpy as np
from PIL import Image
K, MX, MY = 12.4, 960 - 24 * 12.4, 126 - 3.6 * 12.4   # where the M stands on a screen of 1920 x 1080
TMP = sys.argv[2] + '/'
OWN = sys.argv[1].endswith('-m')   # around the white M
if sys.argv[1].startswith('shape'):
    away = 1.1 if OWN else 0
    from shapely.geometry import LineString, Point
    bow = lambda a, c, b: [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t * t * b[i] for i in (0, 1)) for t in np.linspace(0, 1, 60)]
    m = LineString(bow((8.4, 41.2), (1.7, 24), (8.4, 6.8)) + [(24, 27.3)] + bow((39.6, 6.8), (46.3, 24), (39.6, 41.2))).buffer(3.2 + away, quad_segs=32).exterior
    d = Point(24, 40.2).buffer(4 + away, quad_segs=32).exterior
    points = lambda way, n: [way.interpolate(i / n, normalized=True).coords[0] for i in range(n)]
    json.dump(dict(K=K, MX=MX, MY=MY, m=points(m, 900), d=points(d, 120)), open(TMP + 'shape.json', 'w'))
    sys.exit()
OUT = sys.argv[3] + '/'
W, H, X0, Y0 = 640, 600, 640, 78   # the part of the screen the lights are in; drawn here in its own size, stored at half of it
j = json.load(open(TMP + 'shape.json'))
HILLS = 1 if OWN else 1 - np.asarray(Image.open(TMP + 'hills.png'))[..., 3:] / 255   # nothing is seen where the mountains stand
way, ring = (np.array(j[k]) * K + [MX - X0, MY - Y0] for k in 'md')


def light(size, core, o):
    r = np.hypot(*np.mgrid[-size:size + 1, -size:size + 1])
    h, c = np.clip(1 - r / size, 0, 1) ** 2.4 * .12 * o, np.clip(core - r + .5, 0, 1) * o
    al = 1 - (1 - h) * (1 - c)
    return al[..., None], np.array([90, 170, 255]) * (h * (1 - c))[..., None] + 255 * c[..., None]


TAIL = 130
SPOTS = [light(38, 4.2, 1)] + [light(int(30 - 14 * k / TAIL), 2.2, (1 - k / TAIL) ** 1.5) for k in range(1, TAIL)]


def moment(n, strong=1.0):
    """picture n of 50 (2 seconds). Two lights go round the M in 4 seconds, half a round apart: after 2 seconds it all begins again"""
    al, col = np.zeros((H, W, 1)), np.zeros((H, W, 3))
    for path, begin, turns, long, far in ((way, .22, .5, TAIL, 2.4 / 3113), (way, .72, .5, TAIL, 2.4 / 3113), (ring, 0, 1, 50, 2.4 / 312)):
        for q in range(long - 1, -1, -1):
            f = ((begin + turns * n / 50 - q * far) % 1) * len(path)
            i = int(f)
            x, y = path[i] + (path[(i + 1) % len(path)] - path[i]) * (f - i)
            a, c = SPOTS[min(TAIL - 1, q * TAIL // long)]
            m = a.shape[0] // 2
            x, y = int(round(x)), int(round(y))
            l, t, r, b = max(0, m - x), max(0, m - y), min(2 * m + 1, W - x + m), min(2 * m + 1, H - y + m)   # what of it is inside the picture
            a, c = a[t:b, l:r], c[t:b, l:r]
            part = (slice(y - m + t, y - m + b), slice(x - m + l, x - m + r))
            col[part] = col[part] * (1 - a) + c
            al[part] = 1 - (1 - al[part]) * (1 - a)
    small = lambda v: v.reshape(H // 2, 2, W // 2, 2, -1).mean((1, 3))
    al, col = small(al * HILLS), small(col * HILLS)
    return np.concatenate([np.where(al > .003, col / np.maximum(al, 1e-6), 0), al * 255 * strong], 2)


def film(name, cells, cols):
    rows = len(cells) // cols
    im = np.concatenate([np.concatenate(cells[r * cols:(r + 1) * cols], 1) for r in range(rows)], 0)
    Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8)).save(OUT + name + ('-m' if OWN else '') + '.png', optimize=True)


film('runs', [moment(n) for n in range(50)], 10)
film('begin', [moment(n - 25, (n + 1) / 25) for n in range(25)], 5)   # they light up while the white fades
