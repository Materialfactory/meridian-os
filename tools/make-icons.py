#!/usr/bin/python3
"""Renders the icons of the 7 style (glossy, with depth) and of the 11 style (soft gradients) through Chromium (Playwright for Node). Run by hand after a change.
Original artwork in the style of the time. Everything is drawn on a grid of 256."""
import json, math, os, subprocess, sys, tempfile
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__)) + '/../files/usr/share/'
count = [0]


def g(stops, x1=0, y1=0, x2=0, y2=1, kind='linear', extra=''):
    """a gradient; gives (definition, reference)"""
    count[0] += 1
    n = 'g%d' % count[0]
    st = ''.join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (s + (1,) if len(s) == 2 else s) for s in stops)
    if kind == 'radial':
        return '<radialGradient id="%s" cx="%s" cy="%s" r="%s" %s>%s</radialGradient>' % (n, x1, y1, x2, extra, st), 'url(#%s)' % n
    return '<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s" %s>%s</linearGradient>' % (n, x1, y1, x2, y2, extra, st), 'url(#%s)' % n


class Art:
    def __init__(s):
        s.defs, s.body = '', ''

    def fill(s, *a, **k):
        d, ref = g(*a, **k)
        s.defs += d
        return ref

    def add(s, t):
        s.body += t
        return s

    def shadow(s, cx, cy, rx, ry, o=.45, blur=7):
        return s.add('<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="#0a1420" opacity="%g" style="filter:blur(%gpx)"/>' % (cx, cy, rx, ry, o, blur))

    def path(s, d, fill, stroke='none', w=0, o=1, more=''):
        return s.add('<path d="%s" fill="%s" stroke="%s" stroke-width="%g" opacity="%g" stroke-linejoin="round" stroke-linecap="round" %s/>' % (d, fill, stroke, w, o, more))

    def rect(s, x, y, w, h, r, fill, stroke='none', sw=0, o=1, more=''):
        return s.add('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" stroke-width="%g" opacity="%g" %s/>' % (x, y, w, h, r, fill, stroke, sw, o, more))

    def oval(s, cx, cy, rx, ry, fill, stroke='none', sw=0, o=1, more=''):
        return s.add('<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s" stroke="%s" stroke-width="%g" opacity="%g" %s/>' % (cx, cy, rx, ry, fill, stroke, sw, o, more))

    def group(s, more, make):
        s.body += '<g %s>' % more
        make(s)
        s.body += '</g>'
        return s

    def svg(s):
        return '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><defs>%s</defs>%s</svg>' % (s.defs, s.body)


LIFT = 'style="filter:drop-shadow(0 5px 5px rgba(8,18,32,.42))"'


def slab(a, x, y, w, h, r, stops, side='#5d6f80', deep=7, stroke='#44586b'):
    """a body with thickness, a lit rim and a soft reflection"""
    a.rect(x, y + deep, w, h, r, a.fill([(0, side), (1, '#26333f')]))
    a.rect(x, y, w, h, r, a.fill(stops, 0, 0, .35, 1), stroke, 1.5)
    a.rect(x + 3, y + 3, w - 6, h - 6, max(1, r - 3), 'none', a.fill([(0, '#fff', .95), (.4, '#fff', .25), (1, '#fff', .5)]), 3)
    return a


def glass(a, d, o=.6):
    return a.path(d, a.fill([(0, '#fff', o), (1, '#fff', .05)]))


# ------------------------------------------------------------------ the programs
def calculator():
    a = Art().shadow(128, 236, 84, 10)
    slab(a, 44, 14, 168, 212, 16, [(0, '#e9f3fb'), (.5, '#b8d0e6'), (1, '#86a8c8')], '#6888a6')
    a.rect(60, 30, 136, 50, 7, a.fill([(0, '#2c4a35'), (.12, '#bfe0b4'), (1, '#e9f8dd')]), '#4a6278', 2)
    a.add('<text x="186" y="69" font-family="DejaVu Sans Mono" font-size="38" font-weight="bold" text-anchor="end" fill="#24402b">1234</text>')
    glass(a, 'M61 32h134v14q-60 2-134 20z', .55)
    for j in range(4):
        for i in range(4):
            top, low = (('#ffb27a', '#d9541c') if i == 3 else ('#8fbfe8', '#2d6cae') if j == 3 else ('#ffffff', '#c9d6e2'))
            x, y = 60 + i * 35, 92 + j * 32
            a.rect(x, y + 3, 31, 25, 6, '#3f5870', o=.75)
            a.rect(x, y, 31, 25, 6, a.fill([(0, top), (1, low)]), '#56708a', 1)
            a.rect(x + 3, y + 2.5, 25, 9, 4, a.fill([(0, '#fff', .9), (1, '#fff', .1)]))
    return a


def notepad():
    a = Art().shadow(128, 238, 82, 9)

    def body(a):
        for k in (3, 2, 1):
            a.rect(48 + k * 2, 30 + k * 3, 152, 200, 6, '#dfe8f0' if k % 2 else '#b9c7d4', '#8296a8', 1)
        a.rect(48, 30, 152, 200, 6, a.fill([(0, '#ffffff'), (.6, '#f3f8fd'), (1, '#cfe0ef')], 0, 0, .5, 1), '#7f95a9', 1.500)
        a.rect(48, 30, 152, 34, 6, a.fill([(0, '#9fd2f5'), (.5, '#4a9ada'), (.52, '#2b7cc2'), (1, '#66b4ea')]), '#2b5e90', 1.500)
        for i in range(8):
            y = 84 + i * 17
            a.path('M62 %dh%d' % (y, 124 if i % 3 != 2 else 84), 'none', '#7ea6cb', 3, .85)
        for i in range(9):
            x = 60 + i * 16
            a.oval(x, 44, 4, 4, '#1d4467', o=.8)
            a.path('M%g 45q-7-25 4-25t2 22' % x, 'none', a.fill([(0, '#ffffff'), (.5, '#8d9dac'), (1, '#e6edf3')], 0, 0, 1, 0), 4.500)
    a.group(LIFT + ' transform="rotate(-4 128 128)"', body)

    def pen(a):
        a.rect(-9, -92, 18, 120, 5, a.fill([(0, '#1c5fa8'), (.3, '#9fd4ff'), (.55, '#3f8fd8'), (1, '#0f3a70')], 0, 0, 1, 0), '#0c2f5c', 1)
        a.path('M-9 28h18L2 58h-4z', a.fill([(0, '#f7d9ae'), (.5, '#fff1d9'), (1, '#c79b60')], 0, 0, 1, 0), '#7f5d2f', 1)
        a.path('M-3 50h6l-2 9h-2z', '#22262b')
        a.rect(-9, -104, 18, 14, 4, a.fill([(0, '#7b8792'), (.4, '#ffffff'), (1, '#6c7883')], 0, 0, 1, 0), '#4d5862', 1)
    a.group(LIFT + ' transform="translate(176 142) rotate(36)"', pen)
    return a


