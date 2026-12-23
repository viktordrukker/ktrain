"""The world around the heroes: wind in the leaves and the grass, clouds and their shadows, dust, drops, a bird, falling leaves. Everything is slow and small."""
import functools, math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import globe
from kit import Ink, INK, ease
W, H = 1280, 720
def sway(im, f, step=40, box=(0, 0, W, H)):
    """bends the picture softly: f(x, y) tells where the grid point takes its colour from"""
    x0, y0, x1, y1 = box; mesh = []
    P = {(i, j): f(i, j) for i in range(x0, x1 + 1, step) for j in range(y0, y1 + 1, step)}
    for i in range(x0, x1, step):
        for j in range(y0, y1, step):
            q = []
            for a, b in ((i, j), (i, j + step), (i + step, j + step), (i + step, j)): u, v = P[a, b]; q += [min(W - 1, max(1, a + u)), min(H - 1, max(1, b + v))]
            mesh.append(((i - x0, j - y0, i - x0 + step, j - y0 + step), q))
    r = im.convert("RGB").transform((x1 - x0, y1 - y0), Image.MESH, mesh, Image.BICUBIC).convert("RGBA")
    if box == (0, 0, W, H): return r
    im.paste(r, (x0, y0)); return im
def grass(t, x, y, top=620, amp=5.):
    """the roots stand still, the tips bend"""
    k = min(1, max(0, (700 - y) / (700 - top))) if y > top else max(0, 1 - (top - y) / 40); return amp * k * (math.sin(t * 1.5 - x / 210) * .7 + .3 * math.sin(t * 2.6 - x / 90 + 1))
def trees(t, x, y, foot=500, amp=4.):
    k = max(0, min(1, (foot - y) / 420)) ** 1.2; return amp * k * (math.sin(t * .95 - x / 260) + .35 * math.sin(t * 2.1 - x / 70 - y / 90))
@functools.lru_cache(None)
def spots(seed=5): n = globe.noise(1280, 768, 256, seed) * .7 + globe.noise(1280, 768, 128, seed + 1) * .3; n = (n - n.min()) / (n.max() - n.min()); return np.concatenate([n, n[:, ::-1]], 1)[:H].astype("float32")
def shade(im, t, k=.10, speed=16, top=0):
    """shadows of clouds that pass over the land"""
    n = spots(); d = int(t * speed); f = t * speed - d; x = (np.arange(W + 1) + d) % n.shape[1]; q = n[:, x]; a = q[:, :-1] * (1 - f) + q[:, 1:] * f; m = np.clip((a - .45) * 3, 0, 1) * k
    if top: m = m * np.clip((np.arange(H)[:, None] - top) / 60, 0, 1)
    o = np.asarray(im.convert("RGB"), "float32") * (1 - m[..., None] * np.array([1, .95, .7], "float32")); return Image.fromarray((o + .5).astype("uint8")).convert("RGBA")
def puff(im, x, y, u, size=1., c=(176, 150, 116), n=6, seed=1, a=.55):
    """dust after the moment of touching; u is its age in seconds"""
    if not 0 < u < 1.3: return im
    q = u / 1.3; r = np.random.default_rng(seed); X, Y = int(170 * size) + 10, int(110 * size) + 10; o = Image.new("RGBA", (2 * X, 2 * Y), (*c, 0)); m = Image.new("L", o.size); d = ImageDraw.Draw(m)
    for i in range(n): s = -1 if i % 2 else 1; dx = s * (18 + 95 * (1 - (1 - q) ** 3) * (.5 + .5 * r.random())) * size; dy = -(8 + 46 * q * r.random()) * size; k = (8 + 22 * q ** .6 * (.6 + .5 * r.random())) * size; d.ellipse((X + dx - k, Y + dy - k * .8, X + dx + k, Y + dy + k * .8), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(5 * size + 1)).point(lambda v: v * a * (1 - q) ** 1.3); o.putalpha(m); x0, y0 = round(x - X), round(y - Y); cx, cy = max(0, -x0), max(0, -y0)
    if cx < o.width and cy < o.height and x0 < im.width and y0 < im.height: im.alpha_composite(o.crop((cx, cy, *o.size)), (max(0, x0), max(0, y0)))
    return im
