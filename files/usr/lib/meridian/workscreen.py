"""The screen while Meridian OS updates or installs: a crane lowers the right leg of the M and lifts it again, a brush paints the dot. The desktop
seems to shut down for it, but it goes on behind this window, and so does the work: this only shows it. If the screen cannot be shown or is closed,
nothing else stops. Used by Meridian Mixer (updates) and meridian-install-screen (the installer).
The drawing is design/update-animations/animations.html of the source code, in the measures of a screen with 1920 x 1080 points."""
import math, re, time
from PyQt5.QtCore import QPointF, QRect, QRectF, Qt, QTimer
from PyQt5.QtGui import QBrush, QColor, QFont, QFontMetricsF, QGuiApplication, QPainter, QPainterPath, QPen, QPixmap, QTransform
from PyQt5.QtWidgets import QWidget

BACK, WHITE, BLUE, SOFT = '#0b0f16', '#ffffff', '#89afee', '#a9b6cc'
YELLOW, OCHRE = '#f4b740', '#c48a1e'
V = 'M8.4 41.2Q1.7 24 8.4 6.8L24 27.3L39.6 6.8'
LEG = 'M39.6 6.8Q46.3 24 39.6 41.2'
K, CY = 12, 545
TX, JIB, FLOOR = 1560, 96, 1000
LINES = 34


def path(d):
    p, x, y = QPainterPath(), 0.0, 0.0
    for c, rest in re.findall('([MLHVQCZ])([^MLHVQCZ]*)', d):
        n = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', rest)]
        if c == 'M':
            p.moveTo(*n)
        elif c == 'L':
            p.lineTo(*n)
        elif c == 'H':
            p.lineTo(n[0], p.currentPosition().y())
        elif c == 'V':
            p.lineTo(p.currentPosition().x(), n[0])
        elif c == 'Q':
            p.quadTo(*n)
        elif c == 'C':
            p.cubicTo(*n)
        else:
            p.closeSubpath()
    return p


def clamp(v):
    return min(1.0, max(0.0, v))


def seg(t, a, b):
    """from 0 to 1 between the times a and b, softly"""
    v = clamp((t - a) / (b - a))
    return v * v * v * (v * (6 * v - 15) + 10)


def pen(c, w, alpha=1.0):
    q = QColor(c)
    q.setAlphaF(alpha)
    return QPen(q, w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)


def zigzag():
    d = 'M-34 -40'
    for i in range(8):
        d += 'L%d %d' % (-46 if i % 2 else 46, -33 + i * 11)
    return path(d)


BRISTLES = path('M0 0C-7 14 -22 24 -19 50L19 50C22 24 9 16 0 0Z')
PAINT = path('M0 0C-7 14 -21 22 -20 34Q-8 27 0 34Q12 41 20 33C20 22 8 15 0 0Z')
HANDLE = path('M-17 84H17C15 112 9 120 10 150L12 236C12 252 -12 252 -12 236L-10 150C-9 120 -15 112 -17 84Z')
ZIG = zigzag()
V_PATH, LEG_PATH = path(V), path(LEG)


def brush(q):
    q.setPen(Qt.NoPen)
    q.fillPath(BRISTLES, QColor('#e9d3a6'))
    q.fillPath(PAINT, QColor(BLUE))
    q.setBrush(QColor('#b9c4d6'))
    q.drawRoundedRect(QRectF(-21, 48, 42, 36), 4, 4)
    q.setPen(QPen(QColor('#8793a8'), 3))
    q.drawLine(-21, 60, 21, 60)
    q.drawLine(-21, 71, 21, 71)
    q.setPen(Qt.NoPen)
    q.fillPath(HANDLE, QColor('#3b82f6'))
    q.setBrush(QColor(BACK))
    q.drawEllipse(QPointF(0, 232), 4.5, 4.5)


def letter(q, p, c=WHITE, alpha=1.0):
    q.save()
    q.translate(960 - 24 * K, CY - 24 * K)
    q.scale(K, K)
    q.strokePath(p, pen(c, 6.4, alpha))
    q.restore()


