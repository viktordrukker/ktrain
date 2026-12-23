"""How a house is built: pit, foundation, walls, slab, roof, windows. Aya and the excavator are puppets cut from the paintings, the building itself is the exact cutaway of scenes.py."""
import functools, math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy import ndimage
import scenes as sc, alive, rig
from kit import Ink, INK, once, ease, camera, part, sprite, fit, shadow, put
from rig import key, fall, settle, blink, shape, disc, spread, lay, at, T, R, S, Part, Rig, pre
W, H = 1280, 720; X0, ww, wh, TOP, SY, FX, FW, FB, PX, PW, PB = sc.X0, sc.ww, sc.wh, sc.TOP, sc.SY, sc.FX, sc.FW, sc.FB, sc.PX, sc.PW, sc.PB
SKIN, LASH = (252, 226, 206), (40, 32, 36)

# ---------- puppets
def stroke(a, pts, w=2.6, c=(26, 22, 26)):
    """an ink line on the cut edge"""
    h, wd = a.shape[:2]; m = Image.new("L", (wd * 2, h * 2)); ImageDraw.Draw(m).line([(x * 2, y * 2) for x, y in pts], fill=255, width=round(w * 2), joint="curve"); m = (np.asarray(m.resize((wd, h), Image.BOX), "float32") / 255)[..., None]; return a * (1 - m) + np.array([*(v / 255 for v in c), 1], "float32") * m
def cutout(im, area, dark=105, gaps=None, solid=None):
    """the figure on a painted background: everything that the paint cannot reach through the ink line"""
    a = np.asarray(im.convert("RGB"), "float32"); ink = ndimage.binary_dilation(a.max(-1) < dark); m = shape(im.size, area, .01) > .5; free = ~ink | ~m; lab, _ = ndimage.label(free); bg = np.isin(lab, np.unique(lab[~m])); f = ~bg & m
    f = ndimage.binary_opening(f, iterations=2); lab, n = ndimage.label(f); f = lab == 1 + np.argmax(ndimage.sum(f, lab, range(1, n + 1)))
    if gaps is not None: f = ndimage.binary_fill_holes(f) & (sum(shape(im.size, g, .01) for g in gaps) < .5)
    if solid: f |= shape(im.size, solid, .01) > .5
    return np.dstack([a / 255, np.ones(a.shape[:2])]).astype("float32") * ndimage.gaussian_filter(f.astype("float32"), .6)[..., None]
def lids(spots, hair=None):
    """Aya's eyes: skin comes down, the lash line goes with it. hair = (y where it begins to move, y of the tips, x of the face): the wind lifts the tips, the face stays"""
    def paint(p, pose):
        a = closed(p, pose); g = pose.get("_hair", 0)
        if not hair or abs(g) < .05: return a
        y0, y1, xf = hair; h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype("float32"); q = np.clip((y + p.y - y0) / (y1 - y0), 0, 1) ** 1.6 * np.clip((xf - x - p.x) / 34, 0, 1); a = np.pad(a, ((0, 0), (0, 0), (0, 0))); return rig.warp(a, g * q + .22 * g * q * np.sin(pose.get("_phase", 0) + (x + p.x) / 22), -.25 * abs(g) * q)
    def closed(p, pose):
        f = pose.get("_lid", 0)
        if f < .04: return p.a
        a = p.a; h, w = a.shape[:2]; k = 4; im = Image.new("RGBA", (w * k, h * k), (*SKIN, 0)); d = ImageDraw.Draw(im); f = min(1, f)
        for cx, cy, rx, ry, slope in spots:
            cx, cy = cx - p.x, cy - p.y; low = lambda u: cy + slope * u * rx + ry * (.62 + .30 * (1 - u * u)); up = lambda u: cy + slope * u * rx - ry * (1.28 - .30 * u * u); us = np.linspace(-1.12, 1.12, 17); line = [((cx + u * rx) * k, (up(u) * (1 - f) + low(u) * f) * k) for u in us]
            d.polygon([((cx + u * rx) * k, (up(u) - 1.5) * k) for u in us] + line[::-1], fill=(*SKIN, 255)); d.line(line, fill=(*LASH, 255), width=round(max(2.2, ry * .17) * k), joint="curve")
        o = pre(im.resize((w, h), Image.LANCZOS)); return o * a[..., 3:] + a * (1 - o[..., 3:])
    return paint
def flat(a, poly, c, hole, w=0, seed=4):
    """paints the uncovered place with one even watercolour"""
    m = (shape(a.shape[1::-1], poly) * hole)[..., None]; v = 1 + .05 * (alive.spots(seed)[:a.shape[0], :a.shape[1]] - .5)[..., None]; q = np.dstack([np.broadcast_to(np.array(c, "float32") / 255, a.shape[:2] + (3,)) * v, np.ones(a.shape[:2])]).astype("float32"); return a * (1 - m) + q * m
def puppet(body, head, hd, neck, arm, spots, anchor, height, scarf=None, behind=False, hair=None, coat=None):
    """arm = (shoulder, elbow, hand, picture of the upper part, picture of the lower part); the body is already without holes"""
    A, E, Hn, up, fo = arm; r = Rig(anchor, height); parts = [("body", body, anchor, None)] + ([("scarf", scarf[1], scarf[0], "body")] if scarf else []) + [("head", hd, neck, "body")]; arms = [("up", up, A, "body"), ("fo", fo, E, "up")]
    for q in (arms + parts if behind else parts + arms): r.add(*q)
    r.p["up"].parent = "body"; r.arms["arm"] = ("up", "fo", Hn); r.paint["head"] = lids(spots, hair)
    if coat: r.paint["body"] = lambda p, pose: billow(p, pose, *coat)
    if scarf: r.paint["scarf"] = lambda p, pose: rig.cloth(p, pose.get("_tail", 0), scarf[0][1] + 20, 2.2 * min(1, abs(pose.get("_tail", 0)) / 6), pose.get("_phase", 0))
    return r
