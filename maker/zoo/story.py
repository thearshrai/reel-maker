"""Turns the script (beats) and the voice times into what the animal, the hunter and the camera do at any moment.
Pure numbers, no Blender, so every worker gets the same answer."""
import math, numpy as np
from .sdf import M4, rotm, about, unit, v3

PARTS = ['body', 'neck', 'head', 'snout', 'legs', 'tail']
PART_WORDS = {'neck': 'neck', 'legs': 'legs', 'leg': 'legs', 'tail': 'tail', 'nose': 'snout', 'snout': 'snout', 'face': 'snout',
              'mouth': 'snout', 'jaw': 'snout', 'beak': 'head', 'head': 'head', 'body': 'body', 'belly': 'body', 'ears': 'head',
              'eyes': 'head', 'fins': 'body', 'fin': 'tail', 'wings': 'body', 'feet': 'legs', 'skin': 'body', 'fur': 'body'}
FIX = {'change', 'grow', 'paint', 'reveal', 'defend'}
PROBLEMS = {'faint', 'swell', 'freeze', 'overheat', 'fall', 'sink', 'stuck', 'confused', 'danger'}


def clamp(x, a=0., b=1.):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def eout(x, p=3):
    x = clamp(x)
    return 1 - (1 - x) ** p


def back(x, s=1.7):
    x = clamp(x)
    y = x - 1
    return 1 + (s + 1) * y ** 3 + s * y ** 2


def wob(x, f=4., d=5.):
    return 0. if x <= 0 else math.exp(-d * x) * math.sin(2 * math.pi * f * x)


def springk(x, f=2.2, d=6.):
    return 0. if x <= 0 else 1 - math.exp(-d * x) * math.cos(2 * math.pi * f * x)


