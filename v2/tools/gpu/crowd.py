"""Friends who are painted together in one picture: each of them blinks, changes the face and breathes at his own time.
The pictures lie in parts/ of a film: <name>-calm, -calm-half, -calm-shut, -happy, -cheer, -think."""
import math
import numpy as np
from scipy import ndimage
import rig
from alive import gust
from kit import once, part
from rig import blink, lay, pre, T, R, S
MOODS = ("calm", "calm-half", "calm-shut", "happy", "cheer", "think")
@once
def faces(base):
    d = {m: pre(part(f"{base}-{m}")) for m in MOODS}; q = np.abs(d["calm"] - d["calm-shut"]).max(-1); d["eyes"] = np.clip(ndimage.gaussian_filter(ndimage.binary_dilation(ndimage.binary_opening(q > .12), iterations=6) * 1., 2) * 1.3, 0, 1).astype("float32")[..., None]; return d
def group(im, base, cuts, x, foot, h, t, moods, lids=None, wind=.5, move=None, c=None, flip=False, sway=1.):
    """cuts = where one friend ends and the next begins (points of the picture); moods = for each friend [(moment, mood)..]; lids = for each friend the moments of blinking;
    move(X, Y) -> dx, dy moves pieces of the picture, for example a hand on a drum. The mouth changes while the eyes are shut."""
    d = faces(base); H, W = d["calm"].shape[:2]; o = np.zeros_like(d["calm"]); y, xx = np.mgrid[0:H, 0:W].astype("float32"); e = [0, *cuts, W]; ph = np.zeros(W, "float32")
    for i, ms in enumerate(moods):
        a, b = e[i], e[i + 1]; now, old, u = ms[0][1], None, 1.
        for (_, m0), (t1, m1) in zip(ms, ms[1:]):
            if t >= t1 - .07: now, old, u = m1, m0, min(1, (t - t1 + .07) / .14)
        q = d[now][:, a:b]; q = d[old][:, a:b] * (1 - u) + q * u if old and u < 1 else q; l = blink(t, *(lids[i] if lids else ()), *[v - .05 for v, _ in ms[1:]]) if now != "cheer" or u < 1 else 0
        if l > .2: s = d["calm-shut" if l > .72 else "calm-half"][:, a:b]; g = d["eyes"][:, a:b]; q = q * (1 - g) + s * g
        o[:, a:b] = q; ph[a:b] = i * 1.7
    ph = ndimage.gaussian_filter1d(ph, W * .03, mode="nearest")[None]; up = np.clip((H * .62 - y) / (H * .6), 0, 1); g = (gust(t, x, .2) - .35) * wind; hem = np.exp(-((y - H * .70) / (H * .10)) ** 2)
    dx = sway * 3.2 * np.sin(t * .95 + ph) * up + 5 * g * hem; dy = -sway * 1.8 * np.sin(t * 1.8 + ph) * np.clip((H * .8 - y) / (H * .5), 0, 1)
    if move: mx, my = move(xx, y); dx, dy = dx + mx, dy + my
    o = rig.warp(o, dx.astype("float32"), dy.astype("float32")); o = o * np.array([*c, 1.], "float32") if c is not None else o; z = h / H; p = rig.Part(o, (0, 0)); k, q = p.level(z, p.a); return lay(im, q, T(x, foot) @ S(-z if flip else z, z) @ T(-W / 2, -H) @ T(p.x, p.y) @ S(1 / k, 1 / k))
def spot(X, Y, x, y, r): return np.exp(-((X - x) / r) ** 2 - ((Y - y) / r) ** 2)
