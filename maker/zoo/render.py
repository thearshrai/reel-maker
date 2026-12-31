"""Draw the 3D pictures of a Zoo Body reel. One process per CPU core:
python -m zoo.render job.json WORKER WORKERS"""
import json, math, os, sys, time
import numpy as np
from . import animals as A
from .sdf import M4, unit, tf
from .story import Story, clamp, smooth


def setup(job):
    from .scene import Set, Puppet
    spec = job['spec']
    tgt = A.get(spec['animal'])
    for k, v in spec.get('look', {}).items():
        if k in ('col', 'pattern') and v:
            tgt[k] = v
    start = A.get(spec['start'])
    feats = [tuple(f) for f in tgt.get('feat', [])]
    S = Set(tgt['home'] if spec.get('home') is None else spec['home'], tuple(job['res']), job['spp'], job['fps'])
    P = Puppet('an', start, tgt, feats)
    kinds = [f['kind'] for f in P.c.feats]
    st = Story(spec, job['T'], dict(plan=tgt['plan'], feats=kinds))
    H = None
    if st.danger:
        hn = A.PREDATORS.get(spec.get('predator', ''), None) or ('shark' if tgt['plan'] == 'fish' else 'eagle' if tgt['plan'] == 'bird' else 'lion')
        hp = A.get(hn)
        if hp['plan'] != tgt['plan'] and tgt['plan'] == 'fish':
            hp = A.get('shark')
        H = Puppet('hu', hp, hp, [tuple(f) for f in hp.get('feat', [])])
    D = None
    if st.drops:
        from .scene import Organ
        D = Organ()
    return S, P, H, st, tgt, D


def pose_at(P, st, t):
    s = st.state(t)
    pose, dz = P.c.pose_toward(s['k'], s['extra'])
    root = s['root'] @ M4((0, 0, dz))
    return s, pose, root


