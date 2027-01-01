"""Pink toes of a painted frog get the skin colour of its legs. python beasttoes.py <raw.png> <from y>"""
import sys
import numpy as np, cv2
f, y0 = sys.argv[1], int(sys.argv[2]); a = cv2.imread(f); l = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(float)
b, g, r = [a[..., i].astype(int) for i in range(3)]; m = ((r > g + 14) & (r > b - 4) & (l[..., 0] > 95)).astype(np.uint8); m[:y0] = 0
m = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8)[..., None]
t = l.copy(); t[..., 0] = np.clip(t[..., 0] * 1.04, 0, 255); t[..., 1] = 116; t[..., 2] = 146
cv2.imwrite(f, cv2.cvtColor(np.clip(l * (1 - m) + t * m, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR))
