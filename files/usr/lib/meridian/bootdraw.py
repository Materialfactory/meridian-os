"""Turns the settings of a boot screen into pictures and movements (a "scene").
The mixer's preview, the boot screen itself and the loading screen after login all play the same scene."""
import base64, math, re
from PyQt5.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRect, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QFontMetricsF, QImage, QLinearGradient, QPainter, QPen, QPolygonF, QRadialGradient

LOGO = '/usr/share/plymouth/themes/meridian/logo.png'
WAVE = ('#8b5cf6', '#3b82f6', '#35cff5')
FPS = 25
STEPS = 24   # pictures of the wave while the dots draw it
ANIMS = {'orbit': 'Three dots', 'lights': 'Dots that become the logo', 'blocks': 'Moving blocks', 'band': 'Colour band at the bottom', 'ring': 'Dots in a ring', 'bar': 'Bar that fills', 'arc': 'Turning ring', 'none': 'Nothing moves'}
LOGOS = {'wave': 'Meridian wave', 'white': 'Wave in one colour', 'blue': 'Wave in blue', 'pixel': 'Wave in pixels', 'picture': 'My own picture', 'none': 'No picture'}
BACKS = {'plain': 'Two colours', 'clouds': 'Sky with clouds'}


def version():
    try:
        with open('/etc/os-release', encoding='utf-8') as f:
            return re.search(r'(?m)^VERSION_ID="?([^"\n]*)', f.read())[1]
    except (OSError, TypeError):
        return ''


STYLES = {
    'default': dict(text='', text2='', top='#0b0f16', bottom='#0b0f16', ink='#ffffff', back='plain', logo='wave', anim='orbit', speed=1.0),
    '11': dict(text='', text2='', top='#000000', bottom='#000000', ink='#ffffff', back='plain', logo='blue', anim='arc', speed=1.0),
    '10': dict(text='', text2='', top='#000000', bottom='#000000', ink='#ffffff', back='plain', logo='blue', anim='ring', speed=1.0),
    'mac': dict(text='', text2='', top='#000000', bottom='#000000', ink='#ffffff', back='plain', logo='white', anim='bar', speed=1.0),
    'ubuntu': dict(text='Meridian OS', text2='', top='#1f1f1f', bottom='#1f1f1f', ink='#ffffff', back='plain', logo='wave', anim='ring', speed=1.0),
    '7': dict(text='Starting Meridian', text2='', top='#000000', bottom='#000000', ink='#ffffff', back='plain', logo='wave', anim='lights', speed=1.0),
    '98': dict(text='Meridian', text2='', top='#3f7fd0', bottom='#cfe6fb', ink='#10204c', back='clouds', logo='wave', anim='band', speed=1.0),
    '31': dict(text='Meridian OS', text2=('Version ' + version()).strip(), top='#000000', bottom='#000000', ink='#000000', back='plain', logo='pixel', anim='blocks', speed=1.0),
}
for _k, _v in STYLES.items():
    _v['style'] = _k
FONTS = {'default': ('Inter', 57), '11': ('Meridian UI', 50), '10': ('Meridian UI', 50), 'mac': ('Inter', 50), 'ubuntu': ('Ubuntu', 50), '7': ('Open Sans', 50), '98': ('Liberation Sans', 75), '31': ('P052', 50)}


def png(im):
    data = QByteArray()
    buf = QBuffer(data)
    buf.open(QIODevice.WriteOnly)
    im.save(buf, 'PNG')
    return base64.b64encode(bytes(data)).decode()


def canvas(w, h):
    im = QImage(max(1, round(w)), max(1, round(h)), QImage.Format_ARGB32_Premultiplied)
    im.fill(Qt.transparent)
    p = QPainter(im)
    p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform)
    return im, p


