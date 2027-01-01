"""Every pose of the four birds as numbers for birdpose.draw, and a few words for the painter. Times and poses: v2/design/mvp/research/motion.md.
python birdframes.py <out.png> <bird>    draws all mannequins of a bird on one sheet"""
# wings: arm angle, arm share, hand angle, hand share, fan of the long feathers, where the short feathers point
UP, UP2 = (112, .5, 104, .78, 52, 195), (74, .5, 66, .78, 52, 150)            # high: near wing behind, far wing before: a V
SIDE, SIDE2 = (184, .42, 166, .8, 46, 250), (-2, .42, 20, .8, -46, -70)        # spread to both sides, the tips bent up by the air
DOWN, DOWN2 = (-80, .42, -60, .66, -44, -150), (-50, .42, -36, .64, -44, -110)  # down and forward
MID, MID2 = (196, .36, 190, .8, 42, 246), (148, .42, 150, .7, 40, 205)         # flying, the beat half way down, seen from the side
BACK, BACK2 = (118, .46, 205, .62, 44, 232), (84, .46, 176, .6, 44, 200)       # the way up: wrist first, the hand folded, feathers hang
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
FR = {
 "duck": {**BL, **waddle({}, (8, 4), (0, -2), 46), **flaps(34, (-34, -34), 16, tail=18), **fly(12, (34, 26), 52, tail=-8),
   "land": (dict(pitch=30, at=(-22, -22), up=18, wn=SIDE, wf=SIDE2, near=S(34, 12, "fwd"), far=S(28, 16, "fwd"), fan=17, tail=34), "landing: body upright and leaning back, both wings wide open as brakes, both webbed feet stretched forward with toes up, tail spread like a fan"),
   **swim(18), "quack": (dict(at=(14, -18), tilt=12, open_=24, pitch=3), "quacking: the neck stretched a little forward and up, the bill open a little"),
   "preen": (dict(at=(-142, 22), turn=True, tilt=-34, eye="shut", pitch=5), "preening: the head is turned all the way back and rests on its back, the bill tucked into the wing feathers, the eye closed, the breast pushed forward"), **joy(18, (-18, -16), 44)},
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
 "goose": {**BL, **waddle({}, (9, 5), (-3, -2), 46), **flaps(32, (-46, -26), 16, tail=14), **fly(10, (52, 84), 58, tail=-8),
   "honk": (dict(at=(26, -12), tilt=10, open_=24), "calling: the neck stretched forward and up, the bill open a little, friendly, not angry"),
   **swim(20), "preen": (dict(at=(-166, 74), turn=True, tilt=-34, eye="shut", pitch=5), "preening: the long neck is bent all the way back, the head rests on its back, the bill tucked into the wing feathers, the eye closed"), **joy(18, (-22, -14), 44)},
 "dove": {"sit": BL["sit"], "sing": (dict(pitch=10, at=(-10, -18), tilt=14, open_=18, fat=(1.03, 1.1)), "singing: the head lifted, the breast puffed up round, the tiny beak open a little"),
   **{f"fly-{i + 1}": (dict(pitch=8, at=(8, 2), up=u, wn=n, wf=f, near=S(-50, 34, "back"), far=S(-56, 42, "back"), fan=13), F + "tail spread a little, " + t) for i, (u, n, f, t) in enumerate((
     (0, UP, UP2, U), (4, (146, .44, 140, .84, 46, 215), (112, .46, 104, .8, 46, 180), "both wings coming down, stretched up and back, feathers spread"), (10, MID, MID2, MM), (16, DOWN, DOWN2, W),
     (10, (214, .4, 262, .66, 40, 262), (160, .4, 222, .6, 40, 232), "both wings half folded, close to the body, the wrists lifting, the feathers hanging down"), (4, BACK, BACK2, R)))},
   "land": (dict(pitch=32, at=(-24, -22), up=14, near=S(30, 10, "fwd"), far=S(22, 14, "fwd"), wn=UP, wf=UP2, fan=18, tail=24), "landing: body upright and leaning back, both feet stretched forward, tail spread like a fan, " + U)},
}
PAINT = lambda b, k: FR[b][k][0].get("wn") is not None or k in ("quack", "honk", "preen", "peck", "peep", "sing")   # the others are ready as puppets
FIRST = {"chick": "run-1 run-2 run-3 run-4 flap-1 flap-2 flap-3 leap land", "duck": "flap-1 flap-2 flap-3 fly-1 fly-2 fly-3 fly-4 land", "goose": "flap-1 flap-2 flap-3 fly-1 fly-2 fly-3 fly-4 honk", "dove": "fly-1 fly-2 fly-3 fly-4 fly-5 fly-6 sing"}
if __name__ == "__main__":
    import sys
    from PIL import Image, ImageDraw
    from birdpose import draw
    f = FR[sys.argv[2]]; n = 6; c = 330; o = Image.new("RGB", (n * c, -(-len(f) // n) * c)); d = ImageDraw.Draw(o)
    for i, (k, v) in enumerate(f.items()): o.paste(draw(sys.argv[2], **v[0]).resize((c, c)), (i % n * c, i // n * c)); d.text((i % n * c + 6, i // n * c + 4), k, fill="black")
    o.save(sys.argv[1])