def billow(p, pose, y0, y1, xb):
    """the back of the coat fills with air: only the edge moves"""
    g = pose.get("_coat", 0)
    if abs(g) < .05: return p.a
    h, w = p.a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype("float32"); q = np.clip((y + p.y - y0) / (y1 - y0), 0, 1); return rig.warp(p.a, -g * np.sin(math.pi * q ** 1.5) * np.clip((xb - x - p.x) / 40, 0, 1))
def behead(a, head, neck, c, xs):
    """cuts the head off; under it the scarf goes on for a few pixels"""
    n = a.shape[1::-1]; mh = shape(n, head); hd = a * mh[..., None]; b = a * (1 - ndimage.grey_dilation(mh, 3))[..., None]; k = ndimage.binary_dilation((a[..., 3] > .5) & (mh < .02), iterations=13) & (mh > 0); k[:int(neck[1]) - 40] = 0; k[:, :xs[0]] = 0; k[:, xs[1]:] = 0; band = ndimage.gaussian_filter(k.astype("float32"), .6) * a[..., 3]; return flat(b, [(0, 0), (W, 0), (W, H), (0, H)], c, band), hd
COAT, COAT2, TROUSER, WOOL = (228, 180, 92), (196, 148, 72), (82, 110, 98), (150, 66, 54)
@once
def kneel():
    """Aya on her knees; the far arm can reach out"""
    a = cutout(part("house/parts/tilt"), [(326, 215), (330, 120), (376, 55), (455, 36), (545, 66), (584, 150), (578, 215), (560, 292), (516, 275), (524, 320), (512, 390), (520, 425), (560, 470), (566, 500), (606, 555), (610, 620), (560, 632), (520, 632), (480, 654), (400, 655), (290, 628), (150, 612), (120, 592), (145, 545), (205, 500), (212, 470), (225, 400), (292, 310), (304, 235)])
    n = a.shape[1::-1]; b, r_ = a[..., 2], a[..., 0]; x = np.arange(W)[None]; a = a * (1 - ((b > r_ + .02) & (r_ > .45) & (x > 540)))[..., None]
    pf = [(470, 432), (490, 428), (503, 420), (514, 447), (540, 474), (536, 482), (546, 503), (560, 516), (584, 546), (577, 554), (563, 540), (550, 552), (528, 549), (512, 530), (508, 519), (488, 508), (478, 478)]; pu = [(486, 322), (503, 322), (505, 432), (470, 446), (479, 400)]; mf, mu = shape(n, pf), shape(n, pu); fo = a * (mf * (1 - ((a[..., 1] - r_ > .03) & (np.arange(H)[:, None] > 505))))[..., None]
    fo = stroke(fo, [(474, 474), (487, 508)]); s = Image.new("RGBA", (W, H)); k = Ink(s); k.poly([(474, 330), (476, 318), (486, 311), (498, 316), (502, 330), (509, 430), (503, 446), (482, 450), (470, 436)], (222, 176, 82), w=2.6); k.done(); up = pre(s); fo = flat(fo, [(474, 422), (502, 420), (508, 446), (480, 452)], (222, 176, 82), 1.)
    hole = ndimage.grey_dilation(np.minimum(1, mf + mu), 9); knee = shape(n, [(462, 484), (482, 495), (520, 509), (560, 528), (582, 545), (596, 566), (597, 600), (520, 620), (470, 560)]); body = a * (1 - hole * (1 - knee))[..., None]; body = flat(body, [(0, 0), (W, 0), (W, H), (0, H)], (58, 86, 78), hole * knee); body = stroke(body, [(474, 490), (520, 509), (560, 528), (581, 545)], 2.6)
    body = flat(body, [(462, 296), (499, 296), (500, 316), (497, 388), (501, 440), (505, 480), (507, 508), (456, 508)], (204, 160, 70), 1 - body[..., 3]); body = flat(body, [(484, 318), (500, 316), (497, 388), (501, 440), (505, 480), (507, 508), (488, 508), (484, 440)], (222, 180, 88), (np.abs(body[..., :3] * 255 - np.array([204, 160, 70])).max(-1) < 14) * 1.); body = stroke(body, [(499, 300), (500, 318), (497, 388), (501, 438), (505, 480), (506, 503)], 2.4) * 1.
    head = [(340, 200), (335, 170), (345, 135), (375, 75), (455, 40), (540, 65), (585, 150), (580, 220), (556, 290), (505, 263), (485, 273), (468, 268), (443, 245), (425, 240), (398, 236), (372, 222), (352, 203)]; body, hd = behead(body, head, (440, 250), WOOL, (358, 500)); body = flat(body, [(412, 215), (440, 225), (462, 262), (448, 262), (424, 242)], (232, 178, 156), shape(n, head) * (body[..., 3] > .3))
    return puppet(body, None, hd, (440, 250), ((488, 326), (490, 435), (560, 535), up, fo), [(484, 196, 19, 15.5, .02), (533, 203, 9.5, 14, .10)], (400, 640), 600, behind=True, hair=(130, 270, 455))
