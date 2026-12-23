"""Why there is winter. The axis of the Earth keeps its direction all the year; The tilt is 23.4 degrees, as it is."""
import math, os
from kit import *
from kit import np, Image, ImageChops, ImageDraw, ImageFilter
import functools, alive, globe, rig
from rig import key, settle, blink, pre, lay
from puppets import missy, hands, go, cubby, resting, dab, over, shrink, warp
from shots_ship import zoom
from shots_daynight import space as sky_
TILT = 23.4
@once
def stars():
    im = part("daynight/parts/space").crop((560, 0, 1280, 720)); w = Image.new("RGBA", (W, H)); w.paste(im.transpose(Image.FLIP_LEFT_RIGHT).crop((160, 0, 720, 720)), (0, 0)); w.paste(im, (560, 0)); return w
def earth(D, spin, lean, light, home=True, axis=True):
    """the ball is drawn upright and then leaned; lean > 0: the north end goes to the right. The light is turned back so that it stays where the Sun is"""
    a = math.radians(lean); lx, ly, lz = light; L = (lx * math.cos(a) - ly * math.sin(a), lx * math.sin(a) + ly * math.cos(a), lz); S = round(D * 1.36); o = Image.new("RGBA", (S, S)); c = S / 2
    b = globe.render(sc.tex("earth"), D, spin, light=L); d = ImageDraw.Draw(o)
    if axis: d.line((c, c - D * .64, c, c + D * .64), fill=(236, 214, 150, 255), width=max(3, D // 80))
    o.alpha_composite(b, (round(c - D / 2), round(c - D / 2)))
    if axis: d.line((c, c - D * .64, c, c - D * .495), fill=(236, 214, 150, 255), width=max(3, D // 80))
    if home:
        x, y, z = globe.place(69, 41, spin)
        if z > .05: 
            h = sc.fit(sprite("house/parts/front"), max(10, D // 9)); q = np.array(L, float); q /= np.linalg.norm(q); v = min(1, max(0, float(x * q[0] + y * q[1] + z * q[2]) / .34 + .5))
            h = Image.merge("RGBA", [*ImageChops.multiply(h.convert("RGB"), Image.new("RGB", h.size, tuple(round(c * v + n * (1 - v)) for c, n in ((255, 120), (255, 130), (255, 175))))).split(), h.getchannel("A")]); o.alpha_composite(h, (round(c + x * D / 2 - h.width / 2), round(c - y * D / 2 - h.height + 3)))
    return o.rotate(-lean, Image.BICUBIC)
def sun(im, x, y, r): glow(im, x, y, r * 1.9, (255, 206, 110), .55); Ink(im).circle(x, y, r, (250, 206, 104), (186, 120, 48), 3).circle(x - r * .12, y - r * .1, r * .72, (254, 224, 140), None).done(); return im
@once
def runa_(): return pre(Image.open(os.path.abspath(f"{sc.HERE}/../../public/assets/heroes/snow-calm.webp")))
def runa(im, x, foot, h, t):
    """Runa is one painting, so the wind bends it softly: hair and the hem move, the lantern light trembles, the eyes blink"""
    a = runa_().copy(); hh, ww = a.shape[:2]; y, xx = np.mgrid[0:hh, 0:ww].astype("float32"); lid = blink(t, 1.3, 3.7, d=.22); nod = 5 * math.sin(t * .9)
    if lid > .03:
        i, d, k = dab((ww, hh))
        for cx, cy, rx, ry in ((172, 124, 19, 18), (236, 119, 20, 18)):
            c = cy - ry + 2 * ry * lid; ln = [(cx + rx * u / 8, c + 4 * (1 - (u / 8) ** 2) * (2 * lid - 1)) for u in range(-8, 9)]; d.polygon([((cx - rx) * k, (cy - ry - 2) * k), ((cx + rx) * k, (cy - ry - 2) * k)] + [(u * k, v * k) for u, v in ln[::-1]], fill=(178, 122, 86, 255)); d.line([(u * k, v * k) for u, v in ln], fill=(40, 30, 32, 255), width=round(4 * k), joint="curve")
        over(a, shrink(i, k))
    g1, g2 = alive.gust(t, x, .1) - .35, alive.gust(t, x, .35) - .35; up = np.clip((200 - y) / 190, 0, 1); tip = np.clip((y - 90) / 100, 0, 1) * np.clip((205 - y) / 25, 0, 1) * np.clip((np.abs(xx - 212) - 58) / 34, 0, 1); hem = np.clip((y - 430) / 250, 0, 1) ** 1.6 * np.clip((708 - y) / 26, 0, 1) * np.clip((xx - 60) / 90, 0, 1); a = warp(a, nod * up + 9 * g1 * tip + 11 * g2 * hem, -1.6 * math.sin(t * 1.8) * np.clip((680 - y) / 480, 0, 1))
    shadow(im, x, foot, h * .17, 9, .22); z = h / hh; lx, ly = x + (66 - 212) * z, foot - (hh - 470) * z; f = .5 + .3 * math.sin(t * 7) * math.sin(t * 3.1); glow(im, lx, ly, 190 + 14 * f, (255, 206, 120), .34 + .08 * f); return lay(im, a, np.array([[z, 0, x - 212 * z], [0, z, foot - hh * z], [0, 0, 1.]]))
def snowfall(im, t, n=60, near=True, seed=9, k_=1.):
    """far flakes are small and slow, near ones big and soft; the wind carries all of them"""
    r = np.random.default_rng(seed); k = Ink(im, .92)
    for i in range(n): x, y, v = r.random(), r.random(), .5 + .8 * r.random(); yy = (y + t * .07 * v) % 1.04 * 740 - 14; xx = (x * 1360 + 22 * t * v + 16 * math.sin(t * .9 + i) + 30 * alive.gust(t, x * W)) % 1360 - 40; k.circle(xx, yy, (1.6 + 2.4 * v) * k_, (252, 252, 250), None)
    k.done(); return im
def w_runa(t):
    im = snowfall(world("snow").copy(), t, 44, seed=4, k_=.7); runa(im, 640, 690, 500, t); snowfall(im, t, 26, seed=11, k_=1.35); return zoom(im, t, (0, 1.03, .5, .5), (2.2, 1.05, .5, .5), (5, 1.30, .5, .40))
def top(im, x, foot, s, turn, lean):
    """a toy top: the stripes run round it, the whole of it leans"""
    o = Image.new("RGBA", (round(300 * s), round(330 * s)), (0, 0, 0, 0)); k = Ink(o); c = o.width / 2; b = o.height - 8; q = lambda u, v: (c + u * s, b - v * s); k.poly([q(-7, 210), q(7, 210), q(7, 262), q(-7, 262)], (150, 104, 60), w=2.4).poly(closed([q(0, 0), q(-52, 74), q(-108, 128), q(-104, 160), q(-40, 206), q(0, 214), q(40, 206), q(104, 160), q(108, 128), q(52, 74)], 6), (214, 92, 66), w=3)
    for i in range(6):
        a = (turn + i * math.pi / 3) % (2 * math.pi)
        if a < math.pi: u = math.cos(a); k.line(curve([q(100 * u, 158), q(106 * u, 128), q(50 * u, 76)], 6), (250, 214, 130), max(1.5, 13 * math.sin(a) * s))
    k.poly(closed([q(-107, 132), q(0, 116), q(107, 132), q(104, 146), q(0, 130), q(-104, 146)], 6), (86, 140, 150), w=2.4); k.done(); a = math.radians(lean); r = o.rotate(-lean, Image.BICUBIC, expand=True); d = o.height / 2 - 8; shadow(im, x, foot + 2, 64 * s, 7, .28); return put(im, r, x + d * math.sin(a), foot - d * math.cos(a))
def w_tilt(t):
    """the cub spins a top, it leans and spins; the Earth does the same"""
    q = ease(t, 2.2, 2.9); a = b = None
    if q < 1:
        a = part("number/parts/table").copy(); w = 13 * max(0, t - .7); wob = 4 * math.sin(t * 5.2) * (t > .8); ln = TILT * key(t, (.7, 0), (1.3, 1)) + wob * .5; x, foot, h = 420, 640, 430; tw = key(t, (.2, 0), (.6, -1), (.75, 1), (1.3, 0)); tx = 760; hd = (tx - 46 + 30 * tw, 330); free = key(t, (.75, 0), (1.3, 1)); rl = resting(x, foot, h, 1)
        def tab(o): o.paste(part("number/parts/table").crop((0, 483, W, H)), (0, 483)); top(o, tx, 590, 1.0, w, ln)
        cubby(a, x + 60, foot, h, t, front="r", hold=tab, shade=False, right=go(hd, (x + 230, 390), free), pose={"_turn": .9, "_look": (1, .2), "_open": .8 * free, "_joy": t > 1.7}, lean=.10 * (1 - free))
        a = zoom(a, t, (0, 1.06, .5, .5), (1.2, 1.14, .56, .6), (3, 1.2, .58, .6))
    if q > 0: b = zoom(put(sky_(t), earth(430, 69 + 78 - 30 * t, TILT + .8 * math.sin(t * 1.2), (-1, 0, .16)), 740, 360), t, (2, 1.10, .57, .5), (5, 1.02, .5, .5))
    return a if q <= 0 else b if q >= 1 else Image.blend(a, b, q)
def w_orbit(t):
    """seen from the side and a little from above. The north end always leans to the right"""
    im = stars().copy(); u = min(1, max(0, (t - .5) / 6.0)); q = math.pi + 2 * math.pi * u; cx, cy, rx, ry = 640, 360, 440, 216; x, y = cx + rx * math.cos(q), cy - ry * math.sin(q); near = -math.sin(q); D = round(150 + 34 * near)
    k = Ink(im, .9)
    for i in range(1, 46):                                                                                   # star dust stays on the way behind the Earth
        a = q - i * .045
        if a < math.pi - .02: break
        v = i / 46; k.circle(cx + rx * math.cos(a) + 3 * math.sin(i * 2.4 + t), cy - ry * math.sin(a) + 3 * math.sin(i * 1.7 + t * 1.3), (3.4 - 2.4 * v) * (.75 + .25 * math.sin(t * 4 + i * 2)), tuple(round(m * (1 - v) + n * v) for m, n in zip((250, 236, 190), (90, 110, 160))), None)
    k.done()
    lx, lz = (cx - x) / rx, -near * .95; e = earth(D, 69 - 300 * u * 2, TILT, (lx, (cy - y) / rx * -1, lz), home=False)
    if near < 0: put(im, e, x, y); sun(im, cx, cy, 84)
    else: sun(im, cx, cy, 84); put(im, e, x, y)
    return camera(im, 1.03)
EX, EY, ED = 800, 360, 470
def face(t, side):
    """the axis is the same as in the shot with the orbit; only the Sun is on the other side of the Earth. side -1: the Sun on the left, 1: on the right"""
    im = sky_(t); im = im.transpose(Image.FLIP_LEFT_RIGHT) if side > 0 else im; X = lambda x: W - x if side > 0 else x; put(im, earth(ED, 69 - 34 * side + 5 * math.sin(t * .8), TILT, (side, 0, .10)), X(EX), EY); k = Ink(im, .9)
    for i in range(46):                                                                                     # the light flies to the Earth as warm sparks, near the ground they light up
        y = 176 + 368 * ((i * .618) % 1); v = (t * (.20 + .05 * ((i * .37) % 1)) + i * .271) % 1; end = EX - math.sqrt(max(0, (ED / 2) ** 2 - (y - EY) ** 2)) - 4; x = 236 + (end - 236) * v; z = min(1, v * 6, (1 - v) * 9 + .25)
        yy = y + 5 * math.sin(t * 1.6 + i); k.circle(X(x), yy, (2.4 + 1.7 * ((i * .53) % 1)) * z, (255, 228, 142), None)
    k.done(); return zoom(im, t, (0, 1.03, .5, .5), (5.5, 1.13, .5 + .06 * side * -1, .42))
def w_summer(t): return face(t, 1)                                                                         # the north end leans to the Sun
def w_away(t): return face(t, -1)
def lamp_on(im, x, y, L, a, spread):
    """a beam of the same width falls on flat ground at angle a"""
    d = (math.cos(a), math.sin(a)); n = (-d[1], d[0]); w = 44; g = 590; P = lambda s: (x + n[0] * w * s, y + n[1] * w * s); F = lambda s: (P(s)[0] + d[0] * (g - P(s)[1]) / d[1], g); f0, f1 = F(1), F(-1)
    o = Image.new("RGBA", im.size); q = ImageDraw.Draw(o); q.polygon([P(1), P(-1), f1, f0], fill=(255, 214, 110, 110)); im.alpha_composite(o); return min(f0[0], f1[0]), max(f0[0], f1[0]), g
def cub_rays(im, t, s):
    """in summer the cub warms its belly, in winter it hugs itself and shivers"""
    x, foot, h = 1120, 640, 270; y = foot; a, b = resting(x, y, h, -1), resting(x, y, h, 1); up = key(t, (.5, 0), (1.0, 1)) * (1 - s); sh = 2.6 * math.sin(t * 34) * s * (t > 3.3); w = 5 * math.sin(t * 2.4)
    l = go(go(a, (x - 84, y - 150 + w), up), (x + 16, y - 118), s); r_ = go(go(b, (x + 84, y - 150 - w), up), (x - 16, y - 104), s)
    return cubby(im, x + sh, y, h * (1 - .03 * s), t, front="lr", left=l, right=r_, pose={"_turn": -.8, "_look": (-1, -.4), "_joy": .9 < t < 2.4, "_open": .7 * up + .22 * s, "_lid": max(blink(t, .5, 4.6), .25 * s), "head": .05 * s})
@once
def field(snow):
    """an open meadow under the hills, green or under the snow"""
    im = part("house/parts/plate").convert("RGB").crop((200, 0, 1080, 495)).resize((W, H), Image.LANCZOS)
    if not snow: return im.convert("RGBA")
    a = np.asarray(im, "float32"); g = a @ np.array([.3, .59, .11], "float32"); y = np.arange(H)[:, None]; k = np.clip((y - 200) / 60, 0, 1)[..., None]; s = 255 - (255 - g[..., None]) * np.array([.62, .50, .36], "float32"); return Image.fromarray((a * (1 - k) + s * k).clip(0, 255).astype("uint8")).convert("RGBA")
def w_rays(t):
    """the same beam: straight down it makes a small hot spot, slanting it spreads over a long one"""
    s = ease(t, 2.6, 3.4); on = key(t, (.2, 0), (1.0, 1))
    def base(sn): return alive.shade(field(sn).copy(), t, .06, top=420)
    im = None
    if s < 1:
        im = base(0); a0, a1, g = lamp_on(im, 400, 190, 1, math.pi / 2, 0); glow(im, (a0 + a1) / 2, g, 120 + 10 * math.sin(t * 3), (255, 170, 70), .5 * on); k = Ink(im); k.box(a0, g - 3, a1, g + 13, (240, 150, 50), 5)
        for i in range(3): px = a0 + 16 + i * 28; k.line([(px + 5 * math.sin(v / 9 + t * 4 + i), g - 12 - v) for v in range(0, 44, 4)], (236, 140, 70), 3)
        k.done(); motes(im, t, 400, 190, math.pi / 2); sun(im, 400, 150, 62 + 1.5 * math.sin(t * 2)); cub_rays(im, t, 0)
    if s > 0:
        j = base(1); b0, b1, g = lamp_on(j, 440, 350, 1, math.radians(30), 0); k = Ink(j); k.box(b0, g - 3, b1, g + 13, (244, 222, 170), 5).done(); motes(j, t, 440, 350, math.radians(30)); sun(j, 412, 334, 62 + 1.5 * math.sin(t * 2)); cub_rays(j, t, s); snowfall(j, t, 34, seed=5, k_=1.1); im = j if s >= 1 else Image.blend(im, j, s)
    return zoom(im, t, (0, 1.03, .5, .5), (6.5, 1.06, .5, .54))
def motes(im, t, x, y, a):
    """light runs along the beam"""
    d = (math.cos(a), math.sin(a)); n = (-d[1], d[0]); k = Ink(im, .9)
    for w in (-26, 0, 26):
        px, py = x + n[0] * w, y + n[1] * w; L = (586 - py) / d[1]
        for i in range(4):
            u = (t * 150 / L + i / 4 + w * .004) % 1; a0 = u * L; k.circle(px + d[0] * a0 + 4 * n[0] * math.sin(t * 2 + i + w), py + d[1] * a0 + 4 * n[1] * math.sin(t * 2 + i + w), 4.4, (255, 246, 206), None)
    k.done(); return im
def w_snow(t):
    """Aya holds out her hand, a snowflake comes down on it"""
    im = part("winter/parts/snow").copy(); snowfall(im, t, 46, seed=9, k_=.8); x, foot, h = 330, 716, 520; hold_ = key(t, (.4, 0), (1.0, 1)); hd = go(hands(x, foot, h, -1), (x - 172, foot - 332), hold_); u = min(1, max(0, (t - .4) / 2.0)); fx, fy = hd[0] - 4 + 40 * math.sin(u * 6) * (1 - u), 60 + (foot - 332 - 24 - 60) * u; near = key(t, (2.4, 0), (2.7, 1)); melt = 1 - key(t, (3.9, 0), (4.8, .5)); joy = 2.9 < t < 4.0
    missy(im, x, foot, h, t, left=hd, pose={"_turn": -.9, "_look": (-1, -.8 + 1.1 * u), "_oh": .8 * key(t, (.8, 0), (1.2, 1), (2.3, 1), (2.6, 0)), "_open": .7 * near, "_joy": joy, "head": -.05}, lean=-.02 * hold_); k = Ink(im); r = 17 * melt + 2
    for i in range(3): a = i * math.pi / 3 + t * (1.2 if u < 1 else 0); k.line([(fx - r * math.cos(a), fy - r * math.sin(a)), (fx + r * math.cos(a), fy + r * math.sin(a))], (58, 96, 140), 7).line([(fx - r * math.cos(a), fy - r * math.sin(a)), (fx + r * math.cos(a), fy + r * math.sin(a))], (255, 255, 255), 4)
    k.done(); snowfall(im, t, 24, seed=21, k_=1.5); return zoom(im, t, (0, 1.03, .5, .5), (1.4, 1.05, .46, .5), (3.2, 1.30, .26, .46), (5, 1.32, .26, .46))
SHOTS = {f"winter/{k}": v for k, v in dict(runa=w_runa, tilt=w_tilt, orbit=w_orbit, summer=w_summer, away=w_away, rays=w_rays, snow=w_snow).items()}
POSTER = {"winter": "runa"}
AI = {}
