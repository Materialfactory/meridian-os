#!/usr/bin/python3
"""Draws the wallpapers with light falling into a room: a wall with openings, lamps behind it, haze and a polished floor (light.cpp works out the light).
make-light-wallpapers.py [--draft DIR] [NAME...]   Original artwork; run by hand after a change."""
import math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
N = 3000   # the picture of the opening; it covers 4.8 x 4.8 of the wall


def picture(draw):
    im = Image.new('L', (N, N), 0)
    d = ImageDraw.Draw(im)
    at = lambda *p: [((x / 4.8 + .5) * N, (.5 - y / 4.8) * N) for x, y in p]
    draw(d, at, im)
    return im.filter(ImageFilter.GaussianBlur(1.5))


def box(d, at, x0, y0, x1, y1, r=0, fill=255):
    (a, b), (c, e) = at((x0, y1), (x1, y0))
    d.rounded_rectangle((a, b, c, e), r / 4.8 * N, fill=fill)


def disc(d, at, x, y, r, fill=255):
    (a, b), (c, e) = at((x - r, y + r), (x + r, y - r))
    d.ellipse((a, b, c, e), fill=fill)


def arches(d, at, im):
    """five tall arched doorways, the middle one the highest"""
    for x, h, w in ((-1.72, .25, .25), (-.92, .72, .29), (0, 1.12, .34), (.92, .72, .29), (1.72, .25, .25)):
        box(d, at, x - w, -1.3, x + w, h)
        disc(d, at, x, h, w)


def eclipse(d, at, im):
    """a round window with a smaller disc in front"""
    disc(d, at, 0, .25, 1.12)
    disc(d, at, .17, .13, .90, 0)
    disc(d, at, -1.45, 1.15, .13)
    disc(d, at, 1.55, -.55, .09)


def comb(d, at, im):
    """six-sided cells, some of them closed"""
    r = .37
    for q in range(-4, 5):
        for s in range(-4, 5):
            x, y = r * 1.5 * q, r * math.sqrt(3) * (s + (q % 2) / 2) + .15
            if math.hypot(x, y - .15) > 1.62 or (q, s) in ((-2, 1), (1, -1), (2, 1), (0, 2), (-1, -2), (-3, 0), (3, -1)):
                continue
            k = r * (.90 if (q + 2 * s) % 3 else .74)
            d.polygon(at(*[(x + k * math.cos(math.pi / 3 * i), y + k * math.sin(math.pi / 3 * i)) for i in range(6)]), fill=255 if (q + s) % 4 else 150)


def shutters(d, at, im):
    """slanting slats in a row, opening more and more"""
    for i in range(11):
        x, w = -1.95 + i * .39, .035 + .0125 * i
        d.polygon(at((x - w - .30, -1.05), (x + w - .30, -1.05), (x + w + .30, 1.45), (x - w + .30, 1.45)), fill=255)


def fan(d, at, im):
    """a half round window, its leaves spread like a fan"""
    c = (0, -.75)
    for i in range(9):
        a, b = math.radians(180 - i * 20 - 2.6), math.radians(180 - i * 20 - 17.4)
        for r0, r1 in ((.42, 1.18), (1.27, 2.02)):
            arc = lambda r, p, q: [(c[0] + r * math.cos(p + (q - p) * k / 24), c[1] + r * math.sin(p + (q - p) * k / 24)) for k in range(25)]
            d.polygon(at(*(arc(r0, a, b) + arc(r1, b, a))), fill=255)
    disc(d, at, *c, .30)
    box(d, at, -2.3, -2.3, 2.3, -.76, fill=0)


def city(d, at, im):
    """tall narrow windows of different heights, like a skyline"""
    x = -2.15
    for w, lo, hi in ((.16, -.9, -.1), (.24, -1.1, .55), (.14, -.7, .95), (.30, -1.1, .30), (.18, -1.1, 1.30), (.34, -.8, .85), (.16, -1.1, 1.65), (.26, -1.1, .60), (.15, -.6, 1.15), (.28, -1.1, .15), (.18, -.95, .75), (.22, -1.1, -.2)):
        box(d, at, x, lo, x + w, hi, .035)
        x += w + .155


# lamps behind the wall: x, y, distance, strength, size
SCENES = {
    'Arches': (arches, dict(cam=(-1.0, -.15), zoom=.72, floor=-1.3, lamps=((-.9, 1.9, 3.0, 1.0, .10), (1.0, 1.0, 5, .45, .25)), haze=.10, seed=3)),
    'Eclipse': (eclipse, dict(cam=(-1.0, .1), zoom=.64, floor=-4, lamps=((-.7, .9, 2.4, .9, .07), (.9, -.3, 3.4, .5, .12)), haze=.16, seed=8)),
    'Comb': (comb, dict(cam=(-.95, .05), zoom=.64, floor=-2.2, lamps=((.6, .7, 2.2, .85, .05), (-.9, -.5, 4.0, .4, .12)), haze=.115, seed=11)),
    'Shutters': (shutters, dict(cam=(.15, .05), zoom=.62, floor=-1.5, lamps=((1.3, 1.5, 2.8, .95, .06), (-1.6, .3, 4.5, .3, .2)), haze=.12, seed=17)),
    'Fan': (fan, dict(cam=(.0, -.05), zoom=.66, floor=-1.25, lamps=((0, .35, 2.1, .85, .05), (-1.5, 1.4, 5.0, .3, .15)), haze=.10, seed=23)),
    'City': (city, dict(cam=(-.35, -.05), zoom=.64, floor=-1.35, lamps=((-1.5, 1.8, 2.9, 1.0, .06), (1.6, .8, 4.6, .4, .15)), haze=.13, seed=31)),
}
LIGHT = [(0, '#6fa9dc'), (.16, '#8fc0e9'), (.34, '#b4d9f5'), (.55, '#d3ebfb'), (.76, '#ecf7fe'), (1, '#ffffff')]
DARK = [(0, '#010714'), (.12, '#04173a'), (.30, '#083a7e'), (.52, '#1574c8'), (.74, '#62bdf3'), (.90, '#c6ecff'), (1, '#ffffff')]


