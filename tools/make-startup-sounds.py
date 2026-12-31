#!/usr/bin/python3
"""Makes the startup sounds of the themes. Every one is composed and synthesised here, in the manner of its time; none is a copy.
The sound of the Default theme follows the score its designer drew: notes, times, swells and the three settings."""
import os, subprocess, sys, tempfile, wave
import numpy as np

R = 48000
HERE = os.path.dirname(os.path.abspath(__file__)) + '/../files/usr/share/meridian/sounds/'
N = {n: i for i, n in enumerate(('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'))}
hz = lambda n: 440 * 2 ** ((N[n[:-1]] + 12 * (int(n[-1]) - 4) - 9) / 12)


class Sound:
    def __init__(self, length, seed):
        self.t = np.arange(int(R * length)) / R
        self.out = np.zeros((len(self.t), 2))
        self.rng = np.random.default_rng(seed)

    def ramp(self, a, b):
        k = np.clip((self.t - a) / (b - a), 0, 1)
        return k * k * (3 - 2 * k)

    def put(self, s, pan=.5):
        self.out[:, 0] += s * np.cos(pan * np.pi / 2)
        self.out[:, 1] += s * np.sin(pan * np.pi / 2)

    def pad(self, note, start, rise, end, fall, loud, bright=.45, voices=5, wide=.002):
        env = self.ramp(start, start + rise) * (1 - self.ramp(end, end + fall)) * loud
        for v in range(voices):
            f, ph = hz(note) * (1 + self.rng.normal(0, wide)), self.rng.uniform(0, 6.28)
            s = sum(np.sin(2 * np.pi * f * k * self.t + ph * k + .2 * np.sin(2 * np.pi * (.2 + .06 * v) * self.t)) * bright ** (k - 1) / k for k in range(1, 9))
            self.put(s * env / voices * 2, .15 + .7 * v / max(1, voices - 1))

    def bell(self, note, at, loud, decay=2.2, pan=.5, over=((2.76, .35, 5), (5.4, .12, 9)), rise=.006):
        x = np.clip(self.t - at, 0, None)
        f = hz(note)
        s = np.sin(2 * np.pi * f * x) * np.exp(-x * decay)
        for k, a, d in over:
            s += a * np.sin(2 * np.pi * f * k * x) * np.exp(-x * (decay + d))
        self.put(s * self.ramp(at, at + rise) * loud, pan)

    def brass(self, note, at, length, loud, pan=.5, rough=1.0):
        x = np.clip(self.t - at, 0, None)
        f = hz(note) * (1 + .004 * np.sin(2 * np.pi * 5.3 * x) * np.clip((x - .25) / .4, 0, 1))
        ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, x.shape)) / R
        env = self.ramp(at, at + .035) * (1 - self.ramp(at + length, at + length + .30))
        open_ = np.clip(x / .09, 0, 1) * (.55 + .45 * np.exp(-x * 1.6))   # the tone opens after the attack
        s = sum(np.sin(ph * k) / k * np.clip(open_ * 1.9 * rough - k * .085, 0, 1) for k in range(1, 20))
        self.put(s * env * loud, pan)

    def drum(self, at, f, loud, decay=9, pan=.5, skin=.5):
        x = np.clip(self.t - at, 0, None)
        on = (self.t >= at) * 1.0
        s = np.sin(2 * np.pi * (f * x + f * .5 * (1 - np.exp(-x * 26)) / 26)) * np.exp(-x * decay)
        s += .45 * np.sin(2 * np.pi * f * 1.62 * x) * np.exp(-x * decay * 2.1)
        s += skin * self.noise(1900, 1300) * np.exp(-x * 70)
        self.put(s * on * loud, pan)

    def noise(self, mid, wide):
        n = np.fft.rfft(self.rng.normal(0, 1, len(self.t)))
        s = np.fft.irfft(n * np.exp(-((np.fft.rfftfreq(len(self.t), 1 / R) - mid) / wide) ** 2), len(self.t))
        return s / np.abs(s).max()

    def room(self, seconds, wet, dark=4200):
        n = int(R * seconds)
        ir = self.rng.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / R * 6 / seconds)[:, None]
        ir = np.fft.irfft(np.fft.rfft(ir, axis=0) * np.exp(-np.fft.rfftfreq(n, 1 / R) / dark)[:, None], n, axis=0)
        size = len(self.t) + n
        w = np.fft.irfft(np.fft.rfft(self.out, size, axis=0) * np.fft.rfft(ir, size, axis=0), size, axis=0)[:len(self.t)]
        self.out = self.out / np.abs(self.out).max() + wet * w / np.abs(w).max()

    def bar(self, n, a, loud, pan, warmth=.45, ring=4.2):
        """a marimba"""
        x, f = np.clip(self.t - a, 0, None), hz(n)
        b = np.sin(2 * np.pi * f * x) * np.exp(-x * ring) + warmth * .5 * np.sin(np.pi * f * x) * np.exp(-x * (ring + .8))
        b += (1 - warmth) * (.42 * np.sin(2 * np.pi * f * 3.93 * x) * np.exp(-x * 17) + .14 * np.sin(2 * np.pi * f * 9.6 * x) * np.exp(-x * 42))
        self.put(b * (self.t >= a) * self.ramp(a, a + .004) * loud, pan)

    def choir(self, notes, env, air):
        for n, l in notes:
            for v in range(6):
                f, ph, w = hz(n) * (1 + self.rng.normal(0, .0019)), self.rng.uniform(0, 6.28), .25 + .09 * v
                tone = sum(np.sin(2 * np.pi * f * k * self.t + ph * k + .25 * np.sin(2 * np.pi * w * self.t + v)) * (.20 + .30 * air) ** (k - 1) / k ** .5 for k in range(1, 8))
                self.put(tone * env * l / 3, .12 + .76 * v / 5)

    def press(self, name, hard=2.4):
        """less deep bass, more of what small speakers can play; then pressed together, so that it is strong all the way. A wav file, because it is played before the system is there"""
        q = np.fft.rfftfreq(len(self.t), 1 / R)
        tilt = 10 ** ((-9 / (1 + (q / 110) ** 2) + 9 / (1 + (900 / np.maximum(q, 1)) ** 2)) / 20) * np.clip(q / 32, 0, 1) ** 2
        self.out = np.fft.irfft(np.fft.rfft(self.out, axis=0) * tilt[:, None], len(self.t), axis=0)
        self.out = np.tanh(self.out / np.abs(self.out).max() * hard)
        self.save(name, .56, .8)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', HERE + name + '.ogg', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags', '+bitexact', HERE + name + '.wav'], check=True)
        os.unlink(HERE + name + '.ogg')

    def save(self, name, loud=.5, fade=.6, crush=None):
        T = len(self.t) / R
        o = self.out * (1 - self.ramp(T - fade, T - .03))[:, None]
        o -= o.mean(0)
        o = np.tanh(o / np.abs(o).max() * 1.15)
        o *= loud / np.abs(o).max()
        if crush:   # the sound cards of the time: few steps, few samples
            step, bits = crush
            o = np.repeat(o[::step].mean(1, keepdims=True), step, axis=0)[:len(o)].repeat(2, axis=1)
            o = np.round(o * 2 ** (bits - 1)) / 2 ** (bits - 1)
        with tempfile.NamedTemporaryFile(suffix='.wav') as f:
            with wave.open(f.name, 'wb') as w:
                w.setnchannels(2), w.setsampwidth(2), w.setframerate(R)
                w.writeframes((o * 32767).astype('<i2').tobytes())
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f.name, '-c:a', 'libvorbis', '-q:a', '5', '-map_metadata', '-1', HERE + name + '.ogg'], check=True)


