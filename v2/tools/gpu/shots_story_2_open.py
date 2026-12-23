"""The opening of the second season (v2/STORY.md): the snowstorm on the pass, Runa and her lantern, one scarf for two, the organ of ice.
Pictures in parts/: runa-* is the painted girl of the game with her faces. The pass, the hopping Aya and the crane come from the first season.
The letters on the keys look the same in the Russian, the English and the Uzbek alphabet."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import alive, rig, puppets
import shots_story_1_open as op, shots_story_1_end as en
from alive import gust, follow
from kit import Ink, INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, lay, pre, shape, T, R, S
F = "story-2-open/parts/"
Paper, fog, crane, strip, spring, Cam = op.Paper, op.fog, op.crane, op.strip, op.spring, op.Cam
STORM = (164, 180, 214)

# ---------- Runa: one painting, taken apart
RW, RH = 375, 900
LAMP = [(0, 240), (52, 240), (60, 312), (84, 312), (112, 322), (121, 314), (133, 330), (134, 396), (108, 399), (104, 414), (111, 500), (117, 518), (54, 540), (0, 530)]
ARM = [(300, 246), (322, 262), (322, 440), (312, 458), (306, 520), (296, 524), (294, 548), (254, 554), (240, 520), (229, 506), (240, 452), (252, 400), (256, 340), (249, 300), (262, 262)]
PAW = [(241, 449), (314, 461), (307, 518), (296, 522), (294, 547), (256, 552), (240, 518), (229, 505)]
COAT = (54, 92, 98)
UPPER = [(100, 0), (345, 0), (345, 230), (329, 262), (318, 276), (302, 238), (262, 237), (215, 262), (180, 275), (150, 268), (131, 250), (100, 200)]
class Doll: pass
@once
def doll():
    """all pieces of Runa: with the lantern lit and dark, without arms, her faces, her hand"""
    d = Doll(); n = (RW, RH); d.face = {m: pre(part(F + "runa-" + m)) for m in ("calm", "calm-half", "calm-shut", "happy")}; a = d.face["calm"]; y, x = np.mgrid[0:RH, 0:RW].astype("float32")
    # the light of the flame on the coat goes away with the flame
    lum = a[..., :3].mean(-1); m = np.exp(-((x - 118) / 90) ** 2 - ((y - 445) / 150) ** 2) * (y > 300) * (a[..., 3] > .5); cloth = np.clip((a[..., 1] - a[..., 0] * .835) * 22, 0, 1) * np.clip((lum - .10) * 8, 0, 1) * (x > 84); cloth = np.maximum(cloth, (x > 84) * (x < 142) * (y > 405) * (y < 560) * np.clip((lum - .16) * 8, 0, 1)); c = np.array([.20, .37, .40], "float32"); low = np.minimum(lum, .30 + (lum - .30) * .12); q = low[..., None] * c / c.mean(); k = (np.minimum(1, m * 2.6) * cloth)[..., None]
    off = a.copy(); off[..., :3] = a[..., :3] * (1 - k) + q * k
    glass = np.maximum(shape(n, [(20, 422), (44, 425), (46, 513), (26, 505)], .8), shape(n, [(52, 426), (98, 418), (101, 505), (58, 515)], .8)); g = np.minimum(lum, .62) ** 1.15 * .62; warm = np.clip((a[..., 0] - a[..., 2]) * 4, 0, 1); g = g * (1 - warm) + (.27 + .05 * ndimage.gaussian_filter(lum, 3)) * warm; q = g[..., None] * np.array([.86, 1.0, 1.18], "float32"); off[..., :3] = off[..., :3] * (1 - glass[..., None]) + q * glass[..., None]; d.on, d.off = a, off
    ml = shape(n, LAMP, .7); d.lamp = {k: v * ml[..., None] for k, v in (("on", a), ("off", off))}
    def bare(b, right):
        """the coat without the arm that holds the lantern; right=True: without the other arm too"""
        o = b * (1 - ndimage.grey_dilation(ml, 5))[..., None]; edge = [(141, 262), (136, 300), (134, 340), (131, 396), (113, 440), (103, 500), (94, 556)]; o = o * (1 - shape(n, [*edge[:-1], (0, 500), (0, 262)], .4))[..., None]; hole = shape(n, [*edge, (150, 556), (150, 262)], .5) * (ndimage.grey_dilation(ml, 9) > .02); o = fill(o, hole); o = line(o, edge)
        if right:
            e2 = [(296, 250), (308, 300), (314, 400), (326, 446), (334, 500), (344, 560)]; mr = ndimage.grey_dilation(shape(n, ARM, .5), 5); keep = shape(n, [(334, 440), (375, 440), (375, 600), (352, 600)], .5); o = o * (1 - mr * (1 - keep))[..., None]; hole = shape(n, [(225, 250), *e2, (225, 560)], .5) * (ndimage.grey_dilation(mr, 5) > .02); o = fill(o, hole); o = line(o, e2)
        return o
    def fill(o, hole):
        g = np.random.default_rng(4).normal(0, 1, (RH, RW)); c = np.array(COAT, "float32") / 255 * (1.06 - .22 * np.clip((y - 260) / 300, 0, 1))[..., None] * (1 + .055 * ndimage.gaussian_filter(g, .7)[..., None]); h = (hole * (1 - o[..., 3]))[..., None]; return o + np.dstack([c, np.ones((RH, RW))]).astype("float32") * h
    def line(o, pts):
        im = Image.new("L", (RW * 3, RH * 3)); ImageDraw.Draw(im).line([(u * 3, v * 3) for u, v in pts], fill=255, width=8, joint="curve"); m = np.asarray(im.resize(n, Image.BOX), "float32")[..., None] / 255; return o * (1 - m) + np.array([.10, .11, .12, 1], "float32") * m
    d.body = {"on": bare(a, False), "off": bare(off, False), "none": bare(off, True)}; pw = off * shape(n, PAW, .6)[..., None]; d.paw = {1: pw, -1: pw[:, ::-1].copy()}; return d
SK = np.array([.70, .47, .33, 1], "float32")
IR = (((174.5, 126), (10, 14.5), (169.5, 126.5), (15, 13.5)), ((238, 116.5), (12.5, 15), (234.5, 117), (16.5, 14)))
def expr(a, look, lid, smile, oh, flat):
    """the painted face: look moves the irises, lid closes the eyes, smile 0..1 mixes the painted happy mouth, oh = a round mouth"""
    d = doll(); y, x = np.mgrid[0:210, 0:RW].astype("float32"); o = a[:210].copy(); base = d.face["calm"][:210]
    if lid > .22: f = d.face["calm-shut" if lid > .74 else "calm-half"][:210]; m = np.clip(1.5 - np.maximum(np.abs(x - 205) / 62, np.abs(y - 118) / 34) * 1.25, 0, 1)[..., None]; o = o * (1 - m) + f * m
    elif abs(look[0]) + abs(look[1]) > .02:
        for (cx, cy), (rx, ry), (ex, ey), (wx, wy) in IR:
            m = np.clip((1 - np.hypot((x - cx) / rx, (y - cy) / ry)) * 5, 0, 1); lash = np.clip((ey - wy * .62 - y) / 2 + .5, 0, 1); m = m * (1 - lash); iris = base * m[..., None]; w = np.array([.95, .95, .96, 1], "float32"); o = o * (1 - m[..., None]) + w * m[..., None]; mv = rig.warp(iris, look[0] * 7.5, look[1] * 4); cl = np.clip((1.02 - np.hypot((x - ex) / wx, (y - ey) / wy)) * 6, 0, 1) * (1 - lash); o = mv * cl[..., None] + o * (1 - mv[..., 3:] * cl[..., None])
    mm = np.clip(1.6 - np.maximum(np.abs(x - 209) / 26, np.abs(y - 163) / 14) * 1.3, 0, 1)[..., None]
    if smile > .01 and oh < .05: o = o * (1 - mm * smile) + d.face["happy"][:210] * mm * smile
    if oh > .05 or flat > .05:
        near = ndimage.gaussian_filter(np.where((base[..., :3].max(-1) > .5)[..., None] & (np.abs(x - 209) < 34)[..., None] & (np.abs(y - 160) < 20)[..., None], base, 0), (4, 7, 0)); near = near / np.maximum(near[..., 3:], 1e-3); m = mm * min(1, 6 * max(oh, flat)); o = o * (1 - m) + near * m; im, dr, k = puppets.dab((RW, 210)); P = lambda u, v: (u * k, v * k)
        if oh > .05: r = 3.4 + 2.2 * oh; dr.ellipse([*P(203 - r * .8, 164 - r), *P(203 + r * .8, 164 + r)], fill=(140, 62, 56, 255), outline=(44, 32, 34, 255), width=round(1.9 * k))
        else: dr.line([P(195 + 26 * i / 12, 165 - 3.4 * i / 12 + (1 - flat) * 3 * math.sin(math.pi * i / 12)) for i in range(13)], fill=(44, 32, 34, 255), width=round(2.2 * k), joint="curve")
        puppets.over(o, puppets.shrink(im, k))
    r = a.copy(); r[:210] = o; return r
def put(im, a, M):
    z = abs(np.linalg.det(M[:2, :2])) ** .5; p = rig.Part(a, (0, 0)); k, q = p.level(z, p.a); return lay(im, q, M @ T(p.x, p.y) @ S(1 / k, 1 / k))
def sleeve(im, M, side, to, out=1.):
    """a bent sleeve of her coat with the painted cuff and hand; to = where the hand is (a point of the frame)"""
    z = abs(np.linalg.det(M[:2, :2])) ** .5; A = np.array(rig.at(M, (292, 290) if side > 0 else (152, 290))); G = np.array(to, float); D = G - A; L = np.hypot(*D); l = min(134 * z, max(L * .5 * 1.13, 60 * z)); L_ = min(L, 2 * l - 1); u = D / max(1e-6, L); q_ = min(1, max(0, (abs(u[0]) - .25) / .35)); nrm = np.array([-u[1], u[0]]) * (-side * out) * (1 - 2 * q_ * q_ * (3 - 2 * q_)); hgt = math.sqrt(max(0, l * l - L_ * L_ / 4)); E = A + u * L_ / 2 + nrm * min(hgt, 74 * z) * min(1, L / (125 * z)) ** 2; G = A + u * L_
    v = G - E; ang = math.atan2(v[1], v[0]); Hn = (266, 540) if side > 0 else (RW - 1 - 266, 540); Wr = (277, 462) if side > 0 else (RW - 1 - 277, 462); a0 = math.atan2(Hn[1] - Wr[1], Hn[0] - Wr[0]); N = T(*G) @ R(ang - a0) @ S(z, z) @ T(-Hn[0], -Hn[1]); w = np.array(rig.at(N, Wr)); c = E + (E - (A + w) / 2) * .35; us = np.linspace(0, 1, 30); q = [(1 - s) ** 2 * A + 2 * s * (1 - s) * c + s * s * w for s in us]; wd = [np.interp(s, (0, .25, .6, 1), (27, 32, 32, 34)) * z for s in us]
    k = Paper(im); c1, c2 = COAT, tuple(int(v * .80) for v in COAT)
    for col, e in ((INK, 1.6 * z + .4), (c1, -1.2 * z)):
        s0 = 6 if col == INK else 0
        for p, g in zip(q[s0:], wd[s0:]): k.circle(*p, g + e, col, None)
        for p0, p1, g0, g1 in zip(q, q[1:], wd, wd[1:]): t_ = (p1 - p0) / max(1e-6, np.hypot(*(p1 - p0))); m = np.array([-t_[1], t_[0]]); k.poly([p0 + m * (g0 + e), p1 + m * (g1 + e), p1 - m * (g1 + e), p0 - m * (g0 + e)], col, None)
    for i in (13, 17): t_ = q[i + 1] - q[i]; t_ = t_ / np.hypot(*t_); m = np.array([-t_[1], t_[0]]) * (1 if c[0] < (A[0] + w[0]) / 2 else -1); k.line([q[i] + m * wd[i] * .95, q[i] + m * wd[i] * .45 + t_ * 6 * z], c2, 2.2 * z)
    k.done(); return put(im, doll().paw[side], N)
def runa(im, x, foot, h, t, light=0., lamp=True, look=(0, 0), lid=0., smile=0., oh=0., flat=0., turn=0., nod=0., lean=0., swing=0., left=None, right=None, wind=1., over=True, only=None, top=False):
    """light = the flame 0..1; lamp=False: she has put the lantern down, her hands go to the points left and right. only='arms' draws just the sleeves"""
    d = doll(); z = h / RH; M = T(x, foot) @ R(lean) @ S(z, z) @ T(-212, -RH); y, xx = np.mgrid[0:RH, 0:RW].astype("float32")
    if only != "arms":
        b = d.body["none"] if not lamp else d.body["off"] * (1 - light) + d.body["on"] * light if light > 0 else d.body["off"]; b = expr(b, look, lid, smile, oh, flat); g1, g2 = (alive.gust(t, x, .1) - .35) * wind, (alive.gust(t, x, .35) - .35) * wind
        if abs(turn) + abs(nod) > .02: e = np.exp(-((xx - 205) / 52) ** 2 - ((y - 130) / 50) ** 2); b = rig.warp(b, 8 * turn * e, 6 * nod * e)
        up = np.clip((200 - y) / 190, 0, 1); tip = np.clip((y - 90) / 100, 0, 1) * np.clip((205 - y) / 25, 0, 1) * np.clip((np.abs(xx - 212) - 58) / 34, 0, 1); hem = np.clip((y - 430) / 250, 0, 1) ** 1.6 * np.clip((708 - y) / 26, 0, 1) * np.clip((xx - 60) / 90, 0, 1); b = rig.warp(b, 5 * turn * up + 3 * math.sin(t * .9) * up + 9 * g1 * tip + 11 * g2 * hem, -1.6 * math.sin(t * 1.8) * np.clip((680 - y) / 480, 0, 1)); b = b * shape((RW, RH), UPPER, .8)[..., None] if top else b; put(im, b, M)
        if lamp: q = d.lamp["off"] * (1 - light) + d.lamp["on"] * light if light > 0 else d.lamp["off"]; put(im, q, M @ T(132, 356) @ R(swing) @ T(-132, -356))
    if not lamp and over: [sleeve(im, M, s, p) for s, p in ((-1, left), (1, right)) if p]
    return im
def lamp_at(x, foot, h, swing=0., lean=0.): z = h / RH; return rig.at(T(x, foot) @ R(lean) @ S(z, z) @ T(-212, -RH) @ T(132, 356) @ R(swing) @ T(-132, -356), (70, 468))

# ---------- the pass
def grade(im, c): return Image.fromarray((np.asarray(im.convert("RGB"), "float32") * np.asarray(c, "float32")).clip(0, 255).astype("uint8")).convert("RGBA")
def behind(box, c):
    """a piece of the painted night, made lighter so that it is right after the grade c"""
    return grade(en.night().resize((W, H), Image.BICUBIC, box=box), 1 / np.asarray(c, "float32"))
def storm(im, t, k): en.snowing(im, t * 1.5, .95 * k); return en.snowing(im, t * 1.75 + 41, .8 * k)

# ---------- 1: down to the light
SX = [300, 520, 745, 970]; GO = [1.2, 2.75, 4.3]
def slope(x): return 446 + .150 * x + 10 * math.sin(x / 210) + 5 * math.sin(x / 83 + 1)
def sink(u): return 0 if u < 0 else 11 * (1 - math.exp(-u / .06))
def ground1(i, t): return slope(SX[i]) + 3 + (sink(t - GO[i - 1] - en.AIR) if i else 11)
@once
def walker(): return en.Run([(GO[i], SX[i], SX[i + 1]) for i in range(3)], .30, ground1)
def drift(im, f, seed=1, c0=(226, 234, 250), c1=(150, 172, 214), deep=330):
    """a snowy ground: its top is the line f(x), below it slowly turns blue"""
    ys = np.array([f(x) for x in range(W)], "float32"); y = np.mgrid[0:H, 0:W][0]; d = y - ys[None]; m = np.clip(d + .5, 0, 1); near = np.clip(d, 0, 99); d = y - ndimage.gaussian_filter1d(ys, 150, mode="nearest")[None]; n = op.tile(3 + seed); n = np.asarray(Image.fromarray(n[:180, :320]).resize((W, H), Image.BICUBIC)); q = np.clip(d / deep + .22 * (n - .5), 0, 1)[..., None]; c = np.array(c0, "float32") * (1 - q) + np.array(c1, "float32") * q; c = c + (np.exp(-near / 5) * 12)[..., None]; o = np.asarray(im.convert("RGB"), "float32"); m = m[..., None]; return Image.fromarray((o * (1 - m) + c * m).clip(0, 255).astype("uint8")).convert("RGBA")
def s_pass(t):
    """Aya and the crane come down through the snowstorm to a small light; the wind fills her tracks with snow"""
    C = np.array([.74, .76, .92]); r = walker(); u = key(t, (.9, 0), (6.2, 1)); cam = 400 * u; dn = 48 * u; im = behind((250 + 90 * u, 60 + 30 * u, 1690 + 90 * u, 870 + 30 * u), C); im = fog(im, t * 1.6 + 5, .66, c=(196, 210, 240), v=110)
    lx, ly = 1010 - 40 * u, 556 - 30 * u; fl = (.84 + .10 * math.sin(t * 6.1) + .06 * math.sin(t * 9.4)) * (.75 + .25 * math.sin(t * 1.3)); far = en.girl() * np.array([.52, .60, .78, 1.]); s = .100; lay(im, (far * .92).astype("float32"), T(lx - 190 * s, ly - 880 * s) @ S(s, s)); hx, hy = lx - 22, ly - 50; k = Paper(im, .92); k.line([(lx - 7, ly - 52), (lx - 15, ly - 47), (hx, hy)], (40, 60, 80), 4.6); k.done(); glow(im, hx, hy + 12, 118, (255, 212, 138), .42 * fl); glow(im, hx, hy + 12, 40, (255, 224, 156), .85 * fl); k = Paper(im); k.box(hx - 4.5, hy + 5, hx + 4.5, hy + 19, (255, 242, 196), 2, (96, 70, 48), 1.4); k.done()
    en.snowing(im, t * 1.4 + 11, .7); im = drift(im, lambda x: slope(x + cam) - dn)
    for i in range(4):                                                               # the tracks: the wind fills them
        a = GO[i - 1] + en.AIR if i else -9; b = GO[i] if i < 3 else 99
        if t < b: continue
        q = 1 - ease(t, b + .5, b + 3.2)
        for dx in (-13, 11):
            if q > .02: X, Y = SX[i] + dx - cam, slope(SX[i]) + 13 - dn + (3 if dx > 0 else 0); o = Image.new("RGBA", (W, H), (96, 118, 170, 0)); e = ImageDraw.Draw(o); e.ellipse((X - 13, Y - 4.6 * q, X + 13, Y + 4.6 * q), fill=(98, 122, 176, round(215 * q))); im.alpha_composite(o.filter(ImageFilter.GaussianBlur(1.1)))
    x, y = r.at(t); L = Image.new("RGBA", (W, H)); base = im.copy(); r_ = im
    if not r.fly(t): shadow(im, x + 6 - cam, y - dn - 1, 38, 6, .22)
    big = Image.new("RGBA", (W, H)); im = shift_draw(im, r, t, cam, dn); n = r.pose(t)
    if not r.fly(t):                                                                  # the boots stand in the snow
        X = round(x - cam); q = drift(Image.new("RGBA", (W, H)), lambda v: slope(v + cam) - dn); m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse((X - 46, y - dn - 9, X + 50, y - dn + 22), fill=255); im.paste(q, (0, 0), m.filter(ImageFilter.GaussianBlur(2.5)))
    for i in range(3): im = alive.puff(im, SX[i + 1] - cam, slope(SX[i + 1]) - dn + 4, t - GO[i] - en.AIR - .03, .62, (240, 245, 255), 6, 5 + i, .95)
    c = lambda s: r.at(s)[0]; cx = follow(c, t, 3.2, .8) + 178 + 16 * math.sin(t * 1.1) - cam; cy = 128 + .10 * (cx + cam) - dn + 15 * math.sin(t * 1.5) + 8 * math.sin(t * 3.7); crane(im, cx, cy, 108, t, .06 + .09 * math.sin(t * 1.7), 3.0)
    storm(im, t, 1.); im = fog(im, t * 2.2 + 50, .24, c=(214, 224, 246), v=230, low=.4); return grade(im, C)
def shift_draw(im, r, t, cam, dn):
    """the runner is drawn higher by the way the camera has gone down"""
    g = r.ground; r.ground = lambda i, s: g(i, s) - dn
    try: r.draw(im, t, cam, wink=(.6, 6.0), wind=2.6, c=(.95, .95, 1.), still=1.5)
    finally: r.ground = g
    return im

# ---------- 2: the light goes out
OUT = 3.5
def scarf_mask(im, box):
    a = np.asarray(im.convert("RGB"), "float32") / 255; m = (a[..., 0] - a[..., 2] > .16) & (a[..., 1] < a[..., 0] * .62) & (a[..., 0] < .84); q = np.zeros((H, W), "float32"); x0, y0, x1, y1 = box; q[y0:y1, x0:x1] = m[y0:y1, x0:x1]; q = ndimage.binary_closing(q > .5, iterations=3) * 1.; q = ndimage.binary_opening(q > .5, iterations=2) * 1.; return ndimage.gaussian_filter(q, 1.1)
def s_dark(t):
    """Runa shields her lantern; a strong gust, the flame trembles and goes out. In the dark only the red scarf can be seen"""
    C = np.array([.78, .79, .93]); u = ease(t, 0, 7.5); z = .97 + .07 * u; w, h = 1240 / z, 697 / z; cx, cy = 960, 560; im = behind((cx - w / 2 - 60, cy - h * .52, cx + w / 2 - 60, cy + h * .48), C); im = fog(im, t * 1.5 + 9, .50, c=(196, 210, 240), v=100); f = lambda x, y: (640 + (x - 640) * z, 360 + (y - 372) * z); blow = key(t, (2.3, 0), (3.1, 1), (4.2, 1), (5.2, .35))
    trem = (.80 + .10 * math.sin(t * 8) + .07 * math.sin(t * 13.7)) * (1 - .42 * blow * (.6 + .4 * math.sin(t * 10.5))); fl = trem * (1 - key(t, (OUT, 0), (OUT + .55, 1))); fl = max(0, min(1, fl)); sw = .035 * math.sin(t * 1.9) + .07 * blow * math.sin(t * 4.1)
    rx, ry = f(800, 634); rh = 528 * z; ax, ay = f(430, 634); ah = 572 * z; lx, ly = lamp_at(rx, ry, rh, sw, .02 * blow)
    glow(im, lx, ly, 330, (255, 214, 146), .60 * fl); a = np.asarray(im.convert("RGB"), "float32"); yy, xx = np.mgrid[0:H, 0:W]; m = np.exp(-((xx - lx) / 330) ** 2 - ((yy - ry + 4) / 34) ** 2) * (yy > ry - 95) * .42 * fl; im = Image.fromarray((a + (np.array([255, 222, 158]) - a) * m[..., None]).clip(0, 255).astype("uint8")).convert("RGBA")
    shadow(im, rx + 8, ry - 3, 74, 9, .26); shadow(im, ax, ay - 3, 84, 9, .26); ground = im.copy(); see = key(t, (.5, 0), (1.0, 1)); st = t > OUT + .2
    runa(im, rx, ry, rh, t, light=fl, look=(-1. * see * (1 - key(t, (1.9, 0), (2.2, 1), (4.3, 1), (4.7, 0))) - .8 * key(t, (1.9, 0), (2.2, 1), (4.3, 1), (4.7, 0)), .8 * key(t, (1.9, 0), (2.2, 1), (4.3, 1), (4.7, 0))), lid=blink(t, 1.75, 4.35, 6.4), flat=key(t, (2.2, 0), (2.7, 1)), turn=-.5, nod=.6 * key(t, (1.9, 0), (2.3, 1), (4.3, 1), (4.8, 0)), lean=-.02 * blow, swing=sw, wind=1 + 1.6 * blow)
    puppets.missy(im, ax, ay, ah, t, shade=False, pose={"_look": (.95, .25), "_turn": .75, "_flat": key(t, (2.4, 0), (2.9, 1)), "_oh": .55 * key(t, (OUT, 0), (OUT + .3, 1), (4.9, 1), (5.4, 0)), "_lid": blink(t, 1.2, 4.2, 6.1), "_hair": 5 * gust(t, 430, .1) + 9 * blow, "_tail": 20 + 26 * blow + 8 * math.sin(t * 3.6), "_wave": 3 + 4 * blow, "head": .04}, lean=.02 * blow)
    d = key(t, (OUT + .05, 0), (OUT + 1.0, 1), (6.0, 1), (7.4, .80)); red = scarf_mask(im, (round(ax - 95 * z), round(ay - ah * .80), round(ax + 150 * z), round(ay - ah * .36))) if d > 0 else 0
    m = Image.new("L", (W, H)); e = ImageDraw.Draw(m); [e.polygon([(X - 110, ay + 30)] + [(X + v, ay - 9 + 5 * math.sin(v / 13 + X)) for v in range(-110, 111, 10)] + [(X + 110, ay + 30)], fill=255) for X in (ax, rx)]; im.paste(ground, (0, 0), m.filter(ImageFilter.GaussianBlur(1.6)))      # the boots stand in the snow
    glow(im, lx, ly, 150, (255, 206, 120), .34 * fl); s = t - OUT - .25                    # a thread of smoke
    if 0 < s < 2.2: k = Paper(im, .5 * min(1, s * 3) * (1 - s / 2.2)); k.line(spring([(lx + 6 + 60 * v * v * min(1, s) + 7 * math.sin(v * 7 + t * 3) * v, ly - 62 * z - 95 * v * min(1, s)) for v in np.linspace(0, 1, 6)], 30), (214, 222, 238), 3.4); k.done()
    storm(im, t, 1 - .55 * d)
    if d > 0: a = np.asarray(im.convert("RGB"), "float32"); k = (1 - d) + d * (np.array([.20, .23, .34]) * (1 - red[..., None]) + np.array([.90, .80, .84]) * red[..., None]); im = Image.fromarray((a * k).clip(0, 255).astype("uint8")).convert("RGBA")
    return grade(im, C)

# ---------- 3: one scarf for two
@once
def wool():
    """the knitted end of the scarf, long enough for two"""
    a = op.knit()[:, 3:-3]; n = a.shape[0]; v = np.arange(n)[:, None] / n; R_, G_, B_ = (a[..., i] / np.maximum(a[..., 3], 1e-3) for i in range(3)); red = (R_ > G_ * 1.3) & (G_ < R_ * .66); ink = (np.maximum(R_, G_) < .24) & (v < .86); a = a * (ndimage.gaussian_filter((red | ink).astype("float32"), .5) * 1.25).clip(0, 1)[..., None]; cut = round(n * .80); mid = a[round(n * .10):round(n * .62)]; return np.concatenate([mid, mid[::-1], a[round(n * .10):]], 0)
def ribbon(im, pts, wd, end):
    """a piece of the scarf along a line, never stretched; end=True: with the fringe"""
    c = spring(pts, 60); L = sum(math.dist(a, b) for a, b in zip(c, c[1:])); tx = wool(); n = max(8, round(L * tx.shape[1] / wd)); m = tx.shape[0]; f = round(op.knit().shape[0] * .45); return strip(im, tx[max(0, m - n):] if end else tx[max(0, m - f - n):m - f], c, wd)
def s_share(t):
    """Aya takes the end of her scarf and lays it round Runa. Now both are warm"""
    C0, C1 = np.array([.60, .64, .86]), np.array([.98, .90, .88]); warm = key(t, (3.7, 0), (5.4, 1)); C = C0 * (1 - warm) + C1 * warm; u = ease(t, 0, 8); cam = Cam(612 + 8 * u, 316, 1.22 + .05 * u); im = behind((420 + 40 * u, 190, 1620 + 40 * u, 865), C0 * .9 + C * .1); im = im.filter(ImageFilter.GaussianBlur(1.6)); im = fog(im, t * 1.3 + 21, .52, c=(196, 208, 240), v=80); en.snowing(im, t * 1.2 + 7, .7); X = 452; near = key(t, (2.6, 0), (3.6, 1)); RX = 800 - 62 * near + 1.2 * math.sin(t * 21) * (1 - key(t, (2.6, 0), (3.4, 1))); g = gust(t, 560, .2)
    glow(im, *cam(620, 330), 420, (255, 214, 160), .42 * warm)
    # the free end: she takes it, carries it behind Runa, and it comes down over her far shoulder
    G0 = np.array([X + 14 + 5 * g, 545.]); P = [G0, (X + 90, 520), (X + 190, 420), (RX - 60, 354), (RX + 8, 346)]; q = key(t, (1.25, 0), (3.3, 1)); p = np.array(spring(P, 48)); i = q * (len(p) - 1); j = min(len(p) - 2, int(i)); hp = p[j] + (p[j + 1] - p[j]) * (i - j); free = np.array([X + 165, 640.]); hand = free + (hp - free) * key(t, (.45, 0), (1.15, 1)); n0 = np.array([X + 14 + 22 * q, 376. - 34 * q]); over = key(t, (3.0, 0), (4.1, 1)); wd = 74 * cam.z
    cold = 1 - key(t, (3.6, 0), (4.6, 1)); fx, fy = cam(RX, 965); rh = 800 * cam.z; lk = key(t, (.2, 0), (.6, 1)); shut = key(t, (4.9, 0), (5.15, 1), (6.3, 1), (6.55, 0)); M = T(fx, fy) @ R(-.035 * near) @ S(rh / RH, rh / RH) @ T(-212, -RH)
    def second(o):
        rn = dict(lamp=False, look=(-1 * lk, .1 + .5 * key(t, (1.0, 0), (1.4, 1), (3.4, 1), (3.8, 0))), lid=max(blink(t, .7, 2.5, 7.3), shut), smile=1 - cold if t > 3.6 else 0, flat=1 if t < 3.6 else 0, turn=-.8, nod=.3 * cold, lean=-.035 * near, wind=.8); runa(o, fx, fy, rh, t, over=False, **rn)
        sleeve(o, M, 1, cam(RX + 80, 690 + 2 * math.sin(t * 1.5)))
        if over > 0: L = 40 + 215 * over; ribbon(o, [cam(*v) for v in ((RX + 40, 358), (RX + 56, 346 + L * .35), (RX + 66 + 3 * g, 346 + L * .7), (RX + 65 + 9 * g, 346 + L))], wd * .92, True); runa(o, fx, fy, rh, t, over=False, top=True, **rn)
    def tail(o):
        s = np.hypot(*(hp - n0)); sag = 46 * q; c = [n0, n0 * .66 + hp * .34 + np.array([4 * q, sag * .8]), n0 * .33 + hp * .67 + np.array([0, sag]), hp]; ribbon(o, [cam(*v) for v in c], wd, False); fall = hp + np.array([0, -12.]); ribbon(o, [cam(*(fall + v)) for v in np.array([(0, 0), (1 + 3 * g, 36), (2 + 7 * g + 5 * math.sin(t * 3) * q, 72), (3 + 12 * g + 8 * math.sin(t * 3 - .5) * q, 106)])], wd, True) if over <= .01 else None
    joy = key(t, (3.9, 0), (4.7, 1)); op.aya(im, cam, t, x=X, right=tuple(hand), hold=tail, tail=False, lean=.03 * near, pose={"_look": (.95 * key(t, (1.3, 0), (1.6, 1)) + .4 * (1 - key(t, (1.3, 0), (1.6, 1))) * key(t, (.1, 0), (.4, 1), (.6, 1), (.9, .2)), .9 * key(t, (.5, 0), (.8, 1), (1.3, 1), (1.7, .1))), "_turn": .85 * key(t, (1.3, 0), (1.7, 1)), "_nod": .7 * key(t, (.5, 0), (.8, 1), (1.3, 1), (1.7, 0)), "_flat": 1 - joy, "_open": .35 * joy, "_lid": max(blink(t, .3, 2.2, 4.4), key(t, (5.5, 0), (5.7, 1), (6.6, 1), (6.8, 0))), "head": .05 * near, "_hair": 4 * g}); second(im)
    en.snowing(im, t * 1.5 + 3, .8 - .3 * warm); im = fog(im, t * 1.8 + 60, .14, c=(214, 224, 246), v=150, low=.5); return grade(im, C)

# ---------- 4, 5: the organ of ice
KEYS = "OKAMTEH"; KX, KW, KY, KH = 325, 90, 508, 106
LINES = {"O": [[(math.cos(a / 12 * math.pi) * .36 + .5, math.sin(a / 12 * math.pi) * .5 + .5) for a in range(25)]], "K": [[(.18, 0), (.18, 1)], [(.80, 0), (.20, .56)], [(.38, .42), (.84, 1)]], "A": [[(.12, 1), (.5, 0), (.88, 1)], [(.26, .66), (.74, .66)]], "M": [[(.10, 1), (.14, 0), (.5, .62), (.86, 0), (.90, 1)]], "T": [[(.12, 0), (.88, 0)], [(.5, 0), (.5, 1)]], "E": [[(.80, 0), (.22, 0), (.22, 1), (.80, 1)], [(.22, .48), (.70, .48)]], "H": [[(.16, 0), (.16, 1)], [(.84, 0), (.84, 1)], [(.16, .5), (.84, .5)]]}
PIPES = [(96, 60), (152, 120), (206, 185), (258, 250), (1022, 250), (1074, 185), (1128, 120), (1184, 60)]
def pipes(im, cam, sing=0., t=0.):
    """pipes of clear ice with snow on their heads; when a note sounds a warm light goes up inside"""
    k = Paper(im); z = cam.z; f = lambda x, y: cam(x, y)
    for i, (x, y) in enumerate(PIPES):
        w, s_ = 24, sing(i) if callable(sing) else sing; k.poly([f(x - w, 660), f(x - w, y + 14), f(x - w + 8, y), f(x + w - 8, y), f(x + w, y + 14), f(x + w, 660)], (176, 206, 234), w=2.4 * z); k.poly([f(x - w + 5, 660), f(x - w + 5, y + 18), f(x - w + 13, y + 18), f(x - w + 13, 660)], (226, 242, 252), None); k.poly([f(x + w - 12, 660), f(x + w - 12, y + 18), f(x + w - 4, y + 18), f(x + w - 4, 660)], (138, 172, 212), None); k.poly([f(x - 11, y + 96), f(x, y + 82), f(x + 11, y + 96), f(x + 9, y + 112), f(x - 9, y + 112)], tuple(int(p + (q - p) * min(1, s_ * 1.7)) for p, q in zip((104, 140, 188), (255, 216, 140))), w=1.6 * z); k.line([f(x - 2, y + 130), f(x + 4, y + 170), f(x, y + 214)], (206, 228, 246), 1.6 * z)
        k.poly([f(x - w - 5, y + 13), f(x - w - 3, y), f(x - w * .4, y - 14), f(x + w * .4, y - 13), f(x + w + 3, y), f(x + w + 5, y + 13), f(x + w * .5, y + 8), f(x, y + 16), f(x - w * .5, y + 9)], (244, 248, 255), w=1.8 * z)
    k.done()
    if callable(sing) or sing > 0:
        for i, (x, y) in enumerate(PIPES): v = (sing(i) if callable(sing) else sing) * (1 + .08 * math.sin(t * 5 + i)); glow(im, *f(x, y + 97), 60 * z, (255, 226, 160), .55 * v)
    return im
def keys(im, cam, down=-1, press=0., lit=0., frost=None):
    """the keyboard: blocks of ice with letters; frost(i) = how much snow dust still hides the letter"""
    k = Paper(im); z = cam.z; f = cam; x1 = KX + KW * len(KEYS); k.poly([f(KX - 26, KY - 20), f(x1 + 26, KY - 20), f(x1 + 40, KY + KH + 34), f(KX - 40, KY + KH + 34)], (150, 182, 220), w=2.6 * z); k.poly([f(KX - 22, KY - 16), f(x1 + 22, KY - 16), f(x1 + 24, KY - 4), f(KX - 24, KY - 4)], (212, 232, 248), None)
    for i, c in enumerate(KEYS):
        x, d = KX + KW * i + 4, 9 * press if i == down else 0; w = KW - 8; on = lit if i == down else 0; m = lambda a, b: tuple(int(p + (q - p) * on) for p, q in zip(a, b)); k.poly([f(x, KY + d), f(x + w, KY + d), f(x + w, KY + KH + d - 14), f(x, KY + KH + d - 14)], m((214, 233, 249), (255, 240, 196)), w=2.2 * z); k.poly([f(x, KY + KH + d - 14), f(x + w, KY + KH + d - 14), f(x + w, KY + KH + 6), f(x, KY + KH + 6)], m((142, 176, 218), (232, 190, 128)), w=2.2 * z); k.poly([f(x + 6, KY + d + 6), f(x + 15, KY + d + 6), f(x + 11, KY + KH + d - 24), f(x + 6, KY + KH + d - 24)], (240, 249, 255), None)
        q = 1 - (frost(i) if frost else 0)
        if q > .02:
            a = m((58, 84, 134), (150, 84, 40)); b = m((214, 233, 249), (255, 240, 196)); a = tuple(int(v + (w_ - v) * (1 - q)) for v, w_ in zip(a, b))
            for l in LINES[c]: k.line([f(x + 23 + u * 40, KY + d + 37 + v * 46) for u, v in l], a, 7.4 * z)
    k.done()
    if frost:
        o = Image.new("RGBA", (W, H), (246, 250, 255, 0)); al = Image.new("L", (W, H)); d = ImageDraw.Draw(al)
        for i in range(len(KEYS)):
            q = frost(i)
            if q > .01: r = np.random.default_rng(40 + i); a, b = f(KX + KW * i - 2, KY - 6), f(KX + KW * i + KW + 2, KY + KH - 12); d.rectangle((*a, *b), fill=round(238 * q))
        n = np.asarray(Image.fromarray(op.tile(8)[:180, :320]).resize((W, H), Image.BICUBIC)); m = np.asarray(al.filter(ImageFilter.GaussianBlur(5)), "float32") / 255; m = np.clip(m * 1.25 - .28 * n * (1 - m) * 2, 0, 1); o.putalpha(Image.fromarray((m * 255).astype("uint8"))); im.alpha_composite(o)
    if lit > 0: x, y = f(KX + KW * (down + .5), KY + 40); glow(im, x, y, 120 * z, (255, 222, 150), .45 * lit)
    return im
# strokes: (moment, x from, x to, whose hand)
ST = [(.95, 420, 330, "al"), (1.45, 850, 940, "rr"), (2.0, 500, 610, "ar"), (2.55, 780, 690, "rl"), (3.1, 450, 360, "al"), (3.45, 640, 560, "ar"), (3.75, 820, 930, "rr")]
DUR = .62
AX, RX_ = 432, 846
FY = 948
XS = np.arange(-300, 1700, 10.)
REST = {"al": ((AX - 116, 468), (AX - 128, 640)), "ar": ((AX + 122, 446), (AX + 128, 640)), "rl": ((RX_ - 128, 474), (RX_ - 92, 640)), "rr": ((RX_ + 122, 474), (RX_ + 82, 640))}
def heap(t):
    """the top line of the snow on the organ after the strokes that were made before the moment t"""
    y = 446 + 10 * np.sin(XS / 120) + 7 * np.sin(XS / 47 + 1) + 90 * np.clip((np.abs(XS - 640) - 330) / 260, 0, 1) ** 1.5; bottom = 628 + 6 * np.sin(XS / 70); cut = np.zeros_like(XS)
    for a, x0, x1, _ in ST:
        q = ease(t, a + .08, a + DUR)
        if q > 0: x = x0 + (x1 - x0) * q; d = np.minimum(np.abs(XS - x0), np.minimum(np.abs(XS - x), np.where((XS - x0) * (XS - x) < 0, 0, 9e9))); cut += .62 * min(1, q * 3) * np.exp(-(d / 62) ** 2)
    k = 1 - np.exp(-1.5 * cut); fin = ease(t, 3.5, 4.5) * np.clip(1 - (np.abs(XS - 640) - 330) / 90, 0, 1); k = np.maximum(k, fin); return y + (np.maximum(bottom, y) - y) * k
def snow_front(im, cam, ys): return drift(im, lambda x: cam(0, float(np.interp((x - 640) / cam.z + cam.x, XS, ys)))[1], 3, (238, 243, 253), (178, 198, 234), 260)
def handpos(t, who, rest, ys):
    """a hand goes to the next stroke, pushes the snow aside and comes back"""
    p = np.array(rest, float)
    for a, x0, x1, w in ST:
        if w != who: continue
        b = key(t, (a - .32, 0), (a, 1), (a + DUR, 1), (a + DUR + .38, 0)); q = ease(t, a, a + DUR); x = x0 + (x1 - x0) * q; y = float(np.interp(x, XS, ys)) + 6 - 26 * (1 - ease(t, a - .1, a + .1)) ; p = p + (np.array([x, min(max(y, 510 if who[0] == "r" else 0), 580)]) - p) * b
    return p
def clods(im, cam, t):
    """lumps and dust of snow fly from under the hand and fall"""
    k = Paper(im)
    for j, (a, x0, x1, _) in enumerate(ST):
        r = np.random.default_rng(90 + j); s = 1 if x1 > x0 else -1
        for i in range(9):
            b = a + .12 + .05 * i; u = t - b
            if 0 < u < .85: x = x0 + (x1 - x0) * ease(b, a, a + DUR) + s * (90 + 150 * r.random()) * u; y = 500 - (150 + 130 * r.random()) * u + 480 * u * u; q = (3 + 6 * r.random()) * (1 - .4 * u); X, Y = cam(x, y); k.circle(X, Y, q * cam.z, (246, 249, 255), None)
            else: r.random(3)
    k.done()
    for j, (a, x0, x1, _) in enumerate(ST): X, Y = cam((x0 + x1) / 2, 520); im = alive.puff(im, X, Y, t - a - .2, .8, (244, 248, 255), 6, 20 + j, .75)
    return im
def post(im, x, y, s, lit, t):
    """a lantern on a post far away"""
    glow(im, x, y - 78 * s, 190 * s, (255, 212, 138), .62 * lit); glow(im, x, y - 78 * s, 66 * s, (255, 226, 160), .80 * lit); a = np.asarray(im.convert("RGB"), "float32"); yy, xx = np.mgrid[0:H, 0:W]; m = (np.exp(-((xx - x) / (110 * s)) ** 2 - ((yy - y - 4) / (13 * s)) ** 2) * .55 * lit)[..., None]; im = Image.fromarray((a + (np.array([255, 224, 160]) - a) * m).clip(0, 255).astype("uint8")).convert("RGBA") if lit > 0 else im
    k = Paper(im); c = tuple(int(v) for v in np.array([84, 98, 134]) * (1 - .3 * lit) + np.array([120, 92, 70]) * .3 * lit); k.line([(x, y), (x, y - 60 * s)], c, 6 * s); g = tuple(int(v) for v in np.array([120, 142, 184]) * (1 - lit) + np.array([255, 240, 190]) * lit); k.poly([(x - 13 * s, y - 60 * s), (x + 13 * s, y - 60 * s), (x + 17 * s, y - 92 * s), (x - 17 * s, y - 92 * s)], g, w=2.2 * s); k.poly([(x - 22 * s, y - 91 * s), (x + 22 * s, y - 91 * s), (x, y - 110 * s)], c, w=2 * s); k.poly([(x - 20 * s, y - 95 * s), (x + 20 * s, y - 95 * s), (x, y - 114 * s)], (240, 246, 255), None); k.done(); return im
def stage(t, cam, C, soft, lit=0., sing=0.):
    z = 1 + (cam.z - 1) * .4; w, h = 1240 / z, 697 / z; cx, cy = 1000 + (cam.x - 640) * .4, 592 + (cam.y - 372) * .4; im = behind((cx - w / 2, cy - h * .5, cx + w / 2, cy + h * .5), C); im = fog(im, t * 1.2 + 31, soft, c=(196, 210, 242), v=80); px, py = 640 + (640 - cam.x) * .7 * cam.z, 466 + (372 - cam.y) * .5 * cam.z; im = post(im, px, py, .80 * z, lit, t); en.snowing(im, t * 1.2 + 9, .55); return pipes(im, cam, sing, t)
def s_organ(t):
    """they clear the snow away: there is an organ of ice. Runa blows, the dust flies off and the letters appear"""
    C = np.array([.80, .82, .97]); u = key(t, (4.2, 0), (6.4, 1)); cam = Cam(640, 372 + 20 * u, 1.0 + .10 * u); im = stage(t, cam, C, .46); ys = heap(t); B = 5.15; frost = lambda i: 1 - key(t, (B + .15 + .15 * (len(KEYS) - 1 - i), 0), (B + .60 + .15 * (len(KEYS) - 1 - i), 1)); hd = {w: handpos(t, w, r, ys) for w, r in (("al", (AX - 118, 470)), ("ar", (AX + 128, 470)), ("rl", (RX_ - 124, 500)), ("rr", (RX_ + 112, 500)))}
    done = key(t, (4.25, 0), (4.65, 1)); down_ = key(t, (4.55, 0), (5.1, 1)); low = t > 4.6; hd = {k: tuple(v + (np.array(REST[k][0]) - v) * done + (np.array(REST[k][1]) - np.array(REST[k][0])) * down_) for k, v in hd.items()}
    inh = key(t, (4.55, 0), (5.05, 1), (5.2, 1), (5.5, 0)); blow = key(t, (5.05, 0), (5.25, 1), (6.35, 1), (6.6, 0)); wow = key(t, (6.5, 0), (7.0, 1)); act = lambda w: next((a for a, *_, h in ST if h[0] == w and a - .3 < t < a + DUR), None)
    lk = np.clip((follow(lambda s: float(np.interp(s, [0] + [v[0] for v in ST], [0] + [(v[2] - AX) / 220 for v in ST])), t, 9, .9)), -1, 1); fx, fy = cam(RX_, FY); rh = 800 * cam.z; le = -.05 * blow + .02 * inh; M = T(fx, fy) @ R(le) @ S(rh / RH, rh / RH) @ T(-212, -RH)
    runa(im, fx, fy, rh, t, lamp=False, over=False, look=(-.8, .95 * (1 - .3 * wow)), lid=max(blink(t, 1.1, 3.0, 6.75), .0), oh=.9 * blow + (.0), smile=wow, flat=0 if t > 6.4 else .8 * (1 - done), turn=-.6 * done - .3, nod=.9 - .9 * inh + .3 * blow, lean=le, wind=.8)
    if low: [sleeve(im, M, s, cam(*hd[w])) for w, s in (("rl", -1), ("rr", 1))]
    def front(o):
        if t > .9: keys(o, cam, frost=frost)
        q = snow_front(o, cam, ys); o.paste(q, (0, 0))
    op.aya(im, cam, t, x=AX, left=tuple(hd["al"]), right=tuple(hd["ar"]), hold=front, under="lr" if low else "", pose={"_look": (float(lk) * (1 - done) + .9 * done * (1 - wow * .4), .9), "_nod": .9 - .2 * done, "_turn": .5 * done + .3 * float(lk) * (1 - done), "_flat": .6 * (1 - wow), "_oh": .8 * key(t, (5.6, 0), (5.9, 1), (6.8, 1), (7.2, 0)), "_open": .4 * key(t, (7.1, 0), (7.5, 1)), "_lid": blink(t, 1.7, 4.4, 7.6), "head": .05 * done, "_hair": 4 * gust(t, 430, .1), "body": (0, 0, 5 * math.sin(t * 5) * (1 - done) * (t > .7), 1, 1)})
    if not low: [sleeve(im, M, s, cam(*hd[w])) for w, s in (("rl", -1), ("rr", 1))]
    im = clods(im, cam, t)
    if t > B:                                                                          # her breath takes the dust along
        r = np.random.default_rng(8); k = Paper(im, .9); mx, my = cam(RX_ - 14, 345)
        for i in range(90):
            b = B + 1.15 * i / 90; u_ = t - b; x0 = KX + KW * len(KEYS) - KW * len(KEYS) * (i / 90) + r.uniform(-40, 40); y0 = KY + r.uniform(0, KH - 20); v = r.uniform(120, 330); q = r.uniform(1.4, 4.2)
            if 0 < u_ < 1.5: e = 1 - math.exp(-2.2 * u_); X, Y = cam(x0 - v * e + 70 * u_ * u_, y0 - 70 * e * (q / 3) + 26 * u_ * u_ + 6 * math.sin(u_ * 6 + i)); k.circle(X, Y, q * (1 - u_ / 1.6) * cam.z, (248, 251, 255), None)
        k.done()
        for i in range(5): b = B + .1 + .24 * i; X, Y = cam(KX + KW * len(KEYS) - 60 - 125 * i, KY + 20); im = alive.puff(im, X, Y, t - b, 1.0, (244, 248, 255), 6, 60 + i, .7)
    crane(im, *cam(1022, 216 + 1.2 * math.sin(t)), 92 * cam.z, .13 + .0 * t, 0, 1., left=True); en.snowing(im, t * 1.3 + 2, .75); im = fog(im, t * 1.6 + 70, .12, c=(214, 224, 246), v=130, low=.5); return grade(im, C)
def s_note(t):
    """Aya presses one key. A clear note, and far away one lantern lights up. Both look at it"""
    P0, L0 = 1.55, 3.7; far = key(t, (2.7, 0), (4.0, 1)); cam = Cam(612 + 28 * far, 398 - 14 * far, 1.20 - .12 * far); pr = key(t, (P0, 0), (P0 + .14, 1), (6.3, 1), (6.8, 0)); lit = key(t, (P0 + .05, 0), (P0 + .7, 1), (5.4, 1), (7.0, .35)); lamp = key(t, (L0, 0), (L0 + .9, 1)) * (1 + .04 * math.sin(t * 6)); sing = key(t, (P0 + .5, 0), (P0 + 1.5, 1), (4.8, 1), (7.2, .25)); C = np.array([.80, .82, .97]) * (1 - .6 * lamp) + np.array([.93, .88, .93]) * .6 * lamp; im = stage(t, cam, np.array([.80, .82, .97]), .42 - .12 * lamp, min(1, lamp), sing); ys = heap(9); kx = KX + KW * 2.5
    hv = 26 * (1 - ease(t, P0 - .16, P0 + .1)); r0, r1 = np.array(REST["ar"][0], float), np.array(REST["ar"][1], float); k1 = np.array([kx, KY + 8 + 9 * pr - hv]); rh_ = r1 + (r0 - r1) * key(t, (.25, 0), (.75, 1), (6.95, 1), (7.4, 0)); rh_ = rh_ + (k1 - r0) * key(t, (.7, 0), (1.35, 1), (6.35, 1), (6.95, 0)); low = t < .7 or t > 7.0; see = key(t, (L0 + .35, 0), (L0 + .75, 1), (6.9, 1), (7.3, 0)); listen = key(t, (P0 + .15, 0), (P0 + .5, 1)); us = key(t, (6.9, 0), (7.3, 1)); joy = key(t, (4.3, 0), (5.0, 1)); fx, fy = cam(RX_, FY); rh = 800 * cam.z; M = T(fx, fy) @ S(rh / RH, rh / RH) @ T(-212, -RH)
    see2 = key(t, (L0 + .5, 0), (L0 + .9, 1)); runa(im, fx, fy, rh, t, lamp=False, over=False, look=(-.9, .95 * (1 - see2) - .5 * see2), lid=blink(t, .9, 3.4, 6.2, 7.9), smile=joy, oh=.6 * key(t, (L0 + .5, 0), (L0 + .7, 1), (4.7, 1), (4.95, 0)), turn=-.8, nod=.8 * (1 - see2) - .5 * see2, wind=.7)
    [sleeve(im, M, s, cam(*REST[w][1])) for w, s in (("rl", -1), ("rr", 1))]
    def front(o): keys(o, cam, 2, pr, lit); q = snow_front(o, cam, ys); o.paste(q, (0, 0))
    op.aya(im, cam, t, x=AX, left=REST["al"][1], right=tuple(rh_), hold=front, under="lr" if low else "l", pose={"_elr": cam(AX + 146, key(t, (.25, 580), (.7, 458), (6.95, 458), (7.4, 580))), "_look": (.8 * (1 - listen) * (1 - us) + .3 * listen * (1 - see) * (1 - us) + .95 * see, .95 * (1 - listen) - .5 * listen * (1 - see) * (1 - us) - .35 * see), "_turn": .5 * (1 - us) + .4 * see, "_nod": .9 * (1 - listen) - .4 * see, "_flat": .5 * (1 - joy), "_oh": .7 * key(t, (L0 + .3, 0), (L0 + .6, 1), (4.6, 1), (4.9, 0)), "_open": .5 * key(t, (4.9, 0), (5.3, 1)), "_lid": blink(t, .4, 3.0, 5.6, 7.05), "head": .06 * see, "_hair": 4 * gust(t, 430, .1)})
    crane(im, *cam(1022, 216 + 1.2 * math.sin(t)), 92 * cam.z, .13, 0, 1., left=True); en.snowing(im, t * 1.2 + 2, .7 - .2 * lamp); im = fog(im, t * 1.5 + 70, .10, c=(214, 224, 246), v=120, low=.5); return grade(im, C)

SHOTS = op.veiled("story-2-open", dict(**{"pass": s_pass}, dark=s_dark, share=s_share, organ=s_organ, note=s_note), STORM)
POSTER = {"story-2-open": "share"}
AI = {}