def words(text, family, weight, px, ink, spacing=0.0):
    f = QFont(family)
    f.setPixelSize(round(px * 2))
    f.setWeight(weight)
    f.setLetterSpacing(QFont.AbsoluteSpacing, spacing * 2)
    f.setHintingPreference(QFont.PreferNoHinting)
    m = QFontMetricsF(f)
    w, h = min(m.horizontalAdvance(text) + 8, 2400), m.height() + 4
    im, p = canvas(w, h)
    p.setFont(f)
    p.setPen(QColor(ink))
    p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, text)
    p.end()
    return im, w / 2, h / 2


# The 3.1 style: a blue panel, drawn dot by dot like a 640x480 screen and enlarged without smoothing. Sizes are in those dots.
PANEL, PW, PH, DOT = '#5a9cc4', 396, 474, 970 / 474
SHADE = '#3f7a9f'


def dots(im):
    return im.scaled(im.width() * 3, im.height() * 3, Qt.IgnoreAspectRatio, Qt.FastTransformation)


def panel():
    im, p = canvas(PW, PH)
    p.setRenderHints(QPainter.Antialiasing, False)
    p.fillRect(im.rect(), QColor(PANEL))
    for x, up, down, n in ((0, '#8cc3e0', SHADE, 4), (13, SHADE, '#8cc3e0', 1), (14, '#8cc3e0', SHADE, 1)):   # a raised edge and a groove
        for i in range(x, x + n):
            w, h = PW - 2 * i, PH - 2 * i
            for c, q in ((up, (i, i, w, 1)), (up, (i, i, 1, h)), (down, (i, i + h - 1, w, 1)), (down, (i + w - 1, i, 1, h))):
                p.fillRect(*q, QColor(c))
    p.end()
    return dots(im)


def lettering(text, family, px, ink, small, widest=340):
    """words with a shadow, in dots"""
    f = QFont(family)
    f.setStyleStrategy(QFont.NoAntialias)
    f.setCapitalization(QFont.SmallCaps if small else QFont.MixedCase)
    while True:
        f.setPixelSize(px)
        m = QFontMetricsF(f)
        if m.horizontalAdvance(text) <= widest or px <= 9:
            break
        px -= 1
    w, h, off = min(math.ceil(m.horizontalAdvance(text)) + 8, widest + 20), math.ceil(m.height()) + 6, 3 if small else 2
    im, p = canvas(w, h)
    p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing, False)
    p.setFont(f)
    for d, c in ((off, SHADE), (0, ink)):
        p.setPen(QColor(c))
        p.drawText(QRectF(d - off / 2, d - off / 2, w, h), Qt.AlignCenter, text)
    p.end()
    return dots(im), w * DOT, h * DOT


def stamped(small):
    """a picture in dots with a black outline and a shadow"""
    w, h = small.width() + 12, small.height() + 12
    im, p = canvas(w, h)
    p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform, False)
    def flat(c):
        q = small.convertToFormat(QImage.Format_ARGB32_Premultiplied)
        r = QPainter(q)
        r.setCompositionMode(QPainter.CompositionMode_SourceIn)
        r.fillRect(q.rect(), QColor(c))
        r.end()
        return q
    ring = [(x, y) for x in range(-3, 4) for y in range(-3, 4) if x * x + y * y <= 10]
    for c, off in ((SHADE, 5), ('#000000', 0)):
        q = flat(c)
        for x, y in ring:
            p.drawImage(4 + x + off, 4 + y + off, q)
    p.drawImage(4, 4, small)
    p.end()
    return dots(im), w * DOT, h * DOT


def disc(colour, size, soft):
    im, p = canvas(size, size)
    c = QColor(colour)
    if soft:
        g = QRadialGradient(QPointF(size / 2, size / 2), size / 2)
        for at, a, white in ((0, 1, .75), (.18, .95, .35), (.4, .4, 0), (.7, .1, 0), (1, 0, 0)):
            q = QColor(*(round(v + (255 - v) * white) for v in (c.red(), c.green(), c.blue())))
            q.setAlphaF(a)
            g.setColorAt(at, q)
        p.setBrush(g)
    else:
        p.setBrush(c)
    p.setPen(Qt.NoPen)
    p.drawEllipse(QRectF(0, 0, size, size))
    p.end()
    return im


