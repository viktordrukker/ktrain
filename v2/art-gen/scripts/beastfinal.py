"""Painted animals -> frames for the game. python beastfinal.py <raw dir> <forest dir> <animal> <name=raw picture> ...
All frames of one animal: one canvas, one scale, one ground line. Points go to <forest dir>/beasts.json (part of width and height)."""
import json, os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte, resize
HIGH = 560
def load(path, size, ground, shift=None):
    """RGBA on the animal's canvas; shift: where the picture's own corner lies on the canvas"""
    p = matte(np.array(Image.open(path).convert("RGB"))); n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 30).astype(np.uint8)); k = 1 + st[1:, 4].argmax(); ok = cv2.dilate((l == k).astype(np.uint8), np.ones((5, 5), np.uint8)); p[..., 3] *= ok
    f = p[..., :3].astype(int); v = cv2.morphologyEx(((f[..., 2] > f[..., 1] + 30) & (f[..., 2] > f[..., 0] + 6)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); p[cv2.dilate(v, np.ones((5, 5), np.uint8)) > 0, 3] = 0   # a shaded bit of wall shut in between the legs: no animal is violet
    if "frog" in os.path.basename(path): a = (p[..., 3] > 60).astype(np.uint8); p[cv2.dilate(cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))), np.ones((3, 3), np.uint8)) == 0, 3] = 0   # loose ends of ink; a frog has no hair
    c = np.zeros((size[1], size[0], 4), np.uint8); x, y = shift or (0, 0); h, w = p.shape[:2]; X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + w, size[0]), min(y + h, size[1]); c[Y0:Y1, X0:X1] = p[Y0 - y:Y1 - y, X0 - x:X1 - x]; return c
def low(p): return int(np.where((p[..., 3] > 128).sum(1) > 3)[0].max())
def save(p, path):
    h, w = p.shape[:2]; p = resize(p, round(w * HIGH / h), HIGH)
    for q in (90, 84, 78, 70, 60):
        Image.fromarray(p).save(path, quality=q, method=6, alpha_quality=95)
        if os.path.getsize(path) < 60000: break
    return p.shape[1], p.shape[0], os.path.getsize(path) // 1024
def tone(p):
    """share of colour in every pixel and the mean colour of the coat in Lab"""
    f = p[..., :3].astype(np.float32) / 255; sat = (f.max(2) - f.min(2)) / np.maximum(f.max(2), .01); w = np.clip((sat - .08) / .12, 0, 1) * np.clip((f.max(2) - .3) / .2, 0, 1) * (p[..., 3] / 255.); lab = cv2.cvtColor(f, cv2.COLOR_RGB2LAB)
    return lab, w[..., None], (lab * w[..., None]).sum((0, 1)) / w.sum()
def same_coat(p, want):
    """the painter mixes the fur a little warmer or cooler each time: back to the tone of the calm picture"""
    lab, w, m = tone(p); q = cv2.cvtColor((lab + (want - m).clip(-9, 9) * w).astype(np.float32), cv2.COLOR_LAB2RGB); return np.dstack([(q.clip(0, 1) * 255).round().astype(np.uint8), p[..., 3]])
def known(RAW, K, a, n, c):
    """lays the known finished piece (hedgehog: face, snail: shell) from the sketch over the painted frame, with a soft seam"""
    import sys as _s; _s.argv = ["", K]; import beastpose as b
    f = f"{K}/in/{a}-{n}.png"; im = (a, n) != ("snail", "hide") and Image.open(f"{RAW}/{a}-{n}.png").convert("RGB")
    if a == "hedgehog" and n in b.HEDGE: P = b.HEDGE[n]; t = np.deg2rad(P["a"]); poly = [(350 + (x - 350) * np.cos(t) - (y - 400) * np.sin(t), 400 + (x - 350) * np.sin(t) + (y - 400) * np.cos(t) + P["y"]) for x, y in b.MASK[a]]
    elif (a, n) == ("snail", "hide"): return f
    else: return None
    A, B = np.array(im).astype(np.float32), np.array(Image.open(f).convert("RGB")).astype(np.float32); m = np.zeros(A.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255)
    wall = np.abs(B - np.array((200, 168, 240))).max(2) < 14; m[cv2.dilate(wall.astype(np.uint8), np.ones((5, 5))) > 0] = 0; k = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5))), (0, 0), 2)[..., None] / 255.; o = f"{RAW}/{a}-{n}-known.png"; Image.fromarray((A * (1 - k) + B * k).astype(np.uint8)).save(o); return o
