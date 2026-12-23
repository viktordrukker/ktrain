"""Why a lamp shines: battery, two wires, a loop. The dots run from plus through the lamp to minus only while the loop is closed."""
import math
from kit import *
import alive
from rig import key, settle, blink
from puppets import missy, go
from shots_ship import zoom
OFF, HOT = (146, 146, 144), (255, 224, 130)
BA, BU = (390, 540), (856, 540)                                                                             # battery and bulb on the table
TOP = curve([(390, 442), (391, 412), (414, 392), (446, 420), (478, 486), (560, 520), (660, 522), (740, 508), (790, 520), (828, 532)])      # plus -> side of the lamp base
LOW = curve([(856, 566), (850, 594), (770, 604), (640, 602), (520, 606), (440, 628), (400, 634), (390, 622)])                  # bottom of the lamp base -> minus
INSIDE = [(844, 511), (835, 453), (877, 453), (868, 511)]
EDGE = 547                                                                                                  # the far edge of the table
def desk(): return part("lamp/parts/desk").copy()
def battery(k):
    x, y = BA; k.box(x - 58, y - 78, x + 58, y + 78, (92, 128, 92), 12).box(x - 58, y - 78, x + 58, y - 26, (214, 164, 70), 12).box(x - 18, y - 96, x + 18, y - 78, (178, 180, 184), 4)
    k.line([(x - 15, y - 52), (x + 15, y - 52)], INK, 5).line([(x, y - 67), (x, y - 37)], INK, 5).line([(x - 15, y + 40), (x + 15, y + 40)], (240, 236, 220), 5)
def bulb(im, x, y, r, on, shake=0., g=1.):
    if on > 0: glow(im, x, y - r * 1.5, r * 3.4, a=.62 * on * g); glow(im, x, y - r * 1.5, r * 1.7, (255, 238, 180), .8 * on * g)
    k = Ink(im); c = tuple(round(a + (b - a) * on) for a, b in zip(OFF, HOT)); glass = [(x + r * 1.02 * math.cos(a), y - r * 1.55 + r * 1.02 * math.sin(a)) for a in [math.radians(q) for q in range(128, 413, 5)]]
    k.poly(glass + [(x + r * .42, y - r * .42), (x - r * .42, y - r * .42)], c); k.box(x - r * .44, y - r * .46, x + r * .44, y + r * .34, (176, 160, 120), 5)
    for i in range(3): k.line([(x - r * .44, y - r * .26 + i * r * .2), (x + r * .44, y - r * .18 + i * r * .2)], INK, 2)
    w = tuple(round(a + (b - a) * on) for a, b in zip((96, 88, 84), (222, 92, 30))); q = r * .34; k.line([(x - r * .2, y - r * .46), (x - q, y - r * 1.4)], INK, 2).line([(x + r * .2, y - r * .46), (x + q, y - r * 1.4)], INK, 2)
    k.line([(x - q + 2 * q * i / 24, y - r * 1.4 - r * .12 * math.sin(i * math.pi / 3) + shake * math.sin(i * 2.1 + shake * 9)) for i in range(25)], w, 3.5); k.done(); return im
def wire(k, p, u=1., c=(170, 68, 52)):
    if u > 0: k.tube(cut(p, u), c, 7, lw=2)
AX, AF, AH = 620, 930, 800
RL, RR = (500, 578), (742, 578)                                                                             # her hands on the table
def scene(t, up=1., low=1., on=1., run=None, left=RL, right=RR, pose=None, lean=0., switch=None, shake=0.):
    """up, low: how much of each wire is laid; run: time for the running dots. Aya sits behind the table; without the lamp the room is dim"""
    im = desk(); br = 1.5 * math.sin(t * 1.9); f = lambda p: (p[0], p[1] - br * .3)
    def table(o): o.paste(desk().crop((0, EDGE, W, H)), (0, EDGE)); shadow(o, left[0], max(left[1] + 14, 590), 30, 5, .18); shadow(o, right[0], max(right[1] + 14, 590), 30, 5, .18)
    missy(im, AX, AF, AH, t, left=f(left), right=f(right), hold=table, shade=False, lean=lean, pose=pose)
    if on < 1: im = dim(im, .42 * (1 - on))
    if on > 0: glow(im, BU[0], BU[1] - 93, 520, (255, 206, 120), .20 * on)
    shadow(im, BA[0], 618, 80); shadow(im, BU[0], 566, 50); bulb(im, *BU, 62, on, shake); k = Ink(im); wire(k, TOP, up); wire(k, LOW, low, (66, 98, 124)); battery(k)
    for q, p, c in ((up, TOP, (214, 150, 90)), (low, LOW, (214, 150, 90))):                                    # the bare end of a wire that is not connected yet
        if 0 < q < 1: x, y = along(p, q); k.circle(x, y, 5, c, w=1.5)
    k.done()
    if run is not None:
        loop = TOP + INSIDE + LOW; k = Ink(im)
        for i in range(17): x, y = along(loop, (i / 17 + run * .055) % 1); k.circle(x, y, 7.5, (255, 226, 92), (150, 104, 30), 1.5)
        k.done()
    switch and switch(im); return fingers(im, t, up, low, left, right, on, run)
