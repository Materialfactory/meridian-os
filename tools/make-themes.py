#!/usr/bin/python3
"""Draws the retro themes: colours, window frames, bars, icons, wallpapers. Run by hand after a change; the results are in files/.
Everything here is original artwork in the style of the time, with Meridian's own wave."""
import json, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/../files/usr/share')
LOGO = Image.open('plymouth/themes/meridian/logo.png').convert('RGBA')
LOGO = LOGO.crop(LOGO.getbbox())


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


def font(px, bold=False, face='LiberationSans'):
    return ImageFont.truetype('/usr/share/fonts/truetype/liberation/%s-%s.ttf' % (face, 'Bold' if bold else 'Regular'), px)


# ---------------------------------------------------------------- colours
def colours(name, title, window, view, button, text, dim, accent, sel, seltext, tip, wm):
    def group(n, bg, alt, fg=text, d=dim, act=accent):
        return '[Colors:%s]\nBackgroundNormal=%s\nBackgroundAlternate=%s\nDecorationFocus=%s\nDecorationHover=%s\nForegroundNormal=%s\nForegroundInactive=%s\nForegroundActive=%s\nForegroundLink=%s\nForegroundVisited=128,0,128\nForegroundNegative=192,0,0\nForegroundNeutral=150,90,0\nForegroundPositive=0,110,0\n\n' % (n, bg, alt, accent, accent, fg, d, act, act)
    out = '[General]\nName=%s\nColorScheme=%s\n\n' % (title, name)
    for n, bg in (('Window', window), ('View', view), ('Button', button), ('Tooltip', tip), ('Header', window)):
        out += group(n, bg, bg)
    out += group('Complementary', '30,34,40', '37,42,49', '238,241,245', '165,174,187', '127,176,243')
    out += group('Selection', sel, sel, seltext, seltext, seltext)
    out += '[WM]\nactiveBackground=%s\nactiveForeground=%s\ninactiveBackground=%s\ninactiveForeground=%s\nactiveBlend=%s\ninactiveBlend=%s\n\n[KDE]\ncontrast=7\n' % (wm + (wm[0], wm[2]))
    put('color-schemes/%s.colors' % name, out)


colours('Meridian7', 'Meridian 7', '240,243,248', '255,255,255', '236,240,246', '10,16,26', '96,106,120', '38,120,200', '51,132,214', '255,255,255', '255,255,255',
        ('185,209,234', '0,0,0', '215,228,242', '90,96,104'))
colours('Meridian98', 'Meridian 98', '192,192,192', '255,255,255', '192,192,192', '0,0,0', '90,90,90', '0,0,128', '0,0,128', '255,255,255', '255,255,225',
        ('0,0,128', '255,255,255', '128,128,128', '208,208,208'))
colours('Meridian31', 'Meridian 3.1', '255,255,255', '255,255,255', '192,192,192', '0,0,0', '100,100,100', '0,0,170', '0,0,170', '255,255,255', '255,255,225',
        ('0,0,170', '255,255,255', '255,255,255', '0,0,0'))


# ---------------------------------------------------------------- window frames (Aurorae)
def r(x, y, w, h, c, extra=''):
    return '<rect x="%g" y="%g" width="%g" height="%g" fill="%s" %s/>' % (x, y, w, h, c, extra)


def nine(prefix, sizes, paint, stretch=True):
    """Cut a painted sample (function of width and height, as SVG) into the nine parts that KDE stretches."""
    l, t, rr, b = sizes
    mw, mh = 40, 40
    W, H = l + mw + rr, t + mh + b
    parts = {'topleft': (0, 0, l, t), 'top': (l, 0, mw, t), 'topright': (l + mw, 0, rr, t), 'left': (0, t, l, mh), 'center': (l, t, mw, mh),
             'right': (l + mw, t, rr, mh), 'bottomleft': (0, t + mh, l, b), 'bottom': (l, t + mh, mw, b), 'bottomright': (l + mw, t + mh, rr, b)}
    out = ''
    for n, box in parts.items():
        if box[2] and box[3]:
            out += '<g id="%s%s">%s</g>' % (prefix, n, ''.join(clip(box, s) for s in paint(W, H)))
    if stretch:
        out += '<rect id="%shint-stretch-borders" x="%g" y="0" width="2" height="2" fill="#f0f" fill-opacity="0.01"/>' % (prefix, W + 4)
    return out, W + 10, H + 6


def clip(box, shape):
    """shape: (x, y, w, h, fill) or (x, y, w, h, fill, gradient spec)"""
    x, y, w, h = shape[:4]
    a, b, c, d = box
    x0, y0, x1, y1 = max(x, a), max(y, b), min(x + w, a + c), min(y + h, b + d)
    return r(x0, y0, x1 - x0, y1 - y0, *shape[4:]) if x1 > x0 and y1 > y0 else ''


def bevel(W, H, light, face, dark, black, inset=False, x=0, y=0):
    a, b, c, d = (light, '#dfdfdf', dark, black) if not inset else (dark, black, '#dfdfdf', light)
    return [(x, y, W, H, d), (x, y, W - 1, H - 1, a), (x + 1, y + 1, W - 2, H - 2, c), (x + 1, y + 1, W - 3, H - 3, b if not inset else b), (x + 2, y + 2, W - 4, H - 4, face)]


def svg(w, h, body, defs=''):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" viewBox="0 0 %g %g" shape-rendering="crispEdges"><defs>%s</defs>%s</svg>' % (w, h, w, h, defs, body)


def grad(i, stops, horizontal=True, x0=0, x1=100):
    s = ''.join('<stop offset="%g" stop-color="%s" stop-opacity="%g"/>' % (o, c, a) for o, c, a in stops)
    p = (x0, 0, x1, 0) if horizontal else (0, x0, 0, x1)
    return '<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%g" y1="%g" x2="%g" y2="%g">%s</linearGradient>' % ((i,) + p + (s,))


