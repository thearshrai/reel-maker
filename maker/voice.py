"""Free voices with Kokoro (open model, runs on the computer itself). Returns audio and a guess of each word's time."""
import os, re, numpy as np, soundfile as sf

MODELS = os.environ.get('REEL_MODELS', os.path.expanduser('~/.cache/reel-models'))
SR = 24000
_k = None
# voice 2 (warm and clear): a mix of two English voices, as in our Zoo Body reels
VOICES = {
    'zoo': ('mix', [('am_michael', .7), ('am_fenrir', .3)], 'en-us'),
    'fr_f': ('one', 'ff_siwis', 'fr-fr'),
    'en_f': ('mix', [('af_heart', .6), ('af_bella', .4)], 'en-us'),
    'en_m': ('one', 'am_michael', 'en-us'),
}


def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(f'{MODELS}/kokoro-v1.0.onnx', f'{MODELS}/voices-v1.0.bin')
    return _k


def style(name):
    kind, v, lang = VOICES[name]
    k = kokoro()
    if kind == 'one':
        return v, lang
    s = sum(k.get_voice_style(n) * w for n, w in v)
    return s, lang


def trim(y, thr=.012):
    a = np.abs(y)
    idx = np.where(a > thr)[0]
    if not len(idx):
        return y
    return y[max(0, idx[0] - int(.02 * SR)):idx[-1] + int(.06 * SR)]


def say(text, voice='zoo', speed=1.0):
    """audio (float32, 24 kHz) and [(word, start, end)] guessed from letters"""
    sty, lang = style(voice)
    y, sr = kokoro().create(text, voice=sty, speed=speed, lang=lang)
    y = trim(np.asarray(y, np.float32))
    d = len(y) / SR
    words = text.split()
    # time per word ~ its letters plus a little; pauses after . , ! ?
    wts = [len(re.sub(r'[^\w]', '', w)) + 2.5 + (3 if re.search(r'[.!?]$', w) else 1.5 if re.search(r'[,;:]$', w) else 0) for w in words]
    tot = sum(wts)
    out, t = [], .03
    span = d - .1
    for w, x in zip(words, wts):
        dt = span * x / tot
        out.append((w, round(t, 3), round(t + dt * .88, 3)))
        t += dt
    return y, out


def polish(y):
    """a gentle voice chain: low cut, light compression, loudness"""
    from scipy.signal import butter, sosfilt
    sos = butter(2, 80, 'high', fs=SR, output='sos')
    y = sosfilt(sos, y)
    e = np.sqrt(np.convolve(y ** 2, np.ones(1200) / 1200, 'same')) + 1e-4
    y = y * np.minimum(1, .12 / e) ** .35
    y = y / (np.abs(y).max() + 1e-6) * .89
    return y.astype(np.float32)


def line_track(lines, voice='zoo', gap=.32, lead=.25):
    """lines: [dict(text=..., speed=..., gap=...)] -> (audio, [dict(text, a, b, words=[(w,s,e)])])"""
    clips, T, t = [], [], lead
    for L in lines:
        t += L.get('gap', gap) if T else 0
        y, ws = say(L['text'], L.get('voice', voice), L.get('speed', 1.0))
        y = polish(y)
        clips.append((t, y))
        T.append(dict(text=L['text'], a=round(t, 3), b=round(t + len(y) / SR, 3), words=[(w, round(s + t, 3), round(e + t, 3)) for w, s, e in ws]))
        t += len(y) / SR
    X = np.zeros(int((t + 3) * SR), np.float32)
    for st, y in clips:
        i = int(st * SR)
        X[i:i + len(y)] += y
    return X, T
