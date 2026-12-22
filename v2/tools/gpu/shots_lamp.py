"""Why a lamp shines: battery, two wires, a loop. The dots run from plus through the lamp to minus only while the loop is closed."""
import math
from kit import *
OFF, HOT = (226, 226, 214), (255, 224, 130)
BA, BU = (330, 540), (890, 540)                                                                             # battery and bulb on the table
TOP = curve([(330, 442), (326, 320), (430, 236), (640, 226), (762, 290), (792, 430), (812, 520), (862, 532)])      # plus -> side of the lamp base
LOW = curve([(890, 566), (886, 624), (780, 652), (600, 650), (420, 652), (346, 648), (330, 622)])                  # bottom of the lamp base -> minus
INSIDE = [(878, 511), (869, 453), (911, 453), (902, 511)]
def desk(): return part("lamp/parts/desk").copy()
def battery(k):
    x, y = BA; k.box(x - 58, y - 78, x + 58, y + 78, (92, 128, 92), 12).box(x - 58, y - 78, x + 58, y - 26, (214, 164, 70), 12).box(x - 18, y - 96, x + 18, y - 78, (178, 180, 184), 4)
    k.line([(x - 15, y - 52), (x + 15, y - 52)], INK, 5).line([(x, y - 67), (x, y - 37)], INK, 5).line([(x - 15, y + 40), (x + 15, y + 40)], (240, 236, 220), 5)
def bulb(im, x, y, r, on):
    if on > 0: glow(im, x, y - r * 1.5, r * 3.4, a=.62 * on); glow(im, x, y - r * 1.5, r * 1.7, (255, 238, 180), .8 * on)
    k = Ink(im); c = tuple(round(a + (b - a) * on) for a, b in zip(OFF, HOT)); glass = [(x + r * 1.02 * math.cos(a), y - r * 1.55 + r * 1.02 * math.sin(a)) for a in [math.radians(q) for q in range(128, 413, 5)]]
    k.poly(glass + [(x + r * .42, y - r * .42), (x - r * .42, y - r * .42)], c); k.box(x - r * .44, y - r * .46, x + r * .44, y + r * .34, (176, 160, 120), 5)
    for i in range(3): k.line([(x - r * .44, y - r * .26 + i * r * .2), (x + r * .44, y - r * .18 + i * r * .2)], INK, 2)
    w = (222, 92, 30) if on > .5 else (96, 88, 84); q = r * .34; k.line([(x - r * .2, y - r * .46), (x - q, y - r * 1.4)], INK, 2).line([(x + r * .2, y - r * .46), (x + q, y - r * 1.4)], INK, 2)
    k.line([(x - q + 2 * q * i / 24, y - r * 1.4 - r * .12 * math.sin(i * math.pi / 3)) for i in range(25)], w, 3.5); k.done(); return im
def wire(k, p, u=1., c=(170, 68, 52)):
    if u > 0: k.tube(cut(p, u), c, 7, lw=2)
def scene(up=1., low=1., on=1., run=None):
    """up, low: how much of each wire is laid; run: time for the running dots"""
    im = dim(desk(), .30 * (1 - on)) if on < 1 else desk(); shadow(im, BA[0], 618, 80); shadow(im, BU[0], 566, 50); bulb(im, *BU, 62, on); k = Ink(im); L = LOW
    wire(k, TOP, up); wire(k, L, low, (66, 98, 124)); battery(k); k.done()
    if run is not None:
        loop = TOP + INSIDE + LOW; k = Ink(im)
        for i in range(17): x, y = along(loop, (i / 17 + run * .055) % 1); k.circle(x, y, 7.5, (255, 226, 92), (150, 104, 30), 1.5)
        k.done()
    return im
def s_apart(t): return drift(scene(0, 0, 0), t, z=(1.03, 1.06))
def s_one(t): return camera(scene(ease(t, .5, 2.6), 0, 0), 1.04)
def s_two(t): return camera(scene(1, min(1, max(0, (t - .4) / 1.9)), ease(t, 2.3, 2.9)), 1.04)
def s_flow(t): return camera(scene(1, 1, 1, run=t), 1.04)
def s_thread(t):
    im = dim(desk(), .35); im = im.convert("RGBA"); on = ease(t, .8, 2.8); bulb(im, 640, 560, 178, on); k = Ink(im); wire(k, [(560, 720), (562, 610)]); wire(k, [(720, 720), (718, 610)], 1, (66, 98, 124)); k.done(); return drift(im, t, z=(1.03, 1.10), b=(.5, .46))
SW = (600, 650)
def s_switch(t):
    open_ = ease(t, 1.0, 1.5) * (1 - ease(t, 3.6, 4.1)); on = 1. if open_ < .04 else 0.; q = max(0, 1 - max(0, t - 1.02) / .25) if t < 2.5 else ease(t, 4.02, 4.2); im = scene(1, 1, q if on < 1 or t > 3.5 else 1., run=t if on else None); x, y = SW
    k = Ink(im); k.box(x - 78, y - 14, x + 78, y + 26, (222, 210, 184), 8); a = -.62 * open_; k.line([(x - 46, y), (x - 46 + 96 * math.cos(a), y + 96 * math.sin(a))], (184, 124, 60), 9).circle(x - 46, y, 9, (150, 104, 60)).circle(x + 50, y, 9, (150, 104, 60)); k.done(); return camera(im, 1.04)
SHOTS = {f"lamp/{k}": v for k, v in dict(apart=s_apart, one=s_one, two=s_two, flow=s_flow, thread=s_thread, switch=s_switch).items()}
POSTER = {"lamp": "flow"}
AI = {}