def aurorae(name, title, rc, frame, defs, maxi, buttons, bw, bh):
    d = 'aurorae/themes/%s/' % name
    base = open('aurorae/themes/MeridianLight/MeridianLightrc').read().splitlines()
    keys = dict(rc)
    lines = []
    for ln in base:
        k = ln.split('=')[0]
        lines.append('%s=%s' % (k, keys.pop(k)) if k in keys else ln)
    lines += ['%s=%s' % kv for kv in keys.items()]
    put(d + name + 'rc', '\n'.join(lines) + '\n')
    put(d + 'metadata.desktop', '[Desktop Entry]\nName=%s\nComment=%s\nX-KDE-PluginInfo-Author=Meridian OS\nX-KDE-PluginInfo-Name=%s\nX-KDE-PluginInfo-Version=1.4\nX-KDE-PluginInfo-License=GPL-2.0\n' % (title, title, name))
    body, y = '', 0
    for state in ('decoration-', 'decoration-inactive-'):
        g, w, h = nine(state, *frame(state != 'decoration-'))
        body += '<g transform="translate(0 %d)">%s</g>' % (y, g)
        y += 120
    for state, fill in (('decoration-maximized-center', maxi[0]), ('decoration-maximized-inactive-center', maxi[1])):
        body += '<g transform="translate(0 %d)"><g id="%s">%s</g></g>' % (y, state, ''.join(clip((0, 0, 100, 60), s) for s in fill))
        y += 70
    put(d + 'decoration.svg', svg(110, y, body, defs))
    states = ('active', 'hover', 'pressed', 'inactive', 'hover-inactive', 'deactivated')
    for b in ('close', 'maximize', 'restore', 'minimize', 'help', 'keepabove', 'keepbelow', 'alldesktops', 'shade'):
        w = bw(b)
        body = ''.join('<g id="%s-center" transform="translate(%d 0)">%s</g>' % (s, i * (w + 10), r(0, 0, w, bh, '#000', 'fill-opacity="0"') + buttons(b, s, w, bh)) for i, s in enumerate(states))
        put(d + b + '.svg', svg(6 * (w + 10), bh, body, defs))


def px(art, x, y, c):
    """pixel art from rows of text"""
    return ''.join(r(x + i, y + j, 1, 1, c) for j, row in enumerate(art) for i, ch in enumerate(row) if ch == '#')


X98 = ['##....##', '.##..##.', '..####..', '...##...', '..####..', '.##..##.', '##....##']
MAX98 = ['#########', '#########', '#.......#', '#.......#', '#.......#', '#.......#', '#.......#', '#.......#', '#########']
RES98 = ['..######', '..######', '..#....#', '######.#', '######.#', '#....###', '#....#..', '#....#..', '######..']
MIN98 = ['######', '######']
QUE98 = ['.####.', '##..##', '....##', '...##.', '..##..', '......', '..##..']


def glyph98(b, x, y, c):
    a, dx, dy = {'close': (X98, 4, 3), 'maximize': (MAX98, 3, 2), 'restore': (RES98, 3, 2), 'minimize': (MIN98, 4, 9)}.get(b, (QUE98, 5, 3))
    return px(a, x + dx, y + dy, c)


def but98(b, s, w, h):
    p = s == 'pressed'
    return ''.join(r(*q) for q in bevel(w, h, '#ffffff', '#c0c0c0', '#808080', '#000000', p)) + glyph98(b, p, p, '#000' if s != 'deactivated' else '#808080')


def frame98(inactive):
    g = 'url(#i)' if inactive else 'url(#a)'

    def paint(W, H):
        return bevel(W, H, '#ffffff', '#c0c0c0', '#808080', '#000000') + [(4, 4, W - 8, 19, g)]
    return (4, 24, 4, 4), paint


aurorae('Meridian98', 'Meridian 98', dict(ActiveTextColor='255,255,255,255', InactiveTextColor='208,208,208,255', TitleAlignment='Left', Animation=0, BorderLeft=4, BorderRight=4, BorderBottom=4,
        TitleEdgeTop=4, TitleEdgeBottom=1, TitleEdgeLeft=6, TitleEdgeRight=6, TitleEdgeTopMaximized=2, TitleEdgeBottomMaximized=1, TitleEdgeLeftMaximized=4, TitleEdgeRightMaximized=4,
        TitleBorderLeft=3, TitleBorderRight=3, TitleHeight=19, ButtonWidth=17, ButtonHeight=15, ButtonSpacing=1, ButtonMarginTop=2, Shadow='false'),
        frame98, grad('a', [(0, '#000080', 1), (1, '#1084d0', 1)], x0=4, x1=44) + grad('i', [(0, '#808080', 1), (1, '#b5b5b5', 1)], x0=4, x1=44) +
        grad('am', [(0, '#000080', 1), (1, '#1084d0', 1)]) + grad('im', [(0, '#808080', 1), (1, '#b5b5b5', 1)]),
        ([(0, 0, 100, 60, 'url(#am)')], [(0, 0, 100, 60, 'url(#im)')]), but98, lambda b: 17, 15)


