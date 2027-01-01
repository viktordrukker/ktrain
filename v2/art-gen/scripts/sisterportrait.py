"""All faces of the big sister for the corner of the screen. One painted head (mama/1-calm) in every frame; only mouth, lids, brows or hands change.
python sisterportrait.py <work dir> <1-calm.webp> <forest dir> <sheet.webp>    bodies: raw/s-album.png (chosen), raw/s-cheer.png, raw/s-wave.png, raw/s-hint.png"""
import json, os, sys
import numpy as np, cv2
from PIL import Image
from sistermouth import clean, mouth, M
W, SRC, F, OUT = sys.argv[1:5]; H, WD = 1024, 832
A = np.array(Image.open(SRC).convert("RGBA")); face = clean(A[..., :3]); g = lambda i: cv2.cvtColor(i.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
# the head: hair, face, neck down to the collar
m = np.zeros((H, WD), np.uint8); cv2.fillPoly(m, [np.int32([(225, 30), (660, 30), (660, 470), (600, 520), (545, 470), (470, 505), (415, 500), (392, 452), (330, 440), (300, 500), (225, 420)])], 255); HEAD = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3)[..., None]
def body(n):
    """painted bust -> on the place of the calm one, grey wall cut off, our own head laid on"""
    p = np.array(Image.open(f"{W}/raw/{n}.png").convert("RGB").resize((WD, H), 3)); s = (slice(60, 440), slice(240, 620)); base = A[..., :3] * (A[..., 3:] / 255.) + 222 * (1 - A[..., 3:] / 255.); (dx, dy), r = cv2.phaseCorrelate(g(base)[s], g(p)[s], cv2.createHanningWindow((380, 380), cv2.CV_32F)); print(n, "shift", round(dx, 1), round(dy, 1), round(r, 2)); p = cv2.warpAffine(p, np.float32([[1, 0, -dx], [0, 1, -dy]]), (WD, H), borderMode=cv2.BORDER_REPLICATE)
    wall = np.median(p[20:200, 10:150].reshape(-1, 3), 0); d = np.abs(p.astype(int) - wall).max(2); flat = (d < 20).astype(np.uint8); f = np.zeros((H + 2, WD + 2), np.uint8); q = flat.copy()
    for x, y in [(3, 3), (WD - 4, 3), (3, 500), (WD - 4, 400), (WD - 4, 1000), (3, 1000), (270, 470)]:
        if q[y, x]: cv2.floodFill(q, f, (x, y), 2)
    n_, l, st, _ = cv2.connectedComponentsWithStats((q != 2).astype(np.uint8)); a = (l == 1 + st[1:, 4].argmax()).astype(np.uint8) * 255; a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), .8).astype(np.float32); hd = HEAD.copy(); hd[415:, :292] *= 0 if n == 's-wave' else 1; k = hd[..., 0]; al = a * (1 - k) + A[..., 3] * k
    o = p * (1 - hd) + face * hd; return o.clip(0, 255).astype(np.uint8), al.clip(0, 255).astype(np.uint8)
def brows(f, up):
    """inner ends of the brows a little higher: tender waiting"""
    yy, xx = np.mgrid[0:H, 0:WD].astype(np.float32); v = np.zeros_like(xx)
    for x, y, s in ((322, 232, 20), (382, 226, 22)): v += up * np.exp(-((xx - x) / s) ** 2 - ((yy - y) / 13) ** 2)
    return cv2.remap(f, xx, yy + v, cv2.INTER_CUBIC)