def fingers(im, *a): return im
def s_apart(t):
    """she looks at the battery, at the lamp, taps the glass: no light"""
    L = key(t, (.5, 0), (1.0, -1), (1.9, -1), (2.4, 1), (4.2, 1), (4.6, 0)); tap = key(t, (2.3, 0), (2.8, 1), (4.0, 1), (4.4, 0)); knock = 10 * max(0, math.sin((t - 2.8) * 9)) * (2.8 < t < 3.85); hum = key(t, (4.1, 0), (4.5, 1)); r_ = go(RR, (800 - knock, 452), tap)
    return zoom(scene(t, 0, 0, 0, right=r_, shake=1.4 * (knock > 5), pose={"_look": (L, .55), "_turn": L * .9, "head": .03 * L + .03 * hum, "_oh": .5 * hum, "_lid": blink(t, .4, 2.1, 4.3)}, lean=.03 * tap), t, (0, 1.03, .5, .5), (5, 1.10, .5, .5))
def lay_(t, p, u, first, a, b, swap):
    """the two hands lead the end of the wire: one gives it to the other at `swap`"""
    x, y = along(p, max(.001, u)); g = ease(u, swap - .10, swap + .10); s, e = (a, b); return go((x, y + 8), s, g), go(e, (x, y + 8), g)
def s_one(t):
    u = ease(t, .7, 3.0); reach = key(t, (.2, 0), (.65, 1)); done = key(t, (3.05, 0), (3.6, 1)); l, r_ = lay_(t, TOP, u, 0, RL, RR, .55); l = go(RL, l, reach) if u < .75 else RL; r_ = go(r_, RR, done); x = along(TOP, max(.001, u))[0]; L = (x - 620) / 230 * (1 - done) * reach + .9 * key(t, (3.3, 0), (3.6, 1), (4.3, 1), (4.7, 0)); sad = key(t, (3.8, 0), (4.2, 1))
    return zoom(scene(t, u, 0, 0, left=l, right=r_, pose={"_look": (max(-1, min(1, L)), .75), "_turn": .8 * L, "head": .04 * L + .04 * sad, "_oh": .45 * sad, "_lid": max(blink(t, 1.9, 3.6), .18 * sad)}, lean=.05 * L), t, (0, 1.05, .5, .5), (2.0, 1.12, .5, .6), (5, 1.10, .5, .54))
def s_two(t):
    """the last wire touches minus: the loop is closed and the light is there at once"""
    u = min(1, max(0, (t - .6) / 1.9)); u = u * u * (3 - 2 * u); on = ease(t, 2.5, 2.8); reach = key(t, (.1, 0), (.55, 1)); done = key(t, (2.6, 0), (3.1, 1)); x, y = along(LOW, max(.001, u)); g = ease(u, .38, .58); r_ = go(go(RR, (x, y + 6), reach), RR, g); l = go(RL, (x, y + 6), g); joy = key(t, (2.8, 0), (3.2, 1)); w = 9 * math.sin(t * 7)
    l, r_ = go(l, (442, 330 + w), joy * done), go(r_, (800, 296 - w), 0); L = (x - 620) / 230 * (1 - done) * reach + .7 * done; return zoom(scene(t, 1, u, on, left=l, right=r_, pose={"_look": (max(-1, min(1, L)), .8 - .6 * done), "_turn": .8 * L, "head": .04 * L, "_oh": key(t, (2.5, 0), (2.65, 1), (3.0, 1), (3.15, 0)), "_open": joy * .9, "_joy": 3.3 < t < 4.6}, lean=.05 * L * (1 - done)), t, (0, 1.10, .5, .56), (2.4, 1.12, .5, .56), (3.2, 1.03, .5, .5))
