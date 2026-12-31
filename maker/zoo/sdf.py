"""Shapes from distance fields (numpy only), meshing, bone weights and skinning.
Units are metres. Up is +Z. The animal looks toward -Y."""
import numpy as np
from skimage.measure import marching_cubes


def v3(*a):
    return np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


# ---------- distance fields ----------
def rcone(P, a, b, ra, rb=None, sc=(1, 1, 1)):
    """round cone from a to b, radius ra at a and rb at b; sc squashes the axes"""
    rb = ra if rb is None else rb
    s = np.array(sc, np.float32)
    p = P / s
    a = np.array(a, np.float32) / s
    b = np.array(b, np.float32) / s
    ab = b - a
    t = np.clip(((p - a) @ ab) / max(1e-9, float(ab @ ab)), 0, 1)
    return (np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)) * min(sc)


def ellip(P, c, r):
    p = P - np.array(c, np.float32)
    r = np.array((r,) * 3 if np.isscalar(r) else r, np.float32)
    k0 = np.linalg.norm(p / r, axis=-1)
    k1 = np.linalg.norm(p / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


class Field:
    """a list of (fn(P)->distance, bone, blend, op). op '+' adds, '-' carves."""

    def __init__(s):
        s.p = []

    def add(s, fn, bone, k=.08, op='+'):
        s.p.append((fn, bone, k, op))
        return s

    def ev(s, P, only=None):
        d = None
        for fn, b, k, op in s.p:
            if only is not None and (b != only or op != '+'):
                continue
            e = fn(P)
            if d is None:
                d = e
            elif op == '+':
                d = smin(d, e, k)
            else:
                d = -smin(-d, e, k)
        return d

    def mesh(s, lo, hi, h):
        ax = [np.arange(a, b + h, h, dtype=np.float32) for a, b in zip(lo, hi)]
        D = np.empty([len(x) for x in ax], np.float32)
        for i in range(0, len(ax[0]), 16):
            G = np.stack(np.meshgrid(ax[0][i:i + 16], ax[1], ax[2], indexing='ij'), -1)
            D[i:i + 16] = s.ev(G)
        V, F, _, _ = marching_cubes(D, 0., spacing=(h,) * 3, gradient_direction='ascent')
        return (V + np.array(lo, np.float32)).astype(np.float64), F.astype(np.int32)

    def bones(s):
        return list(dict.fromkeys(b for _, b, _, o in s.p if o == '+'))


def weights(field, V, bones, tau=.05):
    P = V.astype(np.float32)
    D = np.stack([field.ev(P, b) for b in bones], 1)
    D = D - D.min(1, keepdims=True)
    W = np.exp(-D / tau)
    W[W < .02] = 0
    return (W / W.sum(1, keepdims=True)).astype(np.float32)


def vnormals(V, F):
    n = np.zeros_like(V)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for i in range(3):
        np.add.at(n, F[:, i], fn)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


# ---------- small meshes ----------
def sphere(nu=24, nv=16):
    V = [(0, 0, 1)]
    for i in range(1, nv):
        th = np.pi * i / nv
        for j in range(nu):
            ph = 2 * np.pi * j / nu
            V.append((np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)))
    V.append((0, 0, -1))
    F = []
    for j in range(nu):
        F.append((0, 1 + j, 1 + (j + 1) % nu))
    for i in range(nv - 2):
        for j in range(nu):
            a = 1 + i * nu + j
            b = 1 + i * nu + (j + 1) % nu
            F.append((a, a + nu, b + nu))
            F.append((a, b + nu, b))
    last = len(V) - 1
    for j in range(nu):
        a = 1 + (nv - 2) * nu + j
        F.append((a, last, 1 + (nv - 2) * nu + (j + 1) % nu))
    return np.array(V, float), np.array(F, np.int32)


