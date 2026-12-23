"""The heroes who act in several films: the red panda cub, the robin, Aya from the front. Each one is cut from a single painting."""
import functools, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import scenes as sc, alive, rig
from kit import once, part, shadow, W, H
from rig import key, shape, disc, spread, lay, at, T, R, S, Part, Rig, pre, warp, ease
from shots_house import stroke, flat
N = (W, H); INK = (34, 28, 28)
def figure(name, dark=110, seal=3, area=None):
    """the figure on white paper; small gaps in the ink line are closed first"""
    im = part(name).convert("RGB"); a = np.asarray(im, "float32"); ink = a.max(-1) < dark; free = ~ndimage.binary_dilation(ink, iterations=seal); free[0] = free[-1] = free[:, 0] = free[:, -1] = True
    if area: free |= shape(N, area, .01) < .5
    lab, _ = ndimage.label(free); bg = lab == lab[0, 0]; f = ~ndimage.binary_dilation(bg, iterations=seal, mask=~ink if seal else None); lab, n = ndimage.label(f); f = lab == 1 + np.argmax(ndimage.sum(f, lab, range(1, n + 1))); f = ndimage.binary_fill_holes(f) if not area else f
    return np.dstack([a / 255, np.ones((H, W))]).astype("float32") * ndimage.gaussian_filter(f.astype("float32"), .6)[..., None]
def dab(size, k=3):
    """a small transparent sheet for the face; done by pre(shrink)"""
    im = Image.new("RGBA", (size[0] * k, size[1] * k), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), k
def over(a, b, x=0, y=0):
    """premultiplied b on a"""
    h, w = b.shape[:2]; a[y:y + h, x:x + w] = b + a[y:y + h, x:x + w] * (1 - b[..., 3:]); return a
