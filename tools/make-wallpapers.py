#!/usr/bin/python3
"""Draws the wallpapers of the 11 and Ubuntu styles through Chromium (Playwright for Node). Run by hand after a change. Original artwork.
make-wallpapers.py --vines FILE: the tendrils, flowers and rings of the 7 wallpaper, on nothing (used by make-themes.py)"""
import base64, json, math, os, random, subprocess, sys, tempfile
from PIL import Image
import numpy as np

SHARE = os.path.dirname(os.path.abspath(__file__)) + '/../files/usr/share/'
W, H = 2560, 1600


def bloom():
    """sheets of blue silk folding out of one point, all turning the same way"""
    defs, body = '', ''
    cx, cy = 1290, 1000
    rnd = random.Random(5)

    def sheet(i, t, l, w, curl, tone, dark=0):
        """a sheet pointing up, bent sideways by curl, with a fold down its length"""
        nonlocal defs, body
        tip = (curl * l * .55, -l)
        left = 'M0 60C%g %g %g %g %g %g' % (-w * .9, -l * .10, -w * 1.05 + tip[0] * .1, -l * .70, tip[0] - w * .10, tip[1] + l * .02)
        edge = 'C%g %g %g %g %g %g' % (tip[0] + w * .45, tip[1] - l * .06, tip[0] + w * .95, tip[1] + l * .10, tip[0] + w * .80, tip[1] + l * .30)
        right = 'C%g %g %g %g 0 60Z' % (tip[0] + w * .62, -l * .42, w * .55, -l * .12)
        fold = 'M0 60C%g %g %g %g %g %g' % (-w * .15, -l * .25, w * .05 + tip[0] * .2, -l * .72, tip[0] + w * .32, tip[1] + l * .0)
        c = lambda a, b_: 'rgb(%d,%d,%d)' % tuple(round(x + (y - x) * tone) for x, y in zip(a, b_))
        defs += '<linearGradient id="a%s" gradientUnits="userSpaceOnUse" x1="0" y1="40" x2="%g" y2="%g"><stop offset="0" stop-color="#020b52"/><stop offset=".30" stop-color="%s"/><stop offset=".66" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (
            i, tip[0] * .8, -l, c((4, 28, 140), (10, 62, 205)), c((14, 92, 232), (56, 164, 255)), c((92, 186, 255), (206, 240, 255)))
        defs += '<linearGradient id="b%s" gradientUnits="userSpaceOnUse" x1="%g" y1="%g" x2="%g" y2="%g"><stop offset="0" stop-color="#010a4e" stop-opacity=".9"/><stop offset=".55" stop-color="#0b3cc8" stop-opacity=".25"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>' % (i, tip[0] * .5 + w * .05, -l * .5, tip[0] * .5 + w * .85, -l * .42)
        shape = left + edge + right
        body += '<g transform="translate(%g %g) rotate(%g)"><path d="%s" fill="url(#a%s)" style="filter:drop-shadow(-6px 0 26px rgba(1,8,70,.72))"/>' % (cx, cy, t, shape, i)
        body += '<path d="%s%s%s" fill="url(#b%s)"/>' % (fold, 'C%g %g %g %g %g %g' % (tip[0] + w * .6, tip[1] - l * .01, tip[0] + w * .9, tip[1] + l * .14, tip[0] + w * .80, tip[1] + l * .30), right, i)
        body += '<path d="%s" fill="none" stroke="#e8f8ff" stroke-opacity=".55" stroke-width="7" style="filter:blur(5px)"/><path d="%s" fill="none" stroke="#f2fbff" stroke-opacity=".85" stroke-width="2"/></g>' % (left + edge, left + edge)
    for ring, (n, l, w, a0, a1) in enumerate(((11, 830, 290, -108, 96), (9, 680, 255, -92, 84), (7, 500, 210, -78, 70), (5, 330, 150, -62, 52))):
        for i in range(n):
            t = a0 + (a1 - a0) * i / (n - 1)
            k = 1 - abs(t + 6) / 260
            sheet('%d_%d' % (ring, i), t, l * k * rnd.uniform(.93, 1.06), w * rnd.uniform(.9, 1.1), .42 + .10 * math.sin(i), max(0, min(1, .72 - ring * .2 + rnd.uniform(-.22, .22))))
    back = '<radialGradient id="b" gradientUnits="userSpaceOnUse" cx="1290" cy="760" r="1500"><stop offset="0" stop-color="#eaf6ff"/><stop offset=".45" stop-color="#bcdcf5"/><stop offset="1" stop-color="#86b2dd"/></radialGradient>'
    return '<defs>%s%s</defs><rect width="2560" height="1600" fill="url(#b)"/>%s' % (back, defs, body)


