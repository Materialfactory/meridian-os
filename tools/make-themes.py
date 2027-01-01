#!/usr/bin/python3
"""Draws the retro themes: colours, window frames, bars, icons, wallpapers. Run by hand after a change; the results are in files/.
Everything here is original artwork in the style of the time, with Meridian's own logo."""
import json, os, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE + '/../files/usr/share')
LOGO, WHITE = (q.crop(q.getbbox()) for q in (Image.open('plymouth/themes/meridian/logo%s.png' % n).convert('RGBA') for n in ('-blue', '')))   # for light and for dark places

a = np.array(WHITE)   # in white and pale blue, for bright blue places
front = (abs(a[..., :3].astype(int) - (127, 176, 247)).sum(2) < 90)   # the mountain in front
a[..., :3] = np.where(front[..., None], (178, 214, 255), (255, 255, 255))
PALE = Image.fromarray(a, 'RGBA')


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
colours('Meridian11', 'Meridian 11', '243,243,243', '255,255,255', '251,251,251', '27,27,27', '96,96,96', '0,103,192', '0,103,192', '255,255,255', '249,249,249',
        ('243,243,243', '27,27,27', '243,243,243', '140,140,140'))
colours('Meridian10', 'Meridian 10', '240,240,240', '255,255,255', '225,225,225', '0,0,0', '100,100,100', '0,120,215', '0,120,215', '255,255,255', '255,255,255',
        ('255,255,255', '0,0,0', '255,255,255', '145,145,145'))
colours('Meridianmac', 'Meridian Mac', '236,236,236', '255,255,255', '252,252,252', '38,38,38', '118,118,118', '0,122,255', '0,99,225', '255,255,255', '246,246,246',
        ('236,236,236', '60,60,60', '246,246,246', '168,168,168'))
colours('Meridianubuntu', 'Meridian Ubuntu', '235,235,235', '255,255,255', '246,246,246', '46,46,46', '110,110,110', '233,84,32', '233,84,32', '255,255,255', '40,40,40',
        ('235,235,235', '46,46,46', '250,250,250', '146,146,146'))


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


def rounded(prefix, sizes, radii, fill, lines, inner=(), pad=0, shade=0.0, pill=None, rim=None):
    """A frame with round corners, see-through where the fill is, and a soft shadow of width pad around it.
    lines: (inset, colour, opacity) along the outside; inner: (distance from the contents, colour, opacity)
    pill: (side, distance, thickness, colour), a mark in the stretched part of one side
    rim: (opacity at the top, right, bottom, left, of the light from above), the edge of a pane of glass"""
    l, t, rr, b = sizes
    top, bottom = radii
    M = 40
    W, H = 2 * pad + l + M + rr, 2 * pad + t + M + b
    dark = [(k, shade * (1 - k / (pad + 1)) ** 2.2) for k in range(1, pad + 1)]
    out = ''
    for n, cw, ch, R, sx, sy in (('topleft', l, t, top, 1, 1), ('topright', rr, t, top, -1, 1), ('bottomleft', l, b, bottom, 1, -1), ('bottomright', rr, b, bottom, -1, -1)):
        X, Y = pad if sx > 0 else W - pad, pad if sy > 0 else H - pad
        at = lambda x, y: '%g %g' % (X + sx * x, Y + sy * y)
        turn = 1 if sx * sy > 0 else 0

        def edge(i):   # the outline, i inside the frame (or outside when negative)
            q = max(R - i, .01)
            return 'M%sL%sA%g %g 0 0 %d %sL%s' % (at(i, ch), at(i, R), q, q, turn, at(R, i), at(cw, i))

        def ring(i):   # one pixel wide, from i to i + 1 inside
            q = max(R - i - 1, .01)
            return edge(i) + 'L%sL%sA%g %g 0 0 %d %sL%sz' % (at(cw, i + 1), at(R, i + 1), q, q, 1 - turn, at(i + 1, R), at(i + 1, ch))
        g = r(X - pad if sx > 0 else X - cw, Y - pad if sy > 0 else Y - ch, cw + pad, ch + pad, '#000', 'fill-opacity="0"')
        g += '<path d="%sL%sz" fill="%s"/>' % (edge(0), at(cw, ch), fill)
        g += ''.join('<path d="%s" fill="#000" fill-opacity="%.3f"/>' % (ring(-k), a) for k, a in dark)
        g += ''.join('<path d="%s" fill="%s" fill-opacity="%g"/>' % (ring(i), c, a) for i, c, a in lines)
        if rim:   # the light runs around the corner, from the strength of one side to that of the other
            v, h_ = rim[3 if sx > 0 else 1], rim[0 if sy > 0 else 2]
            i = 'rim-%s%s' % (prefix, n)
            g += '<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%g" y1="%g" x2="%g" y2="%g"><stop offset=".15" stop-color="#fff" stop-opacity="%g"/><stop offset=".85" stop-color="#fff" stop-opacity="%g"/></linearGradient>' % (i, X, Y + sy * ch, X + sx * cw, Y, v, h_)
            g += '<path d="%s" fill="url(#%s)"/><path d="%s" fill="url(#%s)" fill-opacity=".28"/>' % (ring(0), i, ring(1), i)
            if sy > 0:
                g += '<linearGradient id="%s-l" gradientUnits="userSpaceOnUse" x1="0" y1="%g" x2="0" y2="%g"><stop offset="0" stop-color="#fff" stop-opacity="%g"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><path d="%sL%sz" fill="url(#%s-l)"/>' % (i, Y, Y + ch, rim[4], edge(0), at(cw, ch), i)
        for k, c, a in inner:
            for x, yy_, w, h in ((cw - k - 1, ch - k - 1, k + 1, 1), (cw - k - 1, ch - k, 1, k)):
                if h > 0:
                    g += r(X + x if sx > 0 else X - x - w, Y + yy_ if sy > 0 else Y - yy_ - h, w, h, c, 'fill-opacity="%g"' % a)
        out += '<g id="%s%s" shape-rendering="auto">%s</g>' % (prefix, n, g)
    for n, s_, vertical, near in (('top', t, True, True), ('bottom', b, True, False), ('left', l, False, True), ('right', rr, False, False)):
        bars = [(0, s_, fill, 1)] + [(-k, 1, '#000', a) for k, a in dark] + [(i, 1, c, a) for i, c, a in lines] + [(s_ - k - 1, 1, c, a) for k, c, a in inner]
        g = ''
        for d_, w, c, a in bars:
            if vertical:
                yy_ = pad + d_ if near else H - pad - d_ - w
                g += r(pad + l, yy_, M, w, c, 'fill-opacity="%.3f"' % a if a != 1 else '')
            else:
                x = pad + d_ if near else W - pad - d_ - w
                g += r(x, pad + t, w, M, c, 'fill-opacity="%.3f"' % a if a != 1 else '')
        if rim:
            a = rim[{'top': 0, 'right': 1, 'bottom': 2, 'left': 3}[n]]
            for d_, a in ((0, a), (1, a * .28)):
                g += r(pad + l, pad + d_ if near else H - pad - d_ - 1, M, 1, '#fff', 'fill-opacity="%.3f"' % a) if vertical else r(pad + d_ if near else W - pad - d_ - 1, pad + t, 1, M, '#fff', 'fill-opacity="%.3f"' % a)
            if n == 'top':
                g += '<linearGradient id="rim-%stop" gradientUnits="userSpaceOnUse" x1="0" y1="%g" x2="0" y2="%g"><stop offset="0" stop-color="#fff" stop-opacity="%g"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>' % (prefix, pad, pad + t, rim[4]) + r(pad + l, pad, M, t, 'url(#rim-%stop)' % prefix)
        if pill and pill[0] == n:
            _, off, thick, c = pill
            g += r(pad + l, H - pad - off - thick, M, thick, c) if n == 'bottom' else r(pad + off, pad + t, thick, M, c)
        out += '<g id="%s%s">%s</g>' % (prefix, n, g)
    out += '<g id="%scenter">%s</g>' % (prefix, r(pad + l, pad + t, M, M, fill))
    out += '<rect id="%shint-stretch-borders" x="%g" y="0" width="2" height="2" fill="#f0f" fill-opacity="0.01"/>' % (prefix, W + 4)
    return out, W + 10, H + 6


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
    put(d + 'metadata.desktop', '[Desktop Entry]\nName=%s\nComment=%s\nX-KDE-PluginInfo-Author=Meridian OS\nX-KDE-PluginInfo-Name=%s\nX-KDE-PluginInfo-Version=1.5\nX-KDE-PluginInfo-License=GPL-2.0\n' % (title, title, name))
    body, y = '', 0
    for state in ('decoration-', 'decoration-inactive-'):
        made = frame(state != 'decoration-')
        g, w, h = nine(state, *made) if len(made) == 2 else rounded(state, **made)
        body += '<g transform="translate(0 %d)">%s</g>' % (y, g)
        y += round(h) + 20
    if len(made) != 2:   # where the background may be blurred
        g, w, h = rounded('mask-', made['sizes'], made['radii'], '#000', ())
        body += '<g transform="translate(0 %d)">%s</g>' % (y, g)
        y += round(h) + 20
    for state, fill in (('decoration-maximized-center', maxi[0]), ('decoration-maximized-inactive-center', maxi[1])):
        body += '<g transform="translate(0 %d)"><g id="%s">%s</g></g>' % (y, state, ''.join(clip((0, 0, 100, 60), s) for s in fill))
        y += 70
    put(d + 'decoration.svg', svg(180, y, body, defs))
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
    """three buttons joined into one strip that hangs from the edge of the window"""
    red = b == 'close' and s in ('active', 'hover', 'hover-inactive', 'pressed')
    k = ('r' if red else 'b') + {'hover': 'h', 'hover-inactive': 'h', 'pressed': 'p'}.get(s, 'n')
    pale = s in ('inactive', 'deactivated')
    left, right = 5 if b == 'minimize' else 0, 5 if b == 'close' else 0
    x0, x1 = .5, w + (.5 if b != 'close' else -.5)   # each shares its right line with the next one

    def shape(i, f):   # i: how far inside
        l, r_, bot = x0 + i, x1 - i, h - .5 - i
        a, c = max(0, left - i), max(0, right - i)
        return 'M%g %gH%gV%gQ%g %g %g %gH%gQ%g %g %g %gZ' % (l, i, r_, bot - c, r_, bot, r_ - c, bot, l + a, l, bot, l, bot - a) if f else ''
    out = '<g shape-rendering="auto"><path d="%s" fill="url(#%s)" fill-opacity="%s" stroke="%s" stroke-opacity="%s" stroke-width="1"/>' % (shape(0, 1), k, '.35' if pale else '1', '#3a0d08' if red else '#1c2f42', '.55' if pale else '.9')
    out += '<path d="%s" fill="none" stroke="#fff" stroke-opacity="%s" stroke-width="1"/>' % (shape(1, 1), '.3' if pale else '.45')
    c, m = w / 2, h / 2 - .5
    ink, line = ('#ffffff', '#33424f') if not pale else ('#eef3f8', '#6d7d8c')
    st = 'fill="%s" stroke="%s" stroke-width="1" stroke-linejoin="round"' % (ink, line)
    if b == 'close':
        x = 'M%g %gl3.600 0 2.400 2.600 2.400-2.600 3.600 0-4 4.400 4 4.400-3.600 0-2.400-2.600-2.400 2.600-3.600 0 4-4.400z' % (c - 6, m - 4.4)
        out += '<path d="%s" fill="%s" stroke="%s" stroke-width="1.100" stroke-linejoin="round"/>' % (x, ink, '#4a1d17' if red else line)
    elif b == 'minimize':
        out += '<rect x="%g" y="%g" width="12" height="4" rx=".8" %s/>' % (c - 6, m + 1, st)
    elif b == 'maximize':
        out += '<path fill-rule="evenodd" d="M%g %gh12v9.500h-12zm3.500 3.300v2.900h5v-2.900z" %s/>' % (c - 6, m - 4.8, st)
    elif b == 'restore':
        out += '<path fill-rule="evenodd" d="M%g %gh9v7h-9zm2.600 2.600v1.800h3.800v-1.800z" %s/><path fill-rule="evenodd" d="M%g %gh9v7h-9zm2.600 2.600v1.800h3.800v-1.800z" %s/>' % (c - 3, m - 5.5, st, c - 6, m - 1.8, st)
    else:
        out += '<circle cx="%g" cy="%g" r="3" %s/>' % (c, m, st)
    return out + '</g>'