@once
def aya():
    """Aya on her feet, turned to the right"""
    g = np.asarray(part("house/parts/aya").convert("RGB")).min(-1) < 225; q = pre(sc.sprite("house/parts/aya")); a = np.zeros((H, W, 4), "float32"); ys, xs = np.where(q[..., 3] > .5); y, x = np.where(g.any(1))[0][0] - ys.min(), np.where(g.any(0))[0][0] - xs.min(); a[y:y + q.shape[0], x:x + q.shape[1]] = q; n = (W, H)
    pu = [(580, 238), (588, 214), (602, 202), (615, 206), (627, 226), (631, 245), (630, 300), (627, 318), (616, 326), (596, 326), (583, 318), (580, 270)]; pf = [(580, 296), (594, 286), (616, 286), (629, 296), (633, 330), (640, 362), (635, 372), (637, 388), (641, 412), (638, 430), (630, 434), (616, 428), (608, 420), (604, 396), (598, 382), (588, 368), (582, 330)]
    mu, mf = shape(n, pu), shape(n, pf); up, fo = a * mu[..., None], a * mf[..., None]; up = stroke(up, [(582, 304), (580, 268), (582, 238), (590, 214), (603, 202), (616, 207), (627, 226), (631, 250), (630, 300)]); fo = stroke(fo, [(582, 312), (584, 332), (590, 368), (599, 382), (606, 398), (609, 420)])
    ps = [(655, 218), (688, 218), (700, 260), (712, 330), (714, 418), (676, 420), (675, 330), (664, 262)]; ms = shape(n, ps); sf = a * ms[..., None]; hole = np.minimum(1, ndimage.grey_dilation(mu + mf, 7)); hs = ndimage.grey_dilation(ms, 3); body = a * (1 - hs * (np.arange(W)[None] > 677))[..., None]; hole = np.maximum(hole, hs * (np.arange(W)[None] <= 677))
    body = flat(body, [(574, 190), (680, 190), (680, 372), (574, 372)], COAT, hole); body = flat(body, [(560, 371), (680, 371), (680, 388), (560, 388)], (212, 164, 84), hole); body = flat(body, [(560, 387), (680, 387), (680, 440), (560, 440)], TROUSER, hole)
    body = stroke(body, [(578, 228), (577, 262), (578, 300), (577, 318), (570, 342), (562, 372)]); body = stroke(body, [(567, 369), (600, 372), (636, 371), (678, 371)], 2); body = stroke(body, [(567, 383), (600, 387), (640, 389), (678, 388)], 2.4); body = stroke(body, [(668, 225), (674, 262), (678, 330), (678, 420)], 2.4)
    head = [(538, 159), (536, 90), (565, 35), (615, 8), (670, 22), (704, 70), (702, 90), (696, 125), (696, 166), (672, 166), (650, 160), (643, 171), (625, 160), (560, 159)]; body, hd = behead(body, head, (632, 164), WOOL, (574, 666))
    return puppet(body, None, hd, (632, 164), ((605, 226), (605, 306), (622, 418), up, fo), [(653.5, 99, 11.5, 12.5, .0), (681, 100, 4, 11, .0)], (632, 712), 700, scarf=((672, 222), sf), hair=(70, 168, 640), coat=(240, 384, 600))
def girl(im, x, foot, h, pose=None, hand=None, bend=-1, shade=True, **k):
    r = aya(); pose = dict(pose or {}); w = pose.pop("wind", None)
    if w is not None:                                                                                       # one wind for the whole picture: hair answers first, then the coat, the scarf comes last and swings over
        f = -1 if k.get("flip") else 1; pose["_hair"] = f * 9 * (alive.gust(w, x, .1) - .3); pose["_coat"] = 6 * (alive.gust(w, x, .2) - .2); q = alive.follow(lambda v: alive.gust(v, x, .15), w, 7, .28) - .3; pose["scarf"] = -f * .16 * q; pose["_tail"] = f * 20 * q; pose["_phase"] = w * 6
    shade and shadow(im, x, foot, h * .17, 7, .24); M = r.root(x, foot, h, **k)
    if hand: pose = r.reach(M, pose, "arm", hand, bend)
    return r.draw(im, M, pose)
def arm(x, foot, h, ang, ext=.94, flip=False):
    """where the hand is when the arm points by ang degrees: -90 down, 0 forward, 60 up"""
    z = h / 700; f = -1 if flip else 1; l = 192 * z * ext; a = math.radians(ang); return x + f * (-27 * z + l * math.cos(a)), foot - 486 * z - l * math.sin(a)
def life(t, look=0., wind=1.): return {"head": look + .018 * math.sin(t * 1.1), "wind": t * wind}

# ---------- the toy house and its mud
@once
def toy():
    """the leaning toy house, set upright and completed under the mud; around (950, 620)"""
    a = np.asarray(part("house/parts/tilt").convert("RGB").rotate(24, Image.BICUBIC, center=(950, 620)), "float32") / 255; a = np.dstack([a, np.ones((H, W))]).astype("float32"); edge = [(797, 640), (820, 640), (850, 652), (868, 646), (880, 638), (895, 634), (912, 638), (929, 628), (960, 616), (982, 596), (1000, 578), (1050, 565), (1058, 548), (1076, 538)]; bot = lambda x: 652 + (x - 797) * .03 if x < 929 else 656 - (x - 929) * .15
    for x in range(794, 1078):
        y0 = int(np.interp(x, *zip(*edge))) - 4; y1 = round(bot(x)); n = 8 if x < 929 or x > 1056 else 30
        for y in range(y0, y1 + 3): a[y, x] = a[y - n, x]
    m = shape((W, H), [(768, 461), (800, 416), (858, 340), (867, 319), (906, 312), (918, 317), (990, 340), (1030, 370), (1070, 405), (1105, 434), (1101, 447), (1071, 451), (1075, 634), (929, 656), (797, 652), (795, 467), (776, 467)]); return a * m[..., None]
@once
def front_mud(): return np.asarray(part("house/parts/clean").convert("RGB"), "float32")
@once
def bumps():
    """the mud that the house has pushed up"""
    top = [(792, 592), (812, 586), (830, 600), (850, 620), (866, 611), (890, 617), (900, 628), (935, 630), (965, 627), (985, 615), (1010, 608), (1060, 619), (1080, 604), (1100, 600), (1116, 610), (1136, 628)]; a = pre(part("house/parts/tilt").convert("RGB")); m = shape((W, H), top + [(1150, 640), (1120, 668), (820, 662), (780, 640), (770, 610)], 1); y = np.arange(H)[:, None]; x = np.arange(W)[None]; m = m * np.clip((664 - y) / 24, 0, 1) * np.clip((x - 772) / 22, 0, 1) * np.clip((1148 - x) / 24, 0, 1); return a * m[..., None], top
