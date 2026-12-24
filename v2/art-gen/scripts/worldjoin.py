"""A finished world painting taken apart: sky, far clouds, each house, front clouds, and every sail, propeller and bird alone.
The colours are those of the painting itself; the model's <raw>/ws/empty-* and houses-* are used only for what was hidden.
python worldjoin.py <raw> <art-gen> <out> sky-land"""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
from worldparts import PARTS
raw, art, out, name = sys.argv[1:5]; shape = name.split("-")[-1]; world = name.rsplit("-", 1)[0]; D = f"{out}/{name}"; os.makedirs(D, exist_ok=True); T = PARTS[name]
O = np.array(Image.open(f"{art}/worlds/{name}.webp").convert("RGB")).astype(np.float32); H, W = O.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
tag = "" if world == "sky" else world + "-"
load = lambda n: np.array(Image.open(f"{raw}/ws/{tag}{n}-{shape}.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32)
gray = lambda a: cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
soft = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
fat = lambda m, k: cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
def fill(polys, S=4):
    im = Image.new("L", (W * S, H * S)); d = ImageDraw.Draw(im); [d.polygon([(x * S, y * S) for x, y in p], fill=255) for p in polys]; return np.array(im.resize((W, H), Image.BOX)).astype(np.float32) / 255
def spread(v, m, s): return soft(v * m, s) / np.maximum(soft(m, s), 1e-3) if v.ndim == 2 else np.dstack([spread(v[..., c], m, s) for c in range(3)])
def wide(v, m, s, k=8):
    h, w = H // k, W // k; q = cv2.resize(v * m[..., None], (w, h), interpolation=cv2.INTER_AREA); n = cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); f = lambda a, r: cv2.GaussianBlur(a, (0, 0), r); r = f(q, s / k) / np.maximum(f(n, s / k), 1e-4)[..., None]; r2 = (f(q, s * 6 / k) + 1e-7 * f(q, 90) / np.maximum(f(n, 90), 1e-9)[..., None] + 1e-9 * q.sum((0, 1)) / n.sum()) / (f(n, s * 6 / k) + 1e-7 + 1e-9)[..., None]; g = np.clip(f(n, s / k) * 6, 0, 1)[..., None]; return cv2.resize(r * g + r2 * (1 - g), (W, H), interpolation=cv2.INTER_CUBIC)
def save(n, rgb, a): Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).round().astype(np.uint8)).save(f"{D}/{n}.webp", quality=92, alpha_quality=100, method=6, exact=True)

sails = {s["id"]: fill([s["poly"]]) for s in T["sails"]}; props = {}
for p in T["props"]:
    im = Image.new("L", (W * 4, H * 4)); d = ImageDraw.Draw(im); [d.polygon([(x * 4, y * 4) for x, y in b], fill=255) for b in p["blades"]]; X, Y = p["hub"]; r = p["hubr"]; d.ellipse(((X - r) * 4, (Y - r) * 4, (X + r) * 4, (Y + r) * 4), fill=255); props[p["id"]] = np.array(im.resize((W, H), Image.BOX)).astype(np.float32) / 255
grow = lambda a: np.clip(soft(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), .6), 0, 1)
wood = fill(T['wood']); sails = {k: grow(v) * (1 - wood) for k, v in sails.items()}; props = {k: grow(v) for k, v in props.items()}
moving = np.clip(sum(sails.values(), np.zeros((H, W), np.float32)) + sum(props.values()), 0, 1); hid = fat(moving > .05, 7)

