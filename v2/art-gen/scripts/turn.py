"""The turn round of the duck, chick, bunny, goose and dove: first the head, then the body, then the feet.
python turn.py jobs <work dir> <bunny sit.webp>     -> turn.json for gen.py: every animal from its own resting picture, in three new views"""
import json, os, sys
import cv2, numpy as np
from PIL import Image
from birds import LOOK, WALL, LINE, CUT
LOOK = dict(LOOK, bunny="a young brown hare, soft light-brown fur, white breast and belly, white round tail, two long upright ears with dark tips and pink inside, big round shiny dark eye with a white glint, soft pink cheek, small pink nose")
WHO = {"duck": "duck", "chick": "chick", "bunny": "hare", "goose": "goose", "dove": "dove"}
BILL = {"duck": "the short yellow bill", "chick": "the tiny beak", "bunny": "the small pink nose", "goose": "the short orange bill", "dove": "the tiny beak"}
SAME = "Image 1 shows {}. Draw the same young animal again, in the same hand-painted style, with the same colours, the same size of the body and of the head, the same soft proportions, the same thin ink lines and the same watercolour: "
def view(b, v):
    w, k = WHO[b], BILL[b]; hop = b == "bunny"
    return {"a": f"the body stays exactly as it is, in side view facing right, at the same place, standing in the same pose. Only the head is turned towards the viewer: the face is seen from the front, both eyes are visible, {k} points to the viewer. The {w} has noticed something behind it. ",
            "b": f"now the {w} is seen exactly from the front, the body faces the viewer, the breast and the belly in the middle, symmetric, " + ("it is in a little hop, low in the air, both front paws lifted to the breast, the hind feet hanging just above the ground, both ears up. " if hop else "it is turning round on the spot: one foot stands on the ground, the other foot is lifted a little to step. ") + "The head is turned a little to the left side of the picture. Both eyes are visible. ",
            "c": f"now the {w} is seen in three-quarter view from the front, turned to the LEFT side of the picture: the breast points to the lower left, the tail is behind at the right, the head looks to the left, {k} points to the left. " + ("It is landing after a little hop: the front paws touch the ground, the hind legs bent. " if hop else "It is stepping round: one foot in front, the other foot just lifted. ")}[v]
def jobs(W, bunny):
    G = os.path.join(W, "turn-in"); os.makedirs(G, exist_ok=True); J = []
    for b in WHO:
        o = Image.new("RGB", (768, 768), WALL)
        if b == "bunny": p = Image.open(bunny).convert("RGBA"); o.paste(p, (53, 170), p)
        else: o = Image.open(f"{W}/raw/{b}-sit-41.png").convert("RGB")
        o.save(f"{G}/{b}.png")
        for v in "abc": J.append(dict(id=f"turn-{b}-{v}-1", w=768, h=768, seed=1, ref=[f"{G}/{b}.png"], prompt=LINE + SAME.format(LOOK[b]) + view(b, v) + "Gentle calm friendly face, kind and a little shy, mouth closed. No claws." + CUT.replace("whole bird", f"whole {WHO[b]}")))
    json.dump(J, open(f"{W}/turn.json", "w"), indent=1)
U = 768 / 500
SEED = {}                                   # the chosen painting, 1 where nothing is said
HEAD = {"goose": [(190, 60), (300, 60), (297, 146), (287, 160), (270, 168), (247, 171), (224, 168), (207, 159), (196, 146)], "dove": [(204, 80), (310, 80), (307, 176), (298, 187), (280, 194), (254, 195), (226, 192), (211, 186), (204, 178)], "duck": [(185, 78), (315, 78), (318, 180), (291, 207), (285, 224), (221, 224), (221, 207), (185, 180)], "chick": [(155, 78), (355, 78), (343, 198), (324, 226), (300, 238), (255, 246), (192, 234), (164, 205)], "bunny": [(160, 45), (330, 45), (330, 208), (296, 209), (281, 221), (243, 227), (206, 221), (190, 209), (160, 208)]}
NECK = {"goose": (499, 334, 1.06), "dove": (522, 398, 1.1), "duck": (482, 411, 1.0), "chick": (452, 436, 1.04), "bunny": (384, 303, .97)}   # where the lower edge of the head sits on the body in side view
SIZE = {"goose": (.93, .97), "dove": (.89, .92), "duck": (.90, .94), "chick": (.92, .915), "bunny": (.88, .82)}
LEGS = {"chickb": ([(445, 608), (470, 602), (488, 591), (510, 570), (531, 541), (539, 515), (614, 515), (614, 707), (445, 707)], (238, 599, 369, 699), 780),
 "doveb": ([(420, 592), (445, 587), (472, 577), (500, 560), (530, 560), (530, 695), (405, 695), (405, 594)], (270, 584, 392, 685), 796)}
