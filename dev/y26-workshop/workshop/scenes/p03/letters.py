"""눈벽에 새긴 '다시 일어났다' 의 지도: 웹에서 불씨가 획을 따라 지나갈 때 쓴다.
  film/p03-letters.png (2560x1440)  R = 골 안(가장자리는 부드럽게), G = 획의 차례(첫 글자 첫 획 0 -> 마지막 획 끝 255), B = 0
  film/p03-letters.json             글자 여섯의 가운데(1280x720 좌표)
쉬는 그림(p03.pose(S, 0))과 같은 벽, 같은 카메라로 비춘다."""
import sys, os, json, math; H = os.path.dirname(os.path.abspath(__file__)); Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', H]
import numpy as np, cv2, bpy, k26 as K, p03 as B
# ---------------------------------------------------------------- 획: words.png 의 화소 자리로 적은 붓길(쓰는 차례, 흐르는 방향)
DA = [[(772, 124), (870, 122), (962, 118)], [(824, 140), (815, 215), (808, 280), (838, 312), (915, 290), (1000, 243)], [(1122, 14), (1105, 140), (1086, 280), (1082, 428)], [(1108, 208), (1185, 196), (1252, 166)]]
SI = [[(1458, 48), (1440, 130), (1400, 245), (1352, 428)], [(1440, 200), (1500, 240), (1585, 292)], [(1720, 8), (1696, 200), (1682, 424)]]
import redraw as RD; IL = [[tuple(q) for q in RD.smooth(p)] for p, _, _ in RD.IL]; NA = [[tuple(q) for q in RD.smooth(p)] for p, _, _ in RD.NA]                       # '일' 과 '났' 은 redraw.py 의 새 획
EO = [[(492, 656), (478, 720), (460, 815), (490, 868), (548, 858), (612, 790), (618, 740), (590, 694), (520, 690)], [(660, 746), (714, 772), (806, 690)], [(840, 572), (826, 750), (806, 900), (800, 1004)]]
D2 = [[((x - 762) / 1.10 + 1452, (y - 103) / 1.10 + 670) for x, y in s] for s in DA]
NAME = '다시일어났다'; LET = [DA, SI, IL, EO, NA, D2]
P, G, WHO = [], [], []; run = 0.
for i, L in enumerate(LET):
    for s in L:
        s = np.array(s, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]; q = np.arange(0, d[-1], 3.); P.append(np.stack([np.interp(q, d, s[:, 0]), np.interp(q, d, s[:, 1])], 1)); G.append(run + q); WHO.append(np.full(len(q), i)); run += d[-1] + 14
P, G, WHO = np.concatenate(P), np.concatenate(G) / (run - 14), np.concatenate(WHO)
def order(u, v):
    """words.png 의 자리 -> 차례(0..1), 몇째 글자. 가장 가까운 붓길의 점들을 거리로 섞어 매끈하게"""
    from scipy.spatial import cKDTree
    d, k = cKDTree(P).query(np.stack([u, v], -1), k=6); near = np.abs(G[k] - G[k[:, :1]]) < .02; w = near / (d + 4.) ** 2; return (w * G[k]).sum(1) / w.sum(1), WHO[k[:, 0]], d[:, 0]
def finish(R, C, w, h):
    """파인 정도(R)와 글자 자리(C) -> 지도. 눈에 보이는 골은 비탈까지라서 3할만 파여도 골 안으로 친다"""
    H_, W_ = R.shape; on = (R > .003) & (C[..., 0] > .2); U, V = (C[..., 0][on] - 1) * w, (C[..., 1][on] - 1) * h; k, who, d = order(U, V); r = B.ss(.04, .34, cv2.GaussianBlur(R.astype(np.float32), (0, 0), .6)); g_ = np.zeros((H_, W_), np.float32); g_[on] = k; full = np.full((H_, W_), -1); full[on] = who; m = on & (r > .5); lo, hi = np.quantile(g_[m], (.0005, .9995)); g_ = np.clip((g_ - lo) / (hi - lo), 0, 1)
    _, lab = cv2.distanceTransformWithLabels((~on).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); near = np.zeros(lab.max() + 1, np.float32); near[lab[on]] = g_[on]; far = cv2.dilate(on.astype(np.uint8), np.ones((49, 49), np.uint8)) > 0; g_ = np.where(far, near[lab], 0)      # 골 밖 24화소까지 차례를 번지게 해, 가장자리를 섞어 읽어도 앞당겨 켜지지 않는다
    im = np.zeros((H_, W_, 3), np.uint8); im[..., 2] = np.round(r * 255 * on); im[..., 1] = np.round(g_ * 255); f = Y + '/film/p03-letters'; cv2.imwrite(f + '.png', im); out = []
    for i, c in enumerate(NAME):
        a = (full == i) & (r > .5); n, lb, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8)); a = np.isin(lb, [j for j in range(1, n) if st[j, 4] > 40]); ys, xs = np.where(a); q = im[..., 1][a]; b = [round(float(z) / 2, 1) for z in (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)]; out.append(dict(글자=c, x=round((b[0] + b[2]) / 2, 1), y=round((b[1] + b[3]) / 2, 1), 상자=b, 차례=[int(np.quantile(q, .005)), int(np.quantile(q, .995))]))
    json.dump(dict(크기=[1280, 720], 가운데=[[q['x'], q['y']] for q in out], 글자들=out), open(f + '.json', 'w'), ensure_ascii=False, indent=1); [print(q) for q in out]; print('붓길에서 가장 먼 골의 자리', round(float(np.quantile(d[r[on] > .5], .999)), 1), 'px (words.png), 골의 화소', int(m.sum()))
