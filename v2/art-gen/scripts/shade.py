"""Takes away the pencil shadow the painter puts under the boots."""
import cv2, numpy as np
def peel(q, top, skin=False):
    """the pencil shadow is light grey and touches the air; the ink round the boots stops us"""
    v = q[..., :3].astype(np.int16); low = np.arange(q.shape[0])[:, None] > top; air = (q[..., 3] < 40); grey = low & ~air & ((not skin) | (v[..., 0] - v[..., 2] < 9)) & (v.max(2) - v.min(2) < 34) & (v.mean(2) > 84); n, l = cv2.connectedComponents((grey | (air & low)).astype(np.uint8), connectivity=4); big = np.unique(l[air & low]); gone = np.isin(l, big[big > 0]) & low
    body = cv2.morphologyEx(((q[..., 3] > 40) & ~gone).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); keep = cv2.GaussianBlur(body.astype(np.float32), (0, 0), .8); q = q.copy(); q[..., 3] = np.where(low, np.minimum(q[..., 3], keep * 255), q[..., 3]).astype(np.uint8); return q
