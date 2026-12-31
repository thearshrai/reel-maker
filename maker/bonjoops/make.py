"""Make a Bonjoops reel: flat cartoon, French voice for the French lines, English voice for the rest."""
import json, math, os, subprocess, sys, time
import numpy as np, cv2, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
MAKER = os.path.dirname(HERE)
sys.path.insert(0, MAKER)
sys.path.insert(0, HERE)
import voice  # noqa: E402
from look import *  # noqa: E402,F401
import look as Lk  # noqa: E402
import cast  # noqa: E402
import sound  # noqa: E402

FPS = 30
GY = 1850


def say_track(spec):
    """all lines, with who says them; French lines in the French voice"""
    L = [('hook', spec['hook'], 'en_f', 1.0, 0),
         ('max', spec['max_fr'], 'fr_m', 1.0, .45),
         ('other', spec['other_fr'], 'fr_f', 1.0, .35),
         ('punch', spec['punch'], 'en_f', 1.0, .35),
         ('e1', spec['word'] + '.', 'fr_f', .9, .55),
         ('e2', 'means ' + spec['word_en'] + '.', 'en_f', 1.0, .05)]
    if spec['trap'] and Lk_plain(spec['trap']) != Lk_plain(spec['word']):
        L += [('e3', spec['trap'] + '.', 'fr_f', .9, .35), ('e4', 'means ' + spec['trap_en'] + '!', 'en_f', 1.0, .05)]
    else:
        L += [('e4', 'It also means ' + spec['trap_en'] + '!', 'en_f', 1.0, .3)]
    L += [('q', spec['question'], 'en_f', 1.0, .5)]
    clips, T, t = [], {}, .25
    for k, text, who, sp, gap in L:
        t += gap
        if who == 'fr_m':  # a lower voice for Max: say it faster, then play it slower
            y, ws = voice.say(text, 'fr_f', 1.25 * sp)
            from scipy.signal import resample
            y = resample(y, int(len(y) * 1.26)).astype(np.float32)
            ws = [(w, a * 1.26, b * 1.26) for w, a, b in ws]
        else:
            y, ws = voice.say(text, who, sp)
        y = voice.polish(y)
        d = len(y) / voice.SR
        env = np.array([np.sqrt(np.mean(y[int(i / FPS * voice.SR):int((i + 1) / FPS * voice.SR)] ** 2) + 1e-9) for i in range(int(d * FPS) + 1)])
        env = np.clip(env / (env.max() + 1e-6) * 1.3, 0, 1)
        clips.append((t, y))
        T[k] = dict(text=text, a=t, b=t + d, env=env.tolist(), words=[(w, a + t, b + t) for w, a, b in ws])
        t += d
    X = np.zeros(int((t + 2.5) * voice.SR), np.float32)
    for st, y in clips:
        i = int(st * voice.SR)
        X[i:i + len(y)] += y
    T['END'] = t + 1.2
    return X, T


def Lk_plain(s):
    import unicodedata
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().strip(".!?' ")


def loud(T, k, t):
    q = T.get(k)
    if not q:
        return {}
    i = int((t - q['a']) * FPS)
    e = q['env']
    return dict(op=.12 + .75 * e[i]) if 0 <= i < len(e) else {}


CHAR = {'MADAME': cast.MADAME, 'PAPA': cast.PAPA, 'MAMIE': cast.MAMIE}