def s_flow(t):
    """she follows one bright dot with her eyes and her finger, all the way round"""
    loop = TOP + INSIDE + LOW; u = (4 / 17 + t * .055) % 1; u = min(.96, .02 + t * .155); x, y = along(loop, u); L = max(-1, min(1, (x - 620) / 200)); return zoom(scene(t, 1, 1, 1, run=t, left=(470, 578), pose={"_look": (L, .7), "_turn": .8 * L, "head": .045 * L, "_open": .45, "_joy": False}, lean=.02 * L), t, (0, 1.03, .5, .5), (3, 1.10, .5, .56), (6.5, 1.10, .5, .56))
def s_thread(t):
    """the thread gets hot: dark red, orange, bright; the light falls on her face"""
    on = ease(t, .8, 3.0); im = desk(); g = key(t, (1.2, 0), (2.6, 1))
    def table(o): o.paste(desk().crop((0, EDGE, W, H)), (0, EDGE))
    missy(im, 1010, 1010, 900, t, left=(880, 600), right=(1120, 600), hold=table, shade=False, lean=-.05 * g, pose={"_look": (-1, .15), "_turn": -1, "_open": .5 * g, "_oh": key(t, (1.6, 0), (2.0, .9), (2.8, .9), (3.1, 0)), "_joy": 3.7 < t < 4.7, "head": -.05 * g, "_lid": blink(t, .6, 5.0)})
    im = dim(im, .42 * (1 - on)); glow(im, 560, 300, 760, (255, 206, 120), .16 * on); bulb(im, 560, 566, 172, on, .9 * on, .55); k = Ink(im); wire(k, [(484, 740), (486, 616)]); wire(k, [(636, 740), (634, 616)], 1, (66, 98, 124)); k.done()
    if on > .5:
        k = Ink(im)
        for i in range(3): p = [(560 + (i - 1) * 46 + 6 * math.sin(v / 16 + t * 3 + i), 70 - v * .9 + 10 * math.sin(t + i)) for v in range(0, 60, 6)]; k.line(p, (255, 236, 190), 3)
        k.done()
    return zoom(im, t, (0, 1.03, .5, .5), (5.5, 1.13, .52, .46))
SW = (600, 604)
def s_switch(t):
    """she opens the switch with one finger: dark; closes it: light"""
    open_ = ease(t, 1.0, 1.4) * (1 - ease(t, 3.6, 4.0)); on = 1. if open_ < .04 else 0.; q = max(0, 1 - max(0, t - 1.02) / .25) if t < 2.5 else ease(t, 3.96, 4.15); q = q if on < 1 or t > 3.5 else 1.; x, y = SW; a = -.62 * open_; tip = (x - 46 + 96 * math.cos(a), y + 96 * math.sin(a))
    def sw(o): k = Ink(o); k.box(x - 78, y - 14, x + 78, y + 26, (222, 210, 184), 8); k.line([(x - 46, y), tip], (184, 124, 60), 9).circle(x - 46, y, 9, (150, 104, 60)).circle(x + 50, y, 9, (150, 104, 60)); k.done()
    grab = key(t, (.4, 0), (.9, 1), (1.6, 1), (2.0, .55), (3.0, .55), (3.5, 1), (4.05, 1), (4.5, 0)); r_ = go(RR, (tip[0] + 8, tip[1] - 14), grab); dark = 1 - q; w = 8 * math.sin(t * 7); joy = key(t, (4.3, 0), (4.6, 1)); l = go((470, 578), (442, 330 + w), joy)
    look = key(t, (0, .1), (.6, .1), (1.5, .1), (1.9, 1), (2.8, 1), (3.2, .1), (4.1, .1), (4.3, 1)); return zoom(scene(t, 1, 1, q, run=t if on else None, left=l, right=r_, switch=sw, pose={"_look": (look, .85 - .5 * joy), "_turn": .7 * look, "_oh": .8 * key(t, (1.3, 0), (1.6, 1), (2.6, 1), (2.9, 0)), "_open": .9 * joy, "_joy": 4.7 < t < 5.8, "_lid": blink(t, 2.2, 4.4)}, lean=.01 * look), t, (0, 1.05, .5, .54), (1.2, 1.12, .5, .56), (4.0, 1.12, .5, .56), (5.0, 1.03, .5, .5))
SHOTS = {f"lamp/{k}": v for k, v in dict(apart=s_apart, one=s_one, two=s_two, flow=s_flow, thread=s_thread, switch=s_switch).items()}
POSTER = {"lamp": "flow"}
AI = {}