def snipping():
    a = Art().shadow(130, 236, 78, 9)
    a.group(LIFT, lambda a: a.oval(112, 104, 82, 82, a.fill([(0, '#ffffff'), (.7, '#eaf3fb'), (1, '#c6d9ea')], .4, .3, .8, kind='radial'), '#93aabf', 2))
    a.oval(112, 104, 66, 66, 'none', '#e2362a', 9, more='stroke-dasharray="20 14"')
    glass(a, 'M36 92a78 78 0 0 1 150-8q-60-14-150 8z', .7)

    def scissors(a):
        for m in (1, -1):
            a.add('<g transform="scale(%d 1) rotate(14)">' % m)
            a.path('M-6 -84q-9 4-7 34L-5 34h11L6 -30q0-40-12-54z', a.fill([(0, '#7e8c99'), (.35, '#ffffff'), (.6, '#c1ccd6'), (1, '#6a7884')], 0, 0, 1, 0), '#4a5763', 1.500)
            a.oval(-4, 64, 26, 32, 'none', '#0f3f7c', 17)
            a.oval(-4, 64, 26, 32, 'none', a.fill([(0, '#a8dcff'), (.45, '#3b8fe0'), (1, '#114a94')]), 13)
            a.path('M-24 52q6-18 22-18', 'none', '#ffffff', 4, .85)
            a.add('</g>')
        a.oval(0, 14, 7, 7, a.fill([(0, '#ffffff'), (1, '#5c6a77')], .35, .3, .8, kind='radial'), '#3b4854', 1.500)
    a.group(LIFT + ' transform="translate(158 140) rotate(-38) scale(1 .98)"', scissors)
    return a


def paint():
    a = Art().shadow(124, 232, 92, 10)

    def pal(a):
        d = 'M118 44c-62 0-108 40-108 88 0 50 46 84 104 84 26 0 34-14 26-32-8-20 6-32 32-30 34 2 56-14 54-46-4-42-50-64-108-64z'
        a.path(d, a.fill([(0, '#7a4a1c'), (1, '#4d2a0c')]), more='transform="translate(0 9)"')
        a.path(d, a.fill([(0, '#ffe9bd'), (.45, '#efc078'), (1, '#c98a3a')], 0, 0, .5, 1), '#8a5a22', 2)
        a.path('M118 50c-56 0-100 34-102 80 20-46 60-62 104-64 46-2 78 10 100 38-6-34-48-54-102-54z', '#fff', o=.5)
        for x, y, c1, c2 in ((66, 92, '#ff8a75', '#c81e10'), (110, 72, '#ffe875', '#e0a400'), (158, 80, '#9fe88a', '#2f9a1c'), (52, 138, '#8ccbff', '#125fc0'), (86, 176, '#d9a6ff', '#7a2cc4')):
            a.oval(x, y + 3, 21, 15, '#6e4515', o=.5)
            a.oval(x, y, 21, 15, a.fill([(0, c1), (1, c2)], .4, .3, .8, kind='radial'), c2, 1)
            a.oval(x - 6, y - 5, 8, 4, '#fff', o=.75)
    a.group(LIFT, pal)

    def brush(a):
        a.path('M-7 -120q7-8 14 0L6 20h-12z', a.fill([(0, '#0d3e78'), (.35, '#8fd0ff'), (.6, '#2d7fd0'), (1, '#0a2f60')], 0, 0, 1, 0), '#0a2a54', 1)
        a.rect(-10, 18, 20, 28, 2, a.fill([(0, '#7c858d'), (.35, '#ffffff'), (.6, '#b9c2ca'), (1, '#68727b')], 0, 0, 1, 0), '#4c565f', 1)
        a.path('M-10 46h20q6 22-3 34-6 8-7 18-1-10-7-18-9-12-3-34z', a.fill([(0, '#5a3214'), (.4, '#c98b4d'), (1, '#4a260d')], 0, 0, 1, 0), '#3b1f0a', 1)
        a.path('M-7 74q-1 14 7 24 8-10 7-24-7 5-14 0z', a.fill([(0, '#ff7a5c'), (1, '#c01f0c')]))
    a.group(LIFT + ' transform="translate(172 124) rotate(36) scale(.92)"', brush)
    return a


def window(a, x, y, w, h, inside):
    a.rect(x, y + 5, w, h, 9, '#22303d', o=.8)
    a.rect(x, y, w, h, 9, a.fill([(0, '#dcecf9'), (.1, '#9fc0dd'), (1, '#7ea4c6')]), '#38506a', 2)
    a.rect(x + 3, y + 3, w - 6, h - 6, 7, 'none', '#ffffff', 2, .6)
    for i, c in enumerate(('#d9573d', '#6f93b5', '#6f93b5')):
        a.rect(x + w - 24 - i * 19, y + 6, 16, 11, 3, a.fill([(0, '#fff', .9), (.5, c), (1, c)]), '#33485e', 1)
    a.rect(x + 8, y + 25, w - 16, h - 33, 3, inside, '#2b3f54', 1.500)


def console():
    a = Art().shadow(128, 226, 100, 10)
    window(a, 16, 36, 224, 176, a.fill([(0, '#3b4148'), (.5, '#0b0d10'), (1, '#1d2126')]))
    a.add('<text x="36" y="104" font-family="DejaVu Sans Mono" font-size="36" font-weight="bold" fill="#f2f6f9">C:\\&gt;</text>')
    a.rect(124, 98, 24, 7, 0, '#f2f6f9')
    glass(a, 'M25 62h206v46q-110 4-206 48z', .38)
    return a


def photos():
    a = Art().shadow(132, 232, 92, 9)

    def pic(a, x, y, w, h, r, sky, sun):
        a.add('<g transform="rotate(%g %g %g)" %s>' % (r, x + w / 2, y + h / 2, LIFT))
        a.rect(x, y, w, h, 4, a.fill([(0, '#ffffff'), (1, '#dfe7ee')]), '#8d9dac', 1.500)
        q = (x + 10, y + 10, w - 20, h - 20)
        a.rect(*q, 0, a.fill(sky), '#6e8092', 1)
        a.add('<svg x="%g" y="%g" width="%g" height="%g" viewBox="0 0 100 70" preserveAspectRatio="none">' % q)
        a.oval(72, 20, 9, 9, a.fill([(0, '#fffbe0'), (1, sun)], .5, .5, .5, kind='radial'))
        a.path('M0 56L26 26 44 46 60 32 100 60V70H0z', a.fill([(0, '#7fa7c4'), (1, '#2f5f7f')]))
        a.path('M0 60q30-14 56-4t44-4V70H0z', a.fill([(0, '#8fd05c'), (1, '#2f7a1e')]))
        a.path('M0 0H100V18Q50 20 0 44z', a.fill([(0, '#fff', .6), (1, '#fff', .08)]))
        a.add('</svg></g>')
    pic(a, 26, 40, 160, 122, -11, [(0, '#ffcf87'), (1, '#ff8f5c')], '#ffd04a')
    pic(a, 58, 74, 172, 132, 6, [(0, '#3f93df'), (1, '#c8ecff')], '#ffe04a')
    return a