def tilt_scene(t):
    """Aya puts the toy house on the mud, lets it go; it slowly leans over and sinks"""
    a0 = 1.9; q = key(t, (a0 + .3, 0), (a0 + 1.9, 1)); k = q ** 1.6; an = math.radians(24) * k + settle(t, a0 + 1.85, .02, 1.6); im = alive.sway(part("house/parts/clean").convert("RGB"), lambda x, y: (alive.blow(t, x, y, 560, 720, 8) * min(1, max(0, (640 - x) / 80, (x - 1200) / 60)), 0)); im = sky_clean()(im, t); im = alive.shade(im, t, .09, top=320)
    dy = -fall(t, .1, .9, 46, .0) + 0 * k; clean = im.copy(); lay(im, toy(), T(950, 620 + dy) @ R(an) @ T(-950, -620)); b, top = bumps(); flat = lambda x: 640 + 8 * math.sin((x - 797) / 60) * 0 - (x - 797) * .05; edge = [(x, flat(x) * (1 - k) + y * k + 3) for x, y in top]
    m = shape((W, H), [(760, 640), *edge, (1170, 640), (1170, 719), (760, 719)], 1.); s = np.asarray(clean.convert("RGB"), "float32"); d = np.asarray(im.convert("RGB"), "float32"); d = d + (s - d) * m[..., None]; im = Image.fromarray(d.clip(0, 255).astype("uint8")).convert("RGBA"); lay(im, b * ease(k, .1, .6), T(0, (1 - k) * 14))
    z = Ink(im, .8 * min(1, max(0, (t - .9) / .3)) * (1 - ease(t, 1.7, 2.3)));
    for i in (0, 1): z.line([(950 + (175 + 26 * i + 22 * (t - .9)) * math.cos(u), 640 + (24 + 5 * i) * math.sin(u)) for u in np.linspace(.35, 2.8, 24)], (120, 100, 84), 2)
    z.done(); r = kneel(); hold = key(t, (0, 1), (1.7, 1), (2.5, 0)); sad = key(t, (3.0, 0), (4.0, 1)); M = r.root(505, 660, 600, lean=.05 * hold + .012 * math.sin(t * .9), sy=1 + .006 * math.sin(t * 2.6)); pose = {"head": .065 * key(t, (1.9, 0), (3.6, 1)) - .03 * hold + .015 * math.sin(t * 1.2), "_lid": blink(t, 1.2, 2.75, 4.7), "_hair": 11 * (alive.gust(t, 490, .1) - .3), "_phase": t * 6}; g = at(T(950, 620 + dy) @ R(an) @ T(-950, -620), (797, 500)); 
    if hold > 0: far = r.reach(M, pose, "arm", (g[0] + 6, g[1]), 1); pose = {**pose, "up": far["up"] * hold, "fo": far["fo"] * hold}
    shadow(im, 490, 652, 260, 10, .20); r.draw(im, M, pose); zoom = key(t, (2.6, 1.04), (4.6, 1.42)); return camera(im, zoom, key(t, (2.6, .5), (4.6, .57)), key(t, (2.6, .5), (4.6, .42)))
@once
def sky_clean(): return alive.moving_sky(part("house/parts/clean"), 128)


# ---------- the excavator
@once
def digger():
    """body, boom, stick and bucket turn around their own pins; the long cylinders are drawn anew between the pins"""
    g = np.asarray(part("house/parts/digger").convert("RGB")).min(-1) < 225; q = pre(sc.sprite("house/parts/digger", ((720, 330), (900, 330), (780, 145), (832, 150), (822, 158), (952, 310), (962, 345), (985, 398), (975, 385)))); a = np.zeros((H, W, 4), "float32"); ys, xs = np.where(q[..., 3] > .5); y, x = np.where(g.any(1))[0][0] - ys.min(), np.where(g.any(0))[0][0] - xs.min(); a[y:y + q.shape[0], x:x + q.shape[1]] = q; n = (W, H); a *= (1 - ((a[..., :3].min(-1) > .93) & (np.arange(W)[None] > 700)))[..., None]
    boom = [(488, 332), (545, 235), (575, 185), (600, 160), (640, 146), (672, 140), (700, 158), (840, 172), (872, 180), (886, 192), (888, 212), (874, 226), (845, 234), (700, 238), (668, 250), (640, 300), (625, 330), (585, 385), (560, 378), (545, 365)]; stick = [(832, 98), (846, 90), (872, 102), (888, 124), (930, 196), (950, 204), (956, 222), (1000, 330), (1002, 346), (1022, 392), (1024, 410), (1006, 420), (978, 428), (972, 452), (956, 458), (946, 440), (930, 400), (842, 240), (838, 180), (840, 130)]
    bucket = [(948, 436), (980, 424), (1006, 412), (1024, 402), (1028, 418), (1024, 452), (1072, 480), (1160, 600), (1160, 625), (1040, 625), (985, 600), (950, 570), (944, 520), (958, 500), (946, 480)]; cyl = [(676, 138), (800, 96), (900, 82), (838, 118), (812, 126), (700, 160)]
    mb, ms, mk, mc = (shape(n, v) for v in (boom, stick, bucket, cyl)); r = Rig((530, 640), 540); up = np.arange(H)[:, None] < 459; body = a * ((1 - np.clip(ndimage.grey_dilation(mb + ms + mk + mc, 3), 0, 1)) * (((np.arange(W)[None] < 668) & ~((np.arange(W)[None] > 634) & (np.arange(H)[:, None] < 158))) | ((np.arange(H)[:, None] > 455) & (np.arange(W)[None] < 800))))[..., None]; body = flat(body, [(478, 166), (632, 164), (640, 230), (648, 250), (630, 285), (604, 316), (598, 340), (585, 386), (560, 372), (478, 330)], (206, 214, 214), 1 - body[..., 3]); body = stroke(body, [(488, 334), (560, 370), (604, 392)], 3); body = stroke(body, [(632, 164), (640, 230), (647, 248), (630, 285), (606, 316), (599, 340), (586, 386)], 3)
    r.add("under", body * (1 - up)[..., None], (530, 640)); r.add("body", body * up[..., None], (475, 458)); r.add("stick", a * ms[..., None], (872, 203), "boom"); r.add("bucket", a * mk[..., None], (965, 443), "stick"); r.add("boom", a * (mb * (1 - mc))[..., None], (560, 345), "body"); return r