def but31(b, s, w, h):
    p = s == 'pressed'
    out = r(0, 0, w, h, '#000') + r(1, 0, w - 1, h, '#c0c0c0')
    out += (r(1, 0, w - 1, 2, '#fff') + r(1, 0, 2, h, '#fff') + r(w - 2, 1, 2, h - 1, '#808080') + r(2, h - 2, w - 2, 2, '#808080')) if not p else r(1, 0, w - 1, 1, '#808080') + r(1, 0, 1, h, '#808080')
    d = int(p)
    up = ['...#...', '..###..', '.#####.', '#######']
    art = {'maximize': (up, 8), 'minimize': (up[::-1], 8), 'restore': (up + ['.......'] + up[::-1], 6), 'close': (X98, 6)}.get(b, (QUE98, 6))
    return out + px(art[0], (w - len(art[0][0])) // 2 + 1 + d, art[1] + d, '#000')


def frame31(inactive):
    bar, edge = ('#ffffff', '#c0c0c0') if inactive else ('#0000aa', '#c0c0c0')

    def paint(W, H):
        out = [(0, 0, W, H, '#000'), (1, 1, W - 2, H - 2, edge), (4, 4, W - 8, H - 8, '#000'), (5, 5, W - 10, H - 10, '#fff'), (5, 5, W - 10, 20, bar), (5, 25, W - 10, 1, '#000')]
        n = 26   # the notches that marked the corners
        for x, y, w, h in ((n, 0, 1, 5), (W - n, 0, 1, 5), (n, H - 5, 1, 5), (W - n, H - 5, 1, 5), (0, n, 5, 1), (W - 5, n, 5, 1), (0, H - n, 5, 1), (W - 5, H - n, 5, 1)):
            out.append((x, y, w, h, '#000'))
        return out
    return (28, 28, 28, 28), paint


aurorae('Meridian31', 'Meridian 3.1', dict(ActiveTextColor='255,255,255,255', InactiveTextColor='0,0,0,255', TitleAlignment='Center', Animation=0, BorderLeft=5, BorderRight=5, BorderBottom=5,
        TitleEdgeTop=5, TitleEdgeBottom=1, TitleEdgeLeft=5, TitleEdgeRight=5, TitleEdgeTopMaximized=0, TitleEdgeBottomMaximized=1, TitleEdgeLeftMaximized=0, TitleEdgeRightMaximized=0,
        TitleBorderLeft=3, TitleBorderRight=3, TitleHeight=20, ButtonWidth=21, ButtonHeight=20, ButtonSpacing=0, ButtonMarginTop=0, Shadow='false'),
        frame31, '', ([(0, 0, 100, 60, '#0000aa')], [(0, 0, 100, 60, '#ffffff')]), but31, lambda b: 21, 20)


def but7(b, s, w, h):
    red = b == 'close' and s in ('active', 'hover', 'hover-inactive', 'pressed')
    k = ('r' if red else 'b') + {'hover': 'h', 'hover-inactive': 'h', 'pressed': 'p'}.get(s, 'n')
    op = '0.55' if s in ('inactive', 'deactivated') else '1'
    q = 4 if b == 'close' else 0
    path = 'M.5 0H%gV%gQ%g %g %g %gH%gQ.5 %g .5 %gZ' % (w - .5, h - .5 - q, w - .5, h - .5, w - .5 - q, h - .5, .5 + (4 if b == 'minimize' else 0), h - .5, h - .5 - (4 if b == 'minimize' else 0))
    out = '<g shape-rendering="auto" opacity="%s"><path d="%s" fill="url(#%s)" stroke="%s" stroke-width="1"/><path d="M1.5 1H%g" stroke="#fff" stroke-opacity=".6"/>' % (op, path, k, '#5a1a12' if red else '#5f7387', w - 1.5)
    c, m = w / 2, h / 2 - .5
    st = 'fill="#fff" stroke="#3c4a5a" stroke-width="1"'
    if b == 'close':
        out += '<path d="M%g %gl8 7m0 -7l-8 7" stroke="#3c2a2a" stroke-width="4"/><path d="M%g %gl8 7m0 -7l-8 7" stroke="#fff" stroke-width="2.2"/>' % (c - 4, m - 3.5, c - 4, m - 3.5)
    elif b == 'minimize':
        out += '<rect x="%g" y="%g" width="11" height="3.5" %s/>' % (c - 5.5, m + 1.5, st)
    elif b == 'maximize':
        out += '<path fill-rule="evenodd" d="M%g %gh11v9h-11zm3 3v3h5v-3z" %s/>' % (c - 5.5, m - 4.5, st)
    elif b == 'restore':
        out += '<path fill-rule="evenodd" d="M%g %gh8v7h-8zm2.500 2.500v2h3v-2z" %s/><path fill-rule="evenodd" d="M%g %gh8v7h-8zm2.500 2.500v2h3v-2z" %s/>' % (c - 2.5, m - 5.5, st, c - 5.5, m - 2.5, st)
    else:
        out += '<circle cx="%g" cy="%g" r="3" %s/>' % (c, m, st)
    return out + '</g>'


def vert(i, a, b, c, d):
    return grad(i, [(0, a, 1), (.48, b, 1), (.5, c, 1), (1, d, 1)], False, 0, 19)


def frame7(inactive):
    k = 'i' if inactive else 'a'
    edge, inner = ('#8a95a1', '#eef4fa') if inactive else ('#3a4a5c', '#e4f0fb')

    def paint(W, H):
        return [(0, 0, W, H, edge), (1, 1, W - 2, H - 2, inner), (2, 2, W - 4, H - 4, 'url(#g%s)' % k), (6, 29, W - 12, H - 35, inner), (7, 30, W - 14, H - 37, edge)]
    return (8, 30, 8, 8), paint


glass = [grad('g' + k, [(0, a, 1), (.17, b, 1), (.19, c, 1), (.4, d, 1), (1, d, 1)], False, 0, 78) for k, a, b, c, d in
         (('a', '#dcebfa', '#b4d0ec', '#9fc1e4', '#b9d4ee'), ('i', '#f1f6fb', '#dfe8f2', '#d6e2ee', '#dde8f2'))]
aurorae('Meridian7', 'Meridian 7', dict(ActiveTextColor='0,0,0,255', InactiveTextColor='80,88,98,255', TitleAlignment='Left', Animation=120, BorderLeft=8, BorderRight=8, BorderBottom=8,
        TitleEdgeTop=1, TitleEdgeBottom=5, TitleEdgeLeft=9, TitleEdgeRight=7, TitleEdgeTopMaximized=0, TitleEdgeBottomMaximized=3, TitleEdgeLeftMaximized=6, TitleEdgeRightMaximized=2,
        TitleBorderLeft=4, TitleBorderRight=6, TitleHeight=24, ButtonWidth=28, ButtonWidthClose=46, ButtonHeight=19, ButtonSpacing=0, ButtonMarginTop=0, Shadow='true'),
        frame7, ''.join(glass) + vert('bn', '#e3eef9', '#c3d7ea', '#a9c4de', '#c9dff2') + vert('bh', '#e6f7ff', '#a8dcfb', '#55b3ee', '#9be2ff') + vert('bp', '#9cc3dd', '#6fa3c6', '#3b7eaa', '#6cb5dc') +
        vert('rn', '#f0b3a6', '#d9705c', '#b8321a', '#dd7a5c') + vert('rh', '#ffc6b8', '#f0806a', '#dc2f0e', '#ff9d6a') + vert('rp', '#c98a7e', '#a34a38', '#7d1a08', '#b0583c'),
        ([(0, 0, 100, 60, 'url(#ga)')], [(0, 0, 100, 60, 'url(#gi)')]), but7, lambda b: 46 if b == 'close' else 28, 19)


# ---------------------------------------------------------------- bars, task buttons, pop-ups (Plasma theme)
def margins(prefix, l, t, rr, b, y):
    return ''.join('<rect id="%shint-%s-margin" x="%d" y="%d" width="%g" height="%g" fill="#f0f" fill-opacity="0.01"/>' % (prefix, n, 200 + i * 12, y, w, h)
                   for i, (n, w, h) in enumerate((('left', l, 4), ('top', 4, t), ('right', rr, 4), ('bottom', 4, b))))


def sheet(path, items, defs=''):
    body, y = '', 0
    for prefix, sizes, paint, m in items:
        g, w, h = nine(prefix, sizes, paint)
        body += '<g transform="translate(0 %d)">%s</g>' % (y, g)
        if m:
            body += margins(prefix, *m, y)
        y += h + 10
    put(path, svg(260, y, body, defs))


def plasma(name, title, panel, tasks, popup, tip, defs=''):
    d = 'plasma/desktoptheme/%s/' % name
    put(d + 'metadata.json', json.dumps({'KPlugin': {'Authors': [{'Name': 'Meridian OS'}], 'Id': name, 'Name': title, 'License': 'GPL-2.0', 'Version': '1.4.0', 'EnabledByDefault': True}, 'X-Plasma-API': '5.0'}))
    put(d + 'metadata.desktop', '[Desktop Entry]\nName=%s\nType=Service\nX-KDE-PluginInfo-Name=%s\nX-KDE-PluginInfo-Version=1.4.0\nX-KDE-PluginInfo-License=GPL-2.0\nX-Plasma-API=5.0\n' % (title, name))
    put(d + 'plasmarc', '[ContrastEffect]\nenabled=false\n\n[AdaptiveTransparency]\nenabled=false\n')
    sheet(d + 'widgets/panel-background.svg', [('',) + panel], defs)
    sheet(d + 'widgets/tasks.svg', [(p,) + v for p, v in tasks], defs)
    sheet(d + 'dialogs/background.svg', [('',) + popup], defs)
    sheet(d + 'widgets/tooltip.svg', [('',) + tip], defs)


def raised(W, H):
    return bevel(W, H, '#ffffff', '#c0c0c0', '#808080', '#000000')


def sunken(W, H):
    return [(0, 0, W, H, '#fff'), (0, 0, W - 1, H - 1, '#000'), (1, 1, W - 2, H - 2, '#dfdfdf'), (1, 1, W - 3, H - 3, '#808080'), (2, 2, W - 4, H - 4, '#dedede')]


def boxed(fill, line='#000'):
    return lambda W, H: [(0, 0, W, H, line), (1, 1, W - 2, H - 2, fill)]


m = (6, 3, 6, 3)
prog = lambda c: lambda W, H: [(2, 2, W - 4, H - 4, c)]
plasma('Meridian98', 'Meridian 98', ((2, 3, 2, 2), lambda W, H: [(0, 0, W, H, '#c0c0c0'), (0, 0, W, 1, '#dfdfdf'), (0, 1, W, 1, '#fff')], (2, 4, 2, 2)),
       [('normal-', ((2, 2, 2, 2), raised, m)), ('minimized-', ((2, 2, 2, 2), raised, m)), ('hover-', ((2, 2, 2, 2), raised, m)), ('focus-', ((2, 2, 2, 2), sunken, m)),
        ('attention-', ((2, 2, 2, 2), lambda W, H: bevel(W, H, '#fff', '#8fa8e8', '#808080', '#000'), m)), ('progress-', ((2, 2, 2, 2), prog('#7f9fdf'), m))],
       ((3, 3, 3, 3), raised, (4, 4, 4, 4)), ((1, 1, 1, 1), boxed('#ffffe1'), (6, 6, 6, 6)))


def flat31(face, black='#000'):
    def paint(W, H):
        return [(0, 0, W, H, black), (1, 1, W - 2, H - 2, '#808080'), (1, 1, W - 4, H - 4, '#fff'), (3, 3, W - 6, H - 6, face)]
    return paint


plasma('Meridian31', 'Meridian 3.1', ((2, 3, 2, 2), lambda W, H: [(0, 0, W, H, '#c0c0c0'), (0, 0, W, 1, '#000'), (0, 1, W, 1, '#fff')], (2, 4, 2, 2)),
       [('normal-', ((3, 3, 3, 3), flat31('#c0c0c0'), m)), ('minimized-', ((3, 3, 3, 3), flat31('#c0c0c0'), m)), ('hover-', ((3, 3, 3, 3), flat31('#d4d4d4'), m)), ('focus-', ((3, 3, 3, 3), flat31('#ffffff'), m)),
        ('attention-', ((3, 3, 3, 3), flat31('#ffff80'), m)), ('progress-', ((3, 3, 3, 3), prog('#8080ff'), m))],
       ((2, 2, 2, 2), lambda W, H: [(0, 0, W, H, '#000'), (2, 2, W - 4, H - 4, '#fff')], (4, 4, 4, 4)), ((1, 1, 1, 1), boxed('#ffffe1'), (6, 6, 6, 6)))


def glassbutton(fill, line):
    return lambda W, H: [(1, 0, W - 2, H, line), (0, 1, W, H - 2, line), (1, 1, W - 2, H - 2, '#f2f9ff'), (2, 2, W - 4, H - 4, 'url(#%s)' % fill)]


defs7 = grad('bar', [(0, '#d3e5f6', 1), (.45, '#aecbe7', 1), (.5, '#98bbdc', 1), (1, '#b7d2ea', 1)], False, 2, 46) + \
    grad('tn', [(0, '#e6f1fb', 1), (.5, '#c6dcf0', 1), (.52, '#b3cee7', 1), (1, '#cfe2f3', 1)], False, 0, 48) + \
    grad('th', [(0, '#f6fcff', 1), (.5, '#d5edfd', 1), (.52, '#b5e0fb', 1), (1, '#dcf4ff', 1)], False, 0, 48) + \
    grad('tf', [(0, '#ffffff', 1), (.5, '#eaf4fd', 1), (.52, '#d8e9f8', 1), (1, '#f1f8fe', 1)], False, 0, 48) + \
    grad('ta', [(0, '#fff3d6', 1), (.5, '#ffd98a', 1), (.52, '#ffc75a', 1), (1, '#ffe2a0', 1)], False, 0, 48)
k = (3, 3, 3, 3)
plasma('Meridian7', 'Meridian 7', ((2, 2, 2, 1), lambda W, H: [(0, 0, W, H, '#5b738c'), (0, 1, W, 1, '#f3f9ff'), (0, 2, W, H - 2, 'url(#bar)')], (2, 2, 2, 1)),
       [('normal-', (k, glassbutton('tn', '#7690aa'), m)), ('minimized-', (k, lambda W, H: [(2, 2, W - 4, H - 4, '#fff', 'fill-opacity="0.12"')], m)), ('hover-', (k, glassbutton('th', '#5b8db8'), m)),
        ('focus-', (k, glassbutton('tf', '#4c6681'), m)), ('attention-', (k, glassbutton('ta', '#a8791a'), m)), ('progress-', (k, prog('#7fd68a'), m))],
       ((6, 6, 6, 6), lambda W, H: [(0, 0, W, H, '#5b738c'), (1, 1, W - 2, H - 2, '#eef6fe'), (2, 2, W - 4, H - 4, '#b9d3ec'), (4, 4, W - 8, H - 8, '#8aa5c0'), (5, 5, W - 10, H - 10, '#f7fafd')], (7, 7, 7, 7)),
       ((2, 2, 2, 2), lambda W, H: [(0, 0, W, H, '#767676'), (1, 1, W - 2, H - 2, '#fbfcff')], (6, 6, 6, 6)), defs7)

# ---------------------------------------------------------------- pixel icons
P = dict(k='#000000', w='#ffffff', g='#c0c0c0', d='#808080', y='#ffff00', o='#c0a000', Y='#ffe08a', b='#0000ff', n='#000080', t='#008080', c='#00ffff', r='#ff0000', m='#800000', G='#008000', l='#00d000',
         u='#8b5cf6', B='#3b82f6', C='#35cff5')


def tiny(size):
    """the wave in a few pixels"""
    im = LOGO.resize((size, round(size * LOGO.height / LOGO.width)), Image.LANCZOS)
    a = np.array(im).astype(int)
    pal = np.array([[int(P[c][i:i + 2], 16) for i in (1, 3, 5)] for c in 'uBC'])
    best = ((a[:, :, None, :3] - pal[None, None]) ** 2).sum(-1).argmin(-1)
    out = np.zeros(a.shape, np.uint8)
    out[..., :3] = pal[best]
    out[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    return Image.fromarray(out, 'RGBA')


class Pix:
    def __init__(s):
        s.im = Image.new('RGBA', (32, 32))
        s.d = ImageDraw.Draw(s.im)

    def box(s, x, y, w, h, f, o=None):
        s.d.rectangle([x, y, x + w - 1, y + h - 1], fill=f and P[f], outline=o and P[o])
        return s

    def raised(s, x, y, w, h, f='g'):
        s.box(x, y, w, h, f, 'k').box(x + 1, y + 1, w - 2, 1, 'w').box(x + 1, y + 1, 1, h - 2, 'w').box(x + 1, y + h - 2, w - 2, 1, 'd').box(x + w - 2, y + 1, 1, h - 2, 'd')
        return s

    def poly(s, pts, f, o='k'):
        s.d.polygon(pts, fill=P[f], outline=P[o])
        return s

    def line(s, pts, c, w=1):
        s.d.line(pts, fill=P[c], width=w)
        return s

    def oval(s, x, y, w, h, f, o='k'):
        s.d.ellipse([x, y, x + w - 1, y + h - 1], fill=f and P[f], outline=o and P[o])
        return s

    def wave(s, x, y, size):
        w = tiny(size)
        s.im.paste(w, (x, y), w)
        return s

    def svg(s):
        a, out = np.array(s.im), ''
        for y in range(32):
            x = 0
            while x < 32:
                n = x
                while n < 32 and (a[y, n] == a[y, x]).all():
                    n += 1
                if a[y, x, 3]:
                    out += r(x, y, n - x, 1, '#%02x%02x%02x' % tuple(a[y, x, :3]))
                x = n
        return svg(32, 32, out)


def folder(mark=None):
    p = Pix().poly([(2, 8), (4, 6), (12, 6), (14, 8), (28, 8), (28, 26), (2, 26)], 'Y').box(3, 10, 25, 16, 'Y').line([(3, 10), (27, 10)], 'w').line([(3, 10), (3, 25)], 'w').line([(3, 25), (27, 25)], 'o').line([(27, 10), (27, 25)], 'o')
    p.line([(2, 27), (29, 27)], 'k').line([(29, 9), (29, 27)], 'k')
    if mark == 'doc':
        p.box(11, 12, 9, 12, 'w', 'k').line([(13, 15), (17, 15)], 'd').line([(13, 18), (17, 18)], 'd').line([(13, 21), (16, 21)], 'd')
    if mark == 'down':
        p.box(14, 12, 3, 6, 'n').poly([(11, 18), (19, 18), (15, 22)], 'n', 'n')
    if mark == 'pic':
        p.box(9, 13, 13, 10, 'c', 'k').poly([(10, 21), (14, 17), (18, 21)], 'G', 'G').box(17, 15, 2, 2, 'y')
    if mark == 'music':
        p.box(13, 13, 1, 8, 'k').box(18, 12, 1, 8, 'k').box(13, 12, 6, 2, 'k').box(11, 20, 3, 3, 'k').box(16, 19, 3, 3, 'k')
    if mark == 'video':
        p.box(9, 13, 13, 9, 'k').box(12, 14, 7, 7, 'w')
        for i in range(4):
            p.box(10, 14 + 2 * i, 1, 1, 'w').box(20, 14 + 2 * i, 1, 1, 'w')
    return p


def screen(p, x, y, w, h, f):
    return p.raised(x, y, w, h).box(x + 3, y + 3, w - 6, h - 6, f, 'd')


comp = screen(Pix(), 4, 2, 24, 18, 't').raised(2, 21, 28, 8).box(19, 24, 8, 2, 'd').box(4, 25, 2, 2, 'l')
globe = Pix().oval(3, 3, 26, 26, 'c').poly([(8, 7), (14, 5), (17, 10), (12, 16), (7, 14)], 'G', 'G').poly([(17, 15), (25, 13), (26, 19), (20, 26), (16, 21)], 'G', 'G').oval(3, 3, 26, 26, None).line([(16, 3), (16, 28)], 'n').line([(3, 16), (28, 16)], 'n')
globe.d.ellipse([9, 3, 22, 28], outline=P['n'])
term = Pix().raised(2, 4, 28, 24).box(3, 5, 26, 4, 'n').box(5, 11, 22, 14, 'k').line([(7, 13), (10, 15), (7, 17)], 'w').box(12, 17, 5, 1, 'w')
note = Pix().box(5, 4, 21, 25, 'w', 'k').box(6, 5, 19, 4, 'C').box(26, 6, 2, 24, 'd').box(7, 29, 21, 1, 'd')
for i in range(5):
    note.box(8 + i * 4, 2, 1, 4, 'k')
    note.box(8, 12 + i * 3, 15 - (i == 4) * 6, 1, 'n')
calc = Pix().raised(5, 2, 22, 28).box(8, 5, 16, 6, 'l', 'k').box(18, 7, 4, 2, 'k')
for j in range(4):
    for i in range(4):
        calc.box(8 + i * 4, 13 + j * 4, 3, 3, 'r' if i == 3 else 'w', None).box(8 + i * 4, 15 + j * 4, 3, 1, 'd')
paint_ = Pix().oval(2, 8, 25, 20, 'Y').oval(17, 19, 5, 5, 'w').box(6, 13, 4, 3, 'r').box(12, 10, 4, 3, 'b').box(18, 12, 4, 3, 'G').box(6, 19, 4, 3, 'u').line([(29, 2), (17, 17)], 'm', 3).poly([(17, 15), (19, 18), (13, 21)], 'k')
shop = Pix().poly([(5, 11), (26, 11), (28, 29), (3, 29)], 'n').line([(6, 12), (25, 12)], 'B').wave(7, 16, 18)
shop.d.arc([10, 3, 21, 18], 180, 360, fill=P['k'], width=2)
mixer = Pix().raised(2, 3, 28, 26)
for i, y in enumerate((9, 16, 23)):
    mixer.box(6, y, 20, 2, 'd', None).box(6, y + 1, 20, 1, 'w').raised((8, 18, 12)[i], y - 3, 5, 8, 'CBu'[i])
gear = Pix()
for a in range(8):
    x, y = 16 + 11.5 * np.cos(a * np.pi / 4), 16 + 11.5 * np.sin(a * np.pi / 4)
    gear.box(int(x) - 3, int(y) - 3, 6, 6, 'g', 'k')
gear.oval(5, 5, 22, 22, 'g').box(8, 8, 15, 15, 'g').oval(11, 11, 10, 10, 'w').line([(9, 10), (12, 7), (18, 6)], 'w')
mon = screen(Pix(), 3, 4, 26, 21, 'k').line([(7, 17), (11, 17), (13, 10), (16, 20), (18, 14), (20, 17), (25, 17)], 'l').raised(11, 25, 10, 4)
cam = Pix().raised(2, 9, 28, 18).box(11, 6, 10, 4, 'd', 'k').oval(10, 11, 13, 13, 'n').oval(13, 14, 7, 7, 'C', None).box(5, 12, 3, 2, 'y')
inst = Pix().raised(3, 17, 26, 12).box(6, 24, 14, 2, 'd').box(23, 24, 3, 2, 'l').box(14, 3, 4, 8, 'b').poly([(9, 10), (22, 10), (16, 16)], 'b', 'n')


def bin_(full):
    p = Pix()
    if full:
        p.poly([(9, 8), (13, 3), (17, 6), (21, 3), (24, 9)], 'w')
    p.poly([(7, 9), (25, 9), (23, 29), (9, 29)], 'g').oval(6, 6, 20, 6, 'w' if full else 'd')
    for x in (11, 15, 19):
        p.line([(x, 13), (x, 26)], 'd').line([(x + 1, 13), (x + 1, 26)], 'w')
    return p


logo = Pix().wave(0, 7, 32)
start = Pix().wave(0, 7, 32)
page = Pix().poly([(6, 2), (20, 2), (26, 8), (26, 29), (6, 29)], 'w').poly([(20, 2), (20, 8), (26, 8)], 'g')
for y in range(11, 27, 3):
    page.box(9, y, 14, 1, 'd')
home = Pix().poly([(16, 3), (29, 15), (3, 15)], 'm').box(6, 15, 20, 14, 'Y', 'k').box(13, 19, 6, 10, 'o', 'k').box(8, 18, 3, 4, 'c', 'k').box(21, 18, 3, 4, 'c', 'k')
desk = Pix().box(3, 5, 26, 18, 't', 'k').box(5, 8, 4, 4, 'w').box(5, 14, 4, 4, 'Y').box(4, 20, 24, 2, 'g').raised(11, 24, 10, 4)
apps = {'accessories-calculator kcalc org.kde.kcalc': calc, 'accessories-text-editor kate org.kde.kate kwrite': note, 'falkon internet-web-browser org.kde.falkon': globe, 'kolourpaint org.kde.kolourpaint': paint_,
        'meridian-install system-installer': inst, 'meridian-logo': logo, 'meridian-start': start, 'meridian-mixer': mixer, 'org.kde.discover plasmadiscover system-software-install': shop,
        'org.kde.dolphin system-file-manager': comp, 'org.kde.konsole utilities-terminal': term, 'org.kde.plasma-systemmonitor utilities-system-monitor': mon,
        'org.kde.spectacle spectacle': cam, 'preferences-system systemsettings': gear}
places = {'folder folder-open inode-directory folder-publicshare folder-templates': folder(), 'folder-documents': folder('doc'), 'folder-download folder-downloads': folder('down'),
          'folder-images folder-pictures': folder('pic'), 'folder-music': folder('music'), 'folder-video folder-videos': folder('video'), 'user-home': home, 'user-desktop': desk, 'user-trash': bin_(False), 'user-trash-full': bin_(True)}
mimes = {'text-plain text-x-generic': page}
idx = '[Icon Theme]\nName=Meridian Pixel\nComment=Pixel icons for the retro themes\nInherits=breeze,hicolor\nFollowsColorScheme=true\nDirectories=apps/scalable,places/scalable,mimetypes/scalable\n'
for ctx, group, cname in (('apps', apps, 'Applications'), ('places', places, 'Places'), ('mimetypes', mimes, 'MimeTypes')):
    idx += '\n[%s/scalable]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=%s\n' % (ctx, cname)
    for names, p in group.items():
        for n in names.split():
            put('icons/MeridianPixel/%s/scalable/%s.svg' % (ctx, n), p.svg())
put('icons/MeridianPixel/index.theme', idx)
# Meridian's own app icons over the glossy icons of that time
put('icons/Meridian7/index.theme', '[Icon Theme]\nName=Meridian 7\nComment=Glossy icons\nInherits=oxygen,breeze,hicolor\nDirectories=apps/scalable\n\n[apps/scalable]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Applications\n')
for n in ('meridian-install', 'meridian-logo', 'meridian-mixer', 'meridian-start', 'system-installer', 'org.kde.konsole', 'org.kde.discover', 'plasmadiscover', 'org.kde.falkon', 'falkon'):
    put('icons/Meridian7/apps/scalable/%s.svg' % n, open('icons/Meridian/apps/scalable/%s.svg' % n).read())


# ---------------------------------------------------------------- start buttons
def startbutton(path, text, w, thirty_one):
    im = Image.new('RGBA', (w, 22), P['g'])
    d = ImageDraw.Draw(im)
    for q in (flat31('#c0c0c0')(w, 22) if thirty_one else raised(w, 22)):
        d.rectangle([q[0], q[1], q[0] + q[2] - 1, q[1] + q[3] - 1], fill=q[4])
    wave = tiny(17)
    im.paste(wave, (5, 6), wave)
    d.fontmode = '1'
    d.text((25, 4), text, font=font(12, True), fill='#000')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.resize((w * 4, 88), Image.NEAREST).save(path, optimize=True)


startbutton('meridian/themes/start98.png', 'Start', 60, False)
startbutton('meridian/themes/start31.png', 'Programs', 88, True)
S = 256
yy, xx = np.mgrid[0:S * 2, 0:S * 2] / S - 1.0
rad = np.hypot(xx, yy)
base = np.zeros((S * 2, S * 2, 4))
glow = np.clip(1 - np.hypot(xx, yy - .75) / 1.25, 0, 1)[..., None]
col = np.array([18, 52, 110]) + glow * np.array([90, 170, 145])
col = np.where((rad > .9)[..., None], np.array([200, 224, 245]), col)
base[..., :3], base[..., 3] = col, np.clip((.985 - rad) * 90, 0, 1) * 255
orb = Image.fromarray(base.astype(np.uint8), 'RGBA')
w = LOGO.resize((350, round(350 * LOGO.height / LOGO.width)), Image.LANCZOS)
halo = Image.new('RGBA', orb.size, (255, 255, 255, 0))
halo.paste((255, 255, 255, 190), (81, 150), w)
orb.alpha_composite(halo.filter(ImageFilter.GaussianBlur(12)))
orb.alpha_composite(w, (81, 150))
shine = np.zeros((S * 2, S * 2, 4))
inside = (np.hypot(xx / .8, (yy + .52) / .42) < 1)
shine[..., :3], shine[..., 3] = 255, np.where(inside, np.clip(.62 - (yy + .9) * .62, 0, .62) * 255, 0)
orb.alpha_composite(Image.fromarray(shine.astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(3)))
orb.resize((128, 128), Image.LANCZOS).save('meridian/themes/orb.png', optimize=True)


# ---------------------------------------------------------------- wallpapers
def wallpaper(name, title, im):
    d = 'wallpapers/%s/' % name
    os.makedirs(d + 'contents/images', exist_ok=True)
    im.save(d + 'contents/images/2560x1600.png', optimize=True)
    im.convert('RGB').resize((400, 250), Image.LANCZOS).save(d + 'contents/screenshot.png', optimize=True)
    put(d + 'metadata.json', json.dumps({'KPlugin': {'Authors': [{'Name': 'Meridian OS'}], 'Id': name, 'Name': title, 'License': 'CC-BY-SA-4.0'}}))


W, H = 2560, 1600
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = xx / W, yy / H
a = np.zeros((H, W, 3), np.float32) + np.array([14, 62, 128], np.float32)
a += np.exp(-(((u - .5) / .42) ** 2 + ((v - .48) / .5) ** 2))[..., None] * np.array([30, 130, 118], np.float32)
a += np.exp(-(((u - .5) / .17) ** 2 + ((v - .46) / .22) ** 2))[..., None] * np.array([110, 62, 10], np.float32)
for k, (amp, ph, width, tint) in enumerate(((.10, 0, .05, (60, 90, 40)), (.13, .9, .09, (24, 70, 60)), (.08, 2.1, .035, (80, 100, 60)), (.16, 3.0, .12, (30, 40, 70)))):   # ribbons of light
    mid = .56 + k * .07 + amp * np.sin(u * 4.4 + ph)
    e = v - mid
    a += (np.where(e > 0, np.exp(-(e / width)), np.exp(-(e / .006) ** 2)) * (.35 + .65 * np.sin(u * np.pi)))[..., None] * np.array(tint, np.float32)
ang = np.arctan2(v - .46, u - .5)
a += (np.clip(np.sin(ang * 9 + 1) * np.sin(ang * 5), 0, 1) ** 2 * np.exp(-np.hypot(u - .5, v - .46) / .33) * 38)[..., None]
a += np.random.default_rng(7).normal(0, 1.1, (H, W, 1)).astype(np.float32)
seven = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
w = LOGO.resize((560, round(560 * LOGO.height / LOGO.width)), Image.LANCZOS)
halo = Image.new('RGBA', seven.size, (235, 250, 255, 0))
pos = (1000, 560)
halo.paste((235, 250, 255, 255), pos, w)
for blur, op in ((70, 1), (22, .8)):
    h = halo.filter(ImageFilter.GaussianBlur(blur))
    h.putalpha(h.getchannel('A').point(lambda z: int(z * op)))
    seven.alpha_composite(h)
seven.alpha_composite(w, pos)
wallpaper('Meridian7', 'Meridian 7', seven.convert('RGB'))
wallpaper('Meridian98', 'Meridian 98', Image.new('RGB', (W, H), '#008080'))
tile = Image.new('RGB', (32, 32), '#848484')   # small waves, as the tiled wallpapers of 1992
d = ImageDraw.Draw(tile)
for x in range(32):
    y = 8 + round(4 * np.sin(x / 32 * 2 * np.pi))
    for o, c in ((0, '#707070'), (1, '#989898')):
        d.point([(x, y + o), ((x + 16) % 32, y + o + 16)], fill=c)
tiled = Image.new('RGB', (W, H))
for x in range(0, W, 64):
    for y in range(0, H, 64):
        tiled.paste(tile.resize((64, 64), Image.NEAREST), (x, y))
wallpaper('Meridian31', 'Meridian 3.1', tiled.quantize(16))

# ---------------------------------------------------------------- desktop themes
for i, title, style, icons in (('7', 'Windows 7 style', 'Fusion', 'Meridian7'), ('98', 'Windows 98 style', 'Windows', 'MeridianPixel'), ('31', 'Windows 3.1 style', 'Windows', 'MeridianPixel')):
    d = 'plasma/look-and-feel/org.meridian.%s/' % i
    put(d + 'metadata.json', json.dumps({'KPlugin': {'Id': 'org.meridian.' + i, 'Name': 'Meridian ' + title, 'Description': title + ', drawn by Meridian OS', 'Version': '1.4', 'License': 'GPL-2.0', 'Authors': [{'Name': 'Meridian OS'}],
        'ServiceTypes': ['Plasma/LookAndFeel']}, 'X-Plasma-APIVersion': '2', 'KPackageStructure': 'Plasma/LookAndFeel'}))
    put(d + 'contents/defaults', '[kdeglobals][KDE]\nwidgetStyle=%s\n\n[kdeglobals][General]\nColorScheme=Meridian%s\n\n[kdeglobals][Icons]\nTheme=%s\n\n[plasmarc][Theme]\nname=Meridian%s\n\n[Wallpaper]\nImage=Meridian%s\n\n[kcminputrc][Mouse]\ncursorTheme=Breeze_Snow\n\n[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae\ntheme=__aurorae__svg__Meridian%s\n\n[KSplash]\nTheme=org.meridian.%s\n' % (style, i, icons, i, i, i, i))
print('done')