def document():
    a = Art().shadow(128, 238, 84, 9)

    def sheet(a):
        a.path('M52 16h104l44 44v172H52z', a.fill([(0, '#ffffff'), (.7, '#eef4fa'), (1, '#c9d9e8')], 0, 0, .6, 1), '#8194a6', 2)
        a.path('M156 16v44h44z', a.fill([(0, '#ffffff'), (1, '#a9bccd')], 0, 0, 1, 1), '#8194a6', 2)
        a.rect(70, 40, 66, 48, 3, a.fill([(0, '#8fd0ff'), (1, '#1f6fc4')]), '#2b5a8c', 1.500)
        a.path('M71 78l18-20 14 14 10-8 22 20v3H71z', '#ffffff', o=.75)
        for i in range(7):
            a.path('M70 %dh%d' % (106 + i * 17, 112 if i % 4 != 3 else 70), 'none', '#90a6ba', 5, .8)
    a.group(LIFT, sheet)

    def lens(a):
        a.rect(-9, 48, 18, 66, 8, a.fill([(0, '#5a3010'), (.35, '#e8ac6a'), (1, '#4d270b')], 0, 0, 1, 0), '#3d1f08', 1.500)
        a.oval(0, 0, 50, 50, a.fill([(0, '#ffffff', .85), (.6, '#bfe4ff', .5), (1, '#5fa8e0', .75)], .4, .3, .8, kind='radial'), '#4d5b68', 15)
        a.oval(0, 0, 50, 50, 'none', a.fill([(0, '#ffffff'), (.5, '#9cabb9'), (1, '#e9f0f6')]), 10)
        a.path('M-34 -10a36 36 0 0 1 60-20q-30 2-60 20z', '#fff', o=.9)
    a.group(LIFT + ' transform="translate(158 150) rotate(-42)"', lens)
    return a


def programs():
    a = Art().shadow(128, 236, 92, 10)
    a.path('M30 92l98-34 98 34-98 36z', a.fill([(0, '#7a8fa3'), (1, '#33475a')]))
    a.group(LIFT, lambda a: a.oval(128, 74, 70, 56, a.fill([(0, '#ffffff'), (.3, '#d5e6f5'), (.5, '#f6e9ff'), (.7, '#c7f0ff'), (1, '#9fb4c8')], 0, 0, 1, 1), '#73879a', 2))
    a.oval(128, 72, 19, 14, '#eef4fa', '#73879a', 2).path('M72 52q30-34 62-32l-6 34-22 8z', '#ffffff', o=.75)
    a.path('M30 92l98 36v104l-98-40z', a.fill([(0, '#5fb2f0'), (.5, '#1f74c8'), (1, '#0f4488')], 0, 0, .4, 1), '#0d3a74', 2)
    a.path('M226 92l-98 36v104l98-40z', a.fill([(0, '#9fdcff'), (.5, '#4aa2e6'), (1, '#1a5cab')], 0, 0, .4, 1), '#0d3a74', 2)
    a.path('M34 98l90 33v26l-90-36z', '#fff', o=.3).path('M222 98l-90 33v40l90-46z', '#fff', o=.35)
    a.path('M158 164l34-14v26l14-5-31 34-31-11 14-5z', a.fill([(0, '#ffffff'), (1, '#dff3ff')]), '#0d3a74', 1.500)
    return a


def screen(a, inside, x=18, y=20, w=220, h=158):
    a.shadow(128, 236, 74, 9)
    a.path('M104 178h48l8 38H96z', a.fill([(0, '#3f4a55'), (.5, '#b9c5d0'), (1, '#4d5a66')], 0, 0, 1, 0), '#303a44', 1.500)
    a.oval(128, 222, 60, 14, a.fill([(0, '#f2f7fb'), (1, '#8899a9')]), '#51606e', 1.500)
    a.rect(x, y + 5, w, h, 11, '#141b22')
    a.rect(x, y, w, h, 11, a.fill([(0, '#7a8894'), (.5, '#39444e'), (1, '#161d24')]), '#10161c', 2)
    a.rect(x + 11, y + 11, w - 22, h - 22, 4, inside, '#0a0f14', 2)


def tasks():
    a = Art()
    screen(a, a.fill([(0, '#0b2417'), (1, '#02100a')]))
    for i in range(1, 9):
        a.path('M%g 32v134' % (30 + i * 22), 'none', '#1f6e42', 1.500, .8)
    for i in range(1, 6):
        a.path('M30 %gh196' % (32 + i * 22), 'none', '#1f6e42', 1.500, .8)
    line = 'M30 136l22-6 16-34 18 46 20-70 20 58 18-30 20 22 22-52 18 38 22-12'
    a.path(line + 'V166H30z', a.fill([(0, '#5dff7a', .5), (1, '#5dff7a', .05)]))
    a.path(line, 'none', '#3dff6e', 10, .3, 'style="filter:blur(3px)"').path(line, 'none', '#a6ffb8', 4)
    glass(a, 'M30 32h196v36q-100 6-196 58z', .42)
    return a


def computer():
    a = Art()
    screen(a, a.fill([(0, '#2f8fe6'), (.6, '#0f55b0'), (1, '#0a3b86')]))
    a.path('M30 150q90-66 196-46v62H30z', '#6fe0ff', o=.35).path('M30 162q90-46 196-20v24H30z', '#c9f6ff', o=.3)
    glass(a, 'M30 32h196v36q-100 6-196 58z', .5)
    return a


def control():
    a = Art()
    screen(a, a.fill([(0, '#e8f4fd'), (1, '#9cc8ea')]))
    a.oval(84, 98, 42, 42, a.fill([(0, '#6cc0ff'), (1, '#165cb0')], .35, .3, .8, kind='radial'), '#0f4688', 2)
    a.path('M84 98V56a42 42 0 0 1 40 54z', a.fill([(0, '#ffd98a'), (1, '#e8860c')]), '#a85a00', 2)
    a.path('M50 82a36 36 0 0 1 56-18q-30 2-56 18z', '#fff', o=.6)
    for i, (k, c) in enumerate(((.7, '#45b32a'), (.35, '#2f86d8'), (.55, '#d8452a'))):
        y = 62 + i * 34
        a.rect(142, y, 72, 9, 4, '#5e7891').rect(143, y + 1, 70 * k, 7, 3, c)
        a.oval(142 + 72 * k, y + 4, 11, 11, a.fill([(0, '#ffffff'), (1, '#8ba0b4')], .35, .3, .8, kind='radial'), '#4f657a', 1.500)
    glass(a, 'M30 32h196v24q-100 6-196 40z', .5)
    return a


def network():
    a = Art().shadow(128, 234, 92, 9)
    for x, y, k in ((104, 24, .56), (22, 78, .68)):
        a.add('<g transform="translate(%g %g) scale(%g)">' % (x, y, k))
        computer_part(a)
        a.add('</g>')
    a.group(LIFT, lambda a: ball(a, 184, 178, 50))
    return a


def computer_part(a):
    a.path('M94 170h48l8 34H86z', a.fill([(0, '#5b6874'), (.5, '#cfd9e2'), (1, '#5b6874')], 0, 0, 1, 0), '#303a44', 2)
    a.oval(118, 208, 60, 13, a.fill([(0, '#f2f7fb'), (1, '#8899a9')]), '#51606e', 2)
    a.rect(8, 12, 220, 160, 11, a.fill([(0, '#7a8894'), (.5, '#39444e'), (1, '#161d24')]), '#10161c', 2)
    a.rect(20, 24, 196, 136, 4, a.fill([(0, '#5cb8ff'), (1, '#0d4fa6')]), '#0a0f14', 2)
    glass(a, 'M21 25h194v36q-100 6-194 58z', .5)


