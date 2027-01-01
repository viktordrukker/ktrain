"""The big paper crane that carries a child over the river: folded paper drawn plane by plane, the wings turn on their hinges, so it is the same crane in every frame. Below it a round wooden stick on two cords to hold on to.
python bigcrane.py <art-gen/forest>     -> crane/crane-big-1..4.webp and its points in birds.json. Order of the beat: 1 up, 2 on the way down, 3 down, 4 on the way up"""
import json, os, sys
import numpy as np
from birdlegs import tube
from birdwings import Wash
from birdfinal import save
C = np.array((392., 352.)); PAPER, SHADE, DEEP = (252, 249, 242), (226, 224, 232), (206, 205, 220); L = 262; BOX = (100, 44, 728, 604); HOLD = (8, 190); BAR = 74
#            near the body, beyond the fold
BEAT = {1: (62, 74), 2: (-6, 8), 3: (-32, -18), 4: (50, 45)}
R = lambda a: (np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a)))
def wing(s, k, far):
    """hinge along the body, one fold across, the tip follows later than the arm"""
    a, b = (-84, 2), (76, 4); sg = -1 if far else 1
    if far: a, b = (-58, -26), (64, -24)
    def out(d, e, x):                       # d, e: how far out on the first and the second plane; x: backwards
        (c1, s1), (c2, s2) = R(BEAT[k][0]), R(BEAT[k][1]); z, y = d * c1 + e * c2, d * s1 + e * s2; return np.array((x - sg * .16 * z, -y + (.50 if not far else -.30) * z))
    a, b = np.array(a, float), np.array(b, float); d, e = L * .46, L * .54; tip = np.array((-64 if not far else 6, (a[1] + b[1]) / 2)) + out(d, e, -58 if not far else -22); f = lambda t, h: h + (np.array((tip[0], 0)) - (h[0], 0)) * t
    m1, m2 = (a * .55 + np.array((-64 if not far else 6, a[1])) * .45) + out(d, 0, -28 if not far else -10), (b * .55 + np.array((-64 if not far else 6, b[1])) * .45) + out(d, 0, -28 if not far else -10); mid = (a + b) / 2; mm = (m1 + m2) / 2
    lit = (PAPER, SHADE) if not far else (DEEP, SHADE); up = BEAT[k][0] > 0
    s.shape([C + p for p in (a, m1, m2, b)], lit[0] if up or far else PAPER, 2, 14, .05, [([C + mid, C + mm], 1.1, 105)], (C + a * .5 + mm * .5, (.9, .45), 150, .07)); s.shape([C + p for p in (m1, tip, m2)], lit[1] if up and not far else lit[0], 2, 14, .05, [([C + mm, C + tip * .93 + mm * .07], 1.1, 105)], (C + mm, (.3, -.95), 170, -.04))
def crane(k):
    s = Wash(11); s.grain = .011; P = lambda *p: [C + np.array(q, float) for q in p]
    wing(s, k, True)
    s.shape(P((-262, -176), (-28, -38), (-88, 10)), PAPER, 2, 12, .07, [(P((-250, -166), (-60, -14)), 1.1, 105)], (C + (-60, -10), (-.8, -.6), 200, -.03)); s.shape(P((-262, -176), (-60, -14), (-88, 10)), SHADE, 2, 12, .05)
    s.shape(P((206, -196), (34, -38), (92, 10)), PAPER, 2, 12, .07); s.shape(P((206, -196), (64, -14), (92, 10)), SHADE, 2, 12, .05); s.shape(P((206, -196), (290, -136), (186, -160)), PAPER, 2, 8, .07, [(P((206, -190), (272, -140)), 1, 90)])
    h = np.array(HOLD, float)
    for x in (-1, 1): a, b = C + (x * 34 + 2, 40), C + h + (x * (BAR - 18), 0); t = np.linspace(0, 1, 16)[:, None]; s.shape(tube(a * (1 - t) + b * t + np.sin(t * np.pi) * (x * 5, 0), np.full(16, 6.5)), (196, 112, 82), 1.3, 2, .2, [((lambda p: [p + (-2.5, -1.5), p + (2.5, 1.5)])(a * (1 - u) + b * u + np.sin(u * np.pi) * np.array((x * 5, 0))), .9, 120) for u in np.linspace(.06, .94, 17)])
    t = np.linspace(0, 1, 30)[:, None]; w = 17 + 1.2 * np.sin(t[:, 0] * 9); w[[0, -1]] = 9; w[[1, -2]] = 14; s.shape(tube(C + h + (t - .5) * (BAR * 2, 0), w), (214, 172, 122), 1.9, 4, .25, [(C + h + np.c_[np.linspace(-.42, .40, 12) * BAR * 2, y + np.sin(np.linspace(0, 5, 12) + y) * .8], .9, 90) for y in (-3.5, 2.5)])
    for x in (-1, 1): q = C + h + (x * (BAR - 18), 0); [s.shape(tube(np.array([q + (d, -10), q + (d + .6, 0), q + (d, 10)]), np.array((5.5, 6, 5.5))), (186, 102, 74), 1.2, 2, .2) for d in (-5, 0, 5)]
    s.shape(P((-100, 2), (0, -58), (100, 2)), SHADE, 2, 12, .05, [(P((0, -56), (0, 0)), 1.1, 105)]); s.shape(P((-100, 2), (100, 2), (0, 80)), PAPER, 2, 12, .07, [(P((0, 4), (0, 78)), 1.1, 105)], (C, (.8, .6), 110, .08)); wing(s, k, False)
    q = s.done(); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return q.round().clip(0, 255).astype(np.uint8)
def main(out):
    os.makedirs(f"{out}/crane", exist_ok=True); s = 560 / (BOX[3] - BOX[1]); f = lambda p: [round((C[0] + p[0] - BOX[0]) * s), round((C[1] + p[1] - BOX[1]) * s)]
    for k in BEAT: save(crane(k), f"{out}/crane/crane-big-{k}.webp", BOX)
    J = json.load(open(f"{out}/birds.json")); J["crane"] = dict(size=[round((BOX[2] - BOX[0]) * s), 560], hold=f(HOLD), holdHalf=round((BAR - 26) * s), body=f((0, 0)), head=f((226, -168)), frames=[f"crane-big-{k}" for k in BEAT]); json.dump(J, open(f"{out}/birds.json", "w"), indent=1)
if __name__ == "__main__": main(sys.argv[1])