def vert(i, a, b, c, d):
    return grad(i, [(0, a, .92), (.44, b, .88), (.47, c, .9), (1, d, .92)], False, 0, 20)


PAD = 22


def frame7(inactive):
    k = 'i' if inactive else 'a'
    return dict(sizes=(8, 30, 8, 8), radii=(8, 8), fill='url(#g%s)' % k, pad=PAD, shade=.16 if inactive else .30, lines=((0, '#1b2a39', .75), (1, '#ffffff', .55)), inner=((1, '#ffffff', .5), (0, '#22384d', .8)))


pads = dict(PaddingTop=PAD, PaddingBottom=PAD, PaddingLeft=PAD, PaddingRight=PAD)
glass = [grad('g' + k, [(0, a, .88), (.17, b, .78), (.19, c, .76), (.4, d, .8), (1, d, .8)], False, PAD, 78 + PAD) for k, a, b, c, d in
         (('a', '#a9c3dd', '#7fa2c6', '#6e94bb', '#88aacb'), ('i', '#cbdae9', '#afc4d9', '#a6bdd4', '#b8cbde'))]
aurorae('Meridian7', 'Meridian 7', dict(ActiveTextColor='0,0,0,255', InactiveTextColor='80,88,98,255', TitleAlignment='Left', Animation=120, BorderLeft=8, BorderRight=8, BorderBottom=8,
        TitleEdgeTop=1, TitleEdgeBottom=5, TitleEdgeLeft=9, TitleEdgeRight=7, TitleEdgeTopMaximized=0, TitleEdgeBottomMaximized=3, TitleEdgeLeftMaximized=6, TitleEdgeRightMaximized=2,
        TitleBorderLeft=4, TitleBorderRight=6, TitleHeight=24, ButtonWidth=28, ButtonWidthClose=48, ButtonHeight=20, ButtonSpacing=0, ButtonMarginTop=0, Shadow='true', **pads),
        frame7, ''.join(glass) + ''.join(q.replace('id="g', 'id="m').replace('y1="%d"' % PAD, 'y1="0"') for q in glass) + vert('bn', '#c9d8e6', '#94abc2', '#5c7894', '#a3c0da') + vert('bh', '#d5eefc', '#7cc0ea', '#1f7fc4', '#6fdcff') + vert('bp', '#7fa4bd', '#4a7899', '#164a70', '#3f8fba') +
        vert('rn', '#e3a99c', '#cb6a57', '#a92a17', '#d98468') + vert('rh', '#f9c0b0', '#ee7259', '#d3230a', '#ffa56a') + vert('rp', '#c08073', '#99402f', '#6e1405', '#a5502f'),
        ([(0, 0, 100, 60, 'url(#ma)')], [(0, 0, 100, 60, 'url(#mi)')]), but7, lambda b: 48 if b == 'close' else 28, 20)


def but11(b, s, w, h):
    hot, down, pale = s in ('hover', 'hover-inactive'), s == 'pressed', s in ('inactive', 'deactivated')
    out, ink = '<g shape-rendering="auto">', '#8c8c8c' if pale else '#1b1b1b'
    if b == 'close':
        if hot or down:
            out += '<path d="M0 0H%gA7 7 0 0 1 %g 7V%gH0z" fill="%s"/>' % (w - 7, w, h, '#c42b1c' if hot else '#c84a3e')
            ink = '#ffffff'
        out += '<path d="M%g %gl10 10m0-10l-10 10" stroke="%s" stroke-width="1.1" fill="none"/>' % (w / 2 - 5, h / 2 - 5, ink)
        return out + '</g>'
    if hot or down:
        out += r(0, 0, w, h, '#000', 'fill-opacity="%s"' % ('.055' if hot else '.035'))
    x, y = w / 2 - 5, h // 2 - 5
    line = 'stroke="%s" stroke-width="1" fill="none"' % ink
    if b == 'minimize':
        out += r(x, y + 5, 10, 1, ink, 'shape-rendering="crispEdges"')
    elif b == 'maximize':
        out += '<rect x="%g" y="%g" width="9" height="9" rx="1.5" %s/>' % (x + .5, y + .5, line)
    elif b == 'restore':
        out += '<rect x="%g" y="%g" width="7" height="7" rx="1.5" %s/><path d="M%g %gh4.500q2 0 2 2v4.500" %s/>' % (x + .5, y + 2.5, line, x + 3, y + .5, line)
    else:
        out += '<circle cx="%g" cy="%g" r="3" %s/>' % (w / 2, h / 2, line)
    return out + '</g>'