def default(warmth=.45, air=.68, space=0.0):
    s = Sound(2.68, 15)
    curve = lambda pts: np.interp(s.t, *zip(*pts))
    soft = lambda e: np.convolve(e, np.hanning(2401) / np.hanning(2401).sum(), 'same')   # no corners
    for n, a, b, p in (('A3', .04, .72, .40), ('E4', .16, .84, .52), ('F#4', .28, .95, .62)):   # marimba
        x = np.clip(s.t - a, 0, None)
        f = hz(n)
        bar = np.sin(2 * np.pi * f * x) * np.exp(-x * 4.2) + warmth * .5 * np.sin(np.pi * f * x) * np.exp(-x * 5)   # the tube under the bar gives the warmth
        bar += (1 - warmth) * (.42 * np.sin(2 * np.pi * f * 3.93 * x) * np.exp(-x * 17) + .14 * np.sin(2 * np.pi * f * 9.6 * x) * np.exp(-x * 42))
        s.put(bar * s.ramp(a, a + .004) * (1 - s.ramp(b - .12, b + .04)) * .62, p)
    body = soft(curve(((0, 0), (.22, 0), (.30, .30), (.40, .62), (.50, .84), (.60, .95), (.74, 1), (1.0, .97), (1.55, .86), (1.76, .77), (2.0, .57), (2.3, .29), (2.58, 0), (2.7, 0))))
    rise = np.clip(body, 0, 1)
    for n, l in (('D3', .30), ('A3', .22), ('E4', .13), ('F#4', .19), ('C#5', .14)):   # the pad, D3 up to C#5
        for v in range(6):
            f, ph, w = hz(n) * (1 + s.rng.normal(0, .0019)), s.rng.uniform(0, 6.28), .25 + .09 * v
            tone = sum(np.sin(2 * np.pi * f * k * s.t + ph * k + .25 * np.sin(2 * np.pi * w * s.t + v)) * (.26 + .22 * air * rise) ** (k - 1) / k ** .5 for k in range(1, 8))
            s.put(tone * body * l / 3, .12 + .76 * v / 5)
    breath = s.noise(2400, 1500)
    s.put(breath * body ** 1.5 * air * .07)
    high = soft(curve(((0, 0), (.34, 0), (.50, .42), (.70, .85), (.92, 1), (1.5, .70), (2.0, .42), (2.55, 0), (2.7, 0))))
    x = 2 * np.pi * hz('A5') * s.t
    s.put(np.sin(x + .5 * np.sin(2 * np.pi * 4.4 * s.t)) * high * air * .12, .62)
    s.put(np.sin(x * 1.0021 + 1) * high * air * .10, .36)
    low = soft(curve(((0, 0), (.26, 0), (.40, .55), (.52, .90), (.65, 1), (1.5, .94), (2.0, .62), (2.56, 0), (2.7, 0))))
    s.put(np.sin(2 * np.pi * hz('D2') * s.t) * low * .42 + np.sin(2 * np.pi * hz('D3') * s.t) * low * .06)
    if space:
        s.room(2.0, space)
    s.save('default', .52, .12)


