"""ink3.py : the grooves of '다시 일어났다' on the picture of page 3, and in which order they are drawn. The place comes out of scenes/p03/p03.py (WORD, words): the same mapping, asked for every point of the screen.
-> deck/media/p03-ink.webp (left half: how deep in the groove, right half: when the light comes by), and the numbers for pages/p03.js"""
import cv2, numpy as np, json, sys
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'; BOX = (926, 238, 1280, 522); S = 2   # box on the screen; points per px
A = cv2.imread(Y + 'scenes/p03/words.png', 0); H_, W_ = A.shape
sys.path.insert(0, Y + 'scenes/p03'); from redraw import IL, NA; HALF = lambda L: [[(x / 2, y / 2) for x, y in p] for p, _, _ in L]
# the strokes, in the order of the hand, in the half picture (952 x 551)
ST = [[(383, 66), (430, 62), (484, 58)], [(398, 72), (394, 105), (398, 135), (416, 156), (455, 146), (502, 124)], [(562, 8), (552, 80), (543, 214)], [(545, 102), (590, 92), (627, 82)],      # 다
      [(735, 28), (722, 90), (700, 150), (674, 215)], [(722, 92), (758, 122), (794, 145)], [(858, 4), (848, 100), (840, 212)],                                                                 # 시
      *HALF(IL),   # 일 (scenes/p03/redraw.py)
      [(248, 328), (226, 385), (240, 425), (268, 436), (305, 412), (322, 375), (290, 345), (248, 328)], [(326, 385), (365, 370), (402, 346)], [(420, 285), (408, 390), (400, 500)],              # 어
      *HALF(NA),   # 났
      [(728, 348), (775, 342), (820, 340)], [(748, 355), (740, 392), (752, 432), (790, 420), (836, 400)], [(890, 294), (880, 390), (870, 486)], [(876, 384), (915, 374), (950, 362)]]          # 다
LET = [4, 3, len(IL), 3, len(NA), 4]
# every point of every stroke: place (in words.png) and when
pts, when, who = [], [], []; t = 0.; li = 0; left = LET[0]
for st in ST:
    p = np.array(st, float) * 2; seg = np.hypot(*(np.diff(p, axis=0).T)); L = seg.sum(); c = np.r_[0, np.cumsum(seg)]; q = np.arange(0, L, 4.); pts.append(np.stack([np.interp(q, c, p[:, 0]), np.interp(q, c, p[:, 1])], 1)); when.append(t + q); who += [li] * len(q); t += L + 40; left -= 1
    if not left and li < 5: li += 1; left = LET[li]
P = np.concatenate(pts); T = np.concatenate(when) / t; who = np.array(who)
# the screen -> words.png (as words() does it)
(x0, t0), (x1, t1), (_, b1), (_, b0) = ((950, 376), (1256, 262), (1256, 498), (950, 500)); g = (b0 - t0) / (b1 - t1)
def back(px, py):
    e = (px - x0) / (x1 - x0); top, bot = t0 + (t1 - t0) * e, b0 + (b1 - b0) * e; return (.62 * e + .38 * e / (g + (1 - g) * np.maximum(e, 0))) * W_, (py - top) / np.maximum(bot - top, 1.) * H_
def forth(u, v):
    e = np.linspace(-.1, 1.1, 4001); U = (.62 * e + .38 * e / (g + (1 - g) * np.maximum(e, 0))) * W_; e = np.interp(u, U, e); top, bot = t0 + (t1 - t0) * e, b0 + (b1 - b0) * e; return x0 + (x1 - x0) * e, top + (bot - top) * v / H_
w, h = (BOX[2] - BOX[0]) * S, (BOX[3] - BOX[1]) * S; X, Yy = np.meshgrid(BOX[0] + (np.arange(w) + .5) / S, BOX[1] + (np.arange(h) + .5) / S); u, v = back(X, Yy); e = (X - x0) / (x1 - x0); ok = (e > -.12) & (e < 1.12)
m = np.where(ok, cv2.remap(cv2.GaussianBlur(A, (0, 0), 3.), u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0), 0).astype(np.float32) / 255
from scipy.spatial import cKDTree
d, i = cKDTree(P).query(np.stack([u.ravel(), v.ravel()], 1)); order = T[i].reshape(h, w).astype(np.float32); order = cv2.GaussianBlur(order, (0, 0), 1.5)
cv2.imwrite(Y + 'deck/.build/ink3-mask.png', (m * 255).astype(np.uint8)); cv2.imwrite(Y + 'deck/.build/ink3-order.png', (order * 255).astype(np.uint8)); np.savez_compressed(Y + 'deck/.build/ink3.npz', m=m, order=order)
at = []
for k in range(6):
    q = P[who == k]; c = (q.min(0) + q.max(0)) / 2; x, y = forth(*c); at.append([round(float(x), 1), round(float(y), 1)])
path = [[round(float(z), 1) for z in forth(*P[np.argmin(np.abs(T - s))])] for s in np.linspace(0, T.max(), 24)]
print('letters', json.dumps(at)); print('path', json.dumps(path)); print('ends', [round(float(T[who == k].max()), 3) for k in range(6)])