def still(q):
    """what does not move: the floor, the tower and its arm, the M that waits for its leg"""
    q.strokePath(path('M570 %d H1660' % FLOOR), pen('#232c3b', 6))
    letter(q, LEG_PATH, alpha=.07)
    letter(q, V_PATH)
    yy = CY + 16.2 * K
    ring = pen(BLUE, 3.5)
    ring.setDashPattern([9 / 3.5, 8.4 / 3.5])
    c = QColor(BLUE)
    c.setAlphaF(.07)
    q.setPen(ring)
    q.setBrush(c)
    q.drawEllipse(QPointF(960, yy), 47, 47)
    q.setBrush(Qt.NoBrush)
    q.setPen(QPen(QColor(OCHRE), 5))
    q.drawLine(TX + 22, 40, 1080, JIB - 20)
    q.drawLine(TX + 22, 40, 1760, JIB - 20)
    d, n = '', 18
    for i in range(n):
        a, b = JIB + (FLOOR - JIB) * i / n, JIB + (FLOOR - JIB) * (i + 1) / n
        l, r = (TX, TX + 46) if i % 2 else (TX + 46, TX)
        d += 'M%f %fL%f %fM%f %fH%f' % (l, a, r, b, TX, b, TX + 46)
    q.strokePath(path(d), pen(OCHRE, 5))
    q.strokePath(path('M%d %dV%dM%d %dV%d' % (TX, JIB, FLOOR, TX + 46, JIB, FLOOR)), pen(YELLOW, 9))
    d, n, a1, a2, y1, y2 = '', 20, 1040, 1770, JIB - 22, JIB + 12
    for i in range(n):
        a, b = a1 + (a2 - a1) * i / n, a1 + (a2 - a1) * (i + 1) / n
        d += 'M%f %fL%f %fL%f %f' % (a, y2, (a + b) / 2, y1, b, y2)
    q.strokePath(path(d), pen(OCHRE, 5))
    q.strokePath(path('M%d %dH%dM%d %dH%d' % (a1, y1, a2, a1, y2, a2)), pen(YELLOW, 8))
    q.fillPath(path('M%d %dL%d 36L%d %dZ' % (TX, JIB - 20, TX + 23, TX + 46, JIB - 20)), QColor(YELLOW))
    q.setPen(Qt.NoPen)
    q.setBrush(QColor('#5b677b'))
    q.drawRoundedRect(QRectF(1690, JIB + 6, 74, 70), 6, 6)
    q.setPen(QPen(QColor('#465064'), 4))
    for y in (30, 52):
        q.drawLine(1692, JIB + y, 1762, JIB + y)
    q.setPen(Qt.NoPen)
    q.setBrush(QColor(YELLOW))
    q.drawRoundedRect(QRectF(TX - 66, JIB + 20, 72, 76), 10, 10)
    q.fillPath(path('M%d %dH%dV%dH%dZ' % (TX - 56, JIB + 32, TX - 18, JIB + 66, TX - 64)), QColor('#a9d4ff'))
    q.fillPath(path('M%d %dH%dL%d %dH%dZ' % (TX - 60, FLOOR, TX + 106, TX + 88, FLOOR - 26, TX - 42)), QColor(YELLOW))


def moving(q, now):
    t = now % 6
    down = seg(t, .1, 2.1) - seg(t, 3.7, 5.6)
    near = seg(t, 1.9, 2.7) - seg(t, 3.5, 4.2)
    dy, dx = -150 + 138 * down, 112 - 24 * near
    sway = 1.6 * math.sin(2 * math.pi * t / 3) * (1 - .55 * near) + .5 * math.sin(2 * math.pi * t / 1.5)
    hx, top, yy = 960 + 15.6 * K + dx, CY - 17.2 * K + dy, CY + 16.2 * K
    # the paint: always the same way over the dot, and never quite all of it
    p = .7 * clamp((t - .7) / 3.3) ** .95
    fade, on = 1 - seg(t, 4.7, 5.7), seg(t, .2, .7) - seg(t, 4, 4.7)
    q.save()
    round_ = QPainterPath()
    round_.addEllipse(QPointF(960, yy), 47, 47)
    q.setClipPath(round_)
    q.translate(960, yy)
    if p > 0 and fade > 0:
        done = QPainterPath(ZIG.pointAtPercent(0))
        for i in range(1, 61):
            done.lineTo(ZIG.pointAtPercent(p * i / 60))
        q.strokePath(done, pen(BLUE, 17, fade))
    q.restore()
    # the hook with the leg of the M
    q.setPen(Qt.NoPen)
    q.setBrush(QColor('#dfe6f2'))
    q.drawRoundedRect(QRectF(hx - 34, JIB + 8, 68, 20), 6, 6)
    q.setBrush(QColor('#5b677b'))
    q.drawEllipse(QPointF(hx - 20, JIB + 10), 8, 8)
    q.drawEllipse(QPointF(hx + 20, JIB + 10), 8, 8)
    q.save()
    q.translate(hx, JIB + 20)
    q.rotate(sway)
    q.translate(-hx, -JIB - 20)
    q.setPen(QPen(QColor('#c9d2e0'), 3.5))
    for v in (-7, 7):
        q.drawLine(QPointF(hx + v, JIB + 26), QPointF(hx + v, top - 64))
    q.setPen(Qt.NoPen)
    q.setBrush(QColor(YELLOW))
    q.drawRoundedRect(QRectF(hx - 17, top - 78, 34, 26), 7, 7)
    q.setPen(QPen(QColor('#dfe6f2'), 7))
    q.drawLine(QPointF(hx, top - 54), QPointF(hx, top - 42))
    q.save()
    q.translate(dx, dy)
    letter(q, LEG_PATH)
    q.restore()
    q.setBrush(Qt.NoBrush)
    n = (hx, top - 46, hx - 54, top - 20, hx - 48, top + 22, hx - 40, top + 34, hx + 46, hx + 52, top + 18, hx + 54, top - 20, hx, top - 46)
    q.strokePath(path('M%f %fC%f %f %f %f %f %fH%fC%f %f %f %f %f %fZ' % n), pen(OCHRE, 8))
    q.restore()
    at = ZIG.pointAtPercent(p)
    q.save()
    q.translate(960 + at.x() + 86 * (1 - on), yy + at.y() + 18 * (1 - on))
    q.rotate(-24 + 7 * math.sin(2 * math.pi * clamp((t - .7) / 3.3) * 4) * on)
    brush(q)
    q.restore()