# canvas, ground line, points of the calm picture (foot, head, for the hedgehog back), where a smaller picture lies on the canvas; all in painted pixels
SET = dict(
 bunny=dict(size=(832, 704), ground=628, foot=(425, 628), head=(496, 285), raw={"sit": "bunny-base-1", "blink": "bunny-blink", **{n: f"bunny-{n}c" for n in ("wash-2", "scratch-1", "scratch-2", "joy-1", "joy-2")}}, shift={"sit": (96, 0), "blink": (96, 0)}, air="leap fly joy-2 joy-3 joy-4"),
 hedgehog=dict(size=(768, 576), ground=482, foot=(385, 482), head=(540, 330), back=(300, 214), raw={"sit": "hedgehog-calm", "blink": "hedgehog-blink", "curl": "hedgehog-curl-c"}, air="joy-3"),
 squirrel=dict(size=(768, 704), ground=630, foot=(400, 630), head=(490, 300), raw={"sit": "squirrel-calm", "joy-2": "squirrel-joy-2c"}, air="fly joy-3 climb-1 climb-2 climb-3 climb-4"),
 snail=dict(size=(768, 576), ground=470, foot=(330, 470), head=(570, 345), raw={}, air=""),
 frog=dict(size=(704, 576), ground=496, foot=(330, 496), head=(440, 220), raw={"sit": "frog-calm"}, air="fly joy-3"))
def butterfly(D, F):
    os.makedirs(f"{F}/butterfly", exist_ok=True); J = f"{F}/beasts.json"; P = json.load(open(J)) if os.path.exists(J) else {}; N = [f"{k}-{i}" for k in ("fly", "blank") for i in (1, 2, 3)]
    for n in N:
        p = np.array(Image.open(f"{D}/{n}.png"))
        for q in (90, 80, 70):
            Image.fromarray(p).save(f"{F}/butterfly/{n}.webp", quality=q, method=6, alpha_quality=95)
            if os.path.getsize(f"{F}/butterfly/{n}.webp") < 60000: break
    P["butterfly"] = dict(size=[640, 500], foot=[336, 416], ground=416, head=[462, 290], hinge=[402, 302], air=N, frames=N, note="foot and ground: lowest point of the body in fly-1, it never stands; hinge: root of the wings. fly-1 wings up, 2 level, 3 down; play 1 2 3 2")
    json.dump(P, open(J, "w"), indent=1); print({n: os.path.getsize(f"{F}/butterfly/{n}.webp") // 1024 for n in N})
if __name__ == "__main__":
    if sys.argv[3] == "butterfly": butterfly(sys.argv[1], sys.argv[2]); raise SystemExit
    RAW, F, a = sys.argv[1:4]; c = SET[a]; W, H = c["size"]; z = HIGH / H; os.makedirs(f"{F}/{a}", exist_ok=True); J = f"{F}/beasts.json"; P = json.load(open(J)) if os.path.exists(J) else {}
    first = next(iter(c["raw"].values()), a + "-" + sys.argv[4].split(",")[0]); want = tone(load(f"{RAW}/{first}.png", c["size"], 0))[2]
    for n in sys.argv[4].split(","):
        src = f"{RAW}/{c['raw'].get(n, a + '-' + n)}.png"
        if not os.path.exists(src): print("missing", n); continue
        src = (known(RAW, os.path.dirname(os.path.abspath(RAW)), a, n, c) if n not in c["raw"] else None) or src
        p = load(src, c["size"], c["ground"], c.get("shift", {}).get(n)); p = p if n == "hide" else same_coat(p, want); d = c["ground"] - low(p); print(n, "moved", 0 if n in c["air"].split() else d, end=" ")
        if n not in c["air"].split() and d: p = np.roll(p, d, 0); p[:d] = 0 if d > 0 else p[:d]; p[d:] = 0 if d < 0 else p[d:]
        ys, xs = np.where(p[..., 3] > 20); edge = min(xs.min(), ys.min(), W - 1 - xs.max(), H - 1 - ys.max()); print("free edge", edge, *save(p, f"{F}/{a}/{n}.webp"), "KB")
    have = sorted(f[:-5] for f in os.listdir(f"{F}/{a}") if f.endswith(".webp")); Q = lambda q: [round(q[0] * z), round(q[1] * z)]
    P[a] = dict(size=[round(W * z), HIGH], foot=Q(c["foot"]), ground=round(c["ground"] * z), head=Q(c["head"]), **({"back": Q(c["back"])} if "back" in c else {}), air=[n for n in c["air"].split() if n in have], frames=have)
    P["note"] = "pixels of the frame; foot: middle of the soles when it sits; ground: the line they stand on, the same in all frames; head: middle of the head when it sits; back: where an apple is laid; air: frames that do not touch the ground"
    json.dump(P, open(J, "w"), indent=1)