frame11 = lambda inactive: dict(sizes=(9, 33, 9, 9), radii=(8, 8), fill='#f3f3f3', pad=PAD, shade=.12 if inactive else .24, lines=((0, '#8a8f98', .45 if inactive else .7),))
aurorae('Meridian11', 'Meridian 11', dict(ActiveTextColor='27,27,27,255', InactiveTextColor='140,140,140,255', TitleAlignment='Left', Animation=100, BorderLeft=1, BorderRight=1, BorderBottom=8,
        TitleEdgeTop=1, TitleEdgeBottom=0, TitleEdgeLeft=10, TitleEdgeRight=1, TitleEdgeTopMaximized=0, TitleEdgeBottomMaximized=0, TitleEdgeLeftMaximized=10, TitleEdgeRightMaximized=0,
        TitleBorderLeft=8, TitleBorderRight=6, TitleHeight=32, ButtonWidth=46, ButtonWidthMenu=16, ButtonHeight=32, ButtonSpacing=0, ButtonMarginTop=0, Shadow='true', **pads),
        frame11, '', ([(0, 0, 100, 60, '#f3f3f3')], [(0, 0, 100, 60, '#f3f3f3')]), but11, lambda b: 46, 32)


def but10(b, s, w, h):
    hot, down, pale = s in ('hover', 'hover-inactive'), s == 'pressed', s in ('inactive', 'deactivated')
    out, ink = '', '#999999' if pale else '#000000'
    if hot or down:
        out = r(0, 0, w, h, *(('#e81123' if hot else '#f1707a',) if b == 'close' else ('#000', 'fill-opacity="%s"' % ('.10' if hot else '.20'))))
        ink = '#ffffff' if b == 'close' else ink
    x, y = w // 2 - 5, h // 2 - 5
    if b == 'close':
        return out + '<path shape-rendering="auto" d="M%g %gl9.500 9.500m0-9.500l-9.500 9.500" stroke="%s" stroke-width="1" fill="none"/>' % (x + .3, y + .3, ink)
    if b == 'minimize':
        return out + r(x, y + 5, 10, 1, ink)
    box = lambda X, Y, n: r(X, Y, n, 1, ink) + r(X, Y + n - 1, n, 1, ink) + r(X, Y, 1, n, ink) + r(X + n - 1, Y, 1, n, ink)
    if b == 'maximize':
        return out + box(x, y, 10)
    if b == 'restore':
        return out + box(x, y + 2, 8) + r(x + 2, y, 8, 1, ink) + r(x + 9, y, 1, 8, ink) + r(x + 2, y, 1, 2, ink) + r(x + 8, y + 7, 1, 1, ink)
    return out + box(x + 3, y + 3, 4)


frame10 = lambda inactive: dict(sizes=(4, 32, 4, 4), radii=(0, 0), fill='#ffffff', pad=PAD, shade=.10 if inactive else .26, lines=((0, '#8d8d8d' if inactive else '#4a4f57', .7),))
aurorae('Meridian10', 'Meridian 10', dict(ActiveTextColor='0,0,0,255', InactiveTextColor='145,145,145,255', TitleAlignment='Left', Animation=80, BorderLeft=1, BorderRight=1, BorderBottom=1,
        TitleEdgeTop=1, TitleEdgeBottom=0, TitleEdgeLeft=8, TitleEdgeRight=1, TitleEdgeTopMaximized=0, TitleEdgeBottomMaximized=0, TitleEdgeLeftMaximized=8, TitleEdgeRightMaximized=0,
        TitleBorderLeft=6, TitleBorderRight=6, TitleHeight=30, ButtonWidth=46, ButtonWidthMenu=16, ButtonHeight=30, ButtonSpacing=0, ButtonMarginTop=0, Shadow='true', **pads),
        frame10, '', ([(0, 0, 100, 60, '#ffffff')], [(0, 0, 100, 60, '#ffffff')]), but10, lambda b: 46, 30)


def butmac(b, s, w, h):
    """round lights; their signs show under the mouse"""
    fill, line, ink = {'close': ('#ff5f57', '#e0443e', '#7a1410'), 'minimize': ('#febc2e', '#dea123', '#8a5400')}.get(b, ('#28c840', '#1aab29', '#0a5a12'))
    if s in ('inactive', 'deactivated'):
        fill, line = '#d5d5d5', '#c0c0c0'
    elif s == 'pressed':
        fill = line
    c, m = w / 2, h / 2
    out = '<g shape-rendering="auto"><circle cx="%g" cy="%g" r="5.750" fill="%s" stroke="%s" stroke-width=".5"/>' % (c, m, fill, line)
    if s in ('hover', 'hover-inactive', 'pressed'):
        out += {'close': '<path d="M%g %gl5 5m0-5l-5 5" stroke="%s" stroke-width="1.300" stroke-linecap="round" fill="none"/>' % (c - 2.5, m - 2.5, ink),
                'minimize': '<path d="M%g %gh6" stroke="%s" stroke-width="1.400" stroke-linecap="round" fill="none"/>' % (c - 3, m, ink)}.get(
                b, '<path d="M%g %gh3.800l-3.800 3.800zM%g %gh-3.800l3.800-3.800z" fill="%s"/>' % (c - 2.9, m - 2.9, c + 2.9, m + 2.9, ink))
    return out + '</g>'


framemac = lambda inactive: dict(sizes=(12, 32, 12, 12), radii=(10, 10), fill='#f6f6f6' if inactive else '#ececec', pad=PAD, shade=.16 if inactive else .36, lines=((0, '#000000', .20),))
aurorae('Meridianmac', 'Meridian Mac', dict(ActiveTextColor='60,60,60,255', InactiveTextColor='168,168,168,255', TitleAlignment='Center', Animation=80, BorderLeft=1, BorderRight=1, BorderBottom=9,
        TitleEdgeTop=4, TitleEdgeBottom=4, TitleEdgeLeft=9, TitleEdgeRight=9, TitleEdgeTopMaximized=4, TitleEdgeBottomMaximized=4, TitleEdgeLeftMaximized=9, TitleEdgeRightMaximized=9,
        TitleBorderLeft=6, TitleBorderRight=6, TitleHeight=22, ButtonWidth=14, ButtonHeight=14, ButtonSpacing=6, ButtonMarginTop=4, Shadow='true', **pads),
        framemac, '', ([(0, 0, 100, 60, '#ececec')], [(0, 0, 100, 60, '#f6f6f6')]), butmac, lambda b: 14, 14)


def butubuntu(b, s, w, h):
    pale = s in ('inactive', 'deactivated')
    c, ink = w / 2, '#8f8f8f' if pale else '#2e2e2e'
    out = '<g shape-rendering="auto"><circle cx="%g" cy="%g" r="%g" fill="#000" fill-opacity="%s"/>' % (c, h / 2, w / 2, {'hover': '.16', 'hover-inactive': '.14', 'pressed': '.27'}.get(s, '.05' if pale else '.10'))
    line = 'fill="none" stroke="%s" stroke-width="1.700"' % ink
    x, y = c - 4, h / 2 - 4
    out += {'close': '<path d="M%g %gl8 8m0-8l-8 8" %s/>', 'minimize': '<path d="M%g %gm0 7.500h8" %s/>', 'maximize': '<path d="M%g %gh8v8h-8z" %s/>',
            'restore': '<path d="M%g %gm0 2h6v6h-6zm2-2h6v6" %s/>'}.get(b, '<path d="M%g %gm2 4h4" %s/>') % (x, y, line)
    return out + '</g>'


frameubuntu = lambda inactive: dict(sizes=(13, 38, 13, 11), radii=(12, 10), fill='#fafafa' if inactive else '#ebebeb', pad=PAD, shade=.14 if inactive else .28, lines=((0, '#000000', .16),))
aurorae('Meridianubuntu', 'Meridian Ubuntu', dict(ActiveTextColor='46,46,46,255', InactiveTextColor='146,146,146,255', TitleAlignment='Center', Animation=100, BorderLeft=1, BorderRight=1, BorderBottom=9,
        TitleEdgeTop=6, TitleEdgeBottom=6, TitleEdgeLeft=10, TitleEdgeRight=9, TitleEdgeTopMaximized=6, TitleEdgeBottomMaximized=6, TitleEdgeLeftMaximized=10, TitleEdgeRightMaximized=9,
        TitleBorderLeft=6, TitleBorderRight=6, TitleHeight=26, ButtonWidth=24, ButtonHeight=24, ButtonSpacing=11, ButtonMarginTop=1, Shadow='true', **pads),
        frameubuntu, '', ([(0, 0, 100, 60, '#ebebeb')], [(0, 0, 100, 60, '#fafafa')]), butubuntu, lambda b: 24, 24)


