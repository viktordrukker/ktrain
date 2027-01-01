"""A bird in any pose from two pictures of it (resting, and the same without the wing). Body and head are moved and turned, the neck between them bends with the paint on it, legs (birdlegs.py) and open wings (birdwings.py) are drawn joint by joint and feather by feather.
puppet(W, bird, **pose) -> (picture on the wall, head layer, cut out)"""
import functools
import cv2, numpy as np
from PIL import Image, ImageDraw
import birdpose as bp
from birdpose import B, D, V, N, GROUND, WALL, Pen
from birdcut import cut
from birdlegs import leg as realleg, tube
from birdwings import Wash, feather, wing as realwing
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
    g = bare[..., :3].mean(2); dark = ((med[..., :3].mean(2) - g > 9) & (inner[..., 0] > .3)).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(dark, np.ones((3, 3), np.uint8))); ok = st[:, 4] > 150; ok[0] = False   # only the long line where the folded wing was; single hairs stay
    inner = inner * cv2.GaussianBlur(cv2.dilate(ok[l].astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 3)[..., None]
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
NECK = {"chick": (128, (251, 230, 140)), "duck": (84, (184, 108, 74)), "goose": (66, (224, 219, 212)), "dove": (80, (247, 242, 233))}
REACH = {"chick": 95, "duck": 85, "goose": 120, "dove": 95}   # how far below the head the bird still bends with it
@functools.lru_cache(None)
def weight(b):
    """1 on the head, 0 on the body, smooth on the neck between them"""
    d = cv2.distanceTransform((area(HEAD[b], .1) < .5).astype(np.uint8), cv2.DIST_L2, 5); t = np.clip(1 - (d - 6) / REACH[b], 0, 1); return cv2.GaussianBlur(t * t * (3 - 2 * t), (0, 0), 5)
def bend(pic, b, M, H):
    """the whole painted bird, its neck bent: every point moves partly with the body (M), partly with the head (H). Small triangles, the head last; a clear triangle never wipes out a painted one"""
    w, G, al = weight(b), 8, pic[..., 3]; n = Q // G; g = np.stack(np.meshgrid(np.arange(n + 1), np.arange(n + 1)), -1).astype(float) * G; v = w[np.minimum(g[..., 1], Q - 1).astype(int), np.minimum(g[..., 0], Q - 1).astype(int)][..., None]
    d = (g @ M[:, :2].T + M[:, 2]) * (1 - v) + (g @ H[:, :2].T + H[:, 2]) * v; seen = cv2.dilate(al, np.ones((5, 5), np.uint8)); m = np.full((Q, Q, 2), -9, np.float32); got = np.zeros((Q, Q), np.float32); cells = [(v[y, x, 0], y, x) for y in range(n) for x in range(n) if seen[y * G:y * G + G, x * G:x * G + G].max() > 2]
    for _, y, x in sorted(cells):
        for c in (((y, x), (y, x + 1), (y + 1, x)), ((y + 1, x + 1), (y + 1, x), (y, x + 1))):
            a, e, f = (d[q] for q in c); x0, y0 = np.maximum(np.ceil(np.minimum(np.minimum(a, e), f) - .01), 0).astype(int); x1, y1 = np.minimum(np.floor(np.maximum(np.maximum(a, e), f) + .01), Q - 1).astype(int) + 1; det = (e[0] - a[0]) * (f[1] - a[1]) - (e[1] - a[1]) * (f[0] - a[0])
            if x1 <= x0 or y1 <= y0 or abs(det) < 1e-3: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; s = ((xx - a[0]) * (f[1] - a[1]) - (yy - a[1]) * (f[0] - a[0])) / det; t = ((e[0] - a[0]) * (yy - a[1]) - (e[1] - a[1]) * (xx - a[0])) / det; A, E_, F = (g[q] for q in c); sr = A + s[..., None] * (E_ - A) + t[..., None] * (F - A); o = al[sr[..., 1].round().astype(int).clip(0, Q - 1), sr[..., 0].round().astype(int).clip(0, Q - 1)]
            k = (s > -.002) & (t > -.002) & (s + t < 1.002) & (o + 40 >= got[y0:y1, x0:x1]); m[y0:y1, x0:x1][k] = sr[k]; got[y0:y1, x0:x1][k] = o[k]
    return cv2.remap(pic, m[..., 0], m[..., 1], cv2.INTER_LANCZOS4).clip(0, 255)
ROOT = {"chick": (225, 455, 60), "duck": (190, 470, 110), "goose": (190, 510, 110), "dove": (190, 520, 90)}   # where the tail begins, and how softly
def wagged(pic, b, a, l=1.):
    """the tail turned by a degrees (+ up), l: its length (shorter when it points to the viewer)"""
    if not a and l == 1: return pic
    x, y, r = ROOT[b]; yy, xx = np.mgrid[:Q, :Q].astype(np.float32); w = np.clip((x + r * .4 - xx) / r, 0, 1); w = w * w * (3 - 2 * w); t = np.deg2rad(a) * w; dx, dy = xx - x, yy - y; k = 1 / (1 + (l - 1) * w); return cv2.remap(pic, (x + (dx * np.cos(t) - dy * np.sin(t)) * np.where(dx < 0, k, 1)).astype(np.float32), (y + dx * np.sin(t) + dy * np.cos(t)).astype(np.float32), cv2.INTER_LANCZOS4).clip(0, 255)
def rigid(name, wn, at): return name == "goose" and wn is None and np.hypot(*at) <= 12   # the long neck turns with the body, without a seam
def puppet(W, name, pitch=0, up=0, x=-20, at=(0, 0), tilt=0, open_=0, eye="open", turn_=False, wn=None, wf=None, near=(0, 0, "flat"), far=(0, 0, "flat"), fat=(1, 1), fan=0, tail=0, wag=0, short=1, bare=False, **k):
    turn_ = k.get("turn", turn_); b = B[name]; P = parts(W, name); z = b["zoom"]; rx, ry = b["body"]; m0 = V(N / 2 - 20, GROUND - b["stand"][1]); m = V(N / 2 + x, GROUND - b["stand"][1] - up); hd0, hd = m0 + b["at"], m + b["at"] + np.array(at); L = lambda u, v: m + D(pitch) * u - D(pitch + 90) * v
    if rigid(name, wn, at): at = L(b["at"][0], b["at"][1]) - m - b["at"]; hd = m + b["at"] + at; tilt = pitch
    put = lambda p: ((np.array(p) - (N / 2, GROUND)) * z + (N / 2, GROUND)) * K; off = np.array(OFF[name])
    def layer(f):   # rough shapes as a layer
        s = Pen(z); f(s); a = np.asarray(s.im.resize((Q, Q), Image.LANCZOS)).astype(np.float32); al = np.clip((np.abs(a - WALL).max(2) - 4) / 14, 0, 1)[..., None]; return np.dstack([a * al, al * 255])
    im = np.zeros((Q, Q, 4), np.float32); I = np.eye(2, 3); sh = L(rx * .32, -ry * .35) if name != "chick" else L(-rx * .12, ry * .02); hp = L(*b["hip"]); hx = m[0] + b["hip"][0]; tip = {"toe": (38, 32), "hang": (40, 30)}
    spot = lambda q, dx: V(hx + dx + q[0], GROUND - 8 - max(q[1], tip.get(q[2], (0, 0))[0 if b["web"] else 1]))
    pen = lambda p, far, w: realwing(name, put(p), far, *w[:6], L=b["wing"] * z * K, curl=w[6] if len(w) > 6 else 0)
    if wf: im, _ = over(im, pen(sh + V(16, -4) if name != "chick" else L(rx * .55, 0), True, wf), I)
    if fan:
        t = Wash(3)
        for i in (0, 4, 1, 3, 2): feather(t, put(L(-rx * .62, -ry * .08)), 180 + pitch - 8 - tail * .5 + (i - 2) * fan, rx * (1.05 if name != "dove" else 1.35) * z * K, 34 * z * K, np.array(b["tail"], np.float32), shade=.1)
        im, _ = over(im, t.done(), I)
    for f, h, d, q in ((True, V(20, -14), 24, far), (False, V(0, -10), -6, near)): im, _ = over(im, realleg(name, put(hp + h), put(spot(q, d)), q[2], f, z * K), I)
    M = turn(pitch, put(m0) - off, put(m), s=fat)
    key = ("mute" if open_ else "") + ("_" if open_ and eye != "open" else "") + ("blind" if eye != "open" else ""); H = turn(-tilt if turn_ else tilt, put(hd0) - off, put(hd), turn_)
    body = "folded" if wn is None else "plain"; I3 = np.eye(2, 3)
    q = bend(wagged(P[body + "0"], name, wag, short) if bare else over(wagged(P[body + "0"], name, wag, short), P[key or "head"], I3)[0], name, M, H); im = im * (1 - q[..., 3:] / 255) + q; im, hl = over(im, P[key or "head"] * (0 if bare else 1), H)
    if eye != "open":
        ex, ey, r = EYE[name]; t = np.deg2rad(np.linspace(200, 340, 15) if eye == "shut" else np.linspace(160, 20, 15)); arc = np.c_[ex + np.cos(t) * r * .95, ey - np.sin(t) * r * .7 + (-r * .15 if eye == "shut" else r * .35)]; q = arc @ H[:, :2].T + H[:, 2]; o = np.zeros((Q * 2, Q * 2), np.uint8); cv2.polylines(o, [np.round(q * 2 * 16).astype(np.int32)], False, 255, 9, cv2.LINE_AA, 4); a = cv2.resize(o, (Q, Q), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; im = im * (1 - a) + np.dstack([a * c for c in bp.INK] + [a * 255])
    if open_:
        poly = np.array(BILL[name], float); root = poly[0] * .5 + poly[-1] * .5 if name != "duck" else V(590, 332); up_, lo = (Image.new("RGBA", (Q, Q)), None); pic = flat(f"{W}/raw/{name}-sit-41.png") * area(BILL[name])[..., None]
        G = lambda a, sy=1: np.vstack([H, (0, 0, 1)])[:2] @ np.vstack([turn(a, root, root, s=(1, sy)), (0, 0, 1)]); low = pic.copy(); low[..., :3] *= .82; im, _ = over(im, low, G(-open_ * .8, .55)); im, _ = over(im, pic, G(open_ * .25))
    if wn: im, _ = over(im, pen(sh, False, wn), I)
    q = im.copy(); q[..., :3] /= np.maximum(im[..., 3:] / 255, .004); q = q.round().clip(0, 255).astype(np.uint8)
    return Image.fromarray((im[..., :3] + np.array(WALL) * (1 - im[..., 3:] / 255)).round().clip(0, 255).astype(np.uint8)), hl, q
if __name__ == "__main__":
    import sys
    from birdframes import FR
    W, out, b = sys.argv[1:4]; n = 7; c = 384; f = FR[b]; o = Image.new("RGB", (n * c, -(-len(f) // n) * c)); d = ImageDraw.Draw(o)
    for i, (k, v) in enumerate(f.items()): o.paste(puppet(W, b, **v[0])[0].resize((c, c)), (i % n * c, i // n * c)); d.text((i % n * c + 6, i // n * c + 4), k, fill="black")
    o.save(out)
