"""The run up and down a staircase. Words alone gave the same stride every time, so every moment is first drawn as a coloured mannequin
with the known head; the model then only paints it.   python runpose.py <raw>  > jobs.json      mannequins go to <raw>/run-in"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from hopjoin import cut, head_patch
Z = 2; INK = (38, 30, 32); GREEN, GREEN2, OCHRE, OCHRE2, BOOT, BOOT2, SKIN = (92, 120, 110), (66, 90, 84), (218, 164, 70), (182, 132, 52), (146, 84, 56), (112, 62, 42), (247, 206, 180)
# degrees from straight down, + is forward (right): thigh, shin, toe of the leading leg, then of the other; upper arm and forearm of the leading side, then of the other; lean, sink
UP = [((68, -2, 4), (-8, -38, 48), (-48, 28), (38, 118), 7, 0), ((56, -26, 2), (8, -78, 60), (-30, 45), (24, 108), 9, 26), ((26, -10, 6), (52, -52, 22), (-4, 66), (-4, 72), 7, 4), ((0, -7, 32), (86, -14, 8), (34, 116), (-46, 30), 5, -16)]
DOWN = [((24, 2, 24), (40, -42, 6), (-34, 2), (30, 74), -3, 6), ((34, -30, 2), (30, -66, 18), (-26, 8), (24, 66), -2, 30), ((14, -12, 3), (46, -42, 14), (-14, 20), (8, 48), -2, 8), ((4, -8, 12), (44, -8, 30), (18, 60), (-28, 6), -3, -6)]
# the other leg again: feet drawn well apart, else the model paints a third leg or changes the carrying one
DOWN2 = {"down-07b": ((10, -8, 3), (62, -62, 24), (-14, 20), (8, 48), -2, 4), "down-08b": ((0, -12, 14), (58, 6, 26), (18, 60), (-28, 6), -3, -6)}

def rot(p, l, a): t = np.deg2rad(a); return p[0] + l * np.sin(t), p[1] + l * np.cos(t)
def limb(d, p, q, w0, w1, c):
    p, q = np.array(p, float), np.array(q, float); n = np.array([-(q - p)[1], (q - p)[0]]); n /= np.hypot(*n) + 1e-6
    for g, col in ((4, INK), (0, c)):
        a, b = w0 / 2 + g, w1 / 2 + g; d.polygon([tuple(v * Z) for v in (p + n * a, q + n * b, q - n * b, p - n * a)], fill=col)
        for o, r in ((p, a), (q, b)): d.ellipse([(o[0] - r) * Z, (o[1] - r) * Z, (o[0] + r) * Z, (o[1] + r) * Z], fill=col)
def leg(d, hip, t, s, foot, c, b):
    k = rot(hip, 172, t); a = rot(k, 158, s); limb(d, hip, k, 96, 82, c); f = np.deg2rad(foot); u, v = np.array([np.cos(f), np.sin(f)]), np.array([-np.sin(f), np.cos(f)]); A = np.array(a); base = A + v * 34
    limb(d, A - v * 6, base, 54, 56, b); limb(d, base - u * 16 + v * 6, base + u * 68 + v * 12, 46, 44, b); s0, s1 = base - u * 42 + v * 32, base + u * 92 + v * 34; d.line([tuple(s0 * Z), tuple(s1 * Z)], fill=(74, 44, 34), width=9 * Z); limb(d, k, rot(k, 138, s), 82, 78, c)
    e = np.array(rot(k, 138, s)); limb(d, e - u * 3, e + u * 3, 78, 78, c); return max(s0[1], s1[1])
def arm(d, sh, a, b, c): e = rot(sh, 118, a); w = rot(e, 98, b); h = rot(e, 128, b); limb(d, w, h, 34, 38, SKIN); limb(d, sh, e, 66, 60, c); limb(d, e, w, 60, 46, c)

def draw(P, swap, head):
    lead, back, a0, a1, lean, sink = P; im = Image.new("RGB", (832 * Z, 1024 * Z), (212, 215, 220)); d = ImageDraw.Draw(im); hip = np.array([425., 566. + sink]); t = np.deg2rad(lean); neck = hip + np.array([np.sin(t), -np.cos(t)]) * 262
    near, far, an, af = (back, lead, a1, a0) if swap else (lead, back, a0, a1)
    arm(d, neck + (42, 34), *af, OCHRE2); leg(d, hip + (26, -4), *far, GREEN2, BOOT2)
    # strap and bag behind her side
    leg(d, hip + (-10, 0), *near, GREEN, BOOT); limb(d, neck + (0, 34), hip + (6, -34), 122, 118, OCHRE); L = lambda p, q, w, c: d.line([tuple(np.array(p) * Z), tuple(np.array(q) * Z)], fill=c, width=int(w * Z))
    L(neck + (34, 30), hip + (12, -18), 3, INK)
    for i in range(5): q = neck + (34, 30) + (hip + (12, -18) - neck - (34, 30)) * (i + .5) / 5; d.ellipse([(q[0] - 14) * Z, (q[1] - 5) * Z, (q[0] - 4) * Z, (q[1] + 5) * Z], fill=(120, 70, 40))
    L(neck + (14, 20), hip + (-46, -40), 22, INK); L(neck + (14, 20), hip + (-46, -40), 16, (128, 72, 52)); b = hip + (-112, 4); q = [b + v for v in ((-58, -66), (52, -46), (44, 70), (-70, 50))]; d.polygon([tuple(v * Z) for v in q], fill=(140, 76, 54)); d.line([tuple(v * Z) for v in q + q[:1]], fill=INK, width=8); L(q[0] + (-3, 58), q[1] + (-3, 56), 4, INK)
    arm(d, neck + (-34, 38), *an, OCHRE); im = im.resize((832, 1024), Image.LANCZOS).convert("RGBA"); im.alpha_composite(head, (0, 0)) if False else None
    dx, dy = int(neck[0] - 418), int(neck[1] - 304); layer = Image.new("RGBA", im.size); layer.paste(head, (dx, dy)); im.alpha_composite(layer); return im.convert("RGB")

PROMPT = ("The first picture is a rough mannequin sketch of a girl who is running, the second picture shows how the girl really looks. Paint the first picture as a finished drawing of this girl: exactly the pose of the sketch, every arm, leg, knee, hand and boot at the same place, with the same angle and the same size as in the sketch. "
          "She looks as in the second picture: the same face and black bob with the yellow clip, the rust-red knitted scarf as one closed ring round her neck without any loose end, ochre jacket with buttons and ribbed hem, dark-green trousers with soft folds, brown laced boots, brown leather shoulder bag with its strap across the jacket. Natural small hands, exactly two arms and two legs. Fine dark pencil lines, soft hand-painted gouache colours. Plain even light-grey background, nothing else in the picture.")
if __name__ == "__main__":
    raw = sys.argv[1]; os.makedirs(f"{raw}/run-in", exist_ok=True); head = Image.fromarray(head_patch(cut(f"{raw}/base/hop.png"))); J = []
    for n, S in (("up", UP), ("down", DOWN)):
        for i in range(8): k = f"{n}-{i + 1:02d}"; p = f"{raw}/run-in/{k}.png"; draw(S[i % 4], i > 3, head).save(p); J.append(dict(id=k, prompt=PROMPT, w=832, h=1024, seed=91, ref=[os.path.abspath(p), os.path.abspath(f"{raw}/ns/01.png")]))
    for k, P in DOWN2.items(): p = f"{raw}/run-in/{k}.png"; draw(P, True, head).save(p); J.append(dict(id=k, prompt=PROMPT, w=832, h=1024, seed=92, ref=[os.path.abspath(p), os.path.abspath(f"{raw}/ns/01.png")]))
    print(json.dumps(J, indent=1))