def facing(im, M, c, load, z):
    """the moment when the excavator looks at us: drawn anew from the front, with the same colours. c from -.4 to .4: where the boom points"""
    k = Ink(im); P = lambda *q: [at(M, (475 + u, v)) for u, v in q]; Y, Y2, G_, B = (255, 226, 142), (244, 200, 112), (216, 224, 224), (206, 176, 158); d = 150 * c; w = 3 * z
    k.poly(P((-136, 368), (136, 368), (142, 384), (142, 452), (132, 462), (-132, 462), (-142, 452), (-142, 384)), Y, w=w).poly(P((-142, 440), (142, 440), (142, 452), (132, 462), (-132, 462), (-142, 452)), Y2, w=w * .7)
    k.poly(P((-118, 168), (30, 168), (36, 372), (-124, 372)), G_, w=w).poly(P((-104, 184), (18, 184), (22, 330), (-108, 330)), (190, 220, 232), w=w * .7).line(P((-84, 300), (-44, 204)), (236, 246, 248), 3 * z).line(P((-60, 306), (-26, 224)), (236, 246, 248), 2 * z)
    k.poly(P((44, 392), (100, 392), (92 + d * .5, 150), (48 + d * .5, 150)), Y, w=w).poly(P((50 + d * .5, 104), (88 + d * .5, 104), (92 + d, 440), (44 + d, 440)), Y, w=w).line(P((69 + d * .5, 128), (68 + d, 420)), (150, 140, 120), 7 * z)
    if load > .02: k.poly(P((20 + d, 470), (44 + d, 470 - 26 * load), (94 + d, 470 - 30 * load), (118 + d, 470)), SOIL, w=1.6)
    k.poly(P((8 + d, 462), (130 + d, 462), (122 + d, 580), (16 + d, 580)), B, w=w); [k.poly(P((u + d, 578), (u + 15 + d, 578), (u + 11 + d, 602), (u + 4 + d, 602)), (150, 128, 116), w=w * .6) for u in (20, 48, 76, 104)]; k.done(); return at(M, (545 + d, 600))
def dig(im, x, foot, h, boom=0, stick=0, bucket=0, turn=1., load=0, shake=0):
    """turn from 1 to -1: the upper part turns to the other side. The cabin is a box, so it never gets thin: its two sides change into each other while the boom points at us.
    load: how much soil is in the bucket. Returns the place of the bucket teeth"""
    r = digger(); M = r.root(x, foot, h); shadow(im, x - 8 * h / 540, foot, h * .52, 9, .28); r.draw(im, M, {}, only=("under",)); c = math.sin(math.pi / 2 * max(-1, min(1, turn))); pose = {"body": (shake, 0, 0, math.copysign(.66 + .34 * abs(c), c), 1)}
    if abs(c) < .40: return facing(im, M, c, load, h / 540)
    r.draw(im, M, pose, only=("body",)); near = 1 - abs(c); pose = {"body": (shake, 0, 10 * near, c, 1 + .06 * near), "boom": boom, "stick": stick, "bucket": bucket}
    r.draw(im, M, pose, only=("stick",))
    if load > .02: K = r.mat(M, pose, "bucket"); k = Ink(im); k.poly([at(K, p) for p in ((1052, 480), (1080, 470 - 26 * load), (1112, 505 - 34 * load), (1150, 560 - 22 * load), (1148, 604), (1080, 560))], (128, 92, 66), w=1.6); k.done()
    r.draw(im, M, pose, only=("bucket", "boom")); B, K = r.mat(M, pose, "boom"), r.mat(M, pose, "stick"); p, q = at(B, (676, 151)), at(K, (850, 114)); z = h / 540; k = Ink(im); m = (p[0] + (q[0] - p[0]) * .68, p[1] + (q[1] - p[1]) * .68); k.tube([p, q], (196, 200, 202), 9 * z).tube([p, m], (242, 200, 110), 19 * z).circle(*q, 9 * z, (150, 140, 120), w=1.2); k.done(); return at(r.mat(M, pose, "bucket"), (1140, 610))

# ---------- the cutaway
@once
def sky(): return alive.moving_sky(sc.plate(), 150)
def scene(t, bird=None, warm=None, **k):
    """the place where the house is built, with sailing clouds and their shadows"""
    band = {500: 1., 540: 1.}; im = alive.sway(sc.plate().copy(), lambda x, y: (-6.5 * band.get(y, 0) * (alive.gust(t, x) - .25) * (1 if y < 520 else min(1, max(0, PX - 20 - x, x - PX - PW - 20) / 60)), 0), 20, (0, 480, W, 580)); im = sky()(im, t); im = alive.shade(im, t, .08, top=300)
    if bird: q = Ink(im, .9); alive.bird(q, *bird(t), t, glide=(t % 2.2) > 1.3); q.done()
    q = Ink(im, .9); alive.leaves(q, t + 9, 3, 8, area=(0, 60, W, 470)); q.done(); return sc.build(bg=im, **k)
def dust(im, xs, y, u, s=.6): [alive.puff(im, x, y, u, s, seed=i + 2) for i, x in enumerate(xs)]; return im
GX = PX + 176                                                                                               # to the right of it the pit is ready
SOIL = (128, 92, 66)
def pit_scene(t):
    """the excavator takes the last soil out of the pit, two scoops; Aya waves to it"""
    n = 0 if t < 2.85 else 1; u = t - 2.85 * n - .15; done = [key(t, (.75, 0), (1.25, .5)), key(t, (3.6, .5), (4.1, 1))][n]; im = scene(t + 4, pit=1.); depth = PB - 534; pl = sc.plate(); x1 = GX; cut = 534 + round(depth * done)
    if done < 1: q = pl.crop((PX, 534, x1, PB + 2)).crop((0, cut - 534, x1 - PX, PB + 2 - 534)); im.paste(q, (PX, cut)); d = ImageDraw.Draw(im); d.line([(PX, cut), (x1, cut), (x1, PB)], fill=INK, width=2)
    sc.heap(im, .55 + .2 * key(t, (2.25, 0), (2.65, 1)) + .2 * key(t, (5.1, 0), (5.5, 1)), 84); D = 200; deep = [.20, .42][n]
    boom = key(u, (0, -.18), (.55, .10 + deep), (1.1, -.16 + deep * .3), (1.4, -.26), (2.1, -.22), (2.69, -.18)); stick = key(u, (0, -.34), (.55, -.10), (1.1, .30), (1.4, .52), (2.1, .46), (2.69, -.34)); bucket = key(u, (0, -.1), (.55, .1), (1.1, .75), (1.86, .75), (2.1, -.6), (2.69, -.1)); turn = key(u, (1.2, 1), (1.88, -1), (2.08, -1), (2.69, 1)); load = key(u, (.6, 0), (1.1, 1), (1.9, 1), (2.1, 0))
    tip = dig(im, 256, 541, D, boom, stick, bucket, turn, load, .006 * math.sin(t * 31) * (.5 < u < 1.1))
    alive.puff(im, tip[0], tip[1], u - .55, .5, SOIL, seed=3 + n); alive.puff(im, 84, 500, u - 2.1, .75, SOIL, seed=5 + n)
    if 1.88 < u < 2.46:
        q = Ink(im)
        for i in range(9): g = u - 1.9 - i * .025; y = 478 + 520 * g * g; (g > 0 and y < 508) and q.circle(84 + 9 * (i % 5 - 2) + 4 * math.sin(i * 7), y, 4 + i % 3, SOIL, w=1)
        q.done()
    w = key(t, (.5, 0), (1.1, 1), (5.6, 1), (6.2, .8)); s = math.sin(t * 6.2); girl(im, 1090, 547, 250, {**life(t, .02 - .05 * w), "_lid": blink(t, 1.6, 4.1, 5.9)}, arm(1090, 547, 250, -84 + 122 * w + 15 * s * w, .99, True), 1, flip=True, lean=.012 * s * w, sy=1 + .005 * math.sin(t * 2.4))
    return camera(im, key(t, (0, 1.03), (5.6, 1.03), (7, 1.07)), key(t, (0, .5), (6, .52)), .6)
