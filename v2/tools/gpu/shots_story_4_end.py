"""The finale of the fourth season (v2/STORY.md): the gear is in its place, the clock goes, the first night comes and then the morning; Aya remembers the clock above the door and the supper.
Pictures: the room and the roofs of the films before; parts/forest is the world of the forest from the game."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import puppets, rig
import shots_lever as lv
import shots_story_1_open as op, shots_story_1_end as en, shots_story_2_open as o2, shots_story_2_end as e2, shots_story_3_open as o3, shots_story_3_end as e3, shots_story_4_open as o4
from alive import gust, trees, sway
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, T, R, S
F = "story-4-end/parts/"; HAZE = (196, 170, 178)
Paper, fog, crane, push, wooden, INK2 = op.Paper, op.fog, op.crane, o3.push, op.wooden, o4.INK2

# ---------- 1: the gear is in its place
@once
def wheel(cx, cy, r):
    """a painted gear of the wall that can turn: a round piece of the picture"""
    a = np.asarray(o2.grade(o4.room_im(), np.array([1.02, .95, .90]) * .86), "float32") / 255; n = 2 * r + 6; q = a[cy - n // 2:cy + n // 2, cx - n // 2:cx + n // 2].copy(); y, x = np.mgrid[0:n, 0:n]; m = np.clip(r - np.hypot(x - n / 2, y - n / 2), 0, 1); q[..., 3] = 1; return (q * m[..., None]).astype("float32")
def turn(im, cx, cy, r, a): q = wheel(cx, cy, r); n = q.shape[0]; return rig.lay(im, q, T(cx, cy) @ R(a) @ T(-n / 2, -n / 2))
WHEELS = [(829, 305, 84, -1.0), (289, 163, 50, 1.6)]
def works(t, go, h, m, tone, low=.86, gear=True, extra=0.):
    """the room with all its gears; go = how far they have turned"""
    im = o4.empty().copy(); im = o2.grade(im, np.array([1.02, .95, .90]) * low)
    if go: [turn(im, x, y, r, go * k) for x, y, r, k in WHEELS]
    o4.dial(im, h, m, tone)
    if gear: o4.gear_at(im, o4.GX, o4.GY, go * .95 + extra); o4.spindle(im)
    return im
def s_gear(t):
    """Pin and Bolt lift the gear on the spindle, Tuk turns the nut with the right wrench; a click, and everything begins to turn"""
    up = key(t, (.5, 0), (2.1, 1)); on = t >= 2.1; nut = key(t, (2.5, 0), (2.8, 1), (3.9, 1), (4.2, 0)); g0 = 4.1; go = .0 if t < g0 else .55 * (t - g0) * min(1, (t - g0) / 1.6); h, m = o4.H0, o4.M0; adv = max(0, t - g0 - .2) * .055; im = works(t, go, h + adv / 12, m + adv, (255, 206, 138), gear=on, extra=settle(t, 2.1, .05)); wrk = math.sin((t - 2.8) * 6) * nut * (t > 2.8)
    p = np.array([668., 582]) * (1 - up) + np.array([o4.GX, o4.GY]) * up + np.array([0, -130 * math.sin(math.pi * up)]); joy = key(t, (4.4, 0), (4.9, 1)); hold = key(t, (1.2, 0), (1.75, 1), (2.2, 1), (2.7, 0)); hb_ = key(t, (0, 1), (1.35, 1), (1.9, 0)); hop = lambda d: 12 * abs(math.sin((t - 4.6 - d) * 4.4)) * joy * (t < 7.2)
    rest = (304, 540); hp = (rest[0] + (p[0] - 62 - rest[0]) * hold, rest[1] + (p[1] + 34 - rest[1]) * hold); lv.who(im, "pin", 226, 664 - .5 * hop(0), 430, {"_look": (.8, .25 - .6 * joy), "_lid": blink(t, 1.4, 4.5, 6.6), "_low": .42 * joy}, [("near", hp, -1)], 664, lean=.02 * hold + .02 * math.sin(t * 6) * joy, sy=lv.breath(t))
    if not on: o4.gear_at(im, *p, .4 - .4 * up)
    bx = 806 - 40 * math.sin(math.pi * min(1, up * 1.3)) * hb_; lv.who(im, "bolt", bx, 668 - hop(.2), 236, {"_look": (-.8, -.6 + .3 * joy), "_lid": blink(t, .8, 2.3, 4.6, 6.9), "_low": .42 * joy}, [("near", (bx - 74 + (p[0] + 66 - bx + 74) * hb_, 610 + (p[1] + 30 - 610) * hb_), 1)] if hb_ > .02 else [], 668, sy=lv.breath(t, .5))
    # Tuk climbs on a box and turns the nut
    k = Paper(im); k.done(); wooden(im, (500, 590, 622, 668), 77, (170, 120, 78)); wa = 1.9 + .5 * wrk; w0 = (o4.GX, o4.GY); hnd = (w0[0] + 78 * math.cos(wa - 1.25), w0[1] + 78 * math.sin(wa - 1.25)); tx = 562; tf = 592 - hop(.35) * .8; free = key(t, (4.2, 0), (4.6, 1)); hh = (hnd[0] + (tx - 66 - hnd[0]) * free, hnd[1] + (tf - 120 - hnd[1]) * free)
    ready = key(t, (2.1, 0), (2.6, 1)); h0 = (tx - 62, tf - 96 + 3 * math.sin(t * 2)); hh = tuple(np.array(h0) * (1 - ready) + np.array(hh) * ready); a1 = math.atan2(w0[1] - hh[1], w0[0] - hh[0]); a0 = -1.9; free_ = 1 - ready + free
    def hold_(o, a, b): k = Paper(o); an = a1 * (1 - min(1, free_)) + ((a1 if a1 < 0 else a1 - 2 * math.pi) * 0 + a0 + .08 * math.sin(t * 4)) * min(1, free_) if a1 < 0 else a1 - (2 * math.pi + a1 - 2 * math.pi - a0) * min(1, free_); o4.wrench(k, a[0] + 34 * math.cos(an), a[1] + 34 * math.sin(an), 1.05, an); k.done()
    o4.tuk(im, tx, tf, 170, t, look=(.7 - 1.6 * key(t, (.7, 0), (1.9, 1)), -.6) if t < 2.3 else (-.9, -.1) if t < 4.4 else (.5, -.8), lid=blink(t, 1.0, 2.6, 4.45, 6.1), lamp=key(t, (4.1, 0), (4.3, 1)), joy=1 if t > 5.2 else 0, left=hh, hold=hold_, lean=-.08 * nut + .05 * wrk)
    o4.girl(im, 984, 676 - .5 * hop(.1), 480, t, pose={"_look": (-.85, -.15 - .5 * joy), "_turn": -.7, "_oh": .8 * key(t, (4.2, 0), (4.5, 1), (5.2, 1), (5.5, 0)), "_open": .75 * key(t, (5.3, 0), (5.8, 1)), "_lid": blink(t, 1.2, 3.0, 4.4, 6.7), "_hair": 3 * math.sin(t * 4.4) * joy, "_tail": 4 * math.sin(t * 4.4 - .5) * joy}); o4.runa(im, 1146, 672, 450, t, look=(-.95, -.3), lid=blink(t, 1.9, 4.6, 7.0), smile=joy); o4.dust(im, t); return push(im, t, .2, 7.6, 1.10, 1.03, .38, .75)

# ---------- 2: the first night and the first morning
@once
def roofs(kind):
    """the same roofs: evening, night (as they are painted), morning"""
    if kind == "evening": return np.asarray(e3.evening().convert("RGB"), "float32")
    a = np.asarray(part("story-3-end/parts/roofs").convert("RGB").resize((W, H), Image.LANCZOS), "float32")
    if kind == "night": return a * np.array([.80, .84, .98])
    y, x = np.mgrid[0:H, 0:W]; sky = np.clip((300 - y) / 24, 0, 1); v = np.clip(y / 292, 0, 1)[..., None]; warm = np.array([128, 186, 226.]) * (1 - v) + np.array([255, 226, 190.]) * v; blue = np.clip((a[..., 2] - a[..., 0] - 8) / 36, 0, 1) * np.clip((a[..., 2] - 84) / 40, 0, 1); m = (blue * sky)[..., None]; r = np.clip(1 - np.hypot((x - 742) / 800, (y - 280) / 460), 0, 1)[..., None]; off = np.clip((a[..., 0] - a[..., 2] - 84) / 50, 0, 1)[..., None] * (y > 250)[..., None]; a = a * (1 - off) + (a.mean(-1, keepdims=True) * .55 + np.array([26, 32, 40.])) * off; g = a * np.array([1.78, 1.42, 1.12]) + np.array([26, 24, 20]); return (g * (.90 + .30 * r) * (1 - m) + warm * m).clip(0, 255)
@once
def starfield():
    r = np.random.default_rng(8); return [(r.uniform(0, W), r.uniform(0, 232), r.uniform(.8, 2.2), r.uniform(0, 6)) for _ in range(90)]
def s_night(t):
    """the hands run, the sun goes down at last; stars; then the sky is light and the sun comes up again"""
    d = key(t, (.5, 0), (2.7, 1)); m = key(t, (4.6, 0), (6.8, 1)); a = roofs("evening") * (1 - d) + roofs("night") * d; a = a * (1 - m) + roofs("morning") * m; im = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA"); st = key(t, (2.0, 0), (3.2, 1)) * (1 - key(t, (4.4, 0), (5.6, 1))); hrs = 6 + 47 / 60 + 12.4 * ease(t, .3, 7.2)
    if st > 0:
        g = Image.new("RGBA", (W, H)); q = Paper(g); [q.circle(x, y, s * (.8 + .3 * math.sin(t * 2.2 + p)), (240, 244, 255), None) for x, y, s, p in starfield()]; q.done(); g.putalpha(g.getchannel("A").point(lambda v: int(v * st))); im.alpha_composite(g); mx, my = 300 + 60 * (t - 3), 120 - 10 * (t - 3); glow(im, mx, my, 120, (214, 226, 255), .40 * st); L = Image.new("RGBA", (W, H)); q = Paper(L); q.circle(mx, my, 27, (250, 246, 226), None); q.done(); c = np.asarray(L).copy(); y, x = np.mgrid[0:H, 0:W]; c[..., 3] = (c[..., 3] * np.clip(np.hypot(x - mx - 13, y - my + 7) - 23, 0, 1) * st).astype("uint8"); im.alpha_composite(Image.fromarray(c))
    under = im.copy(); sy = 284 + 90 * key(t, (.4, 0), (2.2, 1)); my_ = 340 - 150 * key(t, (5.0, 0), (8.2, 1)); s1 = 1 - key(t, (1.4, 0), (2.6, 1)); s2 = key(t, (5.0, 0), (6.0, 1))
    for y0, s, c in ((sy, s1, (255, 196, 116)), (my_, s2, (255, 232, 170))):
        if s > 0: glow(im, 742, min(y0, 300), 330, c, .62 * s); L = Image.new("RGBA", (W, H)); q = Paper(L); q.circle(742, y0, 36, (255, 246, 214), None); q.done(); z = np.asarray(L).copy(); z[291:] = 0; im.alpha_composite(Image.fromarray(z)); glow(im, 742, min(y0, 292), 90, (255, 240, 196), .5 * s)
    under = im.copy(); tw = im.copy(); e3.tower(tw, t, (hrs % 12, hrs % 1), 0); q = np.asarray(tw.convert("RGB"), "float32"); u = np.asarray(under.convert("RGB"), "float32"); msk = np.clip(np.abs(q - u).max(-1) / 10, 0, 1)[..., None]; c = (np.array([1., 1, 1]) * (1 - d) + np.array([.44, .50, .74]) * d) * (1 - m) + np.array([1.04, 1.06, 1.08]) * m; yy, xx = np.mgrid[0:H, 0:W]; f = np.clip(1.15 - np.hypot(xx - 590, yy - 138) / 60, 0, 1)[..., None] * d * (1 - m); c = c * (1 - f) + np.array([1.02, 1., .95]) * f; im = Image.fromarray((u * (1 - msk) + q * c * msk).clip(0, 255).astype("uint8")).convert("RGBA"); glow(im, 590, 138, 120, (255, 226, 150), .34 * d * (1 - m)); im.paste(under, (0, 0), e3.front_mask())
    b = max(0, t - 6.2)
    if b > 0: k = Paper(im); [(lambda x, y, f: [k.line([(x, y), (x + d_ * 8, y - 4 - 4 * f), (x + d_ * 16, y - 1 + 5 * f)], (84, 84, 104), 2.4) for d_ in (-1, 1)])(780 + 90 * b + 40 * i, 250 - 40 * b - 18 * (i % 2) - 6 * i, math.sin(t * 9 + i)) for i in range(4)]; k.done()
    z = 1.22 - .10 * ease(t, .3, 8); w, h = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - w) * .5, 0, (W - w) * .5 + w, h)).convert("RGBA"); return im

# ---------- 3: supper
@once
def dining():
    """home in the evening: a door, a clock above it, a lamp and a long table"""
    im = Image.new("RGBA", (W, H), (232, 190, 140, 255)); k = Paper(im); [k.line([(x, 0), (x, H)], (220, 176, 126), 3) for x in range(16, W, 58)]; k.done(); wooden(im, (0, 520, W, 548), 91, (170, 118, 80)); wooden(im, (0, 548, W, H), 92, (188, 138, 96)); en.door(im, 640, 540, 190, 360, 0, (150, 98, 66), .95); k = Paper(im)
    for x0 in (150, 930): k.poly([(x0, 150), (x0 + 200, 150), (x0 + 200, 380), (x0, 380)], (92, 100, 150), (120, 80, 56), 12); k.line([(x0 + 100, 150), (x0 + 100, 380)], (120, 80, 56), 7); k.line([(x0, 262), (x0 + 200, 262)], (120, 80, 56), 7); [k.circle(x0 + u, 150 + v, 2.4, (250, 244, 214), None) for u, v in ((30, 40), (70, 84), (140, 36), (172, 92))]; k.poly([(x0 - 22, 380), (x0 + 222, 380), (x0 + 222, 396), (x0 - 22, 396)], (196, 142, 96), w=2.2)
    k.done(); return o3.grain(im, Image.new('RGBA', (W, H)), .10)
def wallclock(im, x, y, r, t, h, m):
    k = Paper(im); k.poly([(x - r * 1.0, y + r * .9), (x + r * 1.0, y + r * .9), (x + r * .7, y + r * 2.1), (x - r * .7, y + r * 2.1)], (150, 98, 62), w=2.4); a = .24 * math.sin(t * math.pi); px, py = x + math.sin(a) * r * 1.62, y + math.cos(a) * r * 1.62; k.line([(x, y + r), (px, py)], (222, 180, 104), 3); k.circle(px, py, r * .24, (236, 196, 116), w=2); k.circle(x, y, r * 1.16, (168, 112, 70), w=2.6); k.circle(x, y, r, (252, 244, 224), w=2)
    for i in range(12): b = i * math.pi / 6; k.line([(x + math.sin(b) * r * q, y - math.cos(b) * r * q) for q in (.78, .92)], (110, 78, 66), 3 if i % 3 == 0 else 1.7)
    for b, l, w in ((h * math.pi / 6, .5, 5), (m * 2 * math.pi, .76, 3.4)): k.line([(x, y), (x + math.sin(b) * r * l, y - math.cos(b) * r * l)], (86, 58, 56), w)
    k.circle(x, y, 4, (86, 58, 56), None); k.done(); return im
def steam(im, x, y, t, a=1.):
    L = Image.new("RGBA", (W, H)); k = Paper(L)
    for j in range(3): k.line([(x + (j - 1) * 14 + 7 * math.sin(t * 2 + i * .55 + j * 2) * (i / 9), y - i * 9) for i in range(10)], (255, 250, 240), 6)
    k.done(); q = np.asarray(L.filter(ImageFilter.GaussianBlur(4)), "float32").copy(); yy = np.mgrid[0:H, 0:W][0]; q[..., 3] *= .50 * a * np.clip((yy - y + 92) / 80, 0, 1) * np.clip((y - yy + 6) / 16, 0, 1); im.alpha_composite(Image.fromarray(q.astype("uint8"))); return im
def bowl(k, x, y, s, c): k.poly([(x - 40 * s, y - 20 * s), (x + 40 * s, y - 20 * s), (x + 26 * s, y + 6 * s), (x - 26 * s, y + 6 * s)], c, w=2.2); k.poly([(x + 40 * s * math.cos(a), y - 20 * s + 8 * s * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 26)], (232, 160, 84), w=2)
def table(im, t):
    """a long table with a cloth: soup, bread, a jug, four bowls: one for everybody"""
    k = Paper(im); k.poly([(196, 566), (1084, 566), (1150, 640), (130, 640)], (250, 240, 220), w=2.6); k.poly([(130, 640), (1150, 640), (1150, 700), *[(1150 - i * 51, 700 + (10 if i % 2 else 0)) for i in range(21)], (130, 700)], (236, 220, 196), w=2.4); [k.line([(150 + i * 62, 654), (150 + i * 62, 694)], (206, 112, 92), 4) for i in range(17)]
    k.poly([(556, 548), (724, 548), (704, 606), (576, 606)], (196, 92, 76), w=2.4); k.poly([(640 + 84 * math.cos(a), 548 + 17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)], (238, 170, 90), w=2.4); [k.circle(640 + u, 548 + v, 5, c, None) for u, v, c in ((-40, 2, (120, 160, 90)), (-8, 7, (250, 220, 150)), (30, -3, (222, 110, 70)), (52, 5, (120, 160, 90)))]
    k.poly([(470 + 56 * math.cos(a), 594 + 26 * math.sin(a) - (14 if math.sin(a) < 0 else 0)) for a in np.linspace(0, 2 * math.pi, 40)], (214, 150, 86), w=2.4); [k.line([(444 + 26 * i, 572), (454 + 26 * i, 588)], (246, 206, 146), 4) for i in range(3)]; k.poly([(312, 604), (306, 552), (320, 520), (364, 520), (378, 552), (372, 604)], (126, 160, 176), w=2.4); k.line([(308, 536), (284, 548), (288, 580), (310, 588)], (62, 46, 40), 5)
    for x, c in ((262, (120, 160, 170)), (490, (226, 184, 110)), (782, (150, 172, 120)), (1012, (206, 130, 110))): bowl(k, x, 634, 1., c)
    k.done(); steam(im, 640, 536, t); return im
def home_(t, h, m):
    im = dining().copy(); wallclock(im, 640, 92, 46, t, h, m); glow(im, 640, 250, 620, (255, 214, 140), .34); L = .02 * math.sin(t * .9); x = 330 + 200 * L; k = Paper(im); k.done(); return im
def s_supper(t):
    """the clock above the door shows seven. Mother brings the bread; there are bowls for all"""
    dn = key(t, (1.4, 0), (1.62, 1)); im = home_(t, 7 - .03 * (1 - dn), .97 + .03 * dn); walk_ = key(t, (2.4, 0), (4.4, 1)); sm = key(t, (4.5, 0), (4.7, 1)); im2 = im
    x = 950; e2.mother(im2, x, 716, .62, t * .7, 1., 1., sm, blink(t, 3.0, 4.42, 6.4)); table(im2, t); [glow(im2, 640, 78, 90 * (1 + .3 * i), (255, 236, 180), .28 * math.exp(-max(0, t - 1.6) * 1.4) * (t > 1.6)) for i in range(2)]
    a = key(t, (0, .85), (1.2, 1)); q = np.asarray(im2.convert("RGB"), "float32"); y, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - 640) / 820, (y - 350) / 480); n = np.asarray(Image.fromarray(op.tile(3)[:360, :640]).resize((W, H), Image.BICUBIC)); v = np.clip((r + .22 * (n - .5) - .74) * 2.4, 0, 1)[..., None]; q = q * (1 - v) + np.array([250, 232, 208]) * v; im = Image.fromarray(q.clip(0, 255).astype("uint8")).convert("RGBA"); z = 1.26 - .20 * ease(t, 1.7, 4.2); w, h = W / z, H / z; return im.resize((W, H), Image.BICUBIC, box=((W - w) * .5, (H - h) * .45 * ease(t, 1.7, 4.2), (W - w) * .5 + w, (H - h) * .45 * ease(t, 1.7, 4.2) + h)).convert("RGBA")

# ---------- 4: the fourth note
def ring_(im, x, y, r, a, c=(255, 246, 212), w=5):
    """a soft ring of light: the sound goes away from its place"""
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - x, yy - y) - r; m = np.exp(-(d / w) ** 2) * a; im.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), v, "uint8") for v in c] + [(m * 255).astype("uint8")])))
def s_note(t):
    """a morning light in the dial. The clock strikes once: it is a note of the lullaby. Aya knows it"""
    N = 1.0; go = .55 * t + 3; ring = key(t, (N, 0), (N + .12, 1), (3.4, 1), (5.2, .3)); im = works(t + 9, go, (7 + 0 * t) / 12, t * .004, (255, 240, 206), low=1.0, extra=0); glow(im, 647, 227, 430, (255, 246, 214), .30 + .22 * ring)
    for i in range(3):
        u = (t - N - .55 * i) / 2.4
        if 0 < u < 1: ring_(im, 647, 227, 90 + 330 * u, .34 * (1 - u))
    X = 872; hear = key(t, (N + .1, 0), (N + .45, 1)); joy = key(t, (3.0, 0), (3.7, 1)); sh = key(t, (3.7, 0), (3.85, 1), (4.7, 1), (4.9, 0)); r = .02 * math.sin(t * 1.6)
    lv.who(im, "bolt", 404, 672, 236, {"_look": (.6 - .3 * hear, -.2 - .7 * hear), "_lid": blink(t, .6, 2.8, 4.6), "_low": .42 * joy}, [], 672, flip=True, sy=lv.breath(t, .5)); lv.who(im, "pin", 170, 664, 420, {"_look": (.8, -.1 - .4 * hear), "_lid": blink(t, .5, 3.1), "_low": .42 * joy}, [], 664, sy=lv.breath(t)); o4.tuk(im, 636, 672, 200, t, look=(.0, -.9 * hear), lid=blink(t, .7, 3.0), lamp=ring, joy=1 if t > 3.9 else 0); o4.runa(im, 1100, 672, 460, t, look=(-.9 + .2 * hear, -.5 * hear), lid=blink(t, .8, 2.7, 4.4), smile=joy, oh=.6 * hear * (1 - joy))
    hb = 540; o4.girl(im, X, 676, hb, t, pose={"_turn": -.6 * hear, "_look": (-.75 * hear, -.8 * hear * (1 - joy) + .05), "_nod": -.6 * hear * (1 - joy), "_oh": .7 * hear * (1 - joy), "_open": .55 * joy, "_lid": max(blink(t, .55, 2.75), sh), "head": .03 * math.sin(t * 1.3) * joy, "_hair": 2 * math.sin(t), "_tail": 2 * math.sin(t * .8)}); o4.dust(im, t + 9, 36, (255, 246, 214)); return push(im, t, .1, 5.4, 1.08, 1.15, .5, .7)

# ---------- 5: the forest with signs
@once
def wood(): return part(F + "forest").convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
def signpost(im, x, y, s, t, seed=1, lit=0.):
    """a post with boards that point to different sides; on them the letters are pale and hard to read"""
    shadow(im, x + 8 * s, y, 52 * s, 8 * s, .28); wooden(im, (round(x - 11 * s), round(y - 330 * s), round(x + 11 * s), round(y)), seed, (138, 98, 68)); k = Paper(im)
    for i, (v, d, a, ch) in enumerate(((-292, 1, -.05, "TA"), (-222, -1, .06, "KO"), (-152, 1, .04, "MA"))):
        a += .012 * math.sin(t * 1.3 + i); cs, sn = math.cos(a), math.sin(a); g = lambda p, q: (x + (p * cs - q * sn) * s, y + (v + p * sn + q * cs) * s); P = [(-46 * d, -26), (108 * d, -26), (142 * d, 0), (108 * d, 26), (-46 * d, 26)]; k.poly([g(*p) for p in P], ((196, 150, 102), (184, 138, 96), (204, 158, 108))[i], w=2.4 * s ** .5); [k.line([g(-34 * d, q), g(96 * d, q + 1)], (160, 118, 80), 1.4) for q in (-13, 12)]; [k.circle(*g(0, q), 3 * s, (90, 66, 54), None) for q in (-15, 15)]; c0 = 58 * d; [e2.letter(k, c, *g(c0 + (j - .5) * 38, 0), 34 * s, a, 1, tuple(int(p + (q - p) * lit * (i == 2)) for p, q in zip((120, 86, 66), (255, 236, 172)))) for j, c in enumerate(ch)]
    for i in range(7): k.line([(x + (i - 3) * 9 * s, y + 3), (x + (i - 3) * 11 * s + 4 * math.sin(t * 1.4 + i), y - (20 + 9 * (i % 3)) * s)], (104, 142, 78), 3 * s)
    k.done(); return im
def forest(t, k=1.):
    im = wood().copy(); im = fog(im, t * .8 + 5, .34 * k, c=(226, 238, 232), v=34, low=.5); return im
def s_forest(t):
    """a morning path goes into the forest. A post with three boards stands there; the crane sits down on it"""
    im = forest(t); a = min(1, t / 3.6); a = a * (2 - a); X, Y, s = 640, 610, 1.18; signpost(im, X, Y, s, t, seed=31); top = Y - 330 * s; x = -80 + (X + 80) * a; y = 90 + (top - 22 - 90) * a - 60 * math.sin(math.pi * a); land = t > 3.6; crane(im, x, y + settle(t, 3.6, 5), 96, t, .10 * math.cos(a * 3) * (1 - a), 2.6 if not land else .8, left=False)
    k = Paper(im)
    k.done(); im = fog(im, t + 44, .12, c=(236, 244, 232), v=46, low=.9); return push(im, t, .3, 7.4, 1.0, 1.14, .5, .55)

SHOTS = op.veiled("story-4-end", dict(gear=s_gear, night=s_night, supper=s_supper, note=s_note, forest=s_forest), HAZE)
POSTER = {"story-4-end": "gear"}
AI = {}
