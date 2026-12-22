"""Drawing in the manner of the painted pictures: brown ink line, watercolour inside. Everything is a function of time, so it turns and flows exactly."""
import functools, math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import scenes as sc
W, H, INK = 1280, 720, (52, 44, 42)
ease, camera, drift, sprite, fit, part, once = sc.ease, sc.camera, sc.drift, sc.sprite, sc.fit, sc.part, sc.once
PAPER = (250, 245, 230)

@once
def grain():
    import globe
    n = globe.noise(1280, 768, 64, 41) * .55 + globe.noise(1280, 768, 16, 42) * .3 + globe.noise(1280, 768, 8, 43) * .15
    return Image.fromarray(np.clip(255 - (n[:H, :W] * 40), 0, 255).astype("uint8"))
@once
def paper(c=PAPER):
    a = np.asarray(grain(), "float32")[..., None] / 255; return Image.fromarray((np.array(c) * (.86 + .15 * a)).clip(0, 255).astype("uint8")).convert("RGBA")

class Ink:
    """an antialiased layer; done() lays it on the picture with the watercolour grain"""
    def __init__(s, im, a=1.): s.im, s.a, s.k = im, a, 2; s.o = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.o)
    def p(s, pts): return [(x * 2, y * 2) for x, y in pts]
    def poly(s, pts, fill, line=INK, w=2.5):
        q = s.p(pts); s.d.polygon(q, fill=(*fill, 255) if fill else None)
        if line: s.d.line(q + [q[0], q[1]], fill=(*line, 255), width=round(w * 2), joint="curve")
        return s
    def line(s, pts, c=INK, w=2.5, a=255):
        q = s.p(pts); s.d.line(q, fill=(*c, a), width=round(w * 2), joint="curve"); r = w
        if w >= 12 and a == 255:
            for x, y in q[1:-1]: s.d.ellipse((x - r + 1, y - r + 1, x + r - 1, y + r - 1), fill=(*c, a))   # no seams in the bends of thick lines
        for x, y in (q[0], q[-1]): s.d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, a))
        return s
    def circle(s, x, y, r, fill, line=INK, w=2.5, ry=None):
        ry = ry or r; b = ((x - r) * 2, (y - ry) * 2, (x + r) * 2, (y + ry) * 2); s.d.ellipse(b, fill=(*fill, 255) if fill else None, outline=(*line, 255) if line else None, width=round(w * 2)); return s
    def box(s, x0, y0, x1, y1, fill, r=6, line=INK, w=2.5): s.d.rounded_rectangle((x0 * 2, y0 * 2, x1 * 2, y1 * 2), r * 2, fill=(*fill, 255) if fill else None, outline=(*line, 255) if line else None, width=round(w * 2)); return s
    def tube(s, pts, c, w, line=INK, lw=2.5): s.line(pts, line, w + lw * 2); s.line(pts, c, w); return s
    def arrow(s, pts, c, w=6, head=16):
        s.line(pts[:-1] + [pts[-1]], c, w); (x0, y0), (x1, y1) = pts[-2], pts[-1]; a = math.atan2(y1 - y0, x1 - x0)
        s.d.polygon(s.p([(x1 + math.cos(a) * head, y1 + math.sin(a) * head), (x1 + math.cos(a + 2.0) * head * .8, y1 + math.sin(a + 2.0) * head * .8), (x1 + math.cos(a - 2.0) * head * .8, y1 + math.sin(a - 2.0) * head * .8)]), fill=(*c, 255)); return s
    def gear(s, x, y, r, n, turn, c, mark=None):
        """n teeth, pitch radius r, turned by `turn` radians (clockwise on the screen)"""
        m = 2 * r / n; pts = []
        for i in range(n):
            for u, q in ((-.32, r - m * 1.15), (-.235, r), (-.125, r + m * .85), (.125, r + m * .85), (.235, r), (.32, r - m * 1.15)):
                a = turn + (i + u) * 2 * math.pi / n; pts.append((x + q * math.cos(a), y + q * math.sin(a)))
        s.poly(pts, c); dark = tuple(round(v * .80) for v in c); s.circle(x, y, r * .70, dark, w=2)
        for i in range(5):
            a = turn + i * 2 * math.pi / 5; b = a + .24; s.poly([(x + r * .16 * math.cos(a - .5), y + r * .16 * math.sin(a - .5)), (x + r * .72 * math.cos(a - .13), y + r * .72 * math.sin(a - .13)), (x + r * .72 * math.cos(a + .13), y + r * .72 * math.sin(a + .13)), (x + r * .16 * math.cos(a + .5), y + r * .16 * math.sin(a + .5))], c, line=None)
        s.circle(x, y, r * .22, c, w=2).circle(x, y, r * .08, (70, 60, 56), w=1.5)
        if mark: s.circle(x + r * .86 * math.cos(turn - math.pi / 2), y + r * .86 * math.sin(turn - math.pi / 2), max(6, r * .075), mark, w=2)
        return s
    def done(s):
        o = s.o.resize((W, H), Image.LANCZOS); rgb = ImageChops.multiply(o.convert("RGB"), Image.merge("RGB", [grain()] * 3)); a = o.getchannel("A")
        if s.a < 1: a = a.point(lambda v: v * s.a)
        s.im.paste(rgb, (0, 0), a); return s.im