def ball(a, x, y, r):
    a.oval(x, y, r, r, a.fill([(0, '#a8f0ff'), (.35, '#3aa6ee'), (.75, '#1460b8'), (1, '#0a3478')], .5, .85, .95, kind='radial'), '#0a2f66', r * .03)
    a.add('<svg x="%g" y="%g" width="%g" height="%g" viewBox="0 0 100 100">' % (x - r, y - r, 2 * r, 2 * r))
    a.path('M18 28q10-14 26-16l8 8-8 8 6 8-10 10-4 12-12-4-8-12zM58 14q18 2 28 18l-4 12-12-2-8 6-8-14 6-8zM52 54l14-4 12 8 4 12-12 16-14 6-6-18z', a.fill([(0, '#c9f48f'), (1, '#4a9e24')]), '#2f7414', .8, .95)
    a.path('M50 4q34 0 42 30-42 16-84 0Q16 4 50 4z', a.fill([(0, '#fff', .85), (1, '#fff', .12)]))
    a.path('M14 72a42 42 0 0 0 72 0 48 48 0 0 1-72 0z', '#e4fbff', o=.55)
    a.add('</svg>')


def globe():
    a = Art().shadow(128, 238, 76, 9)
    ball(a, 128, 122, 102)
    a.add('<g transform="rotate(-24 128 122)">')
    a.path('M20 140q-24 22-4 30 40 10 140-26 92-36 96-62 0-16-34-8 14 6 2 20-22 26-92 50-72 24-104 16-14-4-4-20z', a.fill([(0, '#fff3b0'), (.5, '#ffc72e'), (1, '#d98a00')], 0, 0, 1, 1), '#9a6200', 2)
    a.path('M22 164q40 6 130-26 70-26 90-52', 'none', '#fffbe0', 4, .85).add('</g>')
    return a


def folder(mark='', open_=True):
    a = Art().shadow(130, 234, 96, 10)

    def body(a):
        a.path('M28 44q0-12 12-12h52l16 18h104q12 0 12 12v150H28z', a.fill([(0, '#f3d27a'), (1, '#b9862a')]), '#8a6420', 2)
        a.path('M44 66h160v120H44z', a.fill([(0, '#ffffff'), (1, '#d3dfea')]), '#9fb0c0', 1.500, more='transform="rotate(-3 128 128)"')
        a.path('M56 62h154v120H56z', a.fill([(0, '#ffffff'), (1, '#e0eaf3')]), '#9fb0c0', 1.500, more='transform="rotate(2 128 128)"')
        for i in range(2):
            a.path('M74 %dh110' % (74 + i * 12), 'none', '#8fb8de', 3, .8)
        front = 'M12 104q-2-12 10-12h212q12 0 10 12l-14 108q-2 12-14 12H40q-12 0-14-12z'
        a.path(front, a.fill([(0, '#fff3c4'), (.35, '#f8d984'), (1, '#d9a43c')], 0, 0, .15, 1), '#8a6420', 2)
        a.path('M16 104q0-8 8-8h208q8 0 8 8l-3 22Q120 128 22 170z', a.fill([(0, '#fff', .85), (1, '#fff', .12)]))
        a.path('M29 208q1 12 12 12h174q11 0 12-12', 'none', '#fff2c0', 3, .8)
    a.group(LIFT, body)
    a.add('<g transform="translate(92 118)" %s>' % LIFT)
    marks[mark](a) if mark else None
    a.add('</g>')
    return a


def m_doc(a):
    a.path('M4 0h52l22 22v74H4z', a.fill([(0, '#ffffff'), (1, '#cfdeec')]), '#5f7488', 2).path('M56 0v22h22z', '#b5c6d6', '#5f7488', 2)
    for i in range(4):
        a.path('M16 %dh%d' % (36 + i * 15, 50 if i < 3 else 30), 'none', '#4b8fd0', 5)


def m_down(a):
    a.path('M26 0h32v44h26L42 94 0 44h26z', a.fill([(0, '#c4f59a'), (.5, '#58b82e'), (1, '#1f7a10')]), '#145a08', 2.500).path('M30 4h12v44h-18l-10 0z', '#fff', o=.5)


def m_pic(a):
    a.rect(-8, 6, 104, 82, 4, '#ffffff', '#6d8296', 2).rect(0, 14, 88, 66, 0, a.fill([(0, '#3f93df'), (1, '#c8ecff')]))
    a.path('M0 74l28-32 20 18 14-12 26 24v8H0z', a.fill([(0, '#8fd05c'), (1, '#2f7a1e')])).oval(68, 28, 8, 8, '#fff3a0').path('M0 14h88v14Q44 30 0 52z', '#fff', o=.35)


def m_music(a):
    a.path('M26 76V16l56-14v60', 'none', '#0d3f80', 11).path('M26 76V16l56-14v60', 'none', a.fill([(0, '#7cc4ff'), (1, '#1d62b8')]), 7)
    for x, y in ((14, 80), (70, 66)):
        a.oval(x, y, 17, 13, a.fill([(0, '#a8dcff'), (1, '#1450a0')], .35, .3, .8, kind='radial'), '#0d3f80', 2)


def m_video(a):
    a.rect(-8, 8, 104, 78, 5, a.fill([(0, '#5b6874'), (1, '#161d24')]), '#0c1116', 2).rect(12, 16, 64, 62, 2, a.fill([(0, '#3f93df'), (1, '#c8ecff')]))
    for i in range(5):
        a.rect(-3, 15 + i * 14, 10, 7, 1.500, '#e8eff5').rect(81, 15 + i * 14, 10, 7, 1.500, '#e8eff5')
    a.path('M32 30l30 17-30 17z', '#fff', o=.9)


marks = {'doc': m_doc, 'down': m_down, 'pic': m_pic, 'music': m_music, 'video': m_video}


def explorer():
    a = Art().shadow(128, 236, 104, 9)

    def body(a):
        a.path('M22 48q0-12 12-12h50l16 18h120q12 0 12 12v96H22z', a.fill([(0, '#f3d27a'), (1, '#b9862a')]), '#8a6420', 2)
        a.rect(44, 60, 168, 92, 3, a.fill([(0, '#fff'), (1, '#dbe6f0')]), '#9fb0c0', 1.500).rect(52, 68, 152, 9, 2, '#6cc04a').rect(52, 82, 152, 9, 2, '#e8842c')
        a.path('M16 104q0-8 8-8h208q8 0 8 8v92H16z', a.fill([(0, '#fff3c4'), (.4, '#f8d984'), (1, '#d9a43c')]), '#8a6420', 2)
        a.path('M18 104q0-6 7-6h206q7 0 7 6v24Q120 128 18 158z', a.fill([(0, '#fff', .85), (1, '#fff', .1)]))
        a.path('M44 150h168q22 0 22 20v56h-36v-36q0-8-8-8H66q-8 0-8 8v36H22v-56q0-20 22-20z', a.fill([(0, '#f1faff'), (.45, '#a8d8f8'), (.5, '#6fb6e8'), (1, '#b9e6ff')]), '#2f6c9e', 2.500)
        a.path('M46 155h164q18 0 19 12-100-8-202 0 1-12 19-12z', '#fff', o=.8)
    a.group(LIFT, body)
    return a