def dots(q, t, x, y, k):
    q.setPen(Qt.NoPen)
    for i, c in enumerate(('#35cff5', '#3b82f6', '#2650d0')):
        a, v = math.pi / 2 - i * math.pi * 2 / 3, math.cos(2 * math.pi * (t / 2 - i / 6))
        r = .8 * (3 + 16 * abs(v)) * k
        q.setBrush(QColor(c))
        q.drawEllipse(QPointF(x + k * 44.8 * v * math.cos(a), y + k * 44.8 * v * math.sin(a)), r, r)


def words(q, x, y, size, weight, colour, t, left=False, family='Inter'):
    """y is the line the letters stand on"""
    f = QFont(family)
    f.setPixelSize(size)
    f.setWeight(weight)
    q.setFont(f)
    q.setPen(QColor(colour))
    q.drawText(QPointF(x if left else x - QFontMetricsF(f).horizontalAdvance(t) / 2, y), t)


class WorkScreen(QWidget):
    LEAVE, DARK = 3.4, 4.6   # seconds: until the desktop is gone, until the crane comes

    def __init__(self, leaving):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.X11BypassWindowManagerHint)
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.setWindowTitle('Meridian OS')
        self.leaving, self.status, self.lines, self.code, self.hover = leaving, '', [], False, False
        self.now, self.end, self.then = 0.0, None, None
        self.low, self.high, self.slow, self.since, self.shown = 0.0, 0.0, 0.0, 0.0, 0.0
        self.cache, self.dirty = None, True
        self.others = []
        screens = QGuiApplication.screens()
        main = QGuiApplication.primaryScreen()
        self.setGeometry(main.geometry())
        for s in screens:
            if s is not main and s.geometry() != main.geometry():
                w = QWidget(None, self.windowFlags())
                w.setStyleSheet('background: black')
                w.setGeometry(s.geometry())
                self.others.append(w)
        self.setMouseTracking(True)
        self.clock = QTimer(self, interval=33)
        self.clock.timeout.connect(self.tick)

    # ---- what the work tells
    def say(self, status):
        self.status, self.dirty = status, True

    def at(self, percent):
        self.low = self.high = max(self.value(), min(100.0, percent))   # never backwards
        self.slow = 0

    def toward(self, percent, seconds):
        """something of unknown length goes on: come nearer to this percent, ever more slowly"""
        self.low = self.value()
        self.high, self.slow, self.since = max(self.low, percent), seconds, self.now

    def line(self, text):
        self.lines = (self.lines + [text if len(text) <= 62 else text[:61] + '…'])[-LINES:]
        if self.code:
            self.dirty = True

    def finish(self, then, status='Done', wait=1.2):
        """100 %, then black, then this function"""
        self.at(100)
        self.say(status)
        self.end, self.then = max(self.now, self.DARK + 1) + wait, then

    def begin(self):
        self.start = None   # from the first picture on: a slow computer needs a moment for it
        for w in self.others:
            w.show()
        self.show()
        self.raise_()
        self.grabKeyboard()
        self.clock.start()

    def stop(self):
        """show the desktop again"""
        self.clock.stop()
        self.releaseKeyboard()
        for w in self.others:
            w.close()
        self.close()

    # ---- drawing
    def value(self):
        return self.low + (self.high - self.low) * (1 - math.exp(-(self.now - self.since) / self.slow)) if self.slow else self.high

    def fitted(self):
        """from the 1920 x 1080 measures to this screen"""
        k = min(self.width() / 1920, self.height() / 1080)
        return QTransform().translate((self.width() - 1920 * k) / 2, (self.height() - 1080 * k) / 2).scale(k, k)

    def button(self):
        return QRectF(56, 974, 150, 42)

    def tick(self):
        if self.start is None:
            return
        before, self.now = self.now, time.monotonic() - self.start
        self.shown += (self.value() - self.shown) * .12
        if self.value() == 100 and self.shown > 99.4:
            self.shown = 100
        if int(self.now) != int(before):
            self.raise_()   # over anything that has come up since
        if before < self.DARK + .8 or self.dirty or (self.end and self.now > self.end):
            self.dirty = False
            self.update()
        else:   # only where something moves; what fades in has been drawn whole once more after that
            to = self.fitted()
            for r in (QRectF(890, 80, 660, 830), QRectF(560, 840, 800, 225)):
                self.update(to.mapRect(r).toAlignedRect())
        if self.end and self.now > self.end + .7 and self.then:
            then, self.then = self.then, None
            then()

    def paintEvent(self, ev):
        if self.start is None:
            self.start = time.monotonic()
        q = QPainter(self)
        q.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform)
        t = self.now
        if self.LEAVE <= t < self.DARK or (self.end and t > self.end + .6):
            q.fillRect(self.rect(), Qt.black)
            return
        q.fillRect(ev.rect(), QColor(BACK))
        if t < self.LEAVE:
            q.setTransform(self.fitted())
            q.save()
            q.translate(960 - 24 * 8, 440 - 24 * 8)
            q.scale(8, 8)
            q.strokePath(V_PATH, pen(WHITE, 6.4))
            q.strokePath(LEG_PATH, pen(WHITE, 6.4))
            q.setPen(Qt.NoPen)
            q.setBrush(QColor(BLUE))
            q.drawEllipse(QPointF(24, 40.2), 4, 4)
            q.restore()
            dots(q, t, 960, 800, 1)
            words(q, 960, 930, 28, QFont.Medium, SOFT, self.leaving)
            dark = 1 - seg(t, 0, .5) + seg(t, 2.9, 3.4)
        else:
            u = t - self.DARK
            if not self.cache or self.cache.size() != self.size():
                self.cache = QPixmap(self.size())
                self.cache.fill(QColor(BACK))
                c = QPainter(self.cache)
                c.setRenderHint(QPainter.Antialiasing)
                c.setTransform(self.fitted())
                c.translate(172.8, 0)
                c.scale(.82, .82)
                still(c)
                c.end()
            q.drawPixmap(ev.rect(), self.cache, ev.rect())
            q.setTransform(self.fitted())
            q.save()
            q.translate(172.8, 0)
            q.scale(.82, .82)
            moving(q, u)
            q.restore()
            dots(q, u, 960, 892, .8)
            words(q, 960, 990, 46, QFont.Bold, WHITE, '%d%%' % int(self.shown))
            words(q, 960, 1032, 25, QFont.Medium, SOFT, self.status)
            if self.code:
                for i, s in enumerate(self.lines):
                    words(q, 72, 104 + i * 24.5, 15, QFont.Normal, '#d5ddea', s, True, 'JetBrains Mono')
            words(q, 72, 1002, 21, QFont.DemiBold, BLUE if self.hover else WHITE, 'Hide code' if self.code else 'Show code', True)
            dark = 1 - seg(u, 0, .6) + (seg(t, self.end, self.end + .6) if self.end else 0)
        if dark > 0:
            c = QColor(0, 0, 0)
            c.setAlphaF(clamp(dark))
            q.resetTransform()
            q.fillRect(self.rect(), c)

    # ---- "Show code"
    def over(self, e):
        back, ok = self.fitted().inverted()
        return ok and self.now > self.DARK and self.button().contains(back.map(QPointF(e.pos())))

    def turn(self):
        self.code, self.dirty = not self.code, True

    def mouseMoveEvent(self, e):
        v = self.over(e)
        if v != self.hover:
            self.hover, self.dirty = v, True
            self.setCursor(Qt.PointingHandCursor if v else Qt.ArrowCursor)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self.over(e):
            self.turn()

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space) and self.now > self.DARK:
            self.turn()

    def closeEvent(self, e):
        if self.clock.isActive() and not self.end:   # Alt+F4 does not end it
            e.ignore()
