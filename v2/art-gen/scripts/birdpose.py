"""Coloured mannequins of the four birds. Words alone give the same standing bird every time, so every pose is drawn first and the model only paints it.
Angles: 0 right, 90 up, 180 back. The soles stand on GROUND; a bird is drawn around the middle of the ground line and made bigger by its zoom."""
import numpy as np
from PIL import Image, ImageDraw
N, GROUND, WALL = 832, 775, (200, 168, 240); INK = (52, 38, 34)
B = {  # body half length and half height, head, neck width, hip, leg length, colours
 "duck": dict(zoom=1.42, body=(128, 90), head=(70, 66), neck=62, hip=(-14, 66), leg=62, wing=195, stand=(0, 142), at=(110, -130), c=(222, 206, 184), c2=(244, 238, 226), breast=(140, 84, 62), hc=(62, 128, 92), ring=(244, 242, 236), bill=(232, 176, 66), foot=(232, 140, 58), wc=(150, 128, 108), wf=(176, 158, 138), patch=(78, 110, 172), tail=(206, 194, 176), web=True),
 "chick": dict(zoom=1.75, body=(98, 92), head=(84, 80), neck=120, hip=(-8, 72), leg=46, wing=96, stand=(0, 128), at=(52, -104), c=(250, 222, 122), c2=(253, 236, 164), breast=None, hc=(251, 226, 132), ring=None, bill=(232, 158, 92), foot=(226, 150, 88), wc=(244, 206, 96), wf=(248, 216, 116), patch=None, tail=(244, 206, 96), web=False),
 "goose": dict(zoom=1.3, body=(146, 100), head=(62, 56), neck=66, hip=(-12, 76), leg=66, wing=212, stand=(0, 156), at=(122, -176), c=(206, 202, 196), c2=(244, 241, 234), breast=None, hc=(214, 210, 204), ring=None, bill=(238, 146, 66), foot=(236, 142, 72), wc=(176, 172, 168), wf=(200, 196, 190), patch=None, tail=(238, 234, 226), web=True),
 "dove": dict(zoom=1.32, body=(128, 74), head=(56, 52), neck=70, hip=(-6, 56), leg=48, wing=212, stand=(0, 116), at=(100, -84), c=(246, 241, 232), c2=(250, 246, 238), breast=None, hc=(248, 243, 234), ring=None, bill=(178, 148, 142), foot=(206, 118, 112), wc=(232, 224, 214), wf=(242, 236, 226), patch=None, tail=(238, 231, 221), web=False),
}
D = lambda a: np.array([np.cos(np.deg2rad(a)), -np.sin(np.deg2rad(a))])
V = lambda *p: np.array(p, float)
class Pen:
    def __init__(s, zoom): s.k = 2 * zoom; s.im = Image.new("RGB", (N * 2, N * 2), WALL); s.d = ImageDraw.Draw(s.im)
    def at(s, p): return tuple((np.array(p, float) - (N / 2, GROUND)) * s.k + (N, GROUND * 2))
    def poly(s, pts, c, w=3): q = [s.at(p) for p in pts]; s.d.polygon(q, fill=c); w and s.d.line(q + q[:1], fill=INK, width=w * 2, joint="curve")
    def line(s, pts, w, c=INK): s.d.line([s.at(p) for p in pts], fill=c, width=int(w * s.k), joint="curve")
    def oval(s, m, rx, ry, a, c, w=3, cut=None):
        t = np.linspace(0, 2 * np.pi, 72, endpoint=False); e = np.c_[np.cos(t) * rx, np.sin(t) * ry]; e = e if cut is None else e[cut(e)]
        r = np.deg2rad(-a); s.poly(m + e @ np.array([[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]]), c, w)
    def limb(s, p, q, w0, w1, c, ink=2):
        n = (q - p)[::-1] * (-1, 1); n = n / (np.hypot(*n) + 1e-6)
        for g, col in ((ink, INK), (0, c)) if ink else ((0, c),):
            a, b = w0 / 2 + g, w1 / 2 + g; s.poly([p + n * a, q + n * b, q - n * b, p - n * a], col, 0)
            for o, r in ((p, a), (q, b)): s.d.ellipse([*s.at(o - r), *s.at(o + r)], fill=col)
    def feather(s, p, a, l, w, c): s.oval(p + D(a) * l / 2, l / 2, w / 2, a, c, 2)
def mix(c, d, k): return tuple(int(x * (1 - k) + y * k) for x, y in zip(c, d))