# ---------------------------------------------------------------- bars, task buttons, pop-ups (Plasma theme)
def margins(prefix, l, t, rr, b, y):
    return ''.join('<rect id="%shint-%s-margin" x="%d" y="%d" width="%g" height="%g" fill="#f0f" fill-opacity="0.01"/>' % (prefix, n, 200 + i * 12, y, w, h)
                   for i, (n, w, h) in enumerate((('left', l, 4), ('top', 4, t), ('right', rr, 4), ('bottom', 4, b))))


def sheet(path, items, defs=''):
    body, y = '', 0
    for prefix, *how, m in items:
        g, w, h = rounded(prefix, **how[0]) if len(how) == 1 else nine(prefix, *how)
        body += '<g transform="translate(0 %d)">%s</g>' % (y, g)
        if m:
            body += margins(prefix, *m, y)
        y += h + 10
    put(path, svg(260, y, body, defs))


def plasma(name, title, panel, tasks, popup, tip, defs='', light=None, blur=False, sides=(), frost=()):
    """light: (text, dim, accent, background) of bars and pop-ups, when they differ from the windows"""
    d = 'plasma/desktoptheme/%s/' % name
    if light:
        text, dim, accent, back = light
        put(d + 'colors', ''.join('[Colors:%s]\nBackgroundNormal=%s\nBackgroundAlternate=%s\nForegroundNormal=%s\nForegroundInactive=%s\nForegroundActive=%s\nForegroundLink=%s\nForegroundVisited=%s\nForegroundNegative=230,80,70\nForegroundNeutral=240,170,40\nForegroundPositive=80,190,100\nDecorationFocus=%s\nDecorationHover=%s\n\n'
                                  % ((n, back, back, text, dim) + (accent,) * 5) for n in ('Window', 'View', 'Button', 'Tooltip', 'Complementary', 'Header')) +
            '[Colors:Selection]\nBackgroundNormal=%s\nBackgroundAlternate=%s\nForegroundNormal=255,255,255\nForegroundInactive=230,230,230\nForegroundActive=255,255,255\nDecorationFocus=%s\nDecorationHover=%s\n' % ((accent,) * 4))
    put(d + 'metadata.json', json.dumps({'KPlugin': {'Authors': [{'Name': 'Meridian OS'}], 'Id': name, 'Name': title, 'License': 'GPL-2.0', 'Version': '1.5.0', 'EnabledByDefault': True}, 'X-Plasma-API': '5.0'}))
    put(d + 'metadata.desktop', '[Desktop Entry]\nName=%s\nType=Service\nX-KDE-PluginInfo-Name=%s\nX-KDE-PluginInfo-Version=1.5.0\nX-KDE-PluginInfo-License=GPL-2.0\nX-Plasma-API=5.0\n' % (title, name))
    put(d + 'plasmarc', '[ContrastEffect]\nenabled=false\n\n[AdaptiveTransparency]\nenabled=false\n\n[BlurBehindEffect]\nenabled=%s\n' % ('true' if blur else 'false'))
    sheet(d + 'widgets/panel-background.svg', [('',) + panel] + [(p,) + v for p, v in sides], defs)
    sheet(d + 'widgets/tasks.svg', [(p,) + v for p, v in tasks], defs)
    sheet(d + 'dialogs/background.svg', [('',) + popup], defs)
    sheet(d + 'widgets/tooltip.svg', [('',) + tip], defs)
    # frosted glass; KDE takes these only where it can blur what is behind them
    for f, v in zip(('widgets/panel-background', 'dialogs/background', 'widgets/tooltip'), frost):
        sheet(d + 'translucent/%s.svg' % f, [('',) + v])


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


plasma('Meridian31', 'Meridian 3.1', ((2, 3, 2, 2), lambda W, H: [(0, 0, W, H, '#c0c0c0', 'fill-opacity="0.004"')], (2, 4, 2, 2)),
       [('normal-', ((3, 3, 3, 3), flat31('#c0c0c0'), m)), ('minimized-', ((3, 3, 3, 3), flat31('#c0c0c0'), m)), ('hover-', ((3, 3, 3, 3), flat31('#d4d4d4'), m)), ('focus-', ((3, 3, 3, 3), flat31('#ffffff'), m)),
        ('attention-', ((3, 3, 3, 3), flat31('#ffff80'), m)), ('progress-', ((3, 3, 3, 3), prog('#8080ff'), m))],
       ((2, 2, 2, 2), lambda W, H: [(0, 0, W, H, '#000'), (2, 2, W - 4, H - 4, '#fff')], (4, 4, 4, 4)), ((1, 1, 1, 1), boxed('#ffffe1'), (6, 6, 6, 6)))


def glassbutton(fill, line, shine='#ffffff'):
    return lambda W, H: [(1, 0, W - 2, H, line, 'fill-opacity="0.75"'), (0, 1, W, H - 2, line, 'fill-opacity="0.4"'), (1, 1, W - 2, H - 2, shine, 'fill-opacity="0.35"'), (2, 2, W - 4, H - 4, 'url(#%s)' % fill)]


defs7 = grad('bar', [(0, '#6d93b3', .82), (.1, '#3a617f', .84), (.5, '#1d4362', .86), (.52, '#143651', .88), (1, '#1f4f74', .86)], False, 1, 41) + \
    grad('tn', [(0, '#d9ecfa', .42), (.48, '#9cc4e0', .26), (.52, '#5d8fb4', .2), (1, '#a9d4ee', .34)], False, 0, 40) + \
    grad('th', [(0, '#f1fbff', .62), (.48, '#b8e2f8', .44), (.52, '#6db6de', .4), (1, '#c4f0ff', .66)], False, 0, 40) + \
    grad('tf', [(0, '#ffffff', .66), (.48, '#d3e8f6', .5), (.52, '#a3c8e0', .42), (1, '#d5eefb', .58)], False, 0, 40) + \
    grad('ta', [(0, '#fff0c8', .9), (.48, '#ffcf73', .8), (.52, '#f3a62c', .8), (1, '#ffdb8e', .9)], False, 0, 40) + \
    grad('pop', [(0, '#3d617d', .95), (1, '#1d3e58', .95)], False, 0, 60)
k = (3, 3, 3, 3)
plasma('Meridian7', 'Meridian 7', ((2, 2, 2, 1), lambda W, H: [(0, 0, W, 1, '#0c1d2b', 'fill-opacity="0.9"'), (0, 1, W, 1, '#d8ecfa', 'fill-opacity="0.55"'), (0, 2, W, H - 2, 'url(#bar)')], (2, 2, 2, 1)),
       [('normal-', (k, glassbutton('tn', '#0b1c29'), m)), ('minimized-', (k, glassbutton('tn', '#0b1c29'), m)), ('hover-', (k, glassbutton('th', '#0b1c29'), m)),
        ('focus-', (k, glassbutton('tf', '#0b1c29'), m)), ('attention-', (k, glassbutton('ta', '#5b3a05'), m)), ('progress-', (k, prog('#5fd06f'), m))],
       ((4, 4, 4, 4), lambda W, H: [(0, 0, W, H, '#0a1722'), (1, 1, W - 2, H - 2, '#8fb2cb'), (2, 2, W - 4, H - 4, 'url(#pop)')], (7, 7, 7, 7)),
       ((2, 2, 2, 2), lambda W, H: [(0, 0, W, H, '#767676'), (1, 1, W - 2, H - 2, '#24435b')], (6, 6, 6, 6)), defs7, light=('255,255,255', '190,210,225', '120,195,245', '30,62,88'), blur=True)


def soft(fill, a, rad, side=(4, 4), line=None, pill=None, rim=None):
    """a round, see-through shape; side: how large the parts beside the stretched ones are"""
    x, y = side
    fill = fill if a == 1 else fill + '" fill-opacity="%g' % a
    return dict(sizes=(x, y, x, y), radii=(rad, rad), fill=fill, lines=line and (line,) or (), pill=pill, rim=rim)