def lids(f):
    import importlib.util as u; sp = u.spec_from_file_location("mj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "mamajoin.py")); j = u.module_from_spec(sp); sp.loader.exec_module(j); return j.lids(f, j.EYES, tuple(np.median(f[262:300, 345:358].reshape(-1, 3), 0) + (0, 2, 2)), (283, 262, .26))
def pencil(p, al, k):
    """the pencil and the fingers above the edge of the album go along the page; all below the edge stays"""
    if not k: return p, al
    x0, y0, x1, y1 = PEN; yy, xx = np.mgrid[0:H, 0:WD].astype(np.float32); e = EDGE[1] + (xx - EDGE[0]) * (EDGE[3] - EDGE[1]) / (EDGE[2] - EDGE[0]); w = np.clip((xx - x0) / 12, 0, 1) * np.clip((x1 - xx) / 8, 0, 1) * np.clip((yy - y0) / 14, 0, 1) * np.clip((e - yy) / 10, 0, 1); dx, dy = [(0, 0), (-5, 3), (4, -3)][k]
    r = lambda i: cv2.remap(i, xx - dx * w, yy - dy * w, cv2.INTER_CUBIC); return r(p), r(al)
HAND = [(5, 330), (185, 325), (215, 430), (292, 428), (292, 480), (252, 540), (238, 592), (226, 612), (150, 616), (100, 560), (5, 520)]
def wave(p, al, deg):
    """the open hand, cut out as a layer of its own, leans over the wrist; all the rest stays"""
    m = np.zeros((H, WD), np.uint8); cv2.fillPoly(m, [np.int32(HAND)], 255); q = p.astype(np.float32); skin = (q[..., 0] > q[..., 1] + 4) | (np.abs(q - 95).max(2) < 95); m = ((m > 0) & (al > 20) & ~((q[..., 1] > q[..., 0] + 3) & (q.mean(2) > 60))).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + st[1:, 4].argmax()).astype(np.uint8); m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), .7)
    yy, xx = np.mgrid[0:H, 0:WD].astype(np.float32); cx, cy = 192, 604; w = np.clip((cy - yy) / 46, 0, 1); t = np.deg2rad(deg) * w * w * (3 - 2 * w); dx, dy = xx - cx, yy - cy; mx, my = (cx + dx * np.cos(t) + dy * np.sin(t)).astype(np.float32), (cy - dx * np.sin(t) + dy * np.cos(t)).astype(np.float32); r = lambda i: cv2.remap(i, mx, my, cv2.INTER_LINEAR); a = al / 255.; ha = r((a * m).astype(np.float32)); hc = r((q * (a * m)[..., None]).astype(np.float32)); ba = a * (1 - cv2.dilate(m, np.ones((11, 11), np.uint8)) * ((yy < 536) & (xx < 292) | (xx < 222) & (yy < 585))); al2 = ha + ba * (1 - ha); o = (hc + q * (ba * (1 - ha))[..., None]) / np.maximum(al2, 1e-3)[..., None]; return o.clip(0, 255).astype(np.uint8), (al2 * 255).clip(0, 255).astype(np.uint8)
PEN, EDGE = (296, 440, 404, 600), (108, 606, 408, 540)
if __name__ == "__main__":
    B = {n: body(f"s-{n}") for n in ("album", "cheer", "wave", "hint") if os.path.exists(f"{W}/raw/s-{n}.png")}; R = {}; b, al = B["album"]; mo = lambda f, n: mouth(f, *M[n])
    R["calm"] = (mo(b, "calm"), al); R["blink"] = (lids(R["calm"][0]), al); R["smile"] = (mo(b, "smile"), al); R["worry"] = (brows(mo(b, "calm"), 5), al)
    for i in (1, 2, 3): R[f"talk-{i}"] = (mo(b, f"talk-{i}"), al); R[f"draw-{i}"] = pencil(R["calm"][0], al, i - 1)
    if "cheer" in B: R["cheer"] = (mo(B["cheer"][0], "smile"), B["cheer"][1])
    if "hint" in B: R["hint"] = (mo(B["hint"][0], "calm"), B["hint"][1])
    if "wave" in B: R["wave-1"] = (mo(B["wave"][0], "smile"), B["wave"][1]); R["wave-2"] = wave(*R["wave-1"], 11)
    os.makedirs(f"{F}/sister", exist_ok=True); J = f"{F}/beasts.json"; P = json.load(open(J)); S = Image.new("RGB", (5 * 400, -(-len(R) // 5) * 492), (243, 240, 228))
    for i, (n, (f, a)) in enumerate(R.items()):
        im = Image.fromarray(np.dstack([f, a])); im.save(f"{F}/sister/face-{n}.webp", quality=88, method=6, alpha_quality=95); q = im.resize((400, 492), 3); S.paste(q, (i % 5 * 400, i // 5 * 492), q)
    S.save(OUT, quality=84); P["sister"]["faces"] = dict(size=[WD, H], head=[430, 250], eyes=[[302, 276], [404, 268]], mouth=[356, 366], frames=list(R), note="one head in the same place in every face; draw-1..3: the pencil goes along the page; talk 1 half open, 2 open, 3 round"); json.dump(P, open(J, "w"), indent=1); print(len(R), "faces")