def wing(s, b, sh, far, a1, l1, a2, l2, fan, back, curl=0, chord=.62):
    """arm from the shoulder along a1 to the wrist, then long feathers fanned from a2 by fan degrees, short ones along the arm towards back; lengths are shares of the wing length"""
    k = .24 if far else 0; cw, cf = mix(b["wc"], (120, 104, 110), k), mix(b["wf"], (120, 104, 110), k); L = b["wing"]; w = L * .2; wr = sh + D(a1) * L * l1
    m = 5
    for i in range(m): t = i / m; s.feather(sh + (wr - sh) * (.12 + t * .88), back + (a2 + fan - back) * t, L * chord * (.72 + .28 * t), w * 1.15, cf)
    for i in reversed(range(6)): t = i / 5; s.feather(wr, a2 + fan * t, L * l2 * (1 - .22 * t), w * .95, cf)
    if b["patch"] and not far: s.limb(sh + (wr - sh) * .35 + D((a1 + back) / 2) * L * .2, sh + (wr - sh) * .85 + D((a1 + back) / 2) * L * .22, 16, 16, b["patch"])
    s.limb(sh, wr, L * .3, L * .2, cw); s.limb(wr, wr + D(a2 + fan * .15) * L * l2 * .3, L * .2, L * .1, cw)

def leg(s, b, hip, foot, far, kind="flat", knee=10):
    """foot: where the sole is; kind: flat, toe (only the tips touch), hang (folded, in the air), fwd (toes up and spread before landing)"""
    c = mix(b["foot"], (110, 70, 60), .28 if far else 0); w = 20 if b["web"] else 13; l = np.hypot(*(foot - hip)); n = (hip - foot)[::-1] * (1, -1) / (l + 1e-6); n = n if n[0] < 0 else -n
    k = (hip + foot) / 2 + n * knee; s.limb(hip, k, w * 1.5, w, c); s.limb(k, foot, w, w * .9, c); u = {"flat": 0, "toe": -58, "hang": -72, "fwd": 42, "back": -140}[kind]
    F = 62 if b["web"] else 44; f = foot + V(-4, 0)
    if b["web"] and kind in ("flat", "fwd"): s.poly([f + D(u + 90) * 10 - D(u) * 12, f + D(u + 90) * 9 + D(u) * 10, f + D(u - 2) * F, f + D(u - 10) * F * .85, f - D(u) * 12 + D(u - 90) * 4], c, 2)
    elif b["web"]: s.limb(f, f + D(u) * F * .78, 14, 9, c)
    else:
        for e in (-16, 2, 18) if kind in ("flat", "fwd", "toe") else (-6, 6): s.limb(f, f + D(u + e * (.55 if kind != "fwd" else 1)) * F * (1 if kind != "hang" else .7), 9, 6, c)
        kind != "hang" and s.limb(f, f - D(u) * 15, 8, 5, c)

def head(s, b, name, m, tilt=0, open_=0, eye="open", turn=False):
    rx, ry = b["head"]; f = -1 if turn else 1; X = lambda a: 180 - a if turn else a
    bl = {"duck": 62, "chick": 26, "goose": 54, "dove": 26}[name]; bh = {"duck": 17, "chick": 12, "goose": 21, "dove": 9}[name]; r = m + D(X(tilt - 10)) * rx * .84
    u, v = D(X(tilt - 8)), D(X(tilt + 82))
    if open_: lo = D(X(tilt - 8 - open_)); s.poly([r - v * bh * .2, r + lo * bl * .86 - v * 2, r + lo * bl * .8 - v * bh * .6, r - v * bh * 1.1], mix(b["bill"], (170, 90, 60), .3), 2); s.poly([r, r + u * bl * .5, r + lo * bl * .5, r - v * bh * .5], (206, 120, 112), 0)
    top = D(X(tilt - 8 + open_ * .35)); s.poly([r + v * bh, r + top * bl * .55 + v * bh * .45, r + top * bl + v * bh * .1, r + top * bl * .97 - v * bh * .35, r - v * bh * (.35 if open_ else .95)], b["bill"], 2)
    s.oval(m, rx, ry, X(tilt), b["hc"]); e = m + D(X(tilt + 14)) * rx * .42; R = {"duck": 14, "chick": 16, "goose": 12, "dove": 12}[name]
    if name == "chick": s.oval(m + D(X(tilt - 32)) * rx * .55, 15, 10, 0, (248, 190, 130), 0)
    if eye == "open": s.oval(e, R, R * 1.08, 0, (34, 24, 24), 0); s.oval(e + V(4, -5), R * .32, R * .32, 0, (255, 255, 255), 0)
    else: t = np.linspace(200, 340, 9) if eye == "shut" else np.linspace(160, 20, 9); s.line([e + D(a) * R + V(0, -R * .3 if eye == "shut" else R * .4) for a in t], 4)

