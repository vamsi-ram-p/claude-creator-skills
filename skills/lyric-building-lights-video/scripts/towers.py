"""Suggest equalizer bars for a dark/lit painting pair: one bar per tower.

Usage: python3 towers.py dark.png lit.png [min_area] > bars.json
Finds lit windows, splits them into towers at empty gaps in their x positions, and
prints a 'bars' list (x range per tower, band low->high from left to right, rainbow
colours). The widest/nearest tower becomes the gold vocal bar. Also writes
towers_check.jpg with each tower's windows marked, to check by eye.
"""
import sys, json, cv2, numpy as np
from PIL import Image

W, H = 1080, 1920
def load(p):
    return cv2.resize(cv2.cvtColor(np.array(Image.open(p).convert('RGB')), cv2.COLOR_RGB2BGR), (W, H))
D, L = load(sys.argv[1]), load(sys.argv[2])
mina = int(sys.argv[3]) if len(sys.argv) > 3 else 80
br = L.astype(np.int16).sum(2) - D.astype(np.int16).sum(2)
warm = L[:, :, 2].astype(np.int16) - L[:, :, 0].astype(np.int16)
core = cv2.morphologyEx(((br > 90) & (warm > 25)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(core)
c = cen[1:][st[1:, 4] >= mina]
hist, edges = np.histogram(c[:, 0], bins=54, range=(0, W))
runs, s = [], None
for i, v in enumerate(list(hist) + [0]):
    if v > 1 and s is None: s = i
    if v <= 1 and s is not None:
        if i - s >= 2: runs.append((s, i))
        s = None
RAIN = [(70, 220, 255), (90, 140, 255), (170, 110, 255), (255, 70, 200), (255, 90, 130), (255, 70, 70),
        (255, 130, 230), (150, 255, 110), (60, 255, 200)]
# widen each tower to the middle of the gaps around it
bounds = [0] + [(runs[i][1] + runs[i + 1][0]) // 2 for i in range(len(runs) - 1)] + [54]
runs = [(bounds[i], bounds[i + 1]) for i in range(len(runs))]
# vocal bar: the nearest tall tower (most windows in the lower part of the frame)
low = [int(((c[:, 0] >= edges[a]) & (c[:, 0] < edges[b]) & (c[:, 1] > 0.55 * H)).sum()) for a, b in runs]
voc = int(np.argmax(low))
bars, k = [], 0
music = [i for i in range(len(runs)) if i != voc]
for i, (a, b) in enumerate(runs):
    x = [round(edges[a] / W, 3), round(edges[b] / W, 3)]
    if i == voc:
        bars.append({'x': x, 'y': [0, 0.88], 'src': 'vocal', 'rgb': [255, 215, 120]})
    else:
        j = music.index(i)
        bars.append({'x': x, 'y': [0, 0.88], 'src': 'band', 'band': round(0.5 + 14 * j / max(len(music) - 1, 1), 1),
                     'rgb': list(RAIN[j % len(RAIN)])})
vis = D.copy()
for bi, b in enumerate(bars):
    col = tuple(int(v) for v in b['rgb'][::-1])
    for x, y in c:
        if b['x'][0] * W <= x < b['x'][1] * W: cv2.circle(vis, (int(x), int(y)), 6, col, -1)
cv2.imwrite('towers_check.jpg', cv2.resize(vis, (405, 720)))
print(json.dumps(bars, indent=1))
