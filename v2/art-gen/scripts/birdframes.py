"""Every pose of the four birds as numbers for birdpose.draw, and a few words for the painter. Times and poses: v2/design/mvp/research/motion.md.
python birdframes.py <out.png> <bird>    draws all mannequins of a bird on one sheet"""
# wings: arm angle, arm share, hand angle, hand share, fan of the long feathers, where the short feathers point
UP, UP2 = (112, .5, 104, .78, 52, 195), (74, .5, 66, .78, 52, 150)            # high: near wing behind, far wing before: a V
SIDE, SIDE2 = (184, .42, 172, .8, 46, 250, -24), (-2, .42, 12, .8, -46, -70, 24)        # spread to both sides, the tips bent up by the air
DOWN, DOWN2 = (-80, .42, -60, .66, -44, -150, 12), (-50, .42, -36, .64, -44, -110, 12)  # down and forward
MID, MID2 = (196, .36, 194, .8, 42, 246, -14), (148, .42, 150, .7, 40, 205, -10)         # flying, the beat half way down, seen from the side
BACK, BACK2 = (118, .46, 205, .62, 44, 232, 16), (84, .46, 176, .6, 44, 200, 16)       # the way up: wrist first, the hand folded, feathers hang
HALF, HALF2 = (150, .4, 196, .7, 34, 225), (112, .4, 170, .6, 34, 200)         # a little open
S = lambda x, h=0, k="flat": (x, h, k)
U = "both wings raised high in an open V, long feathers spread, one wing behind the other"; M = "both wings spread wide out to the two sides, the feather tips bent a little upward"
W = "both wings beaten down and forward, the feathers pointing down"; R = "both wings half folded on their way up, the wrists high, the feathers hanging down"; F = "flying through the air, both feet tucked back under the tail, "
MM = "the near wing stretched back over its side and the far wing seen behind the back, in the middle of a beat"; HAPPY = ", the eye closed in a happy upward curve like a smile"
def waddle(a, neck=(0, 0), n2=(0, 0), d=36, **k):
    return {"run-1": (dict(pitch=-2, at=neck, near=S(d), far=S(-d - 14, 7, "toe"), **k), "walking: the near foot is set down flat in front, the far foot is behind on its toes"),
            "run-2": (dict(pitch=5, up=5, at=n2, near=S(2), far=S(-6, 30, "hang"), **k), "walking: it stands on the near foot only, the far foot is lifted and hangs folded"),
            "run-3": (dict(pitch=-2, at=neck, near=S(-d + 4, 7, "toe"), far=S(d - 10), **k), "walking: the far foot is set down flat in front, the near foot is behind on its toes"),
            "run-4": (dict(pitch=5, up=5, at=n2, near=S(0, 30, "hang"), far=S(-8), **k), "walking: it stands on the far foot only, the near foot is lifted and hangs folded")} | a
def flaps(p, at, up, **k):
    f = dict(pitch=p, at=at, near=S(6), far=S(-2), **k); u = dict(f, up=up); w = "standing upright on both feet with the breast up, flapping: "
    return {"flap-1": (dict(u, wn=UP, wf=UP2), w + U), "flap-2": (dict(u, wn=SIDE, wf=SIDE2), w + M), "flap-3": (dict(u, up=up + 6, wn=DOWN, wf=DOWN2), w + W)}
def fly(p, at, h, x=-52, kind="back", **k):
    f = dict(pitch=p, at=at, near=S(x, h, kind), far=S(x - 6, h + 8, kind), **k)
    return {"fly-1": (dict(f, up=0, wn=UP, wf=UP2), F + U), "fly-2": (dict(f, up=6, wn=MID, wf=MID2), F + MM), "fly-3": (dict(f, up=14, wn=DOWN, wf=DOWN2), F + W), "fly-4": (dict(f, up=6, wn=BACK, wf=BACK2), F + R)}
def joy(p, at, up, **k):
    return {"joy-1": (dict(up=-14, at=(0, 6), eye="happy", fat=(1.04, .96), wn=HALF, wf=HALF2, **k), "glad, crouching before a little hop, wings a little open" + HAPPY),
            "joy-2": (dict(pitch=p, at=at, up=up, eye="happy", wn=UP, wf=UP2, near=S(-22, up - 8, "hang"), far=S(-26, up - 2, "hang"), **k), "hopping up for joy, both feet off the ground, " + U + HAPPY),
            "joy-3": (dict(pitch=p, at=at, up=up + 8, eye="happy", wn=SIDE, wf=SIDE2, near=S(0, up, "hang"), far=S(4, up + 4, "hang"), **k), "high in a hop for joy, both feet off the ground, " + M + HAPPY),
            "joy-4": (dict(pitch=p * .4, at=(at[0] * .4, at[1] * .4), up=-4, eye="happy", wn=(-98, .36, -84, .56, -50, -175), wf=(-38, .36, -30, .56, -44, -95), near=S(14), far=S(10), **k), "just landed after a hop of joy on both feet, " + W + HAPPY)}
