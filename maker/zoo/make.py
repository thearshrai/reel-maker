"""Make a Zoo Body reel from a checked script: voice, 3D pictures, words, sounds, mp4."""
import json, math, os, subprocess, sys, time
import numpy as np
from PIL import Image, ImageFilter
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
MAKER = os.path.dirname(HERE)
sys.path.insert(0, MAKER)
import voice, sfx, overlay as O
from overlay import put, pop, words, sticker, box, star, tag, mark, cl, W, H

FPS = 24
LOGO = os.path.join(os.path.dirname(MAKER), 'assets', 'brand', 'zoo-body-logo.png')
END1, END2 = 'Did God really make this?', 'Or is this just evolution?'


def lines_for(spec):
    L = []
    for i, b in enumerate(spec['beats']):
        q = b['say'].strip()
        drama = q.endswith('!') or q.endswith('?')
        L.append(dict(text=q, speed=1.10 if not drama else 1.04, gap=.30 if i else 0))
    L.append(dict(text=END1, speed=.98, gap=.45))
    L.append(dict(text=END2, speed=.96, gap=.18))
    return L


def build_timeline(spec, work):
    X, T = voice.line_track(lines_for(spec), 'zoo')
    # the two end lines are one beat
    end = dict(text=T[-2]['text'] + ' ' + T[-1]['text'], a=T[-2]['a'], b=T[-1]['b'], words=T[-2]['words'] + T[-1]['words'])
    T = T[:-2] + [end]
    spec = dict(spec, beats=spec['beats'] + [dict(say=end['text'], act='end', part='', thing='', big='')])
    sf.write(f'{work}/voice.wav', X, voice.SR)
    return spec, T, X


def render_all(job, work, workers, part=0, parts=1):
    """draw this machine's share of the pictures: worker w here is number part*workers+w of parts*workers"""
    jp = f'{work}/render_job.json'
    json.dump(job, open(jp, 'w'))
    env = dict(os.environ, OMP_NUM_THREADS='1', ONE_THREAD='1', PYTHONPATH=MAKER)
    ps = []
    for w in range(workers):
        cmd = [sys.executable, '-m', 'zoo.render', jp, str(part * workers + w), str(parts * workers)]
        if os.path.exists('/usr/bin/taskset'):
            cmd = ['taskset', '-c', str(w % os.cpu_count())] + cmd
        log = open(f'{work}/render{w}.txt', 'w')
        ps.append(subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, cwd=MAKER))
    t0, last = time.time(), 0
    while any(p.poll() is None for p in ps):
        time.sleep(5)
        if time.time() - last > 60:
            last = time.time()
            n = len(os.listdir(job['frames'])) if os.path.isdir(job['frames']) else 0
            print(f'  drawing: {n} pictures after {(last - t0) / 60:.1f} min', flush=True)
    codes = [p.wait() for p in ps]
    if any(codes):
        for w in range(workers):
            print(open(f'{work}/render{w}.txt').read()[-3000:])
        raise SystemExit(f'drawing failed: {codes}')