def base_scene(t):
    """grey concrete flows into the pit and becomes the foundation"""
    k = key(t, (.7, 0), (3.6, 1)); im = scene(t + 9, base=min(k, .9999)); g = key(t, (3.65, 0), (4.4, 1)); im = Image.blend(im, scene(t + 9, base=1), g) if g > 0 else im; level = FB - (FB - TOP) * k; q = Ink(im); fx = 700
    if .45 < t < 4.0:
        top = 300; end = min(level + 2, top + 900 * (t - .45) ** 2); beg = top if t < 3.45 else top + 900 * (t - 3.45) ** 2
        if end > beg + 4: w = lambda y: 13 + 2.5 * math.sin(y / 19 - t * 16); ys = np.linspace(beg, end, 14); q.poly([(fx - w(y), y) for y in ys] + [(fx + w(y + 9), y) for y in ys[::-1]], (168, 168, 164), w=2)
        if .85 < t < 3.75 and k < 1: q.poly([(fx + (58 + 6 * math.sin(t * 5)) * math.cos(a), level + 2 - 11 * max(0, math.sin(a))) for a in np.linspace(0, math.pi, 14)], (168, 168, 164), w=2)
    q.poly([(fx - 30, 150), (fx + 30, 150), (fx + 19, 304), (fx - 19, 304)], (214, 158, 66), w=2.6).line([(fx, 0), (fx, 152)], (70, 62, 58), 4).box(fx - 40, 138, fx + 40, 160, (188, 132, 52), 4); q.done()
    n = key(t, (3.7, 0), (4.2, 1)); girl(im, 238, 547, 250, {**life(t, .10 * (1 - n)), "_lid": blink(t, 1.5, 4.4)}, arm(238, 547, 250, -84 + 70 * key(t, (.2, 0), (.8, 1), (3.5, 1), (4.1, 0)), .95), 1, sy=1 + .005 * math.sin(t * 2.4)); return camera(im, key(t, (0, 1.05), (3.6, 1.26)), key(t, (0, .5), (3.6, .5)), key(t, (0, .5), (3.6, .78)))
ROWS = 19; RH = wh / ROWS
def walls_scene(t):
    """Aya lays a brick with her own hand, then the wall grows row after row"""
    a = 2.0; r0 = 12; rise = key(t, (a + .25, 0), (5.0, 1)); k = (r0 + (ROWS - r0) * rise) / ROWS; im = scene(t + 14, base=1, wall=k); y = TOP - r0 * RH; bw = 32; q = Ink(im); lay_ = key(t, (.25, 0), (1.35, 1)); drop = key(t, (1.35, 0), (a - .1, 1)); bx, by = X0 + 3 - 6 * (1 - drop), y - RH - 20 * (1 - drop) - 22 * (1 - lay_)
    if t < a + .6: x0, y0 = (bx - 8 * (1 - lay_), by); q.box(x0, y0, x0 + bw, y0 + RH - 1, (188, 92, 66), 1); q.done()
    away = key(t, (a, 0), (a + .8, 1)); st = key(t, (a + .6, 0), (a + 1.3, 1)); step = abs(math.sin(math.pi * st)) * (0 < st < 1); gx = 312 - 74 * st; hx, hy = bx - 8 * (1 - lay_) - 4, by + 6; alive.puff(im, X0 + 22, y, t - a + .1, .22, (206, 170, 150), seed=3)
    rx, ry = arm(gx, 547, 262, -84); girl(im, gx, 547 - 3 * step, 262, {**life(t, .10 * (1 - away) - .13 * rise), "_lid": blink(t, .7, 2.5, 4.6)}, (hx + (rx - hx) * away, hy + (ry - hy) * away), 1, lean=.05 * (1 - away) - .02 * step, sy=1 + .005 * math.sin(t * 2.4)); return camera(im, key(t, (1.6, 1.62), (3.4, 1.05)), key(t, (1.6, .30), (3.4, .5)), key(t, (1.6, .58), (3.4, .5)))
