"""Sound effects made from maths (no files, no licences), and the final mix."""
import numpy as np

SR = 48000
rng = np.random.RandomState(7)


def env(n, a=.005, d=.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def tone(f0, f1, dur, d=.2, wave='sine'):
    n = int(dur * SR)
    f = np.geomspace(max(f0, 1), max(f1, 1), n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) if wave == 'sine' else np.sign(np.sin(ph)) * .5 + np.sin(ph) * .5
    return y * env(n, .004, d)


def noise(dur, d=.2, lp=None, hp=None):
    from scipy.signal import butter, sosfilt
    n = int(dur * SR)
    y = rng.randn(n)
    if lp:
        y = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), y)
    if hp:
        y = sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), y)
    return y / (np.abs(y).max() + 1e-6) * env(n, .01, d)


def add(*ys):
    n = max(len(y) for y in ys)
    out = np.zeros(n)
    for y in ys:
        out[:len(y)] += y
    return out


def pop():
    return tone(900, 260, .14, .05) * .8


def boing():
    n = int(.6 * SR)
    t = np.arange(n) / SR
    f = 180 + 120 * np.sin(2 * np.pi * 7 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .005, .3) * .7


def whoosh(dur=.5):
    n = int(dur * SR)
    from scipy.signal import butter, sosfilt
    y = rng.randn(n)
    out = np.zeros(n)
    for i, fc in enumerate(np.linspace(300, 2400, 8)):
        seg = slice(i * n // 8, (i + 1) * n // 8)
        out[seg] = sosfilt(butter(2, [fc * .7, fc * 1.3], 'band', fs=SR, output='sos'), y)[seg]
    w = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
    return out / (np.abs(out).max() + 1e-6) * w * .6


def stretch():
    return add(tone(160, 520, .9, .9) * .35, whoosh(.9) * .5)


def thud():
    return add(tone(120, 40, .35, .12), noise(.2, .05, lp=500) * .5)


def _bam():
    a = tone(140, 45, .45, .18)
    b = noise(.45, .12, lp=3500) * .8
    return add(a, b) * .9


def sparkle():
    n = int(1.0 * SR)
    y = np.zeros(n)
    for i in range(9):
        f = 1800 + i * 260 + rng.uniform(-60, 60)
        s = int(i * .07 * SR)
        z = tone(f, f * 1.02, .25, .12) * .35
        y[s:s + len(z)] += z[:n - s]
    return y


def shiver():
    n = int(.9 * SR)
    t = np.arange(n) / SR
    return noise(.9, .9, lp=2500, hp=400) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 18 * t))) * .4


def sizzle():
    return noise(1.0, .8, hp=3000) * .35


def ding():
    return add(tone(1320, 1320, .8, .35), tone(1980, 1980, .6, .25) * .4) * .45


def tick():
    return tone(2200, 1800, .04, .015) * .5


def heartbeat():
    a = tone(70, 50, .18, .07)
    y = np.zeros(int(.6 * SR))
    y[:len(a)] += a
    s = int(.22 * SR)
    y[s:s + len(a)] += a * .7
    return y * .9


def splash():
    return noise(.7, .25, lp=6000, hp=300) * .6


def zap():
    return tone(1600, 200, .3, .2, 'square') * .3


SOUNDS = dict(pop=pop, boing=boing, whoosh=whoosh, stretch=stretch, thud=thud, bam=_bam, sparkle=sparkle, shiver=shiver,
              sizzle=sizzle, ding=ding, tick=tick, heartbeat=heartbeat, splash=splash, zap=zap)


def mix(voice, vsr, cues, dur, music=None, music_gain=.0):
    """voice: float array at vsr; cues: [(time, name, gain)] -> stereo-free mono float32 at 48 kHz"""
    from scipy.signal import resample_poly
    from math import gcd
    g = gcd(SR, vsr)
    v = resample_poly(voice, SR // g, vsr // g) if vsr != SR else voice
    n = int(dur * SR)
    out = np.zeros(n)
    out[:min(n, len(v))] += v[:n] * .95
    for t, name, gain in cues:
        if name not in SOUNDS:
            continue
        y = SOUNDS[name]()
        i = int(max(0, t) * SR)
        if i >= n:
            continue
        m = min(len(y), n - i)
        out[i:i + m] += y[:m] * gain * .55
    if music is not None:
        out[:len(music)] += music[:n] * music_gain
    # gentle limiter
    pk = np.abs(out).max() + 1e-6
    out = np.tanh(out / pk * 1.4) / np.tanh(1.4) * .92
    return out.astype(np.float32)
