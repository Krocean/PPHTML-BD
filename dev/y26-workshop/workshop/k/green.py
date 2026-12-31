"""1월 과자 속을 피스타치오 초록으로: 다 그린 빛(film/p02-light.npz) 위에서 여러 세기를 견준다.  P k/green.py out.jpg """
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'; sys.path[:0] = [Y + 'scenes/p02', Y + 'scenes', Y + 'k', Y + 'assets', Y + 'tools']
import numpy as np, cv2, bpy, time, k26 as K, p02 as M
t0 = time.time(); K.start(1280, 720, 1, threads=2, **M.START); S = M.build(); S['page'] = M; M.pose(S, 0.); bpy.context.view_layer.update(); print('build', round(time.time() - t0, 1))
z = np.load(Y + 'film/p02-light.npz'); L = {'rgb': cv2.resize(np.minimum(z['rgb'], 6e4).astype(np.float32), (1280, 720), interpolation=cv2.INTER_AREA), 'z': z['z'][::2, ::2], 'a': z['a'][::2, ::2], 'sec': 0.}
V = [('a', {}), ('b edge .80-.88', dict(edge=(.80, .88))), ('c front 0', dict(front=0.)), ('d front -.15', dict(front=-.15))]; O = []; base = dict(M.RIPE)
W3 = K.where(L['z'])
for n, k in V:
    M.RIPE.clear(); M.RIPE.update(base); M.RIPE.update(k); im = K.finish(M.post(S, dict(L), 0.).astype(np.float32), **M.LOOK); im = (np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy() if im.shape[2] == 3 else im; cv2.putText(im, n, (12, 30), 0, .9, (0, 0, 255), 2); O.append(im); print(n, round(time.time() - t0, 1), flush=True)
C = [o[90:450, 640:1180] for o in O]; [cv2.putText(c, n[0], (10, 340), 0, 1., (0, 0, 255), 2) for c, n in zip(C, V)]; cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(C[i:i + 2], 1) for i in range(0, len(C), 2)]), [1, 92])
I = np.linalg.inv(np.array(S['zeroA'].matrix_world)).astype(np.float32); q = W3 @ I[:3, :3].T + I[:3, 3]; d = np.hypot(q[..., 0], q[..., 2]); [print(n, (x, y), 'd', round(float(d[y, x]), 3), 'y', round(float(q[y, x, 1]), 3), 'g/r', round(float(L['rgb'][y, x, 1] / L['rgb'][y, x, 0]), 2)) for n, x, y in (('rim top', 1000, 125), ('rim top2', 1040, 140), ('fill top', 960, 135), ('fill left', 660, 372), ('fill mid', 860, 372), ('shell right', 1150, 372), ('fill right', 1100, 372), ('fill bottom', 860, 580))]
r = L['rgb']; c = np.s_[200:560, 720:1080]; q = r[c].reshape(-1, 3); gr = q[:, 1] / q[:, 0]; print('g/r', np.percentile(gr, [5, 25, 50, 75, 95]).round(3), 'b/r', np.percentile(q[:, 2] / q[:, 0], [5, 25, 50, 75, 95]).round(3))
