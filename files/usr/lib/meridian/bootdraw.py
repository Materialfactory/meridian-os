"""Turns the settings of a boot screen into pictures and movements (a "scene").
The mixer's preview, the boot screen itself and the loading screen after login all play the same scene."""
import base64, json, math, re
from PyQt5.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QFontMetricsF, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient, QTransform

NAME = '/usr/share/plymouth/themes/meridian/name.png'
DOTS = ('#2650d0', '#3b82f6', '#35cff5')
# the logo on a grid of 48, as in gen/logo.js: the apex and foot of a leg with the point that bends it, the middle of the M, the dot; and the part of the grid it fills
APEX, BEND, FOOT, DEEP, STROKE, SPOT, BOX = (8.4, 6.8), (1.7, 24), (8.4, 41.2), (24, 27.3), 6.4, (24, 40.2, 4), (1.4, 3.2, 45.2, 41.6)
BLUE, WHITE, BALL = '#4272d2', '#ffffff', '#89afee'
FPS = 25
DROPS = 20   # drops that the M is made of when the two dots burst
STEPS = 28   # pictures of the M while it is drawn
ANIMS = {'anniversary': 'Meridian: four logos', 'factory': 'Factory: ball of light', 'flash': 'Energy: white flash', 'orbit': 'Classic: three dots', 'splash': 'Splash: drops', 'lights': 'Dots that draw the logo', 'blocks': 'Moving blocks', 'band': 'Colour band at the bottom', 'ring': 'Dots in a ring', 'bar': 'Bar that fills', 'arc': 'Turning ring', 'none': 'Nothing moves'}
LOGOS = {'wave': 'M with a dot', 'peaks': 'Mountains', 'white': 'Logo in one colour', 'blue': 'Logo in blue', 'pixel': 'Logo in pixels', 'picture': 'My own picture', 'none': 'No picture'}
BACKS = {'plain': 'Two colours', 'clouds': 'Sky with clouds'}


def version():
    try:
        with open('/etc/os-release', encoding='utf-8') as f:
            return re.search(r'(?m)^VERSION_ID="?([^"\n]*)', f.read())[1]
    except (OSError, TypeError):
        return ''


STYLES = {
    'default': dict(text='', text2='', top='#0b0f16', bottom='#0b0f16', ink='#ffffff', back='plain', logo='wave', anim='anniversary', speed=1.0),
    '11': dict(text='', text2='', top='#000000', bottom='#000000', ink='#ffffff', back='plain', logo='blue', anim='arc', speed=1.0),
    '10': dict(text='', text2='', top='#000000', bottom='#000000', ink='#ffffff', back='plain', logo='blue', anim='ring', speed=1.0),
    'mac': dict(text='', text2='', top='#000000', bottom='#000000', ink='#ffffff', back='plain', logo='wave', anim='bar', speed=1.0),
    'ubuntu': dict(text='Meridian OS', text2='', top='#1f1f1f', bottom='#1f1f1f', ink='#ffffff', back='plain', logo='wave', anim='ring', speed=1.0),
    '7': dict(text='Starting Meridian', text2='', top='#000000', bottom='#000000', ink='#ffffff', back='plain', logo='wave', anim='lights', speed=1.0),
    '98': dict(text='Meridian', text2='', top='#3f7fd0', bottom='#cfe6fb', ink='#10204c', back='clouds', logo='wave', anim='band', speed=1.0),
    '31': dict(text='Meridian OS', text2=('Version ' + version()).strip(), top='#000000', bottom='#000000', ink='#000000', back='plain', logo='pixel', anim='blocks', speed=1.0),
}
# earlier versions of Meridian: ready-made, see tools/make-old-versions.py. Changed in the mixer, they are drawn here with the logo of that time
for _k, _a in (('v10', 'none'), ('v12', 'orbit'), ('v14', 'orbit'), ('v20', 'orbit'), ('v21', 'factory'), ('v24', 'anniversary')):
    STYLES[_k] = dict(STYLES['default'], anim=_a, logo='wave')
OLD = {'v10': (160, 86.4), 'v12': (320, 0), 'v14': (320, 0)}   # size and place of the logo
READY = '/usr/share/meridian/boot-screens/'
# the boot screens of the Default theme: name on the button, movement, file
KINDS = {'anniversary': ('Meridian', 'anniversary', 'default'), 'factory': ('Factory', 'factory', 'factory'), 'classic': ('Classic', 'orbit', 'classic'), 'energy': ('Energy', 'flash', 'energy'), 'splash': ('Splash', 'splash', 'splash')}
for _k, _v in STYLES.items():
    _v['style'] = _k
FONTS = {'default': ('Inter', 57), '11': ('Meridian UI', 50), '10': ('Meridian UI', 50), 'mac': ('Inter', 50), 'ubuntu': ('Ubuntu', 50), '7': ('Open Sans', 50), '98': ('Liberation Sans', 75), '31': ('P052', 50)}


def png(im):
    data = QByteArray()
    buf = QBuffer(data)
    buf.open(QIODevice.WriteOnly)
    im.save(buf, 'PNG', 0)   # as small as it gets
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


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def line(k):
    """the M as one line from its right foot to its left one: the points up to the share k of the way"""
    left = [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(APEX, BEND, FOOT)) for t in (i / 24 for i in range(25))]
    pts = [(48 - x, y) for x, y in left[::-1]] + [DEEP] + left
    way, out = k * sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        if d >= way - 1e-6:
            out.append(tuple(p + (q - p) * way / d for p, q in zip(a, b)))
            break
        out.append(b)
        way -= d
    return out