def clouds(top, bottom):
    """A sky painted from soft puffs; the same every time."""
    import random
    r = random.Random(11)
    im, p = canvas(960, 600)
    g = QLinearGradient(0, 0, 0, 600)
    g.setColorAt(0, QColor(top))
    g.setColorAt(1, QColor(bottom))
    p.fillRect(im.rect(), g)
    p.setPen(Qt.NoPen)
    for cx, cy, w in ((120, 110, 170), (470, 70, 130), (820, 150, 190), (60, 330, 120), (330, 520, 200), (700, 560, 230), (930, 400, 140), (560, 270, 60)):
        for i in range(70):
            t = max(-.85, min(.85, r.gauss(0, .38)))
            x, y = cx + t * w, cy + max(-.2, min(.2, r.gauss(0, .11))) * w - (1 - min(1, abs(t))) * w * .12
            s = w * r.uniform(.12, .34) * max(.35, 1 - abs(t) * .7)
            g = QRadialGradient(QPointF(x, y), s)
            shade = 255 if r.random() < .8 else 225
            g.setColorAt(0, QColor(shade, shade, 255, 58))
            g.setColorAt(.55, QColor(shade, shade, 255, 26))
            g.setColorAt(1, QColor(255, 255, 255, 0))
            p.setBrush(g)
            p.drawEllipse(QPointF(x, y), s, s)
    p.end()
    return im.convertToFormat(QImage.Format_RGB32)


