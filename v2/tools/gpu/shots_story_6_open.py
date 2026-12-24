"""The opening of the sixth season (v2/STORY.md): dark roofs, Vega with a telescope, windows that light up in rows: by two, by three.
Pictures: the roofs of the films before; parts/vega-<mood> is the girl with the telescope."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import puppets, rig, crowd
import shots_story_1_open as op, shots_story_2_open as o2, shots_story_2_end as e2, shots_story_3_open as o3, shots_story_4_open as o4, shots_story_4_end as e4, shots_story_5_end as e5
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, T, R, S
F = "story-6-open/parts/"; HAZE = (74, 92, 146)
Paper, fog, crane, push, Cam = op.Paper, op.fog, op.crane, o3.push, op.Cam
NIGHT = np.array([.80, .83, 1.0])

def moonlit(im, before, c=NIGHT):
    """all that has been painted since `before` gets the light of the night"""
    a, b = [np.asarray(q.convert("RGB"), "float32") for q in (im, before)]; m = np.clip(np.abs(a - b).max(-1) / 24, 0, 1)[..., None]; return Image.fromarray((a * (1 - m + m * c)).clip(0, 255).astype("uint8")).convert("RGBA")
@once
def lights():
    """the same part of the city with the lamps on"""
    a = np.asarray(part("story-3-end/parts/roofs").convert("RGB").resize((W, H), Image.LANCZOS), "float32"); y, x = np.mgrid[0:H, 0:W]; w = np.clip((a[..., 0] - a[..., 2] - 20) / 60, 0, 1)[..., None] * (y > 292)[..., None]; return (a * (np.array([.80, .86, 1.0]) * (1 - w) + np.array([1.12, 1.06, .96]) * w)).clip(0, 255)[:, ::-1].copy()
def roofs(t, on=0., s=1.):
    """night over the roofs; on = how many windows have woken up, from the right to the left"""
    im = e5.night(t, s)
    if on > 0: x = np.mgrid[0:H, 0:W][1]; m = np.clip((on * 1.35 - (W - x) / W) / .3, 0, 1)[..., None]; a = np.asarray(im.convert("RGB"), "float32"); k = lights() - e5.dark(); im = Image.fromarray((a + k * m).clip(0, 255).astype("uint8")).convert("RGBA"); more(im, on, t)
    return im
MORE = [(285, 452, 13, 22), (378, 418, 10, 20), (396, 348, 9, 17), (421, 404, 8, 17), (450, 342, 8, 15), (447, 462, 8, 18), (482, 437, 7, 17), (455, 390, 7, 14), (479, 385, 6, 14), (505, 442, 6, 14), (518, 432, 5, 13), (700, 387, 7, 13), (717, 362, 6, 12), (738, 386, 7, 14), (797, 352, 8, 15), (870, 357, 6, 12), (608, 347, 6, 9), (588, 347, 5, 9), (640, 352, 4, 8), (655, 340, 4, 7), (680, 340, 4, 8), (560, 400, 5, 10)]
def more(im, on, t):
    """small windows far and near light up one after another"""
    for i, (x, y, w, h) in enumerate(MORE):
        a = min(1, max(0, (on * 1.3 - x / 900 - .10 * math.sin(i * 5.1)) / .12)); x = W - x
        if a > 0: glow(im, x, y, 26 + h, (255, 190, 96), .42 * a); L = Image.new("RGBA", (W, H)) if a < 1 else im; k = Paper(L); k.poly([(x - w / 2, y - h / 2 + 1), (x + w / 2, y - h / 2 - 1), (x + w / 2, y + h / 2 - 1), (x - w / 2, y + h / 2 + 1)], (255, 214, 130), None); k.line([(x, y - h / 2), (x, y + h / 2)], (150, 104, 84), 1.4); k.done(); a < 1 and (L.putalpha(L.getchannel("A").point(lambda v: int(v * a))), im.alpha_composite(L))
    return im
def vega(im, x, foot, h, t, moods, lids=(), wind=1.3, sway=1., flip=False, lift=0.):
    """the girl with the telescope; lift = she raises the telescope a little"""
    mv = (lambda X, Y: (np.zeros_like(X), -lift * 14 * crowd.spot(X, Y, 480, 210, 150))) if lift else None; shadow(im, x + (30 if flip else -30) * h / 900, foot - 4, h * .16, 9, .32); return crowd.group(im, F + "vega", (), x, foot, h, t, [moods], [lids], wind=wind, sway=sway, move=mv, flip=flip)
def lantern(im, x, foot, h, t):
    lx, ly = o2.lamp_at(x, foot, h, .03 * math.sin(t * 1.5)); glow(im, lx, ly, h * .55, (255, 206, 130), .13); return lx, ly

# ---------- 1: dark roofs
def s_dark(t):
    """the girls come over the ridge with one lantern; there is no other light"""
    im = roofs(t); w = key(t, (.2, 0), (3.6, 1)); glow(im, 350 + 330 * w, 560, 330, (255, 206, 130), .30); was = im.copy(); st = 7 * w; on = t < 3.6; x = 210 + 330 * w; b = lambda p: 5 * abs(math.sin(math.pi * (st + p))) * on; see = key(t, (3.8, 0), (4.2, 1)); s2 = key(t, (5.4, 0), (5.8, 1)); rx = x + 190
    o4.girl(im, x, 706 - 20 * w - b(0), 460, t, step=st if on else 0, stride=.6 * on, pose={"_look": (.8 - 1.5 * see + 1.4 * s2, .05), "_turn": .7 - 1.4 * see + 1.3 * s2, "_flat": .7, "_oh": .5 * key(t, (4.2, 0), (4.6, 1), (5.4, 1), (5.7, 0)), "_lid": blink(t, 1.4, 3.85, 5.45, 6.9), "_hair": -4 * (1 - w), "_tail": -7 * (1 - w)}); o4.runa(im, rx, 700 - 20 * w - b(.6), 440, t, look=(.9 - 1.6 * s2, .0), lid=blink(t, 2.0, 4.6, 5.5), wind=.7, swing=.08 * math.sin(math.pi * st) * on, light=1.); im = moonlit(im, was, NIGHT * .86); lx, ly = lantern(im, rx, 700 - 20 * w, 440, t); glow(im, lx, ly, 46, (255, 226, 150), .5); return push(im, t, .2, 7.2, 1.0, 1.09, .5, .75)

# ---------- 2: Vega
def s_vega(t):
    """a girl in a dark cloak stands on the ridge, she looks through the telescope and then turns to the guests"""
    im = roofs(t + 9); glow(im, 1510 - 420 * key(t, (.8, 0), (3.2, 1)), 550, 330, (255, 206, 130), .30); was = im.copy(); vega(im, 420, 690, 560, t, [(0, "think"), (3.4, "calm"), (4.2, "happy")], (1.5, 5.8), lift=.5 + .5 * math.sin(t * .9) - .5 * key(t, (3.2, 0), (4.0, 1))); w = key(t, (.8, 0), (3.2, 1)); st = 5 * w; on = .8 < t < 3.2; b = 5 * abs(math.sin(math.pi * st)) * on; hi = key(t, (4.3, 0), (4.8, 1), (6.4, 1), (7.0, 0)); X = 1360 - 420 * w; r0 = np.array(puppets.hands(X, 690, 470, -1)); tip = np.array([X - 128 + 12 * math.sin(t * 7) * hi, 404.])
    o4.girl(im, X, 690 - b, 470, t, step=st if on else 0, stride=.6 * on, left=tuple(r0 + (tip - r0) * hi) if hi > .02 else None, pose={"_look": (-.9, -.05), "_turn": -.8, "_open": .7 * key(t, (4.2, 0), (4.6, 1)), "_lid": blink(t, 1.7, 3.9, 6.2), "_hair": 4 * (1 - w), "_tail": 7 * (1 - w)}); rx = 1560 - 420 * w; o4.runa(im, rx, 688 - b * .8, 450, t, look=(-.95, .0), lid=blink(t, 2.3, 4.7, 7.0), smile=key(t, (4.4, 0), (5.0, 1)), light=1., wind=.7); im = moonlit(im, was, NIGHT * .92); lx, ly = lantern(im, rx, 688, 450, t); glow(im, lx, ly, 46, (255, 226, 150), .5); return push(im, t, .2, 7.6, 1.0, 1.06, .4, .5)

# ---------- 3, 4: windows in rows
@once
def bricks(w, h, c, seed):
    im = Image.new("RGB", (w, h), c); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); ln = tuple(int(v * .82) for v in c)
    for j in range(h // 22 + 1):
        for i in range(-1, w // 46 + 1): x = i * 46 + 23 * (j % 2); f = r.uniform(.93, 1.06); d.rectangle((x + 1, j * 22 + 1, x + 44, j * 22 + 20), fill=tuple(int(v * f) for v in c)) if r.random() < .8 else None; d.line([(x, j * 22), (x, j * 22 + 22)], fill=ln, width=2)
        d.line([(0, j * 22), (w, j * 22)], fill=ln, width=2)
    return o3.grain(im.convert("RGBA").resize((W, H)), Image.new("RGBA", (W, H)), .12).resize((w, h))
def pane(im, x, y, w, h, lit, t, i):
    """a window: dark glass, or a warm room with a curtain, a flower or a cat"""
    if lit > 0: glow(im, x, y, h * .95, (255, 196, 104), .40 * lit)
    k = Paper(im); g = lambda u, v: (x + u * w / 2, y + v * h / 2); f = 1 + .02 * math.sin(t * 3 + i); c = tuple(int(a + (b - a) * lit) for a, b in zip((44, 56, 96), (255, 216 * f, 138))); k.poly([g(-1.16, -1.12), g(1.16, -1.12), g(1.16, 1.12), g(-1.16, 1.12)], (142, 112, 104), w=2.6); k.poly([g(-1, -1), g(1, -1), g(1, 1), g(-1, 1)], c, w=2.2)
    if lit > .3:
        cu = tuple(int(a + (b - a) * lit) for a, b in zip((60, 66, 100), ((236, 150, 110), (232, 188, 120), (198, 160, 168))[i % 3])); [k.poly([g(d, -1), g(d * .45, -1), g(d * .62, 0), g(d * .8, .5), g(d, .55)], cu, None) for d in (-1, 1)]; sh = (128, 84, 76)
        if i % 4 == 1: k.poly([g(-.34, 1), g(-.40, .5), g(-.30, .22), g(-.34, -.06), g(-.20, .06), g(-.06, .06), g(.06, -.06), g(.04, .24), g(.22, .5), g(.30, 1)], sh, None); k.line([g(.18, .92), g(.42, .92), g(.56, .74), g(.56 + .06 * math.sin(t * 2), .40)], sh, 6)
        elif i % 4 == 3: k.poly([g(-.22, 1), g(-.28, .6), g(.28, .6), g(.22, 1)], (186, 104, 76), None); [k.line([g(0, .6), g(u, .2), g(u * 1.6, -.05 + .03 * math.sin(t + u * 9))], (112, 136, 84), 5) for u in (-.24, 0, .24)]; [k.circle(*g(u * 1.6, -.08), 6, (236, 120, 96), None) for u in (-.24, 0, .24)]
    k.line([g(0, -1), g(0, 1)], (142, 112, 104), 5); k.line([g(-1, -.1), g(1, -.1)], (142, 112, 104), 5); k.poly([g(-1.3, 1.1), g(1.3, 1.1), g(1.3, 1.26), g(-1.3, 1.26)], (164, 134, 122), w=2.2); k.done(); return im
def house(im, x, top, w, cols, rows, lits, t, c=(116, 90, 108), roof=(82, 62, 88), seed=1, size=(84, 104), gap=(150, 150), first=110):
    """a high house in front of us; lits[row][col] 0..1; the crane and the stars are behind"""
    k = Paper(im); k.poly([(x - w / 2 - 36, top + 8), (x - w / 2 + 60, top - 150), (x + w / 2 - 60, top - 150), (x + w / 2 + 36, top + 8)], roof, w=3); [k.line([(x - w / 2 + 50 - 80 * v, top - 134 + 134 * v), (x + w / 2 - 50 + 80 * v, top - 134 + 134 * v)], tuple(int(q * .8) for q in roof), 2.4) for v in (.18, .38, .58, .78)]; k.done(); w0 = int(w); im.alpha_composite(bricks(w0, H + 40, c, seed).crop((0, 0, w0, max(1, H - int(top)))), (int(x - w / 2), int(top))); k = Paper(im); k.line([(x - w / 2, top), (x - w / 2, H)], INK, 3); k.line([(x + w / 2, top), (x + w / 2, H)], INK, 3); k.poly([(x - w / 2 - 38, top - 4), (x + w / 2 + 38, top - 4), (x + w / 2 + 38, top + 16), (x - w / 2 - 38, top + 16)], (134, 108, 122), w=2.6); k.done()
    for j in range(rows):
        for i in range(cols): pane(im, x + (i - (cols - 1) / 2) * gap[0], top + first + j * gap[1], *size, lits[j][i], t, i + j * cols + seed)
    return im
def back(t, dx=0.): im = roofs(t).resize((W, H), Image.BICUBIC, box=(200 + dx, 0, 1064 + dx, 486)).filter(ImageFilter.GaussianBlur(3)).convert("RGBA"); return im
def rows_(t, cols, rows, t0, dt, d=.32): return [[key(t, (t0 + j * dt + i * d, 0), (t0 + j * dt + i * d + .4, 1)) for i in range(cols)] for j in range(rows)]
def s_two(t):
    """a high narrow house: a window and one more, below again two, and again two"""
    im = back(t + 4); L = rows_(t, 2, 3, 1.5, 1.45); house(im, 640, 150, 400, 2, 3, L, t, seed=2, size=(98, 112), gap=(176, 168), first=118); a = t / 7.5; crane(im, 150 + 170 * a + 20 * math.sin(t), 300 - 40 * a + 12 * math.sin(t * 1.9), 104, t, -.05, 2.3); f = sum(map(sum, L)) / 6; glow(im, 640, 420, 620, (255, 196, 110), .07 * f); return push(im, t, .2, 7.2, 1.08, 1.0, .5, .3)
def s_three(t):
    """a wide house: three windows in a row, and three more, and three more; Aya counts them with her hand"""
    im = back(t + 20, 60); L = rows_(t, 3, 3, 1.3, 1.75, .42); house(im, 880, 128, 560, 3, 3, L, t, c=(104, 96, 126), roof=(70, 66, 100), seed=5, size=(98, 112), gap=(170, 172), first=118); f = sum(map(sum, L)) / 9; glow(im, 880, 420, 700, (255, 196, 110), .07 * f); was = im.copy(); cam = Cam(640, 360, 1.); X = 300; up = key(t, (.9, 0), (1.5, 1), (6.4, 1), (7.1, 0)); r0 = np.array([X + 116., 700]); n = min(2, max(0, int((t - 1.3) / 1.75))); u = key(t - 1.3 - 1.75 * n, (0, 0), (1.3, 1)); prev = n - 1 if n else 0; mv = key(t - 1.3 - 1.75 * n, (-.0, 0), (.35, 1)); y = 418 + 34 * (prev + (n - prev) * mv); tip = np.array([X + 262 + 26 * u, y + 5 * math.sin(t * 5)]); joy = key(t, (6.2, 0), (6.7, 1)); say = abs(math.sin((t - 1.3) * 3.6)) * key(t, (1.3, 0), (1.5, 1), (6.0, 1), (6.2, 0))
    op.aya(im, cam, t, x=X, foot=1064, right=tuple(r0 + (tip - r0) * up) if up > .02 else None, pose={"_look": (.9 - .7 * key(t, (7.0, 0), (7.3, 1)), -.55 + .3 * n * (1 - joy) + .4 * joy), "_turn": .8 - .6 * joy, "_open": max(.5 * say, .75 * joy), "_lid": blink(t, .7, 2.95, 4.75, 7.05), "head": .03 * math.sin(t * 1.2), "_hair": 4 * gust(t, 300, .1), "_tail": 6 * gust(t, 300, .2)}); im = moonlit(im, was, NIGHT * .90 + np.array([.12, .08, -.02]) * f); return push(im, t, .2, 8.2, 1.0, 1.04, .6, .5)

# ---------- 5: the city is awake
def s_city(t):
    """light runs over the city from window to window; Vega, Aya and Runa are glad"""
    on = key(t, (.8, 0), (4.4, 1)); im = roofs(t + 30, on); glow(im, 750, 560, 320, (255, 206, 130), .28); was = im.copy(); j = key(t, (2.4, 0), (3.0, 1)); hop = 5 * abs(math.sin(t * 4)) * key(t, (2.6, 0), (3, 1), (4.8, 1), (5.2, 0)); vega(im, 300, 700, 520, t, [(0, "calm"), (1.8, "happy"), (3.0, "cheer"), (5.2, "happy")], (.9, 5.9)); o4.girl(im, 610, 702 - hop, 450, t, pose={"_look": (.75, -.25), "_turn": .7, "_open": .8 * j, "_oh": .7 * key(t, (1.0, 0), (1.4, 1), (2.3, 1), (2.6, 0)), "_lid": blink(t, .8, 3.3, 5.6), "_hair": 3 * math.sin(t * 4) * (hop > .1)}); o4.runa(im, 800, 698, 430, t, look=(.8, -.2), lid=blink(t, 1.6, 4.1, 6.2), smile=j, light=1., wind=.7); im = moonlit(im, was, NIGHT * .90 + np.array([.14, .08, -.03]) * on); lx, ly = lantern(im, 800, 698, 430, t); glow(im, lx, ly, 44, (255, 226, 150), .4); a = t / 7; crane(im, 960 + 160 * a, 210 - 60 * a + 10 * math.sin(t * 2), 90, t, -.05, 2.4); return push(im, t, .2, 6.8, 1.10, 1.0, .5, .7)

SHOTS = op.veiled("story-6-open", dict(dark=s_dark, vega=s_vega, two=s_two, three=s_three, city=s_city), HAZE)
POSTER = {"story-6-open": "three"}
AI = {}