class Story:
    def __init__(s, spec, T, puppet_info):
        """spec: checked script; T: voice lines with times; puppet_info: dict(feats=[kind...], plan=...)"""
        s.spec = spec
        s.T = T
        s.plan = puppet_info['plan']
        s.fk = puppet_info['feats']
        s.beats = spec['beats']
        s.events = []
        s.dur = T[-1]['b'] + 1.6
        for i, (b, L) in enumerate(zip(s.beats, T)):
            a, e = L['a'], L['b']
            nxt = T[i + 1]['a'] if i + 1 < len(T) else s.dur
            hit = s.hit_time(b, L)
            s.events.append(dict(i=i, act=b['act'], part=b.get('part', ''), thing=b.get('thing', ''), a=a, b=e, end=nxt, hit=hit, big=b.get('big', '')))
        # when each part / feature changes
        s.part_t = {}
        s.feat_t = {}
        s.paint_t = None
        s.reveal_t = None
        for ev in s.events:
            if ev['act'] == 'change' and ev['part'] in PARTS and ev['part'] not in s.part_t:
                s.part_t[ev['part']] = ev['hit']
            if ev['act'] == 'grow':
                for j, k in enumerate(s.fk):
                    if k == ev['thing'] and j not in s.feat_t:
                        s.feat_t[j] = ev['hit']
            if ev['act'] == 'paint' and s.paint_t is None:
                s.paint_t = ev['hit']
            if ev['act'] == 'reveal' and s.reveal_t is None:
                s.reveal_t = ev['hit']
        if s.reveal_t is None:
            s.reveal_t = s.events[-2]['hit'] if len(s.events) > 1 else s.events[-1]['hit']
        for p in PARTS:
            s.part_t.setdefault(p, s.reveal_t)
        for j in range(len(s.fk)):
            s.feat_t.setdefault(j, s.reveal_t)
        if s.paint_t is None:
            s.paint_t = s.reveal_t
        # problems last until the next fix
        s.probs = []
        for k, ev in enumerate(s.events):
            if ev['act'] in PROBLEMS:
                end = s.dur
                for ev2 in s.events[k + 1:]:
                    if ev2['act'] in FIX:
                        end = ev2['hit']
                        break
                if ev['act'] in ('stuck', 'confused'):
                    end = min(end, ev['hit'] + 1.6)
                s.probs.append(dict(ev, until=end))
        s.drops = [dict(ev) for ev in s.events if ev['act'] == 'grow' and ev['thing'] not in s.fk]
        s.danger = next((dict(e) for e in s.events if e['act'] == 'danger'), None)
        s.defend = next((dict(e) for e in s.events if e['act'] == 'defend'), None)
        if s.danger and not s.defend:
            s.defend = dict(act='defend', hit=s.danger['end'] - .1, part='', thing='', a=s.danger['end'], b=s.danger['end'] + .5, end=s.danger['end'] + .6)
        s.xray = next((dict(e) for e in s.events if e['act'] == 'xray'), None)
        s.endt = next((e['a'] for e in s.events if e['act'] == 'end'), s.dur - 3)

    @staticmethod
    def hit_time(b, L):
        keys = {b.get('part', ''), b.get('thing', '').replace('_', ' ')} - {''}
        keys |= {w for w, v in PART_WORDS.items() if v == b.get('part')}
        act_words = {'faint': ['faint', 'falls', 'passes', 'drops'], 'freeze': ['freez', 'cold', 'shiver'], 'overheat': ['hot', 'heat', 'cook', 'burn'],
                     'danger': ['comes', 'attack', 'hunt', 'appears', 'shows'], 'defend': ['kick', 'bite', 'bam', 'smack', 'whack', 'run', 'hide'],
                     'reveal': ['built', 'made', 'just'], 'swell': ['swell', 'flood', 'puff', 'explod', 'balloon', 'burst']}
        keys |= set(act_words.get(b['act'], []))
        for w, a, e in L['words']:
            lw = w.lower().strip('.,!?')
            if any(k and (lw.startswith(k[:5]) or k in lw) for k in keys):
                return a + .05
        return L['a'] + min(.7, .35 * (L['b'] - L['a']))

    def beat_at(s, t):
        k = 0
        for i, ev in enumerate(s.events):
            if t >= ev['a'] - .12:
                k = i
        return k

    # ---------- the animal ----------
    def state(s, t):
        k = {}
        for p in PARTS:
            te = s.part_t[p]
            k[p] = springk(t - te, 1.8, 5.5) if t > te else 0.
        grow = []
        for j in range(len(s.fk)):
            te = s.feat_t[j]
            grow.append(back(clamp((t - te) / .45), 2.2) if t > te else 0.)
        paint = -1. + 3. * smooth((t - s.paint_t) / 1.25) if t > s.paint_t else -1.
        extra = {}
        root = np.eye(4)
        cold = hot = glo = 0.
        spin = 0.
        look = (0., 0.)
        blink = 1. if (t % 3.1) < .09 else 0.
        down = 0.
        for pr in s.probs:
            u = t - pr['hit']
            on = smooth(u / .3) * (1 - smooth((t - pr['until']) / .35))
            if u < 0 or on <= 0:
                continue
            a = pr['act']
            if a == 'faint':
                k_ = eout(clamp(u / .45), 2.) if t < pr['until'] else 1 - smooth((t - pr['until']) / .45)
                down = max(down, k_)
                spin = (t - pr['hit']) * 9
            elif a == 'fall':
                k_ = eout(clamp(u / .35), 2.) if t < pr['until'] else 1 - smooth((t - pr['until']) / .45)
                root = root @ about((0, -.4, 0), rotm(-math.radians(55) * k_, 0, 0))
            elif a == 'swell':
                part = pr['part'] if pr['part'] in PARTS else 'head'
                amt = 1 + .75 * on * (1 + .04 * math.sin(t * 40))
                if part in ('legs',):
                    for n in ('legFL', 'legFR', 'legBL', 'legBR', 'legL', 'legR'):
                        extra[n] = dict(th=amt * 1.3)
                elif part == 'head':
                    extra['head'] = dict(sc=amt)
                else:
                    extra[part] = dict(th=amt)
            elif a == 'freeze':
                cold = max(cold, on)
                root = root @ M4((.012 * math.sin(t * 70) * on, 0, 0))
            elif a == 'overheat':
                hot = max(hot, on)
                root = root @ M4((.01 * math.sin(t * 55) * on, 0, .01 * math.sin(t * 43) * on))
            elif a == 'sink':
                root = root @ M4((0, 0, -.9 * eout(clamp(u / 1.2), 2) * (1 - smooth((t - pr['until']) / .5))))
            elif a in ('stuck', 'confused'):
                look = (math.sin(u * 7) * .8, .2)
                extra['head'] = dict(rot=(0, 0, .35 * math.sin(u * 7) * on))
            elif a == 'danger':
                look = (.6, .1)
        if down > 0:
            root = root @ about((.25, 0, 0), rotm(0, math.radians(86) * down, 0))
        # pop up and a happy wiggle after each fix
        for ev in s.events:
            if ev['act'] in ('change', 'grow', 'reveal', 'paint'):
                u = t - ev['hit']
                if 0 < u < 1.2:
                    sq = wob(u, 3.2, 4.5) * .06
                    root = root @ about((0, 0, 0), np.eye(3), np.diag([1 - sq * .5, 1 - sq * .5, 1 + sq]))
        # idle life
        if s.plan == 'fish':
            ph = t * 4.
            extra.setdefault('tail', {})['rot'] = (0, 0, .25 * math.sin(ph))
            extra.setdefault('head', {})['rot'] = (0, 0, -.08 * math.sin(ph))
            root = root @ M4((0, 0, .04 * math.sin(t * 1.7)))
        else:
            extra.setdefault('neck', {}).setdefault('rot', (.03 * math.sin(t * 1.3), 0, .05 * math.sin(t * .9)))
            extra.setdefault('tail', {})['rot'] = (.15 * math.sin(t * 5), 0, .3 * math.sin(t * 3.3))
        # reveal: proud turn and a soft glow
        u = t - s.reveal_t
        if 0 < u < 1.4:
            glo = .18 * math.sin(math.pi * clamp(u / 1.4)) ** 2
        for d in s.drops:
            u = t - d['hit']
            if 0 < u < 1.2:
                glo = max(glo, .5 * math.exp(-u * 3) * (1 + math.sin(u * 20)) * .5)
        # defend: the animal jumps toward the hunter
        if s.defend is not None:
            u = t - s.defend['hit']
            if -.25 < u < .6:
                j = math.sin(math.pi * clamp((u + .25) / .85))
                root = M4((0, -.35 * j, .25 * j)) @ root
                if s.plan == 'quad':
                    for n in ('legBL', 'legBR'):
                        extra[n] = dict(rot=(-1.1 * j, 0, 0))
        xr = 0.
        if s.xray:
            xr = smooth((t - s.xray['hit'] + .2) / .3) * (1 - smooth((t - s.xray['end'] + .1) / .25))
        return dict(k=k, grow=grow, paint=paint, extra=extra, root=root, cold=cold, hot=hot, glo=glo, spin=spin, look=look, blink=blink, xr=xr)

    # ---------- a new inside part falls in (a heart, lungs...) ----------
    def drop_state(s, t, P):
        for d in s.drops:
            u = t - d['hit']
            if -.6 < u < 0:
                c = P.c
                bone = 'body'
                if c.p['plan'] == 'quad':
                    p0 = c.J['C'] + np.array([0, .1, 0])
                elif c.p['plan'] == 'fish':
                    p0 = c.J['C']
                else:
                    p0 = c.J['C']
                tgt = P.point(bone, p0)
                k = clamp((u + .6) / .6) ** 2
                pos = tgt + np.array([0, 0, 3.5 * (1 - k)])
                r = (c.p.get('br', c.p.get('fh', .4)) * .55)
                return True, pos, r, t, d['thing']
        return False, None, 0., t, ''

    # ---------- the hunter ----------
    def hunter(s, t, stand_y):
        """returns (visible, 4x4, run phase) for the hunter that comes in front of the animal"""
        if not s.danger:
            return False, np.eye(4), 0.
        d, f = s.danger, s.defend
        t0 = d['a'] - .1
        if t < t0:
            return False, np.eye(4), 0.
        u = t - t0
        y0, y1 = stand_y - 6., stand_y - 1.9
        y = y0 + (y1 - y0) * eout(clamp(u / 1.1), 2.2)
        M = M4((0, y, 0), (0, 0, math.pi))
        run = u * 9 if u < 1.1 else 0.
        if f is not None and t > f['hit']:
            w = t - f['hit']
            M = M4((0, y1 - 2.5 * w, 3.2 * w - 3 * w * w + 0.)) @ M4((0, 0, 0), (w * 9, 0, math.pi))
            if w > 1.3:
                return False, M, 0.
        return True, M, run

    # ---------- the camera ----------
    def shot(s, t):
        """which kind of view for this moment"""
        i = s.beat_at(t)
        ev = s.events[i]
        a, part = ev['act'], ev['part']
        if a in ('danger', 'defend'):
            return i, 'hunt'
        # while the hunter is in the picture, keep the wide hunt view so it never blocks the camera
        if s.danger and s.defend and s.danger['a'] - .1 <= t <= s.defend['hit'] + 1.3:
            return s.beat_at(s.danger['a']), 'hunt'
        if a == 'reveal':
            return i, 'hero'
        if a == 'end':
            return i, 'end'
        if a in ('swell',) and part in ('head', 'snout'):
            return i, 'close'
        if a == 'grow' and ev['thing'] in ('horns', 'antlers', 'trunk', 'tusks', 'big_ears', 'nose_horn', 'ossicones', 'crest', 'teeth', 'lure', 'snout_disc', 'eye_patches', 'white_head', 'bat_ears'):
            return i, 'close'
        if a == 'xray':
            return i, 'side'
        if a in ('fact',):
            return i, 'close'
        return i, ('wide', 'side3', 'low')[i % 3]