@once
def hero(name, h):
    """a hero of the game, ready to stand in a picture"""
    p = os.path.abspath(f"{sc.HERE}/../../public/assets/heroes/{name}.webp"); return fit(Image.open(p).convert("RGBA").crop(Image.open(p).convert("RGBA").getbbox()), h)
@once
def world(name): return Image.open(os.path.abspath(f"{sc.HERE}/../../public/assets/worlds/{name}-land.webp")).convert("RGBA").resize((W, H), Image.LANCZOS)
def put(im, s, x, y, a=1., turn=0.):
    """sprite with its middle in x, y"""
    if turn: s = s.rotate(turn, Image.BICUBIC, expand=True)
    if a <= 0: return im
    if a < 1: s = s.copy(); s.putalpha(s.getchannel("A").point(lambda v: v * a))
    x, y = round(x - s.width / 2), round(y - s.height / 2); cx, cy = max(0, -x), max(0, -y)
    if cx < s.width and cy < s.height and x < im.width and y < im.height: im.alpha_composite(s.crop((cx, cy, s.width, s.height)), (max(0, x), max(0, y)))
    return im
def stand(im, s, x, foot, shade=.22): return sc.place(im, s, x, foot, shade)
def shadow(im, x, y, rx, ry=9, a=.25):
    o = Image.new("RGBA", im.size); ImageDraw.Draw(o).ellipse((x - rx, y - ry, x + rx, y + ry), fill=(50, 40, 30, round(255 * a))); im.alpha_composite(o.filter(ImageFilter.GaussianBlur(5))); return im
def glow(im, x, y, r, c=(255, 214, 120), a=1.):
    if a <= 0: return im
    m = Image.new("L", (W // 4, H // 4)); ImageDraw.Draw(m).ellipse(((x - r) / 4, (y - r) / 4, (x + r) / 4, (y + r) / 4), fill=round(235 * a)); im.paste(c, (0, 0), m.filter(ImageFilter.GaussianBlur(r / 9)).resize((W, H), Image.BICUBIC)); return im
def dim(im, k): return Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (18, 16, 26)), k).convert("RGBA")
def along(pts, u):
    """the point at part u (0..1) of a broken line"""
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; d = u * sum(L)
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l: return a[0] + (b[0] - a[0]) * d / l, a[1] + (b[1] - a[1]) * d / l
        d -= l
    return pts[-1]
def curve(pts, n=14):
    """a smooth line through the points"""
    q = [pts[0], *pts, pts[-1]]; o = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o + [pts[-1]]
def closed(pts, n=14):
    """a smooth closed outline"""
    m = len(pts); q = curve([pts[-2], pts[-1], *pts, pts[0], pts[1]], n); return q[2 * n:(m + 2) * n]
def cut(pts, u):
    """the first part u of a line"""
    if u >= 1: return pts
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; d = u * sum(L); o = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l: return o + [(a[0] + (b[0] - a[0]) * d / l, a[1] + (b[1] - a[1]) * d / l)]
        o.append(b); d -= l
    return o