BL = {"sit": (dict(), ""), "blink": (dict(eye="shut"), "the eye softly closed, one calm curved line")}
SW = "swimming: the breast and belly as if resting on water, body level, "
def swim(up): return {"swim-1": (dict(up=-up, tail=8, near=S(24, 0, "flat"), far=S(-40, 4, "hang")), SW + "the near foot paddles forward, the far foot paddles back"), "swim-2": (dict(up=-up, pitch=3, at=(8, 2), tail=12, near=S(-34, 2, "hang"), far=S(22, 4, "flat")), SW + "the near foot paddles back, the far foot paddles forward")}
# two steps in six frames; near foot, far foot: three frames later the same with the other foot
def steps(reach, lift, fwd="fwd", k=16):
    c = [S(reach, 12, fwd), S(reach * .5, 0), S(-reach * .3, 0), S(-reach, 10, "toe"), S(-reach * .9, lift, "hang"), S(reach * .55, lift * .8, "fwd")]; return [(c[i], S(c[(i + 3) % 6][0] - k, *c[(i + 3) % 6][1:])) for i in range(6)]
def waddle6(neck, **k):
    """heavy rocking: the body sinks on the foot that slaps down and swings over it, the tail wags to the other side"""
    o = {}
    for i, (n, f) in enumerate(steps(60, 58)):
        sd = 1 if i < 3 else -1; j = i % 3; o[f"run-{i + 1}"] = (dict(pitch=(-9, 1, 9)[j] + 2 * sd, up=(-6, 2, 20)[j], x=-20 + sd * (4, 9, 3)[j], at=(neck[0] * (1, .1, -.6)[j], neck[1] * (1, .3, -.5)[j]), tilt=sd * (2, 5, 2)[j], near=n, far=f, wag=sd * (10, 20, 6)[j], short=1 - .16 * (sd > 0) * (1, 1, .4)[j], fat=(1, 1) if j else (1.03, .97), **k), "waddling")
    return o
def scurry6():
    """tiny quick steps; on every step the head pecks forward and waits there while the body comes after"""
    o = {}
    for i, (n, f) in enumerate(steps(38, 50, "flat", 20)):
        j = i % 3; n, f = [(x, 0, k) if k == "flat" else (x, h, k) for x, h, k in (n, f)]; o[f"run-{i + 1}"] = (dict(pitch=(-10, -5, -2)[j], up=(-4, 4, 16)[j], at=((34, 14), (12, 2), (-12, -8))[j], tilt=(-8, 0, 7)[j], near=n, far=f, wag=(14, 0, -12)[j], fat=(1.03, .97) if j == 0 else (1, 1)), "scurrying")
    return o
def hop(lift, neck, **k):
    """crouch, push with both feet, in the air with half open wings, landing"""
    return {"hop-1": (dict(pitch=-4, up=-20, at=(neck[0] * .5, 10), fat=(1.05, .94), near=S(8), far=S(2), wag=12, **k), "crouching"), "hop-2": (dict(pitch=16, up=lift * .55, at=(-neck[0] * .4, -neck[1]), near=S(-22, 10, "toe"), far=S(-30, 13, "toe"), wag=-12, wn=HALF, wf=HALF2, **k), "pushing off with both feet"),
            "hop-3": (dict(pitch=7, up=lift, at=(0, -4), near=S(-12, lift + 12, "hang"), far=S(-20, lift + 18, "hang"), wag=6, wn=SIDE, wf=SIDE2, **k), "in the air"), "hop-4": (dict(pitch=10, up=4, at=(neck[0] * .3, 8), near=S(26, 8, "fwd"), far=S(20, 10, "fwd"), wag=16, fat=(1.03, .97), wn=HALF, wf=HALF2, **k), "landing")}