m = (6, 4, 6, 4)
under = lambda half, c: dict(side=(half, 6), pill=('bottom', 1, 3, c))
plasma('Meridian11', 'Meridian 11', ((2, 2, 2, 1), lambda W, H: [(0, 0, W, 1, '#b9c4d2', 'fill-opacity="0.8"'), (0, 1, W, H - 1, '#eef3fa', 'fill-opacity="0.93"')], (2, 2, 2, 1)),
       [('normal-', (soft('#ffffff', 0, 4, **under(20, '#8a8f98')), m)), ('minimized-', (soft('#ffffff', 0, 4, **under(20, '#8a8f98')), m)), ('hover-', (soft('#ffffff', .7, 4, **under(20, '#8a8f98')), m)),
        ('launcher-hover-', (soft('#ffffff', .7, 4, (6, 6)), m)), ('focus-', (soft('#ffffff', .85, 4, **under(15, '#0067c0')), m)), ('attention-', (soft('#f7d7a8', .9, 4, **under(15, '#c8501e')), m)), ('progress-', (soft('#7cc68a', .5, 4, (6, 6)), m))],
       (soft('#f6f8fb', .985, 8, (9, 9), (0, '#aeb6c2', .8)), (8, 8, 8, 8)), (soft('#f9f9f9', 1, 4, (5, 5), (0, '#b4b8be', 1)), (7, 6, 7, 6)), light=('27,27,27', '92,96,102', '0,103,192', '243,246,250'), blur=True)

plasma('Meridianmac', 'Meridian Mac', ((2, 3, 2, 2), lambda W, H: [(0, 0, W, H, '#ffffff', 'fill-opacity="0.004"')], (0, 0, 0, 0)),
       [(p + '-', (soft('#000000', a, 6, (7, 7)), (6, 4, 6, 4))) for p, a in (('normal', 0), ('minimized', 0), ('hover', .08), ('focus', .12), ('attention', .2), ('progress', .1))],
       (soft('#f4f4f6', .97, 12, (13, 13), (0, '#9a9a9e', .55)), (10, 10, 10, 10)), (soft('#ececee', .98, 6, (7, 7), (0, '#a8a8ac', .7)), (8, 5, 8, 5)), light=('30,30,30', '110,110,112', '0,122,255', '240,240,242'),
       sides=[('north-', ((2, 2, 2, 2), lambda W, H: [(0, 0, W, H, '#f7f9fb', 'fill-opacity="0.62"')], (4, 1, 4, 1)))])


def task10(back, a, line, inset):
    """flat, with a line along the lower edge"""
    return ((5, 2, 5, 3), lambda W, H: [(0, 0, W, H, back, 'fill-opacity="%g"' % a), (inset, H - 2, W - 2 * inset, 2, line)], (5, 4, 5, 4))


plasma('Meridian10', 'Meridian 10', ((2, 2, 2, 1), lambda W, H: [(0, 0, W, H, '#101215', 'fill-opacity="0.94"')], (0, 0, 0, 0)),
       [('normal-', task10('#ffffff', 0, '#76b9ed', 4)), ('minimized-', task10('#ffffff', 0, '#76b9ed', 4)), ('hover-', task10('#ffffff', .11, '#76b9ed', 0)), ('launcher-hover-', task10('#ffffff', .11, 'none', 0)),
        ('focus-', task10('#ffffff', .20, '#76b9ed', 0)), ('attention-', task10('#e8812c', .55, '#ffb066', 0)), ('progress-', task10('#3fb950', .45, '#76b9ed', 0))],
       ((1, 1, 1, 1), boxed('#2b2b2b', '#4a4a4a'), (8, 8, 8, 8)), ((1, 1, 1, 1), boxed('#2b2b2b', '#767676'), (7, 5, 7, 5)), light=('255,255,255', '172,172,172', '118,185,237', '43,43,43'), blur=True)

dot = lambda c: dict(side=(6, 28), pill=('left', 0, 4, c))
plasma('Meridianubuntu', 'Meridian Ubuntu', ((2, 2, 2, 2), lambda W, H: [(0, 0, W, H, '#1c1c1c', 'fill-opacity="0.86"')], (3, 5, 3, 5)),
       [('normal-', (soft('#ffffff', 0, 6, **dot('#e95420')), (5, 5, 5, 5))), ('minimized-', (soft('#ffffff', 0, 6, **dot('#e95420')), (5, 5, 5, 5))), ('hover-', (soft('#ffffff', .12, 6, **dot('#e95420')), (5, 5, 5, 5))),
        ('launcher-hover-', (soft('#ffffff', .12, 6, (7, 7)), (5, 5, 5, 5))), ('focus-', (soft('#ffffff', .19, 6, **dot('#e95420')), (5, 5, 5, 5))), ('attention-', (soft('#e95420', .45, 6, **dot('#ffffff')), (5, 5, 5, 5))),
        ('progress-', (soft('#e95420', .4, 6, (7, 7)), (5, 5, 5, 5)))],
       (soft('#363636', .99, 14, (15, 15), (0, '#565656', .9)), (10, 10, 10, 10)), (soft('#303030', .98, 8, (9, 9)), (9, 7, 9, 7)), light=('246,246,246', '176,176,176', '240,110,64', '42,42,42'),
       sides=[('north-', ((2, 2, 2, 2), lambda W, H: [(0, 0, W, H, '#131313')], (4, 1, 4, 1)))])

# the Default theme: floating islands of dark or light glass
for name, title, back, a, line, la, over, text in (('MeridianNight', 'Meridian Night', '#141a26', .86, '#ffffff', .16, '#ffffff', ('238,241,245', '165,174,187', '90,150,255', '24,30,42')),
                                                   ('MeridianDay', 'Meridian Day', '#f7f9fd', .88, '#1b2b52', .16, '#1b2b52', ('27,32,42', '90,99,114', '38,80,208', '246,248,252'))):
    glow = '#5fa8ff' if name == 'MeridianNight' else '#2650d0'
    line_ = lambda half, c: dict(side=(half, 6), pill=('bottom', 1, 3, c))
    plasma(name, title, (soft(back, a, 18, (19, 19), (0, line, la)), (6, 4, 6, 4)),
           [('normal-', (soft(over, 0, 10, **line_(20, '#8d97a6')), m)), ('minimized-', (soft(over, 0, 10, **line_(20, '#8d97a6')), m)), ('hover-', (soft(over, .1, 10, **line_(20, '#8d97a6')), m)),
            ('launcher-hover-', (soft(over, .1, 10, (11, 11)), m)), ('focus-', (soft(over, .14, 10, **line_(14, glow)), m)), ('attention-', (soft('#ff9a3c', .4, 10, **line_(14, '#ff9a3c')), m)), ('progress-', (soft('#4cc38a', .35, 10, (11, 11)), m))],
           (soft(back, .975, 16, (17, 17), (0, line, .2)), (9, 9, 9, 9)), (soft(back, .98, 9, (10, 10), (0, line, .22)), (9, 7, 9, 7)), light=text, blur=True)

# the one of 3.0: one long dock of dark or light glass; a dot below what is open, a line of light below what is in front
for name, title, back, a, line, la, over, text, glow in (('MeridianPeakNight', 'Meridian Peak Night', '#0e1733', .84, '#a9c6ff', .22, '#ffffff', ('242,246,255', '169,185,218', '110,168,255', '19,29,62'), '#7fbaff'),
                                                         ('MeridianPeakDay', 'Meridian Peak Day', '#eef4ff', .86, '#ffffff', .85, '#1b2b52', ('20,33,61', '75,92,128', '47,107,242', '240,245,253'), '#2f6bf2')):
    spot = lambda half, c, thick=3: dict(side=(half, 15), pill=('bottom', 1, thick, c))
    tint, edge_, day_ = ('#0c1430', (.55, .24, .36, .3, .1), .3) if name.endswith('Night') else ('#eef4ff', (1, .65, .8, .75, .35), .38)
    plasma(name, title, (soft(back, a, 24, (25, 25), (0, line, la)), (8, 5, 8, 5)),
           [('normal-', (soft(over, 0, 14, **spot(31, '#93a3c4', 4)), m)), ('minimized-', (soft(over, 0, 14, **spot(31, '#93a3c4', 4)), m)), ('hover-', (soft(over, .1, 14, **spot(31, '#93a3c4', 4)), m)),
            ('launcher-hover-', (soft(over, .1, 14, (15, 15)), m)), ('focus-', (soft(over, .08, 14, **spot(20, glow)), m)), ('attention-', (soft('#ff9a3c', .4, 14, **spot(20, '#ff9a3c')), m)), ('progress-', (soft('#4cc38a', .35, 14, (15, 15)), m))],
           (soft(back, .97, 18, (19, 19), (0, line, .3)), (10, 10, 10, 10)), (soft(back, .98, 10, (11, 11), (0, line, .3)), (9, 7, 9, 7)), light=text, blur=True,
           frost=((soft(tint, day_, 24, (25, 25), rim=edge_), (8, 5, 8, 5)), (soft(tint, .38, 24, (25, 25), rim=edge_), (10, 10, 10, 10)), (soft(tint, .5, 10, (11, 11), rim=edge_), (9, 7, 9, 7))))