def beams():
    """light falling through the wave in a dark blue room"""
    data = base64.b64encode(open(SHARE + 'plymouth/themes/meridian/logo.png', 'rb').read()).decode()
    rnd = random.Random(12)
    cx, cy = 1720, 760
    body = '<defs><radialGradient id="b" gradientUnits="userSpaceOnUse" cx="%d" cy="%d" r="1750"><stop offset="0" stop-color="#1f8fe0"/><stop offset=".22" stop-color="#0a5aa8"/><stop offset=".55" stop-color="#052a5c"/><stop offset="1" stop-color="#010a1e"/></radialGradient>' % (cx, cy)
    body += '<radialGradient id="g"><stop offset="0" stop-color="#d8f6ff" stop-opacity=".95"/><stop offset=".35" stop-color="#4cc0ff" stop-opacity=".5"/><stop offset="1" stop-color="#1a84e0" stop-opacity="0"/></radialGradient>'
    body += '<radialGradient id="r" gradientUnits="userSpaceOnUse" cx="%d" cy="%d" r="1900"><stop offset="0" stop-color="#bdeaff" stop-opacity=".75"/><stop offset=".3" stop-color="#46aef5" stop-opacity=".34"/><stop offset="1" stop-color="#1668c0" stop-opacity="0"/></radialGradient>' % (cx, cy)
    body += '<filter id="white"><feColorMatrix values=".10 0 0 0 .78  0 .22 0 0 .82  0 0 .1 0 .95  0 0 0 1 0"/></filter></defs><rect width="2560" height="1600" fill="url(#b)"/>'
    body += '<g style="mix-blend-mode:screen">'
    for base in (188, 172, 156, 201, 214, 140):   # broad sheets of light to the left, narrower ones around
        for i in range(5):
            a = math.radians(base + rnd.uniform(-7, 7))
            half = math.radians(rnd.uniform(.8, 4.4))
            far = 2400
            pts = [(cx + far * math.cos(a + s * half), cy + far * math.sin(a + s * half)) for s in (-1, 1)]
            off = rnd.uniform(-60, 60)
            body += '<path d="M%g %gL%g %gL%g %gL%g %gz" fill="url(#r)" opacity="%.2f" style="filter:blur(%dpx)"/>' % (cx - 130, cy + off - 34, *pts[1], *pts[0], cx - 130, cy + off + 34, rnd.uniform(.16, .5), rnd.choice((4, 14, 26)))
    for i in range(16):
        a, half = math.radians(rnd.uniform(-75, 75)), math.radians(rnd.uniform(.5, 2.4))
        pts = [(cx + 1500 * math.cos(a + s * half), cy + 1500 * math.sin(a + s * half)) for s in (-1, 1)]
        body += '<path d="M%d %dL%g %gL%g %gz" fill="url(#r)" opacity="%.2f" style="filter:blur(16px)"/>' % (cx, cy, *pts[0], *pts[1], rnd.uniform(.1, .32))
    body += '<ellipse cx="%d" cy="%d" rx="640" ry="520" fill="url(#g)" opacity=".62"/></g>' % (cx, cy)
    k = 640
    image = '<image href="data:image/png;base64,%s" x="%g" y="%g" width="%d" height="%d" filter="url(#white)"' % (data, cx - k / 2, cy - k / 2, k, k)
    body += '<g style="filter:blur(34px);mix-blend-mode:screen">%s opacity=".9"/></g><g style="filter:drop-shadow(0 0 12px #aee8ff)">%s/></g>' % (image, image)
    return body


