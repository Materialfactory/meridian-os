#!/usr/bin/python3
"""Draws the wallpapers of Meridian OS 3.0: mountains behind mountains, with mist between them.
  python3 tools/make-mountain-wallpapers.py              into files/usr/share/wallpapers, for 16:9 and 16:10
  python3 tools/make-mountain-wallpapers.py OUTDIR W H   only the pictures, 16:9"""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/../files/usr/share/wallpapers/'
OUT, W, H = (sys.argv[1] + '/', int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (None, 3840, 2160)
rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
xs, ys = np.linspace(0, 16 / 9, W, dtype=np.float32), np.linspace(0, 1, H, dtype=np.float32)


def noise(x, seed, first, octaves, rough=.5):
    """a jagged line: ever smaller corners on top of larger ones"""
    r, y, a = np.random.default_rng(seed), np.zeros_like(x), 1.0
    for o in range(octaves):
        n = first * 2 ** o
        p = r.uniform(-1, 1, int(n * 2) + 3)
        y += a * np.interp(x * n + r.uniform(), np.arange(len(p)), p)
        a *= rough
    return y


def sky(stops):
    at = [s[0] for s in stops]
    c = np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(ys, at, c[:, i]) for i in range(3)], 1)[:, None, :].repeat(W, 1).astype(np.float32)


def ball(im, x, y, r, c, halo, strong, far):
    d = np.hypot(xs[None] - x, ys[:, None] - y)
    for i in range(3):
        im[..., i] += np.exp(-np.maximum(d - r, 0) / far) * strong * rgb(halo)[i]
    k = np.clip((r - d) * H + .5, 0, 1)[..., None]
    im *= 1 - k
    im += rgb(c) * k