def mac():   # one warm chord, struck once, that rings out
    s = Sound(4.2, 3)
    for i, (n, l) in enumerate((('A#1', .9), ('F2', .7), ('A#2', .8), ('D3', .55), ('F3', .5), ('C4', .42), ('D4', .30), ('A#4', .16))):
        x = np.clip(s.t - .05, 0, None)
        f = hz(n)
        for d in (-.0012, .0014):
            tone = sum(np.sin(2 * np.pi * f * (1 + d) * k * x + i) / k ** 1.25 * np.exp(-x * (.75 + .34 * k)) for k in range(1, 12))
            s.put(tone * s.ramp(.05, .062) * l, .5 + d * 180)
    s.room(1.8, .30, 3000)
    s.save('mac', .55, 1.4)


def eleven():   # soft and round: three quiet notes on a breath of air
    s = Sound(3.4, 11)
    for n, a, p in (('G3', .05, .4), ('D4', .16, .6), ('A4', .42, .45), ('B4', .74, .6)):
        s.bell(n, a, .5, 2.0, p, ((2.0, .16, 2), (3.0, .06, 5)), .02)
    for n in ('G2', 'D3', 'B3', 'F#4'):
        s.pad(n, .05, .7, 1.2, 1.7, .16, .25)
    s.room(2.6, .55, 3600)
    s.save('11', .42, 1.2)