def slab_scene(t):
    """the slab comes down on the ropes, slows, touches the walls and settles; Aya shows: lower, lower, stop"""
    dy = 236 * (1 - key(t, (.3, 0), (2.9, .93))) - 236 * .07 * key(t, (2.95, 0), (3.35, 1)); dy = max(0, dy) + 5 * abs(settle(t, 3.35, 1, 2.2, 5)); im = scene(t + 20, base=1, wall=1, slab_dy=dy); sc.ropes(im, SY - dy - 430 * max(0, (t - 4.1) / 1.4) ** 2); dust(im, (X0 + 20, X0 + 190, X0 + 360, X0 + ww - 20), SY + 22, t - 3.35, .5)
    stop = key(t, (3.0, 0), (3.4, 1), (4.3, 1), (5.0, 0)); d = 13 * math.sin(t * 5) * (1 - stop) * key(t, (3.0, 1), (3.3, 0)); up = key(t, (.1, 0), (.6, 1), (4.4, 1), (5.1, 0)); girl(im, 232, 547, 262, {**life(t, -.16 * key(t, (0, 1), (3.0, .55))), "_lid": blink(t, 1.8, 4.2)}, arm(232, 547, 262, -84 + (84 - d + 48 * stop) * up, .94), 1, sy=1 + .005 * math.sin(t * 2.4)); return camera(im, key(t, (2.0, 1.03), (3.2, 1.14)), key(t, (2.0, .5), (3.2, .44)), key(t, (2.0, .5), (3.2, .45)))
@once
def slope():
    """height of the roof edge for every column of the picture"""
    r = np.asarray(sc.roof())[..., 3] > 128; y = np.where(r.any(0), r.argmax(0), 9999); o = np.full(W, 9999); o[sc.RX:sc.RX + r.shape[1]] = y + SY - r.shape[0] + 5; b = np.where(r.any(0), r.shape[0] - r[::-1].argmax(0), 0); e = np.full(W, 0); e[sc.RX:sc.RX + r.shape[1]] = b + SY - r.shape[0] + 5; return o, e
def roof_scene(t):
    """the roof comes down and touches; then rain: drops break on the tiles, run down and fall from the edge, under the roof it stays dry"""
    dy = 215 * (1 - key(t, (.2, 0), (1.7, .94))) - 215 * .06 * key(t, (1.7, 0), (2.0, 1)); dy = max(0, dy) + 4 * abs(settle(t, 2.0, 1, 2.4, 5)); g = key(t, (2.1, 0), (3.0, 1)); im = scene(t + 26, base=1, wall=1, slab_dy=0, roof_dy=dy); sc.ropes(im, SY - sc.roof().height + 8 - dy - 430 * max(0, (t - 2.3) / 1.3) ** 2); dust(im, (X0 + 10, X0 + ww - 10), SY + 4, t - 2.0, .5); c = tuple(round(255 - (255 - v) * g) for v in (206, 214, 222)); im = sc.rain(sc.shift(im, c), t, g)
    if g > .2:
        top, low = slope(); L, RR = sc.RX, sc.RX + sc.roof().width; q = Ink(im, min(1, g)); rnd = np.random.default_rng(3)
        for i in range(34): x = L + 20 + (RR - L - 40) * rnd.random(); v = .5 + .3 * rnd.random(); u = (t / v + rnd.random()) % 1; x = L + 14 + (x * 7.3 + 97 * math.floor(t / v + i)) % (RR - L - 28); alive.splash(q, x, top[int(x)] + 1, u * 1.6, .9, (96, 126, 156))
        for i in range(11):
            x = L + 60 + (RR - L - 120) * (i + .5) / 11; u = (t * .42 + rnd.random()) % 1; y0, y1 = top[int(x)] + 14, low[int(x)] - 6; y = y0 + (y1 - y0) * u ** 1.3; q.line([(x, y - 9), (x, y)], (232, 216, 214), 2.4)
        for i in range(13):
            x = L + 12 + (RR - L - 24) * i / 12; u = (t * .8 + rnd.random()) % 1; y = low[int(min(RR - 2, x))] + 2; f = max(0, u - .35); yy = y + 900 * f * f * .8; r = 2.6 * min(1, u / .3)
            if not X0 - 16 < x < X0 + ww + 16 and yy < 530: q.circle(x, yy, r, (150, 180, 206), w=1)
        q.done()
    return camera(im, key(t, (2.0, 1.03), (3.6, 1.36)), key(t, (2.0, .5), (3.6, .46)), key(t, (2.0, .5), (3.6, .36)))
def windows_scene(t):
    """the windows and the door come to their places one after another"""
    im = scene(t + 32, base=1, wall=1, slab_dy=0, roof_dy=0, windows=0); f = sc.wall_full()
    for i, (n, t0) in enumerate(((0, .8), (1, 1.8), (2, 2.8))):
        x0, y0, x1, y1 = (round(v * sc.S) for v in sc.HOLES[n]); u = t - t0 - .85
        if u >= 0: im.paste(f.crop((x0 - 3, y0 - 3, x1 + 3, y1 + 3)), (X0 + x0 - 3, sc.WY + y0 - 3))
        elif t > t0 - .5: q = key(t, (t0 - .5, 0), (t0 + .5, .94), (t0 + .85, 1)); moving(im, n, q)
    p = key(t, (.4, 0), (.9, 1), (3.4, 1), (4.0, 0)); girl(im, 232, 547, 262, {**life(t, -.04), "_lid": blink(t, 1.2, 3.9)}, arm(232, 547, 262, -84 + 78 * p + 3 * math.sin(t * 3) * p), 1); return camera(im, key(t, (0, 1.10), (4.5, 1.18)), .5, .56)
def moving(im, n, q):
    x0, y0, x1, y1 = (round(v * sc.S) for v in sc.HOLES[n]); m = 0; s = sc.wall_full().crop((x0 - m, y0 - m, x1 + m, y1 + m)).convert("RGBA"); z = 1 + .22 * (1 - q); s = s.resize((round(s.width * z), round(s.height * z)), Image.LANCZOS); cx, cy = X0 + (x0 + x1) / 2, sc.WY + (y0 + y1) / 2 + 60 * (1 - q); o = Image.new("RGBA", im.size); ImageDraw.Draw(o).rectangle((cx - s.width / 2 + 8, cy - s.height / 2 + 10, cx + s.width / 2 + 10, cy + s.height / 2 + 12), fill=(40, 24, 20, 90)); a = min(1, q * 4); im.alpha_composite(o.filter(ImageFilter.GaussianBlur(7)).point(lambda v: v)) if a >= 1 else None
    s.putalpha(s.getchannel("A").point(lambda v: round(v * a))); return sc.over(im, s, cx - s.width / 2, cy - s.height / 2)