class Cam:
    """framing for each beat, worked out once from where the animal will be at the end of the beat"""

    def __init__(s, P, H, st, tgt):
        s.P, s.H, s.st = P, H, st
        s.cache = {}
        s.plan = tgt['plan']

    def box_at(s, t):
        _, pose, root = pose_at(s.P, s.st, t)
        V, _ = s.P.c.deform(pose, root)
        return V.min(0), V.max(0), V

    def fit(s, lo, hi, az, el, lens=35, fill_h=.52, fill_w=.84, up_shift=.08):
        a, e = math.radians(az), math.radians(el)
        d = np.array([-math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
        fwd = -d
        right = unit(np.cross(fwd, [0, 0, 1]))
        up = np.cross(right, fwd)
        C = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        cen = (lo + hi) / 2
        q = C - cen
        w, h = np.ptp(q @ right), np.ptp(q @ up)
        vf = 2 * math.atan(18 / lens)
        hf = 2 * math.atan(math.tan(vf / 2) * 9 / 16)
        dist = max(h / fill_h / (2 * math.tan(vf / 2)), w / fill_w / (2 * math.tan(hf / 2)), .8) + np.ptp(q @ fwd) / 2
        tgt = cen + up * h * up_shift
        return tgt + d * dist, tgt, lens

    def beat(s, i, kind):
        key = (i, kind)
        if key in s.cache:
            return s.cache[key]
        ev = s.st.events[i]
        lo, hi, V = s.box_at(min(ev['end'] - .05, ev['hit'] + 1.2))
        lo2, hi2, _ = s.box_at(ev['a'] + .02)
        lo, hi = np.minimum(lo, lo2), np.maximum(hi, hi2)
        lo[2] = min(lo[2], 0.)
        if kind == 'close':
            _, pose, root = pose_at(s.P, s.st, min(ev['end'] - .05, ev['hit'] + 1.))
            G = s.P.c.rig.solve(pose, root)
            e = s.P.c.eyes
            hc = tf(G[s.P.c.eyebone], np.array([(e[0][0] + e[1][0]) / 2]))[0]
            r = max(.35, (hi[2] - lo[2]) * .22)
            out = s.fit(hc - r, hc + r, -32, 6, 40, .62, .9, .0)
        elif kind == 'hunt':
            lo3, hi3 = lo.copy(), hi.copy()
            lo3[1] -= 2.6
            out = s.fit(lo3, hi3, -4, 8, 30, .45, .92)
        elif kind == 'hero':
            out = s.fit(lo, hi, -24, -2, 30, .58, .86, .02)
        elif kind == 'side':
            out = s.fit(lo, hi, -2, 4, 35, .55, .86)
        elif kind == 'end':
            out = s.fit(lo, hi, -16, 12, 35, .40, .74, -.30)
        elif kind == 'low':
            out = s.fit(lo, hi, -20, 1, 30, .55, .84)
        elif kind == 'side3':
            out = s.fit(lo, hi, -10, 7, 35, .52, .84)
        else:
            out = s.fit(lo, hi, -32, 10, 35, .52, .84)
        s.cache[key] = out
        return out

    def at(s, t):
        i, kind = s.st.shot(t)
        eye, tgt, lens = s.beat(i, kind)
        ev = s.st.events[i]
        u = clamp((t - ev['a'] + .12) / max(.5, ev['end'] - ev['a']))
        d = eye - tgt
        # slow drift: a little orbit and push in
        a = math.radians((8 if kind not in ('hero',) else 22) * (u - .5))
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        push = 1 - (.07 if kind != 'end' else .16) * smooth(u)
        if s.plan == 'fish':
            tgt = tgt + np.array([0, 0, .02 * math.sin(t)])
        return tgt + Rz @ d * push, tgt, lens


def main():
    job = json.load(open(sys.argv[1]))
    w, n = int(sys.argv[2]), int(sys.argv[3])
    S, P, H, st, tgt, D = setup(job)
    cam = Cam(P, H, st, tgt)
    fps = job['fps']
    N = int(math.ceil(st.dur * fps))
    out = job['frames']
    os.makedirs(out, exist_ok=True)
    import bpy
    from .bl import render_to
    if w == 0:
        json.dump(dict(N=N, dur=st.dur, events=st.events, feats=[f['kind'] for f in P.c.feats]), open(job['info'], 'w'))
    t0 = time.time()
    for i in range(w, N, n):
        f = f'{out}/{i:05d}.png'
        if os.path.exists(f):
            continue
        t = i / fps
        s, pose, root = pose_at(P, st, t)
        P.set(pose, root, s['grow'], s['paint'], s['look'], s['blink'], s['cold'], s['hot'], s['xr'], s['glo'], s['spin'])
        if H is not None:
            vis, M, run = st.hunter(t, 0.)
            if vis:
                ex = {}
                for b in H.c.bones:
                    if b.startswith('leg'):
                        sgn = 1 if b in ('legFL', 'legBR', 'legL') else -1
                        ex[b] = dict(rot=(.6 * math.sin(run) * sgn, 0, 0))
                if H.c.p['plan'] == 'fish':
                    ex['tail'] = dict(rot=(0, 0, .35 * math.sin(t * 9)))
                hp, hdz = H.c.pose_toward({}, ex)
                H.set(hp, M @ M4((0, 0, hdz + (1.05 - 1.05 if H.c.p['plan'] == 'fish' else 0))), [1.] * len(H.c.feats), 2.,
                      (0, 0), 0., 0., 0., 0., 0., 0.)
            else:
                H.set(None, None, vis=False)
        if D is not None:
            D.set(*st.drop_state(t, P))
        eye, tg, lens = cam.at(t)
        S.frame_cam(eye, tg, lens)
        render_to(f)
        if w == 0 and (i // n) % 20 == 0:
            done = i // n + 1
            print(f'worker 0: {done} of {N // n} pictures, {(time.time() - t0) / done:.1f} s each', flush=True)


if __name__ == '__main__':
    main()