def draw(name, pitch=0, up=0, x=-20, at=(0, 0), tilt=0, open_=0, eye="open", turn=False, wn=None, wf=None, near=(0, 0, "flat"), far=(0, 0, "flat"), fat=(1, 1), fan=0, tail=0, neck=True, lift=0):
    """pitch: breast up by so many degrees; up: body higher than standing; at: head moved from its resting place; wn, wf: near and far wing (None: folded); near, far: sole moved from under the hip (x, height above ground, kind)"""
    b = B[name]; s = Pen(b["zoom"]); m = V(N / 2 + x, GROUND - b["stand"][1] - up); rx, ry = b["body"][0] * fat[0], b["body"][1] * fat[1]; P = lambda u, v: m + D(pitch) * u - D(pitch + 90) * v
    hd = m + np.array(b["at"]) + at; sh = P(rx * .32, -ry * .35) if name != "chick" else P(-rx * .12, ry * .02); hp = P(*b["hip"])
    if wf: wing(s, b, sh + V(16, -4) if name != "chick" else P(rx * .55, 0), True, *wf)
    hx = m[0] + b["hip"][0]; tip = {"toe": (38, 32), "hang": (40, 30)}   # the sole is so high that the tips just touch the ground line
    spot = lambda q, dx: V(hx + dx + q[0], GROUND - 8 - max(q[1], tip.get(q[2], (0, 0))[0 if b["web"] else 1]))
    leg(s, b, hp + V(20, -4), spot(far, 24), True, far[2])
    tl = {"duck": .62, "chick": .34, "goose": .5, "dove": .95}[name] * rx; n = 5 if fan else 3
    for i in range(n): s.feather(P(-rx * .72, -ry * .1), 180 + pitch - (20 if name != "dove" else 2) - tail + (i - (n - 1) / 2) * (fan or 9), tl + rx * .25, 34 if name != "dove" else 30, b["tail"])
    if neck and name != "chick": s.limb(P(rx * .62, -ry * .2), hd + D(-100) * 8, b["neck"] * 1.5, b["neck"], b["breast"] or b["c"]); b["ring"] and s.limb(P(rx * .62, -ry * .2) * .5 + hd * .5, hd, b["neck"] * 1.06, b["neck"], b["ring"]); s.limb(P(rx * .62, -ry * .2) * .36 + hd * .64, hd, b["neck"], b["neck"], b["hc"])
    s.oval(m, rx, ry, pitch, b["c"]); s.oval(P(4, ry * .42), rx * .78, ry * .5, pitch, b["c2"], 0)
    if b["breast"]: s.oval(m, rx - 3, ry - 3, pitch, b["breast"], 0, lambda e: e[:, 0] > rx * .5)
    elif neck: s.limb(P(rx * .5, -ry * .1), hd + D(-100) * 12, b["neck"] * 1.3, b["neck"] * .94, b["c"], 0) if name != "chick" else s.limb(P(rx * .2, -ry * .1), hd, 150, 140, b["c"], 0)
    if b["ring"] and neck: u = hd - P(rx * .5, 0); u = u / np.hypot(*u); c = hd - u * (b["head"][1] + 3); v = V(-u[1], u[0]); s.line([c + v * b["neck"] * .55, c - v * b["neck"] * .55], 15, b["ring"])
    leg(s, b, hp, spot(near, -6), False, near[2])
    if wn: wing(s, b, sh, False, *wn)
    elif wn is None:
        if name == "chick": s.oval(P(-10, -2), 46, 32, pitch - 8 + 180, b["wc"], 2)
        else:
            for i in range(4): s.feather(P(rx * .28, -ry * .26), 180 + pitch - 2 + i * 7, rx * (1.3 - .14 * i), ry * .42, b["wf"])
            b["patch"] and s.limb(P(-rx * .5, ry * .2), P(-rx * .2, ry * .24), 15, 15, b["patch"]); s.oval(P(rx * .08, -ry * .22), rx * .44, ry * .46, pitch, b["wc"], 2)
    head(s, b, name, hd, tilt, open_, eye, turn); return s.im.resize((N, N), Image.LANCZOS)
if __name__ == "__main__":
    import sys
    o = Image.new("RGB", (N * 2, N)); [o.paste(draw(n).resize((N // 2, N // 2)), (i % 4 * N // 2, 0)) for i, n in enumerate(B)]
    U, M, W = (105, .5, 100, .75, 60, 185), (170, .35, 168, .85, 45, 235), (-70, .45, -78, .75, -60, -160)
    [o.paste(draw(n, 10, 60, wn=w, wf=w2, near=(-30, 50, "hang"), far=(-30, 55, "hang")).resize((N // 2, N // 2)), (i * N // 2, N // 2)) for i, (n, w, w2) in enumerate((("duck", U, (78, .5, 70, .75, 50, 150)), ("goose", M, (150, .4, 140, .7, 40, 200)), ("dove", W, W), ("chick", U, U)))]
    o.save(sys.argv[1])