def shrink(im, k): return pre(im.resize((im.width // k, im.height // k), Image.LANCZOS))
def facing(p, dx, dy, c, r):
    """the features slide over the round head: it turns a little"""
    if abs(dx) + abs(dy) < .05: return p
    h, w = p.shape[:2]; y, x = np.mgrid[0:h, 0:w]; k = np.exp(-(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2) ** 1.5); return warp(p, dx * k, dy * k)

# ---------- the cub
FUR = (84, 66, 58)
@once
def cub():
    a = figure("number/parts/cub"); y, x = np.mgrid[0:H, 0:W]; r = Rig((632, 678), 640)
    al = [(501, 304), (505, 330), (511, 365), (517, 392), (511, 398), (499, 440), (493, 462), (485, 474), (476, 496), (440, 530), (400, 525), (400, 440), (440, 360), (484, 310)]; ar = [(767, 304), (759, 340), (753, 375), (747, 393), (754, 412), (763, 444), (770, 455), (783, 474), (789, 500), (800, 512), (838, 526), (868, 505), (868, 460), (845, 410), (815, 355), (782, 312)]
    tail = [(766, 524), (800, 529), (842, 527), (872, 497), (900, 465), (960, 470), (960, 560), (900, 620), (820, 632), (766, 624)]
    L, Rr = ((524, 346), (458, 424), (438, 492)), ((742, 346), (810, 424), (830, 492)); gx = ndimage.grey_dilation
    fr = np.dstack([np.broadcast_to(np.array(FUR, 'float32') / 255, (H, W, 3)), np.ones((H, W))]).astype('float32'); lt = ndimage.grey_dilation(((a[..., :3].min(-1) > .60) & (a[..., 3] > .5) & (y > 450) & (y < 526) & ((x < 498) | ((x > 768) & (x < 862)))).astype('float32'), 3)[..., None]; pic = a * (1 - lt) + fr * lt * a[..., 3:]; paws = {}
    for n, poly, (A, E, Hn) in (("l", al, L), ("r", ar, Rr)): d = np.array([Hn[0] - E[0], Hn[1] - E[1]], float); d /= np.hypot(*d); c = (Hn[0] - d[0] * 14, Hn[1] - d[1] * 14); paws[n] = Part(pic * (shape(N, poly) * np.clip((x - c[0]) * d[0] + (y - c[1]) * d[1] + .5, 0, 1))[..., None], Hn)
    r.paws = paws
    body = a.copy(); body *= (1 - gx(shape(N, al) * (x < 494 + (y - 300) * .0 + 30), 3) * (x < 512))[..., None]; body *= (1 - gx(shape(N, ar), 3) * (x > 750))[..., None]; body *= (1 - ((a.min(-1) > .8) & (y > 400) & (y < 560) & ((x < 512) | (x > 752))))[..., None]; mt = shape(N, tail) * (x > 768); tl = a * (mt * (1 - ((a[..., :3].min(-1) > .85) & (y < 531) & (x < 850))) * (1 - ((y < 525) & (x < 852))))[..., None]; body *= (1 - mt)[..., None]; tl = stroke(tl, [(766, 526), (800, 531), (842, 527), (858, 515), (872, 497)], 2.6)
    head = [(440, 30), (820, 30), (820, 180), (800, 262), (776, 268), (745, 284), (700, 292), (668, 300), (632, 304), (596, 302), (572, 294), (545, 290), (515, 284), (488, 268), (455, 200)]; mh = shape(N, head) * (1 - np.clip((y - 262) / 4, 0, 1) * ((a[..., 0] - a[..., 2] > .22) & (a.max(-1) > .5)))
    hd = a * mh[..., None]; body *= (1 - shape(N, [(440, 20), (820, 20), (820, 278), (440, 278)]))[..., None]; body = flat(body, [(504, 296), (532, 274), (732, 274), (758, 296), (700, 306), (560, 306)], (196, 158, 66), mh * 1.); body = flat(body, [(566, 268), (700, 268), (684, 306), (578, 306)], (66, 52, 48), mh * 1.); body = flat(body, [(520, 262), (745, 262), (735, 280), (530, 280)], (176, 140, 58), 1 - body[..., 3])
    legs = []
    for poly, pv in (([(480, 540), (632, 556), (622, 575), (607, 610), (607, 645), (596, 670), (560, 684), (478, 684)], (560, 545)), ([(632, 556), (780, 540), (790, 684), (720, 688), (676, 668), (664, 645), (660, 612), (645, 580)], (705, 545))): m = shape(N, poly); legs.append((a * m[..., None], pv)); body *= (1 - m * (y > 588))[..., None]
    r.add("tail", tl, (770, 572), "body"); [r.add(f"leg{i}", q, pv) for i, (q, pv) in enumerate(legs)]
    nil = np.zeros((H, W, 4), "float32")
    for n, (A, E, Hn) in (("l", L), ("r", Rr)): r.add(n + "u", nil, A, "body"); r.add(n + "f", nil, E, n + "u"); r.arms[n] = (n + "u", n + "f", Hn)
    r.add("body", body, (632, 600)); r.p["head"] = Part(hd, (632, 284), "body"); eye = [(582, 203), (687, 203)]; p = r.p["head"]; blank = spread(hd, sum(disc(N, c, 27) for c in eye), .36, 3)[p.y:p.y + p.a.shape[0], p.x:p.x + p.a.shape[1]]; whole = p.a
    calm = spread(np.where((hd[..., 3:] > 0), hd, 0), shape(N, [(586, 240), (600, 246), (632, 252), (664, 246), (684, 240), (684, 262), (660, 272), (606, 272), (586, 262)]) * (1 - shape(N, [(612, 226), (652, 226), (654, 244), (632, 252), (610, 244)])), .3, 4)[p.y:p.y + p.a.shape[0], p.x:p.x + p.a.shape[1]]
    def face(q, pose):
        lid, (gx, gy), op, joy, tn = pose.get("_lid", 0), pose.get("_look", (0, 0)), pose.get("_open", 0), pose.get("_joy", 0), pose.get("_turn", 0); o = whole.copy(); h, w = o.shape[:2]; k = 3
        if gx or gy or lid > .03 or joy: m = sum(disc((w, h), (c[0] - p.x, c[1] - p.y), 26) for c in eye)[..., None].clip(0, 1); o = o * (1 - m) + blank * m
        if op > .03: m = shape((w, h), [(584 - p.x, 238 - p.y), (610 - p.x, 246 - p.y), (654 - p.x, 246 - p.y), (686 - p.x, 238 - p.y), (686 - p.x, 285 - p.y), (584 - p.x, 285 - p.y)])[..., None]; o = o * (1 - m) + calm * m
        im, d, k = dab((w, h)); P_ = lambda u, v: ((u - p.x) * k, (v - p.y) * k)
        for c in eye:
            cx, cy = c
            if joy > .5 or lid > .93: s = -1 if joy > .5 else 1; pts = [P_(cx - 19 + 38 * i / 14, cy + 6 + s * 11 * math.sin(math.pi * i / 14)) for i in range(15)]; d.line(pts, fill=(*INK, 255), width=5 * k, joint="curve"); continue
            if gx or gy or lid > .03:
                e = whole[cy - 24 - p.y:cy + 24 - p.y, cx - 24 - p.x:cx + 24 - p.x] * disc((48, 48), (24, 24), 21.5)[..., None]
                if lid > .03: v = np.arange(48)[:, None]; cutl = 3 + 40 * lid; e = e * np.clip(v - cutl, 0, 1)[..., None]; d.line([P_(cx - 20 + 40 * i / 14 + gx * 6, cy - 24 + cutl + 5 * (1 - ((i - 7) / 7) ** 2) * (2 * lid - 1) + gy * 4) for i in range(15)], fill=(*INK, 255), width=4 * k, joint="curve")
                over(o, e.astype("float32"), cx - 24 - p.x + round(gx * 6), cy - 24 - p.y + round(gy * 4))
        if op > .03: b = 8 + 24 * op; d.polygon([P_(592 + 80 * i / 20, 251 + 7 * math.sin(math.pi * i / 20)) for i in range(21)] + [P_(672 - 80 * i / 20, 251 + b * math.sin(math.pi * i / 20) ** .7) for i in range(21)], fill=(110, 44, 46, 255), outline=(*INK, 255), width=4 * k); b > 16 and d.ellipse([*P_(614, 251 + b * .62), *P_(650, 249 + b)], fill=(222, 124, 118, 255))
        over(o, shrink(im, k)); return facing(o, 14 * tn, 0, (634 - p.x, 215 - p.y), (105, 70)) if tn else o
    r.paint["head"] = face; return r
def cub_arm(im, r, M, pose, n):
    """the arm is one bent furry tube without joints, the paw at its end is the painted one"""
    up, fo, Hn = r.arms[n]; U, F = r.mat(M, pose, up), r.mat(M, pose, fo); A, E, Hd = at(U, r.p[up].pivot), at(F, r.p[fo].pivot), at(F, Hn); z = abs(np.linalg.det(M[:2, :2])) ** .5
    p = [np.array(v) for v in (A, E, Hd)]; c = 2 * p[1] - (p[0] + p[2]) / 2; c = p[1] + (c - p[1]) * .55; q = [(1 - u) ** 2 * p[0] + 2 * u * (1 - u) * c + u * u * p[2] for u in np.linspace(0, 1, 25)]; wd = [np.interp(u, (0, .15, .55, 1), (30, 36, 34, 29)) * z for u in np.linspace(0, 1, 25)]
    x0, y0 = min(v[0] for v in q) - 50 * z, min(v[1] for v in q) - 50 * z; x1, y1 = max(v[0] for v in q) + 50 * z, max(v[1] for v in q) + 50 * z; x0, y0 = math.floor(x0), math.floor(y0); w, h = math.ceil(x1 - x0), math.ceil(y1 - y0); s, d, k = dab((w, h)); s2, d2, _ = dab((w, h))
    tg = [np.array(b) - np.array(a) for a, b in zip([q[0]] + q[:-1], q[1:] + [q[-1]])]; nm = [np.array([-v[1], v[0]]) / max(1e-6, np.hypot(*v)) for v in tg]; loc = lambda v: ((v[0] - x0) * k, (v[1] - y0) * k); L_ = [a + b * e for a, b, e in zip(q, nm, wd)]; R_ = [a - b * e for a, b, e in zip(q, nm, wd)]
    d.ellipse([*loc(q[0] - wd[0]), *loc(q[0] + wd[0])], fill=(*INK, 255)); poly = [loc(v) for v in L_ + R_[::-1]]; d.line(poly, fill=(*INK, 255), width=round(5 * z * k), joint="curve"); d.polygon(poly, fill=(*FUR, 255)); e = wd[0] - 2.5 * z; d.ellipse([*loc(q[0] - e), *loc(q[0] + e)], fill=(*FUR, 255))
    for v, e in zip(q, wd): e = e - 2.4 * z; d.ellipse([*loc(v - e), *loc(v + e)], fill=(*FUR, 255))
    side = L_ if n == "l" else R_; sg = 1 if n == "l" else -1; low = R_ if n == "l" else L_; d.polygon([loc(v) for v in low] + [loc(v - nm[i] * sg * wd[i] * .45) for i, v in reversed(list(enumerate(q)))], fill=(66, 50, 46, 255))
    for i in range(2, 24):
        for f in (((i * 7) % 5) * .2,): v = side[i] * (1 - f) + side[min(24, i + 1)] * f; t_ = tg[i] / max(1e-6, np.hypot(*tg[i])); b = v + (nm[i] * sg * (3 + i % 3) + t_ * (9 + i % 4)) * z; d.line([loc(v - t_ * 3 * z), loc(b)], fill=(*INK, 255), width=max(1, round(3 * z * k)))
    lay(im, shrink(s, k), T(x0, y0)); P = r.paws[n]; g, a = P.level(z); lay(im, a, F @ T(P.x, P.y) @ S(1 / g, 1 / g)); return im
def cubby(im, x, foot, h, t, left=None, right=None, front="", pose=None, step=0., stride=1., hold=None, shade=True, **k):
    """the cub: paws go to points of the frame; front = which arms lie over the vest; hold(im) draws a thing between the body and the paws"""
    r = cub(); w = alive.gust(t, x); lean = k.pop("lean", 0) + .05 * stride * math.sin(math.pi * step); hop = abs(math.sin(math.pi * step)) * .012 * h * stride; breathe = .008 * math.sin(t * 2.0)
    pose = {"tail": .10 * math.sin(t * 1.4) - .05 * w, "head": -lean * .6 + .012 * math.sin(t * .9), "body": (0, 0, 0, 1 - breathe * .6, 1 + breathe), "_lid": rig.blink(t, 1.3, 4.1, 7.0), **(pose or {})}; M = r.root(x, foot - hop, h, lean=lean, **k)
    if step % 1: s = math.sin(math.pi * step) * stride; pose["leg0"], pose["leg1"] = (0, 0, -20 * max(0, s)), (0, 0, -20 * max(0, -s))
    if left: pose = r.reach(M, pose, "l", left, max(-1, min(1, (x - .1 * h - left[0]) / (.05 * h))))
    else: pose.setdefault("lu", .04 * math.sin(t * 1.3))
    if right: pose = r.reach(M, pose, "r", right, max(-1, min(1, (x + .1 * h - right[0]) / (.05 * h))))
    else: pose.setdefault("ru", -.04 * math.sin(t * 1.3 + 1))
    pose = {"_lid": 0, **pose}; back = [n for n in "lr" if n not in front]
    if shade: shadow(im, x, foot, h * .26, 8, .24)
    r.draw(im, M, pose, only=("tail", "leg0", "leg1")); [cub_arm(im, r, M, pose, n) for n in back]; r.draw(im, M, pose, only=("body", "head")); hold and hold(im); [cub_arm(im, r, M, pose, n) for n in front]; return im

def resting(x, foot, h, side):
    """where a hanging paw is; a gesture starts from here"""
    return x + side * .31 * h, foot - .29 * h
def go(a, b, k): return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k

# ---------- the robin
@once
def robin():
    """two pictures of one bird: in the air and on its feet"""
    a = figure("number/parts/fly", seal=1); mw = shape(N, [(480, 40), (620, 40), (700, 200), (730, 250), (748, 296), (762, 340), (776, 362), (766, 372), (720, 376), (700, 372), (664, 366), (636, 380), (600, 392), (560, 392), (480, 280)]); ml = shape(N, [(585, 530), (620, 535), (664, 522), (760, 560), (760, 650), (590, 650)])
    y = np.arange(H)[:, None]; wing = a * mw[..., None]; legs = a * (ml * (y > 527))[..., None]; body = a * ((1 - mw) * (1 - ml * (y > 535)))[..., None]; body = stroke(body, [(590, 391), (640, 372), (700, 350), (752, 312)], 3) if False else body
    body = flat(body, [(600, 392), (636, 378), (690, 352), (740, 318), (752, 300), (780, 365), (700, 392), (620, 396)], (150, 126, 104), 1 - body[..., 3]); body = stroke(body, [(596, 390), (640, 374), (692, 350), (738, 318), (752, 300)], 3); far = wing.copy(); far[..., :3] *= .72
    f = Rig((660, 610), 480); f.add("far", far, (735, 352), "body"); f.add("legs", legs, (640, 525), "body"); f.add("body", body, (660, 430)); f.add("wing", wing, (722, 366), "body")
    b = figure("number/parts/bird", seal=1, area=[(180, 60), (930, 60), (930, 660), (180, 660)]); mh = shape(N, [(560, 60), (930, 60), (930, 240), (845, 250), (838, 285), (800, 280), (760, 270), (725, 262), (690, 250), (655, 230), (628, 216), (604, 194)]); mt = shape(N, [(200, 540), (200, 480), (330, 420), (372, 400), (392, 455), (400, 470), (300, 520)]); s = Rig((655, 615), 520)
    hd = b * mh[..., None]; bd = b * (1 - mt * (1 - shape(N, [(370, 380), (420, 380), (420, 480), (370, 480)])))[..., None]; s.add("tail", b * mt[..., None], (400, 440), "body"); keep = bd * (1 - shape(N, [(616, 60), (930, 60), (930, 226), (668, 226), (616, 190)]))[..., None]; keep = keep * (1 - shape(N, [(636, 200), (700, 226), (930, 226), (930, 268), (838, 276), (800, 270), (760, 262), (725, 254), (690, 242), (655, 222)]))[..., None]; bd = flat(keep, [(622, 196), (690, 170), (800, 180), (838, 240), (836, 286), (760, 276), (690, 254), (640, 226)], (214, 176, 130), 1 - keep[..., 3]); s.add("body", bd, (655, 520)); s.add("head", hd, (725, 262), "body")
    def eye(p, pose):
        l = pose.get("_lid", 0)
        if l < .3: return p.a
        o = p.a.copy(); h, w = o.shape[:2]; im, d, k = dab((w, h)); c = ((776 - p.x) * k, (180 - p.y) * k); q = 18 * k; d.ellipse((c[0] - q, c[1] - q, c[0] + q, c[1] + q), fill=(214, 122, 66, 255)); d.arc((c[0] - q * .8, c[1] - q * .7, c[0] + q * .8, c[1] + q * .7), 10, 170, fill=(*INK, 255), width=4 * k); return over(o, shrink(im, k))
    s.paint["head"] = eye; return f, s
def bird(im, x, foot, h, t, fly=False, look=0., tilt=0., flap=11., wind=True, seed=0, squash=0.):
    """fly: in the air or on its feet; squash softens the moment of landing"""
    f, s = robin()
    if fly: q = math.sin(t * flap * 2 + seed); w = (.10 * q, 0, 0, 1, .12 + .88 * q if q > 0 else q * .75 + .12); return f.draw(im, f.root(x, foot, h * 1.05, lean=tilt), {"wing": w, "far": (w[0] + .12, 14, 4, 1, w[4]), "legs": (.9 * (1 - squash), 0, 0, 1, .65 + .35 * squash), "body": (0, 0, -7 * q)})
    g = alive.gust(t, x) if wind else 0; q = .012 * math.sin(t * 3 + seed); return s.draw(im, s.root(x, foot, h), {"tail": .05 * math.sin(t * 2.3 + seed) - .12 * max(0, math.sin(t * 1.1 + seed * 2)) ** 12 - .03 * g, "head": look, "body": (tilt, 0, 0, 1 - q * .7 + squash * .10, 1 + q - squash * .20), "_lid": rig.blink(t, 1.7 + seed * .37, 3.6 + seed * .5, d=.2)})

# ---------- the three trackers, as they stand in the game
@once
def trio():
    """three heads and two tails of the painted group can move; every head also exists in the happy mood"""
    P_ = lambda m: pre(Image.open(f"{sc.HERE}/../../public/assets/heroes/cubs-{m}.webp").convert("RGBA")); a, c = P_("calm"), P_("cheer"); n = (a.shape[1], a.shape[0]); y, x = np.mgrid[0:n[1], 0:n[0]]; r = Rig((450, 700), 714); body = a.copy()
    polys = [([(92, 30), (330, 30), (330, 215), (306, 218), (285, 232), (262, 240), (225, 245), (190, 242), (160, 236), (135, 226), (112, 206), (92, 150)], (222, 236)), ([(340, 70), (570, 70), (570, 180), (566, 232), (540, 252), (510, 266), (470, 273), (430, 272), (395, 262), (365, 248), (345, 190)], (462, 262)), ([(560, 0), (800, 0), (802, 150), (790, 180), (760, 200), (730, 208), (695, 213), (655, 208), (622, 198), (590, 180), (572, 150), (562, 80)], (690, 202))]
    tails = [([(0, 455), (75, 455), (108, 512), (118, 560), (120, 612), (60, 625), (0, 540)], (112, 580)), ([(792, 470), (860, 365), (900, 365), (900, 520), (850, 592), (790, 592)], (792, 560))]; heads = []
    for poly, pv in polys: m = shape(n, poly)[..., None]; heads.append((a * m, c * m, pv)); body = body * (1 - m); body = flat(body, [(pv[0] - 62, pv[1] - 34), (pv[0] + 62, pv[1] - 34), (pv[0] + 50, pv[1] + 14), (pv[0] - 50, pv[1] + 14)], (70, 56, 50), m[..., 0])
    for i, (poly, pv) in enumerate(tails): m = shape(n, poly)[..., None]; r.add(f"tail{i}", a * m, pv); body = body * (1 - m)
    r.add("body", body, (450, 700)); EY = [((187, 167), (257, 167)), ((423, 197), (490, 197)), ((645, 128), (716, 126))]
    for i, (h, g, pv) in enumerate(heads):
        r.add(f"head{i}", h, pv, "body"); p = r.p[f"head{i}"]; q = p.a.shape; g = g[p.y:p.y + q[0], p.x:p.x + q[1]]; bl = spread(p.a, sum(disc((q[1], q[0]), (e[0] - p.x, e[1] - p.y), 17) for e in EY[i]), .30, 3)
        def face(p, pose, i=i, g=g, bl=bl):
            k, l, tn = pose.get(f"_joy{i}", 0), pose.get(f"_lid{i}", 0), pose.get(f"_turn{i}", 0); o = p.a * (1 - k) + g * k
            if l > .35 and k < .1: m = sum(disc((o.shape[1], o.shape[0]), (e[0] - p.x, e[1] - p.y), 16) for e in EY[i])[..., None].clip(0, 1); o = o * (1 - m) + bl * m; im, d, z = dab((o.shape[1], o.shape[0])); [d.line([((e[0] - p.x - 13 + 26 * u / 10) * z, (e[1] - p.y + 3 + 6 * math.sin(math.pi * u / 10)) * z) for u in range(11)], fill=(*INK, 255), width=3 * z, joint="curve") for e in EY[i]]; over(o, shrink(im, z))
            return facing(o, 9 * tn, 0, (sum(e[0] for e in EY[i]) / 2 - p.x, EY[i][0][1] + 30 - p.y), (78, 58)) if tn else o
        r.paint[f"head{i}"] = face
    return r

# ---------- Aya from the front
def calm_edge(hd, x, y):
    """loose broken hairs beside the bob would twinkle on a pale sky: only what belongs to the thick hair stays"""
    d = (hd[..., 3] > .5) & (hd[..., :3].max(-1) < .55); o = ndimage.binary_opening(d, np.ones((3, 3)), iterations=2); o = ndimage.binary_dilation(o, iterations=2); side = (np.abs(x - 641) > 58) & (y > 70) & (y < 158); return np.where(side, np.clip((ndimage.gaussian_filter(o.astype("float32"), 2.2) - .5) * 3 + .5, 0, 1), 1.).astype("float32")
SKIN = (253, 229, 208); CLOTH = (217, 171, 84)
@once
def miss():
    """Aya facing us: legs, jacket, the two ends of the scarf, the scarf ring, the head with hair that swings"""
    a = figure("house/parts/aya-front", seal=1, dark=120); y, x = np.mgrid[0:H, 0:W]; a = a * (1 - ((a[..., :3].min(-1) > .86) & (y > 415) & (x > 625) & (x < 662)))[..., None]; r = Rig((641, 704), 694); gd = lambda m, k: ndimage.grey_dilation(m, k)
    a = a * calm_edge(a, x, y)[..., None]
    al = [(480, 180), (563, 180), (567, 197), (577, 214), (582, 232), (580, 290), (574, 312), (566, 335), (561, 366), (558, 440), (480, 440)]; ar = [(800, 180), (721, 180), (716, 197), (708, 214), (703, 232), (704, 290), (710, 312), (717, 335), (723, 366), (726, 440), (800, 440)]
    ring = [(560, 150), (725, 150), (725, 186), (712, 196), (690, 209), (668, 217), (641, 222), (612, 218), (590, 209), (572, 196), (560, 186)]; tail = [(611, 214), (677, 208), (680, 420), (676, 424), (608, 424)]; head = [(540, 0), (745, 0), (745, 158), (706, 159), (684, 157), (664, 158), (641, 163), (618, 157), (600, 158), (576, 159), (540, 158)]
    mh = shape(N, head); hd = a * mh[..., None]; wool = lambda m: ((a[..., 0] - a[..., 2] > .22) & (a[..., 0] < .80) & (a[..., 1] < a[..., 0] * .60)); mh2 = mh * (1 - (wool(0) & (y > 147) & ((x < 624) | (x > 660)))); hd = a * mh2[..., None]
    hd = hd * (1 - ndimage.grey_dilation(((a[..., :3].min(-1) > .72) & (np.abs(x - 641) > 62) & (y > 90)).astype('float32'), 2) * (np.abs(x - 641) > 66))[..., None]
    b = a * (1 - np.maximum(mh2, 0))[..., None]; mr = shape(N, ring) * (1 - mh2); rg = b * mr[..., None]; rg = flat(rg, [(596, 138), (688, 138), (704, 162), (690, 176), (594, 176), (580, 162)], (104, 44, 40), 1 - rg[..., 3]); rg = flat(rg, [(622, 130), (662, 130), (664, 166), (620, 166)], (238, 176, 150), mh2 * 1.); mt = shape(N, tail) * (1 - mr); tl = a * mt[..., None]
    body = b * (1 - gd(mr, 3))[..., None] * (1 - gd(mt, 5))[..., None]; body = body * (1 - gd(shape(N, al), 3) * (x < 566 + 0 * y))[..., None] * (1 - gd(shape(N, ar), 3) * (x > 718))[..., None]; body = flat(body, [(568, 194), (714, 194), (704, 240), (706, 300), (722, 372), (562, 372), (576, 300), (578, 240)], CLOTH, 1 - body[..., 3]); hid = shape(N, [(588, 226), (700, 226), (704, 366), (584, 366)], 6) * (1 - .0 * x); near = ndimage.gaussian_filter(np.where((body[..., :3].max(-1) > .55)[..., None], body, 0), (14, 26, 0)); near = near / np.maximum(near[..., 3:], 1e-3); hid = hid * ndimage.gaussian_filter(gd(mt, 13), 3); near[..., :3] *= (1 + .10 * (ndimage.gaussian_filter(np.random.default_rng(2).normal(0, 1, (H, W)), 1.0)[..., None])); body = body * (1 - hid[..., None]) + near * hid[..., None]; body = flat(body, [(606, 370), (680, 370), (680, 390), (606, 390)], (214, 170, 92), 1 - body[..., 3]); body = flat(body, [(604, 389), (682, 389), (672, 424), (642, 440), (612, 424)], (52, 82, 74), 1 - body[..., 3])
    clean = a * (1 - gd(mt, 11))[..., None]; clean = clean * ((clean[..., :3].max(-1) > np.where(y < 388, .55, .27)) & (np.abs(x - 641) < 74))[..., None]; band = ndimage.gaussian_filter(clean, (1.6, 24, 0)); band = band / np.maximum(band[..., 3:], 1e-3) * np.array([1, 1, 1, 1], "float32"); k = (gd(mt, 7) * ((y > 366) & (y < 428)) * (band[..., 3] > .9) * (body[..., 3] > .5))[..., None]; body = body * (1 - k) + band * k          # the hem and the trousers under the scarf have the colours of their neighbours
    body = stroke(body, [(608, 389), (680, 389)], 2.4); body = stroke(body, [(608, 370), (680, 370)], 2); body = stroke(body, [(643, 220), (643, 388)], 1.8); body = stroke(body, [(569, 196), (578, 212), (582, 232)], 2); body = stroke(body, [(713, 196), (706, 212), (703, 232)], 2)
    for i, (poly, pv) in enumerate((([(540, 380), (642, 380), (642, 440), (630, 640), (625, 720), (530, 720)], (604, 410)), ([(642, 380), (740, 380), (750, 720), (660, 720), (650, 640), (642, 440)], (680, 410)))): m = shape(N, poly) * (y > 388) * ((y > 450) | ((x > 560) & (x < 724))); r.add(f"leg{i}", a * m[..., None], pv, "hips"); body = body * (1 - m * (y > 426))[..., None]
    r.add("hips", np.zeros((H, W, 4), "float32"), (641, 420)); r.add("body", body, (641, 400), "hips"); r.add("tail", tl, (643, 216), "body"); r.add("ring", rg, (641, 200), "body"); r.add("head", hd, (641, 164), "body")
    r.paws = {}; nil = np.zeros((H, W, 4), "float32")
    body = body * (1 - (((x < 560) | (x > 724)) & (y > 376) & (y < 450)))[..., None]
    for n, poly, A, E, Hn in (("l", [(513, 360), (557, 374), (554, 392), (549, 440), (500, 440), (505, 368)], (577, 222), (552, 300), (530, 412)), ("r", [(769, 360), (726, 374), (729, 392), (734, 440), (784, 440), (778, 368)], (707, 222), (732, 300), (756, 412))):
        r.paws[n] = Part(a * shape(N, poly)[..., None], Hn); r.add(n + "u", nil, A, "body"); r.add(n + "f", nil, E, n + "u"); r.arms[n] = (n + "u", n + "f", Hn)
    r.wrist = {"l": (533, 360), "r": (752, 360)}
    EY = ((616, 101), (668, 101)); p = r.p["head"]; whole = p.a; hh, ww = whole.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]; yy, xx = yy + p.y, xx + p.x; skin = np.array([v / 255 for v in SKIN] + [1], "float32")
    eyes = sum(shape((ww, hh), [(cx - 18 - p.x, 88 - p.y), (cx + 18 - p.x, 88 - p.y), (cx + 18 - p.x, 113 - p.y), (cx - 18 - p.x, 113 - p.y)], 1) for cx, _ in EY).clip(0, 1)[..., None]; bare = whole * (1 - eyes) + skin * eyes; mm = shape((ww, hh), [(624 - p.x, 128 - p.y), (658 - p.x, 128 - p.y), (658 - p.x, 142 - p.y), (624 - p.x, 142 - p.y)], 1)[..., None]
    side = np.clip((np.abs(xx - 641) - 46) / 18, 0, 1) * np.clip((yy - 78) / 78, 0, 1) ** 1.4; low = np.clip((yy - 40) / 120, 0, 1) * 0
    def face(q, pose):
        lid, (gx, gy), op, joy, tn, hair, oh = (pose.get(k, d) for k, d in (("_lid", 0), ("_look", (0, 0)), ("_open", 0), ("_joy", 0), ("_turn", 0), ("_hair", 0), ("_oh", 0))); ch = pose.get("_chew"); o = whole.copy(); im, d, k = dab((ww, hh)); P_ = lambda u, v: ((u - p.x) * k, (v - p.y) * k); lash = (44, 36, 40, 255)
        if joy > .5 or lid > .9:
            o = bare.copy()
            for cx, cy in EY: s = -1 if joy > .5 else 1; d.line([P_(cx - 14 + 28 * i / 14, cy + 4 + s * 7 * math.sin(math.pi * i / 14)) for i in range(15)], fill=lash, width=round(3.4 * k), joint="curve")
        else:
            if gx or gy:
                for cx, cy in EY:
                    m = (np.clip(1.15 - np.hypot((xx - cx - 1) / 9.5, (yy - 101) / 11.5), 0, .12) / .12)[..., None]; iris = whole * m; dark = np.clip((95 - yy) / 2, 0, 1)[..., None]; o = o * (1 - m * (1 - dark)) + np.array([.985, .98, .975, 1], "float32") * m * (1 - dark); mv = warp(iris, gx * 4.5, gy * 3); clip = (np.clip(1.1 - np.hypot((xx - cx) / 14.5, (yy - 101) / 11.5), 0, .1) / .1)[..., None] * (1 - dark); o = mv * clip + o * (1 - mv[..., 3:] * clip)
            if lid > .03:
                for cx, cy in EY:
                    c = 89 + 22 * lid; us = [i / 8 - 1 for i in range(17)]; ln = [(cx + 15.5 * u, c + (1 - u * u) * (4 * (2 * lid - 1)) + 4 * lid) for u in us]; d.polygon([P_(cx - 17, 84), P_(cx + 17, 84)] + [P_(*v) for v in ln[::-1]], fill=(*SKIN, 255)); d.line([P_(*v) for v in ln], fill=lash, width=round(3.2 * k), joint="curve")
        fl = pose.get("_flat", 0)                                                                             # 0 the painted small smile, 1 a straight thoughtful mouth
        if op > .03 or oh > .03 or ch is not None or fl > .03: o = o * (1 - mm) + skin * mm
        if ch is not None:                                                                                    # chewing with the mouth closed: the lips go round, one cheek is full
            c, s_ = math.cos(ch), math.sin(ch); mx, my, q = 641 + 2.6 * c, 134 + 2.4 * s_, 8 + 1.6 * c; d.line([P_(mx - q + 2 * q * i / 12, my + (1.8 + .8 * s_) * math.sin(math.pi * i / 12)) for i in range(13)], fill=lash, width=round(2.4 * k), joint="curve")
        elif oh > .03: d.ellipse([*P_(641 - 5 * (.6 + .4 * oh), 135 - 6.5 * oh), *P_(641 + 5 * (.6 + .4 * oh), 135 + 6.5 * oh)], fill=(150, 62, 60, 255), outline=lash, width=round(1.8 * k))
        elif fl > .03 and op <= .03: q = 9 - 2.5 * fl; d.line([P_(641 - q + 2 * q * i / 12, 132.5 + 1.2 * fl + (3.2 - 3.6 * fl) * math.sin(math.pi * i / 12)) for i in range(13)], fill=lash, width=round(2.2 * k), joint="curve")
        elif op > .03: b = 3 + 11 * op; d.polygon([P_(628 + 26 * i / 16, 131 + 2.5 * math.sin(math.pi * i / 16)) for i in range(17)] + [P_(654 - 26 * i / 16, 131 + b * math.sin(math.pi * i / 16) ** .7) for i in range(17)], fill=(150, 58, 58, 255), outline=lash, width=round(1.8 * k)); b > 8 and d.ellipse([*P_(634, 131 + b * .6), *P_(648, 130.5 + b)], fill=(232, 132, 126, 255))
        over(o, shrink(im, k))
        if ch is not None and pose.get("_cheek"): b = pose["_cheek"] * (.65 + .35 * math.cos(ch)) * np.exp(-((xx - 667) / 15) ** 2 - ((yy - 132) / 13) ** 2); o = warp(o, b, -.25 * b)          # the piece of food behind the cheek
        nd = pose.get("_nod", 0); o = facing(o, 9 * tn, 6 * nd, (641 - p.x, 108 - p.y), (44, 40)) if abs(9 * tn) + abs(6 * nd) > .06 else o; return warp(o, hair * side, -abs(hair) * .15 * side) if abs(hair) > .1 else o
    r.paint["head"] = face; r.paint["tail"] = lambda q, pose: cloth_(q, pose.get("_tail", 0), pose.get("_wave", 0), pose.get("_ph", 0)); return r
def cloth_(p, dx, wave, ph): return rig.cloth(p, dx, 216, wave, ph) if abs(dx) + abs(wave) > .1 else p.a
def sleeve(im, r, M, pose, n):
    """one bent sleeve without joints; the cuff with the hand is the painted one"""
    up, fo, Hn = r.arms[n]; U, F = r.mat(M, pose, up), r.mat(M, pose, fo); A, E, Wr = at(U, r.p[up].pivot), at(F, r.p[fo].pivot), at(F, r.wrist[n]); z = abs(np.linalg.det(M[:2, :2])) ** .5
    if "_el" + n in pose: E = pose["_el" + n]; h_ = at(F, Hn); v0 = np.array(Hn, float) - r.p[fo].pivot; F = T(*h_) @ R(math.atan2(h_[1] - E[1], h_[0] - E[0]) - math.atan2(v0[1], v0[0])) @ S(z, z) @ T(-Hn[0], -Hn[1]); Wr = at(F, r.wrist[n])
    us = np.linspace(0, 1, 25)
    p = [np.array(v) for v in (A, E, Wr)]; near = "_el" + n in pose; c = p[1] + (p[1] - (p[0] + p[2]) / 2) * (.10 if near else .55); q = [(1 - u) ** 2 * p[0] + 2 * u * (1 - u) * c + u * u * p[2] for u in us]; wd = [np.interp(u, (0, .2, .5, .82, 1), (17, 21, 23, 21, 21) if near else (17, 21, 24, 28, 23)) * z for u in us]
    x0, y0 = math.floor(min(v[0] for v in q) - 45 * z), math.floor(min(v[1] for v in q) - 45 * z); w, h = math.ceil(max(v[0] for v in q) + 45 * z - x0), math.ceil(max(v[1] for v in q) + 45 * z - y0); s, d, k = dab((w, h)); tg = [np.array(b) - np.array(a) for a, b in zip([q[0]] + q[:-1], q[1:] + [q[-1]])]; nm = [np.array([-v[1], v[0]]) / max(1e-6, np.hypot(*v)) for v in tg]; loc = lambda v: ((v[0] - x0) * k, (v[1] - y0) * k); lw = 2.6 * z
    for c_, e in ((INK, lw / 2), (CLOTH, -lw / 2)):
        for a, b, wa, wb in zip(q, q[1:], wd, wd[1:]):
            for f in (0, .5): v, g = a * (1 - f) + b * f, wa * (1 - f) + wb * f + e; d.ellipse([*loc(v - g), *loc(v + g)], fill=(*c_, 255))
    sg = 1 if n == "l" else -1; low = [v - m * sg * (g - lw * .6) for v, m, g in zip(q, nm, wd)]; mid = [v - m * sg * g * .42 for v, m, g in zip(q, nm, wd)]; cut_ = 10 if "_el" + n in pose else 25; d.polygon([loc(v) for v in low[2:cut_] + mid[2:cut_][::-1]], fill=(188, 142, 66, 255)); bend = abs(((math.atan2(*(p[2] - p[1])[::-1]) - math.atan2(*(p[1] - p[0])[::-1])) + math.pi) % (2 * math.pi) - math.pi)
    for i, l in ((10, .9), (13, 1.1), (16, .7)) if cut_ > 10 else (): v = low[i]; m = nm[i] * sg; t_ = tg[i] / max(1e-6, np.hypot(*tg[i])); l = l * min(1, .45 + bend) * (bend < 1.1 or i == 10); d.line([loc(v), loc(v + m * wd[i] * .5 * l + t_ * 3 * z), loc(v + m * wd[i] * .95 * l + t_ * 9 * z)], fill=(*INK, 255), width=max(1, round(1.7 * z * k)), joint="curve")
    lay(im, shrink(s, k), T(x0, y0)); P = r.paws[n]; g, a = P.level(z); return lay(im, a, F @ T(P.x, P.y) @ S(1 / g, 1 / g))
def bent(dx, dy):
    """the elbow hangs down when the hand goes out or up, and points away from the body when the hand is low"""
    return max(-1, min(1, (62 - math.degrees(math.atan2(dy, dx))) / 16))
def arm(r, M, pose, n, to, k):
    """both bones to the point `to`; between the two ways to bend the elbow comes towards us, so the arm looks shorter and never jumps"""
    p = r.reach(M, pose, n, to, 1 if k > 0 else -1)
    if abs(k) < 1 and "_el" + n not in pose:
        o = r.reach(M, pose, n, to, -1 if k > 0 else 1); f = r.arms[n][1]; a, b = at(r.mat(M, p, f), r.p[f].pivot), at(r.mat(M, o, f), r.p[f].pivot); u = (1 - abs(k)) / 2; p["_el" + n] = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    return p
def missy(im, x, foot, h, t, left=None, right=None, pose=None, hold=None, step=0., stride=0., shade=True, under="", motion=None, legs=True, tail=True, **k):
    """Aya facing us: hands go to points of the frame; hold(im) draws a thing over her jacket, under the sleeves; under = sleeves that go behind the jacket; motion(t) is her sideways place, cloth lags behind it"""
    r = miss(); g = alive.gust(t, x, .15); lag = 0.
    if motion: v = lambda s: (motion(s + .04) - motion(s - .04)) / .08; lag = -alive.follow(v, t, 8, .3) / h * 26
    hop = abs(math.sin(math.pi * step)) * .012 * h * stride; lean = k.pop("lean", 0) + .03 * stride * math.sin(math.pi * step); br = .006 * math.sin(t * 1.9); s = math.sin(math.pi * step) * stride
    pose = {"head": -lean * .6 + .012 * math.sin(t * .8), "body": (0, 0, 0, 1 - br * .5, 1 + br), "_lid": rig.blink(t, 1.6, 4.4, 7.7), "_hair": 5 * (alive.gust(t, x, .1) - .35) + lag * .8, "_tail": 13 * (alive.gust(t, x, .3) - .3) + lag * 1.6, "_wave": 2.2 * g, "_ph": t * 5.5, "leg0": (0, 0, -17 * max(0, s)), "leg1": (0, 0, -17 * max(0, -s)), "lu": .03 * math.sin(t * 1.2) + .1 * s, "ru": -.03 * math.sin(t * 1.2 + 1) + .1 * s, **(pose or {})}; M = r.root(x, foot - hop, h, lean=lean, **k)
    sh = foot - hop - .70 * h; high = [n for n, v in (("l", left), ("r", right)) if v and v[1] < sh - .03 * h and n not in under]
    if left: pose = arm(r, M, pose, "l", left, -bent(x - .095 * h - left[0], left[1] - sh))
    if right: pose = arm(r, M, pose, "r", right, bent(right[0] - x - .095 * h, right[1] - sh))
    if shade: shadow(im, x, foot, h * .17, 7, .24)
    [sleeve(im, r, M, pose, n) for n in under]; r.draw(im, M, pose, only=("hips", "body") + (("tail",) if tail else ()) + (("leg0", "leg1") if legs else ())); hold and hold(im); [sleeve(im, r, M, pose, n) for n in "lr" if n not in under and n not in high]; r.draw(im, M, pose, only=("ring", "head")); [sleeve(im, r, M, pose, n) for n in high]; return im
def hands(x, foot, h, side): return x + side * .165 * h, foot - .42 * h
