"""Day and night, second version. Aya lights the lamp and turns the ball with her own hand; the light is counted by globe.py, only the turning is acted."""
import math
from kit import *
from kit import np, Image, ImageChops, ImageDraw, ImageFilter
import alive, globe
from rig import key, settle, blink
from puppets import missy, hands, go, cubby, resting
from shots_ship import zoom
def room(): return part("daynight/parts/room").copy()
EDGE = 580                                                                                                  # the far edge of the table
LX, LY = 266, 412                                                                                           # the lamp
@once
def field():
    """how much lamp light comes to every place of the room"""
    x, y = np.meshgrid(np.arange(W), np.arange(H)); d = np.hypot(x - LX, y - LY); return (1 / (1 + (d / 520) ** 2)).astype("float32")[..., None]
def lit(im, on, base=.25):
    """the lamp lights what is near; far things sink into the warm dark"""
    a = np.asarray(im.convert("RGB"), "float32"); k = base + (1.12 - base) * field() * on; c = np.array([1, .93, .82], "float32") * on + np.array([.78, .86, 1.0], "float32") * (1 - on); return Image.fromarray((a * k * c).clip(0, 255).astype("uint8")).convert("RGBA")
@once
def unlit():
    """the room before the lamp: the painted glow is taken away around it"""
    a = np.asarray(dim(room(), .66).convert("RGB"), "float32"); x, y = np.meshgrid(np.arange(W), np.arange(H)); k = 1 - .74 * np.exp(-(((x - LX) / 90) ** 2 + ((y - LY + 6) / 100) ** 2)); return Image.fromarray((a * k[..., None]).clip(0, 255).astype("uint8")).convert("RGBA")
def girl(t, on, x, foot, h, over=None, **k):
    """Aya behind the table: she is painted on black and lit, the room is lit by its own painting"""
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d0 = missy(Image.new("RGBA", (W, H), (0, 0, 0, 255)), x, foot, h, t, shade=False, **k); d1 = missy(Image.new("RGBA", (W, H), (255, 255, 255, 255)), x, foot, h, t, shade=False, **k)
    a = 255 - np.asarray(d1.convert("RGB"), "float32").mean(2) + np.asarray(d0.convert("RGB"), "float32").mean(2); al = Image.fromarray(a.clip(0, 255).astype("uint8")); bg = room(); bg = Image.blend(bg, unlit(), 1 - on) if on < 1 else bg; o = lit(d0, on); u = np.asarray(o.convert("RGB"), "float32"); b = np.asarray(bg.convert("RGB"), "float32"); q = a.clip(0, 255)[..., None] / 255
    im = Image.fromarray((u + b * (1 - q)).clip(0, 255).astype("uint8")).convert("RGBA"); t_ = bg.crop((0, EDGE, W, H)); im.paste(t_, (0, EDGE)); return im
def two_layers(t, on, x, foot, h, thing, **k):
    """the same, but her sleeves and hands go over the thing and the table"""
    def over(o): pass
    im = girl(t, on, x, foot, h, **k); thing(im); return im
def globe_(D, lon0, light=(-1, .10, .16)): return globe.render(sc.tex("ball"), D, lon0, light=light, tilt=8, cold=(96, 84, 92))
def sleeves(im, t, on, x, foot, h, left, right, pose=None, lean=0., which="l"):
    """only the arms, lit, over everything"""
    import puppets as P
    r = P.miss(); M = r.root(x, foot, h, lean=lean); pose = dict(pose or {}); pose.setdefault("body", (0, 0, 0, 1, 1)); sh = foot - .70 * h
    A = Image.new("RGBA", (W, H), (0, 0, 0, 255)); B = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    for n, to in (("l", left), ("r", right)):
        if n not in which or to is None: continue
        k = -P.bent(x - .095 * h - to[0], to[1] - sh) if n == "l" else P.bent(to[0] - x - .095 * h, to[1] - sh); q = P.arm(r, M, pose, n, to, k); [P.sleeve(o, r, M, q, n) for o in (A, B)]
    a = 255 - np.asarray(B.convert("RGB"), "float32").mean(2) + np.asarray(A.convert("RGB"), "float32").mean(2); q = a.clip(0, 255)[..., None] / 255; u = np.asarray(lit(A, on).convert("RGB"), "float32"); b = np.asarray(im.convert("RGB"), "float32"); return Image.fromarray((u + b * (1 - q)).clip(0, 255).astype("uint8")).convert("RGBA")