class Reel:
    def __init__(s, spec, T):
        s.s, s.T = spec, T
        s.other = CHAR.get(spec['other'], cast.MADAME)
        s.scene = spec['scene']
        s.order = [k for k in ('hook', 'max', 'other', 'punch', 'e1', 'q') if k in T]
        s.cut = {k: T[k]['a'] - .15 for k in s.order}
        s.cut['hook'] = 0.
        s.end = T['END']

    def shot(s, t):
        k = 'hook'
        for n in s.order:
            if t >= s.cut[n]:
                k = n
        return k, t - s.cut[k]

    def world(s, cam, blur=0):
        g = G()
        lay(g.a, s.scene, cam, .88, blur)
        view(g, cam)
        return g

    def fin(s, g):
        g.s.flush()
        return np.ascontiguousarray(grade(cv2.cvtColor(g.a, cv2.COLOR_BGRA2BGR)))

    def two(s, t, cam, mx, ot, blur=2):
        g = s.world(cam, blur)
        s.other(g, 330, GY, 1.1, dict(dict(turn=.25, look=(.5, -.2), cv=.4, hl=(10, 110), hr=(-10, 110)), **ot), t)
        cast.MAX(g, 790, GY, 1.0, dict(dict(turn=-.25, look=(-.5, .2), cv=.5, hl=(16, 200), hr=(16, 200), hlp='rel', hrp='rel'), **mx), t)
        return g

    def top(s, f, txt, u, y=330, size=88, hot=()):
        runs = [(w, YE if any(h and h.lower() in w.lower() for h in hot) else WH) for w in txt.split()]
        sp = fit_label([(' '.join(w for w, _ in runs), WH)], size, 960, 3) if not hot else label(runs, size, maxw=960)
        put(f, sp, 540, y, back(u / .22, 2.2) if u < .22 else 1)

    def frame(s, t):
        sp, T = s.s, s.T
        k, u = s.shot(t)
        pz = lambda a=.05: 1 + a * (1 - out(u / .3))
        if k == 'hook':
            g = s.two(t, Cam(540, 1300, 1.12 * pz() + .015 * u), dict(brow=.6, cv=-.1, sweat=1 if u > 1 else 0), dict(cv=.6, **loud(T, 'none', t)))
            f = s.fin(g)
            s.top(f, sp['hook'], u, 330, 84, hot=(sp['word_en'].split() + [sp['word']]))
            v = u - .7
            if v > 0:
                put(f, fit_pill(sp['word'].upper(), 120), 540, 640 + 8 * math.sin(t * 4), back(v / .2, 2.4), rot=-3)
        elif k == 'max':
            g = s.world(Cam(700, 1180, 1.55 * pz(.06) + .02 * u), 6)
            P = dict(turn=-.15, cv=.8, brow=.6, es=1.05, hr=(110, -150 + 18 * math.sin(t * 6)), hrp='open', hl=(20, 190), look=(-.4, .1))
            P.update(loud(T, 'max', t))
            cast.MAX(g, 700, 2300, 1.55, dict(P, ground=0), t)
            f = s.fin(g)
            put(f, fit_pill(sp['max_fr'], 74, 1000), 540, 330, back(u / .2, 2.4) if u < .2 else 1, rot=-2)
            put(f, fit_label([(sp['max_en'], WH)], 58, 940), 540, 470, back((u - .25) / .2) if u < .45 else 1)
        elif k == 'other':
            g = s.world(Cam(380, 1180, 1.5 * pz(.06) + .02 * u), 6)
            P = dict(turn=.25, cv=.7, brow=.4, look=(.4, 0), hr=(120, -60), hrp='open', hl=(10, 110))
            P.update(loud(T, 'other', t))
            s.other(g, 380, 2280, 1.45, dict(P, ground=0), t)
            f = s.fin(g)
            v = u - .5
            if v > 0:
                put(f, emoji(sp['emoji_trap'], 340), 830, 1290 + 14 * math.sin(t * 5), back(v / .3, 2.6), rot=8 * math.sin(t * 3))
                spark(f, 830, 1290, v, 12, 240)
            put(f, fit_pill(sp['other_fr'], 74, 1000), 540, 330, back(u / .2, 2.4) if u < .2 else 1, rot=2)
            put(f, fit_label([(sp['other_en'], WH)], 58, 940), 540, 470, back((u - .25) / .2) if u < .45 else 1)
        elif k == 'punch':
            g = s.two(t, Cam(560, 1250, 1.05 + .02 * u), dict(es=1.24, pr=.25, brow=1.1, cv=.4, mw=1.15, sweat=1, look=(-.3, -.3), hl=(110, -120), hr=(110, -120), hlp='open', hrp='open'),
                      dict(cv=.9, brow=.2), 4)
            f = s.fin(g)
            em = emoji(sp['emoji_trap'], 220)
            rng = np.random.RandomState(3)
            for i in range(14):
                x = rng.uniform(80, 1000)
                y = -200 + (u * rng.uniform(500, 900) + rng.uniform(0, 1400)) % 2100
                put(f, em, x, y, .8 + .4 * rng.rand(), rot=(u * rng.uniform(-200, 200)) % 360)
            s.top(f, sp['punch'], u, 330, 78)
            put(f, fit_pill(sp['trap_en'].upper(), 96, bgc=(226, 45, 70), fgc=(255, 255, 255)), 540, 620 + 6 * math.sin(t * 9), back((u - .4) / .2, 2.4) if u > .4 else 0, rot=-4)
        elif k == 'e1':
            g = G()
            rays(g.a, t * .4, '#2b2f6b', '#353a80', cy=900)
            f = s.fin(g)
            put(f, fit_pill(sp['word'].upper(), 140), 540, 380, back(u / .22, 2.4) if u < .22 else 1, rot=-2)
            v1 = t - T['e2']['a'] + .1
            if v1 > 0:
                put(f, emoji(sp['emoji_word'], 300), 270, 820, back(v1 / .25, 2.4))
                put(f, fit_label([('= ' + sp['word_en'].upper(), WH)], 84, 560, 2), 700, 820, back((v1 - .1) / .25, 2.2) if v1 > .1 else 0)
            k4 = 'e3' if 'e3' in T else 'e4'
            v2 = t - T[k4]['a'] + .1
            if v2 > 0:
                if 'e3' in T:
                    put(f, fit_pill(sp['trap'].upper(), 90, bgc=(255, 255, 255)), 540, 1060, back(v2 / .2, 2.4), rot=2)
                put(f, emoji(sp['emoji_trap'], 300), 270, 1330, back(v2 / .25, 2.4))
                put(f, fit_label([('= ' + sp['trap_en'].upper(), (255, 120, 130))], 84, 560, 2), 700, 1330, back((v2 - .1) / .25, 2.2) if v2 > .1 else 0)
        else:  # question
            g = G()
            rays(g.a, t * .4, '#ffb52e', '#ffc44f', cy=1500)
            view(g, Cam(540, 960, 1))
            P = dict(turn=-.1, look=(.3, -.6), cv=.3, brow=.8, hr=(60, -60), hrp='point', hl=(16, 200))
            cast.MAX(g, 560, 2350, 1.35, dict(P, ground=0), t)
            f = s.fin(g)
            put(f, fit_label([(sp['question'], WH)], 86, 960, 3), 540, 460, back(u / .25, 2.2) if u < .25 else 1)
            put(f, pill('COMMENT BELOW', 70, (255, 255, 255)), 540, 840 + 8 * math.sin(t * 5), back((u - .8) / .2, 2.4) if u > .8 else 0, rot=-3)
        put(f, label([('BONJOOPS', YE)], 40, stroke=8), 540, 1790, 1, op=.9)
        return f