def hills():
    """rolling hills in the late light"""
    defs = '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f8fd2"/><stop offset=".30" stop-color="#9fd0ea"/><stop offset=".46" stop-color="#f6ecd0"/><stop offset="1" stop-color="#f6ecd0"/></linearGradient>'
    defs += '<radialGradient id="sun" gradientUnits="userSpaceOnUse" cx="1980" cy="600" r="1300"><stop offset="0" stop-color="#fff7d6" stop-opacity=".95"/><stop offset=".35" stop-color="#ffe9a8" stop-opacity=".45"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>'
    body = '<rect width="2560" height="1600" fill="url(#sky)"/><rect width="2560" height="1600" fill="url(#sun)"/>'
    rnd = random.Random(21)
    tones = (('#86a9c4', '#b9cbd0'), ('#5f8fae', '#a8c3b4'), ('#4b8a86', '#a9c786'), ('#3c8462', '#b9cf6a'), ('#2f7a44', '#c6d455'), ('#25703a', '#e0d24e'), ('#1b6236', '#d2c33e'), ('#12502f', '#a8b434'))
    for i, (dark, light) in enumerate(tones):
        y0, amp = 690 + i * 108 + 6 * i * i / 3, 52 + i * 13
        ph, f = rnd.uniform(0, 6.28), 620 + 70 * i
        edge = lambda x: y0 + amp * math.sin(x / f + ph) + amp * .42 * math.sin(x / (f * .43) + ph * 2.1)
        pts = ' '.join('L%d %.1f' % (x, edge(x)) for x in range(-40, 2620, 20))
        defs += '<linearGradient id="h%d" gradientUnits="userSpaceOnUse" x1="0" y1="%d" x2="2560" y2="%d"><stop offset="0" stop-color="%s"/><stop offset=".55" stop-color="%s" stop-opacity=".96"/><stop offset=".84" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient><clipPath id="c%d"><path d="M-40 1700 %s L2600 1700Z"/></clipPath>' % (i, y0 + 200, y0 - 40, dark, dark, light, light, i, pts)
        body += '<path d="M-40 1700 %s L2600 1700Z" fill="url(#h%d)" style="filter:drop-shadow(0 -8px 24px rgba(20,50,40,.20))"/><g clip-path="url(#c%d)">' % (pts, i, i)
        for k, (deep, o) in enumerate(((60, .55), (150, .34), (290, .20))):   # light lies on the top of each hill and fades down its side
            under = ' '.join('L%d %.1f' % (x, edge(x) + deep * (.55 + .45 * math.sin(x / (f * .7) + ph + k))) for x in range(2600, -60, -20))
            body += '<path d="M-40 %.1f %s %s Z" fill="%s" opacity="%.2f" style="filter:blur(%dpx)"/>' % (edge(-40), pts, under, light, o, 14 + 14 * k)
        body += '<path d="M-40 %.1f %s" fill="none" stroke="#fff6c8" stroke-opacity=".5" stroke-width="7" style="filter:blur(5px)"/></g>' % (edge(-40), pts)
    return '<defs>%s</defs>%s<rect width="2560" height="1600" fill="url(#sun)" opacity=".35" style="mix-blend-mode:screen"/>' % (defs, body)


def aubergine():
    """the wave as rings of a landscape, from aubergine to orange"""
    logo = Image.open(SHARE + 'plymouth/themes/meridian/logo.png').convert('RGBA')
    logo = logo.crop(logo.getbbox())
    flat = np.zeros((logo.height, logo.width, 4), np.uint8)
    flat[..., :3] = 255
    c = np.array(logo).astype(int)   # its three bands, one brighter than the other
    bands = [np.abs(c[..., :3] - np.array(q)).sum(-1) for q in ((139, 92, 246), (59, 130, 246), (53, 207, 245))]
    flat[..., 3] = c[..., 3] * np.array([1, .62, .34])[np.argmin(bands, 0)]
    f = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
    Image.fromarray(flat).save(f.name)
    data = base64.b64encode(open(f.name, 'rb').read()).decode()
    body = '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2c0a26"/><stop offset=".42" stop-color="#77164f"/><stop offset=".74" stop-color="#c6323f"/><stop offset="1" stop-color="#f0702c"/></linearGradient>'
    body += '<linearGradient id="h" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a0c30"/><stop offset="1" stop-color="#e95420"/></linearGradient></defs><rect width="2560" height="1600" fill="url(#b)"/>'
    for i in range(9):   # ridges
        y = 520 + i * 135
        a, p = 120 - i * 5, i * .9
        pts = ' '.join('L%d %.1f' % (x, y + a * math.sin(x / 520 + p) + 44 * math.sin(x / 210 + 2 * p)) for x in range(0, 2600, 20))
        body += '<path d="M0 1600 %s L2560 1600Z" fill="url(#h)" fill-opacity="%.2f" style="filter:drop-shadow(0 -10px 26px rgba(38,4,30,.35))"/>' % (pts, .16 + i * .035)
    k = 900
    body += '<image href="data:image/png;base64,%s" x="830" y="370" width="%d" height="%d" opacity=".17"/>' % (data, k, k * logo.height / logo.width)
    os.unlink(f.name)
    return body