def bin_(full):
    a = Art().shadow(128, 238, 60, 8)
    if full:
        for x, y, r in ((92, 42, 28), (140, 30, 30), (168, 56, 24), (118, 60, 28)):
            a.path('M%g %gl%g %g %g %g %g %g %g %g z' % (x - r, y, r * .7, -r, r, r * .3, r * .5, r * .9, -r * .9, r * .8), a.fill([(0, '#ffffff'), (1, '#b5c4d2')], 0, 0, 1, 1), '#8597a8', 1.500)
    a.path('M46 58h164l-24 164q-2 12-14 12H84q-12 0-14-12z', a.fill([(0, '#eaf6ff', .55), (.5, '#b5d8f0', .45), (1, '#7fb2d8', .75)]), '#7f9fb8', 2)
    a.path('M62 170h132l-8 52q-2 10-12 10H84q-12 0-13-10z', a.fill([(0, '#5f9fd0', .3), (1, '#2f74ae', .6)]))
    for x1, x2, o in ((62, 84, .85), (92, 104, .5), (150, 143, .4), (178, 164, .7)):
        a.path('M%d 70L%d 226' % (x1, x2), 'none', '#fff', 7, o, 'style="filter:blur(1.500px)"')
    a.oval(128, 58, 84, 19, a.fill([(0, '#3f566a', .55), (1, '#c5dcee', .5)]), '#eef7fd', 8).oval(128, 58, 88, 22, 'none', '#6f8ba3', 1.500).oval(128, 58, 79, 15.500, 'none', '#6f8ba3', 1.500)
    a.path('M50 50a84 19 0 0 1 90-11', 'none', '#fff', 4, .95)
    return a


def mixer():
    a = Art().shadow(128, 236, 96, 9)
    slab(a, 22, 28, 212, 190, 18, [(0, '#dff0fb'), (.5, '#8fbbdc'), (.52, '#5c94bf'), (1, '#9ccbe8')], '#2f5f86', 9, '#244f73')
    for i, (y, k, c1, c2) in enumerate(((74, .28, '#c5a6ff', '#6a35d0'), (122, .72, '#9fd0ff', '#1f62c8'), (170, .46, '#b0f2ff', '#1597c0'))):
        a.rect(46, y - 7, 164, 14, 7, a.fill([(0, '#16334a'), (1, '#4d7ea2')]), '#e4f3fd', 1.500).rect(48, y - 5, 160 * k, 10, 5, a.fill([(0, c1), (1, c2)]))
        x = 46 + 164 * k
        a.oval(x, y + 4, 21, 21, '#0d2436', o=.5, more='style="filter:blur(3px)"')
        a.oval(x, y, 20, 20, a.fill([(0, '#ffffff'), (.6, '#d3e0ea'), (1, '#7f95a8')], .35, .28, .8, kind='radial'), '#40586c', 1.500).oval(x, y, 9, 9, a.fill([(0, c1), (1, c2)], .35, .3, .8, kind='radial'))
        a.oval(x - 5, y - 10, 9, 5, '#fff', o=.9)
    glass(a, 'M28 44q0-12 12-12h176q12 0 12 12v34Q120 84 28 118z', .5)
    return a


def install():
    a = Art().shadow(128, 236, 94, 9)
    slab(a, 26, 128, 204, 84, 14, [(0, '#f4f8fb'), (.5, '#c3d0db'), (1, '#8a9baa')], '#54636f', 10)
    a.rect(44, 172, 110, 12, 5, a.fill([(0, '#33424f'), (1, '#7c8c9a')])).oval(200, 178, 9, 9, a.fill([(0, '#d6ffb0'), (1, '#2f9a10')], .4, .3, .8, kind='radial'), '#1f6a08', 1.500)
    a.group(LIFT, lambda a: a.path('M104 14h48v66h40l-64 70-64-70h40z', a.fill([(0, '#b8e4ff'), (.45, '#3f98e6'), (1, '#0f4a9c')]), '#0b3674', 3).path('M110 19h18v66h-52l52 0z', '#fff', o=.5))
    return a


def help_():
    a = Art().shadow(128, 238, 76, 9)
    a.oval(128, 122, 102, 102, a.fill([(0, '#a8e4ff'), (.4, '#2f8fe0'), (1, '#0b3f92')], .5, .85, .95, kind='radial'), '#0a2f66', 3).oval(128, 122, 94, 94, 'none', '#fff', 4, .75)
    a.add('<text x="128" y="182" font-family="Liberation Serif" font-size="168" font-weight="bold" text-anchor="middle" fill="#fff" style="filter:drop-shadow(0 4px 3px rgba(6,24,60,.6))">?</text>')
    glass(a, 'M42 100Q52 28 128 28t86 72q-86 26-172 0z', .75)
    return a


def text():
    a = Art().shadow(128, 238, 78, 8)
    a.group(LIFT, lambda a: a.path('M50 16h110l46 46v170H50z', a.fill([(0, '#ffffff'), (.7, '#f0f5fa'), (1, '#c9d9e8')], 0, 0, .6, 1), '#8194a6', 2).path('M160 16v46h46z', a.fill([(0, '#fff'), (1, '#a9bccd')], 0, 0, 1, 1), '#8194a6', 2))
    for i in range(9):
        a.path('M72 %dh%d' % (56 + i * 18, 70 if i < 1 else 112 if i % 4 != 3 else 74), 'none', '#8aa2b8', 5, .85)
    return a


def frame():
    """glass around the picture of the account; the middle stays empty"""
    a = Art()
    a.add('<mask id="hole"><rect width="256" height="256" fill="#fff"/><rect x="45" y="41" width="166" height="166" rx="5" fill="#000"/></mask><g mask="url(#hole)">')
    a.rect(14, 14, 228, 228, 30, '#06121c', o=.55, more='style="filter:blur(6px)"')
    a.rect(16, 12, 224, 224, 28, a.fill([(0, '#f6fbff'), (.30, '#c4d6e4'), (.5, '#7f99ae'), (.52, '#5b768d'), (.8, '#93b1c6'), (1, '#e6f3fb')], 0, 0, .25, 1), '#0d1f2d', 4)
    a.rect(21, 17, 214, 214, 24, 'none', '#ffffff', 5, .85)
    a.path('M22 40Q22 18 44 18H212Q234 18 234 40V92Q140 96 22 176z', a.fill([(0, '#fff', .85), (1, '#fff', .12)]))
    a.path('M60 226h150q20 0 22-22v-60q-10 60-60 70-50 8-112 12z', '#fff', o=.45, more='style="filter:blur(3px)"')
    a.rect(39, 35, 178, 178, 9, 'none', '#ffffff', 3, .7).rect(43, 39, 170, 170, 7, 'none', '#0b1a26', 5)
    a.add('</g>')
    a.path('M46 42h164v44Q130 92 46 150z', a.fill([(0, '#fff', .62), (1, '#fff', .06)]))   # shine on the picture itself
    return a


