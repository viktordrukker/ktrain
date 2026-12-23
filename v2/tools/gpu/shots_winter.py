"""Why there is winter. The axis of the Earth keeps its direction all the year; The tilt is 23.4 degrees, as it is."""
import math
from kit import *
import globe
TILT = 23.4
def space(): return part("daynight/parts/space").copy()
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
def w_runa(t):
    im = world("snow").copy(); return drift(stand(im, hero("snow-calm", 470), 640, 690, .16), t, z=(1.03, 1.08), b=(.5, .55))
def w_tilt(t): im = space(); return drift(put(im, earth(430, 69 + 52 - 17 * t, TILT, (-1, 0, .16)), 740, 360), t, z=(1.03, 1.05))
def w_orbit(t):
    """seen from the side and a little from above. The north end always leans to the right"""
    im = stars().copy(); u = min(1, max(0, (t - .5) / 6.0)); q = math.pi + 2 * math.pi * u; cx, cy, rx, ry = 640, 360, 440, 216; x, y = cx + rx * math.cos(q), cy - ry * math.sin(q); near = -math.sin(q); D = round(150 + 34 * near)
    k = Ink(im, .6); k.line([(cx + rx * math.cos(i * math.pi / 48), cy + ry * math.sin(i * math.pi / 48)) for i in range(97)], (150, 164, 196), 2); k.done()
    lx, lz = (cx - x) / rx, -near * .95; e = earth(D, 69 - 300 * u * 2, TILT, (lx, (cy - y) / rx * -1, lz), home=False)
    if near < 0: put(im, e, x, y); sun(im, cx, cy, 84)
    else: sun(im, cx, cy, 84); put(im, e, x, y)
    return camera(im, 1.03)
EX, EY, ED = 800, 360, 470
def face(t, side):
    """the axis is the same as in the shot with the orbit; only the Sun is on the other side of the Earth. side -1: the Sun on the left, 1: on the right"""
    im = space(); im = im.transpose(Image.FLIP_LEFT_RIGHT) if side > 0 else im; X = lambda x: W - x if side > 0 else x; put(im, earth(ED, 69 - 34 * side, TILT, (side, 0, .10)), X(EX), EY); k = Ink(im, .9)
    for y in range(190, 540, 56):
        end = EX - math.sqrt(max(0, (ED / 2) ** 2 - (y - EY) ** 2)) - 8
        for i in range(3):
            a = 260 + (end - 260) * ((t * .28 + i / 3) % 1); a, b = max(330, a), min(end, a + 70)
            if b - a > 4: k.line([(X(a), y), (X(b), y)], (255, 224, 130), 4)
    k.done(); return camera(im, 1.03)
def w_summer(t): return face(t, 1)                                                                         # the north end leans to the Sun
def w_away(t): return face(t, -1)
def lamp_on(im, x, y, L, a, spread):
    """a beam of the same width falls on flat ground at angle a"""
    d = (math.cos(a), math.sin(a)); n = (-d[1], d[0]); w = 44; g = 590; P = lambda s: (x + n[0] * w * s, y + n[1] * w * s); F = lambda s: (P(s)[0] + d[0] * (g - P(s)[1]) / d[1], g); f0, f1 = F(1), F(-1)
    o = Image.new("RGBA", im.size); q = ImageDraw.Draw(o); q.polygon([P(1), P(-1), f1, f0], fill=(255, 214, 110, 110)); im.alpha_composite(o); return min(f0[0], f1[0]), max(f0[0], f1[0]), g
def w_rays(t):
    im = paper((226, 232, 226)).copy(); k = Ink(im); k.box(-20, 590, W + 20, 760, (172, 190, 128), 0).done(); s = ease(t, 2.6, 3.4)
    a0, a1, g = lamp_on(im, 250, 190, 1, math.pi / 2, 0); k = Ink(im); k.box(a0, g - 3, a1, g + 13, (240, 170, 60), 5).done(); sun(im, 250, 150, 62)
    if s > 0:
        j = im.copy(); b0, b1, g = lamp_on(j, 560, 350, 1, math.radians(30), 0); k = Ink(j); k.box(b0, g - 3, b1, g + 13, (240, 212, 150), 5).done(); sun(j, 532, 334, 62); im = Image.blend(im, j, s)
    return camera(im, 1.03)
def flakes(im, t, n=70):
    import numpy as np
    r = np.random.default_rng(9); k = Ink(im, .9)
    for i in range(n): x, y, v = r.random(), r.random(), .6 + .6 * r.random(); yy = (y + t * .05 * v) % 1.02 * 730 - 8; k.circle(x * W + 14 * math.sin(t * .8 + i), yy, 2 + 2.4 * v, (252, 252, 250), None)
    k.done(); return im
def w_snow(t): return drift(flakes(part("winter/parts/snow").copy(), t), t, z=(1.04, 1.09))
SHOTS = {f"winter/{k}": v for k, v in dict(runa=w_runa, tilt=w_tilt, orbit=w_orbit, summer=w_summer, away=w_away, rays=w_rays, snow=w_snow).items()}
POSTER = {"winter": "runa"}
AI = {"winter/runa": "The girl with the lantern stands still, blinks and smiles a little. Her hair and the coat move slightly in a light wind, the flame in the lantern is steady."}