def tube(P, r, n=10, cap=True):
    """tube along points P with radius r (number or list)"""
    P = np.asarray(P, float)
    r = np.full(len(P), r, float) if np.isscalar(r) else np.asarray(r, float)
    V = []
    up = v3(0, 0, 1)
    prev = None
    for i in range(len(P)):
        d = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        x = np.cross(d, up if abs(d @ up) < .95 else v3(1, 0, 0)) if prev is None else prev - d * (prev @ d)
        x = unit(x)
        y = np.cross(d, x)
        prev = x
        for j in range(n):
            a = 2 * np.pi * j / n
            V.append(P[i] + r[i] * (np.cos(a) * x + np.sin(a) * y))
    F = []
    for i in range(len(P) - 1):
        for j in range(n):
            a = i * n + j
            b = i * n + (j + 1) % n
            F.append((a, b, b + n))
            F.append((a, b + n, a + n))
    V = np.array(V)
    if cap:
        c0 = len(V)
        V = np.vstack([V, P[0], P[-1]])
        for j in range(n):
            F.append((c0, (j + 1) % n, j))
            k = (len(P) - 1) * n
            F.append((c0 + 1, k + j, k + (j + 1) % n))
    return V, np.array(F, np.int32)


def merge(parts):
    V, F, o = [], [], 0
    for v, f in parts:
        V.append(v)
        F.append(f + o)
        o += len(v)
    return np.vstack(V), np.vstack(F)


# ---------- rigid maths ----------
def rotm(rx=0., ry=0., rz=0.):
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


def M4(loc=(0, 0, 0), rot=(0, 0, 0), sc=1.):
    m = np.eye(4)
    m[:3, :3] = rotm(*rot) @ (np.diag([sc] * 3) if np.isscalar(sc) else np.diag(sc))
    m[:3, 3] = loc
    return m


def about(p, R3=np.eye(3), S3=np.eye(3)):
    """4x4: apply R3 @ S3 about point p"""
    m = np.eye(4)
    m[:3, :3] = R3 @ S3
    m[:3, 3] = np.asarray(p) - m[:3, :3] @ np.asarray(p)
    return m


def tf(M, V):
    return V @ M[:3, :3].T + M[:3, 3]


def axis_scale(d, along, across):
    """3x3 that scales by `along` on unit axis d and by `across` sideways"""
    d = unit(d)
    return across * np.eye(3) + (along - across) * np.outer(d, d)


# ---------- the rig ----------
class Rig:
    """bones = {name: (parent, head, tail)}. A pose gives each bone a rotation (about its head,
    in the parent's turned frame), a stretch along its own axis and a thickness across it.
    Children follow the stretched parent but do not inherit its stretch."""

    def __init__(s, bones):
        s.b = bones
        s.order = []
        seen = set()
        while len(s.order) < len(bones):
            for n, (p, h, t) in bones.items():
                if n not in seen and (p is None or p in seen):
                    s.order.append(n)
                    seen.add(n)

    def solve(s, pose, root=np.eye(4)):
        """pose[name] = dict(rot=(rx,ry,rz), st=1, th=1, sc=1). Returns {name: 4x4 rest->posed}."""
        G, R = {}, {}
        for n in s.order:
            p, h, t = s.b[n]
            q = pose.get(n, {})
            h = np.asarray(h, float)
            d = np.asarray(t, float) - h
            rot = rotm(*q.get('rot', (0, 0, 0)))
            Racc = (R[p] if p else np.eye(3)) @ rot
            S = axis_scale(d, q.get('st', 1.) * q.get('sc', 1.), q.get('th', 1.) * q.get('sc', 1.))
            hp = tf(G[p], h[None])[0] if p else h
            m = np.eye(4)
            m[:3, :3] = Racc @ S
            m[:3, 3] = hp - m[:3, :3] @ h
            G[n] = m
            R[n] = Racc
        s.R = {n: root[:3, :3] @ R[n] for n in R}
        s.U = {}
        for n in s.order:
            q = pose.get(n, {})
            s.U[n] = q.get('th', 1.) * q.get('sc', 1.)
        return {n: root @ G[n] for n in G}


def skin(V, W, bones, G):
    """linear blend skinning: V rest (n,3), W (n,B) in the order of `bones`"""
    out = np.zeros_like(V)
    for i, b in enumerate(bones):
        w = W[:, i]
        nz = w > 0
        if not nz.any():
            continue
        out[nz] += w[nz, None] * tf(G[b], V[nz])
    return out
