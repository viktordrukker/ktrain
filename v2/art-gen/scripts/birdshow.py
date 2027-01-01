"""birds.json and the sheets for looking: every cycle plays with its own times on a marked floor.   python birdshow.py <art-gen/forest> <art-gen/sheets> [bird,bird]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from birdpose import B, D, GROUND, N, V
from birdframes import FR
from birdbox import BOX
from birdpuppet import rigid
H, Q = 560, 768; K = Q / N
# frame, milliseconds, way forward (share of the height), up
CYC = {
 "chick": [("sit blink", [("sit", 900, 0, 0), ("blink", 120, 0, 0), ("sit", 480, 0, 0)]), ("run", [(f"run-{i}", 70, .09, 0) for i in (1, 2, 3, 4)] * 4), ("flap", [("flap-1", 50, 0, 0), ("flap-2", 45, 0, .01), ("flap-3", 50, 0, .03), ("flap-2", 45, 0, .01)] * 5), ("leap land", [("sit", 300, 0, 0), ("leap", 80, 0, .1), ("flap-2", 50, 0, .22), ("leap", 50, 0, .3), ("flap-2", 50, 0, .32), ("leap", 50, 0, .24), ("land", 90, 0, .1), ("land", 100, 0, 0), ("sit", 300, 0, 0)]), ("peck", [("sit", 250, 0, 0), ("peck", 140, 0, 0), ("sit", 130, 0, 0), ("peck", 140, 0, 0), ("sit", 400, 0, 0)]), ("peep", [("sit", 150, 0, 0), ("peep", 110, 0, .01)] * 3 + [("sit", 400, 0, 0)])],
 "duck": [("sit blink", [("sit", 900, 0, 0), ("blink", 120, 0, 0), ("sit", 480, 0, 0)]), ("run", [(f"run-{i}", m, w, 0) for i, m, w in ((1, 90, .07), (2, 140, .11), (3, 90, .07), (4, 140, .11))] * 3), ("flap", [("flap-1", 45, 0, 0), ("flap-2", 40, 0, .01), ("flap-3", 45, 0, .04), ("flap-2", 45, 0, .01)] * 5), ("fly", [(f"fly-{i}", 55, .2, u) for i, u in ((1, .2), (2, .22), (3, .25), (4, .23))] * 5), ("land", [("fly-1", 55, .1, .25), ("fly-3", 55, .1, .2), ("land", 120, .1, .06), ("land", 120, 0, 0), ("sit", 500, 0, 0)]), ("swim", [("swim-1", 350, .12, 0), ("swim-2", 350, .12, 0)] * 2), ("quack", [("quack", 200, 0, 0), ("sit", 100, 0, 0)] * 3 + [("sit", 400, 0, 0)]), ("preen", [("sit", 400, 0, 0), ("preen", 900, 0, 0), ("sit", 300, 0, 0)])],
 "dove": [("sit sing", [("sit", 500, 0, 0), ("sing", 300, 0, 0), ("sit", 200, 0, 0), ("sing", 350, 0, 0), ("sit", 300, 0, 0)]), ("fly", [(f"fly-{i + 1}", 55, .2, u) for i, u in enumerate((.2, .2, .22, .25, .25, .22))] * 4), ("land", [("fly-1", 55, .1, .2), ("fly-3", 55, .1, .15), ("land", 140, .05, .03), ("land", 140, 0, 0), ("sit", 500, 0, 0)])]}
JOY = ("joy", [("joy-1", 120, 0, 0), ("joy-2", 90, 0, .1), ("joy-3", 110, 0, .2), ("joy-2", 90, 0, .1), ("joy-4", 130, 0, 0)] * 2); CYC["goose"] = [(n, [("honk" if f == "quack" else f, m, w, u) for f, m, w, u in c]) for n, c in CYC["duck"] if n != "land"]
HOP = ("hop", [("sit", 200, 0, 0), ("hop-1", 130, 0, 0), ("hop-2", 80, .08, .08), ("hop-3", 170, .16, .3), ("hop-4", 110, .05, .02), ("hop-1", 90, 0, 0), ("sit", 250, 0, 0)])
def air(w, h, n): return ("take fly down", [("sit", 150, 0, 0), ("take-1", 90, w * .6, 0), ("take-2", 80, w, .05), ("take-3", 80, w, h * .5)] + [(f"fly-{i}", 60, w, h + .03 * (i in (3, 4, 5))) for i in range(1, 7)] * n + [("down-1", 110, w * .7, h * .5), ("down-2", 90, w * .4, .05), ("down-3", 120, 0, 0), ("sit", 250, 0, 0)])
TURN = ("turn", [("sit", 250, 0, 0), ("turn-1", 130, 0, 0), ("turn-2", 120, 0, 0), ("turn-3", 120, 0, 0), ("turn-4", 130, 0, 0), ("sit<", 400, 0, 0)])   # < the picture mirrored
for b in CYC: CYC[b] = [c for c in CYC[b] if c[0] not in ("run", "fly", "land")]
RUN = {"duck": [(f"run-{i}", 80, .07, 0) for i in range(1, 7)], "chick": [(f"run-{i}", 48, .05, 0) for i in range(1, 7)], "goose": [(f"run-{i}", m, w, 0) for i, m, w in ((1, 90, .07), (2, 140, .11), (3, 90, .07), (4, 140, .11))]}
for b in RUN: CYC[b] = [("run", RUN[b] * 4)] + CYC[b] + [JOY]
for b in CYC: CYC[b] = CYC[b] + [HOP, air(.1, .1, 1) if b == "chick" else air(.2, .25, 2), TURN]
def points(out):
    P = {k: v for k, v in json.load(open(f"{out}/birds.json")).items() if k not in BOX} if os.path.exists(f"{out}/birds.json") else {}   # the crane and other things keep their points
    for b in BOX:
        x0, y0, x1, y1 = BOX[b]; s = H / (y1 - y0); f = lambda p: [round(((p[0] - N / 2) * B[b]["zoom"] + N / 2) * K * s - x0 * s), round(((p[1] - GROUND) * B[b]["zoom"] + GROUND) * K * s - y0 * s)]; m = V(N / 2 - 20, GROUND - B[b]["stand"][1]); hx = m[0] + B[b]["hip"][0]; hd = m + np.array(B[b]["at"])
        if not os.path.isdir(f"{out}/{b}"): continue
        have = [k for k in FR[b] if os.path.exists(f"{out}/{b}/{k}.webp")]; h = {}
        for k in have: p = FR[b][k][0]; t = np.array(p.get("at", (0, 0))); a = B[b]["at"]; r = p.get("pitch", 0); q = V(N / 2 + p.get("x", -20), GROUND - B[b]["stand"][1] - p.get("up", 0)) + (D(r) * a[0] - D(r + 90) * a[1] if rigid(b, p.get("wn"), t) else a + t); h[k] = f(q)
        P[b] = dict(size=[round((x1 - x0) * s), H], foot=f((hx + 24, GROUND)), ground=f((0, GROUND))[1], head=f(hd), headRadius=round(B[b]["head"][0] * B[b]["zoom"] * K * s), heads=h, frames=have + [f"turn-{i}" for i in (1, 2, 3, 4) if os.path.exists(f"{out}/{b}/turn-{i}.webp")])
        if b in ("duck", "goose"): P[b]["water"] = f((0, GROUND - B[b]["leg"] + 22))[1]
    if os.path.isdir(f"{out}/bunny"): P["bunny"] = dict(size=[662, 560], foot=[338, 500], ground=500, frames=[f"turn-{i}" for i in (1, 2, 3, 4)])   # its other frames were painted before, elsewhere
    P["turn"] = "turn-1 head to the viewer, turn-2 from the front, turn-3 stepping to the left, turn-4 settling, looks to the left; then sit mirrored round foot x"; P["note"] = "points of a picture: foot = where the soles stand (middle of both feet), ground = the line of the ground, the same in all frames; head = middle of the head at rest, heads = in every frame; water = the line of the water in swim-1 and swim-2, the feet paddle below it. Looks to the right"; json.dump(P, open(f"{out}/birds.json", "w"), indent=1); return P
def show(out, sheets, b, P):
    size, c = P["size"], .42; w, h = int(size[0] * c), int(H * c * 1.25); im = {k: Image.open(f"{out}/{b}/{k}.webp").convert("RGBA").resize((w, int(H * c)), Image.LANCZOS) for k in P["frames"]}; im["sit<"] = im["sit"].transpose(0); C = [(n, s) for n, s in CYC[b] if all(x[0] in im for x in s)]; n = min(4, len(C))
    if not C: return
    rows = -(-len(C) // n)
    step = 45; T = max(sum(x[1] for x in s) for _, s in C); T = min(T, 2200); fr = []
    for t in range(0, T, step):
        o = Image.new("RGB", (n * w, rows * h), (226, 234, 224)); d = ImageDraw.Draw(o)
        for i, (name, s) in enumerate(C):
            q = t % sum(x[1] for x in s); go = 0; x = s[0]
            for x in s:
                if q < x[1]: break
                q -= x[1]; go += x[2]
            go += x[2] * q / x[1]; X, Y = i % n * w, i // n * h; g = Y + h - int(H * c) + int(P["ground"] * c)
            d.rectangle((X, g, X + w, Y + h), fill=(196, 212, 184))
            for j in range(-1, 9): a = X + j * w / 6 - (go * H * c) % (w / 6); d.line((max(a, X), g, max(a - 8, X), Y + h), fill=(150, 172, 140), width=2) if a < X + w else None
            lift = int(x[3] * H * c * .5); o.paste(im[x[0]], (X, Y + h - int(H * c) - lift), im[x[0]]); d.text((X + 6, Y + 4), f"{name}   {x[0]}", fill=(60, 50, 44)); d.line((X + w - 1, Y, X + w - 1, Y + h), fill=(255, 255, 255), width=2)
        fr.append(o)
    fr[0].save(f"{sheets}/birds-{b}.webp", save_all=True, append_images=fr[1:], duration=step, loop=0, quality=70, method=4)
    K_ = P["frames"]; n = 7; w, h = int(size[0] * .5), int(H * .5); o = Image.new("RGB", (n * w, -(-len(K_) // n) * h), (226, 234, 224)); d = ImageDraw.Draw(o)
    for i, k in enumerate(K_): a = Image.open(f"{out}/{b}/{k}.webp").resize((w, h), Image.LANCZOS); o.paste(a, (i % n * w, i // n * h), a); y = i // n * h + P["ground"] // 2; d.line((i % n * w, y, i % n * w + w, y), fill=(190, 204, 180)); d.text((i % n * w + 5, i // n * h + 3), k, fill=(60, 50, 44))
    o.save(f"{sheets}/birds-{b}-all.webp", quality=82)
if __name__ == "__main__":
    P = points(sys.argv[1])
    for b in sys.argv[3].split(",") if len(sys.argv) > 3 else [b for b in BOX if b in P]: show(sys.argv[1], sys.argv[2], b, P[b])