if __name__ == '__main__':
    W_, H_ = 2560, 1440; K._room.done = 1; K.start(W_, H_, 16, threads=2, denoise=False, bounces=0); B.pose_cam()
    # 벽에서 글자 언저리만 떼어 온다(p03.wall 이 둔 것을 읽어 같은 셈으로 점을 놓는다. 전체 벽은 메모리를 너무 먹는다)
    z = np.load(H + '/cache/wall.npz'); import hashlib, inspect; key = hashlib.md5((inspect.getsource(B.wall) + inspect.getsource(B.tracks) + inspect.getsource(B.words) + inspect.getsource(B.rows) + repr((B.R, B.YT, B.END, B.STAND, B.WORD))).encode()).hexdigest(); assert str(z['key']) == key, '벽이 바뀌었다. p03 을 한 번 세운 뒤 다시'
    nt = 1300; th = np.linspace(np.pi, 2 * np.pi, nt); y = B.rows(); I = np.where((y > 7.2) & (y < 22))[0]; J = np.where((th - 1.5 * np.pi) * B.R > .4)[0]; c = np.ix_(I, J); hh, wd = z['h'][c], z['wd'][c].astype('f4'); a = (th[J] - 1.5 * np.pi) * B.R; a, yy = np.broadcast_arrays(a[None], y[I][:, None]); r = B.R - hh; T = th[J][None]; V = np.stack([r * np.cos(T), yy, r * np.sin(T) + B.LIP * B.ss(1.2, 0, np.pi / 2 * B.R - np.abs(a))], -1)
    # 벽의 점마다 words.png 의 어느 자리인가 (p03.words 와 같은 셈)
    A = cv2.imread(H + '/words.png', 0); h, w = A.shape; px = 640 + B.F * B.R * np.cos(T) / yy; py = B.HOR - B.F * (B.R * np.sin(T) - B.EYE) / yy; (x0, t0), (x1, t1), (_, b1), (_, b0) = B.WORD['quad']; e = (px - x0) / (x1 - x0); top, bot = t0 + (t1 - t0) * e, b0 + (b1 - b0) * e; ok = (a > .5) & (e > -.3) & (e < 1.2); g = (b0 - t0) / (b1 - t1)
    u = np.where(ok, .62 * e + .38 * e / (g + (1 - g) * np.maximum(e, 0)), 0.); v = np.where(ok, (py - top) / np.maximum(bot - top, 1.), 0.); o = K.mesh('wall', V.reshape(-1, 3), B.strip(len(J), len(I)), None, attrs=dict(word=wd.ravel(), uvw=np.stack([np.clip(u, -.3, 1.3) + 1, np.clip(v, -.5, 1.5) + 1, 0 * u], -1).astype('f4').reshape(-1, 3)))
    def mat(vec): n_ = K.N('map'); s = n_('Attribute', attribute_name=vec); return n_.out(n_('Emission', Color=s.outputs['Color' if vec == 'uvw' else 'Fac'], Strength=1.))
    s = bpy.context.scene; s.render.image_settings.color_depth = '32'; s.view_layers[0].use_pass_z = False; s.cycles.max_bounces = 0; s.render.use_border = True; s.render.use_crop_to_border = False; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = .70, 1., .22, .70
    o.data.materials.clear(); o.data.materials.append(mat('word')); R = np.clip(K.shoot()['rgb'][..., 0], 0, 1); s.cycles.samples = 4; o.data.materials[0] = mat('uvw'); s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; C = K.shoot()['rgb']
    np.savez_compressed('/dev/shm/snow/letters_raw.npz', R=R[500:1060, 1800:].astype('f4'), C=C[500:1060, 1800:, :2].astype('f4')); finish(R, C, w, h)
