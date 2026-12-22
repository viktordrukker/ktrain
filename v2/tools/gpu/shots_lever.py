"""The lever: a stiff board on a log. Both ends turn by the same angle, so the long end goes far and the stone a little."""
import math
from kit import *
WOOD, LOG, GROUND = (196, 148, 96), (150, 104, 70), 610
def yard(): return part("lever/parts/yard").copy()
@once
def rock(h=210): return fit(sprite("lever/parts/rock"), h)
@once
def bots(mood="spark-calm"):
    im = hero(mood, 420); w = im.width; return im.crop((0, 0, round(w * .555), im.height)).crop(im.crop((0, 0, round(w * .555), im.height)).getbbox()), im.crop((round(w * .555), 0, w, im.height)).crop(im.crop((round(w * .555), 0, w, im.height)).getbbox())
def bolt(h=190, mood="spark-calm"): return fit(bots(mood)[0], h)
def pin(h=300, mood="spark-calm"): return fit(bots(mood)[1], h)
def lever(im, px, left, right, a, load=None, who=None, r=44):
    """board: left and right are the lengths from the log, a is the turn (right end down is positive)"""
    y = GROUND - 2 * r - 9; c, s = math.cos(a), math.sin(a); at = lambda d, up=0: (px + d * c + up * s, y + d * s - up * c)
    shadow(im, px + (right - left) / 2, GROUND + 4, (left + right) / 2)
    if load: q = load.rotate(-math.degrees(a), Image.BICUBIC, expand=True); x, yy = at(-left + 92, 9 + load.height * .47); put(im, q, x, yy)
    k = Ink(im); k.circle(px, GROUND - r, r, LOG).circle(px, GROUND - r, r * .62, (190, 146, 104), w=1.5).circle(px, GROUND - r, r * .28, LOG, w=1.5); k.poly([at(-left, 9), at(right, 9), at(right, -9), at(-left, -9)], WOOD); k.line([at(-left + 20, 1), at(right - 30, 2)], (160, 116, 74), 1.5).done()
    if who: x, yy = at(right - 58, 9); put(im, who, x, yy - who.height / 2 + 3)
    return im
def low(right, r=44): return math.asin(min(1, (2 * r) / right)) * .97                                       # the angle at which an end lies on the ground
def s_heavy(t):
    im = yard(); shadow(im, 760, GROUND + 6, 150, 13); put(im, rock(250), 760, GROUND - 118); push = 5 * max(0, math.sin((t - .8) * 2.2)) * (t > .8); stand(im, bolt(230), 540 + push, GROUND + 8); stand(im, pin(330), 300, GROUND + 8); return drift(im, t, z=(1.03, 1.08), b=(.52, .56))
def s_board(t):
    im = yard(); L, R = 240, 580; k = ease(t, .4, 1.6); q = ease(t, 1.6, 3.2); a = -low(L)
    if q < 1:
        put(im, rock(), 392, GROUND - 98); x = 1400 - (1400 - 540) * k; kk = Ink(im); kk.circle(x, GROUND - 44, 44, LOG).circle(x, GROUND - 44, 27, (190, 146, 104), w=1.5).circle(x, GROUND - 44, 12, LOG, w=1.5).done()
        if q > 0: d = 420 * (1 - q); kk = Ink(im); c, s = math.cos(a), math.sin(a); y = GROUND - 97; P = lambda l, u: (540 + d + l * c + u * s, y - d * .12 + l * s - u * c); kk.poly([P(-L, 9), P(R, 9), P(R, -9), P(-L, -9)], WOOD).done(); put(im, rock(), 392, GROUND - 98 - 8 * q)
    else: lever(im, 540, L, R, a, rock())
    return camera(im, 1.03)
def go(t, px, L, R, t0=1.2, t1=3.4, amount=1., marks=False):
    im = yard(); a0, a1 = -low(L), low(R); a = a0 + (a1 - a0) * ease(t, t0, t1) * amount; lever(im, px, L, R, a, rock(), pin(250))
    if marks:
        k = Ink(im, ease(t, t1 + .1, t1 + .9)); y = GROUND - 97; e = lambda d, q: (px + d * math.cos(q), y + d * math.sin(q)); xr = e(R, a1)[0] + 40; k.arrow([(xr, e(R, a0)[1]), (xr, e(R, a1)[1] - 22)], (95, 143, 78), 7, 18)
        xl = e(-L, a1)[0] - 40; k.arrow([(xl, e(-L, a0)[1]), (xl, e(-L, a1)[1] + 18)], (190, 90, 60), 7, 18); k.done()
    return im
def s_lift(t): return camera(go(t, 540, 240, 580, marks=True), 1.03)
def s_far(t):                                                                                               # the log is far from the stone: Pin is too light, the board only trembles
    im = yard(); L, R = 550, 270; a = -low(L) + .008 * math.sin(max(0, t - 1) * 3) * (t > 1); lever(im, 850, L, R, a, rock(), pin(250)); return camera(im, 1.03)
def s_near(t):
    im = yard(); k = ease(t, .4, 2.0); px = 850 - 310 * k; L, R = 550 - 310 * k, 270 + 310 * k
    return camera(go(t, 540, 240, 580, 2.3, 4.2) if k >= 1 else lever(im, px, L, R, -low(L), rock()), 1.03)
def s_seesaw(t):
    im = yard(); a = .15 * math.sin(max(0, t - .3) * 1.5); b = bolt(210, "spark-cheer"); p = pin(250, "spark-cheer"); px, L, R = 640, 330, 330; lever(im, px, L, R, a, None, p, 60); y = GROUND - 129; x = px - (L - 80) * math.cos(a); put(im, b, x, y - (L - 80) * math.sin(a) - 9 - b.height / 2 + 4); return drift(im, t, z=(1.03, 1.07))
SHOTS = {f"lever/{k}": v for k, v in dict(heavy=s_heavy, board=s_board, lift=s_lift, far=s_far, near=s_near, seesaw=s_seesaw).items()}
POSTER = {"lever": "lift"}
AI = {}