def media():
    """a green glass button with the wave"""
    import base64
    a = Art().shadow(128, 244, 76, 7)
    a.oval(128, 124, 112, 112, a.fill([(0, '#1d5a1c'), (.55, '#4c8a22'), (1, '#c4f542')]))
    a.oval(128, 125, 104, 104, a.fill([(0, '#5c8a5e'), (.36, '#3f7a25'), (.62, '#6fae26'), (1, '#c9f36a')]))
    a.oval(128, 206, 78, 26, '#e4ff9c', o=.55, more='style="filter:blur(12px)"')
    with open(OUT + 'plymouth/themes/meridian/logo.png', 'rb') as f:
        wave = base64.b64encode(f.read()).decode()
    a.add('<g style="filter:drop-shadow(0 6px 5px rgba(8,34,6,.6)) drop-shadow(0 0 1.500px #fff) saturate(1.15) brightness(1.12)"><image href="data:image/png;base64,%s" x="40" y="38" width="176" height="176"/></g>' % wave)
    a.path('M31 104Q40 24 128 22t97 82Q176 84 128 92 72 100 31 104z', a.fill([(0, '#fff', .62), (1, '#fff', .06)]))
    a.oval(128, 125, 103, 103, 'none', '#ffffff', 2, .35)
    return a


APPS = {'accessories-calculator kcalc org.kde.kcalc': calculator(), 'accessories-text-editor kate org.kde.kate kwrite': notepad(), 'org.kde.spectacle spectacle': snipping(), 'kolourpaint org.kde.kolourpaint': paint(),
        'org.kde.konsole utilities-terminal': console(), 'gwenview org.kde.gwenview': photos(), 'okular org.kde.okular': document(), 'org.kde.discover plasmadiscover system-software-install': programs(),
        'org.kde.plasma-systemmonitor utilities-system-monitor': tasks(), 'preferences-system systemsettings': control(), 'preferences-system-network': network(), 'org.kde.falkon falkon internet-web-browser': globe(),
        'org.kde.dolphin system-file-manager': explorer(), 'meridian-mixer': mixer(), 'meridian-install system-installer': install(), 'help-browser help-about system-help': help_(), 'meridian-media': media()}
PLACES = {'folder folder-open inode-directory folder-publicshare folder-templates': folder(), 'folder-documents': folder('doc'), 'folder-download folder-downloads': folder('down'), 'folder-images folder-pictures': folder('pic'),
          'folder-music': folder('music'), 'folder-video folder-videos': folder('video'), 'user-trash': bin_(False), 'user-trash-full': bin_(True), 'folder-network network-workgroup': network()}
SETS = {'apps': APPS, 'places': PLACES, 'devices': {'computer video-display user-desktop': computer()}, 'mimetypes': {'text-plain text-x-generic': text()}}


# ------------------------------------------------------------------ the 11 style
SOFT = 'style="filter:drop-shadow(0 3px 4px rgba(20,30,60,.30))"'


def tile(a, stops, x=24, y=24, w=208, h=208, r=44):
    a.group(SOFT, lambda a: a.rect(x, y, w, h, r, a.fill(stops, 0, 0, .7, 1)))
    a.rect(x + 1.5, y + 1.5, w - 3, h - 3, r - 1, 'none', a.fill([(0, '#fff', .55), (.4, '#fff', .08), (1, '#fff', .0)]), 3)
    return a


def f_folder(mark=None):
    a = Art()

    def body(a):
        a.path('M20 66q0-22 22-22h48q10 0 17 7l15 15h94q20 0 20 20v104q0 22-22 22H42q-22 0-22-22z', a.fill([(0, '#e9a21b'), (1, '#c87d10')]))
        a.rect(20, 82, 216, 130, 20, a.fill([(0, '#ffe08a'), (.45, '#ffd05a'), (1, '#f7b733')], 0, 0, .5, 1))
        a.rect(21.5, 83.5, 213, 127, 19, 'none', a.fill([(0, '#fff', .9), (.25, '#fff', .1), (1, '#fff', 0)]), 3)
    a.group(SOFT, body)
    if mark:
        a.add('<g transform="translate(128 152)">')
        ink = {'doc': [(0, '#8a7bff'), (1, '#5547d6')], 'down': [(0, '#3fbf8a'), (1, '#0e8a5c')], 'pic': [(0, '#46b4ff'), (1, '#0f6cd0')], 'music': [(0, '#ff8a6b'), (1, '#d8432f')], 'video': [(0, '#b98aff'), (1, '#7a3fd8')]}[mark]
        k = a.fill(ink)
        if mark == 'doc':
            a.path('M-26-38h34l20 20v50q0 6-6 6h-48q-6 0-6-6v-64q0-6 6-6z', k).path('M-16-4h30M-16 10h30M-16 24h18', 'none', '#fff', 6)
        elif mark == 'down':
            a.path('M0-34V22M-24 0L0 24 24 0M-28 40H28', 'none', k, 13)
        elif mark == 'pic':
            a.rect(-38, -32, 76, 64, 10, k).oval(16, -12, 8, 8, '#fff').path('M-32 24L-10-4 6 14 14 6 32 24z', '#fff')
        elif mark == 'music':
            a.path('M-14 26V-28L26-36V16', 'none', k, 10).oval(-25, 26, 15, 12, k).oval(15, 17, 15, 12, k)
        else:
            a.rect(-38, -28, 76, 56, 10, k).path('M-10-15L16 0-10 15z', '#fff', '#fff', 4)
        a.add('</g>')
    return a


def f_explorer():
    a = f_folder()
    a.path('M20 152h216v38q0 22-22 22H42q-22 0-22-22z', a.fill([(0, '#5cc0ff'), (1, '#0f6fd4')]))
    a.path('M76 152h104v14q0 12-12 12H88q-12 0-12-12z', a.fill([(0, '#0b4f9f'), (1, '#1666bd')]))
    return a


def f_browser():
    a = Art()
    a.group(SOFT, lambda a: a.oval(128, 128, 104, 104, a.fill([(0, '#57e0d0'), (.45, '#1f9be0'), (1, '#1747b8')], 0, 0, .8, 1)))
    a.oval(128, 128, 46, 104, 'none', '#ffffff', 9, .85).path('M24 128h208M40 76h176M40 180h176', 'none', '#ffffff', 9, .85)
    a.oval(128, 128, 103, 103, 'none', '#ffffff', 2, .5)
    return a


def f_store():
    a = Art()
    a.path('M84 80V66q0-38 44-38t44 38v14', 'none', a.fill([(0, '#0c59a8'), (1, '#1277cc')]), 15)
    a.group(SOFT, lambda a: a.path('M30 88q0-16 16-16h164q16 0 16 16v118q0 26-26 26H56q-26 0-26-26z', a.fill([(0, '#48b4f5'), (.5, '#1c86de'), (1, '#0c5bb6')], 0, 0, .6, 1)))
    for x, y, c in ((84, 106, '#ffffff'), (134, 106, '#c8ecff'), (84, 156, '#c8ecff'), (134, 156, '#ffffff')):
        a.oval(x + 19, y + 19, 19, 19, c)
    return a


