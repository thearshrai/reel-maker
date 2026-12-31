"""Build a soft toy animal from its plan and sizes, with bones, so that it can change shape
(stretch a neck, grow legs, puff up) and grow new parts (horns, trunk, wings...) during the reel.
No Blender here: only numbers. render.py turns it into Blender meshes."""
import numpy as np
from .sdf import (v3, unit, rcone, ellip, Field, weights, vnormals, Rig, skin, tf, sphere, tube, merge,
                  rotm, M4, axis_scale)

H_MESH = .022  # mesh detail in metres


def hexl(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def sa(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# =====================================================================
# the shape of each plan: joints from the sizes
# =====================================================================
def quad_joints(p):
    bl, br, ll = p['bl'], p['br'], p['ll']
    hz = ll + br * .55 if ll > .01 else br * 1.0
    Hp, C = v3(0, bl / 2, hz), v3(0, -bl / 2, hz)
    a = np.radians(p['na'])
    dn = v3(0, -np.cos(a), np.sin(a))
    N0 = C + v3(0, -br * .25, br * .40)
    NT = N0 + dn * p['nl']
    dh = unit(v3(0, -1, -.38))
    HC = NT + dh * p['hr'] * .25 + v3(0, 0, p['hr'] * .15)
    SN0 = HC + dh * p['hr'] * .55
    SN1 = HC + dh * max(p['hl'] * (.35 + p['sn']), p['hr'] * 1.05)
    ta = np.radians(p['ta'])
    dt = v3(0, np.cos(ta), np.sin(ta))
    T0 = Hp + v3(0, br * .75, br * .30)
    T1 = T0 + dt * p['tl']
    xs = br * p['lsp']
    legs = {}
    for side, s in (('L', 1), ('R', -1)):
        legs['legF' + side] = (v3(s * xs, C[1] + br * .12, hz - br * .10), v3(s * xs, C[1] + br * .12, .045))
        legs['legB' + side] = (v3(s * xs, Hp[1] - br * .12, hz - br * .10), v3(s * xs, Hp[1] - br * .12, .045))
    return dict(H=Hp, C=C, hz=hz, N0=N0, NT=NT, dn=dn, HC=HC, dh=dh, SN0=SN0, SN1=SN1, T0=T0, T1=T1, legs=legs)


def quad_field(p, J):
    f = Field()
    br, sq = p['br'], tuple(p['bsq'])
    f.add(lambda P: rcone(P, J['H'], J['C'], br * .93, br, sq), 'body', .16)
    f.add(lambda P: ellip(P, J['H'] + v3(0, .02, .03), (br * .92 * sq[0], br * .95, br * .92 * sq[2])), 'body', .14)
    f.add(lambda P: ellip(P, J['C'] + v3(0, -.04, .0), (br * sq[0], br, br * sq[2])), 'body', .14)
    if p['nl'] > .02:
        f.add(lambda P: rcone(P, J['N0'] - J['dn'] * br * .35, J['NT'], p['nr'] * 1.35, p['nr'] * .9), 'neck', .14)
    hr = p['hr']
    f.add(lambda P: ellip(P, J['HC'], (hr * .95, hr * 1.08, hr)), 'head', .07)
    f.add(lambda P: rcone(P, J['SN0'], J['SN1'], hr * p['snr'] * 1.0, hr * p['snr'] * .82), 'snout', .07)
    if p['ll'] > .01:
        for n, (a, b) in J['legs'].items():
            lr = p['lr']
            f.add(lambda P, a=a, b=b, lr=lr: rcone(P, a, b + v3(0, 0, lr * .5), lr * 1.25, lr * .82), n, .10)
            foot = (lr * 1.05, lr * 1.25, lr * .65) if p.get('foot') == 'paw' else (lr * .95, lr * 1.05, lr * .80)
            f.add(lambda P, b=b, ft=foot: ellip(P, b + v3(0, -ft[1] * .25, ft[2] * .55), ft), n, .04)
    if p['tl'] > .02:
        f.add(lambda P: rcone(P, J['T0'], J['T1'], p['tr'] * 1.3, p['tr'] * .8), 'tail', .10)
        if p.get('tuft'):
            f.add(lambda P: ellip(P, J['T1'] - (J['T1'] - J['T0']) * .02, (p['tr'] * 2.2, p['tr'] * 2.2, p['tr'] * 3.)), 'tail', .04)
    e, es = p['ears']
    if e != 'none' and es > 0:
        for s in (1, -1):
            base = J['HC'] + v3(s * hr * .62, hr * .25, hr * .78)
            if e == 'pointy':
                f.add(lambda P, b=base, s=s: rcone(P, b, b + v3(s * hr * .25, hr * .15, hr * .70 * es), hr * .24 * es, hr * .04, (1, .55, 1)), 'head', .03)
            elif e == 'long':
                f.add(lambda P, b=base, s=s: rcone(P, b, b + v3(s * hr * .30, hr * .35, hr * 1.6 * es), hr * .22 * es, hr * .16 * es, (1, .45, 1)), 'head', .03)
            elif e == 'floppy':
                f.add(lambda P, b=base, s=s: rcone(P, b + v3(s * hr * .2, 0, 0), b + v3(s * hr * .55, -hr * .05, -hr * .75 * es), hr * .25 * es, hr * .30 * es, (.45, 1, 1)), 'head', .03)
            else:  # round
                f.add(lambda P, b=base, s=s: ellip(P, b + v3(s * hr * .05, 0, hr * .08), (hr * .30 * es, hr * .12 * es, hr * .30 * es)), 'head', .03)
    return f


def quad_bones(J):
    B = {'body': (None, J['H'], J['C']),
         'neck': ('body', J['N0'], J['NT']),
         'head': ('neck', J['NT'], J['HC'] + J['dh'] * .05),
         'snout': ('head', J['SN0'], J['SN1']),
         'tail': ('body', J['T0'], J['T1'])}
    for n, (a, b) in J['legs'].items():
        B[n] = ('body', a, b)
    return B


def fish_joints(p):
    fl, h = p['fl'], 1.05
    return dict(TB=v3(0, fl * .42, h), T0=v3(0, fl * .12, h), C=v3(0, -fl * .05, h), F0=v3(0, -fl * .22, h), F1=v3(0, -fl * .5, h), h=h,
                HC=v3(0, -fl * .30, h + p['fh'] * .12))


def fish_field(p, J):
    f = Field()
    fl, fw, fh = p['fl'], p['fw'], p['fh']
    f.add(lambda P: ellip(P, J['C'], (fw, fl * .30, fh)), 'body', .2)
    f.add(lambda P: ellip(P, J['F0'] + v3(0, -fl * .05, 0), (fw * .92, fl * .24 * (.8 + .4 * p.get('fsn', .5)), fh * .85)), 'head', .2)
    f.add(lambda P: rcone(P, J['T0'], J['TB'], fh * .55, fh * .14, (fw / fh * 1.05, 1, 1)), 'tail', .2)
    return f


def fish_bones(J):
    return {'body': (None, J['T0'], J['F0']), 'head': ('body', J['F0'], J['F1']), 'tail': ('body', J['T0'], J['TB'])}


def bird_joints(p):
    t = np.radians(p['bt'])
    up = v3(0, -np.cos(t), np.sin(t))
    ll = p['ll']
    hz = ll + p['bh'] * .55
    C = v3(0, 0, hz)
    B0, B1 = C - up * p['bh'] * .7, C + up * p['bh'] * .55
    dn = unit(up * .6 + v3(0, -.4, .6))
    NT = B1 + dn * p['nl']
    HC = NT + v3(0, -p['hr'] * .15, p['hr'] * .55)
    legs = {}
    for side, s in (('L', 1), ('R', -1)):
        a = C + v3(s * p['bw'] * .45, p['bh'] * .1, -p['bh'] * .35)
        legs['leg' + side] = (a, v3(a[0], a[1], .04))
    return dict(C=C, up=up, B0=B0, B1=B1, NT=NT, HC=HC, dn=dn, hz=hz, legs=legs)


def bird_field(p, J):
    f = Field()
    bw, bh = p['bw'], p['bh']
    f.add(lambda P: rcone(P, J['B0'], J['B1'], bw * 1.0, bw * .78, (1, 1, 1)), 'body', .18)
    f.add(lambda P: ellip(P, J['C'] - J['up'] * bh * .2, (bw * 1.02, bw * 1.05, bw * 1.05)), 'body', .18)
    if p['nl'] > .03:
        f.add(lambda P: rcone(P, J['B1'], J['NT'], p['nr'] * 1.2, p['nr'] * .9), 'neck', .10)
    f.add(lambda P: ellip(P, J['HC'], (p['hr'], p['hr'] * 1.05, p['hr'])), 'head', .10)
    for n, (a, b) in J['legs'].items():
        f.add(lambda P, a=a, b=b: rcone(P, a, b, p['lr'] * 1.6, p['lr']), n, .05)
    return f


def bird_bones(J):
    B = {'body': (None, J['B0'], J['B1']), 'neck': ('body', J['B1'], J['NT']), 'head': ('neck', J['NT'], J['HC'] + v3(0, -.05, 0))}
    for n, (a, b) in J['legs'].items():
        B[n] = ('body', a, b)
    return B


PLANS = {'quad': (quad_joints, quad_field, quad_bones), 'fish': (fish_joints, fish_field, fish_bones),
         'bird': (bird_joints, bird_field, bird_bones)}


# =====================================================================
# parts that can grow on: each returns (V, F, bone, anchor) in the start toy's rest space
# =====================================================================
def _cone(a, b, ra, rb=.0, n=12, k=8):
    P = [a + (b - a) * u for u in np.linspace(0, 1, k)]
    return tube(P, [ra + (rb - ra) * u for u in np.linspace(0, 1, k)], n)


def _blob(c, r, nu=20, nv=12):
    V, F = sphere(nu, nv)
    return V * np.asarray(r) + c, F


def feature_meshes(kind, p, J, size=1.):
    """the extra part in the shape of the start toy. size grows it."""
    pl = p['plan']
    out = []  # (V, F, bone or None, anchor)
    hr = p.get('hr', .15) * (1 if pl != 'fish' else 0) + (p.get('fh', .4) * .5 if pl == 'fish' else 0)
    if pl == 'quad':
        HC, dh, SN1, NT = J['HC'], J['dh'], J['SN1'], J['NT']
        if kind in ('horns', 'ossicones', 'antlers'):
            for s in (1, -1):
                a = HC + v3(s * hr * .38, hr * .15, hr * .78)
                if kind == 'horns':
                    P = [a, a + v3(s * hr * .5, -hr * .1, hr * .35) * size, a + v3(s * hr * .85, -hr * .3, hr * .75) * size]
                    V, F = tube(P, [hr * .16 * size, hr * .11 * size, hr * .02], 10)
                elif kind == 'ossicones':
                    V, F = merge([_cone(a, a + v3(s * hr * .1, 0, hr * .75 * size), hr * .12 * size, hr * .10 * size, 10, 4),
                                  _blob(a + v3(s * hr * .1, 0, hr * .80 * size), hr * .16 * size)])
                else:
                    L = hr * 1.6 * size
                    m = a + v3(s * L * .35, L * .15, L * .55)
                    parts = [_cone(a, m, hr * .09, hr * .07, 8, 5), _cone(m, m + v3(s * L * .35, L * .25, L * .55), hr * .07, hr * .02, 8, 5)]
                    for u in (.35, .7):
                        q = a + (m - a) * u if u < .5 else m
                        parts.append(_cone(q, q + v3(s * L * .05, -L * .25, L * .35), hr * .06, hr * .015, 8, 4))
                    parts.append(_cone(m, m + v3(s * L * .45, -L * .15, L * .2), hr * .06, hr * .015, 8, 4))
                    V, F = merge(parts)
                out.append((V, F, 'head', a))
        elif kind == 'nose_horn':
            a = SN1 + v3(0, hr * .25, hr * .35)
            V, F = tube([a, a + v3(0, -hr * .15, hr * .8 * size), a + v3(0, hr * .1, hr * 1.4 * size)], [hr * .28, hr * .14, hr * .01], 12)
            out.append((V, F, 'snout', a))
        elif kind == 'trunk':
            a = SN1 + dh * hr * .1
            L = hr * 3.3 * size
            P = [a + v3(0, -L * .12 * np.sin(u * 2.2), -L * u) + v3(0, -L * .18 * u ** 3, L * .08 * u ** 4) for u in np.linspace(0, 1, 14)]
            V, F = tube(P, list(np.linspace(hr * .55, hr * .22, 14)), 14)
            out.append((V, F, 'snout', a))
        elif kind == 'tusks':
            for s in (1, -1):
                a = SN1 + v3(s * hr * .45, hr * .5, -hr * .3)
                P = [a + v3(s * hr * .1 * u, -hr * 1.1 * u * size, -hr * .7 * u * size + hr * .9 * u ** 2.5 * size) for u in np.linspace(0, 1, 8)]
                V, F = tube(P, list(np.linspace(hr * .14, hr * .03, 8)), 10)
                out.append((V, F, 'snout', a))
        elif kind == 'big_ears':
            for s in (1, -1):
                a = HC + v3(s * hr * .8, hr * .5, hr * .1)
                V, F = _blob(a + v3(s * hr * .35, hr * .55, -hr * .3), (hr * .12, hr * 1.25 * size, hr * 1.35 * size))
                V = (V - a) @ rotm(0, 0, s * .45).T + a
                out.append((V, F, 'head', a))
        elif kind == 'mane':
            parts = []
            N0, NT = J['N0'], J['NT']
            for u in np.linspace(0, 1, 9):
                c = N0 + (NT - N0) * u
                for ang in np.linspace(0, 2 * np.pi, 7)[:-1]:
                    d = v3(np.cos(ang), 0, np.sin(ang)) * p['nr'] * 1.15
                    parts.append(_blob(c + d + v3(0, .03, 0), p['nr'] * (.55 + .25 * size) * (1.25 - .4 * u)))
            parts.append(_blob(J['HC'] + v3(0, hr * .45, .0), (hr * 1.35 * size, hr * .8, hr * 1.35 * size)))
            V, F = merge(parts)
            out.append((V, F, None, NT))
        elif kind == 'neck_mane':
            parts = []
            N0, NT, dn = J['N0'], J['NT'], J['dn']
            up = unit(np.cross(dn, v3(1, 0, 0)))
            if up[2] < 0:
                up = -up
            for u in np.linspace(-.05, 1.05, 12):
                c = N0 + (NT - N0) * u + up * p['nr'] * 1.0
                parts.append(_blob(c, (p['nr'] * .22, p['nr'] * .35, p['nr'] * .45 * size)))
            V, F = merge(parts)
            out.append((V, F, None, NT))
        elif kind == 'hump':
            a = (J['H'] + J['C']) / 2 + v3(0, 0, p['br'] * .8)
            V, F = _blob(a + v3(0, 0, p['br'] * .25 * size), (p['br'] * .55 * size, p['br'] * .75 * size, p['br'] * .65 * size))
            out.append((V, F, 'body', a))
        elif kind == 'shell':
            c = (J['H'] + J['C']) / 2 + v3(0, 0, p['br'] * .15)
            V, F = _blob(c, (p['br'] * 1.45 * size, p['bl'] * .75 * size, p['br'] * 1.05 * size))
            V[:, 2] = np.maximum(V[:, 2], c[2] - p['br'] * .25)
            out.append((V, F, 'body', c))
        elif kind == 'spikes':
            parts = []
            A0, A1 = J['T1'], J['NT']
            for u in np.linspace(.05, .95, 11):
                a = J['T0'] + (J['C'] - J['T0']) * u + v3(0, 0, p['br'] * .92)
                parts.append(_cone(a - v3(0, 0, .03), a + v3(0, .02, p['br'] * .45 * size * (1 - .5 * abs(u - .5))), p['br'] * .14, .0, 8, 4))
            V, F = merge(parts)
            out.append((V, F, 'body', (J['H'] + J['C']) / 2))
        elif kind == 'snout_disc':
            V, F = _blob(SN1 + dh * hr * .15, (hr * .55 * size, hr * .12, hr * .45 * size))
            out.append((V, F, 'snout', SN1))
        elif kind == 'eye_patches':
            for s in (1, -1):
                c = HC + v3(s * hr * .62, -hr * .55, hr * .22)
                V, F = _blob(c, (hr * .2, hr * .26, hr * .3))
                out.append((V, F, 'head', c))
        elif kind == 'wings':
            for s in (1, -1):
                a = J['C'] + v3(s * p['br'] * .8, p['br'] * .3, p['br'] * .6)
                V, F = _blob(a + v3(s * p['br'] * 1.3 * size, p['br'] * .4, p['br'] * .3), (p['br'] * 1.35 * size, p['br'] * .65 * size, .03))
                out.append((V, F, 'body', a))
    elif pl == 'fish':
        fl, fw, fh = p['fl'], p['fw'], p['fh']
        if kind == 'teeth':
            parts = []
            for u in np.linspace(-.7, .7, 9):
                a = J['F1'] + v3(u * fw * .55, fl * .06, -fh * .25 + abs(u) * .03)
                parts.append(_cone(a, a + v3(0, -fl * .015, -fh * .14 * size), fh * .05, 0, 6, 3))
            V, F = merge(parts)
            out.append((V, F, 'head', J['F1']))
        elif kind == 'lure':
            a = J['F1'] + v3(0, fl * .10, fh * .75)
            P = [a + v3(0, -fl * .25 * u * size, fh * .6 * np.sin(u * 2.4) * size) for u in np.linspace(0, 1, 10)]
            V, F = merge([tube(P, .015, 8), _blob(P[-1], fh * .14)])
            out.append((V, F, 'head', a))
        elif kind == 'spines':
            parts = []
            Vs, _ = sphere(10, 7)
            for d in Vs[::2]:
                a = J['C'] + d * np.array([fw, fl * .3, fh]) * .95
                parts.append(_cone(a, a + d * fh * .3 * size, fh * .04, 0, 5, 3))
            V, F = merge(parts)
            out.append((V, F, 'body', J['C']))
        elif kind == 'eye_patches':
            for s in (1, -1):
                c = J['HC'] + v3(s * fw * .78, fl * .08, fh * .30)
                V, F = _blob(c, (.03, fl * .08, fh * .14))
                out.append((V, F, 'head', c))
    elif pl == 'bird':
        HC = J['HC']
        if kind == 'crest':
            parts = [_blob(HC + v3(0, hr * (.2 * i - .1), hr * (.9 + .15 * i)), (hr * .08, hr * .22, hr * .28 * size)) for i in range(3)]
            V, F = merge(parts)
            out.append((V, F, 'head', HC))
        elif kind == 'white_head':
            V, F = _blob(HC + v3(0, hr * .05, .0), hr * 1.06)
            out.append((V, F, 'head', HC))
        elif kind == 'bat_ears':
            for s in (1, -1):
                a = HC + v3(s * hr * .5, 0, hr * .7)
                V, F = _cone(a, a + v3(s * hr * .4, 0, hr * 1.1 * size), hr * .35, hr * .02, 10, 5)
                out.append((V, F, 'head', a))
    return out


# fixed parts each plan always has (fins, beak, wings...), kept apart from the soft body
def fixed_parts(p, J):
    pl = p['plan']
    out = []
    if pl == 'fish':
        fl, fw, fh = p['fl'], p['fw'], p['fh']
        tb = J['TB']

        def flat(a, b, r, thin=.16):
            V, F = _cone(a, b, r, r * .05, 12, 6)
            return (V - a) * [thin, 1, 1] + a, F
        for s in (1, -1):
            V, F = flat(tb - v3(0, fl * .02, 0), tb + v3(0, fl * .13 * p['tailfin'], s * fh * .62 * p['tailfin']), fh * .20 * min(1.4, p['tailfin']))
            out.append(('tailfin', V, F, 'tail'))
        d = J['C'] + v3(0, -fl * .02, fh * .80)
        V, F = flat(d, d + v3(0, fl * .10, fh * .55 * p['dorsal']), fl * .07 * min(1.6, max(.6, p['dorsal'])))
        out.append(('dorsal', V, F, 'body'))
        for s in (1, -1):
            a = J['F0'] + v3(s * fw * .80, fl * .03, -fh * .45)
            V, F = _cone(a, a + v3(s * fw * .55, fl * .14, -fh * .25), fh * .14, fh * .01, 10, 5)
            V = (V - a) * [1, 1, .3] + a
            out.append(('fin', V, F, 'body'))
    elif pl == 'bird':
        HC, hr = J['HC'], p['hr']
        L, r, kind = p['beak']
        a = HC + v3(0, -hr * .85, -hr * .05)
        if kind == 'hook':
            P = [a + v3(0, -L * u, -L * .7 * u ** 2.2) for u in np.linspace(0, 1, 8)]
        elif kind == 'bent':
            P = [a + v3(0, -L * min(u, .5) * 1.4, -L * max(0, u - .4) * 1.6) for u in np.linspace(0, 1, 8)]
        else:
            P = [a + v3(0, -L * u, -L * .1 * u) for u in np.linspace(0, 1, 8)]
        sc = (1.6, 1, .9) if kind == 'flat' else (1, 1, 1)
        V, F = tube(P, list(np.linspace(r, r * .15, 8)), 10)
        V = (V - a) * sc + a
        out.append(('beak', V, F, 'head'))
        bw, bh = p['bw'], p['bh']
        for s in (1, -1):
            a = J['C'] + v3(s * bw * .92, -bh * .05, bh * .25)
            V, F = _blob(a + v3(s * bw * .12, bh * .12, -bh * .25 * p['wing']), (bw * .22, bh * .30 * p['wing'], bh * .62 * p['wing']))
            out.append(('wing' + ('L' if s > 0 else 'R'), V, F, 'body'))
        if p['tail'] > .05:
            a = J['B0']
            V, F = _blob(a + v3(0, bh * .25 * p['tail'], -bh * .1), (bw * .55 * min(p['tail'], 1.3), bh * .45 * p['tail'], .03))
            out.append(('tailfan', V, F, 'body'))
        for n, (a, b) in J['legs'].items():
            parts = [_cone(b + v3(0, .01, 0), b + v3(dx, -p['lr'] * 4, -.01), p['lr'] * .7, p['lr'] * .3, 6, 3) for dx in (-p['lr'] * 2, 0, p['lr'] * 2)]
            V, F = merge(parts)
            out.append(('foot', V, F, n))
    return out


def eye_places(p, J):
    """centre, radius, side for each eye (rest space)"""
    if p['plan'] == 'quad':
        hr = p['hr']
        r = hr * .36 * p.get('eye', 1.)
        return [(J['HC'] + v3(s * hr * .66, -hr * .45, hr * .32), r, s) for s in (1, -1)], 'head'
    if p['plan'] == 'fish':
        fh, fw, fl = p['fh'], p['fw'], p['fl']
        r = fh * .17 * p.get('eye', 1.)
        return [(J['HC'] + v3(s * fw * .78, -fl * .02, fh * .18), r, s) for s in (1, -1)], 'head'
    hr = p['hr']
    r = hr * .30 * p.get('eye', 1.)
    if p.get('eyes') == 'front':
        return [(J['HC'] + v3(s * hr * .40, -hr * .80, hr * .22), r, s) for s in (1, -1)], 'head'
    return [(J['HC'] + v3(s * hr * .62, -hr * .62, hr * .18), r, s) for s in (1, -1)], 'head'


# =====================================================================
# the creature
# =====================================================================
class Creature:
    def __init__(s, start, target, feats=None):
        """start, target: parameter dicts from animals.py with the same plan"""
        s.p, s.t = start, target
        jf, ff, bf = PLANS[start['plan']]
        s.J = jf(start)
        s.Jt = jf(target)
        s.field = ff(start, s.J)
        s.rig = Rig(bf(s.J))
        s.bones = list(s.rig.b)
        lo, hi = s.bounds()
        s.V, s.F = s.field.mesh(lo, hi, H_MESH)
        s.W = weights(s.field, s.V, s.bones, .045)
        s.N = vnormals(s.V, s.F)
        s.N *= np.sign((s.N * (s.V - s.V.mean(0))).sum(1).mean())
        s.regions()
        s.fixed = [(n, V, F, b) for n, V, F, b in fixed_parts(start, s.J)]
        s.feats = []
        for kind, col, size in (feats if feats is not None else target.get('feat', [])):
            for V, F, bone, anchor in feature_meshes(kind, start, s.J, size):
                W = weights(s.field, V, s.bones, .05) if bone is None else None
                s.feats.append(dict(kind=kind, col=col, V=V, F=F, W=W, bone=bone, anchor=np.asarray(anchor, float)))
        s.eyes, s.eyebone = eye_places(start, s.J)

    def bounds(s):
        p = s.p
        if p['plan'] == 'quad':
            pts = [s.J[k] for k in ('H', 'C', 'NT', 'HC', 'SN1', 'T0', 'T1')] + [x for ab in s.J['legs'].values() for x in ab]
            pad = max(p['br'], p['hr'] * 1.9, .2) + .05
        elif p['plan'] == 'fish':
            pts = [s.J[k] for k in ('TB', 'T0', 'C', 'F0', 'F1')]
            pad = max(p['fw'], p['fh']) + .1
        else:
            pts = [s.J[k] for k in ('B0', 'B1', 'NT', 'HC', 'C')] + [x for ab in s.J['legs'].values() for x in ab]
            pad = max(p['bw'], p['hr'] * 1.3) + .2
        P = np.array(pts)
        return P.min(0) - pad, P.max(0) + pad

    def regions(s):
        """per point masks: belly, lower legs, feet, face tip, tail tip, pattern"""
        V, N, W, B = s.V, s.N, s.W, s.bones
        wb = lambda n: W[:, B.index(n)] if n in B else np.zeros(len(V))
        legs = sum(wb(n) for n in B if n.startswith('leg'))
        z = V[:, 2]
        p = s.p
        if p['plan'] == 'quad':
            belly = wb('body') * sa((-N[:, 2] - .15) / .35)
            lower = legs * sa((p['ll'] * .45 - z) / (p['ll'] * .25 + 1e-3)) if p['ll'] > .01 else 0 * z
            feet = legs * sa((.075 - z) / .03) if p['ll'] > .01 else 0 * z
            d = np.linalg.norm(V - s.J['SN1'], axis=1)
            tip = wb('snout') * sa((p['hr'] * p['snr'] * .9 - d) / (p['hr'] * .3))
            dt = np.linalg.norm(V - s.J['T1'], axis=1)
            ttip = wb('tail') * sa((p['tr'] * 3.5 - dt) / (p['tr'] * 2)) * (1 if p.get('tuft') else 0)
            pat = (1 - .85 * belly) * (1 - lower) * (1 - .8 * wb('snout')) * (1 - .5 * wb('head'))
        elif p['plan'] == 'fish':
            belly = sa((-N[:, 2] - .05) / .4)
            lower = feet = ttip = 0 * z
            tip = 0 * z
            pat = 1 - .7 * belly
        else:
            belly = sa((-(N @ s.J['up']) * 0 - (N[:, 1] - .1) / .5)) * wb('body')
            lower = legs
            feet = legs * sa((.08 - z) / .03)
            tip = 0 * z
            ttip = 0 * z
            pat = (1 - belly) * (1 - legs)
        s.R = dict(belly=np.clip(belly, 0, 1), lower=np.clip(lower, 0, 1), feet=np.clip(feet, 0, 1), tip=np.clip(tip, 0, 1),
                   ttip=np.clip(ttip, 0, 1), pat=np.clip(pat, 0, 1))

    def colors(s, pal):
        c = {k: hexl(v) for k, v in pal.items()}
        n = len(s.V)
        R = s.R
        col = np.tile(c['main'], (n, 1))
        mix = lambda col, k, m: col * (1 - m[:, None]) + c[k] * m[:, None]
        col = mix(col, 'belly', R['belly'])
        col = mix(col, 'legs', R['lower'])
        col = mix(col, 'accent', np.maximum.reduce([R['feet'], R['tip'], R['ttip']]))
        return col

    # ----- shape change -----
    def pose_toward(s, k, extra=None):
        """bone pose that turns the start toy k of the way (0..1 per part) into the target.
        k: dict part -> amount; parts: body, neck, head, snout, legs, tail."""
        p, t = s.p, s.t
        g = lambda part: float(np.clip(k.get(part, 0.), -.5, 3.))
        r = lambda a, b, x: 1 + (b / max(a, 1e-4) - 1) * x
        pose = {}
        root_dz = 0.
        if p['plan'] == 'quad':
            kb = g('body')
            pose['body'] = dict(st=r(p['bl'], t['bl'], kb), th=r(p['br'], t['br'], kb))
            kn = g('neck')
            nst = r(max(p['nl'], .05), max(t['nl'], .02), kn)
            pose['neck'] = dict(st=max(nst, .05), th=r(p['nr'], t['nr'], kn), rot=(-np.radians(t['na'] - p['na']) * kn, 0, 0))
            kh = g('head')
            pose['head'] = dict(sc=r(p['hr'], t['hr'], kh))
            ks = g('snout')
            pose['snout'] = dict(st=max(.15, r(p['hl'] * (.35 + p['sn']), t['hl'] * (.35 + t['sn']), ks)), th=r(p['hr'] * p['snr'], t['hr'] * t['snr'], ks))
            kl = g('legs')
            lst = r(max(p['ll'], .01), max(t['ll'], .0), kl) if p['ll'] > .01 else 1.
            lth = r(p['lr'], t['lr'], kl)
            for n in s.bones:
                if n.startswith('leg'):
                    pose[n] = dict(st=max(lst, .01), th=lth)
            if p['ll'] > .01:
                root_dz = (lst - 1) * (p['ll'] - .045) + (pose['body']['th'] - 1) * p['br'] * .3
            kt = g('tail')
            pose['tail'] = dict(st=max(.05, r(max(p['tl'], .05), max(t['tl'], .02), kt)), th=r(p['tr'], t['tr'], kt),
                                rot=(np.radians(t['ta'] - p['ta']) * kt, 0, 0))
        elif p['plan'] == 'fish':
            kb = g('body')
            th = r(p['fw'], t['fw'], kb)
            pose['body'] = dict(st=r(p['fl'], t['fl'], kb), th=th)
            pose['head'] = dict(st=r(p['fl'] * (.8 + .4 * p.get('fsn', .5)), t['fl'] * (.8 + .4 * t.get('fsn', .5)), g('head')), th=r(p['fh'], t['fh'], g('head')))
            pose['tail'] = dict(st=r(p['fl'], t['fl'], g('tail')), th=r(p['fh'], t['fh'], g('tail')))
            root_dz = 0.
        else:
            kb = g('body')
            pose['body'] = dict(st=r(p['bh'], t['bh'], kb), th=r(p['bw'], t['bw'], kb), rot=(np.radians(t['bt'] - p['bt']) * kb * -1, 0, 0))
            kn = g('neck')
            pose['neck'] = dict(st=max(.05, r(max(p['nl'], .05), max(t['nl'], .02), kn)), th=r(p['nr'], t['nr'], kn))
            pose['head'] = dict(sc=r(p['hr'], t['hr'], g('head')))
            kl = g('legs')
            for n in s.bones:
                if n.startswith('leg'):
                    pose[n] = dict(st=r(p['ll'], t['ll'], kl), th=r(p['lr'], t['lr'], kl))
            root_dz = (r(p['ll'], t['ll'], kl) - 1) * (p['ll'] - .04)
        if extra:
            for n, q in extra.items():
                d = pose.setdefault(n, {})
                for a, x in q.items():
                    if a == 'rot':
                        r0 = d.get('rot', (0, 0, 0))
                        d['rot'] = tuple(u + w for u, w in zip(r0, x))
                    else:
                        d[a] = d.get(a, 1.) * x
        return pose, root_dz

    def deform(s, pose, root):
        G = s.rig.solve(pose, root)
        return skin(s.V, s.W, s.bones, G), G

    def feature_points(s, f, G, grow):
        V = f['anchor'] + (f['V'] - f['anchor']) * max(grow, 1e-3)
        if f['bone'] is None:
            return skin(V, f['W'], s.bones, G)
        # stuck to its bone: moves and turns with it, grows evenly (no squashing)
        b = f['bone']
        a = tf(G[b], f['anchor'][None])[0]
        u = s.rig.U.get(b, 1.) * (s.rig.U.get('head', 1.) if b == 'snout' else 1.) ** 0
        return a + (V - f['anchor']) @ (s.rig.R[b] * u).T

    def fixed_points(s, part, G):
        n, V, F, b = part
        return tf(G[b], V)