def ramp(t, stops):
    xs = [s for s, _ in stops]
    return np.stack([np.interp(t, xs, [int(c[i:i + 2], 16) for _, c in stops]) for i in (1, 3, 5)], -1)


def blur(a, r):
    """soft spread of a picture of numbers, done small"""
    h, w = a.shape
    k = max(1, int(r / 6))
    im = Image.fromarray(a.astype('float32'), 'F').resize((w // k, h // k), Image.BOX)
    # Pillow has no blur for floats: three box blurs by running sums
    b, n = np.asarray(im), max(1, round(r / k * 1.0))
    for axis in (0, 1, 0, 1, 0, 1):
        p = np.pad(b, [(n + 1, n) if i == axis else (0, 0) for i in (0, 1)], 'edge').cumsum(axis)
        hi, lo = [slice(None)] * 2, [slice(None)] * 2
        hi[axis], lo[axis] = slice(2 * n + 1, None), slice(None, -(2 * n + 1))
        b = (p[tuple(hi)] - p[tuple(lo)]) / (2 * n + 1)
    return np.asarray(Image.fromarray(b.astype('float32'), 'F').resize((w, h), Image.BICUBIC))


def render(name, W, H, samples, exe):
    draw, o = SCENES[name]
    with tempfile.NamedTemporaryFile(suffix='.raw') as f:
        (np.asarray(picture(draw)).astype('float32') / 255).tofile(f)
        f.flush()
        args = [exe, f.name, N, W, H, samples, *o['cam'], o['zoom'], o['floor'], len(o['lamps']), *sum(map(list, o['lamps']), []), o['haze'], o['seed']]
        out = subprocess.run([str(a) for a in args], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(out, 'float32').reshape(H, W, 4)


def grade(a, dark, seed):
    H, W = a.shape[:2]
    haze, ground, hole, wall = (a[..., i] for i in range(4))
    haze = blur(haze, W * .0012)
    glow = blur(hole + ground * .25, W * .012) * .30 + blur(hole + ground * .3, W * .05) * .42
    if dark:
        v = .035 + haze * .80 + ground * .30 + hole * .62 + wall * .10 + glow * .55
    else:
        v = .06 + haze * 1.02 + ground * .30 + hole * .62 + wall * .16 + glow * .42
    v = np.where(v < .7, v, .7 + .3 * np.tanh((v - .7) / .3))   # bright parts run out softly
    y, x = np.mgrid[0:H, 0:W]
    v *= 1 - (.42 if dark else .22) * (((x / W - .5) * 1.25) ** 2 + ((y / H - .5) * 1.15) ** 2)
    rgb = ramp(v, DARK if dark else LIGHT)
    rnd = np.random.default_rng(seed)
    # specks of dust in the light
    dust = np.zeros((H, W), 'float32')
    for _ in range(150):
        px, py, r = rnd.uniform(0, W), rnd.uniform(0, H), W / 2560 * rnd.choice((2, 3, 5, 9), p=(.45, .3, .18, .07))
        y0, y1, x0, x1 = int(max(0, py - r - 2)), int(min(H, py + r + 3)), int(max(0, px - r - 2)), int(min(W, px + r + 3))
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dust[y0:y1, x0:x1] += np.clip(r + .5 - np.hypot(xx - px, yy - py), 0, 1) * rnd.uniform(.15, .6) / (1 + r * .28)
    rgb += (255 - rgb) * (dust * np.clip(haze * 1.6, 0, 1))[..., None]
    rgb += rnd.normal(0, .8, rgb.shape)   # keeps the soft ramps free of steps
    return Image.fromarray(np.clip(rgb + .5, 0, 255).astype('uint8'))


if __name__ == '__main__':
    args = sys.argv[1:]
    draft = args[args.index('--draft') + 1] if '--draft' in args else None
    if draft:
        del args[args.index('--draft'):args.index('--draft') + 2]
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['g++', '-O3', '-ffast-math', '-march=native', '-pthread', '-o', t + '/light', HERE + '/light.cpp'], check=True)
        for name in args or SCENES:
            seed = SCENES[name][1]['seed']
            a = render(name, *((960, 600, 12) if draft else (2560, 1600, 48)), t + '/light')
            if draft:
                for dark in (0, 1):
                    grade(a, dark, seed).save('%s/%s%d.png' % (draft, name, dark))
                continue
            d = HERE + '/../files/usr/share/wallpapers/Meridian%s/' % name
            for dark in (0, 1):
                os.makedirs(d + 'contents/images' + '_dark' * dark, exist_ok=True)
                im = grade(a, dark, seed)
                im.save(d + 'contents/images%s/2560x1600.jpg' % ('_dark' * dark), quality=93, subsampling=0)
                if not dark:
                    im.resize((400, 250), Image.LANCZOS).save(d + 'contents/screenshot.png', optimize=True)
            with open(d + 'metadata.json', 'w') as f:
                f.write('{\n "KPlugin": {\n  "Authors": [\n   {\n    "Name": "Meridian OS"\n   }\n  ],\n  "Id": "Meridian%s",\n  "Name": "%s",\n  "License": "CC-BY-SA-4.0"\n }\n}\n' % (name, {'Comb': 'Honeycomb', 'City': 'Skyline'}.get(name, name)))
            print(name)
