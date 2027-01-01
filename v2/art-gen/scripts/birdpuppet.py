"""The mannequin of birdpose.py dressed in the painted bird: head, body and folded wing are cut from the model picture and only moved and turned, open wings and legs are still rough shapes.
puppet(W, bird, **pose) -> (picture on the wall, head layer, cut out): the head layer is laid back over the painted frame so that the face is the same in every frame."""
import functools
import cv2, numpy as np
from PIL import Image, ImageDraw
import birdpose as bp
from birdpose import B, D, V, N, GROUND, WALL, Pen, wing, leg, mix
from birdcut import cut
from birdlegs import leg as realleg
Q = 768; K = Q / N
HEAD = {"chick": [(290, 150), (640, 150), (640, 400), (545, 408), (490, 424), (439, 422), (380, 400), (316, 354), (290, 300)], "duck": [(400, 180), (700, 180), (700, 365), (545, 372), (534, 402), (490, 400), (428, 375), (405, 330)],
        "goose": [(420, 140), (690, 140), (690, 300), (610, 300), (560, 322), (490, 330), (435, 310)], "dove": [(420, 190), (660, 190), (660, 340), (600, 345), (575, 358), (500, 362), (432, 335)]}
BILL = {"chick": [(534, 346), (552, 314), (612, 338), (612, 368), (548, 366)], "duck": [(598, 284), (700, 310), (700, 358), (625, 358), (578, 338), (588, 318)], "goose": [(574, 276), (598, 228), (672, 268), (672, 294), (582, 294)], "dove": [(581, 308), (610, 284), (660, 330), (602, 332)]}
EYE = {"chick": (494, 311, 27), "duck": (548, 274, 18), "goose": (547, 223, 19), "dove": (555, 277, 19)}
OFF = {"chick": (0, 7), "duck": (0, 3), "goose": (0, 3), "dove": (0, 33)}   # the painted bird stands a little higher than its mannequin
def area(poly, blur=1.2): m = Image.new("L", (Q, Q)); ImageDraw.Draw(m).polygon(poly, fill=255); return cv2.GaussianBlur(np.asarray(m).astype(np.float32) / 255, (0, 0), blur)
def flat(n):   # a picture on the perfectly even wall: every point is either the wall or not
    f = np.asarray(Image.open(n).convert("RGB")).astype(np.float32); a = np.clip((np.abs(f - WALL).max(2) - 3) / 25, 0, 1)[..., None]; return np.dstack([np.clip(f - np.array(WALL, np.float32) * (1 - a), 0, 255 * a), a * 255])
