"""Stairs between two houses of the flying library, exactly 5 or 10 steps.
The steps are computed, drawn as a rough sketch and painted over by the model, so their number and places are known.
python stairs.py guide <raw dir> > jobs.json      python stairs.py points > points.json"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
# size, steps, first riser (lower left corner), u = one step along, h = rise, v = width of the stairs (towards us, to the right and down)
VIEW = {"sky-5":       (2560, 1440, 5, (640, 1010), (232, -34), 118, (400, 112)),
        "sky-10":      (2560, 1440, 10, (560, 1030), (128, -14), 66, (330, 84)),
        "sky-5-port":  (1440, 2560, 5, (250, 1790), (150, -44), 196, (430, 120)),
        "sky-10-port": (1440, 2560, 10, (210, 1840), (74, -22), 114, (380, 100))}
PAINT = {True: (1920, 1088), False: (1088, 1920)}

def steps(k):
    """for every step: riser (4 corners) and tread (4 corners)"""
    W, H, n, p, u, h, v = VIEW[k]; p, u, v, up = (np.array(a, float) for a in (p, u, v, (0, -h))); r = []
    for i in range(n):
        a = p + i * (u + up); r.append(([a, a + v, a + v + up, a + up], [a + up, a + v + up, a + v + up + u, a + up + u]))
    return r

def points():
    o = {}
    for k in VIEW:
        W, H, n, p, u, h, v = VIEW[k]; pc = lambda q: [round(100 * q[0] / W, 2), round(100 * q[1] / H, 2)]
        o[k] = [dict(step=i + 1, foot=pc(np.mean(t, 0)), front=dict(c=pc(np.mean(r, 0)), w=round(100 * v[0] / W, 2), h=round(100 * h / H, 2), skew=round(float(np.degrees(np.arctan2(v[1], v[0]))), 1))) for i, (r, t) in enumerate(steps(k))]
    return o

def guide(k):
    W, H, n, p, u, h, v = VIEW[k]; land = W > H; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); t = np.clip(yy / H, 0, 1)[..., None]
    sky = np.array([176, 212, 232]) * (1 - t) + np.array([255, 226, 200]) * t; im = Image.fromarray(np.uint8(np.clip(sky, 0, 255))); d = ImageDraw.Draw(im)
    rnd = np.random.default_rng(7)
    def cloud(y0, y1, c, m):
        for _ in range(m): x, y, r = rnd.uniform(-.05, 1.05) * W, rnd.uniform(y0, y1) * H, rnd.uniform(.04, .1) * max(W, H); d.ellipse([x - r * 1.6, y - r * .6, x + r * 1.6, y + r * .7], fill=c)
    cloud(.5, .72, (252, 232, 218), 26); cloud(.74, .86, (255, 243, 232), 30); d.rectangle([0, .86 * H, W, H], fill=(255, 246, 238)); im = im.filter(ImageFilter.GaussianBlur(22)); d = ImageDraw.Draw(im)
    INK = (74, 50, 40); lw = 5
    def poly(q, c, w=lw): q = [tuple(map(float, a)) for a in q]; d.polygon(q, fill=c); d.line(q + q[:1], fill=INK, width=w, joint="curve")
    U, V, up = np.array(u, float), np.array(v, float), np.array((0., -h)); st = steps(k); a0 = st[0][0][0]; top = a0 + n * (U + up)
    s = 1.0 if land else .92
    # upper house: wall, door, window, roof; its floor is level with the last tread
    fx = U / np.linalg.norm(U)
    def house(o, wall_w, wall_h, door_x, win_x, flip=1):
        x, y = o; e = x + wall_w * flip
        poly([(x, y), (e, y), (e, y - wall_h), (x, y - wall_h)], (196, 150, 104))
        for f in (.33, .66): d.line([(x, y - wall_h * f), (e, y - wall_h * f)], fill=(150, 106, 70), width=6)
        poly([(x - 60 * flip, y - wall_h), (e + 40 * flip, y - wall_h), (e + 40 * flip, y - wall_h * 1.5), (x + 90 * flip, y - wall_h * 1.5)], (178, 84, 62))
        dw, dh = wall_h * .36, wall_h * .7; cx = x + door_x * flip; poly([(cx - dw / 2, y), (cx + dw / 2, y), (cx + dw / 2, y - dh * .8), (cx, y - dh), (cx - dw / 2, y - dh * .8)], (112, 70, 48))
        cx = x + win_x * flip; r = wall_h * .15; d.ellipse([cx - r, y - wall_h * .55 - r, cx + r, y - wall_h * .55 + r], fill=(255, 216, 140), outline=INK, width=lw)
        poly([(x - 20 * flip, y), (e, y), (e, y + 90), (x + 60 * flip, y + 90)], (150, 106, 72))
    wh = (430 if land else 480) * s
    # the platform on top and the house behind it
    L = np.array([W - top[0] + 60, 0.]); house((top[0] + 60, top[1] + 4), W - top[0], wh, 210, 210 + wh * .55)
    poly([top, top + V, (W + 20, (top + V)[1]), (W + 20, top[1])], (214, 172, 122)); poly([top + V, (W + 20, (top + V)[1]), (W + 20, (top + V)[1] + 60), top + V + (0, 60)], (140, 96, 64))
    # the platform below with its house
    house((a0[0] - 70, a0[1] + 4), a0[0] + 40, wh, 210, 210 + wh * .55, -1)
    poly([(-20, a0[1]), a0, a0 + V, (-20, (a0 + V)[1])], (214, 172, 122)); poly([(-20, (a0 + V)[1]), a0 + V, a0 + V + (0, 60), (-20, (a0 + V)[1] + 60)], (140, 96, 64))
    # side of the stairs, then the steps from the top down
    e = a0 + V; side = [e]
    for i in range(n): side += [e + i * (U + up) + up, e + (i + 1) * (U + up)]
    side += [e + n * (U + up) + (0, h * 1.5), e + U * .9 + (0, h * .55)]; poly(side, (158, 110, 74))
    for r, tr in reversed(st): poly(tr, (232, 196, 146)); poly(r, (198, 150, 102))
    return im

P = ("Turn the first picture, a rough colour sketch, into a finished background painting for a hand-drawn 2D anime feature film, painted with gouache like the second picture: fine dark-brown pencil lines, soft hand-painted shading, muted warm natural colours, golden morning light. "
     "Keep the layout of the sketch exactly: a sturdy old wooden staircase with exactly {n} big thick steps climbs from the lower left to the upper right, from the wooden landing of one house of a flying library to the wooden landing and door of the other house. "
     "Every step stays exactly where it is in the sketch, same size, same shape: a broad worn top in the light and a plain, even, calm front board without any marks, a little darker. No railing in front of the steps. "
     "The two houses have timber walls, red tiled roofs, round windows with warm light, shelves with books behind the glass, a few flower pots, a small sail and a weather vane. Below and behind lie wide soft morning clouds. The lowest part of the picture is only calm pale cloud. No people, no animals, no writing, no numbers.")
WORD = {5: "five", 10: "ten"}
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "points": print(json.dumps(points(), indent=1))
    if c == "guide":
        raw = sys.argv[2]; os.makedirs(f"{raw}/guides-stairs", exist_ok=True); jobs = []
        for k, (W, H, n, *_ ) in VIEW.items():
            w, h = PAINT[W > H]; f = f"{raw}/guides-stairs/{k}.png"; guide(k).resize((w, h), Image.LANCZOS).save(f)
            st = f"{raw}/guides-stairs/style.png"; Image.open(f"{raw}/worlds/sky-land.png").convert("RGB").resize((960, 544), Image.LANCZOS).save(st)
            jobs.append(dict(id=k, prompt=P.format(n=WORD[n]), w=w, h=h, seed=31, ref=[os.path.abspath(f), os.path.abspath(st)]))
        print(json.dumps(jobs, indent=1))