def bird(k, x, y, s, t, c=(92, 84, 82), glide=False):
    """a small bird that flies to the right (s < 0: to the left); k is an Ink layer"""
    w = math.sin(t * 9) * (0.25 if glide else 1); f = 1 if s > 0 else -1; z = abs(s); P = lambda a, b: (x + a * z * f, y + b * z)
    k.poly([P(-15, 1), P(-4, -4), P(7, -4), P(12, -1), P(7, 4), P(-4, 4)], c, w=1.2); k.poly([P(-24, -3), P(-13, -1), P(-13, 2), P(-24, 4)], c, w=1.2); k.poly([P(12, -2), P(17, 0), P(12, 1)], (206, 150, 70), None)
    k.poly([P(5, -2), P(-3, -2), P(-9, -20 * w - 2), P(-3, -17 * w - 3)], tuple(int(v * .86) for v in c), w=1.2); return k
def leaves(k, t, n=5, seed=3, c=((172, 184, 96), (206, 176, 92), (150, 168, 92)), area=(0, 80, W, 640)):
    r = np.random.default_rng(seed); x0, y0, x1, y1 = area
    for i in range(n):
        v = 34 + 18 * r.random(); y = (r.random() * (y1 - y0) + t * v) % (y1 - y0) + y0; x = x0 + r.random() * (x1 - x0) + 34 * math.sin(t * 1.3 + i * 2) + t * 14; a = t * 1.7 + i * 1.9; s = 9 * (.8 + .4 * r.random()); u, w = math.cos(a), math.sin(a) * .55
        fade = min(1, (y - y0) / 40, (y1 - y) / 40)
        if fade > .3: k.poly([(x - s * u, y - s * w), (x - s * .3 * w, y + s * .55 * u), (x + s * u, y + s * w), (x + s * .3 * w, y - s * .55 * u)], c[i % 3], w=1)
    return k
def splash(k, x, y, u, s=1., c=(120, 150, 176)):
    """a drop breaks into two smaller ones; u from 0 to 1"""
    if 0 < u < 1:
        for d in (-1, 1): q = 9 * s * u; h = 26 * s * u * (1 - u); k.line([(x + d * q, y - h), (x + d * (q + 1.5), y - h - 3 * s * (1 - u))], c, 1.6 * s)
    return k
def moving_sky(plate, top=118):
    """splits a painted sky into its even colour and its clouds, so that the clouds can sail. Returns a function of time"""
    a = np.asarray(plate.convert("RGB"), "float32")[:top + 20]; row = np.median(a, 1, keepdims=True); row = np.array(Image.fromarray(row.repeat(8, 1).astype("uint8")).filter(ImageFilter.GaussianBlur(3)), "float32")[:, 4:5]; d = a - row; m = np.clip((top - np.arange(top + 20)) / 26, 0, 1)[:, None, None]; x = np.arange(W)
    def f(im, t, v=6.):
        s = (x - t * v); s = np.abs(s); i = np.floor(s).astype(int) % (W - 1); g = (s - np.floor(s))[None, :, None]; q = row + d[:, i] * (1 - g) + d[:, i + 1] * g; o = np.asarray(im.convert("RGB"), "float32")[:top + 20]; im.paste(Image.fromarray((o * (1 - m) + q * m).clip(0, 255).astype("uint8")), (0, 0)); return im
    return f
# ---------- one wind for the whole picture
def gust(t, x=0, late=0.):
    """the strength of the wind at the place x: a breath of air passes from the left to the right every 4 seconds, light things answer first (late in seconds)"""
    q = t - x / 900 - late; return .28 + .85 * max(0, math.sin(2 * math.pi * q / 4.1)) ** 2 + .10 * math.sin(q * 5.3) + .06 * math.sin(q * 8.1 + 1)
def blow(t, x, y, top=560, foot=720, amp=9.):
    """grass under the gust: roots stand, tips bend to the right"""
    k = min(1, max(0, (foot - y) / (foot - top))) if y > top else max(0, 1 - (top - y) / 40); return -amp * k * gust(t, x)
def follow(f, t, w=9., z=.32, span=1.8, n=70):
    """a light thing on a string: it chases f(t), comes late, swings over and calms down after it"""
    d = span / n; y, v = f(t - span), 0.
    for i in range(1, n + 1): v += (w * w * (f(t - span + i * d) - y) - 2 * z * w * v) * d; y += v * d
    return y