def ten():   # two steps up and one leap, clear and short
    s = Sound(3.0, 10)
    for n, a, p in (('E4', .05, .35), ('A4', .22, .5), ('C#5', .39, .65), ('G#5', .70, .5)):
        s.bell(n, a, .5, 2.6, p, ((2.0, .28, 3), (4.0, .10, 7)), .008)
    for n in ('A2', 'E3', 'C#4'):
        s.pad(n, .1, .5, 1.0, 1.4, .14, .3)
    s.room(2.0, .42, 4600)
    s.save('10', .45, 1.0)


def ubuntu():   # hand drums, wood and a warm chord
    s = Sound(3.6, 24)
    for a, f, l, p in ((.05, 92, 1.0, .45), (.29, 138, .55, .6), (.41, 138, .5, .62), (.65, 92, .85, .45), (.83, 184, .5, .3), (.95, 184, .45, .7), (1.13, 78, 1.1, .5)):
        s.drum(a, f, l, 7.5, p, .35)
    for n, a, p in (('F4', .65, .35), ('A4', .83, .5), ('C5', 1.13, .65)):
        s.bell(n, a, .30, 5.5, p, ((3.93, .30, 9),), .003)   # a marimba bar
    for n in ('F2', 'C3', 'A3', 'E4'):
        s.pad(n, .9, .5, 1.7, 1.6, .17, .35)
    s.room(1.6, .32, 3400)
    s.save('ubuntu', .5, 1.2)


def seven():   # glass: a pad that opens and five bells that fall and rise again
    s = Sound(4.8, 7)
    for n, a in (('E2', .05), ('B2', .1), ('G#3', .2), ('D#4', .35), ('F#4', .5)):
        s.pad(n, a, .9, 2.0, 2.3, .22, .42)
    for n, a, p in (('B5', .45, .3), ('G#5', .72, .7), ('F#5', .99, .4), ('B4', 1.26, .6), ('E6', 1.80, .5)):
        s.bell(n, a, .26, 1.7, p)
    s.put(s.noise(5200, 1600) * s.ramp(.1, 1.0) * (1 - s.ramp(1.1, 2.6)) * .05)
    s.room(3.0, .6, 5200)
    s.save('7', .48, 1.6)


def ninety_eight():   # wide and dreamy: one long swell in C that opens slowly, sparkles at the top and drifts away
    s = Sound(7.88, 98)
    for n, a, rise, end, fall, l in (('C2', .10, 2.4, 3.4, 3.4, .30), ('G2', .20, 2.6, 3.4, 3.2, .24), ('C3', .30, 2.6, 3.6, 3.4, .26), ('E4', .70, 2.2, 2.3, 1.2, .16), ('D4', 2.6, 1.0, 3.7, 3.2, .14),
                                     ('G4', 1.0, 2.0, 3.6, 3.4, .16), ('B4', 1.5, 1.6, 2.9, 1.4, .10), ('C5', 2.8, .9, 3.9, 3.6, .11)):
        s.pad(n, a, rise, end, fall, l, .66, 7, .0034)
    s.put(s.noise(2900, 1500) * s.ramp(.6, 3.0) * (1 - s.ramp(3.1, 5.6)) * .18)
    # the end: glass that shimmers from side to side while it drifts away
    for i, n in enumerate(('G5', 'C6', 'D6', 'G6')):
        x = np.clip(s.t - 2.7 - .16 * i, 0, None)
        env = s.ramp(2.7 + .16 * i, 3.5 + .16 * i) * np.exp(-x * (.62 + .10 * i)) * (1 - s.ramp(5.6, 7.8))
        for v in range(3):
            sway = .5 + .5 * np.sin(2 * np.pi * (.9 + .23 * v + .17 * i) * s.t + 2.1 * v + i)
            f = hz(n) * (1 + .0018 * (v - 1))
            tone = np.sin(2 * np.pi * f * s.t + .8 * np.exp(-x * 1.2) * np.sin(2 * np.pi * f * 2.0 * s.t)) * env * (.35 + .65 * sway) * (.11 - .017 * i)
            s.put(tone, .1 + .4 * v)
    for i, (n, a) in enumerate((('E6', 3.05), ('G6', 3.30), ('C7', 3.62), ('D7', 4.05), ('G6', 4.60), ('E7', 5.10))):
        s.bell(n, a, .10 - .010 * i, 1.6, .5 + .36 * (-1) ** i, rise=.03)
    s.room(3.8, .55, 7000)
    s.save('98', .5, 2.2, (2, 15))