# ---------------------------------------------------------------- pixel icons
P = dict(k='#000000', w='#ffffff', g='#c0c0c0', d='#808080', y='#ffff00', o='#c0a000', Y='#ffe08a', b='#0000ff', n='#000080', t='#008080', c='#00ffff', r='#ff0000', m='#800000', G='#008000', l='#00d000',
         u='#8b5cf6', B='#3b82f6', C='#35cff5', M='#2f62cf', D='#89afee', E='#5b90f0')


def tiny(size, white=False):
    """the logo in a few pixels"""
    im = (WHITE if white else LOGO).resize((size, round(size * LOGO.height / LOGO.width)), Image.LANCZOS)
    a = np.array(im).astype(int)
    pal = np.array([[int(P[c][i:i + 2], 16) for i in (1, 3, 5)] for c in ('BDw' if white else 'MDB')])
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    best = np.where(y < a.shape[0] * .36, np.where(x > a.shape[1] * .47, 2, 0), (abs(a[..., :3] - (127, 176, 247)).sum(2) < 110).astype(int))   # the moon, the mountain in front, the one behind
    best = np.where((best == 2) & (abs(a[..., :3] - (127, 176, 247)).sum(2) < 40) & (y > a.shape[0] * .3), 1, best)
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

    def logo(s, x, y, size, white=False):
        w = tiny(size, white)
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
shop = Pix().poly([(5, 11), (26, 11), (28, 29), (3, 29)], 'n').line([(6, 12), (25, 12)], 'B').logo(8, 15, 15, True)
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


logo = Pix().logo(1, 2, 30)
start = Pix().logo(1, 2, 30)
page = Pix().poly([(6, 2), (20, 2), (26, 8), (26, 29), (6, 29)], 'w').poly([(20, 2), (20, 8), (26, 8)], 'g')
for y in range(11, 27, 3):
    page.box(9, y, 14, 1, 'd')
home = Pix().poly([(16, 3), (29, 15), (3, 15)], 'm').box(6, 15, 20, 14, 'Y', 'k').box(13, 19, 6, 10, 'o', 'k').box(8, 18, 3, 4, 'c', 'k').box(21, 18, 3, 4, 'c', 'k')
desk = Pix().box(3, 5, 26, 18, 't', 'k').box(5, 8, 4, 4, 'w').box(5, 14, 4, 4, 'Y').box(4, 20, 24, 2, 'g').raised(11, 24, 10, 4)
apps = {'accessories-calculator kcalc org.kde.kcalc': calc, 'accessories-text-editor kate org.kde.kate kwrite org.kde.kwrite': note, 'falkon internet-web-browser org.kde.falkon': globe, 'kolourpaint org.kde.kolourpaint': paint_,
        'meridian-install system-installer': inst, 'meridian-logo': logo, 'meridian-start': start, 'meridian-mixer': mixer, 'org.kde.discover plasmadiscover system-software-install': shop,
        'org.kde.dolphin system-file-manager': comp, 'org.kde.konsole utilities-terminal': term, 'org.kde.plasma-systemmonitor utilities-system-monitor': mon,
        'org.kde.spectacle spectacle': cam, 'preferences-system systemsettings': gear}
places = {'folder folder-open inode-directory folder-publicshare folder-templates': folder(), 'folder-documents': folder('doc'), 'folder-download folder-downloads': folder('down'),
          'folder-images folder-pictures': folder('pic'), 'folder-music': folder('music'), 'folder-video folder-videos': folder('video'), 'user-home': home, 'user-desktop': desk, 'user-trash': bin_(False), 'user-trash-full': bin_(True)}
mimes = {'text-plain text-x-generic': page}
net = Pix().raised(1, 3, 17, 13).box(4, 6, 11, 7, 't', 'd').raised(4, 16, 11, 4).raised(14, 13, 17, 13).box(17, 16, 11, 7, 'b', 'd').raised(17, 26, 11, 4).line([(9, 20), (9, 28), (17, 28)], 'k')
places['folder-network network-workgroup preferences-system-network'] = net
idx = '[Icon Theme]\nName=Meridian Pixel\nComment=Pixel icons for the retro themes\nInherits=breeze,hicolor\nFollowsColorScheme=true\nDirectories=apps/scalable,places/scalable,mimetypes/scalable,devices/scalable\n'
for ctx, group, cname in (('devices', {'computer video-display': comp}, 'Devices'), ('apps', apps, 'Applications'), ('places', places, 'Places'), ('mimetypes', mimes, 'MimeTypes')):
    idx += '\n[%s/scalable]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=%s\n' % (ctx, cname)
    for names, p in group.items():
        for n in names.split():
            put('icons/MeridianPixel/%s/scalable/%s.svg' % (ctx, n), p.svg())
put('icons/MeridianPixel/index.theme', idx)


# ---------------------------------------------------------------- smooth icons (7 and 11), on a grid of 48
def lg(i, a, b, x1=0, y1=48, oa=1, ob=1):
    return '<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="%g" y2="%g"><stop offset="0" stop-color="%s" stop-opacity="%g"/><stop offset="1" stop-color="%s" stop-opacity="%g"/></linearGradient>' % (i, x1, y1, a, oa, b, ob)


def smooth(body, defs=''):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48"><defs>%s</defs>%s</svg>' % (defs, body)


def icons(theme, title, inherits, sets, index_extra='', more=()):
    idx = '[Icon Theme]\nName=%s\nComment=Drawn by Meridian OS\nInherits=%s\n%sDirectories=%s\n' % (title, inherits, index_extra, ','.join([c + '/scalable' for c in sets] + ['%s/%d' % q for q in more]))
    kinds = {'apps': 'Applications', 'places': 'Places', 'mimetypes': 'MimeTypes', 'devices': 'Devices', 'actions': 'Actions', 'status': 'Status'}
    for ctx, z in more:
        idx += '\n[%s/%d]\nSize=%d\nType=Threshold\nContext=%s\n' % (ctx, z, z, kinds[ctx])
    for ctx, group in sets.items():
        idx += '\n[%s/scalable]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=%s\n' % (ctx, kinds[ctx])
        for names, body in group.items():
            for n in names.split():
                put('icons/%s/%s/scalable/%s.svg' % (theme, ctx, n), body)
    put('icons/%s/index.theme' % theme, idx)


round7 = lambda turn: smooth('<circle cx="24" cy="24" r="22" fill="#e9f3fc" stroke="#27456b" stroke-width="1.500"/><circle cx="24" cy="24" r="19.500" fill="url(#n)" stroke="#16315c" stroke-width="1"/><path d="M5.500 24a18.500 18.500 0 0137 0q-18.500 6-37 0z" fill="url(#w)"/>'
                              '<g transform="rotate(%d 24 24)"><path d="M12 24l11-11h6l-7.500 7.500H36v7H21.500L29 35h-6z" fill="#fff" stroke="#0f2c5c" stroke-width="1" stroke-linejoin="round"/></g>' % turn,
                              '<radialGradient id="n" gradientUnits="userSpaceOnUse" cx="24" cy="42" r="32"><stop offset="0" stop-color="#5cc6ff"/><stop offset=".45" stop-color="#1f62c4"/><stop offset="1" stop-color="#123a86"/></radialGradient>' + lg('w', '#ffffff', '#9cc0ee', y1=26, oa=.75, ob=.25))
own = {n: open('icons/Meridian/apps/scalable/%s.svg' % n).read() for n in ('meridian-logo', 'meridian-start')}
# the glossy pictures of 7 come from make-icons7.py
icons('Meridian11', 'Meridian 11', 'breeze,hicolor', {'apps': own}, more=[(c, z) for c in ('apps', 'places', 'devices', 'mimetypes') for z in (16, 22, 32, 48, 64, 128)])
# Ubuntu's own icons (package yaru-theme-icon) under the names KDE's programs ask for
yaru = {'org.gnome.Calculator': 'accessories-calculator kcalc org.kde.kcalc', 'org.gnome.TextEditor': 'accessories-text-editor kate org.kde.kate kwrite org.kde.kwrite', 'org.gnome.Screenshot': 'org.kde.spectacle spectacle',
        'org.gnome.Terminal': 'org.kde.konsole utilities-terminal', 'org.gnome.eog': 'gwenview org.kde.gwenview', 'org.gnome.Evince': 'okular org.kde.okular', 'app-center': 'org.kde.discover plasmadiscover',
        'org.gnome.SystemMonitor': 'org.kde.plasma-systemmonitor', 'org.gnome.Settings': 'systemsettings preferences-system', 'webbrowser-app': 'falkon org.kde.falkon internet-web-browser', 'org.gnome.Nautilus': 'org.kde.dolphin system-file-manager',
        'org.gnome.Characters': 'preferences-desktop-emoticons org.kde.plasma.emojier', 'org.gnome.FileRoller': 'ark org.kde.ark', 'org.gnome.Tweaks': 'meridian-mixer', 'help-browser': 'help-about'}
