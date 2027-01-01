"""Points of the sister's new frames (birds.json, "sister-more") and her moving sheets. python sistershow.py <forest dir> <jobs/sister> <sheets dir>"""
import json, os, sys
from PIL import Image
F, O, S = sys.argv[1:4]; J = f"{F}/birds.json"; P = json.load(open(J)); has = lambda n: os.path.exists(f"{F}/sister/{n}.webp"); WALK = [f"free-{i}" for i in range(1, 9)]
FOOT = {**{n: 261 for n in ["free", *WALK, "turn-1", "turn-2", "turn-3"]}, "put-3": 250, "put-4": 250, "down-1": 340, "down-2": 340, "stool": 340}
P["sister-more"] = {n: dict(size=list(Image.open(f"{F}/sister/{n}.webp").size), foot=[x, 831], ground=831) for n, x in FOOT.items() if has(n)}
P["sister-more"]["note"] = "the same scale and ground as sister/stand, put-1 and sit. free-1..8 goes frame for frame as walk-1..8, the same stride; free: she stands with empty hands"; P["sister-more"]["sits_down"] = [218, 0]; P["sister-more"]["note"] += ". sits_down: put the canvas of stool, down-1, down-2 and sit this many points to the left of the canvas of put-4, then her boots do not slide; the stool stands there before her and goes away when down-1 comes (it has its own)"; json.dump(P, open(J, "w"), indent=1, ensure_ascii=False)
def sheet(path, rows, k=.5, w=340):
    """rows: lists of (frame, milliseconds), each row in its own column, one after another in the same time"""
    im = lambda n: im(n[:-1]).transpose(0) if n.endswith("<") else Image.open(f"{O}/old-{n[4:]}.webp" if n.startswith("old-") else f"{F}/sister/{n}.webp").convert("RGBA"); foot = lambda n: {"old-stand": 261, "old-sit": 340, "old-put-1": 250, "old-put-2": 250}.get(n) or FOOT[n]; step = 20; line = [[n for n, d in r for _ in range(d // step)] for r in rows]; T = max(map(len, line)); R, D, last = [], [], None
    for t in range(T):
        now = [r[t % len(r)] for r in line]
        if now == last: D[-1] += step; continue
        o = Image.new("RGB", (w * len(rows), 470), (222, 232, 220))
        for i, n in enumerate(now): p = im(n); fx = foot(n.rstrip("<")); fx = p.width - fx if n.endswith("<") else fx; p = p.resize((round(p.width * k), round(p.height * k)), 3); o.paste(p, (round(i * w + w * .45 - fx * k), 20), p)
        R.append(o); D.append(step); last = now
    R[0].save(path, save_all=True, append_images=R[1:], duration=D, loop=0, quality=80); print(path, len(R))
sheet(f"{S}/sister-free.webp", [[("free", 600)] + [(n, 100) for n in WALK * 3]])
sheet(f"{S}/sister-put.webp", [[("old-put-1", 400), ("old-put-2", 500), ("put-3", 400), ("put-4", 900)]])
sheet(f"{S}/sister-turn.webp", [[("free", 700), ("turn-1", 200), ("turn-2", 200), ("turn-3", 200), ("free<", 900), ("turn-1<", 200), ("turn-2<", 200), ("turn-3<", 200)]])
W, pic = 760, lambda n: Image.open(f"{O}/old-{n[4:]}.webp" if n.startswith("old-") else f"{F}/sister/{n}.webp").convert("RGBA"); R, D = [], []   # the whole scene: pie on the table, she sits down
for n, d in (("old-put-1", 500), ("old-put-2", 500), ("put-3", 350), ("put-4", 600), ("down-1", 300), ("down-2", 500), ("old-sit", 1400)):
    o = Image.new("RGB", (W, 900), (222, 232, 220)); sits = n in ("down-1", "down-2", "old-sit")
    for m in ([n] if sits else ["stool", n]): p = pic(m); o.paste(p, (20 if sits or m == "stool" else 238, 10), p)
    R.append(o.resize((W // 2, 450), 3)); D.append(d)
R[0].save(f"{S}/sister-sits.webp", save_all=True, append_images=R[1:], duration=D, loop=0, quality=82)
