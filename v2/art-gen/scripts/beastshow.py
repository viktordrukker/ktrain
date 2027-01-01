"""Moving test of the animals. python beastshow.py <forest dir> <out.webp> <animal> <frame:ms:step:lift,...> [more rows: <animal> <frames>...]
step: how far the ground goes back during the frame, lift: how high the body is, both in parts of the canvas height."""
import os, sys
from PIL import Image, ImageDraw
F, OUT = sys.argv[1:3]; A = sys.argv[3:]; H = 300; rows = []; import json
PT = json.load(open(f"{F}/beasts.json"))
for a, s in zip(A[::2], A[1::2]):
    q = []
    for t in s.split(","): n, ms, st, up = (t.split(":") + ["0", "0"])[:4]; im = Image.open(f"{F}/{a}/{n}.webp").convert("RGBA"); q.append((im.resize((round(im.width * H / im.height), H), 3), int(ms), float(st or 0), float(up or 0)))
    rows.append((q, PT[a]["ground"] / PT[a]["size"][1]))
T = 40; fr = []; W = max(q[0][0].width for q, _ in rows) + 60; n = max(sum(x[1] for x in q) for q, _ in rows) // T; n = max(n, 30)
keys = []
def at(q, ms):
    tot = sum(x[1] for x in q); k = ms // tot; g = k * sum(x[2] for x in q); ms %= tot
    for i, x in enumerate(q):
        if ms < x[1]: u = ms / x[1]; up = x[3] + (q[(i + 1) % len(q)][3] - x[3]) * u; return x[0], g + x[2] * u, up
        ms -= x[1]; g += x[2]
n = max(1, n); frames = []
for f in range(n):
    c = Image.new("RGB", (W * len(rows), H + 150), (238, 236, 222)); d = ImageDraw.Draw(c)
    for r, (q, gr) in enumerate(rows):
        im, g, up = at(q, f * T); y = 130 + gr * H; x0 = r * W; d.rectangle([x0, y, x0 + W - 1, H + 150], fill=(176, 190, 142))
        for k in range(-1, 8): x = x0 + (k * 70 - g * H) % 560; x < x0 + W - 3 and d.line([x, y + 4, x, y + 12], fill=(96, 116, 74), width=3)
        c.paste(im, (x0 + 30, 130 - round(up * H)), im)
    frames.append(c)
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=T, loop=0, quality=70, method=1); print(OUT, n, os.path.getsize(OUT) // 1024, "KB")