def cutout(W, b, v):
    from birdcut import cut
    f = np.asarray(Image.open(f"{W}/raw/turn-{b}-{v}-{SEED.get(f'{b}-{v}', 1)}.png").convert("RGB")); p = cut(f); ys = np.where(p[..., 3] > 60)[0]; low = ys.max() - (110 if b != "bunny" else -999)
    dark = cv2.morphologyEx((f.max(2) < 105).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); dark[:max(0, low)] = 0; dark = cv2.dilate(dark, np.ones((5, 5), np.uint8)) * (p[..., 3] > 0)   # claws become soft toes
    if b != "bunny" and dark.any(): q = cv2.inpaint(f, ((dark > 0) | (p[..., 3] < 200)).astype(np.uint8), 5, cv2.INPAINT_TELEA); p[..., :3] = np.where(dark[..., None] > 0, (q * .9).astype(np.uint8), p[..., :3])
    if b + v in LEGS:   # the painter gave it three legs: the two at the right go, the left one stands there mirrored, a little lifted
        poly, (x0, y0, x1, y1), ax = LEGS[b + v]; m = np.zeros((768, 768), np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255); q = pm(p) * (1 - cv2.GaussianBlur(m, (0, 0), 1)[..., None] / 255.)
        leg = q[y0:y1, x0:x1][:, ::-1].copy(); z = np.zeros_like(q); z[y0 - 12:y1 - 12, ax - x1:ax - x0] = leg; p = un(over(z, q).astype(np.float32))   # behind the belly
    if b + v == "doveb":   # the painted eyes had sharp corners and looked stern: round shiny ones, as in the side view
        c = [(345, 212), (441, 214)]; m = np.zeros((768, 768), np.uint8); [cv2.ellipse(m, q, (21, 24), 0, 0, 360, 255, -1) for q in c]; g = cv2.inpaint(p[..., :3].copy(), m, 5, cv2.INPAINT_TELEA); big = cv2.resize(g, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
        for x, y in c:
            e = lambda dx, dy, rx, ry, col: cv2.ellipse(big, (int((x + dx) * 4), int((y + dy) * 4)), (int(rx * 4), int(ry * 4)), 0, 0, 360, col, -1, cv2.LINE_AA)
            e(0, 0, 15.5, 16.5, (222, 208, 196)); e(0, 0, 13.5, 14.5, (38, 26, 24)); e(0, 4, 9.5, 8.5, (74, 50, 42)); e(0, 1, 8, 9, (26, 18, 18)); e(-4, -6, 4, 4.4, (255, 255, 255)); e(4, 6, 1.8, 1.8, (225, 214, 208))
        p[..., :3] = cv2.resize(big, (768, 768), interpolation=cv2.INTER_AREA)
    if b == "dove":   # its feet and bill are pale rose in the other frames
        g = p[..., :3].astype(np.float32); red = np.clip((g[..., 0] - g[..., 1] - 45) / 30, 0, 1)[..., None] * (np.mgrid[:768, :768][0] > 540)[..., None]; p[..., :3] = (g * (1 - red) + (g * .62 + np.array((226, 164, 160)) * .38) * red).clip(0, 255)
        g = p[..., :3].astype(np.float32); y, x = np.mgrid[:768, :768]; box = (y > 220) & (y < 290) & (x > 360) & (x < 425) if v == "b" else (x < 275) & (y < 330); m = ((g.max(2) - g.min(2) < 34) & (g.mean(2) < 205) & (g.mean(2) > 70) & box & (p[..., 3] > 200)).astype(np.float32)
        n, l, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); m = cv2.GaussianBlur((l == 1 + st[1:, 4].argmax()).astype(np.float32), (0, 0), .8)[..., None] * .5; p[..., :3] = (g * (1 - m) + (g.mean(2, keepdims=True) * .55 + np.array((118, 92, 100))) * m).clip(0, 255)
    return p
