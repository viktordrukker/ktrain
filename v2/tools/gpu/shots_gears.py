"""Gears. Neighbours turn opposite ways, and n1 * turn1 = n2 * turn2: computed, not drawn by eye."""
import math
from kit import *
BRASS, COPPER, STEEL, RED = (214, 172, 88), (198, 128, 86), (164, 176, 182), (190, 70, 52)
def mesh(t1, n1, n2, ang):
    """turn of gear 2 that touches gear 1 in direction ang, so that a tooth meets a gap"""
    return ang + math.pi - (t1 - ang) * n1 / n2 + math.pi / n2
def back(): return sc.Image.blend(world("spark"), paper((236, 222, 196)), .80)
def two(im, x, y, r1, n1, n2, t, c1=BRASS, c2=COPPER, ang=0., m2=RED):
    r2 = r1 * n2 / n1; d = r1 + r2; Ink(im).gear(x, y, r1, n1, t, c1, RED).gear(x + d * math.cos(ang), y + d * math.sin(ang), r2, n2, mesh(t, n1, n2, ang), c2, m2).done(); return im
def arc(k, x, y, r, way, c=(95, 143, 78)):
    p = [(x + r * math.cos(a), y + r * math.sin(a)) for a in [(-2.3 + i * .09) if way > 0 else (-.84 - i * .09) for i in range(17)]]; k.arrow(p, c, 5, 15)
def hosts(t, mood="spark-calm"): im = world("spark").copy(); return stand(im, hero(mood, 420), 640, 676)
def s_hosts(t): return drift(hosts(t), t, z=(1.03, 1.08), b=(.5, .56))
def s_two(t):
    a = .75 * max(0, t - .5); im = two(back(), 470, 380, 170, 16, 16, a, m2=(59, 107, 136)); k = Ink(im, ease(t, 1.6, 2.6)); arc(k, 470, 380, 216, 1); arc(k, 810, 380, 216, -1); k.done(); return camera(im, 1.03)
def s_three(t):
    a = .75 * max(0, t - .5); im = back(); r = 128; k = Ink(im); t2 = mesh(a, 14, 14, 0); k.gear(384, 380, r, 14, a, BRASS, RED).gear(640, 380, r, 14, t2, STEEL, (59, 107, 136)).gear(896, 380, r, 14, mesh(t2, 14, 14, 0), BRASS, RED).done()
    k = Ink(im, ease(t, 1.4, 2.4)); arc(k, 384, 380, 172, 1); arc(k, 640, 380, 172, -1); arc(k, 896, 380, 172, 1); k.done(); return camera(im, 1.03)
def s_fast(t): return camera(two(back(), 553, 370, 210, 24, 10, .5 * max(0, t - .4), ang=0, m2=(59, 107, 136)), 1.03)
def s_strong(t):
    a = 1.5 * max(0, t - .5); im = back(); x, y, r1 = 440, 250, 66; r2 = r1 * 24 / 10; X = x + r1 + r2; t2 = mesh(a, 10, 24, 0); up = -(t2 - mesh(0, 10, 24, 0)); drum = 42   # the big gear winds the rope on a drum
    lift = up * drum; k = Ink(im); wy = 640 - lift; k.line([(X + drum, y), (X + drum, wy - 52)], (92, 74, 60), 5).box(X + drum - 62, wy - 52, X + drum + 62, wy + 34, (122, 126, 134), 10).circle(X + drum, wy - 54, 11, None, w=4).done()
    k = Ink(im); k.gear(x, y, r1, 10, a, COPPER, RED).gear(X, y, r2, 24, t2, BRASS, RED).circle(X, y, drum, (150, 104, 70)).circle(X, y, 12, (70, 60, 56)).done(); return camera(im, 1.03)
def s_clock(t):
    im = back(); cx, cy = 690, 372; m = .62 * max(0, t - .5); ang = 2.75; d = 262 + 118; k = Ink(im)
    k.gear(cx + d * math.cos(ang), cy + d * math.sin(ang), 118, 18, mesh(m, 40, 18, ang), COPPER, RED).gear(cx, cy, 262, 40, m, BRASS).circle(cx, cy, 214, (196, 152, 78), w=3).circle(cx, cy, 196, (250, 244, 226), w=3)
    for i in range(12): q = i * math.pi / 6; k.line([(cx + 176 * math.sin(q), cy - 176 * math.cos(q)), (cx + (156 if i % 3 else 142) * math.sin(q), cy - (156 if i % 3 else 142) * math.cos(q))], INK, 5 if i % 3 else 9)
    h = math.pi / 2 + m / 12; k.done(); k = Ink(im); k.line([(cx, cy), (cx + 92 * math.sin(h), cy - 92 * math.cos(h))], (120, 66, 48), 13).line([(cx, cy), (cx + 148 * math.sin(m), cy - 148 * math.cos(m))], (59, 80, 100), 8).circle(cx, cy, 14, (196, 152, 78)).done(); return camera(im, 1.03)
def s_end(t): return drift(hosts(t, "spark-cheer"), t, z=(1.08, 1.03), a=(.5, .56))
SHOTS = {f"gears/{k}": v for k, v in dict(hosts=s_hosts, two=s_two, three=s_three, fast=s_fast, strong=s_strong, clock=s_clock, end=s_end).items()}
POSTER = {"gears": "two"}
AI = {}