def f_terminal():
    a = tile(Art(), [(0, '#4a4f57'), (.25, '#2b2f35'), (1, '#15171b')], 18, 34, 220, 188, 26)
    a.path('M18 74V60q0-26 26-26h168q26 0 26 26v14z', a.fill([(0, '#8b929c'), (1, '#666d77')])).rect(40, 48, 60, 14, 5, '#d8dce2')
    a.path('M58 104l34 30-34 30', 'none', '#ffffff', 15).path('M112 172h58', 'none', '#ffffff', 15)
    return a


def f_notepad():
    a = Art()
    a.group(SOFT, lambda a: a.rect(42, 34, 172, 196, 22, a.fill([(0, '#dff4ff'), (.5, '#a5dcf8'), (1, '#6cbdec')], 0, 0, .5, 1)))
    a.path('M42 78V56q0-22 22-22h128q22 0 22 22v22z', a.fill([(0, '#2f9fe0'), (1, '#1a78c2')]))
    for i in range(5):
        a.rect(66 + i * 28, 20, 11, 32, 5.5, a.fill([(0, '#0f5a9a'), (1, '#0b3f70')]))
    a.path('M70 110h116M70 142h116M70 174h70', 'none', '#1a78c2', 12, .9)
    return a


def f_calculator():
    a = tile(Art(), [(0, '#5a6573'), (1, '#2c343f')], 40, 24, 176, 208, 26)
    a.rect(60, 44, 136, 44, 9, a.fill([(0, '#bfe9ff'), (1, '#72c4f5')]))
    for j in range(3):
        for i in range(3):
            last = i == 2
            a.rect(60 + i * 48, 104 + j * 38, 40, 30, 8, a.fill([(0, '#5cc3ff'), (1, '#0f7ad8')]) if last else a.fill([(0, '#ffffff'), (1, '#c4ccd6')]))
    return a


def f_paint():
    a = Art()
    a.group(SOFT, lambda a: a.path('M124 34c-60 0-104 42-104 96 0 56 46 92 98 92 24 0 32-16 26-34-8-24 6-38 34-36 32 2 54-16 52-46-4-44-48-72-106-72z', a.fill([(0, '#ffffff'), (.5, '#e8effa'), (1, '#bccbe4')], 0, 0, .5, 1)))
    for x, y, c, d in ((70, 100, '#ff8f7a', '#e2412c'), (116, 74, '#ffd76a', '#f0a010'), (168, 88, '#86e08a', '#2ca24a'), (62, 148, '#7cc6ff', '#1a78e0'), (96, 188, '#c7a2ff', '#7f45dc')):
        a.oval(x, y, 18, 18, a.fill([(0, c), (1, d)]))
    a.add('<g transform="translate(182 126) rotate(40)">').rect(-9, -112, 18, 112, 9, a.fill([(0, '#ffb347'), (1, '#e06a12')])).rect(-10, -12, 20, 24, 3, a.fill([(0, '#dfe6ee'), (.5, '#ffffff'), (1, '#9aa6b4')], 0, 0, 1, 0))
    a.path('M-11 12h22q8 26-11 54-19-28-11-54z', a.fill([(0, '#2f9fe0'), (1, '#0f4fa8')])).add('</g>')
    return a


def f_snip():
    a = tile(Art(), [(0, '#ffffff'), (1, '#dfe6f0')], 24, 24, 208, 208, 40)
    a.rect(50, 50, 156, 156, 18, 'none', '#8a97a8', 9, more='stroke-dasharray="22 17"')
    for m in (1, -1):
        a.add('<g transform="translate(128 124) rotate(%d)">' % (28 * m)).rect(-7, -78, 14, 96, 7, a.fill([(0, '#f5698a'), (1, '#c42466')] if m > 0 else [(0, '#b07cff'), (1, '#6a35cf')]))
        a.oval(0, 40, 22, 24, 'none', a.fill([(0, '#c42466'), (1, '#e24a7a')] if m > 0 else [(0, '#6a35cf'), (1, '#9560f0')]), 13).add('</g>')
    return a


def f_photos():
    a = tile(Art(), [(0, '#59c8ff'), (1, '#1463d8')])
    a.add('<clipPath id="pc"><rect x="24" y="24" width="208" height="208" rx="44"/></clipPath><g clip-path="url(#pc)">')
    a.oval(178, 84, 22, 22, '#ffffff', o=.95).path('M10 216l74-92q14-16 28 0l92 116H10z', a.fill([(0, '#ffffff'), (1, '#b8dcff')])).path('M120 240l50-60q12-14 24 0l60 66z', a.fill([(0, '#8fd0ff'), (1, '#4a9ef0')])).add('</g>')
    return a


def f_doc():
    a = Art()
    a.group(SOFT, lambda a: a.path('M70 20h82l58 58v132q0 24-24 24H70q-24 0-24-24V44q0-24 24-24z', a.fill([(0, '#ffffff'), (1, '#dbe3ee')], 0, 0, .5, 1)))
    a.path('M152 20l58 58h-40q-18 0-18-18z', a.fill([(0, '#c9d4e3'), (1, '#a8b6ca')], 0, 0, 1, 1)).path('M78 100h100M78 128h100', 'none', '#9fadbf', 10)
    a.rect(24, 152, 134, 54, 14, a.fill([(0, '#f2604c'), (1, '#c62a1c')])).add('<text x="91" y="193" font-family="Inter" font-size="40" font-weight="800" text-anchor="middle" fill="#fff">DOC</text>')
    return a


def f_tasks():
    a = tile(Art(), [(0, '#f4f7fb'), (1, '#cfd9e6')], 20, 34, 216, 188, 28)
    a.path('M42 150l34-10 24-52 32 84 28-56 18 26h36', 'none', a.fill([(0, '#12b5a6'), (1, '#1467c8')], 0, 0, 1, 0), 15)
    return a


def f_gear():
    a = Art()
    pts, n = '', 8
    for i in range(n):
        for d, q in ((-.30, 84), (-.20, 108), (.20, 108), (.30, 84)):
            t = (i + d) * 2 * math.pi / n
            pts += '%s%.1f %.1f' % ('L' if pts else 'M', 128 + q * math.sin(t), 128 - q * math.cos(t))
    a.group(SOFT, lambda a: a.path(pts + 'zM128 88a40 40 0 1 0 .1 0z', a.fill([(0, '#aab6c6'), (.5, '#77859a'), (1, '#4b586c')], 0, 0, .6, 1), a.fill([(0, '#aab6c6'), (1, '#4b586c')]), 10, more='fill-rule="evenodd"'))
    a.oval(128, 128, 60, 60, 'none', '#ffffff', 5, .35)
    return a


def f_mixer():
    a = tile(Art(), [(0, '#8f6bff'), (.5, '#4a7df6'), (1, '#24b6ea')])
    for y, x in ((84, 160), (128, 96), (172, 144)):
        a.path('M64 %dh128' % y, 'none', '#fff', 12, .5).path('M64 %dH%d' % (y, x), 'none', '#fff', 12).oval(x, y, 17, 17, '#fff')
    return a