def ridge(im, base, high, seed, first, top, foot, mist, peaks=(), light=None, side=1, snow=None):
    """one row of mountains; it is lit from one side, and gets paler towards its foot"""
    line = base - high * (.55 + .45 * noise(xs, seed, first, 8, .52))
    for px, ph, pw in peaks:   # the large ones
        shape = ph * (1 - np.abs(xs - px) / pw) + .013 * noise(xs, seed + 7, 9, 6, .6)
        line = np.minimum(line, base - shape)
    down = ys[:, None] - line[None]
    inside = np.clip(down * H + .5, 0, 1)
    deep = np.clip(down / mist, 0, 1)[..., None] ** 1.25
    c = rgb(top) * (1 - deep) + rgb(foot) * deep
    if light is not None:   # facets: the light falls on what looks to its side
        rough = noise((xs[None] + down * .55 * side).ravel(), seed + 3, 7, 6, .62).reshape(H, W)
        slope = np.gradient(line) * W * .56
        smooth = np.convolve(slope, np.ones(W // 60) / (W // 60), 'same')
        lit = np.clip(.5 - side * smooth[None] * .55 + rough * .42, 0, 1) * np.exp(-np.clip(down, 0, 1) / (mist * .55))
        c = c + (rgb(light) - c) * (lit * .62)[..., None]
        if snow is not None:
            edge = .055 + .035 * noise(xs, seed + 5, 16, 5, .6)[None]
            tall = np.clip((base - line - high) / .16, 0, 1)[None]
            s = np.clip((edge * tall * 1.6 - down) * 60 + rough * .8, 0, 1) * tall
            shade = rgb(snow) * .55 + rgb(top) * .45   # in the shadow it has the colour of the rock
            c = c + (shade + (rgb(snow) - shade) * lit[..., None] - c) * s[..., None]
    im *= 1 - inside[..., None]
    im += c * inside[..., None]


def stars(im, n, seed, low):
    r = np.random.default_rng(seed)
    for x, y, b in zip(r.uniform(0, W - 3, n), r.uniform(0, 1, n) ** 1.4 * low * H, r.uniform(0, 1, n) ** 3):
        x, y, s = int(x), int(y), max(1, round(H / 1080 * (1 + (b > .7))))
        im[y:y + s, x:x + s] += .16 + .8 * b


def aurora(im, seed):
    for k, (c, y0, a) in enumerate((('#28e0a4', .50, .62), ('#2fb6f2', .42, .46), ('#8a5cf6', .33, .40))):
        line = y0 + .07 * np.sin(xs * (2.2 + k * .7) + k * 1.9) + .03 * np.sin(xs * 6.1 + k)
        rays = .62 + .38 * noise(xs, seed + k, 14, 5, .6)
        up = line[None] - ys[:, None]
        k2 = np.where(up > 0, np.exp(-up / .17), np.exp(up / .018)) * rays[None] * a
        im += k2[..., None] * rgb(c)


def done(im, name):
    im = im + np.random.default_rng(1).normal(0, .0045, im.shape[:2])[..., None]   # fine grain, so that nothing shows steps
    im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8))
    if OUT:
        return im.save(OUT + name + '.png')
    d = HERE + 'Meridian' + name + '/'
    os.makedirs(d + 'contents/images', exist_ok=True)
    im.save(d + 'contents/images/3840x2160.jpg', quality=88, subsampling=0, optimize=True)
    side = (W - H * 16 // 10) // 2
    im = im.crop((side, 0, W - side, H)).resize((2560, 1600), Image.LANCZOS)
    im.save(d + 'contents/images/2560x1600.jpg', quality=90, subsampling=0, optimize=True)
    im.resize((1280, 800), Image.LANCZOS).save(d + 'contents/images/1280x800.jpg', quality=90, subsampling=0, optimize=True)   # for the start menu
    im.resize((400, 250), Image.LANCZOS).save(d + 'contents/screenshot.png', optimize=True)
    title = ''.join(' ' + c if c.isupper() else c for c in name).strip()
    with open(d + 'metadata.json', 'w') as f:
        json.dump({'KPlugin': {'Id': 'Meridian' + name, 'Name': title, 'Authors': [{'Name': 'Meridian OS'}], 'License': 'CC-BY-SA-4.0'}}, f)


def night():
    im = sky(((0, '#050a18'), (.45, '#0d1f4a'), (.8, '#2b56b0')))
    stars(im, 420, 4, .55)
    ball(im, 1.13, .235, .052, '#f7faff', '#6fa4ff', .42, .13)
    ridge(im, .70, .05, 11, 3, '#24489a', '#4a78cf', .22, light='#5d8de6')
    ridge(im, .80, .05, 5, 3, '#1c3d92', '#3563c4', .40, ((.80, .50, .40), (1.22, .36, .34)), light='#6f9df5', snow='#dbe8ff')
    ridge(im, .88, .07, 23, 4, '#122a66', '#1d3f92', .22, light='#2d55b4')
    ridge(im, 1.0, .10, 31, 5, '#081430', '#0a1a3e', .2)
    done(im, 'Summit')


def dawn():
    im = sky(((0, '#27346f'), (.32, '#7d5f9e'), (.55, '#f0908a'), (.74, '#ffd39a')))
    ball(im, .60, .53, .06, '#fff3d6', '#ffb469', .5, .16)
    ridge(im, .72, .05, 41, 3, '#a56f9c', '#f3ab95', .2, light='#ffbf9e', side=-1)
    ridge(im, .82, .05, 47, 3, '#6b4c88', '#c98294', .36, ((1.16, .47, .38), (.76, .30, .30)), light='#ffb48c', side=-1, snow='#ffe3d3')
    ridge(im, .90, .07, 53, 4, '#46366f', '#80568a', .24, light='#b06f8f', side=-1)
    ridge(im, 1.0, .10, 59, 5, '#1f1c42', '#2d2550', .2)
    done(im, 'FirstLight')


def north():
    im = sky(((0, '#03070f'), (.5, '#07203a'), (.85, '#0f4558')))
    stars(im, 520, 9, .6)
    aurora(im, 70)
    ridge(im, .78, .05, 61, 3, '#0d3345', '#175a66', .3, ((.52, .30, .30), (1.42, .33, .33)), light='#2a8c8e', snow='#b9f3e4')
    ridge(im, .88, .06, 67, 4, '#082231', '#0d3a48', .22, light='#155361')
    ridge(im, 1.0, .10, 71, 5, '#030c14', '#05141f', .2)
    done(im, 'NorthernLights')


def day():
    im = sky(((0, '#4d9bf0'), (.45, '#a5d2fb'), (.75, '#eef7ff')))
    ball(im, 1.28, .22, .05, '#ffffff', '#ffffff', .32, .14)
    ridge(im, .72, .05, 81, 3, '#9cc4ee', '#dcecfb', .2, light='#c8e0f8')
    ridge(im, .82, .05, 83, 3, '#5b8fd6', '#bcd9f6', .36, ((.74, .50, .40), (1.18, .35, .33)), light='#a9cbf3', snow='#ffffff')
    ridge(im, .91, .07, 89, 4, '#3a6fc0', '#8bb8ea', .24, light='#6b9ddd')
    ridge(im, 1.0, .09, 97, 5, '#1d4a96', '#2c62b8', .16)
    done(im, 'ClearDay')


for f in (night, dawn, north, day):
    f()