def d_lamp(t):
    """dark; Aya has the ball, she touches the lamp and the light grows"""
    on = ease(t, 1.7, 2.3); flick = 1 - .10 * max(0, math.sin((t - 1.7) * 30)) * (1.7 < t < 2.1); x, foot, h = 560, 935, 780; to = key(t, (.5, 0), (.75, -.05), (1.6, 1), (2.1, 1), (2.8, 0)); bx, by = 742, 470 + 4 * math.sin(t * 1.5); l = go((452, 600), (318, 452), to); r_ = (bx - 6, by + 66); L = key(t, (.3, .5), (.8, -1), (2.6, -1), (3.2, .9)); joy = key(t, (2.2, 0), (2.6, 1)); D = 150
    k = dict(left=l, right=r_, lean=-.05 * to, pose={"_look": (L, .5), "_turn": L * .9, "_open": .7 * joy, "_oh": key(t, (1.7, 0), (1.9, .8), (2.2, .8), (2.35, 0)), "_joy": 3.7 < t < 4.6, "head": .035 * L, "_lid": blink(t, .9, 3.3), "body": (0, 0, 0, 1, 1)})
    im = girl(t, on * flick, x, foot, h, **k); b = globe_(D, 60 - 26 * key(t, (2.9, 0), (4.4, 1)), (-1 + .8 * (1 - on), .05 + .3 * (1 - on), .30 + .7 * (1 - on))); b = Image.composite(b, Image.merge("RGBA", [*dim(b, .74).split()[:3], b.getchannel("A")]), Image.new("L", b.size, round(255 * on))); im.alpha_composite(b, (round(bx - D / 2), round(by - D / 2)))
    im = sleeves(im, t, on * flick, x, foot, h, l, r_, k["pose"], k["lean"], "lr"); on > 0 and glow(im, LX, LY, 330, (255, 200, 110), .16 * on * flick); return zoom(im, t, (0, 1.05, .42, .55), (1.6, 1.14, .36, .56), (5, 1.05, .45, .52))