def mark(px, ink, ball=None, k=1.0, sharp=False, edge=None):
    """the logo, px wide; with less than k = 1 only as far as it has been drawn"""
    im, p = canvas(px, px * BOX[3] / BOX[2])
    p.setRenderHint(QPainter.Antialiasing, not sharp)
    p.scale(px / BOX[2], px / BOX[2])
    p.translate(-BOX[0], -BOX[1])
    pts, way = line(k), QPainterPath()
    way.moveTo(*pts[0])
    for q in pts[1:]:
        way.lineTo(*q)
    if edge:   # a rim, where the background is as bright as the logo
        way = QTransform(.93, 0, 0, .93, 24 * .07, 24 * .07).map(way)
        p.setPen(QPen(QColor(edge), STROKE + 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(way)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(edge))
        p.drawEllipse(QPointF(*SPOT[:2]), SPOT[2] + .3, SPOT[2] + .3)
        p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(ink), STROKE - (.6 if edge else 0), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPath(way)
    if ball:
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(ball))
        p.drawEllipse(QPointF(*SPOT[:2]), SPOT[2] - (.7 if edge else 0), SPOT[2] - (.7 if edge else 0))
    p.end()
    return im


def bright(*colours):
    """whether the background is a light one"""
    return sum(.3 * c.red() + .59 * c.green() + .11 * c.blue() for c in map(QColor, colours)) / len(colours) > 140


def between(a, b, k):
    a, b = QColor(a), QColor(b)
    return QColor(*(round(x + (y - x) * k) for x, y in ((a.red(), b.red()), (a.green(), b.green()), (a.blue(), b.blue())))).name()


def flights(intro, meet, drawn, place, ly, morph):
    """for both dots: frame -> x, y, size. They swing around each other and become one at the right foot of the M, which it then draws."""
    def path(i):
        gx, gy = place((48 - FOOT[0], FOOT[1])) if morph else (0, ly)

        def at(t):
            if t >= meet and morph:
                return (*place(line((t - meet) / (drawn - meet))[-1]), .85)
            k = min(1.0, t / (meet if morph else intro * .62))
            a = i * math.pi + 4.6 * math.pi * k ** 1.25
            far = 250 * (1 - k ** 2.2) * (.70 + .30 * math.cos(3 * math.pi * k + i * 1.3))
            x, y = far * math.cos(a), ly - 20 * (1 - k) + far * .56 * math.sin(a + .35 * i)
            j = smooth((k - .45) / .55)
            return x + gx * j, y + (gy - ly) * j, 1.0
        return at
    return [path(i) for i in range(2)]


def collide(end, ly):
    """for both dots: frame -> x, y. They swing around each other, closer and closer, and hit each other in the middle of the logo."""
    def path(i):
        def at(t):
            k = min(1.0, t / end)
            a = i * math.pi + 4.6 * math.pi * k ** 1.25
            far = 250 * (1 - k ** 2.2) * (.70 + .30 * math.cos(3 * math.pi * k + i * 1.3))
            return far * math.cos(a), ly - 20 * (1 - k) + far * .56 * math.sin(a + .35 * i)
        return at
    return [path(i) for i in range(2)]


def spread(n):
    """n points along the M, evenly spaced"""
    return [line((i + .001) / (n - 1) if i < n - 1 else 1.0)[-1] for i in range(n)]


def splash(add, place, ly, lw, meet, intro, total, letter):
    """the two dots burst: drops fly out, slow down and gather as the M; one goes up, falls and becomes the dot.
    For any other picture (letter is false) they just fly away."""
    import random
    r = random.Random(7)
    k = intro / 130   # how long everything takes, with the speed that was chosen
    wide = STROKE * lw / BOX[2]
    points = spread(DROPS)
    shades = [disc(c, 96, False) for c in ('#2b5cf0', '#6fc3ff', '#3f8cff')]
    for i, q in enumerate(points):
        tx, ty = place(q)
        a = 2 * math.pi * ((i * 7) % DROPS) / DROPS + r.uniform(-.3, .3)   # neighbours in the M do not fly side by side
        far, small, start = r.uniform(55, 250), r.uniform(.25, .75), meet + (12 + 9 * i / DROPS) * k
        xs, ys, sc, op = [], [], [], []
        for t in range(total):
            u = max(0.0, (t - meet) / k)
            out = 1 - math.exp(-u / 5.5)
            x, y = far * out * math.cos(a), ly + far * .8 * out * math.sin(a) - 45 * out + .16 * min(u, 40) ** 2
            g = smooth((t - start) / (17 * k)) if letter else 0
            xs.append(x + (tx - x) * g)
            ys.append(y + (ty - y) * g)
            sc.append(round(small + (1 - small) * g ** 2, 1))   # few sizes, which can be kept
            op.append((1 if letter else max(0.0, 1 - u / 24)) if meet <= t < intro else 0)
        add('drop%d' % (i % 3), shades[i % 3], wide, wide, xs, ys, 2, sc, op, 'motion')
    for i in range(10):   # fine spray that just flies away
        a, far, size = 2 * math.pi * i / 10 + r.uniform(-.2, .2), r.uniform(190, 330), r.uniform(.12, .26)
        out = [1 - math.exp(-max(0.0, t - meet) / k / 8) for t in range(total)]
        add('drop%d' % (i % 3), shades[i % 3], wide, wide, [far * q * math.cos(a) for q in out], [ly + far * .8 * q * math.sin(a) + .16 * max(0.0, min(24, (t - meet) / k)) ** 2 for t, q in enumerate(out)],
            4, size, [0 if t < meet else max(0.0, 1 - (t - meet) / (24 * k)) for t in range(total)], 'motion')
    # the wave that runs out from where they hit
    im, p = canvas(480, 480)
    g = QRadialGradient(QPointF(240, 240), 240)
    for at, o in ((0, 0), (.70, 0), (.88, .85), (.94, .5), (1, 0)):
        c = QColor('#8fd0ff')
        c.setAlphaF(o)
        g.setColorAt(at, c)
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawEllipse(QRectF(0, 0, 480, 480))
    p.end()
    u = [max(0.0, min(1.0, (t - meet) / (20 * k))) for t in range(total)]
    add('wave', im, 460, 460, 0, ly, 2, [.08 + .92 * (1 - (1 - q) ** 2.4) for q in u], [0 if t < meet else .5 * (1 - q) ** 1.6 for t, q in enumerate(u)], 'motion')
    near = [max(0.0, 1 - (meet - t) / (7 * k)) if t < meet else max(0.0, 1 - (t - meet) / (11 * k)) for t in range(total)]
    add('merge', disc('#9fd8ff', 240, True), 330, 330, 0, ly, 5, [.30 + .70 * smooth(q) for q in near], [smooth(q) for q in near], 'motion')
    if not letter:
        return
    # the drop that becomes the dot
    bx, by = place(SPOT[:2])
    size, up, land = 2 * SPOT[2] * lw / BOX[2], 11 * k, 27 * k
    top = by - ly + 150
    ys, op = [], []
    for t in range(total):
        q = t - meet
        if q < up:
            y = ly - 150 * (1 - (1 - max(0.0, q) / up) ** 2)
        elif q < land:
            y = by - top * (1 - ((q - up) / (land - up)) ** 2)
        else:
            y = by
            for a, b, h in ((land, land + 8 * k, 28), (land + 8 * k, land + 12 * k, 8)):   # it bounces twice
                if a <= q < b:
                    y = by - h * 4 * (q - a) / (b - a) * (1 - (q - a) / (b - a))
        ys.append(y)
        op.append(1 if meet <= t < intro else 0)
    add('ball', disc(BALL, 160, False), size, size, bx, ys, 6, 1, op, 'motion')