class Comp:
    def __init__(s, spec, T, info, look_name):
        s.spec, s.T, s.info = spec, T, info
        s.ev = info['events']
        s.caps = O.groups([w for L in T[:-1] for w in L['words']])
        hot = set()
        for b in spec['beats']:
            for x in (b.get('part', ''), b.get('thing', '').replace('_', ' ')):
                for w in x.upper().split():
                    hot.add(w)
            for w in (b.get('big') or '').upper().split():
                hot.add(w.strip('!?.,'))
        hot |= {spec['animal'].upper(), spec['animal'].upper() + '!', 'GOD', 'EVOLUTION'}
        s.hot = hot
        s.name = look_name.upper()
        last = T[-1]['words']
        s.t_god = next((a for w, a, b in last if w.lower().startswith('god')), T[-1]['a'] + .6) - .03
        s.t_evo = next((a for w, a, b in last if w.lower().startswith('evolution')), T[-1]['b'] - .6) - .03
        s.t_end = T[-1]['a']

    def draw(s, fr, t):
        fr = O.grade(fr)
        for ev in s.ev:
            if ev['act'] in ('change', 'grow', 'reveal', 'defend', 'faint') and 0 < t - ev['hit'] < .12:
                O.flash(fr, .35 * (1 - (t - ev['hit']) / .12))
        for ev in s.ev:
            big = (ev.get('big') or '').strip().upper()
            a = ev['act']
            if a == 'end':
                continue
            if a == 'reveal':
                if ev['hit'] <= t < ev['end']:
                    im = O.fit_words(s.name + '!', 170, 960, fill=O.YEL, stroke=16)
                    put(fr, im, W / 2, 560, pop(t, ev['hit'], ev['end'], d=.2) * (1 + .03 * math.sin(t * 8)), -3)
                continue
            if not big or not (ev['hit'] <= t < ev['end']):
                continue
            k = pop(t, ev['hit'], ev['end'], d=.16)
            if a in ('faint', 'swell', 'freeze', 'overheat', 'fall', 'sink', 'stuck', 'confused', 'danger'):
                col = {'freeze': O.BLUE, 'danger': O.RED}.get(a, O.RED)
                im = sticker(big[:22], 78, O.WHITE, col)
                put(fr, im, W / 2, 520, k * (1 + .04 * math.sin(t * 30) * (a in ('freeze', 'overheat', 'danger'))), -4)
            elif a == 'defend':
                x = t - ev['hit']
                put(fr, star(760, 14), W / 2, 820, (.5 + .7 * (1 - math.exp(-x * 14))) * (1 - cl((x - .45) / .15)), 9 * math.sin(t * 40))
                put(fr, O.fit_words(big[:12] or 'BAM!', 200, 900, fill=(255, 74, 40), stroke=20, shadow=10), W / 2, 815, pop(t, ev['hit'], ev['hit'] + .65, d=.10), -6)
            elif a == 'xray':
                put(fr, words('X-RAY', 76, O.CYAN, 10), 230, 420, pop(t, ev['hit'] - .2, ev['end']))
                put(fr, O.fit_words(big[:20], 110, 900, fill=O.YEL), W / 2, 620, .9 * k)
            else:
                put(fr, O.fit_words(big[:20], 120, 940, fill=O.WHITE if a != 'fact' else O.YEL), W / 2, 540, k)
        # top tag that stays empty
        put(fr, tag('BUILT BY:'), 540, 232, .84 * (1 + (.06 * math.sin(t * 7) if t > s.t_end else 0)))
        if t > s.t_end and int(t * 2.6) % 2 == 0:
            put(fr, words('?', 70, O.ORANGE, 8, (255, 252, 244), 0), 540 + 280 * .84, 228, 1.)
        # the end: GOD or EVOLUTION
        bz = lambda q: 1 + (.035 * math.sin((t - s.t_evo) * 6 + q) if t > s.t_evo + .5 else 0)
        if t >= s.t_god:
            put(fr, box('GOD', 108, O.GOLD), 262, 1215, pop(t, s.t_god, d=.14) * bz(0), -3)
        if t >= s.t_evo:
            put(fr, box('EVOLUTION', 64, O.BLUE), 818, 1215, pop(t, s.t_evo, d=.14) * bz(math.pi), 3)
            put(fr, words('OR', 64, O.WHITE, 10), 540, 1212, pop(t, s.t_evo, d=.12))
        if t >= s.t_evo + .9:
            put(fr, words('COMMENT ONE WORD', 64, O.WHITE, 10), 540, 1580, pop(t, s.t_evo + .9, d=.16))
        if t < s.t_end - .05:
            O.caption(fr, t, s.caps, s.hot, 1400, O.WHITE, O.YEL, 108)
        put(fr, mark(LOGO, 'ZOO BODY', 46), 540, 1755, .9, 0, .85)
        return fr


