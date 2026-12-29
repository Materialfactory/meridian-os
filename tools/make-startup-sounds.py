#!/usr/bin/python3
"""Makes the startup sounds of the themes. Every one is composed and synthesised here, in the manner of its time; none is a copy.
The sound of the Default theme follows the score its designer drew: notes, times, swells and the three settings."""
import os, subprocess, tempfile, wave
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


def ninety_eight():   # wide and dreamy, in two waves, with a sparkle at the end
    s = Sound(6.6, 98)
    for n, a in (('F2', .05), ('C3', .15), ('A3', .3), ('G4', .5)):
        s.pad(n, a, .8, 1.9, 1.0, .26, .6, 6, .003)
    for n, a in (('A#2', 1.9), ('F3', 1.95), ('D4', 2.05), ('A4', 2.2), ('C5', 2.4)):
        s.pad(n, a, .8, 3.7, 2.4, .26, .58, 6, .003)
    s.put(s.noise(2600, 1500) * s.ramp(.9, 2.1) * (1 - s.ramp(2.15, 3.4)) * .22)
    for i, n in enumerate(('F5', 'A5', 'C6', 'D6', 'F6', 'A6')):
        s.bell(n, 2.75 + .11 * i, .13, 2.4, .2 + .12 * i)
    x = np.clip(s.t - .05, 0, None)
    s.put(np.sin(2 * np.pi * hz('F1') * x) * s.ramp(.05, .2) * np.exp(-x * 1.1) * .5)
    s.room(3.2, .55, 4200)
    s.save('98', .5, 2.0, (2, 14))


def three_one():   # a short fanfare from a small brass band, through an early sound card
    s = Sound(2.3, 31)
    for n, p in (('G3', .4), ('D4', .5), ('G4', .6)):
        s.brass(n, .04, .07, .30, p)
    for n, p, l in (('C3', .5, .34), ('G3', .4, .28), ('E4', .6, .28), ('A4', .45, .24), ('C5', .55, .26)):
        s.brass(n, .25, .95, l, p)
    s.put(s.noise(6000, 2500) * (s.t > .25) * np.exp(-np.clip(s.t - .25, 0, None) * 3.2) * .16)   # a cymbal
    s.room(.9, .22, 3600)
    s.save('31', .5, .5, (3, 9))


for f in (default, mac, eleven, ten, ubuntu, seven, ninety_eight, three_one):
    f()