def three_one():   # ta-daa: C major from a bright little brass band, through an early sound card
    s = Sound(1.75, 31)
    chord = (('C3', .5, .32), ('G3', .4, .18), ('C4', .55, .36), ('E4', .6, .20), ('G4', .45, .15), ('C5', .5, .30))   # both times, with C on top and below
    for n, p, l in chord:
        for d in (-.004, .004):
            s.brass(n, .03 + abs(d), .06, l * .55, p + d * 30, 1.9)
            s.brass(n, .20 + abs(d), .42, l * .60, p + d * 30, 1.9)
    for a, l in ((.03, .10), (.20, .30)):   # cymbal
        s.put(s.noise(6500, 2600) * (s.t > a) * np.exp(-np.clip(s.t - a, 0, None) * 3.4) * l)
    s.out *= np.where(s.t > .24, np.exp(-np.clip(s.t - .24, 0, None) * 1.3), 1)[:, None]
    s.room(1.1, .26, 5200)
    s.save('31', .5, .45, (2, 9))


def factory():
    """The boot screen Factory: the marimba, the pad and the chord of the desktop's own sound (D, A, E, F sharp, C sharp). The notes come quicker and quicker
    until the flash (2.24 s); the logo lands on the whole chord (2.64 s). """
    flash, land = 2.24, 2.64
    s = Sound(6.8, 21)

    up = np.clip(s.t / flash, 0, 1)
    before = s.ramp(0, .5) * (1 - s.ramp(flash - .02, flash + .30))
    s.choir((('D2', .30), ('D3', .30), ('A3', .20)), before * (.35 + .65 * up ** 1.6), up ** 2)
    s.choir((('E4', .15), ('F#4', .15), ('C#5', .10)), s.ramp(.9, flash) * before, up ** 2)
    # the machine: a growl that climbs two octaves and opens up, and a pulse that gets quicker
    f = hz('D2') * 2 ** (2 * up ** 2.2)
    ph = 2 * np.pi * np.cumsum(f) / R
    gate = .5 + .5 * np.sin(2 * np.pi * np.cumsum(6 + 16 * up ** 2) / R)
    for d, pan in ((.994, .2), (1.0, .5), (1.007, .8)):
        growl = sum(np.sin(ph * d * k + d * 40) * (.45 + .42 * up ** 1.5) ** (k - 1) / k ** .4 for k in range(1, 14))
        s.put(np.tanh(growl * 1.2) * up ** 1.3 * (.35 + .65 * gate) * (1 - s.ramp(flash, flash + .10)) * .62, pan)
    for i in range(9):   # electric cracks, more and more of them
        a = .5 + (flash - .55) * (1 - (1 - i / 9) ** 1.6)
        x = np.clip(s.t - a, 0, None)
        s.put((s.t >= a) * s.noise(3800, 3000) * np.exp(-x * 38) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 73 * x))) * (.7 + .7 * i / 9), .5 + .4 * (-1) ** i)
    x = np.clip(s.t - flash, 0, None)   # the flash: a bang, and a drop into the landing
    s.put((s.t >= flash) * s.noise(3000, 2800) * np.exp(-x * 9) * .75)
    s.put((s.t >= flash) * np.sin(2 * np.pi * (45 * x + 14 * (1 - np.exp(-x * 9)))) * np.exp(-x * 5) * 1.0)
    at, gap = .08, .42   # the ball beats, hard
    while at < flash - .08:
        x = np.clip(s.t - at, 0, None)
        s.put((s.t >= at) * np.sin(2 * np.pi * (55 * x + 1.4 * (1 - np.exp(-x * 26)))) * np.exp(-x * 8) * s.ramp(at, at + .004) * (.75 + .45 * at / flash))
        at, gap = at + gap, max(gap * .82, .09)
    run = ('A3', 'E4', 'F#4', 'A4', 'C#5', 'E5', 'F#5', 'A5', 'C#6', 'E6', 'F#6')
    for i, n in enumerate(run):   # quicker and quicker, up into the light
        q = i / len(run)
        s.bar(n, .12 + (flash - .12) * (1 - (1 - q) ** 1.7), .40 + .10 * q, .5 + .32 * (-1) ** i * (.3 + .7 * q), .45 - .15 * q)
    rush = np.clip((s.t - .8) / (flash - .8), 0, 1) ** 2.6 * (1 - s.ramp(flash, land))
    s.put(s.noise(2400, 1500) * rush * .34)
    s.put(s.noise(5200, 2600) * rush ** 1.5 * .26)
    x = np.clip(s.t - land, 0, None)   # the logo: the whole chord
    s.put((s.t >= land) * np.sin(2 * np.pi * (hz('D2') * x + 3 * (1 - np.exp(-x * 20)))) * np.exp(-x * 1.7) * s.ramp(land, land + .004) * 1.7)
    s.put((s.t >= land) * s.noise(1800, 1700) * np.exp(-x * 11) * .9)
    s.put((s.t >= land) * s.noise(6500, 3000) * np.exp(-x * 2.6) * .20)   # the crash that rings on
    for n, l in (('D3', .30), ('A3', .26), ('D4', .22), ('F#4', .20), ('A4', .16)):   # a bright, wide stab of the same chord
        for d, pan in ((.996, .1), (1.004, .9)):
            stab = sum(np.sin(2 * np.pi * hz(n) * d * k * x + k) * np.exp(-x * (.9 + .55 * k)) / k ** .7 for k in range(1, 12))
            s.put((s.t >= land) * stab * s.ramp(land, land + .006) * l, pan)
    for i, (n, l) in enumerate((('D3', .60), ('A3', .52), ('E4', .46), ('F#4', .46), ('C#5', .34), ('A5', .20))):
        s.bar(n, land + .012 * i, l, .2 + .12 * i, .45, 2.4)
    stay = s.ramp(land - .04, land + .35) * (1 - s.ramp(land + 1.2, 6.5)) ** 1.3
    s.choir((('D3', .30), ('A3', .22), ('E4', .14), ('F#4', .19), ('C#5', .14)), stay, .68 * np.exp(-x * .5))
    s.put(np.sin(2 * np.pi * hz('D2') * s.t) * stay * .30)
    y = 2 * np.pi * hz('A5') * s.t
    s.put(np.sin(y + .5 * np.sin(2 * np.pi * 4.4 * s.t)) * stay * .075, .62)
    s.put(np.sin(y * 1.0021 + 1) * stay * .065, .36)
    for i, n in enumerate(('E6', 'F#6', 'A6', 'C#6', 'E6')):
        s.bell(n, land + .30 + .27 * i, .045, 2.4, .5 + .36 * (-1) ** i, rise=.012)
    s.room(2.4, .30, 5200)
    s.press('factory')