def done_scene(t):
    """evening: warm light in the windows, a bird sits down on the roof, Aya waves to us"""
    im = scene(t + 38, base=1, wall=1, slab_dy=0, roof_dy=0, windows=1, light=ease(t, .8, 2.2)); top, _ = slope(); bx = 760; by = top[bx] - 5; f = min(1, t / 2.0); q = Ink(im)
    if f < 1: g = ease(f, 0, 1); alive.bird(q, 1330 + (bx - 1330) * g, 110 + (by - 110) * g ** 1.6, -1.15, t)
    else: h = 2 * max(0, math.sin(t * 5)) * (2.6 < t < 3.3 or 4.3 < t < 4.9); P = lambda a, b: (bx - a * 1.15, by + b * 1.15 - h); c = (92, 84, 82); q.poly([P(-22, 5), P(-10, -2), P(-2, -8), P(6, -8), P(8, -1), P(2, 5), P(-8, 6)], c, w=1.3); q.circle(*P(7, -10), 6, c, w=1.3); q.poly([P(12, -11), P(18, -9), P(12, -8)], (206, 150, 70), None); q.poly([P(-15, 3), P(-6, -3), P(3, -3), P(-2, 3)], (78, 70, 68), w=1); q.circle(*P(8, -11), 1.1, (20, 18, 18), None); q.line([P(-1, 5), P(-1, 8)], (120, 90, 60), 1.4).line([P(3, 5), P(3, 8)], (120, 90, 60), 1.4)
    q.done(); im = sc.shift(im, (255, 238, 212)); w = key(t, (1.9, 0), (2.5, 1)); s = math.sin(t * 6); girl(im, 232, 547, 270, {**life(t, -.10 * key(t, (.4, 1), (1.9, 1), (2.4, .2))), "_lid": blink(t, 1.3, 3.6, 5.2)}, arm(232, 547, 270, -84 + 112 * w + 15 * s * w, .99), 1, lean=.012 * s * w, sy=1 + .005 * math.sin(t * 2.4)); return camera(im, key(t, (1.2, 1.06), (3.4, 1.24)), key(t, (1.2, .5), (3.4, .38)), key(t, (1.2, .5), (3.4, .52)))

@once
def inside():
    """Aya at the open window, she looks at us"""
    im = part("house/parts/look"); a = cutout(im, [(545, 300), (546, 190), (562, 140), (600, 114), (640, 110), (712, 126), (742, 200), (740, 290), (736, 318), (772, 350), (822, 420), (852, 520), (854, 552), (916, 596), (916, 620), (826, 624), (800, 580), (748, 560), (745, 584), (553, 584), (552, 545), (520, 545), (492, 590), (482, 622), (380, 618), (380, 596), (446, 560), (454, 520), (494, 420), (536, 325), (568, 312)], gaps=[[(734, 446), (752, 480), (768, 530), (780, 568), (741, 568), (737, 520)], [(566, 440), (561, 480), (557, 512), (556, 560), (515, 560), (536, 510), (552, 470)]], solid=[(568, 194), (578, 194), (588, 214), (576, 221)]); n = (W, H)
    pu = [(712, 334), (728, 324), (758, 330), (782, 366), (816, 420), (818, 450), (780, 474), (752, 470), (738, 440), (722, 400)]; pf = [(746, 456), (758, 434), (784, 424), (814, 430), (834, 474), (848, 518), (850, 552), (870, 572), (904, 600), (900, 614), (836, 618), (812, 580), (784, 562), (776, 520), (762, 484)]; mu, mf = shape(n, pu), shape(n, pf); up, fo = stroke(a * mu[..., None], [(738, 440), (752, 470), (766, 480)], 2.2), a * mf[..., None]
    body = a * (1 - ndimage.grey_dilation(np.clip(mu + mf, 0, 1), 5) * 1.0)[..., None]; body[440:, 742:] = 0; body = flat(body, [(708, 322), (734, 326), (738, 345), (727, 385), (729, 440), (722, 440), (712, 380)], (222, 172, 84), 1 - body[..., 3]); body = stroke(body, [(716, 336), (722, 395), (728, 440), (732, 500)], 2.2); head = [(546, 297), (544, 190), (560, 140), (598, 112), (640, 107), (714, 124), (744, 200), (740, 296), (706, 296), (690, 286), (668, 292), (642, 306), (616, 292), (598, 284), (585, 297)]; body, hd = behead(body, head, (643, 292), WOOL, (574, 712))
    return puppet(body, None, hd, (643, 292), ((736, 352), (778, 452), (862, 596), up, fo), [(613, 234, 17, 14.5, .0), (669, 233, 17, 14.5, .0)], (645, 588), 470)
def look_scene(t):
    """the house is alive: Aya looks out of the window and waves"""
    im = part("house/parts/sill").copy(); r = inside(); w = key(t, (.7, 0), (1.5, 1), (4.0, 1), (4.8, .92)); s = math.sin((t - 1.3) * 6.4) * w; M = r.root(645, 588, 470, lean=.012 * math.sin(t * .9), sy=1 + .006 * math.sin(t * 2.3)); q = {"head": .045 * math.sin(t * 1.5) + .05 * w, "_lid": blink(t, .5, 2.4, 4.3)}; rest = r.reach(M, q, "arm", (862, 596), -1); hi = r.reach(M, q, "arm", (858 + 26 * s, 262 + 5 * abs(s)), 1); f = lambda p, n: p.get(n, 0)
    q = {**q, "up": (1 - w) * f(rest, "up") + w * f(hi, "up"), "fo": (1 - w) * f(rest, "fo") + w * f(hi, "fo")}; r.draw(im, M, q); return camera(im, key(t, (0, 1.03), (5, 1.16)), .505, key(t, (0, .5), (5, .42)))

SHOTS = {f"house/{k}": v for k, v in dict(tilt=tilt_scene, pit=pit_scene, base=base_scene, walls=walls_scene, slab=slab_scene, roof=roof_scene, windows=windows_scene, done=done_scene, look=look_scene).items()}
POSTER = {"house": "done"}
AI = {}                                                                                                     # all the shots are drawn here, the video model is not needed
