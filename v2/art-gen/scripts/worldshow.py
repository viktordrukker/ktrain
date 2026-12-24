"""The layers of a world in wind: a short show to see that nothing tears.  python worldshow.py <dir of the world> <out.webp>"""
import json, os, sys
import cv2, numpy as np
from PIL import Image
d, out = sys.argv[1:3]; J = json.load(open(f"{d}/points.json")); W, H = J["size"]; Z = .5; w, h = int(W * Z), int(H * Z); N = 24; L = lambda f: np.array(Image.open(f"{d}/{f}.webp").convert("RGBA")).astype(np.float32)
def pre(a): a = a.copy(); a[..., :3] *= a[..., 3:] / 255; return a
def put(R, a, M): v = cv2.warpAffine(a, np.float32(M), (w, h), flags=cv2.INTER_AREA if Z < 1 else 1); R[:] = R * (1 - v[..., 3:] / 255) + v[..., :3]
A = {f: pre(L(f)) for f in J["order"] if f not in ("sails", "props", "birds")}; P = {t["id"]: pre(L(t["id"])) for k in ("sails", "props", "birds") for t in J[k]}; fr = []
WM = {f: np.array(Image.open(f"{d}/{f}-wind.png"))[..., 1].astype(np.float32) / 255 for f in A if os.path.exists(f"{d}/{f}-wind.png")}; GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
for i in range(N):
    t = 2 * np.pi * i / N; R = np.zeros((h, w, 3), np.float32); move = {"1-sky": 0, "2-far": 4 * np.sin(t), "5-front": 14 * np.sin(t + .6)}; bob = lambda k: 5 * np.sin(t + (2 if k == "right" else 0))
    for f in J["order"]:
        if f in WM: put(R, cv2.remap(A[f], (GX - WM[f] * 11 * np.sin(t + GX / 300)).astype(np.float32), GY, 1), [[Z, 0, 0], [0, Z, 0]])
        elif f in A: put(R, A[f], [[Z, 0, move.get(f, 0) * Z], [0, Z, (bob(f[2:]) if f[0] == "3" else 0) * Z]])
        else:
            for q in J[f]:
                a = P[q["id"]]; x, y = q["x"] * W, q["y"] * H
                if f == "props": cx, cy = q["hub"][0] * W, q["hub"][1] * H + bob(q["house"]); n = a.shape[0] / 2; M = cv2.getRotationMatrix2D((n, n), -i * 15, Z); M[:, 2] += np.array([cx * Z - n, cy * Z - n]); put(R, a, M)
                elif f == "birds": put(R, a, [[Z, 0, (x + 6 * np.sin(t)) * Z], [0, Z, (y + 5 * np.cos(t)) * Z]])
                else:
                    line = np.array(q["line"]) * (W, H) - (x, y); hh, ww = a.shape[:2]; gx, gy = np.meshgrid(np.arange(ww, dtype=np.float32), np.arange(hh, dtype=np.float32)); dist = np.full((hh, ww), 1e9, np.float32)
                    for p0, p1 in zip(line, line[1:]): e = p1 - p0; u = np.clip(((gx - p0[0]) * e[0] + (gy - p0[1]) * e[1]) / (e @ e), 0, 1); dist = np.minimum(dist, np.hypot(gx - p0[0] - u * e[0], gy - p0[1] - u * e[1]))
                    amp = np.clip(dist / 180, 0, 1) ** 1.3 * 12; b = np.pad(a, ((14, 14), (14, 14), (0, 0))); gx, gy = np.meshgrid(np.arange(ww + 28, dtype=np.float32), np.arange(hh + 28, dtype=np.float32)); amp = np.pad(amp, 14, mode="edge"); b = cv2.remap(b, (gx - amp * np.sin(t + gy / 60)).astype(np.float32), (gy - amp * .25 * np.sin(t)).astype(np.float32), 1); put(R, b, [[Z, 0, (x - 14) * Z], [0, Z, (y - 14 + bob(q["house"])) * Z]])
    fr.append(Image.fromarray(R.clip(0, 255).astype(np.uint8)))
fr[0].save(out, save_all=True, append_images=fr[1:], duration=90, loop=0, quality=72)