# a full beat: high, half way down, down and forward, deep, the wrist first with the hand folded, nearly up
DEEP, DEEP2 = (-112, .42, -98, .60, -38, -182, 14), (-78, .42, -68, .58, -38, -146, 14)
LIFT, LIFT2 = (150, .36, 236, .56, 34, 250), (116, .36, 200, .54, 34, 216)
BEAT = ((UP, UP2, 0), (MID, MID2, 8), (DOWN, DOWN2, 16), (DEEP, DEEP2, 20), (LIFT, LIFT2, 10), (BACK, BACK2, 3))
def fly6(p, at, h, x=-52, kind="back", **k): return {f"fly-{i + 1}": (dict(pitch=p, at=(at[0], at[1] - u * .3), up=u + 14, near=S(x, h + 10, kind), far=S(x - 6, h + 18, kind), wag=(u - 8) * .6, wn=n, wf=f, **k), "flying") for i, (n, f, u) in enumerate(BEAT)}
def take3(p, at, up, push=14, **k):
    """runs leaning forward with open wings, pushes off, is in the air with its feet still hanging"""
    return {"take-1": (dict(pitch=-8, at=(at[0] + 14, at[1] + 12), up=-4, near=S(46, 8, "fwd"), far=S(-50, 10, "toe"), wn=UP, wf=UP2, **k), "running up"), "take-2": (dict(pitch=p, at=at, up=push, near=S(-44, 8 + push // 4, "toe"), far=S(6, 26 + push, "hang"), wn=DOWN, wf=DOWN2, **k), "pushing off"), "take-3": (dict(pitch=p + 8, at=(at[0] * .6, at[1] - 8), up=up, near=S(-40, up + 10, "hang"), far=S(-50, up + 20, "hang"), wn=UP, wf=UP2, **k), "off the ground")}
def down3(p, at, up, **k):
    """leans back with open wings, feet forward; touches the ground; sinks on its feet, the wings closing"""
    return {"down-1": (dict(pitch=p, at=at, up=up, near=S(40, up + 8, "fwd"), far=S(32, up + 14, "fwd"), wn=SIDE, wf=SIDE2, wag=-10, **k), "feet forward"), "down-2": (dict(pitch=p * .7, at=(at[0] * .7, at[1] * .7), up=8, near=S(42, 9, "fwd"), far=S(34, 12, "fwd"), wn=UP, wf=UP2, **k), "touching the ground"), "down-3": (dict(pitch=-3, at=(8, 10), up=-16, near=S(16), far=S(8), wn=HALF, wf=HALF2, wag=14, fat=(1.04, .95)), "sinking on its feet")}
FR = {
 "duck": {**BL, **waddle({}, (8, 4), (0, -2), 46), **flaps(34, (-34, -34), 16, tail=18), **fly(10, (22, 12), 52, tail=-8),
   "land": (dict(pitch=30, at=(-22, -22), up=18, wn=SIDE, wf=SIDE2, near=S(34, 12, "fwd"), far=S(28, 16, "fwd"), fan=17, tail=34), "landing: body upright and leaning back, both wings wide open as brakes, both webbed feet stretched forward with toes up, tail spread like a fan"),
   **swim(18), "quack": (dict(at=(14, -18), tilt=12, open_=24, pitch=3), "quacking: the neck stretched a little forward and up, the bill open a little"),
   "preen": (dict(at=(-18, 60), tilt=-74, eye="shut", pitch=8), "preening: the head is bowed, the bill tidies the feathers of the breast, the eye closed"), **joy(18, (-18, -16), 44)},
 "chick": {**BL,
   "run-1": (dict(pitch=-12, at=(18, 12), near=S(34), far=S(-42, 8, "toe"), wn=(168, .5, 176, .8, 40, 225), wf=(112, .5, 120, .7, 40, 170)), "running fast, leaning forward, tiny wings held out from the body, the near foot in front, the far foot far behind"),
   "run-2": (dict(pitch=-9, at=(14, 6), up=7, near=S(4, 2), far=S(-8, 20, "hang"), wn=(146, .5, 150, .8, 40, 205), wf=(100, .5, 104, .7, 40, 160)), "running fast, leaning forward, tiny wings held out a little higher, it stands on the near foot, the far foot is lifted under the body"),
   "run-3": (dict(pitch=-12, at=(18, 12), near=S(-36, 8, "toe"), far=S(28), wn=(168, .5, 176, .8, 40, 225), wf=(112, .5, 120, .7, 40, 170)), "running fast, leaning forward, tiny wings held out from the body, the far foot in front, the near foot far behind"),
   "run-4": (dict(pitch=-9, at=(14, 6), up=7, near=S(-2, 20, "hang"), far=S(0, 2), wn=(146, .5, 150, .8, 40, 205), wf=(100, .5, 104, .7, 40, 160)), "running fast, leaning forward, tiny wings held out a little higher, it stands on the far foot, the near foot is lifted under the body"),
   **{k: (v[0], v[1]) for k, v in flaps(14, (-12, -6), 6).items()},
   "leap": (dict(pitch=28, at=(-14, -8), up=34, near=S(-34, 6, "toe"), far=S(-46, 10, "toe"), wn=UP, wf=UP2), "leaping up: body tilted up, both legs stretched down and back, the tiny wings raised high"),
   "land": (dict(pitch=20, at=(-16, -4), up=8, near=S(34, 10, "fwd"), far=S(26, 12, "fwd"), wn=SIDE, wf=SIDE2), "landing: body leaning back, both feet stretched forward with spread toes, the tiny wings wide open"),
   "peck": (dict(pitch=-30, at=(44, 104), tilt=-52, up=-4, tail=-6), "pecking: the whole body tipped forward, the head low, the beak touching the ground, the tail up, both feet standing"),
   "peep": (dict(pitch=8, at=(-6, -14), tilt=18, open_=28), "peeping: the head lifted, the tiny beak open a little, the breast forward"), **joy(12, (-10, -6), 30)},
 "goose": {**BL, **waddle({}, (9, 5), (-3, -2), 46), **flaps(32, (-46, -26), 16, tail=14), **fly(10, (36, 42), 58, tail=-8),
   "honk": (dict(at=(26, -12), tilt=10, open_=24), "calling: the neck stretched forward and up, the bill open a little, friendly, not angry"),
   **swim(20), "preen": (dict(at=(-10, 74), tilt=-74, eye="shut", pitch=8), "preening: the long neck is bowed, the bill tidies the feathers of the breast, the eye closed"), **joy(18, (-22, -14), 44)},
 "dove": {"sit": BL["sit"], "sing": (dict(pitch=10, at=(-10, -18), tilt=14, open_=18, fat=(1.03, 1.1)), "singing: the head lifted, the breast puffed up round, the tiny beak open a little"),
   **{f"fly-{i + 1}": (dict(pitch=8, at=(8, 2), up=u + 30, wn=n, wf=f, near=S(-50, 62, "back"), far=S(-56, 70, "back"), fan=13), F + "tail spread a little, " + t) for i, (u, n, f, t) in enumerate((
     (0, UP, UP2, U), (4, (146, .44, 140, .84, 46, 215), (112, .46, 104, .8, 46, 180), "both wings coming down, stretched up and back, feathers spread"), (10, MID, MID2, MM), (16, DOWN, DOWN2, W),
     (10, (214, .4, 262, .66, 40, 262), (160, .4, 222, .6, 40, 232), "both wings half folded, close to the body, the wrists lifting, the feathers hanging down"), (4, BACK, BACK2, R)))},
   "land": (dict(pitch=32, at=(-24, -22), up=14, near=S(30, 10, "fwd"), far=S(22, 14, "fwd"), wn=UP, wf=UP2, fan=18, tail=24), "landing: body upright and leaning back, both feet stretched forward, tail spread like a fan, " + U)},
}

for b, old in (("duck", "run fly"), ("chick", "run"), ("goose", "fly"), ("dove", "fly")):
    for k in [k for k in FR[b] if k.split("-")[0] in old.split()]: del FR[b][k]
FR["duck"].update({**waddle6((12, 8)), **hop(40, (14, 12)), **take3(12, (10, 2), 34), **fly6(8, (22, 12), 52), **down3(28, (-20, -20), 34, fan=17, tail=34)})
FR["chick"].update({**scurry6(), **hop(36, (10, 8)), **take3(8, (4, 0), 26), **fly6(14, (-4, -4), 34, x=-14, kind="hang"), **down3(22, (-14, -8), 26)})
FR["goose"].update({**hop(40, (12, 12)), **take3(12, (20, 14), 34), **fly6(8, (36, 42), 58), **down3(28, (-22, -16), 34, fan=17, tail=30)})
FR["dove"].update({**hop(44, (10, 8)), **take3(14, (4, 0), 46, 48), **fly6(8, (8, 2), 62, x=-50, fan=13), **down3(30, (-20, -18), 40, fan=18, tail=24)})
for k in ("hop-3", "down-1"): FR["dove"][k][0]["wf"] = (6, .36, 22, .58, -46, -66, 20)   # the canvas of the dove is narrower: the far wing is turned a little away
