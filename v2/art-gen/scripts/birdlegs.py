"""Legs of the birds, drawn by hand: a warm wash, light from the upper left, a thin brown line. The model mixes up near and far legs, and a walk lives by them."""
import cv2, numpy as np
Q, S = 768, 3; INK = np.array((66, 40, 30), np.float32)
COL = {"duck": (238, 150, 66), "goose": (242, 146, 62), "chick": (244, 166, 92), "dove": (238, 166, 160)}
def smooth(pts, n=14):   # a closed soft curve through the points
    p = np.array(pts, float); o = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o)
def tube(path, ws):
    p = np.array(path, float); t = np.gradient(p, axis=0); n = np.c_[-t[:, 1], t[:, 0]] / (np.hypot(*t.T)[:, None] + 1e-6); w = np.array(ws)[:, None] / 2; return np.concatenate([p + n * w, [p[-1] + t[-1] / np.hypot(*t[-1]) * w[-1] * .9], (p - n * w)[::-1]])
def bend(a, k, b, n=16): t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * (2 * k - (a + b) / 2) + t ** 2 * b
def paint(shapes, creases, col, seed=0, line=2.6):
    """shapes are laid one over the other; every one has its own outline"""
    im = np.zeros((Q * S, Q * S, 4), np.float32); r = np.random.RandomState(seed); noise = cv2.GaussianBlur(r.rand(Q * S // 6, Q * S // 6).astype(np.float32), (0, 0), 3); noise = cv2.resize((noise - noise.mean()) / noise.std(), (Q * S, Q * S))
    for k, sh in enumerate(shapes):
        q = np.round(np.array(sh) * S * 16).astype(np.int32); m = np.zeros((Q * S, Q * S), np.uint8); cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; h = cv2.GaussianBlur(m, (0, 0), 3.2 * S); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=5); li = (gx * .6 + gy * .8); li = np.clip(li / (np.abs(li).max() + 1e-6), -1, 1)
        f = np.array(col, np.float32) * (1 + .10 * np.clip(li, 0, 1) + .26 * np.clip(li, -1, 0) + .025 * noise)[..., None]; f = f + np.clip(li, 0, 1)[..., None] * (np.array((255, 226, 170), np.float32) - f) * .35
        ed = np.zeros_like(m, np.uint8); cv2.polylines(ed, [q], True, 255, int(line * S), cv2.LINE_AA, 4)
        for c in creases.get(k, []): cv2.polylines(ed, [np.round(np.array(c) * S * 16).astype(np.int32)], False, 190, max(1, int(1.5 * S)), cv2.LINE_AA, 4)
        e = (ed / 255. * (.86 + .1 * np.clip(noise, -1, 1)))[..., None].astype(np.float32); f = f * (1 - e) + INK * e; a = np.maximum(m, ed / 255.).astype(np.float32)[..., None]; im = im * (1 - a) + np.dstack([f * a, a[..., 0] * 255])
    return cv2.resize(im, (Q, Q), interpolation=cv2.INTER_AREA)
def leg(name, hip, foot, kind, far, z):
    """hip, foot: places in the picture; z: size of the bird"""
    web = name in ("duck", "goose"); col = np.array(COL[name], np.float32) * (np.array((.74, .68, .70)) if far else 1); w = (17 if web else 11.5) * z; hip, foot = np.array(hip, float), np.array(foot, float); d = foot - hip; l = np.hypot(*d); n = np.array([d[1], -d[0]]) / (l + 1e-6); n = n if n[0] < 0 else -n
    knee = (hip + foot) / 2 + n * l * {"flat": .05, "toe": .2, "hang": .2, "fwd": .1, "back": .04}[kind]; path = bend(hip, knee, foot); t = np.linspace(0, 1, len(path)); ws = w * (1.15 - .42 * np.sin(np.pi * np.clip(t, 0, .96)) ** .8 - .1 * t)
    a = np.deg2rad({"flat": 0, "toe": 52, "hang": 70, "fwd": -34, "back": 142}[kind]); u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); v = v if kind != "back" else -v; G = lambda p: [foot + u * x * z + v * y * z for x, y in p]; cr = {}
    if web and kind in ("flat", "fwd"): F = [(-13, 0), (-4, -8), (14, -8), (40, -10), (60, -9), (57, -2), (70, 3), (62, 8), (56, 17), (36, 13), (14, 9), (-4, 8)]; feet = [smooth(G(F), 8)]; cr = {0: [G([(8, -2), (34, -4), (57, -7)]), G([(8, 1), (36, 3), (64, 3)]), G([(6, 4), (30, 9), (52, 14)])]}
    elif web: F = [(-9, 1), (0, -8), (16, -8), (40, -7), (56, -2), (54, 5), (38, 9), (14, 8), (-2, 8)]; feet = [smooth(G(F), 8)]; cr = {0: [G([(8, -1), (30, -2), (50, -1)]), G([(8, 3), (30, 4), (46, 5)])]}
    else:
        T = [(-14, 30), (2, 42), (17, 36)] if kind in ("flat", "fwd") else [(-7, 30), (5, 36)]; feet = []
        for e, L in [(180 - 8, 15)] * (kind != "hang") + T: r = np.deg2rad(e); q = np.array([np.cos(r), np.sin(r) * (.62 if kind == "flat" else 1)]); feet.append(smooth(tube([foot + (u * q[0] + v * q[1]) * z * L * s for s in (0, .35, .7, 1)], [w * .78, w * .7, w * .66, w * .56]), 5))
        cr = {i: [] for i in range(len(feet))}
    k = len(feet); cr[k] = [[path[i] + n * w * .36, path[i] - n * w * .02 + (path[i + 1] - path[i]) * .3] for i in range(5, 14, 2)] if web else [[path[i] + n * w * .33, path[i] - n * w * .05] for i in range(6, 14, 2)]
    return paint(feet + [tube(path, ws)], cr, col, seed=int(far) + 3)