# the houses as painted without sails, laid exactly over the painting: a stiff fit first, then a gentle flow
P = load("houses"); wall = np.median(P[H // 2 - 40:H // 2 + 40, W // 2 - 60:W // 2 + 60].reshape(-1, 3), 0) if shape == "land" else np.median(P[-200:].reshape(-1, 3), 0)
solid = (np.abs(cv2.GaussianBlur(P, (0, 0), .8) - wall).max(2) > 20).astype(np.uint8); solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(solid); solid = np.isin(l, [i for i in range(1, n) if st[i, 4] > 900]).astype(np.float32)
Pw, Mw = P.copy(), solid.copy()
for box in T["boxes"].values():
    x0, y0, x1, y1 = box; e = lambda a: cv2.GaussianBlur(np.hypot(cv2.Sobel(a, 5, 1, 0), cv2.Sobel(a, 5, 0, 1)), (0, 0), 2.5); a, b = e(gray(O))[y0:y1, x0:x1], e(gray(P))[y0:y1, x0:x1]; m = (~hid[y0:y1, x0:x1] & fat(solid[y0:y1, x0:x1] > 0, 15)).astype(np.uint8); w = np.float32([[1, 0, 0], [0, 1, 0]])
    for g in (9, 3): cc, w = cv2.findTransformECC(a, b, w, cv2.MOTION_AFFINE, (3, 200, 1e-6), m, g)
    k = lambda v, i=cv2.INTER_CUBIC: cv2.warpAffine(v, w, (x1 - x0, y1 - y0), flags=i | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); p, s = k(P[y0:y1, x0:x1]), k(solid[y0:y1, x0:x1])
    n8 = lambda v: cv2.createCLAHE(2, (8, 8)).apply(np.clip(v, 0, 255).astype(np.uint8)); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f = dis.calc(n8(gray(O[y0:y1, x0:x1])), n8(gray(p)), None); ok = (~fat(hid, 25)[y0:y1, x0:x1] & (cv2.erode(s, np.ones((9, 9))) > .5) & (np.abs(f).max(2) < 6)).astype(np.float32); f = np.clip(spread(np.dstack([f, f[..., :1]]), ok + 1e-4, 26)[..., :2], -6, 6)
    u, v = np.meshgrid(np.arange(x1 - x0, dtype=np.float32), np.arange(y1 - y0, dtype=np.float32)); r = lambda q, i=cv2.INTER_CUBIC: cv2.remap(q, u + f[..., 0], v + f[..., 1], i, borderMode=cv2.BORDER_REPLICATE); Pw[y0:y1, x0:x1] = r(p); Mw[y0:y1, x0:x1] = r(s, cv2.INTER_LINEAR); print("fit", box, round(cc, 3), w.round(3).tolist(), "flow", np.abs(f).max().round(1))
if __name__ == "__main__" and len(sys.argv) > 5: Image.fromarray(np.vstack([np.hstack([O[y0:y1, x0:x1], Pw[y0:y1, x0:x1], (O[y0:y1, x0:x1] + Pw[y0:y1, x0:x1]) / 2]) for x0, y0, x1, y1 in list(T["boxes"].values())[:1]]).clip(0, 255).astype(np.uint8)).save(sys.argv[5]); sys.exit()

if T.get('solid'): Mw = np.maximum(Mw, fill(T['solid']))
c_, _ = cv2.findContours((Mw > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); g_ = cv2.drawContours(np.zeros((H, W), np.uint8), c_, -1, 1, -1)
if 'ridge' in T: Mw = np.maximum(Mw, g_.astype(np.float32))
# what is behind the houses: the painting itself where it can be seen, the model's empty sky where not
house0 = fat(Mw > .3, 9) | hid
for b in T["birds"]: house0[b[1]:b[3], b[0]:b[2]] = True
rough = load('empty'); far_ = np.zeros((H, W), bool)
for x0, y0, x1, y1 in T['boxes'].values(): far_[y0:y1, x0:x1] = True
house0 |= ('ridge' not in T) & fat(cv2.morphologyEx(((gray(rough) - gray(O) > 30) & far_).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0, 15)
rig = fill([T["rig"][k] for k in T["rig"]]) > .5; house0 |= rig; seen = (~house0).astype(np.float32); edge = soft(seen, 5); edge = np.clip(edge * 2 - 1, 0, 1)[..., None]
E = load("empty") if os.path.exists(f"{raw}/ws/{tag}empty-{shape}.png") else wide(O, seen, 40); E = E + wide(O - E, seen, 24); B = np.clip(O * edge + E * (1 - edge), 0, 255); sky = B.copy()
# birds
birds = []
for i, (x0, y0, x1, y1) in enumerate(T["birds"]):
    o = O[y0:y1, x0:x1]; b = B[y0:y1, x0:x1]; f = (np.abs(o - b).max(2) > 9).astype(np.uint8); f = cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); c, _ = cv2.findContours(f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = np.zeros(f.shape, np.uint8); cv2.drawContours(m, [max(c, key=cv2.contourArea)], -1, 1, -1); a = np.zeros((H, W), np.float32); a[y0:y1, x0:x1] = np.clip(soft(m, .7) * 1.5 - .1, 0, 1); birds.append((f"bird-{i + 1}", a))
# houses
def tone(P, O, m): return P + wide(O - P, m, 22, 2)
vis = ((Mw > .6) & ~hid).astype(np.float32); F = np.clip(tone(Pw, O, vis), 0, 255); lay = {}
diff = np.abs(cv2.GaussianBlur(O - B, (0, 0), .5)).max(2); core = np.clip((soft(Mw, .8) - .5) * 3, 0, 1); hm = soft(np.clip(moving * 1.0, 0, 1) > .02, 1.2); hm = np.clip(hm * 1.6, 0, 1) * (1 - wood)
for k, (x0, y0, x1, y1) in T["boxes"].items():
    m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1; v = F - B; fog = np.clip((spread((O * 1 - B) * v, m, 2.2).sum(2)) / np.maximum(spread(v * v, m, 2.2).sum(2), 60), 0, 1); y = T["fog"][k]; w = np.clip((yy - y) / 40, 0, 1); fog = fog * np.clip((soft(np.abs(v).max(2), 2) - 30) / 30, 0, 1); body = core * (1 - w + w * np.clip(fog * 1.12 - .04, 0, 1)); dark = gray(np.clip(B, 0, 255)) - cv2.GaussianBlur(gray(O), (0, 0), .5); line = np.clip((dark - T.get('dust', 10)) / 24, 0, 1); near_ = fat(moving > .3, 13); thick = fat(cv2.morphologyEx((line > .35).astype(np.uint8) * (moving < .3), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0, 5); line = np.where(near_ & ~thick & (wood < .5), 0, line); n_, l_, s_, _ = cv2.connectedComponentsWithStats((line > .2).astype(np.uint8)); line = np.where(np.isin(l_, np.where(s_[:, 4] < 90)[0]), 0, line); line = np.maximum(line, wood * np.clip((diff - 5) / 14, 0, 1)) * (fill([T["rig"][k]] if k in T["rig"] else []) > .5) * np.maximum(1 - moving, wood); a = np.maximum(body, line) * m
    # under a sail: the wall and roof the model painted; elsewhere the painting, freed of the sky that shines through
    q = np.maximum(a, .08)[..., None]; own = np.clip((O - (1 - q) * B) / q, 0, 255); rgb = own * (1 - hm[..., None]) + F * hm[..., None]; a = a * (1 - hm) + np.maximum(core, line) * hm
    for x_, y_, u_, v_ in T.get('wipe', []): a[y_:v_, x_:u_] = 0
    lay[k] = (rgb, a * m)
# clouds in two sheets with their own colours; the sky below the far ones is smooth
def cloud(line, up):
    x, y = np.array(line, float).T; Y = np.interp(np.arange(W), x * W, y * H).astype(np.float32); return np.clip((yy - Y[None]) / up, 0, 1)
lum = gray(B)
def lumpy(a, s): t = lum - wide(np.dstack([lum] * 3), np.ones((H, W), np.float32), s)[..., 0]; g = np.clip(a * 1.6 - .3 + t / 26 * (a > .02) * (a < 1), 0, 1); return soft(g * g * (3 - 2 * g), 2)
near = lumpy(cloud(T["near"], T["soft"][1]), 40)
if "ridge" in T:   # mountains: the line of their tops, found between a rough hand line and the sky
    x, y = np.array(T["ridge"], float).T; Y = np.interp(np.arange(W), x, y)[None]; g = np.full((H, W), cv2.GC_PR_BGD, np.uint8); g[yy > Y] = cv2.GC_PR_FGD; g[yy < Y - 26] = cv2.GC_BGD; g[yy > Y + 26] = cv2.GC_FGD; cv2.grabCut(B.round().astype(np.uint8)[..., ::-1].copy(), g, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    f = np.isin(g, (1, 3)).astype(np.uint8); band = (yy < Y) & (yy > Y - T.get("band", 90)); smooth = wide(B, ((yy < Y - 30) & (f == 0)).astype(np.float32), 26); odd = (((smooth - B).max(2) > 22) & band).astype(np.uint8); odd = cv2.morphologyEx(odd, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n_, l_, s_, _ = cv2.connectedComponentsWithStats(odd); f |= (np.isin(l_, [i for i in range(1, n_) if s_[i, 4] > 25]) & (odd > 0)).astype(np.uint8); f = cv2.morphologyEx(cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); far = np.clip(soft(cv2.dilate(f, np.ones((3, 3), np.uint8)), .8), 0, 1); under = wide(B, (~fat(f > 0, 9)).astype(np.float32), 30); skyb = B * (1 - far[..., None]) + under * far[..., None]
else:
    far = lumpy(cloud(T["far"], T["soft"][0]), 30); calm = wide(B, (far < .02).astype(np.float32), 60); skyb = B * (1 - far[..., None]) + (calm * .5 + wide(B, np.ones((H, W), np.float32), 50) * .5) * far[..., None]
midb = B * (1 - near[..., None]) + wide(B, np.ones((H, W), np.float32), 26) * near[..., None]
Image.fromarray(np.clip(skyb, 0, 255).round().astype(np.uint8)).save(f"{D}/1-sky.webp", quality=92, method=6); save("2-far", midb, far); order = ["1-sky", "2-far"]
for k, (rgb, a) in lay.items(): save(f"3-{k}", rgb, a); order.append(f"3-{k}")
save("5-front", B, near)
# parts, cut to their box
J = dict(size=[W, H], order=order + ["sails", "props", "birds", "5-front"], note="x, y, w, h: place of the piece in shares of the picture; line: the tied edge, does not move; hub: turning point", sails=[], props=[], birds=[]); sh = lambda p: [round(float(p[0]) / W, 5), round(float(p[1]) / H, 5)]
def piece(i, rgb, a, pad=3):
    y, x = np.where(a > .02); x0, y0, x1, y1 = max(x.min() - pad, 0), max(y.min() - pad, 0), min(x.max() + pad + 1, W), min(y.max() + pad + 1, H); c = np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255])[y0:y1, x0:x1]; Image.fromarray(c.round().astype(np.uint8)).save(f"{D}/{i}.webp", quality=92, alpha_quality=100, method=6, exact=True); return dict(id=i, x=round(x0 / W, 5), y=round(y0 / H, 5), w=round((x1 - x0) / W, 5), h=round((y1 - y0) / H, 5))
for t in T["sails"]: J["sails"].append(dict(piece(t["id"], O, sails[t["id"]]), house=t["house"], line=[sh(p) for p in t["line"]]))
# one propeller that turns true: a single painted blade and the hub, repeated round the centre, in the colours of the old blades
def turner(t, k=4):
    q = np.array(Image.open(f"{raw}/ws/prop.png").convert("RGB")).astype(np.float32); c = (417, 413); b = np.zeros(q.shape[:2], np.uint8); w0 = np.median(q[:60, 300:500].reshape(-1, 3), 0); m = (np.abs(cv2.GaussianBlur(q, (0, 0), .8) - cv2.GaussianBlur(np.broadcast_to(w0, q.shape).copy(), (0, 0), 1)).max(2) > 34).astype(np.uint8); y, x = np.mgrid[0:832, 0:832]; m &= ((np.abs(np.arctan2(x - c[0] - 8, c[1] - y)) < .42) & (y < c[1] - 20) & (y > 120)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7))), cv2.MORPH_OPEN, np.ones((5, 5))); n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + st[1:, 4].argmax()).astype(np.uint8); cs, _ = cv2.findContours(m, 0, 2); m = cv2.erode(cv2.drawContours(np.zeros_like(m), cs, -1, 1, -1), np.ones((3, 3))).astype(np.float32)
    hub = (np.hypot(x - c[0], y - c[1]) < 47).astype(np.float32); R = c[1] - np.where(m)[0].min(); s = t["r"] * k / R; r = int((t["r"] + 4) * k); size = 2 * r; ref = O[props[t["id"]] > .9]; target = np.median(ref, 0) * .88; blade = np.median(q[m > .5], 0); q2 = np.clip(q * (.25 + .75 * target / blade) - 4, 0, 255); q2 = q2 * (1 - hub[..., None]) + (q * .92) * hub[..., None]; out_ = np.zeros((size, size, 4), np.float32)
    ax = np.degrees(np.arctan2(np.where(m)[1][np.where(m)[0] < c[1] - R * .8].mean() - c[0], R * .9)); N = t.get("n", 3)
    for i in range(N + 1):
        al = m if i < N else hub; A = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), 0 if i == N else ax - t.get("turn", 0) - 360 / N * i, s); A[0, 2] += r - c[0]; A[1, 2] += r - c[1]; v = cv2.warpAffine(np.dstack([q2 * al[..., None], al * 255]), A, (size, size), flags=cv2.INTER_AREA); a = v[..., 3:] / 255; out_ = out_ * (1 - a) + v
    z = cv2.resize(out_, (size // k, size // k), interpolation=cv2.INTER_AREA); a = z[..., 3:] / 255; z[..., :3] = np.clip(z[..., :3] / np.maximum(a, .02), 0, 255); Image.fromarray(np.clip(z, 0, 255).round().astype(np.uint8)).save(f"{D}/{t['id']}.webp", quality=94, alpha_quality=100, method=6, exact=True); g = z.shape[0] / 2; X, Y = t["hub"]; X, Y = round(X - g), round(Y - g); return dict(id=t["id"], x=round(X / W, 5), y=round(Y / H, 5), w=round(2 * g / W, 5), h=round(2 * g / H, 5), house=t["house"], hub=[round((X + g) / W, 5), round((Y + g) / H, 5)], r=round(t["r"] / W, 5))
for t in T["props"]: J["props"].append(turner(t))
for i, a in birds: J["birds"].append(piece(i, O, a))
if T.get("lights"): J["lights"] = [dict(at=sh(q[:2]), r=round(q[2] / W, 5)) for q in T["lights"]]
if T.get("trees"):   # green of the map: how far a tree gives way, more towards its tip; houses stay black
    g = np.zeros((H, W), np.float32)
    for x, t, b, w in T["trees"]: k = np.clip((yy - t) / (b - t), 0, 1); hit = (yy > t - 14) & (yy < b) & (np.abs(xx - x) < 12 + w * 1.15 * k); g = np.maximum(g, hit * np.clip(1 - k, 0, 1) ** 1.2 * np.clip((b - t) / 480, .35, 1))
    still = soft(fill(T.get("still", T.get("solid", []))), 4); g = soft(g * (1 - still), 5)
    for k, (rgb, a) in lay.items(): m = np.zeros((H, W, 3), np.uint8); m[..., 1] = (g * fat(a > .05, 9) * 255).clip(0, 255).round(); Image.fromarray(m).save(f"{D}/3-{k}-wind.png", optimize=True)
json.dump(J, open(f"{D}/points.json", "w"), indent=1)
# put together again and compare
R = np.array(Image.open(f"{D}/1-sky.webp").convert("RGB")).astype(np.float32); bare = None
def over(R, f, x=0, y=0): q = np.array(Image.open(f"{D}/{f}.webp").convert("RGBA")).astype(np.float32); h, w = q.shape[:2]; a = q[..., 3:] / 255; R[y:y + h, x:x + w] = R[y:y + h, x:x + w] * (1 - a) + q[..., :3] * a
for f in order[1:]: over(R, f)
bare = R.copy(); over(bare, "5-front")
for t in J["sails"] + J["props"] + J["birds"]: over(R, t["id"], round(t["x"] * W), round(t["y"] * H))
over(R, "5-front"); e = np.abs(R - O).max(2); print("difference: mean", e.mean().round(2), "share over 24:", (e > 24).mean().round(5)); Image.fromarray(np.vstack([bare, R]).clip(0, 255).astype(np.uint8)).save(f"{raw}/wj-{name}.png"); Image.fromarray((e * 4).clip(0, 255).astype(np.uint8)).save(f"{raw}/wj-{name}-diff.png")
