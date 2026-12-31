"""2D layer shared by the pages: big words with a thick outline, stickers, captions, pop timing.
Same look as our hand-made Zoo Body reels (Titan One font)."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'titan-one.ttf')
NAVY = (29, 27, 46)
RED = (232, 72, 63)
YEL = (255, 214, 40)
WHITE = (255, 255, 255)
BLUE = (40, 140, 255)
GOLD = (255, 186, 30)
CYAN = (120, 225, 255)
GREEN = (70, 200, 90)
ORANGE = (255, 122, 26)
_c = {}


def F(s):
    k = ('f', s)
    if k not in _c:
        _c[k] = ImageFont.truetype(FONT, s)
    return _c[k]


def words(txt, size, fill=WHITE, stroke=14, sc=NAVY, shadow=8):
    k = ('w', txt, size, fill, stroke, sc, shadow)
    if k not in _c:
        f = F(size)
        b = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), txt, font=f, stroke_width=stroke)
        p = 24
        im = Image.new('RGBA', (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p + shadow))
        d = ImageDraw.Draw(im)
        o = (p - b[0], p - b[1])
        d.text((o[0], o[1] + shadow), txt, font=f, fill=sc, stroke_width=stroke, stroke_fill=sc)
        d.text(o, txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc)
        _c[k] = im
    return _c[k]


def fit_words(txt, size, maxw=940, **k):
    im = words(txt, size, **k)
    while im.width > maxw and size > 30:
        size -= 6
        im = words(txt, size, **k)
    return im


def sticker(txt, size, fill=WHITE, bg=RED, padx=34, pady=16, edge=9):
    k = ('s', txt, size, fill, bg)
    if k not in _c:
        f = F(size)
        b = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), txt, font=f)
        w, h = b[2] - b[0] + 2 * padx, b[3] - b[1] + 2 * pady
        p = 40
        im = Image.new('RGBA', (w + 2 * p, h + 2 * p))
        r = int(h * .30)
        sh = Image.new('RGBA', im.size)
        ImageDraw.Draw(sh).rounded_rectangle((p - edge, p - edge + 12, p + w + edge, p + h + edge + 12), r + edge, fill=NAVY + (110,))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(9)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((p - edge, p - edge, p + w + edge, p + h + edge), r + edge, fill=WHITE)
        d.rounded_rectangle((p, p, p + w, p + h), r, fill=bg)
        d.text((p + padx - b[0], p + pady - b[1]), txt, font=f, fill=fill)
        _c[k] = im
    return _c[k]


def box(txt, size, bg, w=430, h=160):
    k = ('box', txt, size, bg, w, h)
    if k not in _c:
        f = F(size)
        p, edge = 40, 10
        im = Image.new('RGBA', (w + 2 * p, h + 2 * p))
        sh = Image.new('RGBA', im.size)
        ImageDraw.Draw(sh).rounded_rectangle((p - edge, p - edge + 14, p + w + edge, p + h + edge + 14), 46, fill=NAVY + (130,))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((p - edge, p - edge, p + w + edge, p + h + edge), 46, fill=WHITE)
        d.rounded_rectangle((p, p, p + w, p + h), 38, fill=bg)
        s = size
        while d.textlength(txt, font=F(s)) > w - 30 and s > 30:
            s -= 4
        d.text((p + w / 2, p + h / 2 + 4), txt, font=F(s), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=tuple(int(c * .55) for c in bg))
        _c[k] = im
    return _c[k]


def star(s=760, n=14, c1=WHITE, c2=YEL):
    k = ('star', s, n, c1, c2)
    if k not in _c:
        im = Image.new('RGBA', (s, s))
        d = ImageDraw.Draw(im)
        for sc, col in ((1., NAVY + (255,)), (.93, c2 + (255,)), (.66, c1 + (255,))):
            R = np.random.RandomState(5)
            d.polygon([(s / 2 + s / 2 * sc * (1. if i % 2 == 0 else .52) * (R.uniform(.80, 1.) if i % 2 == 0 else 1.) * math.cos(math.pi * i / n),
                        s / 2 + s / 2 * sc * (1. if i % 2 == 0 else .52) * (1. if i % 2 else .92) * math.sin(math.pi * i / n)) for i in range(2 * n)], fill=col)
        _c[k] = im
    return _c[k]


def tag(label='BUILT BY:'):
    k = ('tag', label)
    if k not in _c:
        f1 = F(46)
        w, h, p = 640, 108, 30
        im = Image.new('RGBA', (w + 2 * p, h + 2 * p))
        sh = Image.new('RGBA', im.size)
        ImageDraw.Draw(sh).rounded_rectangle((p, p + 8, p + w, p + h + 8), 26, fill=(8, 10, 24, 130))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((p, p, p + w, p + h), 26, fill=(255, 252, 244), outline=ORANGE, width=7)
        d.text((p + 34, p + h / 2), label, font=f1, fill=(60, 64, 90), anchor='lm')
        d.line((p + 330, p + h - 28, p + w - 34, p + h - 28), fill=(190, 186, 200), width=6)
        _c[k] = im
    return _c[k]


def mark(logo, name, size=46):
    k = ('m', logo, name, size)
    if k not in _c:
        L = Image.open(logo).convert('RGBA').resize((size * 4, size * 4), Image.LANCZOS)
        m = Image.new('L', L.size)
        ImageDraw.Draw(m).ellipse((0, 0, L.width - 1, L.height - 1), fill=255)
        L.putalpha(m)
        ring = Image.new('RGBA', (size * 4 + 32,) * 2)
        ImageDraw.Draw(ring).ellipse((0, 0, ring.width - 1, ring.height - 1), fill=NAVY)
        ring.alpha_composite(L, (16, 16))
        ring = ring.resize((size + 8,) * 2, Image.LANCZOS)
        t = words(name, 34, WHITE, 6, NAVY, 3)
        im = Image.new('RGBA', (ring.width + t.width - 16, max(ring.height, t.height)))
        im.alpha_composite(ring, (0, (im.height - ring.height) // 2))
        im.alpha_composite(t, (ring.width - 16, (im.height - t.height) // 2 + 2))
        _c[k] = im
    return _c[k]


def put(fr, im, x, y, scale=1., rot=0., alpha=1.):
    if scale <= .02 or alpha <= .01:
        return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if abs(rot) > .05:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < .99:
        a = np.array(im)
        a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
        im = Image.fromarray(a)
    fr.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)


def cl(x):
    return max(0., min(1., x))


def pop(t, t0, t1=1e9, d=.18, out=.10):
    if t < t0 or t > t1:
        return 0.
    x = cl((t - t0) / d) - 1
    s = 1 + 2.9 * x ** 3 + 1.9 * x ** 2
    return s * (1 - cl((t - (t1 - out)) / out) if t > t1 - out else 1)


def groups(ws, maxc=11):
    """caption groups of 1 or 2 words"""
    out = []
    for w, a, b in ws:
        c = w.strip('.,!?…;:"').upper()
        if not c:
            continue
        if out and len(out[-1][3]) == 1 and len(out[-1][0]) + len(c) + 1 <= maxc and (len(out[-1][0]) <= 3 or len(c) <= 2) and a - out[-1][2] < .15 and not out[-1][4]:
            out[-1][0] += ' ' + c
            out[-1][2] = b
            out[-1][3].append(w)
        else:
            out.append([c, a, b, [w], False])
        out[-1][4] = w[-1] in '.!?'
    return out


def caption(fr, t, caps, hot=(), y=1400, base=WHITE, hotc=YEL, size=104):
    for i, (c, a, b, _, _) in enumerate(caps):
        end = caps[i + 1][1] if i + 1 < len(caps) and caps[i + 1][1] - b < .45 else b + .16
        if a - .03 <= t < end - .03:
            col = hotc if any(h in c.split() for h in hot) else base
            im = fit_words(c, size, 900, fill=col)
            k = pop(t, a - .03, d=.13)
            put(fr, im, W / 2 - 20, y - 10 * (1 - k), .55 + .45 * k)
            return


def flash(fr, k, col=WHITE):
    if k > 0:
        fr.paste(Image.new('RGB', fr.size, col), (0, 0), Image.new('L', fr.size, int(255 * cl(k))))


_vig = None


def grade(fr):
    global _vig
    if _vig is None:
        vy, vx = np.mgrid[0:H, 0:W]
        R2 = ((vx / W - .5) / .75) ** 2 + ((vy / H - .5) / .72) ** 2
        _vig = (1 - .20 * np.clip(R2, 0, 1) ** 1.3)[..., None].astype(np.float32)
    a = np.asarray(fr).astype(np.float32) / 255
    a = (a - .5) * 1.06 + .5
    m = a.mean(2, keepdims=True)
    a = m + (a - m) * 1.10
    return Image.fromarray((np.clip(a, 0, 1) * _vig * 255).astype(np.uint8))
