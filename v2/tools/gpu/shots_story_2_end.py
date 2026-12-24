"""The finale of the second season (v2/STORY.md): the chain of lanterns, the tracks of the brother, the hands and the face of the mother, the second note, the city that loses its letters.
Pictures in parts/: mama-* is the painted mother of the game, street is the painted night city of the third season. The organ, Runa and the snow come from the opening."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import rig, puppets
import shots_story_1_open as op, shots_story_1_end as en, shots_story_2_open as o2
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, lay, pre, T, R, S
F = "story-2-end/parts/"
Paper, fog, crane, strip, spring, Cam, grade, behind, runa, sleeve = op.Paper, op.fog, op.crane, op.strip, op.spring, op.Cam, o2.grade, o2.behind, o2.runa, o2.sleeve
AX, RX, RH, FY = o2.AX, o2.RX_, o2.RH, o2.FY
COLD, CLEAR = np.array([.80, .82, .97]), np.array([.95, .91, .96])
def calm(t, a, b, k):
    """the time of the snow when the wind goes down from the moment a to b: the flakes slow down, they never jump"""
    s = np.linspace(0, t, 60); r = 1 - (1 - k) * np.array([ease(v, a, b) for v in s]); return float(np.trapezoid(r, s)) if t > 0 else 0.
STARS = [(r.uniform(690, 1370), r.uniform(20, 330) , r.uniform(.9, 2.3), r.uniform(0, 6.3)) for r in [np.random.default_rng(12)] for _ in range(46)]
def stars(im, f, k, t):
    if k <= 0: return im
    q = Paper(im, k)
    for x, y, s, p in STARS: X, Y = f(x, y); q.circle(X, Y, s * (.8 + .2 * math.sin(t * 1.6 + p)), (240, 243, 255), None)
    q.done()
    return im
@once
def warm_night():
    """the painted night where every lantern and window has its light again"""
    a = np.asarray(part(en.F + "snow").convert("RGB"), "float32") / 255; n = np.asarray(en.night(), "float32") / 255; w = np.clip((a[..., 0] - a[..., 2] + .02) * 4, 0, 1); w = ndimage.gaussian_filter(ndimage.maximum_filter(w, 7), 7)[..., None]; w = w * np.clip((np.arange(len(w)) - 520) / 110, 0, 1)[:, None, None]; return Image.fromarray(((n * (1 - w) + a * w) * 255).clip(0, 255).astype("uint8"))
def lit_up(box, c, k):
    im = behind(box, c); return Image.blend(im, grade(warm_night().resize((W, H), Image.BICUBIC, box=box), 1 / np.asarray(c, "float32")), k) if k > 0 else im
def lamp(im, x, y, s, v, t):
    """a lantern of the chain: its light stays small, so that one can count the lights"""
    im = o2.post(im, x, y, s, 0, t) if s > .2 else im; q = max(s, .16)
    if v <= 0: return im
    X, Y = x, y - 78 * s; glow(im, X, Y, 26 + 74 * q, (255, 206, 128), .46 * v); glow(im, X, y + 3, 14 + 60 * q, (255, 214, 146), .16 * v); k = Paper(im, min(1, v))
    if s > .2: k.poly([(x - 13 * s, y - 60 * s), (x + 13 * s, y - 60 * s), (x + 17 * s, y - 92 * s), (x - 17 * s, y - 92 * s)], (255, 240, 190), (120, 88, 62), w=2.2 * s)
    else: k.circle(X, Y, 1.5 + 9 * s, (255, 240, 192), None)
    k.done(); return glow(im, X, Y, 9 + 26 * q, (255, 232, 170), .75 * v)
# the lanterns on the way to the pass, in the points of the painted picture: near ones first
WAY = [(1000, 756, .74), (1058, 716, .54), (1078, 676, .41), (1046, 642, .31), (996, 614, .24), (958, 584, .18), (966, 552, .14), (1000, 524, .11), (1024, 496, .09)]
def valley(t, cam, soft, lit, star, sing, tau, C=COLD, k=.55, home=0.):
    """the painted pass behind the organ; lit(i) = the light of the lantern i"""
    z = 1 + (cam.z - 1) * .4; w, h = 1240 / z, 697 / z; cx, cy = 1000 + (cam.x - 640) * .4, 592 + (cam.y - 372) * .4; x0, y0 = cx - w / 2, cy - h / 2; f = lambda x, y: ((x - x0) * W / w, (y - y0) * H / h); im = lit_up((x0, y0, x0 + w, y0 + h), C, home); im = stars(im, f, star, t); im = fog(im, tau * 1.2 + 31, soft, c=(196, 210, 242), v=80)
    for i in range(len(WAY) - 1, -1, -1): x, y, s = WAY[i]; v = lit(i); im = lamp(im, *f(x, y), s * z, v * (.96 + .04 * math.sin(t * 6 + i * 2)), t)
    en.snowing(im, tau * 1.2 + 9, k); return o2.pipes(im, cam, sing, t)
def doll_at(cam): fx, fy = cam(RX, FY); rh = 800 * cam.z; return fx, fy, rh, T(fx, fy) @ S(rh / RH, rh / RH) @ T(-212, -RH)

# ---------- 1: the last key
def s_chain(t):
    """the last key: the lanterns light up one after another up to the pass, the storm goes down, the stars come out"""
    P0 = 1.15; L = lambda i: P0 + .55 + .40 * i; u = key(t, (1.5, 0), (5.2, 1)); cam = Cam(640, 404 - 112 * u, 1.17 - .15 * u); q = key(t, (4.6, 0), (7.0, 1)); all_ = key(t, (L(0), 0), (L(8), 1)); C = COLD * (1 - all_) + CLEAR * all_; tau = calm(t, 4.2, 7.0, .22)
    pr = key(t, (P0, 0), (P0 + .14, 1), (4.0, 1), (4.5, 0)); lit = key(t, (P0 + .05, 0), (P0 + .6, 1), (6.2, 1), (8.0, .5)); sing = key(t, (P0 + .2, 0), (P0 + 1.2, 1), (6.4, 1), (8.4, .35)); im = valley(t, cam, .42 * (1 - .8 * q), lambda i: key(t, (L(i), 0), (L(i) + .7, 1)), q, sing, tau, k=.6 * (1 - .75 * q), home=all_); kx = o2.KX + o2.KW * 3.5; ys = o2.heap(9)
    r0, r1 = np.array(o2.REST["ar"][0], float), np.array(o2.REST["ar"][1], float); k1 = np.array([kx, o2.KY + 8 + 9 * pr - 26 * (1 - ease(t, P0 - .16, P0 + .1))]); rh_ = r0 + (k1 - r0) * key(t, (4.1, 1), (4.7, 0)) - np.array([14, 22]) * (1 - key(t, (.2, 0), (.85, 1))); rh_ = rh_ + (r1 - r0) * key(t, (4.7, 0), (5.15, 1)); low = t > 4.75
    see = key(t, (L(0) + .1, 0), (L(0) + .5, 1)); up = key(t, (2.4, 0), (5.0, 1)); wow = key(t, (2.2, 0), (2.6, 1), (4.4, 1), (4.9, 0)); joy = key(t, (4.6, 0), (5.3, 1)); us = key(t, (7.3, 0), (7.7, 1)); fx, fy, rh, M = doll_at(cam)
    runa(im, fx, fy, rh, t, lamp=False, over=False, look=(-.95, .9 * (1 - see) + (.1 - .9 * up) * see * (1 - us)), lid=blink(t, .7, 3.4, 5.6, 7.35), oh=.75 * wow, smile=joy, turn=-.7, nod=.8 * (1 - see) - .7 * up * (1 - us), wind=.8 * (1 - .7 * q)); [sleeve(im, M, s, cam(*o2.REST[w][1])) for w, s in (("rl", -1), ("rr", 1))]
    def front(o): o2.keys(o, cam, 3, pr, lit); o.paste(o2.snow_front(o, cam, ys), (0, 0))
    op.aya(im, cam, t, x=AX, left=o2.REST["al"][1], right=tuple(rh_), hold=front, under="lr" if low else "l", pose={"_elr": cam(AX + 150, key(t, (4.7, 458), (5.15, 580))), "_look": (.9, .95 * (1 - see) + (.1 - .9 * up) * see * (1 - us)), "_turn": .5 + .35 * see, "_nod": .9 * (1 - see) - .7 * up * (1 - us), "_flat": .6 * (1 - joy), "_oh": .8 * wow, "_open": .5 * joy, "_lid": blink(t, .5, 3.0, 5.9, 7.4), "head": .05 * see, "_hair": 4 * gust(t, 430, .1) * (1 - .6 * q)})
    crane(im, *cam(1022, 216 + 1.2 * math.sin(t)), 92 * cam.z, .13, 0, 1., left=True); en.snowing(im, tau * 1.3 + 2, .8 * (1 - .8 * q)); im = fog(im, tau * 1.6 + 70, .13 * (1 - q), c=(214, 224, 246), v=130, low=.5); return grade(im, C)

# ---------- 2: the tracks
TRAIL = [(1010, 716), (858, 672), (690, 634), (598, 588), (588, 542), (622, 508), (650, 484), (646, 466), (634, 454), (630, 446)]
POSTS = [(1040, 588, 1.12), (508, 512, .60), (708, 474, .38), (598, 456, .26), (650, 446, .18)]
def depth(y): return max(.10, (y - 428) / 232)
def tracks(im, f, z):
    """boots of a boy have gone here: left, right, left; far away they are small"""
    o = Image.new("RGBA", (W * 2, H * 2), (104, 122, 176, 0)); d = ImageDraw.Draw(o); c = [np.array(p, float) for p in spring(TRAIL, 400)]; s, i, side = 0., 0, 1
    for a, b in zip(c, c[1:]):
        s += np.hypot(*(b - a)); g = depth(a[1])
        if s < 47 * g: continue
        s = 0; side = -side; v = (b - a) / max(1e-6, np.hypot(*(b - a))); n = np.array([-v[1], v[0] * .5]); x, y = f(*(a + n * 15 * g * side)); g *= z; w, h = 15 * g, 6.2 * g; sk = v[0] * 5 * g
        for dx, r, col in ((0, 1.22, (232, 238, 252, 150)), (0, 1., (112, 130, 186, 225)), (1.6 * g, .66, (92, 108, 166, 150))): d.ellipse(((x + dx - w * r) * 2, (y + (1.6 * g if r > 1.1 else 0) - h * r) * 2, (x + dx + w * r) * 2, (y + (1.6 * g if r > 1.1 else 0) + h * r) * 2), fill=col)
        x += sk * .9 + v[0] * 9 * g; y += v[1] * 9 * g + .5 * g; d.ellipse(((x - w * .62) * 2, (y - h * .62) * 2, (x + w * .62) * 2, (y + h * .62) * 2), fill=(112, 130, 186, 215))
    im.alpha_composite(o.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5))); return im
def s_tracks(t):
    """in the light of the lanterns there are tracks: the brother was here and went on. Runa smiles and gives Aya her hand"""
    u = ease(t, 0, 8.5); z = 1 + .06 * u; w, h = 1240 / z, 697 / z; cx, cy = 960, 560; C = CLEAR; x0, y0 = cx - w / 2 - 60, cy - h * .52; im = lit_up((x0, y0, x0 + w, y0 + h), C, 1.); im = stars(im, lambda x, y: ((x - x0 - 60) * W / w, (y - y0) * H / h), 1, t); im = fog(im, t * .5 + 9, .20, c=(196, 210, 240), v=50); f = lambda x, y: (640 + (x - 640) * z, 360 + (y - 372) * z)
    for x, y, s in POSTS[::-1]: im = lamp(im, *f(x, y), s * z, .96 + .04 * math.sin(t * 5 + x), t)
    im = tracks(im, f, z); en.snowing(im, t * .35 + 9, .16)
    ax, ay = f(424, 634); ah = 572 * z; rx, ry = f(748, 634); rh = 528 * z; q = rh / RH; shadow(im, rx + 8, ry - 3, 74, 9, .28); shadow(im, ax, ay - 3, 84, 9, .28); ground = im.copy()
    down = key(t, (.5, 0), (.9, 1), (2.6, 1), (3.1, 0)); far = key(t, (2.6, 0), (3.1, 1), (4.5, 1), (4.8, 0)); us = key(t, (4.5, 0), (4.85, 1)); joy = key(t, (3.5, 0), (4.2, 1)); give = key(t, (5.0, 0), (5.8, 1)); take = key(t, (5.35, 0), (6.05, 1)); sq = settle(t, 6.0, 4, 1.6, 4); P = np.array(f(594, 378 + sq)); rl = np.array([rx - 78 * q, ry - 350 * q]); rr = (rx + 92 * q, ry - 352 * q + math.sin(t * 1.5)); al = np.array(puppets.hands(ax, ay, ah, 1))
    puppets.missy(im, ax, ay, ah, t, shade=False, right=tuple(al + (P + np.array([6, 1]) - al) * take), pose={"_look": (.85, .95 * down - .35 * far + .05 * us), "_turn": .75, "_nod": .7 * down - .3 * far, "_flat": .7 * (1 - joy), "_oh": .55 * key(t, (1.0, 0), (1.4, 1), (2.8, 1), (3.3, 0)), "_open": .5 * key(t, (4.9, 0), (5.4, 1)), "_lid": blink(t, .55, 2.65, 4.75, 7.2), "head": .05, "_hair": 3 * gust(t, 430, .1), "_tail": 8 * gust(t, 430, .3)})
    runa(im, rx, ry, rh, t, lamp=False, look=(-.95, .95 * down - .4 * far + .1 * us), lid=blink(t, .5, 2.6, 4.55, 6.9), smile=joy, oh=.6 * key(t, (1.1, 0), (1.5, 1), (2.9, 1), (3.3, 0)), flat=.8 * (1 - key(t, (1.0, 0), (1.2, 1))), turn=-.6, nod=.9 * down - .4 * far + .7 * key(t, (4.9, 0), (5.15, 1), (5.4, 0)), lean=-.02 * give, left=tuple(rl + (P - rl) * give), right=rr, wind=.45)
    m = Image.new("L", (W, H)); e = ImageDraw.Draw(m); [e.polygon([(X - 110, ay + 30)] + [(X + v, ay - 9 + 5 * math.sin(v / 13 + X)) for v in range(-110, 111, 10)] + [(X + 110, ay + 30)], fill=255) for X in (ax, rx)]; im.paste(ground, (0, 0), m.filter(ImageFilter.GaussianBlur(1.6)))
    crane(im, *f(1010 - 60 * u, 236 + 12 * math.sin(t * 1.2)), 92, t, -.05, 2.2, left=True); en.snowing(im, t * .4 + 30, .22); return grade(im, C)

# ---------- 3: the hands and the face
@once
def mama(n): return pre(part(F + "mama-" + n))
EYES = ((262, 334), (346, 452))
@once
def lash():
    """where the lashes of the closed eyes are: for each column of the picture, and the place around both eyes"""
    a = mama("blink"); l = a[..., :3].mean(-1); h, w = l.shape; c = np.full(w, 280., "float32"); y, x = np.mgrid[0:h, 0:w]; m = np.zeros((h, w), "float32")
    for x0, x1 in EYES: k = [(i, 250 + int(np.argmin(l[250:300, i]))) for i in range(x0 + 6, x1 - 6) if l[250:300, i].min() < .38]; c[x0:x1] = ndimage.gaussian_filter1d(np.interp(range(x0, x1), *zip(*k)), 2, mode="nearest"); m = np.maximum(m, np.clip(np.minimum(np.minimum(x - x0, x1 - x) / 5, np.minimum(y - 230, 318 - y) / 6), 0, 1))
    return c, m
def wink(q, lid):
    """the lid with its lashes comes down over the open eye"""
    c, m = lash(); a = mama("blink"); d = 34 * (1 - lid); y, x = np.mgrid[0:q.shape[0], 0:q.shape[1]]; k = (m * np.maximum(np.clip(c[None] - d - y, 0, 1), np.clip((lid - .8) * 6, 0, 1)) * min(1, lid * 5))[..., None]; q = q * (1 - k) + a * k
    b = rig.warp(a, 0 * m, 0 * m - d); n = np.clip((8 - np.abs(y - c[None] + d - 1)) / 3, 0, 1) * np.clip((x - 284) / 5, 0, 1) * (m > 0) * np.clip((.55 - b[..., :3].mean(-1)) * 4, 0, 1) * min(1, lid * 5); return (q * (1 - n[..., None]) + b * n[..., None]).astype("float32")
def mother(im, x, y, z, t, hands, face, smile, lid):
    """the painted mother knits: first only her hands are seen, then the Fog goes up and her face is clear"""
    q = mama("calm"); q = q * (1 - smile) + mama("smile") * smile if smile > 0 else q; q = wink(q, lid) if lid > .04 else q; h, w = q.shape[:2]; v, u = np.mgrid[0:h, 0:w].astype("float32"); l = np.exp(-((u - 190) / 105) ** 2 - ((v - 670) / 130) ** 2); r = np.exp(-((u - 400) / 105) ** 2 - ((v - 765) / 110) ** 2); s, c = math.sin(t * 5.2), math.cos(t * 5.2); up = np.clip((560 - v) / 460, 0, 1)
    q = rig.warp(q, l * 6 * s - r * 5 * s + 4 * math.sin(t * .9) * up, l * 4 * c + r * 4 * s + 2.5 * math.sin(t * 1.5) * np.clip((900 - v) / 500, 0, 1)); n = np.asarray(Image.fromarray(op.tile(3)[:180, :146]).resize((w, h), Image.BICUBIC)); g = lambda a: (lambda b: b * b * (3 - 2 * b))(np.clip(a, 0, 1)); m = g((1.12 - np.hypot((u - 290) / 270, (v - 760) / 215)) * 1.9) * hands; m = np.maximum(m, g((v + 200 * (n - .5) - (620 - 1240 * face)) / 560) * g(face * 1.6) * hands); m = m * g((1020 - v) / 150); return lay(im, q * m[..., None].astype("float32"), T(x, y) @ S(z, z) @ T(-w / 2, -h))
def s_mother(t):
    """Aya strokes her scarf and remembers: the hands of her mother knit it. Now she can see her face"""
    u = ease(t, 0, 9); cam = Cam(640 + 10 * u, 334 - 8 * u, 1.14 + .05 * u); C = np.array([.96, .93, .95]); im = behind((420 + 30 * u, 190, 1620 + 30 * u, 865), C).filter(ImageFilter.GaussianBlur(2.2)); im = fog(im, t * .7 + 12, .40, c=(204, 208, 236), v=40); x = 386; a = key(t, (1.5, 0), (2.9, 1)); face = key(t, (3.4, 0), (5.4, 1)); sm = key(t, (6.0, 0), (6.6, 1)); st = math.sin(t * 1.7); b_ = 3 * math.sin(t * 1.1)
    if a > 0: glow(im, 930, 380, 480, (246, 236, 236), .66 * a); glow(im, 930, 400, 380, (255, 224, 178), .50 * a); mother(im, 940, 716 + 3 * math.sin(t * .8), .655, t, a, face, sm, blink(t, 5.75, 7.6)); im = fog(im, t * .8 + 4, .10 + .24 * (1 - a), v=40, c=(250, 236, 226), low=.6)
    see = key(t, (1.8, 0), (2.3, 1)); up = key(t, (4.1, 0), (4.8, 1)); joy = key(t, (4.9, 0), (5.7, 1)); L_, R_ = (x - 14 + 3 * st, 448 + b_ + 9 * st), (x + 92, 516 + b_)
    def hold(o): g = gust(t, 560, .3); p = [cam(x + 1, 288), cam(x + 2, 360), cam(x + 14, 430 + b_), cam(x + 44, 498 + b_), cam(x + 66 + 3 * math.sin(t * 1.3), 566 + b_), cam(x + 74 + 7 * math.sin(t * 1.3 - .6) + 5 * g, 640 + b_)]; strip(o, op.knit(), spring(p, 60), 74 * cam.z)
    op.aya(im, cam, t, x=x, left=L_, right=R_, hold=hold, tail=False, pose={"_look": (.9 * see, .95 * (1 - see) + .45 * see * (1 - up) - .15 * up), "_turn": .75 * see, "_flat": 1 - key(t, (2.6, 0), (3.6, 1)), "_open": .5 * joy, "_oh": .5 * key(t, (4.1, 0), (4.5, 1), (4.9, 1), (5.2, 0)), "_nod": 1.1 * (1 - see) - .15 * up, "_lid": max(blink(t, 1.75, 3.2), key(t, (7.0, 0), (7.2, 1), (7.8, 1), (8.0, 0))), "head": .06 * see - .02 * (1 - see), "_hair": 3 * gust(t, 560, .1)})
    en.snowing(im, t * .35 + 3, .20); return grade(im, C * (1 - .5 * a) + np.array([1.03, .96, .90]) * .5 * a)

# ---------- 4: the second note
def s_note(t):
    """nobody touches the keys, but one more note sounds in the ice. They listen; the crane flies off to where it calls"""
    N = 1.0; u = ease(t, 0, 5); cam = Cam(640, 300 - 6 * u, 1.03 + .03 * u); sing = lambda i: max(0, key(t, (N + .10 * min(i, 7 - i), 0), (N + .10 * min(i, 7 - i) + .5, 1), (3.0, 1), (4.8, .3))); lit = key(t, (N, 0), (N + .4, 1), (3.2, 1), (4.8, .4)); im = valley(t + 20, cam, .08, lambda i: 1., 1, sing, t * .35 + 40, k=.16, home=1.); ys = o2.heap(9); hear = key(t, (N + .12, 0), (N + .45, 1)); out = key(t, (2.7, 0), (3.1, 1)); fx, fy, rh, M = doll_at(cam)
    runa(im, fx, fy, rh, t, lamp=False, over=False, look=(-.8 * (1 - hear) + (.5 * hear - .1) * hear * (1 - out) + .95 * out, .1 - .9 * hear * (1 - out) - .2 * out), lid=blink(t, .6, 2.72, 4.3), oh=.7 * key(t, (N + .3, 0), (N + .6, 1), (3.3, 1), (3.7, 0)), smile=key(t, (3.7, 0), (4.3, 1)) if t > N + .3 else 1 - key(t, (N, 0), (N + .3, 1)), turn=-.7 * (1 - out), nod=-.6 * hear * (1 - out), wind=.4); [sleeve(im, M, s, cam(*o2.REST[w][1])) for w, s in (("rl", -1), ("rr", 1))]
    def front(o): o2.keys(o, cam, 5, .9 * key(t, (N, 0), (N + .14, 1), (2.6, 1), (3.1, 0)), lit); o.paste(o2.snow_front(o, cam, ys), (0, 0))
    op.aya(im, cam, t, x=AX, left=o2.REST["al"][1], right=o2.REST["ar"][1], hold=front, under="lr", pose={"_elr": cam(AX + 150, 580), "_look": (.9 * (1 - hear) + (-.2 * (1 - out) + .95 * out) * hear, .1 - .9 * hear * (1 - out) - .2 * out), "_turn": .7 * (1 - hear) + .85 * out, "_nod": -.6 * hear * (1 - out), "_oh": .7 * key(t, (N + .2, 0), (N + .5, 1), (3.2, 1), (3.6, 0)), "_open": .5 * (1 - hear) + .4 * key(t, (3.6, 0), (4.1, 1)), "_lid": blink(t, .5, 2.68, 4.4), "head": .05 * (1 - hear) + .06 * out, "_hair": 3 * gust(t, 430, .1)})
    g = max(0, t - 2.9); c = spring([(1022, 216), (1000, 150), (1090, 100), (1330, 150)], 60); i = min(1, g / 1.9) ** 1.5 * (len(c) - 1); j = min(len(c) - 2, int(i)); p = np.array(c[j]) + (np.array(c[j + 1]) - np.array(c[j])) * (i - j)
    crane(im, *cam(*p), 92 * cam.z, t if g > 0 else 0, .13 * (1 - min(1, g * 3)) - .10 * min(1, g), 2.6 if g > 0 else 1., left=g < .32); en.snowing(im, t * .4 + 60, .2); return grade(im, CLEAR)

# ---------- 5: the city below
G = 900.
# signs: word, place of the first letter, size of a letter, the ground under it, the wall (-1 left, 1 right), the moment
SIGNS = [("ATOM", 222, 258, 45, 628, -1, 2.5), ("KOMETA", 800, 250, 42, 640, 1, 3.1), ("MAMA", 474, 322, 24, 522, -1, 3.0), ("TEMA", 716, 322, 22, 505, 1, 3.6)]
def letter(k, ch, x, y, s, a=0., flat=1., c=(250, 232, 184)):
    """a wooden letter: a = how it is turned, flat = 1 upright .. .4 lying on the stones"""
    cs, sn = math.cos(a), math.sin(a); g = lambda u, v: (x + ((u - .5) * .78 * cs - (v - .5) * sn) * s, y + ((u - .5) * .78 * sn + (v - .5) * cs) * s * flat); L = [[g(*p) for p in l] for l in o2.LINES[ch]]
    for w, col in ((.27 * s, INK), (.27 * s - max(2., .075 * s), c)): [k.line(l, col, w) for l in L]; [k.circle(*l[e], w / 2, col, None) for l in L for e in (0, -1)]
def fall(y0, y1, u):
    """height and moments of a falling letter: down, one low jump, it lies"""
    T1 = math.sqrt(2 * (y1 - y0) / G); v = .26 * G * T1; T2 = 2 * v / G
    return (y0 + G * u * u / 2, 0.) if u < T1 else (y1 - v * (u - T1) + G * (u - T1) ** 2 / 2, (u - T1) / T2) if u < T1 + T2 else (y1, 1.)
def s_city(t, fly=None):
    """the crane comes down to a city at night. On the signs the letters get loose and fall on the stones one by one"""
    d = ease(t, 0, 2.4); z = 1 + .05 * ease(t, 1.5, 8); w, h = 1500 / z, 843.75 / z; x0, y0 = 960 - w / 2, (1080 - h) * (.0 + .72 * d); a = part(F + "street").convert("RGB"); s = 1500 / w; f = lambda x, y: ((x - 640) * z + 640, (y - 360) * z + 360 + (1 - d) * 170); im = a.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA"); im = fog(im, t * .6 + 3, .16 + .30 * (1 - d), c=(120, 112, 168), v=40)
    low, air = [], []; k = Paper(im)
    for n, (word, x, y, q, foot, side, t0) in enumerate(SIGNS):
        L = len(word); st = q * 1.06; bw = st * L + q * .9; X0, Y0 = x - q * .45, y - q * .85; X1, Y1 = X0 + bw, y + q * .85; sw = .012 * math.sin(t * 1.2 + n) + .02 * math.exp(-max(0, t - t0)) * math.sin(6 * t) * (t > t0); wall = X0 - q * .9 if side < 0 else X1 + q * .9; yb = Y0 - q * .55; g = lambda px, py: f(px + (py - yb) * -math.sin(sw), py)
        k.line([f(wall, yb), f(X1 - q * .2 if side < 0 else X0 + q * .2, yb)], (40, 32, 38), .11 * q); [k.line([f(v, yb), g(v, Y0)], (40, 32, 38), .06 * q) for v in (X0 + q * .6, X1 - q * .6)]; k.poly([g(X0, Y0), g(X1, Y0), g(X1, Y1), g(X0, Y1)], (92, 60, 46), w=max(1.6, .06 * q)); e = q * .13; k.poly([g(X0 + e, Y0 + e), g(X1 - e, Y0 + e), g(X1 - e, Y1 - e), g(X0 + e, Y1 - e)], (54, 48, 74), (168, 122, 76), max(1.2, .05 * q)); order = np.random.default_rng(5 + n).permutation(L)
        for i, ch in enumerate(word):
            r = np.random.default_rng(100 * n + i); cx = X0 + q * .45 + st * (i + .5); b = t0 + .62 * list(order).index(i) + .12 * r.random(); u = t - b; end = foot + (.55 * (i % 2) + r.uniform(-.15, .25)) * q; turn = r.choice([-1, 1]) * r.uniform(.25, .8); vx = ((i - (L - 1) / 2) * 30 + r.uniform(-9, 9)) * q / 40
            if u < .0:                                                                 # it still holds, then one side comes off
                letter(k, ch, *g(cx, y), q * z, 0); continue
            hang = .42 * (1 if turn > 0 else -1) * (1 - math.exp(-5 * u) * math.cos(11 * u)); letter(k, ch, *g(cx, y), q * z, 0, 1, (74, 68, 98)) if u > .5 else None
            if u < .5: air.append((ch, *g(cx, y + 2 * u * q * .2), q * z, hang * u / .5 if u < .1 else hang, 1.)); continue
            yy, jump = fall(y + q * .2, end, u - .5); T1 = math.sqrt(2 * (end - y - q * .2) / G); e_ = min(u - .5, T1 * 1.52); lie = ease(jump, .15, 1.) if jump > 0 else 0; low.append((*f(cx + vx * e_ + 4, end + q * .14), q * (.25 + .30 * min(1, (u - .5) / T1)) * z, .34 * min(1, (u - .5) / T1))); air.append((ch, *f(cx + vx * e_, yy), q * z, hang + turn * e_, 1 - .42 * lie))
    k.done(); [shadow(im, x, y, r, max(2, r * .26), v) for x, y, r, v in low]; k = Paper(im); [letter(k, *v) for v in air]; k.done()
    t = t if fly is None else fly; c = spring([(470, -60), (570, 110), (700, 190), (690, 270), (650, 318)], 60); i = min(1, t / 4.6); i = i * (2 - i) * (len(c) - 1); j = min(len(c) - 2, int(i)); p = np.array(c[j]) + (np.array(c[j + 1]) - np.array(c[j])) * (i - j); crane(im, p[0] + 9 * math.sin(t * .9), p[1] + 8 * math.sin(t * 1.4), 116 - 38 * ease(t, 0, 4), t, .12 * (1 - ease(t, 2, 4.5)), 2.3, left=False); im = fog(im, t * .8 + 50, .12, c=(150, 138, 190), v=50, low=.8); return im

SHOTS = op.veiled("story-2-end", dict(chain=s_chain, tracks=s_tracks, mother=s_mother, note=s_note, city=s_city), o2.STORM)
POSTER = {"story-2-end": "mother"}
AI = {}