def gleam(colour):
    """the light around a small ball"""
    im, p = canvas(160, 160)
    g = QRadialGradient(QPointF(80, 80), 80)
    for i in range(9):
        c = QColor(colour)
        c.setAlphaF(.95 * (1 - i / 8) ** 2)
        g.setColorAt(i / 8, c)
    p.fillRect(im.rect(), g)
    p.end()
    return im


def halo(im, w, h):
    """the light around a picture that is w x h large: the picture blurred, and how much wider it is than the picture"""
    k, px = 2.5, 1.2
    side = w * (k - 1) / 2
    out, p = canvas((w + 2 * side) * px, (h + 2 * side) * px)
    p.drawImage(QRectF(side * px, side * px, w * px, h * px), im)
    p.end()
    sharp, (light, p) = out, canvas(out.width(), out.height())
    small, sizes = sharp, []
    for step in range(6):
        sizes.append((small.width(), small.height()))
        small = small.scaled(max(1, small.width() // 2), max(1, small.height() // 2), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
        if step:   # the wider, the softer
            big = small
            for q in reversed(sizes):
                big = big.scaled(q[0], q[1], Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            for o in ((), (.25,), (.35,), (.55,), (.85,), (1, 1))[step]:
                p.setOpacity(o)
                p.drawImage(0, 0, big)
    p.end()
    return light, k


def flash(add, ly, white, intro, total):
    """One dot runs along the M and the other around the place of the dot, faster and faster. They stop at the middle of the M and on the dot,
    circle each other until their trails are a ring of light, and then everything is white for a moment."""
    k = white / 172
    here, stay, ring_ = 104 * k, 112 * k, 60 * k   # both have arrived; they start to circle; for how long
    lw = 220
    lh = lw * BOX[3] / BOX[2]
    place = lambda q: ((q[0] - BOX[0] - BOX[2] / 2) * lw / BOX[2], ly + (q[1] - BOX[1] - BOX[3] / 2) * lh / BOX[3])
    track, spike, spot = [place(q) for q in spread(301)], place(DEEP), place(SPOT[:2])
    half, middle = (spot[1] - spike[1]) / 2, (spot[1] + spike[1]) / 2
    part = lambda q: max(0.0, min(1.0, q))
    grow = lambda x, q: (q ** x - 1) / (q - 1)   # from 0 to 1, faster and faster

    def where(t, low):
        if t >= stay:   # around each other
            q = part((t - stay) / ring_)
            a = math.pi / 2 + (0 if low else math.pi) + 2 * math.pi * 6.5 * grow(q, 9)
            far, y = half + (150 - half) * smooth(q * 1.15), middle + (ly - middle) * smooth(q * 1.6)
            return far * math.cos(a), y + far * math.sin(a)
        if t >= here:
            return spot if low else spike
        if low:   # around the place of the dot, and onto it
            a, far = 2 * math.pi * 8 * grow(part(t / (here - 10 * k)), 8), 40 * (1 - smooth((t - here + 24 * k) / (14 * k)))
            return spot[0] + far * math.cos(a), spot[1] + far * math.sin(a)
        q = 4.5 * grow(part(t / here), 7) % 2   # along the M, back and forth, until its middle
        q = (q if q < 1 else 2 - q) * 300
        i = min(299, int(q))
        return tuple(m + (n - m) * (q - i) for m, n in zip(track[i], track[i + 1]))

    # So many lights on top of each other are too much work while the computer starts: they are drawn here, one picture for every moment.
    lights = [disc(c, 200, True) for c in ('#6fc3ff', '#2b5cf0')]   # light blue on the M, dark blue below

    def moment(p, t):
        circling, q = t >= stay, part((t - stay) / ring_)
        v = .35 + .65 * q if circling else .55 * part(t / here)
        for low, many in ((0, 34), (1, 18)):
            if circling:   # never longer than half a turn
                lag = min(2.2 + 3.2 * v, 12.5 / (6.5 * 25 / 60 * math.log(9) * 9 ** q / 8)) * k
            else:
                lag = ((3 + 5 * t / here) if low else (5 + 6 * t / here)) * k
            for j in reversed(range(many)):
                back = j / many
                x, y = where(max(0, t - lag * back), low)
                size = 130 * (.62 + 1.35 * v ** 1.8) * (1 - (.75 - .55 * v if circling else .45) * back) * (.72 + .28 * smooth((t - stay) / (14 * k)))
                full = 1 if j == 0 else (.30 + .45 * v) * (1 if low else .6) if circling else .5
                p.setOpacity(smooth(t / (10 * k)) * (1 - (.95 - .75 * v) * back) * full)
                p.drawImage(QRectF(x - size / 2, y - ly - size / 2, size, size), lights[low])

    cell = 192
    for n, (a, b, count, cols, wide) in enumerate(((0, round(stay), 112, 14, 330), (round(stay), white, 60, 12, 580))):
        sheet, p = canvas(cols * cell, count // cols * cell)
        for i in range(count):
            p.save()
            p.translate(i % cols * cell + cell / 2, i // cols * cell + cell / 2)
            p.setClipRect(QRectF(-cell / 2, -cell / 2, cell, cell))
            p.scale(cell / wide, cell / wide)
            moment(p, a + i * (b - a) / count)
            p.restore()
        p.end()
        add('film%d' % n, sheet, wide, wide, 0, ly, 4, 1, [1 if a <= t < b else 0 for t in range(total)], 'film', cells=[cols, count // cols, a, b])
    up = lambda t, a: max(0.0, min(1.0, (t - a * white) / ((1 - a) * white))) if t < white else 0
    hold, gone = white + 9 * k, intro - 2 * k
    after = lambda t: max(0.0, min(1.0, (t - hold) / (gone - hold)))   # a ball of light stays longer than the white
    im, p = canvas(480, 480)   # the trails become one ring
    g = QRadialGradient(QPointF(240, 240), 240)
    for at, o in ((0, 0), (.40, .05), (.66, .95), (.72, .95), (1, 0)):
        q = QColor('#dff0ff')
        q.setAlphaF(o)
        g.setColorAt(at, q)
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawEllipse(QRectF(0, 0, 480, 480))
    p.end()
    add('ring', im, 430, 430, 0, ly, 6, 1, [up(t, .80) ** 2 for t in range(total)], 'motion')
    add('fire', disc('#e6f3ff', 480, True), 860, 860, 0, ly, 7, [round(.3 + .7 * up(t, .89) ** 1.5, 1) if t < white else round(1 - .5 * after(t), 1) for t in range(total)], [smooth(up(t, .89)) if t < white else (1 - after(t)) ** 1.5 for t in range(total)], 'motion')
    im, p = canvas(16, 10)
    p.fillRect(im.rect(), QColor(WHITE))
    p.end()
    add('flash', im, 960, 600, 0, 0, 0, 1, [up(t, .972) if t < white else 1 if t < hold else (1 - after(t)) ** 3.5 for t in range(total)], 'cover')


def coming(q):
    """how large the logo is while it flies in; it lands so hard (q = 1) that it bounces"""
    return 1 + 4.2 * (1 - q) ** 2.2 if q < 1 else 1 - .13 * math.sin(math.pi * min(1.0, (q - 1) / .55)) * (1 if q < 1.55 else 0)


def factory(add, ly, logo, lw, lh, white, there, total):
    """A ball of light wobbles between two machines until everything is bright (tools/make-factory-film.py); then the logo comes flying from the front."""
    for i in range(2):
        with open('/usr/share/meridian/factory/film%d.png' % i, 'rb') as f:
            add('forge%d' % i, f.read(), 1152, 720, 0, ly, 4, 1, [1 if i * white <= 2 * t < (i + 1) * white else 0 for t in range(total)], 'film', cells=[7, 4, round(i * white / 2), round((i + 1) * white / 2)])
    if logo is not None:
        w, h, cw, ch, half = 1440, 900, 576, 360, max(1, round((there - white) / 2))
        soft, p = canvas(cw, ch)   # what comes near the edge fades
        p.scale(cw / 200, ch / 200)
        g = QRadialGradient(QPointF(100, 100), 100)
        for at, o in ((0, 1), (.62, 1), (.8, .55), (1, 0)):
            g.setColorAt(at, QColor(0, 0, 0, round(255 * o)))
        p.fillRect(QRectF(0, 0, 200, 200), g)
        p.end()
        light, k = halo(mark(640, '#3a9bff', '#3a7dff'), 220, 220 * BOX[3] / BOX[2])
        sheet, p = canvas(5 * cw, 2 * ch)
        for i in range(10):
            cell, c = canvas(cw, ch)
            c.translate(cw / 2, ch / 2)
            c.scale(cw / w, cw / w)
            for j in range(4):   # quick, so it leaves a trail
                z = coming((i + 1 - .3 * (3 - j)) / 20)
                c.setOpacity((.18, .28, .45, 1)[j])
                if j == 3:
                    c.drawImage(QRectF(-lw * k * z / 2, -(lh + lw * (k - 1)) * z / 2, lw * k * z, (lh + lw * (k - 1)) * z), light)
                c.drawImage(QRectF(-lw * z / 2, -lh * z / 2, lw * z, lh * z), logo)
            c.setOpacity(1)
            c.resetTransform()
            c.setCompositionMode(QPainter.CompositionMode_DestinationIn)
            c.drawImage(0, 0, soft)
            c.end()
            p.drawImage(i % 5 * cw, i // 5 * ch, cell)
        p.end()
        add('coming', sheet, w, h, 0, ly, 4, 1, [1 if white <= t < white + half else 0 for t in range(total)], 'film', cells=[5, 2, white, white + half])
        im, p = canvas(480, 480)   # the shock wave when it lands
        g = QRadialGradient(QPointF(240, 240), 240)
        for at, o in ((0, 0), (.62, 0), (.86, .75), (.92, 1), (.96, .5), (1, 0)):
            c = QColor('#8fcbff')
            c.setAlphaF(o)
            g.setColorAt(at, c)
        p.fillRect(im.rect(), g)
        p.end()
        wave = [max(0.0, min(1.0, (t - there + 1) / (white * .22))) for t in range(total)]
        add('ring', im, 1000, 1000, 0, ly, 1, [round((.2 + .8 * (1 - (1 - q) ** 2)) * 16) / 16 for q in wave], [.8 * (1 - q) ** 1.5 if q > 0 else 0 for q in wave], 'motion')
    k = white / 144
    im, p = canvas(16, 10)
    p.fillRect(im.rect(), QColor(WHITE))
    p.end()
    add('flash', im, 960, 600, 0, 0, 0, 1, [smooth((t - 116 * k) / (26 * k)) ** 1.6 if t < white else max(0.0, 1 - (t - white) / (20 * k)) ** 1.7 for t in range(total)], 'cover')


ANNIVERSARY = '/usr/share/meridian/anniversary/'
BLUR = (40, 90, 180, 330, 560)   # how far the pictures of the three logos are smeared, see tools/blur-anniversary.py


def anniversary_times():
    """in seconds: when each of the three logos comes, stands, goes and is gone; faster and faster. Then when it gets white, is white, fades and is over"""
    turns, t = [], 0.0
    for i in range(20):
        slide = .45 if i < 3 else max(.11, .45 * .86 ** (i - 2))
        stay = 1 if i < 3 else .35 * .55 ** (i - 3)
        stay = 0 if stay < .03 else stay
        come, there = (-1.0, 0.0) if i == 0 else (t, t + slide)
        turns.append((come, there, there + stay, there + stay + slide))
        t = there + stay + slide * .86   # the next one comes when this one is almost out
    white = turns[-1][3] - .12
    return turns, white - .2, white, white + .36, white + 1.68


def anniversary(add, total, speed, names=('peaks', 'm', 'wave', 'circle')):
    """The logos of Meridian 2, 3.0, 1.2 and 1.0 slide through, blurred by their speed, until the screen flashes white:
    one from the left to the right, the next from the top to the bottom, and so on"""
    turns, dawn, white, fade, end = anniversary_times()
    middle = 86.4   # of the screen; the scene is measured from a place a little above it

    def place(turn, t, out):
        come, there, go, gone = turn
        if t < there:
            return -out * (1 - (t - come) / (there - come)) ** 3
        return out * ((t - go) / (gone - go)) ** 3 if t > go else 0.0

    for k, name, down in [(k, n, d) for k, n in enumerate(names) for d in (False, True)]:
        out = 840 if down else 1300   # there it is out of sight
        moves = {}   # how much it is smeared -> frame -> place
        for t in range(total):
            now = t * speed / FPS
            for i, turn in enumerate(turns):
                if i % len(names) == k and bool(i % 2) == down and turn[0] <= now < turn[3] and now < white:
                    a, b = (place(turn, max(turn[0], min(turn[3], now + q * .5 / FPS)), out) for q in (-1, 1))
                    far = min(range(-1, len(BLUR)), key=lambda i: abs((BLUR[i] if i >= 0 else 0) - (b - a)))
                    moves.setdefault(far, {})[t] = place(turn, now, out)
        for far, way in sorted(moves.items()):
            file = name + ('v' if down and far >= 0 else '') + (str(far) if far >= 0 else '')
            more = 2 * BLUR[far] if far >= 0 else 0
            with open(ANNIVERSARY + file + '.png', 'rb') as f:
                on = [way.get(t, 0.0) for t in range(total)]
                x, y = (0, [middle + v for v in on]) if down else (on, middle)
                add(file, f.read(), 640 + (0 if down else more), 480 + (more if down else 0), x, y, 4, 1, [round(min(1.0, 1 - (t * speed / FPS - dawn) / (white - dawn)), 4) if t in way else 0 for t in range(total)], 'motion')
    im, p = canvas(16, 10)
    p.fillRect(im.rect(), QColor(WHITE))
    p.end()
    add('flash', im, 960, 600, 0, 0, 0, 1, [flashed(t * speed / FPS) for t in range(total)], 'cover')


def flashed(now):
    """how white the screen is, as in Energy"""
    _, dawn, white, fade, end = anniversary_times()
    return max(0.0, min(1.0, (now - dawn) / (white - dawn))) if now < fade else (1 - min(1.0, (now - fade) / (end - fade))) ** 2.6


def scene(spec):
    s = dict(STYLES['default'])
    s.update(STYLES.get(spec.get('style'), {}))
    s.update({k: v for k, v in spec.items() if k in s or k == 'picture'})
    img, els, old = {}, [], s['style']
    if old[0] == 'v':
        if all(s[k] == v for k, v in STYLES[old].items()):
            with open(READY + old + '.json') as f:
                return json.load(f)
        s['style'] = 'default'
    family, size = FONTS[s['style']]
    speed = min(2.0, max(.5, float(s['speed'])))

    def add(name, im, w, h, x=0, y=0, z=1, sc=1, o=1, kind='item', **more):
        if name not in img:
            img[name] = base64.b64encode(im).decode() if isinstance(im, bytes) else png(im)
        rnd = lambda v: [round(q, 4) for q in v] if isinstance(v, list) else round(v, 4)
        els.append(dict(img=name, w=round(w, 2), h=round(h, 2), x=rnd(x), y=rnd(y), z=z, s=rnd(sc), o=rnd(o), kind=kind, **more))

    if s['back'] == 'clouds':
        add('back', clouds(s['top'], s['bottom']), 960, 600, z=0, kind='cover')
    anim, intro, frames = s['anim'], 0, 1
    if anim == 'orbit':
        frames = round(50 / speed)
    elif anim == 'lights':
        intro, frames = round(130 / speed), round(70 / speed)
    elif anim == 'flash':
        intro, frames = round(224 / speed), round(100 / speed)
    elif anim == 'anniversary':
        intro, frames = round(anniversary_times()[-1] * FPS / speed), round(50 / speed)
    elif anim == 'factory':
        intro, frames = round(86 / speed), round(70 / speed)
    elif anim == 'splash':
        intro, frames = round(130 / speed), round(50 / speed)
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
    ours = anim == 'anniversary' and old == 'default' and s['logo'] in ('wave', 'peaks') and not s['text'].strip() and not s['text2'].strip()   # the large M of 3.1, or the large mountains of 3.0
    logo, lw, lh = None, 0, 0
    if s['logo'] == 'peaks' and anim in ('flash', 'factory', 'splash', 'lights'):   # these are drawn for the M
        s['logo'] = 'wave'
    if ours:
        pass
    elif s['logo'] == 'picture' and spec.get('picture'):
        logo = QImage(spec['picture'])
        if logo.isNull():
            logo = None
        else:
            logo = logo.scaled(640, 640, Qt.KeepAspectRatio, Qt.SmoothTransformation) if max(logo.width(), logo.height()) > 640 else logo
            k = 320 / max(logo.width(), logo.height())
            lw, lh = logo.width() * k, logo.height() * k
    elif s['logo'] == 'peaks':
        logo = QImage(ANNIVERSARY + 'peaks.png')
        lw, lh = 300, 225
    elif s['logo'] == 'wave' and old in OLD:
        logo, lw, lh = QImage(READY + old.replace('v14', 'v12') + '/logo.png'), OLD[old][0], OLD[old][0]
    elif s['logo'] in ('wave', 'pixel', 'white', 'blue'):
        lw = 220 if s['style'] in ('default', '7', '11', '10', 'mac', 'ubuntu') else 290
        lh = lw * BOX[3] / BOX[2]
        ink, ball = (BLUE if bright(s['top'], s['bottom']) else WHITE), BALL
        if s['logo'] == 'white':
            ink, ball = s['ink'], s['ink']
        elif s['logo'] == 'blue':
            ink = '#1b9cf0' if s['style'] == '11' else '#16adef'
            ball = between(ink, WHITE, .45)
        if s['logo'] == 'pixel':
            small = mark(150 if s['style'] == '31' else 26, WHITE if s['style'] == '31' else ink, ball, sharp=True).convertToFormat(QImage.Format_ARGB32)
            logo = small.scaled(small.width() * 14, small.height() * 14)
            if s['style'] == '31':
                logo, lw, lh = stamped(small)
        else:
            logo = mark(640, '#2356bd' if s['back'] == 'clouds' and ink == BLUE else ink, ball, edge=WHITE if s['back'] == 'clouds' and ink == BLUE else None)
    row = lambda y: 86 + (y - PH / 2) * DOT   # the 3.1 panel sits in the middle of the screen
    ly = OLD[old][1] if old in OLD else 0 if s['style'] == 'default' else row(128) if s['style'] == '31' else -40
    if s['style'] == '31':
        add('frame', panel(), PW * DOT, PH * DOT, 0, row(PH / 2), 1)
    burst = anim == 'splash'
    hit = round(intro * .50)   # where the two dots hit each other
    white = round(intro * 172 / 224)   # when the whole screen is white
    glows = anim in ('flash', 'factory')
    if anim == 'factory':
        white = round(intro * 56 / 86)
        there = white + round(intro * 10 / 86)   # the logo has landed
    born = lambda t: smooth((t - white * (1 + 7 / 172)) / (white * 12 / 172)) if anim == 'flash' else smooth((t - there + 1) / (intro * .09))   # what comes out of the white
    if anim == 'anniversary':   # what is there at the end comes out of the white
        born = lambda t: math.sqrt(1 - flashed(t * speed / FPS)) if t * speed / FPS > anniversary_times()[3] else 0.0
    morph = anim == 'lights' and s['logo'] == 'wave'
    if morph:   # the dots are one, at the right foot of the M; the line is in its middle, where the ball drops out; the M is complete and the ball on the ground
        meet, fall, drawn = round(intro * .47), round(intro * .47) + round(intro * .17), round(intro * .47) + 2 * round(intro * .17)
    place = lambda q: ((q[0] - BOX[0] - BOX[2] / 2) * lw / BOX[2], ly + (q[1] - BOX[1] - BOX[3] / 2) * lh / BOX[3])
    if logo is not None:
        if burst:   # the finished logo comes up over the drops
            k = intro / 130
            o = [smooth((t - hit - 39 * k) / (6 * k)) for t in range(intro)] + [1.0] * frames
            pulse = [.75 * smooth((t - hit - 24 * k) / (30 * k)) for t in range(intro)] + [.55 + .2 * math.cos(2 * math.pi * i / frames) for i in range(frames)]
            add('glow', disc('#5aa8ff', 360, True), 520, 520, 0, ly, 1, 1, pulse, 'motion')
        elif glows:   # the logo itself glows, and the glow fades in and out
            glow = [0.0 if t < white else 1.0 for t in range(intro)] + [.5 + .5 * math.cos(2 * math.pi * i / frames) for i in range(frames)]
            shine = mark(640, '#3a9bff', '#3a7dff') if s['logo'] == 'wave' else logo
            im, k = halo(shine, lw, lh)
            add('halo', im, lw * k, lh + lw * (k - 1), 0, ly, 1, 1, [(.08 + .92 * q) * born(t) for t, q in enumerate(glow)], 'motion')
            o = [(.76 + .24 * q) * born(t) for t, q in enumerate(glow)]
            if anim == 'factory':   # the logo fades too; it is there as soon as it has landed
                seen = white + max(1, round((there - white) / 2))   # until then it is part of the film
                o = [.38 + .62 * q if t >= seen else 0 for t, q in enumerate(glow)]
                size = [round(coming((t + 1 - white) / (there - white)), 4) if seen <= t < intro else 1 for t in range(total)]
                els[-1].update(o=[round((.05 + .95 * q) if t >= seen else 0, 4) for t, q in enumerate(glow)], s=size)
        elif anim == 'lights':
            o = [0.0] * intro + [1.0] * frames if morph else [smooth((i - intro * .72) / (intro * .28)) for i in range(intro)] + [1.0] * frames
            pulse = [0.0 if i < intro * .62 else .75 * smooth((i - intro * .62) / (intro * .38)) for i in range(intro)] + [.55 + .2 * math.cos(2 * math.pi * i / frames) for i in range(frames)]
            add('glow', disc('#5aa8ff', 360, True), 520, 520, 0, ly, 1, 1, pulse, 'motion')
        else:
            o = [round(born(t), 4) for t in range(total)] if anim == 'anniversary' else 1
        add('logo', logo, lw, lh, 0, ly, 3 if burst else 2, size if anim == 'factory' else 1, o)
    # ---- words
    later = [born(t) for t in range(total)] if glows or anim == 'anniversary' else 1   # they are there after the flash
    y = 163 if s['style'] == 'default' else row(272) if s['style'] == '31' else ly + (225 if s['style'] == '98' else 190)
    text = s['text'].strip()[:40]
    if ours:
        # a line around the M glows, and lights run along it. In 3.0 it is behind the mountains: the lights disappear there and come out again
        kind = '-m' if s['logo'] == 'wave' else ''
        glow = [born(t) * (.92 + .08 * math.cos(2 * math.pi * max(0, t - intro) / frames)) for t in range(total)]
        for file, w, h, y, z, o in (('rim', 720, 640, 364, 1, glow), ('summit', 840, 930, 475, 3, later)):
            with open(ANNIVERSARY + file + kind + '.png', 'rb') as f:
                add('name' if file == 'summit' else file, f.read(), w, h, 0, y - 453.6, z, 1, o)
        for file, cols, rows, a, b in (('begin', 5, 5, intro - round(25 / speed), intro), ('runs', 10, 5, intro, total)):
            with open(ANNIVERSARY + file + kind + '.png', 'rb') as f:
                add(file, f.read(), 640, 600, 0, 378 - 453.6, 2, 1, [1.0 if a <= t < b else 0.0 for t in range(total)], 'film', cells=[cols, rows, a, b])
    elif not text and s['style'] == 'default':
        name = QImage(NAME)
        if s['ink'].lower() != '#ffffff':
            p = QPainter(name)
            p.setCompositionMode(QPainter.CompositionMode_SourceIn)
            p.fillRect(name.rect(), QColor(s['ink']))
            p.end()
        add('name', name, 280, 55, 0, y, 2, 1, later)
    elif text and s['style'] == '31':
        im, w, h = lettering(text, family, 62, s['ink'], True)
        add('starting' if text.startswith('Starting') else 'name', im, w, h, 0, y, 2)
    elif text:
        im, w, h = words(text, family, 50 if s['style'] not in ('98', '31') else 75, {'7': 34, 'default': 44, '11': 34, '10': 34, 'mac': 34, 'ubuntu': 40}.get(s['style'], 66), s['ink'])
        add('starting' if text.startswith('Starting') else 'name', im, w, h, 0, y, 2, 1, later)
    if s['text2'].strip() and s['style'] == '31':
        im, w, h = lettering(s['text2'].strip()[:60], family, 30, s['ink'], False)
        add('line', im, w, h, 0, row(356), 2)
    elif s['text2'].strip():
        im, w, h = words(s['text2'].strip()[:60], family, 50, 26 if s['style'] not in ('98', '31') else 32, s['ink'])
        add('line', im, w, h, 0, y + (48 if s['style'] not in ('98', '31') else 60), 2, 1, later)
    # ---- movement
    ay = 280 if s['style'] == 'default' else row(420) if s['style'] == '31' else y + (120 if s['text2'].strip() else 90)
    if anim == 'flash':
        flash(add, ly, white, intro, total)
    if anim == 'anniversary':
        anniversary(add, total, speed, ('m', 'wave', 'circle') if old != 'default' else ('peaks', 'm', 'wave', 'circle') if s['logo'] == 'peaks' else ('m', 'peaks', 'wave', 'circle'))
    if anim == 'factory':
        factory(add, ly, logo, lw, lh, white, there, total)
    if burst:   # the two dots fly around, hit each other and burst; the drops become the logo
        for i, (c, way) in enumerate(zip(('#2b5cf0', '#6fc3ff'), collide(hit, ly))):   # dark blue and light blue
            xs, ys = zip(*(way(min(t, hit)) for t in range(total)))
            add('light%d' % i, disc(c, 200, True), 130, 130, list(xs), list(ys), 5, 1, [smooth(t / 10) if t < hit else max(0.0, 1 - (t - hit) / 3) for t in range(total)], 'motion')
        splash(add, place, ly, lw or 220, hit, intro, total, s['logo'] == 'wave')
    if anim == 'anniversary':   # the three dots, a little larger; they begin to move when the white is gone
        for i, c in enumerate(DOTS[::-1]):
            a, k = math.pi / 2 - i * math.pi * 2 / 3, 1.6 if ours else 1
            co = [math.cos(2 * math.pi * (max(0, t - intro) / frames - i / 6)) for t in range(total)]
            dy = 508.4 if ours else ay
            add('dot%d' % i, disc(c, 96, False), 19 * k, 19 * k, [28 * k * q * math.cos(a) for q in co], [dy + 28 * k * q * math.sin(a) for q in co], 4, [(3 + 16 * abs(q)) / 19 for q in co], later, 'motion')
    if anim == 'orbit' or glows or burst:   # each dot glides through the centre on its own line, largest at the ends
        for i, c in enumerate(DOTS[::-1]):
            a = math.pi / 2 - i * math.pi * 2 / 3
            co = [math.cos(2 * math.pi * ((2 if glows else 1) * (t - intro) / frames - i / 6)) for t in range(total)]
            here = [smooth((t - intro * .86) / (intro * .14)) for t in range(intro)] + [1.0] * frames if burst else later   # after the splash
            if glows:   # they glow too, and that fades in and out a little
                soft = [(.62 + .38 * math.cos(2 * math.pi * max(0, t - intro) / frames)) * born(t) for t in range(total)]
                add('shine%d' % i, gleam(c), 76, 76, [28 * q * math.cos(a) for q in co], [ay + 28 * q * math.sin(a) for q in co], 2, [(3 + 16 * abs(q)) / 19 for q in co], soft, 'motion')
            add('dot%d' % i, disc(c, 48, False), 19, 19, [28 * q * math.cos(a) for q in co], [ay + 28 * q * math.sin(a) for q in co], 3, [(3 + 16 * abs(q)) / 19 for q in co], here, 'motion')
    elif anim == 'lights':
        paths = flights(intro, meet if morph else land, drawn if morph else intro, place, ly, morph)
        for i, c in enumerate(('#2b5cf0', '#6fc3ff')):   # dark blue and light blue
            xs, ys, sc, op = [], [], [], []
            for t in range(total):
                x, y, z = paths[i](min(t, intro - 1))
                xs.append(x)
                ys.append(y)
                sc.append(z)
                gone = ((drawn, .06) if i else (meet, .04)) if morph else (intro * .9, .1)   # the light blue one goes on
                op.append(smooth(t / 10) if t < gone[0] else max(0.0, 1 - (t - gone[0]) / (intro * gone[1])))
                if logo is None and t >= land:   # nothing to become: the dots go on circling
                    a = 2 * math.pi * ((t - intro) / frames + i / 2)
                    k = smooth((t - land) / max(1, intro - land))
                    xs[-1], ys[-1], sc[-1], op[-1] = x + (60 * math.cos(a) - x) * k, y + (ly + 60 * math.sin(a) - y) * k, z + (.6 - z) * k, 1
            add('light%d' % i, disc(c, 200, True), 130, 130, xs, ys, 5, sc, op, 'motion')
        if morph:
            mx, my = place(DEEP)
            near = [max(0.0, 1 - abs(t - meet) / (intro * .09)) for t in range(total)]   # one bright light where they become one
            add('merge', disc('#9fd8ff', 240, True), 260, 260, *place((48 - FOOT[0], FOOT[1])), 4, [.35 + .65 * smooth(q) for q in near], [smooth(q) for q in near], 'motion')
            for q in range(STEPS):   # the line behind the light, a picture for every step; the last one stays until the logo takes over
                a, b = (meet + round((drawn - meet) * v / STEPS) for v in (q, q + 1))
                add('morph%d' % q, mark(440, ink, None, (q + 1) / STEPS), lw, lh, 0, ly, 2, 1, [1 if a <= t < (b if q < STEPS - 1 else intro) else 0 for t in range(total)], 'motion')
            # the ball drops out of the middle when the line gets there, lands when the line is done, bounces and is the dot
            bx, by = place(SPOT[:2])
            down = (drawn - fall) / intro
            size, high, hops = 2 * SPOT[2] * lw / BOX[2], by - my, ((0, down, 1), (down, down + .08, .26), (down + .08, down + .125, .07))
            ys, op = [], []
            for t in range(total):
                k, y = (t - fall) / intro, by
                for a, b, h in hops:
                    if a <= k < b:
                        q = (k - a) / (b - a)
                        y = by - high * h * (1 - q * q if h == 1 else 4 * q * (1 - q))
                ys.append(y)
                op.append(1 if fall <= t < intro else 0)
            add('ball', disc(ball, 160, False), size, size, bx, ys, 6, 1, op, 'motion')
            add('light1', disc('#6fc3ff', 200, True), 130, 130, bx, ys, 3, .62, [.8 * o * (1 - smooth((t - fall) / (intro * .24))) for t, o in enumerate(op)], 'motion')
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
            p.fillRect(im.rect(), QColor(DOTS[i]))
            p.end()
            pos = [-130 + 300 * t / frames - i * 19 for t in range(frames)]
            add('block%d' % i, im, 14, 14, pos, ay, 3, 1, [1.0 if abs(q) <= 108 else 0.0 for q in pos], 'motion')
    elif anim == 'band':   # one picture as wide as the screen, following itself
        im, p = canvas(800, 26)
        g = QLinearGradient(0, 0, 800, 0)
        for at, c in ((0, '#123a8c'), (.25, '#3b82f6'), (.5, '#dff6ff'), (.62, '#35cff5'), (.8, '#2650d0'), (1, '#123a8c')):
            g.setColorAt(at, QColor(c))
        p.fillRect(im.rect(), g)
        p.end()
        add('band', im, 1, 26, [t / frames for t in range(frames)], 0, 3, 1, 1, 'band')
    return dict(version=1, top=s['top'], bottom=s['bottom'], ink=s['ink'], fps=FPS, intro=intro, frames=total, els=els, images=img)
