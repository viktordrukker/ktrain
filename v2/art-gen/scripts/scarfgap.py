"""No hole between the scarf and the jacket: python scarfgap.py [--fix] frames.webp…     looks down every column: scarf, then see-through, then jacket within 45 points; such a hole gets jacket cloth"""
import json, os, sys
import cv2, numpy as np
from PIL import Image
fix = "--fix" in sys.argv
def holes(q, knot):
    al = q[..., 3].astype(np.int16); m = cv2.medianBlur(q[..., :3], 5).astype(np.int16); H, W = al.shape; solid = al > 225; red = solid & (m[..., 0] - m[..., 1] > 48) & (m[..., 1] < 112) & (m[..., 0] > 95); ys = np.where(red.sum(1) > 60)[0]; z = np.zeros((H, W), np.uint8)
    if not len(ys): return z
    top = ys.min(); big = cv2.morphologyEx(red.astype(np.uint8), cv2.MORPH_OPEN, np.ones((13, 13), np.uint8)); big[top + 150:] = 0
    for x in np.where(big.any(0))[0]:
        if not knot[0] - 68 <= x <= knot[0] + 82: continue
        b = int(np.where(big[:, x])[0].max()); c = solid[b:b + 70, x]; g = np.where(~c)[0]
        if not len(g) or g[0] > 22: continue
        a = g[0]; n = np.where(c[a:])[0]
        if len(n) and n[0] <= 45: z[b + a:b + a + n[0], x] = 1
    z = cv2.morphologyEx(z, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(z); return np.isin(l, [i for i in range(1, n) if st[i, 4] > 12]).astype(np.uint8)
if __name__ == "__main__":
    for p in [a for a in sys.argv[1:] if a != "--fix"]:
        q = np.array(Image.open(p).convert("RGBA")); J = json.load(open(f"{os.path.dirname(p)}/points.json")).get(os.path.basename(p)[:-5], {}); knot = J.get("knot")
        if not knot: continue
        v = cv2.medianBlur(q[..., :3], 3).astype(np.int16); w = ((v.max(2) - v.min(2) < 20) & (v.min(2) > 165) & (q[..., 3] > 200)).astype(np.uint8); w[:knot[1] + 45] = 0; w[J["hip"][1] + 40:] = 0; w = cv2.morphologyEx(w, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(w); w = np.isin(l, [i for i in range(1, n) if st[i, 4] > 90]).astype(np.uint8)
        if os.path.basename(p)[:-5] not in ("give", "give-blink", "wind-2"): w[:] = 0      # elsewhere the pale spots are her own hands
        if w.any():
            y, x = np.where(w); print(p.split("aya/")[-1], "WALL", int(w.sum()), "x", x.min(), x.max(), "y", y.min(), y.max())
            if fix: g = (v.max(2) - v.min(2) < 30) & (v.min(2) > 120); w = cv2.dilate(w, np.ones((7, 7), np.uint8)) * g; q[..., 3] = (q[..., 3] * (1 - cv2.GaussianBlur(w.astype(np.float32), (0, 0), .6))).astype(np.uint8); q[q[..., 3] == 0] = 0; Image.fromarray(q).save(p, quality=92, method=6, exact=True)
        z = holes(q, knot)
        if not z.any(): continue
        y, x = np.where(z); print(p.split("aya/")[-1], "hole", int(z.sum()), "x", x.min(), x.max(), "y", y.min(), y.max())
        if not fix: continue
        near = cv2.dilate(z, np.ones((41, 41), np.uint8)) > 0; c = q[..., :3].astype(np.int16); och = near & (q[..., 3] > 250) & (c[..., 0] - c[..., 2] > 70) & (c[..., 1] - c[..., 2] > 40) & (c[..., 0] > 150); col = np.median(c[och], 0) if och.sum() > 30 else np.array((200, 148, 70)); d = np.zeros(z.shape, np.float32)
        for xx in np.unique(x): yy = y[x == xx]; d[yy, xx] = np.clip((yy - yy.min()) / 16, 0, 1)
        rng = np.random.default_rng(1); grain = cv2.GaussianBlur(rng.normal(0, 14, z.shape).astype(np.float32), (0, 0), 1.2); cloth = col * (.72 + .24 * d[..., None]) + grain[..., None]; e = cv2.GaussianBlur(cv2.dilate(z, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8)[..., None]; A = q[..., 3:] / 255.; e = np.maximum(z[..., None], e * (cv2.dilate(z, np.ones((5, 5), np.uint8))[..., None])) * (1 - A * (1 - 0)); t = A + e; rgb = (c * A + cloth * e) / np.maximum(t, .01); q = np.dstack([rgb, t * 255]).clip(0, 255).round().astype(np.uint8); q[q[..., 3] == 0] = 0; Image.fromarray(q).save(p, quality=92, method=6, exact=True)