def f_install():
    a = Art()
    a.group(SOFT, lambda a: a.rect(24, 138, 208, 88, 26, a.fill([(0, '#e9eef5'), (1, '#a9b7c9')])))
    a.path('M56 182h84', 'none', '#7f8ea3', 12).oval(196, 182, 10, 10, '#22b573').path('M128 26v112M84 100l44 44 44-44', 'none', a.fill([(0, '#5cc0ff'), (1, '#0f6fd4')]), 24)
    return a


def f_help():
    a = tile(Art(), [(0, '#5ec6ff'), (1, '#1663d4')])
    a.path('M94 102q0-34 35-34t35 32q0 20-20 32-15 9-15 24', 'none', '#fff', 17).oval(129, 188, 11, 11, '#fff')
    return a


def f_computer():
    a = Art()
    a.path('M108 178h40l5 36H103z', a.fill([(0, '#8795a8'), (1, '#b7c3d2')])).rect(76, 208, 104, 16, 8, a.fill([(0, '#c7d1de'), (1, '#8d9bae')]))
    a.group(SOFT, lambda a: a.rect(18, 34, 220, 150, 20, a.fill([(0, '#5b6878'), (1, '#323c49')])))
    a.rect(29, 45, 198, 128, 11, a.fill([(0, '#62d0ff'), (.6, '#1f86e6'), (1, '#1652c0')], 0, 0, .7, 1))
    return a


def f_network():
    a = f_computer()
    a.oval(182, 176, 50, 50, a.fill([(0, '#57e0b0'), (1, '#0f8f6a')]), '#ffffff', 7).oval(182, 176, 21, 48, 'none', '#fff', 6).path('M134 176h96', 'none', '#fff', 6)
    return a


def f_bin(full):
    a = Art()
    if full:
        a.path('M78 76l18-44 40 14 34-20 16 50z', a.fill([(0, '#ffffff'), (1, '#c3d3e6')], 0, 0, 1, 1), '#a9bcd2', 3)
    a.group(SOFT, lambda a: a.path('M46 70h164l-17 146q-2 18-20 18H83q-18 0-20-18z', a.fill([(0, '#eaf5fd', .95), (1, '#a8cbe6', .95)], 0, 0, .4, 1)))
    a.rect(38, 58, 180, 24, 12, a.fill([(0, '#ffffff'), (1, '#bcd4e8')]), '#9ab8d2', 2)
    a.add('<g transform="translate(128 156) scale(.9)">')
    for t in (0, 120, 240):
        a.add('<g transform="rotate(%d)">' % t).path('M-20-38h26l20 34', 'none', '#1a7fd6', 13).path('M36-16l-8 24-20-16z', '#1a7fd6', '#1a7fd6', 3).add('</g>')
    a.add('</g>')
    return a


def f_text():
    a = Art()
    a.group(SOFT, lambda a: a.path('M66 20h86l58 58v132q0 24-24 24H66q-24 0-24-24V44q0-24 24-24z', a.fill([(0, '#ffffff'), (1, '#dbe3ee')], 0, 0, .5, 1)))
    a.path('M152 20l58 58h-40q-18 0-18-18z', a.fill([(0, '#c9d4e3'), (1, '#a8b6ca')], 0, 0, 1, 1)).path('M76 108h104M76 138h104M76 168h104M76 198h60', 'none', '#6f9fd8', 10)
    return a


def like(group, new):
    """the same names, other pictures"""
    return dict(zip(group, new))


APPS11 = like(APPS, [f_calculator(), f_notepad(), f_snip(), f_paint(), f_terminal(), f_photos(), f_doc(), f_store(), f_tasks(), f_gear(), f_network(), f_browser(), f_explorer(), f_mixer(), f_install(), f_help(), media()])
PLACES11 = like(PLACES, [f_folder(), f_folder('doc'), f_folder('down'), f_folder('pic'), f_folder('music'), f_folder('video'), f_bin(False), f_bin(True), f_network()])
SETS11 = {'apps': APPS11, 'places': PLACES11, 'devices': {'computer video-display user-desktop': f_computer()}, 'mimetypes': {'text-plain text-x-generic': f_text()}}


jobs, where = [], []
tmp = tempfile.mkdtemp()
for theme, sets in (('Meridian7', SETS), ('Meridian11', SETS11)):
    for ctx, group in sets.items():
        for names, art in group.items():
            where.append((theme, ctx, names.split()))
            jobs.append(art.svg())
jobs.append(frame().svg())
jobs.append(media().svg())
with open(tmp + '/jobs.json', 'w') as f:
    json.dump(jobs, f)
with open(tmp + '/run.js', 'w') as f:
    f.write('''const {chromium} = require('playwright'), fs = require('fs');
(async () => { const b = await chromium.launch(), p = await b.newPage({viewport: {width: 256, height: 256}, deviceScaleFactor: 2});
const jobs = JSON.parse(fs.readFileSync(process.argv[2] + '/jobs.json'));
for (let i = 0; i < jobs.length; i++) { await p.setContent('<body style="margin:0;background:transparent">' + jobs[i]); await p.screenshot({path: process.argv[2] + '/' + i + '.png', omitBackground: true}); }
await b.close(); })();''')
subprocess.run(['node', tmp + '/run.js', tmp], check=True)
for i, (theme, ctx, names) in enumerate(where):
    im = Image.open('%s/%d.png' % (tmp, i)).convert('RGBA')
    for size in (16, 22, 32, 48, 64, 128):
        d = '%sicons/%s/%s/%d/' % (OUT, theme, ctx, size)
        os.makedirs(d, exist_ok=True)
        im.resize((size, size), Image.LANCZOS, reducing_gap=3).save(d + names[0] + '.png', optimize=True)
        for n in names[1:]:
            if os.path.lexists(d + n + '.png'):
                os.unlink(d + n + '.png')
            os.symlink(names[0] + '.png', d + n + '.png')
Image.open('%s/%d.png' % (tmp, len(where))).resize((192, 192), Image.LANCZOS).save(OUT + 'meridian/themes/userframe.png', optimize=True)
os.makedirs(OUT + 'meridian/media', exist_ok=True)
Image.open('%s/%d.png' % (tmp, len(where) + 1)).save(OUT + 'meridian/media/orb.png', optimize=True)
os.makedirs(OUT + 'icons/hicolor/128x128/apps', exist_ok=True)
Image.open('%s/%d.png' % (tmp, len(where) + 1)).resize((128, 128), Image.LANCZOS).save(OUT + 'icons/hicolor/128x128/apps/meridian-media.png', optimize=True)
if len(sys.argv) > 1:   # a sheet to look at
    n = len(where) + 1
    sheet = Image.new('RGB', (8 * 150, (n + 7) // 8 * 150), '#ffffff')
    for i in range(n):
        im = Image.open('%s/%d.png' % (tmp, i)).convert('RGBA').resize((130, 130), Image.LANCZOS)
        sheet.paste(im, (i % 8 * 150 + 10, i // 8 * 150 + 10), im)
    sheet.save(sys.argv[1])