def make(spec, work, jobs=None):
    jobs = jobs or min(4, os.cpu_count() or 2)
    os.makedirs(work, exist_ok=True)
    t0 = time.time()
    X, T = say_track(spec)
    dur = T['END']
    R = Reel(spec, T)
    # sounds: music bed + pops
    m = sound.music(dur + .5, 'cafe')
    cues = [(T['hook']['a'] + .7, 'pop'), (T['other']['a'] + .5, 'boing'), (T['punch']['a'], 'whoosh'), (T['e1']['a'], 'ding'),
            (T['e2']['a'], 'pop'), (T['e4']['a'], 'pop'), (T['q']['a'], 'whoosh')]
    from scipy.signal import resample_poly
    v = resample_poly(X, 2, 1)
    n = int(dur * 48000)
    mix = np.zeros(n)
    mix[:min(n, len(v))] += v[:n]
    mix[:min(n, len(m))] += m[:n] * .16
    for at, name in cues:
        y = sound.fx(name)
        i = int(at * 48000)
        j = min(n, i + len(y))
        if i < n:
            mix[i:j] += y[:j - i] * .5
    mix = np.tanh(mix / (np.abs(mix).max() + 1e-6) * 1.3) / np.tanh(1.3) * .9
    sf.write(f'{work}/mix.wav', mix.astype(np.float32), 48000)
    # pictures: several workers, each writes its own part
    import multiprocessing as mp
    N = int(round(dur * FPS))
    cut = [round(N * k / jobs) for k in range(jobs + 1)]

    def part(j):
        cv2.setNumThreads(1)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', f'{work}/part{j}.mp4'], stdin=subprocess.PIPE)
        for i in range(cut[j], cut[j + 1]):
            p.stdin.write(R.frame(i / FPS).tobytes())
        p.stdin.close()
        assert p.wait() == 0

    for name in (spec['emoji_word'], spec['emoji_trap']):  # warm the caches before forking
        emoji(name, 380), emoji(name, 300), emoji(name, 220)
    bg(spec['scene'])
    ps = [mp.get_context('fork').Process(target=part, args=(j,)) for j in range(jobs)]
    [p.start() for p in ps]
    [p.join() for p in ps]
    assert all(p.exitcode == 0 for p in ps), 'drawing failed'
    open(f'{work}/parts.txt', 'w').write(''.join(f"file '{work}/part{j}.mp4'\n" for j in range(jobs)))
    out_ = f'{work}/reel.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{work}/parts.txt', '-i', f'{work}/mix.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out_], check=True)
    cv2.imwrite(f'{work}/cover.jpg', cv2.resize(R.frame(T['other']['a'] + 1.2), (540, 960), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return dict(video=out_, cover=f'{work}/cover.jpg', seconds=dur, minutes=(time.time() - t0) / 60)
