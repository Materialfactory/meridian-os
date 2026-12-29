#!/usr/bin/python3
"""Makes the sound of the Media Center intro: a slow bright chord that swells and dies away. Composed and synthesised here."""
import os, subprocess, tempfile, wave
import numpy as np

R, T = 48000, 6.2
t = np.arange(int(R * T)) / R
rng = np.random.default_rng(9)
out = np.zeros((len(t), 2))
ramp = lambda a, b: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))


def pad(f, start, rise, end, fall, loud, bright):
    env = ramp(start, start + rise) * (1 - ramp(end, end + fall))
    for v in range(5):   # five voices a little apart, spread from left to right
        off, pan, ph = rng.normal(0, .0022), v / 4, rng.uniform(0, 6.28)
        s = sum(np.sin(2 * np.pi * f * (1 + off) * k * t + ph * k + .15 * np.sin(2 * np.pi * (.21 + .07 * v) * t)) * bright ** (k - 1) / k for k in range(1, 9))
        out[:, 0] += s * env * loud * np.sqrt(1 - pan)
        out[:, 1] += s * env * loud * np.sqrt(pan)


for f, a, l in ((73.42, .55, .8), (146.83, .6, .7), (220.0, .7, .6), (329.63, .85, .5), (369.99, 1.0, .45)):      # opens on D with the ninth
    pad(f, a, 1.5, 3.6, 2.3, l, .55)
for f, a, l in ((440.0, 1.75, .42), (587.33, 1.8, .42), (739.99, 1.95, .28), (880.0, 2.2, .2)):                    # and rises
    pad(f, a, .7, 3.7, 2.3, l, .42)
for i, (f, a) in enumerate(((1174.66, 1.80), (1479.98, 1.98), (1760.0, 2.16), (2349.32, 2.40))):                  # bells when the light runs round the button
    e = np.where(t > a, np.exp(-(t - a) * 2.2), 0) * ramp(a, a + .012)
    s = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-np.clip(t - a, 0, None) * 5)) * e * .34
    out[:, 0] += s * (1 - i / 4)
    out[:, 1] += s * (.25 + i / 4)
air = rng.normal(0, 1, (len(t), 2))   # a breath of air under it
air = np.fft.irfft(np.fft.rfft(air, axis=0) * np.exp(-((np.fft.rfftfreq(len(t), 1 / R) - 2600) / 1500) ** 2)[:, None], len(t), axis=0)
out += air * (ramp(.5, 1.9) * (1 - ramp(2.0, 4.6)))[:, None] * .28
n = int(R * 2.4)   # the room
ir = rng.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / R * 2.6)[:, None]
ir = np.fft.irfft(np.fft.rfft(ir, axis=0) * np.exp(-np.fft.rfftfreq(n, 1 / R) / 3800)[:, None], n, axis=0)
size = len(t) + n
wet = np.fft.irfft(np.fft.rfft(out, size, axis=0) * np.fft.rfft(ir, size, axis=0), size, axis=0)[:len(t)]
out = out / np.abs(out).max() + .5 * wet / np.abs(wet).max()
out *= (1 - ramp(5.3, 6.15))[:, None]
out = np.tanh(out / np.abs(out).max() * 1.1) * .62
f = tempfile.NamedTemporaryFile(suffix='.wav')
with wave.open(f.name, 'wb') as w:
    w.setnchannels(2), w.setsampwidth(2), w.setframerate(R)
    w.writeframes((out * 32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f.name, '-c:a', 'libvorbis', '-q:a', '5', '-map_metadata', '-1', os.path.dirname(os.path.abspath(__file__)) + '/../files/usr/share/meridian/media/intro.ogg'], check=True)