def cues(info, T):
    out = []
    for ev in info['events']:
        a, h = ev['act'], ev['hit']
        snd = {'change': 'stretch', 'grow': 'pop', 'paint': 'sparkle', 'reveal': 'sparkle', 'faint': 'thud', 'fall': 'thud',
               'swell': 'boing', 'freeze': 'shiver', 'overheat': 'sizzle', 'sink': 'splash', 'stuck': 'boing', 'confused': 'boing',
               'danger': 'whoosh', 'defend': 'bam', 'xray': 'zap', 'fact': 'ding'}.get(a)
        if snd:
            out.append((h - (.15 if snd in ('stretch', 'whoosh') else 0), snd, 1.))
        if a == 'grow':
            out.append((h + .05, 'sparkle', .5))
    end = T[-1]
    for w, s, e in end['words']:
        if w.lower().startswith(('god', 'evolution')):
            out.append((s, 'ding', .7))
    return out


def comp_part(args):
    k, n, frames, out, spec, T, info, name = args
    C = Comp(spec, T, info, name)
    N = info['N']
    a, b = N * k // n, N * (k + 1) // n
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE)
    for i in range(a, b):
        im = Image.open(f'{frames}/{i:05d}.png').convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 2))
        fr = C.draw(im, i / FPS)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    assert p.wait() == 0


def plan(spec, work, res=(486, 864), spp=3):
    """step 1: the voice and the timeline. Writes job.json and voice.wav in work."""
    os.makedirs(work, exist_ok=True)
    spec, T, X = build_timeline(spec, work)
    print(f'voice done: {T[-1]["b"]:.1f} s of speech', flush=True)
    job = dict(spec=spec, T=T, res=list(res), spp=spp, fps=FPS)
    json.dump(job, open(f'{work}/job.json', 'w'))
    return job


def load(work):
    job = json.load(open(f'{work}/job.json'))
    job.update(frames=f'{work}/frames', info=f'{work}/info.json')
    return job


def draw(work, part=0, parts=1, workers=None):
    """step 2: the 3D pictures. With parts > 1 several machines share them."""
    workers = workers or int(os.environ.get('DRAW_WORKERS', 0)) or os.cpu_count() or 2
    t0 = time.time()
    render_all(load(work), work, workers, part, parts)
    print(f'pictures done in {(time.time() - t0) / 60:.1f} min', flush=True)


def finish(work, workers=None):
    """step 3: words, sounds, mp4 and cover from the pictures in work/frames"""
    workers = workers or os.cpu_count() or 2
    job = load(work)
    spec, T, frames = job['spec'], job['T'], job['frames']
    info = json.load(open(job['info']))
    miss = [i for i in range(info['N']) if not os.path.exists(f'{frames}/{i:05d}.png')]
    if miss:
        raise SystemExit(f'{len(miss)} pictures are missing, first {miss[:5]}')
    dur = info['N'] / FPS
    X, sr = sf.read(f'{work}/voice.wav', dtype='float32')
    mixw = sfx.mix(X, sr, cues(info, T), dur)
    sf.write(f'{work}/mix.wav', mixw, sfx.SR)
    from multiprocessing import Pool
    parts = [f'{work}/part{k}.mp4' for k in range(workers)]
    name = spec.get('name') or spec['animal']
    with Pool(workers) as pool:
        pool.map(comp_part, [(k, workers, frames, parts[k], spec, T, info, name) for k in range(workers)])
    open(f'{work}/parts.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    out = f'{work}/reel.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{work}/parts.txt', '-i', f'{work}/mix.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out], check=True)
    # cover: the moment the animal is finished
    rev = next((e for e in info['events'] if e['act'] == 'reveal'), info['events'][-2])
    ci = min(info['N'] - 1, int((rev['hit'] + 1.0) * FPS))
    im = Image.open(f'{frames}/{ci:05d}.png').convert('RGB').resize((W, H), Image.LANCZOS)
    C = Comp(spec, T, info, name)
    cov = C.draw(im, rev['hit'] + 1.0).resize((540, 960), Image.LANCZOS)
    cov.save(f'{work}/cover.jpg', quality=85)
    return dict(video=out, cover=f'{work}/cover.jpg', seconds=dur)


def make(spec, work, workers=None, res=(486, 864), spp=3):
    """all three steps on one machine. Returns result dict."""
    t0 = time.time()
    plan(spec, work, res, spp)
    draw(work, 0, 1, workers)
    res_ = finish(work, workers)
    res_['minutes'] = (time.time() - t0) / 60
    return res_