def pm(p): p = p.astype(np.float32).copy(); p[..., :3] *= p[..., 3:] / 255; return p
def un(p): q = p.copy(); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return q.round().clip(0, 255).astype(np.uint8)
def over(a, b): return a * (1 - b[..., 3:] / 255) + b
def put(p, k, frm, to, size): return cv2.warpAffine(cv2.GaussianBlur(p, (0, 0), .35), np.float32([[k, 0, to[0] - k * frm[0]], [0, k, to[1] - k * frm[1]]]), size, flags=cv2.INTER_CUBIC).clip(0, 255)
def frames(W, out, *names):
    from birdpuppet import puppet, area
    from birdfinal import save, clean, H
    from birdbox import BOX
    from birdpose import GROUND, N, B as BB
    for b in names:
        V = {v: pm(cutout(W, b, v)) for v in "bc"}; kb, kc = SIZE[b]; m = area([(x * U, y * U) for x, y in HEAD[b]])[..., None]; hd = V["b"] * m; low = max(y for _, y in HEAD[b]) * U; mid = np.average(np.where(hd[..., 3] > 128)[1]); hare = b == "bunny"; size = (662, 560) if hare else (768, 768)
        if hare:
            side = pm(np.asarray(Image.open(f"{W}/raw/bunny-crouch.webp").convert("RGBA"))); sit = pm(np.asarray(Image.open(f"{W}/raw/bunny-sit.webp").convert("RGBA"))); g = Image.new("L", size); from PIL import ImageDraw; ImageDraw.Draw(g).polygon([(0, 0), (661, 0), (661, 330), (462, 322), (432, 300), (404, 288), (374, 268), (352, 240), (300, 236), (0, 200)], fill=255); body = sit * (1 - cv2.GaussianBlur(np.asarray(g).astype(np.float32) / 255, (0, 0), 1)[..., None]); last = side; ground, foot = 501, 338
        else:
            body = pm(puppet(W, b, bare=True, at=(-4, 4))[2]); last = pm(puppet(W, b, pitch=-4, up=-12, at=(6, 8), fat=(1.03, .97), near=(6, 0, "flat"), far=(-4, 0, "flat"), wag=10, short=.94 if b == 'dove' else 1)[2]); z = pm(puppet(W, b)[2]); ground = np.where(z[..., 3] > 60)[0].max(); P = json.load(open(f"{out}/birds.json"))[b]; x0, y0, x1, y1 = BOX[b]; foot = P["foot"][0] * (y1 - y0) / H + x0
        bot = lambda p: np.where(p[..., 3] > 60)[0].max(); cx = lambda p: np.average(np.where(p[..., 3] > 128)[1]); nx, ny, nk = NECK[b]; top = np.mgrid[:size[1], :size[0]]; body = body * (1 - np.clip((np.interp(top[1], (nx - 125, nx - 50, nx + 40, nx + 75), (ny - 75, ny - 28, ny - 24, ny + 14)) - top[0]) / 3, 0, 1))[..., None] if b == 'duck' else body * ((top[0] > ny + {'goose': -14, 'dove': -19}[b]) | (top[1] < nx))[..., None] if b in ('goose', 'dove') else body; one = over(body.astype(np.float32), put(hd, nk, (mid, low), (nx, ny), size)); v = V["b"]
        if hare: yy, xx = np.mgrid[:768, :768].astype(np.float32); a, e, k = 300 * U, 400 * U, .6; d = (e - a) * (1 - k); v = cv2.remap(v, xx, np.where(yy < a, yy, np.where(yy < e - d, a + (yy - a) / k, yy + d)).astype(np.float32), cv2.INTER_CUBIC).clip(0, 255)
        two = put(v, kb, (cx(v), bot(v)), (foot, ground - (18 if hare else 0)), size); three = put(V["c"], kc, (cx(V["c"]), bot(V["c"])), (foot, ground), size); four = cv2.warpAffine(last, np.float32([[-1, 0, 2 * foot], [0, 1, 0]]), size); os.makedirs(f"{out}/{b}", exist_ok=True)
        for i, q in enumerate((one, two, three, four)):
            path = f"{out}/{b}/turn-{i + 1}.webp"
            if hare:
                q = clean(un(q)); q[q[..., 3] < 3] = 0; im = Image.fromarray(q)
                for ql in range(92, 50, -4):
                    im.save(path, quality=ql, method=6, alpha_quality=95, exact=True)
                    if os.path.getsize(path) < 60000: break
            else: save(un(q), path, BOX[b])
def show(out, sheet, *names):
    """there and back, every bird in its own column; the frames are mirrored round the foot for the way back"""
    P = json.load(open(f"{out}/birds.json")); R, D = [], []
    for k in range(12):
        o = Image.new("RGB", (330 * len(names), 300), (226, 234, 224))
        for i, b in enumerate(names):
            X = P[b]["foot"][0]; q = k % 6; p = Image.open(f"{out}/{b}/turn-{q}.webp" if 0 < q < 5 else f"{out}/{b}/sit.webp" if b != "bunny" else os.path.dirname(os.path.abspath(__file__)) + "/../jobs/birds/bunny-sit.webp").convert("RGBA")
            dx = 0
            if (k >= 6) != (q == 5): p = p.transpose(0); dx = 2 * X - p.width
            p = p.resize((p.width // 2, p.height // 2)); o.paste(p, (i * 330 + 165 - X // 2 + dx // 2, 10), p)
        R.append(o); D.append(500 if q in (0, 5) else 130)
    R[0].save(sheet, save_all=True, append_images=R[1:], duration=D, loop=0, quality=80)
if __name__ == "__main__": {"show": show, "jobs": jobs, "frames": frames}[sys.argv[1]](*sys.argv[2:])
