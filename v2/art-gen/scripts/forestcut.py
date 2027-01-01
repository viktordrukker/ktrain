"""Takes painted forest things off their flat lilac wall, with soft clean edges, and prepares files for the game."""
import cv2, numpy as np
from PIL import Image

def wall_of(f):
    """the wall is not perfectly even: its colour at every place, spread from the places where it is surely seen"""
    s = cv2.GaussianBlur(f, (0, 0), 1.2).astype(np.float32); R, G, B = (s[..., i] for i in range(3))
    lil = (B > G + 30) & (B > R + 14) & (R > G - 6) & (s.mean(2) > 150); base = np.median(s[lil], 0)   # the painter mixes the lilac a little differently every time
    sure = cv2.erode((lil & (np.abs(s - base).max(2) < 32)).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32)
    q = lambda a: cv2.GaussianBlur(cv2.resize(a, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), 5)
    num, den = q(s * sure[..., None]), q(sure); w = cv2.resize((num + base * .002) / (den[..., None] + .002), f.shape[1::-1], interpolation=cv2.INTER_LINEAR); return w, s

def matte(f, t=13, hole=40, solid=None, keep=.02, reach=41, green=False, loose=False):
    """f: RGB array -> RGBA. hole: smallest closed gap that counts as wall; keep: parts smaller than this share of the biggest are dropped"""
    B, s = wall_of(f); d = np.abs(s - B).max(2); cand = ((d < t) | (s[..., 2] - s[..., 1] > .8 * (B[..., 2] - B[..., 1])) & (d < 2.2 * t)).astype(np.uint8)
    if loose: cand |= ((s[..., 2] > s[..., 1] + 12) & (s[..., 2] > s[..., 0] + 4) & (s.mean(2) > 165) | (s.mean(2) > 196) & (s[..., 1] < (s[..., 0] + s[..., 2]) / 2 - 3) & (s[..., 2] > s[..., 0] - 26)).astype(np.uint8)   # an uneven wall, where the painting itself has nothing light and bluish
    n, l, st, _ = cv2.connectedComponentsWithStats(cand, connectivity=4); ok = st[:, 4] >= hole; ok[0] = False; bg = ok[l]
    # a shadow on the wall is the wall in a darker tone
    q = s / np.maximum(s[..., 2:], 1); w = B / B[..., 2:]; dark = (np.abs(q - w).max(2) < .07) & (s[..., 2] > .55 * B[..., 2]) & (cv2.erode(cv2.dilate((np.abs(q - w).max(2) < .07).astype(np.uint8), np.ones((3, 3))), np.ones((7, 7))) > 0)
    n, l, st, _ = cv2.connectedComponentsWithStats((bg | dark).astype(np.uint8), connectivity=4); near = np.unique(l[bg]); bg = np.isin(l, near[near > 0])
    n, l, st, _ = cv2.connectedComponentsWithStats((np.abs(q - w).max(2) < .05).astype(np.uint8) * (s[..., 2] > .5 * B[..., 2]), connectivity=4); ok = st[:, 4] >= 50; ok[0] = False; bg |= ok[l]
    if solid is not None: bg &= ~solid
    fg = (~bg).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(fg); big = st[1:, 4].max(); ok = st[:, 4] > keep * big; ok[0] = False; fg = ok[l]
    F0 = f.astype(np.float32); D = np.linalg.norm(F0 - B, axis=2); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    top = cv2.dilate(D, k); a = np.clip((D - 5) / np.maximum(top * .92 - 5, 12), 0, 1); inner = cv2.erode(fg.astype(np.uint8), k) > 0; near = cv2.dilate(fg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    a[inner] = 1; a[~near] = 0
    # the wall seen in narrow gaps between blades and leaves: nothing in the forest is bluer than it is green, except the wall
    blue = (F0[..., 2] - F0[..., 1]) / np.maximum(B[..., 2] - B[..., 1], 20); zone = cv2.dilate(bg.astype(np.uint8), np.ones((reach, reach), np.uint8)) > 0
    if green:   # light leaves and blades are much yellower than the wall, so even a neutral grey is half wall
        luma = np.clip((F0.mean(2) - 105) / 40, 0, 1); blue = blue + luma * (blue > -.45) * .38
    a = np.where(zone, np.minimum(a, 1 - np.clip((blue - .22) / .38, 0, 1)), a)
    if solid is not None: a[cv2.erode(solid.astype(np.uint8), k) > 0] = 1
    A = a[..., None]; rgb = np.clip((F0 - B * (1 - A)) / np.maximum(A, .12), 0, 255)
    # what is almost gone takes the colour of its neighbours, so that no lilac rim can appear when the game scales the picture
    w = (a > .6).astype(np.float32); edge = 0
    if green: gb = rgb[..., 1] - rgb[..., 2]; w *= gb > 22; edge = np.clip((26 - gb) / 14, 0, 1) * np.clip((rgb.mean(2) - 95) / 30, 0, 1) * (cv2.dilate(bg.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0)
    m = cv2.GaussianBlur(w, (0, 0), 3); fill = cv2.GaussianBlur(rgb * w[..., None], (0, 0), 3) / np.maximum(m[..., None], 1e-3); weak = np.maximum(np.clip((.6 - a) / .4, 0, 1), edge)[..., None] * (m[..., None] > .01)
    rgb = rgb * (1 - weak) + fill * weak; over = np.clip(rgb[..., 2] - np.maximum(rgb[..., 1], rgb[..., 0]) , 0, None) * (zone & (blue > .1 + .38 * green)); rgb[..., 2] -= over; return np.dstack([rgb, a * 255]).round().clip(0, 255).astype(np.uint8)

def trim(p, pad=8):
    ys, xs = np.where(p[..., 3] > 8); return p[max(0, ys.min() - pad):ys.max() + pad + 1, max(0, xs.min() - pad):xs.max() + pad + 1]

def resize(p, w, h):
    q = p.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA if w < p.shape[1] else cv2.INTER_LANCZOS4)
    q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return q.round().clip(0, 255).astype(np.uint8)

def on(p, col):
    a = p[..., 3:] / 255.; return (p[..., :3] * a + np.array(col) * (1 - a)).astype(np.uint8)