def anniversary():
    """The boot screen Anniversary, in G. Each of the three logos has a voice of its own: the M an electric piano, the wave a harp that runs up and down, the
    circle two glasses, one for each half. Together they play a tune, quicker and quicker, with a bass and brushes. After the flash: a little fanfare."""
    code = open(os.path.dirname(os.path.abspath(__file__)) + '/../files/usr/lib/meridian/bootdraw.py').read()
    times = {}
    exec(code[code.index('def anniversary_times'):code.index('def anniversary(add')], times)   # the times of the pictures
    turns, _, flash, _, _ = times['anniversary_times']()
    s = Sound(14.6, 33)
    since = lambda a: np.clip(s.t - a, 0, None)

    def piano(n, a, loud, pan=.5, ring=1.5):   # electric: a soft hammer on a rod
        x, f = since(a), hz(n)
        ping = np.sin(2 * np.pi * f * 14 * x) * np.exp(-x * 16) * .5
        body = np.sin(2 * np.pi * f * x + 1.1 * np.exp(-x * 2.4) * np.sin(2 * np.pi * f * x) + ping)
        s.put(body * (1 + .16 * np.sin(2 * np.pi * 5 * x)) * np.exp(-x * ring) * s.ramp(a, a + .005) * (s.t >= a) * loud, pan)

    def harp(n, a, loud, pan=.5, ring=2.0):
        x, f = since(a), hz(n)
        s.put(sum(np.sin(2 * np.pi * f * k * x) * np.sin(np.pi * k * .23) / k * np.exp(-x * (ring + 1.5 * k)) for k in range(1, 11)) * 1.5 * s.ramp(a, a + .003) * (s.t >= a) * loud, pan)

    def glass(n, a, loud, pan=.5):
        s.bell(n, a, loud, 2.6, pan, ((2.0, .20, 3), (3.01, .24, 4), (6.2, .06, 9)), .004)

    def bass(n, a, long, loud):
        x, f = since(a), hz(n)
        s.put(sum(np.sin(2 * np.pi * f * k * x) / k ** 1.4 * np.exp(-x * (1.2 + .9 * k)) for k in range(1, 7)) * s.ramp(a, a + .006) * (1 - s.ramp(a + long, a + long + .08)) * (s.t >= a) * loud)
    brush, air = s.noise(7500, 2600), s.noise(1300, 900)
    chords = (('G', 'B', 'D'), ('E', 'G', 'B'), ('C', 'E', 'G'), ('D', 'F#', 'A'))
    lands = [.10] + [q[1] for q in turns[1:]]
    for i, (come, there, go, gone) in enumerate(turns):
        at, q = lands[i], i / (len(turns) - 1)
        if at > flash - .04:
            break
        c = chords[i // 3 % 4] if i < 15 else chords[3]   # the last ones wait on D, so that the fanfare can come home
        far = lands[i + 1] - at if i + 1 < len(lands) else .2
        # slides: a light breath with a tone that bends as something passing by does
        for a, b, rising in ((come, there, False), (go, gone, True)):
            if b <= 0:
                continue
            k, on = np.clip((s.t - a) / (b - a), 0, 1), (s.t >= a) & (s.t < b)
            env, pan = (k ** 2 * (1 - s.ramp(b - .04, b)), .5 + .46 * k ** 2) if rising else ((1 - k) ** 1.5 * s.ramp(a - .001, a + .03), .5 - .46 * (1 - k) ** 2)
            bend = 2 * np.pi * np.cumsum(hz(c[0] + '4') * (1.5 - .6 * k if rising else 2 - .9 * k) * on) / R
            w = (air * .34 + np.sin(bend) * .10) * env * on
            s.out[:, 0] += w * np.cos(pan * np.pi / 2)
            s.out[:, 1] += w * np.sin(pan * np.pi / 2)
        up = str(4 + (i >= 6) + (i >= 12))
        if i % 3 == 0:
            for j, n in enumerate(c):
                piano(n + '4', at + (.05 * j if i < 3 else 0), .34, .35 + .15 * j)
            piano(c[(i // 3) % 3] + up.replace('4', '5'), at + (.16 if i < 3 else 0), .30)
        elif i % 3 == 1:   # as many notes as there is time for: up over the crest and down again
            run = [c[j % 3] + str(4 + (c[j % 3] in 'CDEF#' and c[0] in 'GAB') + j // 3) for j in range(6)]
            run = (run + run[-2:0:-1])[:max(2, min(9, int(far / .075)))]
            for j, n in enumerate(run):
                harp(n, at - .10 * min(1, far) + .072 * j, .40 - .015 * j, .2 + .6 * j / max(1, len(run) - 1))
        else:
            glass(c[2] + up.replace('4', '5'), at, .26, .3)
            glass(c[0] + str(int(up.replace('4', '5')) + 1), at + min(.17, far * .5), .24, .7)
        bass(c[0] + ('2' if c[0] in 'EG' else '3'), at, min(.9, far * .8), .62)
        for j in range(4 if far > .9 else 2):   # brushes on the beat and between
            a = at + far * j / (4 if far > .9 else 2)
            if i >= 2 and a < flash - .03:
                s.put((s.t >= a) * brush * np.exp(-since(a) * (30 if j % 2 else 45)) * (.05 + .12 * q) * (1 if j % 2 else .7), .5 + .2 * (-1) ** j)
    # strings hold it together, very softly, and swell towards the flash
    for m, (n, a, b) in enumerate((('G', 0, turns[3][1]), ('E', turns[3][1], turns[6][1]), ('C', turns[6][1], turns[9][1]), ('D', turns[9][1], flash - .12))):
        c = chords[m]
        env = s.ramp(a - .1, a + .5) * (1 - s.ramp(b - .02, b + .12)) * (.5 + .9 * np.clip(s.t / flash, 0, 1) ** 3)
        s.choir(tuple((x + '4', .11) for x in c) + ((c[0] + '3', .10),), env, .5)
    x = since(flash)   # white: a held breath before it, a soft deep drum and a cymbal that opens
    s.put(brush * np.clip((s.t - flash + 1.6) / 1.6, 0, 1) ** 3 * (s.t < flash - .05) * .26)
    s.put((s.t >= flash) * np.sin(2 * np.pi * (49 * x + 2.2 * (1 - np.exp(-x * 18)))) * np.exp(-x * 3.2) * s.ramp(flash, flash + .004) * 1.1)
    s.put((s.t >= flash) * brush * np.exp(-x * 2.6) * .24)
    for j, n in enumerate(('G4', 'B4', 'D5', 'G5', 'B5', 'D6', 'G6')):   # the harp runs up through the white
        harp(n, flash + .045 * j, .34, .15 + .1 * j, 1.4)
    say = flash + .40   # the words: ta-ta-ta-taa, taa
    for n3, a, long, l in ((('D4', 'G4', 'B4'), 0, .10, .16), (('D4', 'G4', 'B4'), .15, .10, .16), (('D4', 'G4', 'B4'), .30, .10, .17), (('E4', 'G4', 'C5'), .45, .30, .20), (('G4', 'B4', 'D5'), .85, 1.25, .22)):
        for j, n in enumerate(n3):
            s.brass(n, say + a, long, l * (1.25 if j == 2 else .8), .25 + .25 * j, .8)
        for d in (say + a,):
            s.drum(d, 98 if a != .45 else 65.4, .30 if long < .2 else .55, 7, .5, .25)
    bass('C3', say + .45, .36, .6)
    bass('G2', say + .85, 1.6, .8)
    for j, n in enumerate(('G4', 'B4', 'D5', 'A5')):
        piano(n, say + .85, .22, .25 + .17 * j, .9)
    for j, n in enumerate(('D6', 'G6', 'B6', 'A6', 'D7', 'G6')):   # sparkles
        glass(n, say + 1.0 + .13 * j, .11, .5 + .38 * (-1) ** j)
    s.room(1.7, .20, 6500)
    s.press('anniversary', 1.35)


if __name__ == '__main__':   # all of them, or those that are named
    for f in (default, mac, eleven, ten, ubuntu, seven, ninety_eight, three_one, factory, anniversary):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
