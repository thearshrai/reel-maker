"""The 3D set for a Zoo Body reel: the animal (and maybe a hunter), ground, sky, light and camera."""
import bpy, numpy as np, math
from . import bl
from .sdf import v3, unit, M4, tf, sphere, rotm, tube
from .creature import Creature, hexl

HOMES = {  # sky top, sky mid, horizon, ground, ground2, hills, sun colour, sun power
    'grass': ('#4aa3ff', '#9fd4ff', '#e8f6ff', '#6cc24a', '#4f9e36', '#7fc85a', '#fff2d8', 4.0),
    'savanna': ('#3d8ee8', '#ffc98a', '#ffe7c2', '#d7b25a', '#b8923e', '#c9a050', '#ffe2b0', 4.2),
    'jungle': ('#3a9a8a', '#9ce0b0', '#e8ffe8', '#3f9a3a', '#2c7a2c', '#2f8a3a', '#fff0c8', 3.6),
    'forest': ('#4a8fd8', '#a8d8f0', '#eaf8ff', '#5aa03a', '#3f8030', '#3a7a3a', '#fff0d0', 3.8),
    'farm': ('#4aa3ff', '#a8dcff', '#f2fbff', '#7ac85a', '#5aa83e', '#8fd06a', '#fff2d8', 4.0),
    'snow': ('#3a78c8', '#a8d0f0', '#f4fbff', '#f4f8ff', '#d8e6f6', '#e8f2ff', '#fff8f0', 3.4),
    'desert': ('#3a8ae0', '#ffd8a0', '#fff0d8', '#f0c27a', '#d8a45a', '#e8b46a', '#ffe8c0', 4.4),
    'river': ('#4a98f0', '#a8dcff', '#f0fbff', '#6ab84a', '#4a9a3a', '#6ab85a', '#fff2d8', 4.0),
    'house': ('#f2c9a0', '#fbe6cc', '#fff4e6', '#d8a878', '#c08a5a', '#e8c8a0', '#fff0dc', 3.4),
    'mountain': ('#3a7ae0', '#a8d0f8', '#f0f8ff', '#8aa86a', '#6a8a4a', '#9aa8b8', '#fff4e0', 4.0),
    'night': ('#0c1030', '#1c2458', '#3a3a78', '#2a3a3a', '#1a2a2a', '#1c2440', '#b8c8ff', 1.6),
    'sea': ('#0a3a78', '#1a6ab8', '#3aa0e0', '#e8d29a', '#d0b878', '#2a7ab8', '#e8fbff', 3.0),
}


def ground_mat(c1, c2):
    m = bpy.data.materials.new('ground')
    N, L = bl.nodes(m)
    b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = .6
    nz.inputs['Detail'].default_value = 4
    L(tc.outputs['Object'], nz.inputs['Vector'])
    c = bl.mixc(N, L, bl.mapr(N, L, nz.outputs[0], .38, .62), c1, c2)
    L(c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .9
    b.inputs['Specular IOR Level'].default_value = .2
    return m


class Set:
    def __init__(s, home, res=(540, 960), samples=8, fps=24):
        bl.reset(res, samples, fps)
        h = HOMES.get(home, HOMES['grass'])
        s.home = home
        s.water = home == 'sea'
        bl.sky(h[0], h[1], h[2], 1.0 if not s.water else .9)
        V, F = disc(26, 64)
        s.ground = bl.Live('ground', V, F, ground_mat(h[3], h[4]), smooth=True)
        hm = bl.simple('hills', h[5], .9, .2)
        rng = np.random.RandomState(4)
        for i in range(9):  # far round hills, toy style
            a = -1.2 + i * .3 + rng.uniform(-.1, .1)
            r = rng.uniform(5, 9)
            c = v3(math.sin(a) * 24, math.cos(a) * 24 + 4, -r * .45)
            V, F = sphere(32, 16)
            bl.Live('hill%d' % i, V * [r * 1.4, r, r * .8] + c, F, hm)
        if home in ('grass', 'savanna', 'jungle', 'forest', 'farm', 'river', 'mountain'):
            tm = bl.simple('trunk', '#7a5032', .8, .2)
            lm = bl.simple('leaf', '#3f9a3a' if home != 'savanna' else '#7aa83a', .7, .25)
            for i, (x, y, k) in enumerate(((7, 9, 1.), (-8, 11, 1.2), (12, 14, 1.4), (-14, 16, 1.6), (4, 17, 1.3))):
                V, F = tube([(0, 0, 0), (0, 0, 2.4 * k)], .16 * k, 10)
                bl.Live('tt%d' % i, V + [x, y, 0], F, tm)
                V, F = sphere(20, 12)
                sc = [1.6 * k, 1.6 * k, (.7 if home == 'savanna' else 1.3) * k]
                bl.Live('tl%d' % i, V * sc + [x, y, 2.6 * k], F, lm)
        s.key = bl.area('key', (-5, -6, 7), (0, 0, 1), 5, 900 if not s.water else 700)
        s.rim = bl.area('rim', (4, 6, 5), (0, 0, 1), 4, 500, '#e8f4ff')
        s.sun = bl.sun('sun', (math.radians(48), math.radians(12), math.radians(-35)), h[7], h[6])
        s.cam = bl.camera(35)

    def frame_cam(s, eye, target, lens=35, roll=0.):
        s.cam.data.lens = lens
        bl.look_at(s.cam, eye, target, roll)


def disc(r, n):
    V = [(0, 0, 0)] + [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0) for i in range(n)]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return np.array(V, float), np.array(F)