BX, BY, BD = 690, 372, 372
def ball_scene(t, lon0, left, right, pose, x=1000, foot=950, h=800, lean=0., front="l"):
    k = dict(left=left, right=right, pose={**pose, "body": (0, 0, 0, 1, 1)}, lean=lean); im = girl(t, 1, x, foot, h, **k); sh = Image.new("RGBA", im.size); d = ImageDraw.Draw(sh); d.ellipse((BX - 60, BY + BD / 2 + 16, BX + 330, BY + BD / 2 + 52), fill=(12, 8, 10, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im); y = BY + BD / 2; d.polygon([(BX - 62, y - 22), (BX + 62, y - 22), (BX + 44, y + 34), (BX - 44, y + 34)], fill=(112, 74, 48, 255), outline=INK, width=3); d.polygon([(BX + 8, y - 22), (BX + 61, y - 22), (BX + 43, y + 33), (BX + 14, y + 33)], fill=(74, 48, 36, 255)); im.alpha_composite(globe_(BD, lon0), (round(BX - BD / 2), round(BY - BD / 2)))
    fl = .5 + .5 * math.sin(t * 2.1); glow(im, LX, LY, 300, (255, 200, 110), .05 + .04 * fl); return sleeves(im, t, 1.35, x, foot, h, left, right, k["pose"], lean, front)
REST = (850, 610)
def d_half(t):
    """her finger goes along the line between light and shadow"""
    g = key(t, (.6, 0), (1.3, 1), (3.6, 1), (4.2, 0)); v = -1 + 2 * key(t, (1.4, 0), (3.4, 1)); p = (BX + 62 + 26 * (1 - v * v), BY + v * 118); L = -1; return zoom(ball_scene(t, 52, go((872, 600), p, g), (1130, 610), {"_look": (L, .1 + .5 * v * g), "_turn": -1, "_lid": blink(t, .5, 2.6), "_open": .3 * g, "head": -.03}, lean=-.05 * g), t, (0, 1.03, .5, .5), (4.5, 1.08, .55, .5))
def d_turn(t):
    """she turns the ball by hand, two strokes; the red dot goes into the shadow"""
    s1, s2 = key(t, (.9, 0), (2.1, 1)), key(t, (2.9, 0), (4.1, 1)); lon = 52 - 56 * (s1 + s2) + 1.5 * settle(t, 4.1, 1, 1.4, 2); back_ = key(t, (2.2, 0), (2.8, 1)); touch = key(t, (.3, 0), (.8, 1), (4.2, 1), (4.7, 0)); u = s1 - back_ + s2; lift = 26 * math.sin(math.pi * back_); p = (BX - 10 + 128 * u, BY - 96 - 20 * math.sin(math.pi * u) - lift)
    return zoom(ball_scene(t, lon, go((872, 600), p, touch), (1130, 610), {"_look": (-1, .1), "_turn": -1, "_lid": blink(t, .4, 2.5), "_oh": .8 * key(t, (4.2, 0), (4.4, 1), (5.4, 1)), "head": -.04 + .04 * u}, lean=-.09 * touch + .05 * u), t, (0, 1.05, .52, .5), (4.6, 1.10, .55, .5))
GX, GY, GD = 700, 360, 520
def space(t):
    """the sun breathes, the stars twinkle one after another"""
    im = part("daynight/parts/space").copy(); glow(im, 20, 330, 420 + 12 * math.sin(t * 1.4), (255, 210, 120), .13 + .05 * math.sin(t * 1.4)); k = Ink(im)
    for i, (x, y) in enumerate(((478, 158), (806, 118), (560, 540), (1206, 150), (880, 690), (350, 48), (1100, 560), (980, 60), (410, 640), (1230, 420))):
        w = max(0, math.sin(t * 1.3 + i * 1.7)) ** 6; r = 3 + 11 * w
        if w > .02: k.line([(x - r, y), (x + r, y)], (255, 250, 226), 1.6).line([(x, y - r), (x, y + r)], (255, 250, 226), 1.6)
    k.done(); return im
def d_earth(t): return zoom(sc.ball_on(space(t), "earth", GD, GX, GY, 150 - 11 * t, 18), t, (0, 1.12, .54, .5), (5, 1.02, .5, .5))
def d_spin(t): return zoom(sc.ball_on(space(t), "earth", GD, GX, GY, sc.HOME[0] + 46 - 100 * ease(t, .6, 5.0), 18, home=True), t, (0, 1.05, .5, .5), (2.8, 1.16, .55, .42), (5.5, 1.16, .60, .42))
def land(im, t, amp=9): return alive.sway(im, lambda x, y: (alive.blow(t, x, y, 560, 720, amp), 0))
def d_day(t):
    """the sun is high; Aya and the cub play with the wind"""
    im = land(part("daynight/parts/day").copy(), t); k = Ink(im); alive.bird(k, -40 + 170 * t, 170 + 14 * math.sin(t), 1.5, t); alive.leaves(k, t, 4, 5, ((236, 190, 110), (226, 140, 120), (250, 236, 200))); k.done(); hop = 10 * abs(math.sin(t * 3.4)); up = key(t, (.6, 0), (1.1, 1)); w = 16 * math.sin(t * 6)
    cx, cf, ch = 1010, 672, 210; cubby(im, cx, cf - hop * 1.6, ch, t, left=go(resting(cx, cf - hop * 1.6, ch, -1), (cx - 74, cf - 165 - hop), up), right=go(resting(cx, cf - hop * 1.6, ch, 1), (cx + 74, cf - 165 - hop), up), pose={"_joy": True, "_open": .8})
    x, f, h = 300, 690, 430; missy(im, x, f, h, t, left=go(hands(x, f, h, -1), (x - 100 + w, f - 372), up), pose={"_turn": .6 * up, "_look": (.6 * up, -.1), "_open": .6 * up, "_joy": 1.6 < t < 3.4, "head": .03 * math.sin(t * 2)}); return zoom(im, t, (0, 1.03, .5, .5), (4.5, 1.08, .5, .52))
def d_night(t):
    """quiet: the wind goes over the grass, stars blink, fireflies; one window goes dark, somebody went to sleep"""
    im = land(part("daynight/parts/night").copy(), t, 7); off = ease(t, 2.3, 2.7)
    if off > 0:
        for a, b, c, d in ((562, 428, 602, 476), (788, 430, 800, 476)): im.paste(Image.blend(im.crop((a, b, c, d)).convert("RGB"), ImageChops.multiply(im.crop((a, b, c, d)).convert("RGB"), Image.new("RGB", (c - a, d - b), (74, 92, 190))), off), (a, b))
    glow(im, 716, 452, 90 + 3 * math.sin(t * 2), (255, 206, 110), .16); k = Ink(im)
    for i, (x, y) in enumerate(((560, 60), (640, 110), (700, 80), (590, 150), (120, 60), (330, 90), (1180, 240), (900, 50), (450, 210), (1010, 170), (760, 190))):
        w = max(0, math.sin(t * 1.5 + i * 1.9)) ** 4; r = 2 + 7 * w; k.line([(x - r, y), (x + r, y)], (226, 236, 255), 1.4).line([(x, y - r), (x, y + r)], (226, 236, 255), 1.4)
    k.done()
    for i in range(7): x, y = 180 + i * 150 + 34 * math.sin(t * .8 + i * 2), 590 + 40 * math.sin(i * 3) + 14 * math.sin(t * 1.1 + i); b = max(0, math.sin(t * 1.7 + i * 1.3)); b > .05 and glow(im, x, y, 13, (214, 246, 130), .9 * b)
    return zoom(im, t, (0, 1.10, .5, .55), (4.5, 1.03, .5, .5))
def d_morning(t):
    """the light comes from behind the hills; the wind touches the grass and her hair, she takes a deep breath"""
    P = part("daynight/parts/morning"); br = 1 + .010 * math.sin(t * 1.5)
    def f(x, y):
        dx = alive.blow(t, x, y, 560, 720, 9) if y > 540 else 0; dy = 0
        if 250 < x < 370 and 280 < y < 640: k = max(0, 1 - ((x - 322) / 60) ** 2); up = (640 - y) / 360; dx = dx * 0 - 4.2 * k * up ** 1.4 * (alive.gust(t, x, .2) - .4); dy = 3.4 * k * up * math.sin(t * 1.5)
        return dx, dy
    im = alive.sway(P.copy(), f, 20); on = ease(t, .2, 3.2); im = Image.blend(ImageChops.multiply(im.convert("RGB"), Image.new("RGB", im.size, (112, 124, 190))), im.convert("RGB"), .12 + .88 * on).convert("RGBA"); glow(im, 500, 306 - 30 * on, 330, (255, 226, 130), .26 * on); k = Ink(im); alive.bird(k, 640 + 120 * t, 210 - 14 * t, 1.9, t, (120, 92, 104)); alive.bird(k, 560 + 112 * t, 250 - 12 * t, 1.5, t + .4, (120, 92, 104)); k.done(); return zoom(im, t, (0, 1.03, .5, .5), (5, 1.12, .4, .5))
SHOTS = {f"daynight/{k}": v for k, v in dict(lamp=d_lamp, half=d_half, turn=d_turn, earth=d_earth, day=d_day, spin=d_spin, night=d_night, morning=d_morning).items()}
POSTER = {"daynight": "earth"}
AI = {}
