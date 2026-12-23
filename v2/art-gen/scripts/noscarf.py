"""The loose end of the scarf is a separate thing in the game, so the frames get rid of it: the jacket under it is painted, only where the scarf was.
python noscarf.py jobs <raw>  > jobs.json     crops go to <raw>/ns-in      python noscarf.py join <raw>   ->  <raw>/ns/<frame>.png (RGBA)"""
import json, os, sys
import cv2, numpy as np
from PIL import Image
from hopjoin import cut
PICK = {"01": "base/hop", "04": "hop2/04", "05": "hop3/05", "06": "hop2/08", "07": "hop2/07", "08": "hop/10", "12": "hop/12"}
WHOLE = {"09": "run/land-10"}   # painted without the loose end from the start
CW, CH = 320, 416
P = ("Edit this drawing, a part of a picture of a girl. Take away the hanging end of the rust-red knitted scarf below the neck. Only the thick knitted ring of the scarf round the neck stays, a closed ring without any loose end. "
     "Where the hanging end was, there is now the closed front of her ochre-yellow cotton jacket with a straight row of small brown buttons, soft folds, the ribbed hem of the jacket at the waist and the dark-green trousers under it. The brown bag strap, the arms, the pockets and everything else stay exactly as they are. Same pencil lines, same gouache colours.")
def red(f):
    q = cv2.medianBlur(f[..., :3], 7).astype(np.int16); r, g, b = q[..., 0], q[..., 1], q[..., 2]; a = f[..., 3] > 100 if f.shape[2] == 4 else True
    m = (((r - g) > .385 * r) & (g - b < 36) & (r > 78) & (r < 215)) & a; m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
def hanging(f):
    """the end in front: red, below the ring, right of the strap"""
    m = red(f); h, w = m.shape; m[:300] = 0; m[660:] = 0; m[:, :400] = 0; m[:, 620:] = 0; n, l, st, _ = cv2.connectedComponentsWithStats(m)
    return (l == 1 + st[1:, 4].argmax()).astype(np.uint8)
def box(m): y, x = np.where(m); cx = int(np.median(x)); x0 = int(np.clip(cx - CW / 2, 0, m.shape[1] - CW)); return x0, 262
if __name__ == "__main__":
    c, raw = sys.argv[1:3]; jobs = []; os.makedirs(f"{raw}/ns-in", exist_ok=True); os.makedirs(f"{raw}/ns", exist_ok=True)
    for k, s in PICK.items():
        src = f"{raw}/{s}.png"
        if not os.path.exists(src): continue
        im = Image.open(src).convert("RGB"); f = np.array(im); m = hanging(cut(src)); x0, y0 = box(m)
        if c == "jobs":
            p = f"{raw}/ns-in/{k}.png"; im.crop((x0, y0, x0 + CW, y0 + CH)).resize((CW * 2, CH * 2), Image.LANCZOS).save(p); jobs.append(dict(id=k, prompt=P, w=CW * 2, h=CH * 2, seed=61, ref=[os.path.abspath(p)]))
        elif os.path.exists(f"{raw}/ns-raw/{k}.png"):
            n = np.array(Image.open(f"{raw}/ns-raw/{k}.png").convert("RGB").resize((CW, CH), Image.LANCZOS)).astype(np.float32); o = f[y0:y0 + CH, x0:x0 + CW].astype(np.float32); mm = m[y0:y0 + CH, x0:x0 + CW]
            z = cv2.dilate(mm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))); far = cv2.dilate(z, np.ones((25, 25), np.uint8)) == 0
            n += np.median((o - n)[far & (o.max(2) - o.min(2) > 30)], 0); a = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 2.5)[..., None]; g = f.copy(); g[y0:y0 + CH, x0:x0 + CW] = np.clip(o * (1 - a) + n * a, 0, 255); Image.fromarray(g).save(f"{raw}/ns/{k}.png")
    if c == "join":
        for k, p in WHOLE.items():
            if os.path.exists(f"{raw}/{p}.png"): Image.open(f"{raw}/{p}.png").convert("RGB").save(f"{raw}/ns/{k}.png")
    if c == "jobs": print(json.dumps(jobs, indent=1))