big = ('16', '22', '32', '48', '256')
icons('Meridianubuntu', 'Meridian Ubuntu', 'Yaru,breeze,hicolor', {'apps': own}, more=[('apps', int(z)) for z in big] + [('apps', 64), ('apps', 128)])
for theirs, names in yaru.items():
    for z in big:
        for n in names.split():
            path = 'icons/Meridianubuntu/apps/%s/%s.png' % (z, n)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if os.path.lexists(path):
                os.unlink(path)
            os.symlink('../../../Yaru/%sx%s/apps/%s.png' % (z, z, theirs), path)
for z in ('16', '22', '32', '48', '64', '128'):   # it has no paint program, and its installer shows Ubuntu's logo
    os.makedirs('icons/Meridianubuntu/apps/' + z, exist_ok=True)
    for n in ('kolourpaint', 'org.kde.kolourpaint', 'meridian-install', 'system-installer'):
        path = 'icons/Meridianubuntu/apps/%s/%s.png' % (z, n)
        if not os.path.lexists(path):
            os.symlink('../../../Meridian11/apps/%s/%s.png' % (z, n), path)
def tilemac(inner, top, bottom, defs=''):
    """a picture on the rounded square of Meridian's own programs"""
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48"><defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>%s</defs>'
            '<rect x="3" y="3" width="42" height="42" rx="10" fill="url(#a)"/>%s<rect x="3.500" y="3.500" width="41" height="41" rx="9.500" fill="none" stroke="#000" stroke-opacity=".10"/></svg>') % (top, bottom, defs, inner)


petals = ''.join('<ellipse cx="24" cy="15.500" rx="5" ry="8" fill="%s" fill-opacity=".82" transform="rotate(%d 24 24)" style="mix-blend-mode:multiply"/>' % (c, i * 45)
                 for i, c in enumerate(('#f7a51c', '#f3d32a', '#9ccb3c', '#46b39a', '#4d8fd8', '#7f6fcf', '#c45fb0', '#ee5a4a')))
pad9 = ''.join('<rect x="%g" y="%g" width="7.600" height="7.600" rx="2" fill="%s"/>' % (10.7 + x * 9.5, 10.7 + y * 9.5, c) for (x, y), c in
               zip([(x, y) for y in range(3) for x in range(3)], ('#ff5f57', '#ff9f0a', '#ffd60a', '#32d74b', '#40c8e0', '#0a84ff', '#5e5ce6', '#bf5af2', '#ff6482')))
# a smiling face in two colours, parted by a wave
smile = tilemac('<path d="M24.500 3H35q10 0 10 10v22q0 10-10 10H22.500C17.500 38 18 32 22.800 27.500S29.500 14 24.500 3z" fill="url(#w)"/><path d="M24.500 3C29.500 14 27.600 23 22.800 27.500S17.500 38 22.500 45" fill="none" stroke="#1a3f8c" stroke-opacity=".28" stroke-width=".9"/>'
                '<g stroke="#26313f" stroke-linecap="round" fill="none"><path d="M15 17.600v3M33.500 17.600v3" stroke-width="2.700"/><path d="M12.500 31.500q11.500 9 23 0" stroke-width="2.200"/><path d="M21.600 26.300q2.700 2.500 5.400 0" stroke-width="1.900"/></g>', '#55cdfb', '#2563ea',
                '<linearGradient id="w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6f8fb"/><stop offset="1" stop-color="#d3dae4"/></linearGradient>')
mac = {'org.kde.dolphin system-file-manager': smile, 'gwenview org.kde.gwenview': tilemac(petals, '#ffffff', '#ececec'), 'meridian-launchpad': tilemac(pad9, '#dfe3ea', '#b4bcc8'),
       'okular org.kde.okular': tilemac('<rect x="11" y="9" width="21" height="28" rx="2" fill="#fff" stroke="#9fb0c4" stroke-width=".8"/><path d="M14 14h15M14 18h15M14 22h11" stroke="#9db0c8" stroke-width="1.600"/><circle cx="29" cy="28" r="7.500" fill="#bfe2ff" fill-opacity=".75" stroke="#3f4a58" stroke-width="2"/><path d="M34.500 33.500l5 5" stroke="#3f4a58" stroke-width="3.400" stroke-linecap="round"/>', '#8fd0ff', '#2f86e6'),
       'ark org.kde.ark': tilemac('<path d="M24 5v24" stroke="#5a5f66" stroke-width="5" stroke-dasharray="2.500 2.500"/><rect x="19.500" y="27" width="9" height="12" rx="3" fill="#fff" stroke="#5a5f66" stroke-width="1.400"/><circle cx="24" cy="35" r="1.800" fill="#5a5f66"/>', '#f2f3f5', '#c9ced6'),
       'mpv': tilemac('<path d="M18 14.500v19l16-9.500z" fill="#fff"/>', '#8b6cf0', '#4b34b8'), 'preferences-desktop-emoticons org.kde.plasma.emojier': tilemac('<circle cx="24" cy="24" r="13" fill="#ffd84a"/><circle cx="19.500" cy="21" r="1.800" fill="#4a3000"/><circle cx="28.500" cy="21" r="1.800" fill="#4a3000"/><path d="M17.500 27q6.500 7 13 0" stroke="#4a3000" stroke-width="2" fill="none" stroke-linecap="round"/>', '#ffffff', '#e9e9ec')}
can = lambda full: ('<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48"><defs><linearGradient id="a" x1="0" x2="1"><stop offset="0" stop-color="#e4e8ed"/><stop offset=".3" stop-color="#fbfcfd"/><stop offset="1" stop-color="#c3cad3"/></linearGradient></defs>%s'
                    '<path d="M10 11h28l-3.200 31q-.3 2.500-2.800 2.500H16q-2.500 0-2.800-2.500z" fill="url(#a)" fill-opacity=".86" stroke="#98a2af" stroke-width=".8"/><g stroke="#aab3bf" stroke-width="1">%s</g><ellipse cx="24" cy="11" rx="14.500" ry="3.200" fill="%s" stroke="#98a2af" stroke-width="1"/>%s</svg>') % (
    '', ''.join('<path d="M%g 16L%g 41"/>' % (x, 24 + (x - 24) * .8) for x in (14, 19, 24, 29, 34)), '#8d97a4' if full else '#dfe4ea', '<path d="M14 11l4-6 6 3 5-4 5 7q-10 3-20 0z" fill="#fff" stroke="#a9b2be" stroke-width=".7"/>' if full else '')
icons('Meridianmac', 'Meridian Mac', 'Meridian,breeze,hicolor', {'apps': dict(own, **mac), 'places': {'user-trash': can(False), 'user-trash-full': can(True)}, 'devices': {'drive-harddisk': '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48"><defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1f3f5"/><stop offset="1" stop-color="#b9c0c9"/></linearGradient></defs><path d="M10 9h28l5 22v7q0 3-3 3H8q-3 0-3-3v-7z" fill="url(#a)" stroke="#8d96a1"/><path d="M5.500 31h37" stroke="#9aa3ae"/><circle cx="37" cy="36" r="1.600" fill="#34c759"/><path d="M10 36h14" stroke="#9aa3ae" stroke-width="1.600"/></svg>'}})
icons('Meridian7', 'Meridian 7', 'oxygen,breeze,hicolor', {'apps': own, 'actions': {'go-previous': round7(0), 'go-next': round7(180)}},
      more=[(c, z) for c in ('apps', 'places', 'devices', 'mimetypes') for z in (16, 22, 32, 48, 64, 128)])


# ---------------------------------------------------------------- start buttons
def startbutton(path, text, w, thirty_one, down=False):
    im = Image.new('RGBA', (w, 22), P['g'])
    d = ImageDraw.Draw(im)
    for q in (flat31('#c0c0c0')(w, 22) if thirty_one else sunken(w, 22)[:-1] + [(2, 2, w - 4, 18, '#c0c0c0')] if down else raised(w, 22)):
        d.rectangle([q[0], q[1], q[0] + q[2] - 1, q[1] + q[3] - 1], fill=q[4])
    small = tiny(15)
    im.paste(small, (6 + down, 4 + down), small)
    d.fontmode = '1'
    d.text((25 + down, 4 + down), text, font=font(12, True), fill='#000')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.resize((w * 4, 88), Image.NEAREST).save(path, optimize=True)


