"""Bonjoops flat look: words, French pills, sprites, backgrounds through a camera, emoji pictures."""
import io, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import *  # noqa: E402,F401  (G, back, out, smooth, lerp, clamp, hx, mix, dk, lt)
import bgs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
TI = os.path.join(ROOT, 'assets', 'fonts', 'titan-one.ttf')
MODELS = os.environ.get('REEL_MODELS', os.path.expanduser('~/.cache/reel-models'))
EMOJI = os.path.join(MODELS, 'twemoji', 'package')
CACHE = os.path.join(MODELS, 'bonjoops-cache')
os.makedirs(CACHE, exist_ok=True)
W, H = 1080, 1920
INK = (20, 20, 40)
YE = (255, 217, 59)
WH = (255, 255, 255)
RED = (226, 45, 70)
font = lambda s, _c={}: _c.setdefault(s, ImageFont.truetype(TI, s))


def to_spr(im, ax=.5, ay=.5):
    a = np.array(im.convert('RGBA'))
    p = a[..., 3:].astype(np.uint16)
    rgb = (a[..., :3].astype(np.uint16) * p // 255).astype(np.uint8)[..., ::-1]
    return (np.dstack([rgb, a[..., 3]]).copy(), dict(x=-im.width * ax, y=-im.height * ay))


def put(dst, spr_, px, py, s=1, rot=0, op=1):
    """draw a premultiplied BGRA sprite with its centre at px,py onto a BGR frame"""
    if s <= .02 or op <= .01:
        return
    im, m = spr_
    h, w = im.shape[:2]
    c, q = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    A = np.array([[c, -q], [q, c]]) * s
    o = A @ np.array([m['x'], m['y']]) + np.array([px, py])
    M = np.hstack([A, o[:, None]])
    P = (A @ np.array([[0, w, 0, w], [0, 0, h, h]])).T + o
    x0, y0 = np.floor(P.min(0)).astype(int) - 1
    x1, y1 = np.ceil(P.max(0)).astype(int) + 1
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(dst.shape[1], x1), min(dst.shape[0], y1)
    if x1 <= x0 or y1 <= y0:
        return
    M = M.copy()
    M[0, 2] -= x0
    M[1, 2] -= y0
    r = cv2.warpAffine(im, M.astype(np.float32), (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR)
    if op < 1:
        r = cv2.convertScaleAbs(r, alpha=op)
    ia = cv2.bitwise_not(r[..., 3])
    roi = dst[y0:y1, x0:x1]
    cv2.add(cv2.multiply(roi, cv2.merge([ia] * 3), scale=1 / 255), r[..., :3], dst=roi)


_tc = {}


def label(runs, size, stroke=None, maxw=940, box=None):
    """runs=[(text, colour)] centred on lines, thick dark outline"""
    key = (str(runs), size, stroke, maxw, str(box))
    if key in _tc:
        return _tc[key]
    st = stroke if stroke is not None else max(6, size // 8)
    F = font(size)
    sp = F.getlength(' ')
    words = [(w, c) for t, c in runs for w in t.split(' ') if w]
    lines, x = [[]], 0
    for w, c in words:
        l = F.getlength(w)
        if x + l > maxw and lines[-1]:
            lines.append([])
            x = 0
        lines[-1].append((w, c, l))
        x += l + sp
    lh = int(size * 1.12)
    pad = st + 18
    ws = [sum(l for _, _, l in L) + sp * (len(L) - 1) for L in lines]
    IW, IH = int(max(ws)) + 2 * pad, lh * len(lines) + 2 * pad
    im = Image.new('RGBA', (IW, IH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle((2, 2, IW - 3, IH - 3), radius=28, fill=box)
    for ps in ((1, 0) if st else (0,)):
        for i, L in enumerate(lines):
            x = (IW - ws[i]) / 2
            y = pad + i * lh
            for w, c, l in L:
                if ps:
                    d.text((x, y + 6), w, font=F, fill=INK + (255,), stroke_width=st, stroke_fill=INK + (255,))
                    d.text((x, y), w, font=F, fill=INK + (255,), stroke_width=st, stroke_fill=INK + (255,))
                else:
                    d.text((x, y), w, font=F, fill=c)
                x += l + sp
    _tc[key] = to_spr(im)
    return _tc[key]


def pill(w, size, bgc=(255, 214, 46), fgc=(27, 28, 62)):
    k = ('pill', w, size, bgc, fgc)
    if k in _tc:
        return _tc[k]
    F = font(size)
    tw = F.getlength(w)
    pw, ph = int(tw + size * .62), int(size * 1.34)
    im = Image.new('RGBA', (pw + 24, ph + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 14, pw + 8, ph + 18), ph * .34, fill=(27, 18, 52, 255))
    d.rounded_rectangle((8, 4, pw + 8, ph + 4), ph * .34, fill=(27, 18, 52, 255))
    d.rounded_rectangle((15, 11, pw + 1, ph - 3), ph * .3, fill=bgc + (255,))
    d.text((8 + pw / 2, ph / 2 + 3), w, font=F, fill=fgc, anchor='mm')
    _tc[k] = to_spr(im)
    return _tc[k]


def fit_pill(w, size, maxw=980, **k):
    while font(size).getlength(w) + size > maxw and size > 34:
        size -= 6
    return pill(w, size, **k)


def fit_label(runs, size, maxw=940, lines=2):
    """shrink until it fits in `lines` lines"""
    while size > 40:
        F = font(size)
        total = sum(F.getlength(t) for t, _ in runs) + F.getlength(' ') * 4
        if total <= maxw * lines * .92:
            break
        size -= 6
    return label(runs, size, maxw=maxw)


# ---------- emoji pictures (Twemoji, CC-BY 4.0) ----------
def emoji_file(ch):
    cps = [f'{ord(c):x}' for c in ch]
    tries = ['-'.join(cps), '-'.join(c for c in cps if c != 'fe0f'), '-'.join(cps) + '-fe0f']
    if len(cps) == 1:
        tries.append(cps[0] + '-fe0f')
    for t in tries:
        f = os.path.join(EMOJI, t + '.svg')
        if os.path.exists(f):
            return f
    return None


_em = {}


def emoji(ch, size=360):
    k = (ch, size)
    if k in _em:
        return _em[k]
    f = emoji_file(ch) or emoji_file('\u2753')
    import cairosvg
    png = cairosvg.svg2png(url=f, output_width=size, output_height=size)
    im = Image.open(io.BytesIO(png)).convert('RGBA')
    # soft dark edge so it sits on the cartoon
    a = np.array(im)
    al = a[..., 3]
    k2 = cv2.dilate(al, np.ones((11, 11), np.uint8))
    sh = np.zeros_like(a)
    sh[..., :3] = (27, 18, 52)
    sh[..., 3] = k2
    base = Image.fromarray(sh)
    base.alpha_composite(im)
    _em[k] = to_spr(base)
    return _em[k]


# ---------- backgrounds ----------
_b = {}


def bg(n, blur=0):
    k = (n, blur)
    if k not in _b:
        f = f'{CACHE}/{n}.png'
        if not os.path.exists(f):
            cv2.imwrite(f, getattr(bgs, n)())
        im = cv2.imread(f, -1)
        _b[k] = cv2.GaussianBlur(im, (0, 0), blur) if blur else im
    return _b[k]


class Cam:
    def __init__(s, x=540, y=960, z=1, r=0):
        s.x, s.y, s.z, s.r = x, y, z, r


def lay(a, n, cam, par=1, blur=0):
    im = bg(n, blur)
    z = (1 + (cam.z - 1) * par)
    x = 540 + (cam.x - 540) * par
    y = 960 + (cam.y - 960) * par
    k = z / 1.4
    M = cv2.getRotationMatrix2D((x * 1.4, y * 1.4), cam.r, k)
    M[0, 2] += 540 - x * 1.4
    M[1, 2] += 960 - y * 1.4
    cv2.warpAffine(im, M, (W, H), dst=a, flags=cv2.INTER_LINEAR if k > .6 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    a[..., 3] = 255


def view(g, cam):
    c = g.c
    c.identity_matrix()
    c.translate(540, 960)
    c.rotate(-cam.r * math.pi / 180)
    c.scale(cam.z, cam.z)
    c.translate(-cam.x, -cam.y)


_v = None


def grade(f):
    global _v
    if _v is None:
        yy, xx = np.mgrid[0:H, 0:W]
        d = ((xx - 540) / 760) ** 2 + ((yy - 930) / 1250) ** 2
        v = np.clip(1 - .42 * np.clip(d - .45, 0, 1) ** 1.3, 0, 1)
        _v = np.dstack([(255 * np.clip(v + .02, 0, 1)), (255 * v), (255 * v)]).astype(np.uint8)
    return cv2.multiply(f, _v, scale=1 / 255)


def rays(a, t, c1, c2, cx=540, cy=1100, n=16):
    a[:] = (*[int(v * 255) for v in hx(c1)[::-1]], 255)
    for i in range(n):
        q = i * 2 * math.pi / n + t * .25
        w = math.pi / n
        cv2.fillConvexPoly(a, np.int32([[cx, cy], [cx + 2400 * math.cos(q), cy + 2400 * math.sin(q)], [cx + 2400 * math.cos(q + w), cy + 2400 * math.sin(q + w)]]),
                           (*[int(v * 255) for v in hx(c2)[::-1]], 255), cv2.LINE_AA)


def spark(f, x, y, t, n=12, r=300, cols=((46, 214, 255), (255, 255, 255), (109, 79, 255)), seed=0, d=.6):
    if 0 <= t < d:
        p = out(t / d)
        for i in range(n):
            a = i / n * 2 * math.pi + seed
            q = r * (.3 + .7 * p) * (1 + .25 * ((i * 7) % 3))
            s = int(19 * (1 - p)) + 1
            cv2.circle(f, (int(x + math.cos(a) * q), int(y + math.sin(a) * q)), s, cols[i % 3], -1, cv2.LINE_AA)