def pm(p): p = p.astype(np.float32).copy(); p[..., :3] *= p[..., 3:] / 255; return p     # colours times cover
@functools.lru_cache(None)
def parts(W, b):
    get = lambda n: pm(cut(np.asarray(Image.open(f"{W}/raw/{b}-{n}.png").convert("RGB")))); full, bare = flat(f"{W}/raw/{b}-sit-41.png"), get("bare-1"); h = area(HEAD[b])[..., None]; bill = area(BILL[b])[..., None]
    rows = np.mgrid[:Q, :Q][0]; low = {"chick": 620, "duck": 612, "goose": 622, "dove": 600}[b]; legs = np.clip((low - rows) / 6, 0, 1)[..., None]   # below: legs, drawn anew
    low_ = np.clip(({"chick": 560, "duck": 545, "goose": 560, "dove": 545}[b] - rows) / 24, 0, 1)[..., None].astype(np.float32)   # below it the belly without legs
    med = cv2.medianBlur(bare.clip(0, 255).astype(np.uint8), 31).astype(np.float32); inner = cv2.GaussianBlur(cv2.erode((bare[..., 3] > 250).astype(np.uint8), np.ones((31, 31), np.uint8)).astype(np.float32), (0, 0), 4)[..., None]
    plain = bare * (1 - inner) + med * inner; head = full * h; x, y, r = EYE[b]; yy, xx = np.mgrid[:Q, :Q]; d = np.hypot(xx - x, yy - y); fill = cv2.inpaint(head[..., :3].clip(0, 255).astype(np.uint8), (d < r + 5).astype(np.uint8), 9, cv2.INPAINT_TELEA).astype(np.float32); fill = cv2.GaussianBlur(fill, (0, 0), 4) + np.random.RandomState(1).randn(Q, Q, 1).astype(np.float32) * 2; skin = np.dstack([fill, head[..., 3]]); e = np.clip((r + 5 - d) / 5, 0, 1)[..., None]
    keep = 1 - cv2.GaussianBlur(cv2.dilate((h[..., 0] > .5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1)[..., None]
    tx = {"chick": 200, "duck": 212, "goose": 205, "dove": 175}[b]; t = np.clip((tx - xx) / 14, 0, 1)[..., None].astype(np.float32); plain = plain * (1 - t) + (full * low_ + bare * (1 - low_)) * t   # the feathers of the tail stay
    tight = 1 - cv2.GaussianBlur(cv2.erode((h[..., 0] > .9).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(np.float32), (0, 0), 2)[..., None]; rim = np.clip(({"chick": 335, "duck": 352, "goose": 306, "dove": 328}[b] - rows) / 6, 0, 1)[..., None].astype(np.float32); tight = np.minimum(tight, 1 - rim * (1 - keep))   # of the head itself no edge stays on the body
    fol = full * low_ + bare * (1 - low_)
    return dict(folded0=fol * tight, plain0=plain * tight, folded=(full * low_ + bare * (1 - low_)) * keep, plain=plain * keep, head=head, blind=head * (1 - e) + skin * e, mute=head * (1 - bill), mute_blind=(head * (1 - e) + skin * e) * (1 - bill))
def over(im, p, M):
    q = cv2.warpAffine(p, np.float32(M), (Q, Q), flags=cv2.INTER_LANCZOS4).clip(0, 255); return im * (1 - q[..., 3:] / 255) + q, q
def turn(a, frm, to, flip=False, s=(1, 1)):
    """turn by a degrees (+ up) round the point frm, which then lies at to"""
    c, t = np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a)); R = np.array([[c, t], [-t, c]]) @ np.diag([-s[0] if flip else s[0], s[1]]); return np.c_[R, np.array(to) - R @ np.array(frm)]
def rigid(name, wn, at): return name == "goose" and wn is None and np.hypot(*at) <= 12   # the long neck turns with the body, without a seam
def puppet(W, name, pitch=0, up=0, x=-20, at=(0, 0), tilt=0, open_=0, eye="open", turn_=False, wn=None, wf=None, near=(0, 0, "flat"), far=(0, 0, "flat"), fat=(1, 1), fan=0, tail=0, **k):
    turn_ = k.get("turn", turn_); b = B[name]; P = parts(W, name); z = b["zoom"]; rx, ry = b["body"]; m0 = V(N / 2 - 20, GROUND - b["stand"][1]); m = V(N / 2 + x, GROUND - b["stand"][1] - up); hd0, hd = m0 + b["at"], m + b["at"] + np.array(at); L = lambda u, v: m + D(pitch) * u - D(pitch + 90) * v
    big = np.hypot(*at) > 12 or abs(pitch) > 9
    if rigid(name, wn, at): at = L(b["at"][0], b["at"][1]) - m - b["at"]; hd = m + b["at"] + at; tilt = pitch
    put = lambda p: ((np.array(p) - (N / 2, GROUND)) * z + (N / 2, GROUND)) * K; off = np.array(OFF[name])
    def layer(f):   # rough shapes as a layer
        s = Pen(z); f(s); a = np.asarray(s.im.resize((Q, Q), Image.LANCZOS)).astype(np.float32); al = np.clip((np.abs(a - WALL).max(2) - 4) / 14, 0, 1)[..., None]; return np.dstack([a * al, al * 255])
    im = np.zeros((Q, Q, 4), np.float32); I = np.eye(2, 3); sh = L(rx * .32, -ry * .35) if name != "chick" else L(-rx * .12, ry * .02); hp = L(*b["hip"]); hx = m[0] + b["hip"][0]; tip = {"toe": (38, 32), "hang": (40, 30)}
    spot = lambda q, dx: V(hx + dx + q[0], GROUND - 8 - max(q[1], tip.get(q[2], (0, 0))[0 if b["web"] else 1]))
    def back(s):
        if wf: wing(s, b, sh + V(16, -4) if name != "chick" else L(rx * .55, 0), True, *wf)
        if fan:
            for i in range(5): s.feather(L(-rx * .72, -ry * .1), 180 + pitch - 8 - tail * .5 + (i - 2) * fan, rx * (.9 if name != "dove" else 1.2), 32, b["tail"])
        c = {"chick": (250, 226, 128), "duck": (176, 104, 72), "goose": (226, 220, 212), "dove": (244, 238, 228)}[name]; w = {"chick": (108, 100), "duck": (74, 60), "goose": (96, 64), "dove": (84, 66)}[name]; j = L(rx * .42, -ry * .3)
        if turn_: q = L(rx * .5, -ry * .72); s.limb(j, q, w[0], w[1], c); s.limb(q, hd + D(0) * b["head"][0] * .5, w[1] * .9, w[1] * .9, c)
        else: s.limb(j, hd + D(-105) * b["head"][1] * .6, *(w if big else (w[0] * .8, w[1] * .8)), c, 2 if big else 0)
    body = P[("folded" if wn is None else "plain") + ("" if big else "0")]
    if name == "goose" and big: yy, xx = np.mgrid[:Q, :Q]; body = body * (1 - np.clip(np.maximum(np.minimum((xx - 430) / 12, (376 - yy) / 12), np.minimum((xx - 395) / 4, (356 - yy) / 4)), 0, 1))[..., None].astype(np.float32)   # the long neck is drawn anew
    im, _ = over(im, layer(back), I)
    for f, h, d, q in ((True, V(20, -14), 24, far), (False, V(0, -10), -6, near)): im, _ = over(im, realleg(name, put(hp + h), put(spot(q, d)), q[2], f, z * K), I)
    M = turn(pitch, put(m0) - off, put(m), s=fat); im, _ = over(im, body, M)
    j = L(rx * .58, -ry * .42)   # the neck again, now over the body and without a line
    if big: w, c = {"chick": (100, (251, 229, 136)), "duck": (62, (184, 110, 76)), "goose": (60, (222, 217, 210)), "dove": (62, (246, 240, 231))}[name]; im, _ = over(im, layer(lambda s: s.limb(j, hd + D(-105) * b["head"][1] * .6 if not turn_ else L(rx * .5, -ry * .7), w, w * .9, c, 0)), I)
    key = ("mute" if open_ else "") + ("_" if open_ and eye != "open" else "") + ("blind" if eye != "open" else ""); H = turn(-tilt if turn_ else tilt, put(hd0) - off, put(hd), turn_); im, hl = over(im, P[key or "head"], H)
    if eye != "open":
        ex, ey, r = EYE[name]; t = np.deg2rad(np.linspace(200, 340, 15) if eye == "shut" else np.linspace(160, 20, 15)); arc = np.c_[ex + np.cos(t) * r * .95, ey - np.sin(t) * r * .7 + (-r * .15 if eye == "shut" else r * .35)]; q = arc @ H[:, :2].T + H[:, 2]; o = np.zeros((Q * 2, Q * 2), np.uint8); cv2.polylines(o, [np.round(q * 2 * 16).astype(np.int32)], False, 255, 9, cv2.LINE_AA, 4); a = cv2.resize(o, (Q, Q), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; im = im * (1 - a) + np.dstack([a * c for c in bp.INK] + [a * 255])
    if open_:
        poly = np.array(BILL[name], float); root = poly[0] * .5 + poly[-1] * .5 if name != "duck" else V(590, 332); up_, lo = (Image.new("RGBA", (Q, Q)), None); pic = flat(f"{W}/raw/{name}-sit-41.png") * area(BILL[name])[..., None]
        G = lambda a, sy=1: np.vstack([H, (0, 0, 1)])[:2] @ np.vstack([turn(a, root, root, s=(1, sy)), (0, 0, 1)]); low = pic.copy(); low[..., :3] *= .82; im, _ = over(im, low, G(-open_ * .8, .55)); im, _ = over(im, pic, G(open_ * .25))
    if wn: im, _ = over(im, layer(lambda s: wing(s, b, sh, False, *wn)), I)
    q = im.copy(); q[..., :3] /= np.maximum(im[..., 3:] / 255, .004); q = q.round().clip(0, 255).astype(np.uint8)
    return Image.fromarray((im[..., :3] + np.array(WALL) * (1 - im[..., 3:] / 255)).round().clip(0, 255).astype(np.uint8)), hl, q
if __name__ == "__main__":
    import sys
    from birdframes import FR
    W, out, b = sys.argv[1:4]; n = 7; c = 384; f = FR[b]; o = Image.new("RGB", (n * c, -(-len(f) // n) * c)); d = ImageDraw.Draw(o)
    for i, (k, v) in enumerate(f.items()): o.paste(puppet(W, b, **v[0])[0].resize((c, c)), (i % n * c, i // n * c)); d.text((i % n * c + 6, i // n * c + 4), k, fill="black")
    o.save(out)