class Puppet:
    """a Creature as Blender objects"""

    def __init__(s, name, start, target, feats=None):
        c = s.c = Creature(start, target, feats)
        s.name = name
        y = c.V[:, 1]
        wd = (y - y.min()) / max(1e-6, y.max() - y.min())
        wd = 1 - wd  # the change sweeps from the tail to the head
        s.wd = wd
        kind, pcol, psc = target['pattern']
        s.mat = bl.body_mat(name + 'm', kind, pcol, psc)
        tcol = c.colors(start['col'])
        rcol = c.colors(target['col'])
        s.body = bl.Live(name + 'b', c.V, c.F, s.mat, dict(wd=wd, pat=c.R['pat']), dict(tcol=tcol, rcol=rcol))
        s.fixed = []
        for n, V, F, b in c.fixed:
            yy = (V[:, 1] - y.min()) / max(1e-6, y.max() - y.min())
            tk = 'accent' if n in ('beak', 'foot') else 'main'
            tc = np.tile(hexl(start['col'][tk]), (len(V), 1))
            rc = np.tile(hexl(target['col'][tk if n not in ('wingL', 'wingR', 'tailfan') else 'main']), (len(V), 1))
            s.fixed.append(bl.Live(name + n + str(len(s.fixed)), V, F, s.mat, dict(wd=1 - yy, pat=np.full(len(V), .6)), dict(tcol=tc, rcol=rc)))
        s.feats = []
        for i, f in enumerate(c.feats):
            m = bl.part_mat(name + 'f%d' % i, f['col'])
            s.feats.append(bl.Live(name + 'f%d' % i, f['V'], f['F'], m))
        s.eyes = []
        white = bl.simple(name + 'ew', '#ffffff', .15, .6, .6)
        iris = bl.simple(name + 'ei', target['col'].get('eye', '#2a1a10'), .2, .6, .5)
        pup = bl.simple(name + 'ep', '#0a0a12', .15, .6, .6)
        shine = bl.glow(name + 'es', '#ffffff', 2.5)
        E, EF = sphere(24, 14)
        for (cen, r, side) in c.eyes:
            s.eyes.append(dict(c=cen, r=r, side=side,
                               w=bl.Live(name + 'ew%d' % side, E, EF, white),
                               i=bl.Live(name + 'ei%d' % side, E * .60, EF, iris),
                               p=bl.Live(name + 'ep%d' % side, E * .34, EF, pup),
                               s=bl.Live(name + 'es%d' % side, E * .13, EF, shine)))
        s.all = [s.body] + s.fixed + s.feats + [e[k] for e in s.eyes for k in 'wips']
        s.G = None
        s.cur = c.V

    def set(s, pose, root, grow=None, paint=-9., look=(0., -1.), blink=0., cold=0., hot=0., xr=0., glo=0., spin=0., vis=True, eyes_on=True):
        """grow: list of 0..1 per feature"""
        if not vis:
            for o in s.all:
                o.set(vis=False)
            return
        c = s.c
        V, G = c.deform(pose, root)
        s.G, s.cur = G, V
        s.body.set(V)
        for o in s.all:
            o.props(paint=paint, cold=cold, hot=hot, xr=xr, glo=glo)
        for o, part in zip(s.fixed, c.fixed):
            o.set(c.fixed_points(part, G))
        for i, (o, f) in enumerate(zip(s.feats, c.feats)):
            g = 0. if grow is None else grow[i]
            if g < .01:
                o.set(vis=False)
            else:
                o.set(c.feature_points(f, G, g))
        Hm = G[c.eyebone]
        for e in s.eyes:
            on = eyes_on and xr < .5
            cen = tf(Hm, e['c'][None])[0]
            sc = np.linalg.norm(Hm[:3, 0])
            out = unit(Hm[:3, :3] @ np.array([e['side'] * .75, -.62, .15]))
            d = unit(out + np.array([look[0], 0., look[1]]) * .35)
            if spin:
                a = spin * e['side']
                d = unit(out * .8 + np.array([math.cos(a), 0, math.sin(a)]) * .55)
            r = e['r'] * sc
            sq = max(.08, 1 - blink)
            e['w'].set(None, M4(cen, (0, 0, 0), (r, r, r * sq)), on)
            e['i'].set(None, M4(cen + d * r * .50, (0, 0, 0), (r * .98, r * .98, r * .98 * sq)), on)
            e['p'].set(None, M4(cen + d * r * .86, (0, 0, 0), (r * .82, r * .82, r * .82 * sq)), on)
            e['s'].set(None, M4(cen + d * r * 1.10 + np.array([-.25, -.25, .35]) * r * .5, (0, 0, 0), r * .95), on and blink < .5)

    def bbox(s):
        V = s.cur
        return V.min(0), V.max(0)

    def point(s, bone, p):
        return tf(s.G[bone], np.asarray(p, float)[None])[0]


class Organ:
    """a shiny heart that falls into the animal"""

    def __init__(s):
        from .sdf import Field, ellip, rcone
        f = Field()
        for q in (1, -1):
            f.add(lambda P, q=q: ellip(P, (q * .5, 0, .35), (.62, .45, .62)), 'h', .2)
        f.add(lambda P: rcone(P, (0, 0, .25), (0, 0, -.85), .55, .05, (1.25, .62, 1)), 'h', .3)
        V, F = f.mesh((-1.3, -.6, -1.1), (1.3, .6, 1.1), .05)
        s.V = V
        m = bl.simple('organ', '#ff2a4a', .18, .7, .4, .25)
        s.o = bl.Live('organ', V, F, m)
        s.o.set(vis=False)

    def set(s, vis, pos=None, r=.3, t=0., thing=''):
        if not vis:
            s.o.set(vis=False)
            return
        k = 1 + .1 * abs(math.sin(t * 7.5)) ** 8
        s.o.set(s.V * r * k, M4(pos, (0, 0, .25 * math.sin(t * 5)), 1.))
