"""The sitting kitten closes its eyes: python kittenblink.py <dir with blink.webp from kittenfinal.py> <forest/kitten>     only the eyes change, nothing else moves"""
import json, sys
import cv2, numpy as np
from PIL import Image
a, b = (np.array(Image.open(p).convert("RGBA")).astype(np.float32) for p in (f"{sys.argv[2]}/sit.webp", f"{sys.argv[1]}/blink.webp")); m = np.zeros(a.shape[:2], np.uint8); cv2.ellipse(m, (614, 313), (34, 30), 0, 0, 360, 255, -1); cv2.ellipse(m, (670, 302), (13, 22), 0, 0, 360, 255, -1); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3)[..., None]
ring = (m[..., 0] > .05) & (m[..., 0] < .4) & (a[..., 3] > 250) & (b[..., 3] > 250); b[..., :3] += np.median(a[ring, :3] - b[ring, :3], 0); o = a.copy(); o[..., :3] = a[..., :3] * (1 - m) + b[..., :3].clip(0, 255) * m; o = o.round().astype(np.uint8); o[o[..., 3] == 0] = 0; Image.fromarray(o).save(f"{sys.argv[2]}/blink.webp", quality=92, method=6, exact=True)
f = f"{sys.argv[2]}/points.json"; D = json.load(open(f)); D["blink"] = D["sit"]; json.dump(D, open(f, "w"), indent=1)