startbutton('meridian/themes/start98.png', 'Start', 60, False)
startbutton('meridian/themes/start98-down.png', 'Start', 60, False, True)
for name, tint in (('start11', ((60, 200, 255), (0, 90, 200))), ('start10', ((255, 255, 255), (255, 255, 255))), ('startmac', ((24, 24, 26), (24, 24, 26))), ('startubuntu', ((255, 255, 255), (255, 255, 255)))):
    w = LOGO.resize((168, round(168 * LOGO.height / LOGO.width)), Image.LANCZOS)
    a = np.array(w)
    k = np.linspace(0, 1, w.width)[None, :, None]
    front = abs(a[..., :3].astype(int) - (127, 176, 247)).sum(2) < 90   # the mountain in front is a little paler
    a[..., :3] = np.clip((np.array(tint[0]) * (1 - k) + np.array(tint[1]) * k), 0, 255)
    a[..., 3] = np.where(front, a[..., 3] * .58, a[..., 3]).astype(np.uint8)
    if name == 'startubuntu':
        w = Image.new('RGBA', (168, 168))   # nine dots in the shape of a grid, as on that dock
        dd = ImageDraw.Draw(w)
        for x in range(3):
            for y in range(3):
                dd.ellipse([14 + x * 54, 14 + y * 54, 46 + x * 54, 46 + y * 54], fill='#f4f4f4')
    else:
        w = Image.fromarray(a, 'RGBA')
        q = Image.new('RGBA', (168, 168))
        q.paste(w, (0, (168 - w.height) // 2), w)
        w = q
    w.save('meridian/themes/%s.png' % name, optimize=True)
startbutton('meridian/themes/start31.png', 'Programs', 88, True)
S = 256
yy, xx = np.mgrid[0:S * 2, 0:S * 2] / S - 1.0
rad = np.hypot(xx, yy)
for state, lift in (('', 0), ('-hot', 38), ('-down', -26)):
    base = np.zeros((S * 2, S * 2, 4))
    glow = np.clip(1 - np.hypot(xx, yy - .8) / 1.3, 0, 1)[..., None]
    col = np.array([16, 60, 122]) + lift + glow * np.array([95, 185, 140])
    col = np.where((rad > .885)[..., None], np.array([28, 52, 78]), col)
    col = np.where(((rad > .885) & (rad < .93))[..., None], np.array([188, 218, 240]), col)
    base[..., :3], base[..., 3] = np.clip(col, 0, 255), np.clip((.985 - rad) * 90, 0, 1) * 255
    orb = Image.fromarray(base.astype(np.uint8), 'RGBA')
    w = PALE.resize((290, round(290 * LOGO.height / LOGO.width)), Image.LANCZOS)
    halo = Image.new('RGBA', orb.size, (120, 205, 255, 0))
    halo.paste((120, 205, 255, 255 if state == '-hot' else 200), (111, 124), w)
    orb.alpha_composite(halo.filter(ImageFilter.GaussianBlur(20 if state == '-hot' else 10)))
    orb.alpha_composite(w, (111, 124))
    shine = np.zeros((S * 2, S * 2, 4))
    inside = (np.hypot(xx / .78, (yy + .5) / .4) < 1)
    shine[..., :3], shine[..., 3] = 255, np.where(inside, np.clip(.6 - (yy + .9) * .62, 0, .6) * 255, 0)
    orb.alpha_composite(Image.fromarray(shine.astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(3)))
    orb.resize((160, 160), Image.LANCZOS).save('meridian/themes/orb%s.png' % state, optimize=True)
# the picture of an account without one: a flower
im = Image.new('RGB', (384, 384), '#f7a21b')
d = ImageDraw.Draw(im)
for ring, (n, length, width, c1) in enumerate(((22, 300, 40, '#d9480f'), (20, 270, 36, '#f76707'), (18, 225, 30, '#fd7e14'), (16, 170, 24, '#ff922b'))):
    for i in range(n):
        t = 2 * np.pi * (i + ring * .5) / n
        petal = Image.new('L', (length * 2, width * 2), 0)
        ImageDraw.Draw(petal).ellipse([length, 4, length * 2 - 2, width * 2 - 4], fill=255)
        petal = petal.rotate(-np.degrees(t), expand=True, resample=Image.BICUBIC)
        shade = tuple(min(255, int(int(c1[q:q + 2], 16) * (1 + .09 * (i % 3)))) for q in (1, 3, 5))
        im.paste(shade, (192 - petal.width // 2, 235 - petal.height // 2), petal)
d.ellipse([140, 183, 244, 287], fill='#7a2e0a')
d.ellipse([156, 199, 228, 271], fill='#a8480f')
im.resize((128, 128), Image.LANCZOS).save('meridian/themes/user.png', optimize=True)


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
base = np.stack([np.interp(v, [0, .5, 1], c) for c in ([4, 6, 4], [66, 112, 132], [166, 226, 240])], -1).astype(np.float32)
a = base * (1 - .36 * np.clip((u - .62) / .38, 0, 1) ** 1.5)[..., None]
for cx, cy, sx, sy, c in ((.19, .70, .27, .34, (34, 84, 16)), (.17, .80, .15, .17, (110, 24, -8)), (.42, .55, .24, .30, (22, 46, 10)), (.95, .03, .17, .14, (30, 34, 6))):
    a += np.exp(-(((u - cx) / sx) ** 2 + ((v - cy) / sy) ** 2))[..., None] * np.array(c, np.float32)
a += np.random.default_rng(7).normal(0, .9, (H, W, 1)).astype(np.float32)
seven = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
w = PALE.resize((460, round(460 * LOGO.height / LOGO.width)), Image.LANCZOS)
halo = Image.new('RGBA', seven.size, (235, 250, 255, 0))
pos = (1050, 540)
halo.paste((225, 246, 255, 255), pos, w)
for blur, op in ((90, .75), (16, .5)):
    h = halo.filter(ImageFilter.GaussianBlur(blur))
    h.putalpha(h.getchannel('A').point(lambda z: int(z * op)))
    seven.alpha_composite(h)
seven.alpha_composite(w, pos)
sh = np.zeros((w.height, w.width, 4), np.uint8)   # a breath of blue towards its feet
sh[..., :3] = (120, 200, 255)
sh[..., 3] = (np.array(w)[..., 3] / 255 * np.linspace(0, 120, w.height)[:, None]).astype(np.uint8)
seven.alpha_composite(Image.fromarray(sh, 'RGBA'), pos)
subprocess.run(['python3', HERE + '/make-wallpapers.py', '--vines', '/tmp/vines.png'], check=True)
seven.alpha_composite(Image.open('/tmp/vines.png').convert('RGBA'))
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
for i, title, style, icons in (('11', 'Windows 11 style', 'Breeze', 'Meridian11'), ('10', 'Windows 10 style', 'Breeze', 'Meridian11'), ('mac', 'macOS style', 'Breeze', 'Meridianmac'), ('ubuntu', 'Ubuntu 24.04 style', 'Breeze', 'Meridianubuntu'), ('7', 'Windows 7 style', 'Fusion', 'Meridian7'), ('98', 'Windows 98 style', 'Windows', 'MeridianPixel'), ('31', 'Windows 3.1 style', 'Windows', 'MeridianPixel')):
    d = 'plasma/look-and-feel/org.meridian.%s/' % i
    put(d + 'metadata.json', json.dumps({'KPlugin': {'Id': 'org.meridian.' + i, 'Name': 'Meridian ' + title, 'Description': title + ', drawn by Meridian OS', 'Version': '2.0', 'License': 'GPL-2.0', 'Authors': [{'Name': 'Meridian OS'}],
        'ServiceTypes': ['Plasma/LookAndFeel']}, 'X-Plasma-APIVersion': '2', 'KPackageStructure': 'Plasma/LookAndFeel'}))
    put(d + 'contents/defaults', '[kdeglobals][KDE]\nwidgetStyle=%s\n\n[kdeglobals][General]\nColorScheme=Meridian%s\n\n[kdeglobals][Icons]\nTheme=%s\n\n[plasmarc][Theme]\nname=Meridian%s\n\n[Wallpaper]\nImage=Meridian%s\n\n[kcminputrc][Mouse]\ncursorTheme=%s\n\n[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae\ntheme=__aurorae__svg__Meridian%s\n\n[KSplash]\nTheme=org.meridian.%s\n' % (style, i, icons, i, i, {'mac': 'breeze_cursors', 'ubuntu': 'Yaru'}.get(i, 'Breeze_Snow'), i, i))
print('done')