def rim(im):
    """the part of a picture that is not empty"""
    a = im.convertToFormat(QImage.Format_ARGB32)
    small = a.scaled(64, 64)
    xs = [x for x in range(64) for y in range(64) if small.pixelColor(x, y).alpha() > 8]
    ys = [y for x in range(64) for y in range(64) if small.pixelColor(x, y).alpha() > 8]
    if not xs:
        return a.rect()
    fx, fy = a.width() / 64, a.height() / 64
    return QRect(int(min(xs) * fx), int(min(ys) * fy), int((max(xs) - min(xs) + 1) * fx + .5), int((max(ys) - min(ys) + 1) * fy + .5))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def outlines():
    """the wave's three stripes, outer one first: the two edges of each from the tip to the middle of the curl"""
    out = {}
    with open(LOGO.replace('.png', '.svg'), encoding='utf-8') as f:
        svg = f.read()
    box = float(re.search(r'viewBox="0 0 ([\d.]+)', svg)[1])
    for d, fill in re.findall(r'<path d="([^"]+)"[^>]*?fill="(#\w+)"', svg):
        pts = [tuple(float(v) / box for v in q) for q in re.findall(r'(-?[\d.]+)[ ,](-?[\d.]+)', d.split('A')[0])]   # without the arc of the round tip
        out[fill.lower()] = pts[:len(pts) // 2], pts[len(pts) // 2:][::-1]
    return [out[c] for c in WAVE]


def heads(edge, k):
    """how far (as a point number) and where the front of a stripe is when the share k of its length is drawn"""
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(*edge)]
    way = [0.0]
    for a, b in zip(mid, mid[1:]):
        way.append(way[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    n = next(i for i, v in enumerate(way) if v >= k * way[-1] - 1e-9)
    return n, mid[n], math.hypot(edge[0][n][0] - edge[1][n][0], edge[0][n][1] - edge[1][n][1])


def stripes(k):
    """the wave as far as the dots have drawn it, cut out exactly like the finished logo"""
    im, p = canvas(640, 640)
    p.setPen(Qt.NoPen)
    k = smooth(k)
    for c, edge in zip(WAVE, outlines()):
        n, (x, y), wide = heads(edge, k)
        p.setBrush(QColor(c))
        p.drawPolygon(QPolygonF([QPointF(x * 640, y * 640) for x, y in edge[0][:n + 1] + edge[1][:n + 1][::-1]]))
        _, (tx, ty), tip = heads(edge, 0)
        for q, r in ((QPointF(tx * 640, ty * 640), tip * 320), (QPointF(x * 640, y * 640), wide * 320 if k < 1 else 0)):
            p.drawEllipse(q, r, r)
    p.end()
    return im.copy(rim(QImage(LOGO)))


def flights(intro, land, lw, lh, ly, morph):
    """for each dot: frame -> x, y, size. They swing around each other, come together, and run along their stripes."""
    if morph:
        full, cut = QImage(LOGO).width(), rim(QImage(LOGO))
        place = lambda q: ((q[0] * full - cut.x()) * lw / cut.width() - lw / 2, ly + (q[1] * full - cut.y()) * lh / cut.height() - lh / 2)
        edges = outlines()
        goals = [place(heads(e, 0)[1]) for e in edges]
    else:
        goals = [(0, ly)] * 3

    def path(i):
        def at(t):
            if t >= land and morph:
                k = smooth((t - land) / (intro - land))
                return (*place(heads(edges[i], k)[1]), .42 - .1 * k)
            k = min(1.0, t / land)
            a = i * 2 * math.pi / 3 + 4.4 * math.pi * k ** 1.25
            far = 250 * (1 - k ** 2.2) * (.62 + .38 * math.cos(3 * math.pi * k + i * 1.3))
            x, y = far * math.cos(a), ly - 20 * (1 - k) + far * .56 * math.sin(a + .35 * i)
            j = smooth((k - .45) / .55)
            return x + goals[i][0] * j, y + (goals[i][1] - ly) * j, 1.0 - .58 * smooth((k - .6) / .4) if morph else 1.0
        return at
    return [path(i) for i in range(3)]


def scene(spec):
    s = dict(STYLES['default'])
    s.update(STYLES.get(spec.get('style'), {}))
    s.update({k: v for k, v in spec.items() if k in s or k == 'picture'})
    img, els = {}, []
    family, size = FONTS[s['style']]
    speed = min(2.0, max(.5, float(s['speed'])))

    def add(name, im, w, h, x=0, y=0, z=1, sc=1, o=1, kind='item'):
        if name not in img:
            img[name] = png(im)
        rnd = lambda v: [round(q, 4) for q in v] if isinstance(v, list) else round(v, 4)
        els.append(dict(img=name, w=round(w, 2), h=round(h, 2), x=rnd(x), y=rnd(y), z=z, s=rnd(sc), o=rnd(o), kind=kind))

    if s['back'] == 'clouds':
        add('back', clouds(s['top'], s['bottom']), 960, 600, z=0, kind='cover')
    anim, intro, frames = s['anim'], 0, 1
    if anim == 'orbit':
        frames = round(50 / speed)
    elif anim == 'lights':
        intro, frames = round(100 / speed), round(70 / speed)
    elif anim in ('blocks', 'band'):
        frames = round(65 / speed)
    elif anim == 'ring':
        frames = round(100 / speed)
    elif anim == 'arc':
        frames = round(75 / speed)
    elif anim == 'bar':
        intro, frames = round(170 / speed), 10
    total, land = intro + frames, round(intro * .62)
    # ---- picture
    logo, lw, lh = None, 0, 0
    if s['logo'] == 'picture' and spec.get('picture'):
        logo = QImage(spec['picture'])
        if logo.isNull():
            logo = None
        else:
            logo = logo.scaled(640, 640, Qt.KeepAspectRatio, Qt.SmoothTransformation) if max(logo.width(), logo.height()) > 640 else logo
            k = 320 / max(logo.width(), logo.height())
            lw, lh = logo.width() * k, logo.height() * k
    elif s['logo'] in ('wave', 'pixel', 'white', 'blue'):
        logo = QImage(LOGO.replace('.png', '-line.png') if s['logo'] in ('white', 'blue') else LOGO)   # there with gaps between the stripes
        logo = logo.copy(rim(logo).adjusted(-6, -6, 6, 6) if s['logo'] in ('white', 'blue') else rim(logo))
        if s['logo'] in ('white', 'blue'):
            p = QPainter(logo)
            p.setCompositionMode(QPainter.CompositionMode_SourceIn)
            p.fillRect(logo.rect(), QColor(s['ink'] if s['logo'] == 'white' else '#1b9cf0' if s['style'] == '11' else '#16adef'))
            p.end()
        if s['logo'] == 'pixel':
            small = logo.scaledToWidth(262 if s['style'] == '31' else 44, Qt.SmoothTransformation).convertToFormat(QImage.Format_ARGB32)
            pal = [QColor(c) for c in WAVE]
            for y in range(small.height()):
                for x in range(small.width()):
                    c = small.pixelColor(x, y)
                    best = min(pal, key=lambda q: (q.red() - c.red()) ** 2 + (q.green() - c.green()) ** 2 + (q.blue() - c.blue()) ** 2)
                    small.setPixelColor(x, y, best if c.alpha() > 110 else QColor(0, 0, 0, 0))
            logo = small if s['style'] == '31' else small.scaled(small.width() * 14, small.height() * 14)
        lw = 309 if s['style'] in ('default', '7', '11', '10', 'mac', 'ubuntu') else 540 if s['style'] == '31' else 400
        lh = lw * logo.height() / logo.width()
        if s['logo'] == 'pixel' and s['style'] == '31':
            logo, lw, lh = stamped(small)
    row = lambda y: 86 + (y - PH / 2) * DOT   # the 3.1 panel sits in the middle of the screen
    ly = 0 if s['style'] == 'default' else row(128) if s['style'] == '31' else -40
    if s['style'] == '31':
        add('frame', panel(), PW * DOT, PH * DOT, 0, row(PH / 2), 1)
    morph = anim == 'lights' and s['logo'] == 'wave'
    if logo is not None:
        if anim == 'lights':
            o = [0.0] * intro + [1.0] * frames if morph else [smooth((i - intro * .72) / (intro * .28)) for i in range(intro)] + [1.0] * frames
            pulse = [0.0 if i < intro * .7 else .75 * smooth((i - intro * .7) / (intro * .3)) for i in range(intro)] + [.55 + .2 * math.cos(2 * math.pi * i / frames) for i in range(frames)]
            add('glow', disc('#5aa8ff', 360, True), 560, 560, 0, ly, 1, 1, pulse, 'motion')
        else:
            o = 1
        add('logo', logo, lw, lh, 0, ly, 2, 1, o)
    # ---- words
    y = 163 if s['style'] == 'default' else row(272) if s['style'] == '31' else ly + (225 if s['style'] == '98' else 190)
    text = s['text'].strip()[:40]
    if not text and s['style'] == 'default':
        name = QImage(LOGO.replace('logo', 'name'))
        if s['ink'].lower() != '#ffffff':
            p = QPainter(name)
            p.setCompositionMode(QPainter.CompositionMode_SourceIn)
            p.fillRect(name.rect(), QColor(s['ink']))
            p.end()
        add('name', name, 280, 55, 0, y, 2)
    elif text and s['style'] == '31':
        im, w, h = lettering(text, family, 62, s['ink'], True)
        add('starting' if text.startswith('Starting') else 'name', im, w, h, 0, y, 2)
    elif text:
        im, w, h = words(text, family, 50 if s['style'] not in ('98', '31') else 75, {'7': 34, 'default': 44, '11': 34, '10': 34, 'mac': 34, 'ubuntu': 40}.get(s['style'], 66), s['ink'])
        add('starting' if text.startswith('Starting') else 'name', im, w, h, 0, y, 2)
    if s['text2'].strip() and s['style'] == '31':
        im, w, h = lettering(s['text2'].strip()[:60], family, 30, s['ink'], False)
        add('line', im, w, h, 0, row(356), 2)
    elif s['text2'].strip():
        im, w, h = words(s['text2'].strip()[:60], family, 50, 26 if s['style'] not in ('98', '31') else 32, s['ink'])
        add('line', im, w, h, 0, y + (48 if s['style'] not in ('98', '31') else 60), 2)
    # ---- movement
    ay = 280 if s['style'] == 'default' else row(420) if s['style'] == '31' else y + (120 if s['text2'].strip() else 90)
    if anim == 'orbit':   # each dot glides through the centre on its own line, largest at the ends
        for i, c in enumerate(WAVE[::-1]):
            a = math.pi / 2 - i * math.pi * 2 / 3
            co = [math.cos(2 * math.pi * (t / frames - i / 6)) for t in range(frames)]
            add('dot%d' % i, disc(c, 48, False), 19, 19, [28 * q * math.cos(a) for q in co], [ay + 28 * q * math.sin(a) for q in co], 3, [(3 + 16 * abs(q)) / 19 for q in co], 1, 'motion')
    elif anim == 'lights':
        paths = flights(intro, land, lw, lh, ly, morph)
        for i, c in enumerate(WAVE):
            xs, ys, sc, op = [], [], [], []
            for t in range(total):
                x, y, z = paths[i](min(t, intro - 1))
                xs.append(x)
                ys.append(y)
                sc.append(z)
                op.append(smooth(t / 10) if t < intro * .9 else max(0.0, 1 - (t - intro * .9) / (intro * .1)))
                if logo is None and t >= land:   # nothing to become: the dots go on circling
                    a = 2 * math.pi * ((t - intro) / frames + i / 3)
                    k = smooth((t - land) / max(1, intro - land))
                    xs[-1], ys[-1], sc[-1], op[-1] = x + (60 * math.cos(a) - x) * k, y + (ly + 60 * math.sin(a) - y) * k, z + (.6 - z) * k, 1
            add('light%d' % i, disc(c, 200, True), 130, 130, xs, ys, 4, sc, op, 'motion')
        if morph:   # the stripes behind the dots, a picture for every step
            for q in range(STEPS):
                a, b = (land + round((intro - land) * v / STEPS) for v in (q, q + 1))
                add('morph%d' % q, stripes((q + 1) / STEPS), lw, lh, 0, ly, 2, 1, [1 if a <= t < b else 0 for t in range(total)], 'motion')
    elif anim == 'ring' and s['style'] != 'ubuntu':   # five dots, twice round: slow over the top, quick along the bottom, then a short rest
        ry = max(ay, 250) + 30
        # where a dot is, in degrees, so many hundredths of the time after it came
        way = ((0, 180), (2, 222), (4, 251), (6, 276), (8, 296), (10, 310), (12, 321), (15, 336), (18, 351), (22, 370), (26, 390), (29, 404), (32, 424), (34, 445), (35, 468), (36, 495), (37, 530), (38, 566), (39, 594), (40, 614), (42, 634),
               (44, 650), (46, 666), (49, 684), (53, 702), (57, 722), (60, 737), (63, 752), (66, 770), (68, 783), (70, 799), (71, 811), (72, 826), (73, 846), (74, 872), (75, 900))
        for i in range(5):
            xs, ys, op = [], [], []
            for t in range(frames):
                k = (100 * t / frames - i * 5) % 100
                a = 180
                for (k0, a0), (k1, a1) in zip(way, way[1:]):
                    if k0 <= k <= k1:
                        a = a0 + (a1 - a0) * (k - k0) / (k1 - k0)
                a = math.radians(a)
                xs.append(29 * math.sin(a))
                ys.append(ry - 29 * math.cos(a))
                op.append(1 if k <= 75 else 0)
            add('dot', disc(s['ink'], 40, False), 9.02, 9.02, xs, ys, 3, 1, op, 'motion')
    elif anim == 'ring':   # dots chase each other around: quick at the top, slow at the bottom, then gone for a moment
        ry = max(ay, 250) + 30
        for i in range(6):
            xs, ys, op = [], [], []
            for t in range(frames):
                k = ((t / frames) - i * .032) % 1.0
                turn = min(1.0, k / .80) * 2
                a = 2 * math.pi * (turn + .085 * math.sin(2 * math.pi * turn)) + math.pi - i * .10
                xs.append(30 * math.sin(a))
                ys.append(ry - 30 * math.cos(a))
                op.append(smooth(k / .03) * (1 - smooth((k - .77) / .03)))
            add('ring%d' % i, disc('#e95420' if s['style'] == 'ubuntu' else s['ink'], 40, False), 8, 8, xs, ys, 3, 1, op, 'motion')
    elif anim == 'arc':   # a piece of a ring that turns while it grows and shrinks; made of dots so close that they are one line
        ry, n = max(ay, 250) + 30, 36
        dot = disc(s['ink'], 24, False)
        for i in range(n):
            op = []
            for t in range(frames):
                k = t / frames
                long = .06 + .60 * (.5 - .5 * math.cos(2 * math.pi * k))
                start = 2 * k - long / 2 + .10 * math.sin(2 * math.pi * k)
                d = (i / n - start) % 1.0
                op.append(max(0.0, min(1.0, (long - d) * n + 1, d * n + 1 if d * n < 1 else 1.0)) if d <= long + 1 / n else max(0.0, (d - 1) * n + 1))
            a = 2 * math.pi * i / n
            add('arc', dot, 6, 6, 23 * math.sin(a), ry - 23 * math.cos(a), 3, 1, op, 'motion')
    elif anim == 'bar':   # a round bar in thin slices that light up from the left, quicker at first; it stays full
        n, wide, high = 28, 224, 6
        im, p = canvas(wide * 4, high * 4)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(s['ink']))
        p.drawRoundedRect(QRectF(0, 0, wide * 4, high * 4), high * 2, high * 2)
        p.end()
        by = max(ay, 250)
        add('track', im, wide, high, 0, by, 2, 1, .28, 'part')
        step = wide / n
        for i in range(n):
            at = intro * (.06 + .90 * (i / n) ** 1.35)
            name = 'bara' if i == 0 else 'barz' if i == n - 1 else 'barm'
            add(name, im.copy(round(i * step * 4), 0, round(step * 4), high * 4), step, high, (i + .5) * step - wide / 2, by, 3, 1, [smooth((t - at) / 5) for t in range(total)], 'motion')
    elif anim == 'blocks':
        im, p = canvas(480, 44)
        p.setPen(QPen(QColor(s['ink']), 4))
        p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(2, 2, 476, 40))
        p.end()
        add('track', im, 240, 22, 0, ay, 2, 1, 1, 'part')
        for i in range(3):
            im, p = canvas(28, 28)
            p.fillRect(im.rect(), QColor(WAVE[i]))
            p.end()
            pos = [-130 + 300 * t / frames - i * 19 for t in range(frames)]
            add('block%d' % i, im, 14, 14, pos, ay, 3, 1, [1.0 if abs(q) <= 108 else 0.0 for q in pos], 'motion')
    elif anim == 'band':   # one picture as wide as the screen, following itself
        im, p = canvas(800, 26)
        g = QLinearGradient(0, 0, 800, 0)
        for at, c in ((0, '#123a8c'), (.25, '#3b82f6'), (.5, '#dff6ff'), (.62, '#35cff5'), (.8, '#8b5cf6'), (1, '#123a8c')):
            g.setColorAt(at, QColor(c))
        p.fillRect(im.rect(), g)
        p.end()
        add('band', im, 1, 26, [t / frames for t in range(frames)], 0, 3, 1, 1, 'band')
    return dict(version=1, top=s['top'], bottom=s['bottom'], ink=s['ink'], fps=FPS, intro=intro, frames=total, els=els, images=img)