def vines():
    rnd = random.Random(11)
    out, defs = [], ''

    def sweep(d, box, w, stops, glow=0, colour='#ffffff'):
        """a line of light that comes and goes along box (x1, y1, x2, y2)"""
        nonlocal defs
        k = 'l%d' % len(out)
        defs += '<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%g" y1="%g" x2="%g" y2="%g">%s</linearGradient>' % ((k,) + box + (''.join('<stop offset="%g" stop-color="%s" stop-opacity="%g"/>' % (o, colour, a) for o, a in stops),))
        if glow:
            out.append('<path d="%s" fill="none" stroke="url(#%s)" stroke-width="%g" opacity=".55" style="filter:blur(%gpx)"/>' % (d, k, w * 3.2, glow))
        out.append('<path d="%s" fill="none" stroke="url(#%s)" stroke-width="%g" stroke-linecap="round"/>' % (d, k, w))

    def bubble(x, y, q, o):
        out.append('<circle cx="%g" cy="%g" r="%g" fill="url(#bub)" opacity="%g"/><circle cx="%g" cy="%g" r="%g" fill="none" stroke="#fff" stroke-width="2.5" opacity="%g"/>' % (x, y, q, o, x, y, q, o * .8))

    for q in ((610, 1590, 205, .42), (470, 1660, 150, .28), (560, 985, 84, .20), (640, 930, 56, .16), (452, 1140, 34, .34), (375, 1215, 60, .20), (300, 1330, 26, .3), (905, 1330, 20, .28)):
        bubble(*q)
    # out of the bright corner
    sweep('M-30 1530C280 1330 520 1260 770 1130S1120 900 1320 860', (-30, 1530, 1320, 860), 6, [(0, .95), (.35, .75), (.7, .35), (1, 0)], 6)
    sweep('M60 1620C330 1190 640 1030 860 950S1060 905 1180 900', (60, 1620, 1180, 900), 4.5, [(0, .7), (.4, .85), (.8, .3), (1, 0)], 5)
    sweep('M130 1620C180 1420 470 1130 690 900S1010 500 1030 190', (130, 1620, 1030, 190), 4, [(0, .5), (.4, .7), (.75, .35), (1, 0)], 5)
    sweep('M90 1620C300 1330 560 1060 740 850S900 640 960 470', (90, 1620, 960, 470), 2.5, [(0, .3), (.5, .5), (1, 0)], 3)
    sweep('M240 1620C230 1520 260 1460 320 1400', (240, 1620, 320, 1400), 2.5, [(0, .5), (1, 0)], 3)
    sweep('M150 1600C420 1500 700 1560 980 1545S1700 1500 2360 1080', (150, 1600, 2360, 1080), 9, [(0, .1), (.3, .42), (.7, .30), (1, 0)], 9, '#bfe9ff')
    sweep('M430 1530C760 1680 1010 1440 1480 1424 1700 1418 1830 1500 1930 1640', (430, 1530, 1930, 1640), 9, [(0, .12), (.45, .55), (.75, 1), (1, .95)], 12)
    sweep('M1470 1000C1650 960 1840 880 2010 720', (1470, 1000, 2010, 720), 3, [(0, .5), (.6, .28), (1, 0)], 4)
    sweep('M1480 640C1540 560 1590 480 1625 420', (1480, 640, 1625, 420), 3, [(0, .4), (1, 0)], 3)
    sweep('M2340 230Q2430 110 2580 20', (2340, 230, 2580, 20), 4, [(0, 0), (.6, .5), (1, .4)], 6)
    # the green tendril with its sprig
    sweep('M170 1620C290 1330 560 1190 900 1200 1000 1204 1100 1212 1180 1222', (170, 1620, 1180, 1222), 5.5, [(0, .95), (.55, .95), (.8, .45), (1, 0)], 5, '#8fdc2a')

    def leaf(x, y, t, size, c='#a5e63c', o=.95):
        out.append('<g transform="translate(%.1f %.1f) rotate(%.1f)" opacity="%.2f"><path d="M0 0C%g %g %g %g %g 0C%g %g %g %g 0 0Z" fill="%s"/><path d="M0 0H%g" stroke="#fff" stroke-opacity=".7" stroke-width="1.5"/></g>' % (x, y, t, o, size * .25, -size * .36, size * .7, -size * .3, size, size * .7, size * .16, size * .25, size * .26, c, size * .9))
    for t, q in ((-112, 34), (-68, 40), (-30, 30), (62, 36), (104, 40), (146, 26)):
        leaf(706, 1213, t, q)
    for t, q in ((-125, 22), (-60, 24), (70, 20)):
        leaf(560, 1252, t, q, o=.75)
    for x, y, t, q in ((742, 842, -100, 30), (742, 842, -20, 26), (742, 842, 150, 20), (900, 640, -120, 20), (900, 640, -15, 18)):
        leaf(x, y, t, q, '#e4fbff', .75)
    for i in range(13):   # a net of dots running out under the wave
        for j in range(8):
            k = (1 - abs(i - 6) / 8) * (1 - j / 9)
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" opacity="%.2f"/>' % (900 + i * 22 + j * 5, 1030 + j * 15 + 14 * math.sin(i / 3), 1.2 + 4.6 * k, .15 + .5 * k))

    # around the wave: rings, hexagons, small flowers, grass and a butterfly
    ring = lambda x, y, r_, w, o: out.append('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="#fff" stroke-width="%g" opacity="%g"/>' % (x, y, r_, w, o))
    ring(1500, 850, 92, 15, .34), ring(1500, 850, 66, 4, .5), ring(1085, 690, 128, 5, .30), ring(1585, 770, 34, 6, .45), ring(1010, 900, 26, 5, .4)

    def hexagon(x, y, q, o, line=False):
        pts = ' '.join('%.1f,%.1f' % (x + q * math.cos(k * math.pi / 3), y + q * math.sin(k * math.pi / 3)) for k in range(6))
        out.append('<polygon points="%s" fill="%s" stroke="#e9fbff" stroke-width="%d" opacity="%g"/>' % (pts, 'none' if line else '#e2f8ff', 4 if line else 0, o))
    for q in ((1488, 640, 30, .62), (1446, 676, 18, .5), (1424, 706, 11, .42), (1530, 688, 15, .5, True), (1545, 610, 12, .4)):
        hexagon(*q)

    def flower(x, y, q, o):
        for k in range(4):
            out.append('<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="#fff" opacity="%g" transform="rotate(%d %g %g)"/>' % (x, y - q * .62, q * .17, q * .42, o, 90 * k, x, y))
        out.append('<circle cx="%g" cy="%g" r="%g" fill="#fff6b0" opacity="%g"/>' % (x, y, q * .15, o))
    for q in ((1180, 1112, 36, .95), (1108, 1078, 24, .8), (1262, 1092, 22, .75), (1040, 1030, 17, .6), (1330, 1050, 18, .6), (1700, 960, 20, .5), (860, 760, 18, .45)):
        flower(*q)
    for k in range(46):   # grass
        x = 1010 + k * 8.4 + rnd.uniform(-4, 4)
        h, lean = rnd.uniform(34, 104) * (1 - abs(k - 23) / 40), rnd.uniform(-26, 30)
        y = 1070 - 26 * math.sin((k / 45) * math.pi) + 26
        out.append('<path d="M%.1f %.1fQ%.1f %.1f %.1f %.1fQ%.1f %.1f %.1f %.1fZ" fill="#d8fbe9" opacity=".50"/>' % (x - 2.6, y, x - 1, y - h * .6, x + lean, y - h, x + 3, y - h * .55, x + 2.6, y))
    out.append('<g transform="translate(1618 668) rotate(24) scale(1.25)" fill="#fff" opacity=".95"><path d="M0 0C-8-26-34-34-36-18-38-4-18 4 0 2zM0 0C8-26 34-34 36-18 38-4 18 4 0 2z"/><path d="M0 2C-18 4-24 16-16 22-8 26-2 14 0 6zM0 2C18 4 24 16 16 22 8 26 2 14 0 6z" opacity=".8"/><rect x="-1.600" y="-8" width="3.200" height="24" rx="1.600" fill="#bfe8ff"/></g>')
    # a bird on the lowest band of the wave
    out.append('<g transform="translate(1168 902) rotate(-10) scale(1.05)"><path d="M52-6l15 4-15 5C44 16 24 22 4 18L-42 34-26 14-50 12-18 2C-6-10 18-16 34-15 44-15 50-12 52-6z" fill="#fff"/>'
               '<path d="M22-2C10-34-14-58-46-66-40-40-32-18-8 6 4 12 16 8 22-2z" fill="#eafaff"/><path d="M16-4C6-26-12-44-34-54M8 0C-4-16-18-30-34-40M0 3C-10-8-18-16-28-24" fill="none" stroke="#7fb8e8" stroke-width="2.400" stroke-linecap="round"/>'
               '<path d="M26-6C30-30 22-50 4-66-2-48 0-26 10-8z" fill="#cfeeff" opacity=".9"/><circle cx="42" cy="-6" r="2.600" fill="#234a80"/></g>')
    for _ in range(80):   # specks of light, most of them in the corner
        x, y = abs(rnd.gauss(0, 700)), 1600 - abs(rnd.gauss(0, 430))
        out.append('<circle cx="%.0f" cy="%.0f" r="%.1f" fill="#fff" opacity="%.2f"/>' % (x, y, rnd.uniform(1.2, 4.2), rnd.uniform(.2, .7)))
    return '<defs><radialGradient id="bub"><stop offset=".55" stop-color="#fff" stop-opacity=".18"/><stop offset="1" stop-color="#fff" stop-opacity=".6"/></radialGradient>%s</defs>%s' % (defs, ''.join(out))


tmp = tempfile.mkdtemp()
only = sys.argv[1:2] == ['--vines']
made = {'v': ('', vines())} if only else {'11': ('Meridian 11', bloom()), '10': ('Meridian 10', beams()), 'mac': ('Meridian Hills', hills()), 'ubuntu': ('Meridian Ubuntu', aubergine())}
for n, (_, b) in made.items():
    with open('%s/%s.html' % (tmp, n), 'w') as f:
        f.write('<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1600">%s</svg>' % b)
with open(tmp + '/run.js', 'w') as f:
    f.write('''const {chromium} = require('playwright');
(async () => { const b = await chromium.launch(), p = await b.newPage({viewport: {width: 2560, height: 1600}});
for (const n of process.argv.slice(3)) { await p.goto('file://' + process.argv[2] + '/' + n + '.html'); await p.screenshot({path: process.argv[2] + '/' + n + '.png', omitBackground: true}); }
await b.close(); })();''')
subprocess.run(['node', tmp + '/run.js', tmp] + list(made), check=True)
if only:
    os.replace(tmp + '/v.png', sys.argv[2])
    sys.exit()
for n, (title, _) in made.items():
    d = SHARE + 'wallpapers/Meridian%s/' % n
    os.makedirs(d + 'contents/images', exist_ok=True)
    a = np.array(Image.open('%s/%s.png' % (tmp, n)).convert('RGB')).astype(np.float32)
    a += np.random.default_rng(3).normal(0, .7, a.shape[:2] + (1,))   # else soft colours show steps
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im.save(d + 'contents/images/2560x1600.jpg', quality=93, subsampling=0)
    im.resize((400, 250), Image.LANCZOS).save(d + 'contents/screenshot.png', optimize=True)
    with open(d + 'metadata.json', 'w') as f:
        json.dump({'KPlugin': {'Authors': [{'Name': 'Meridian OS'}], 'Id': 'Meridian' + n, 'Name': title, 'License': 'CC-BY-SA-4.0'}}, f)
