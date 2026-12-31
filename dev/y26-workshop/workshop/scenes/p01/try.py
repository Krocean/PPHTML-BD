"""첫 장 구도 시험: 한 번 세우고 여러 카메라로 작게 찍는다.  P try.py a,b [폭] [표본]"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p01']
import k26 as K, p01 as P, bpy, numpy as np, time, os
V = dict(a=(dict(), None, 0.), b=(dict(), .30, 0.), d=(dict(), None, 3.02), e=(dict(), None, 1.03), f=(dict(), None, 4.5), g=(dict(loc=(-2.0, -25.6, 1.0), look=(-.4, 0, 5.75), lens=24.2), None, 0.))
W = int(sys.argv[2]) if len(sys.argv) > 2 else 640; N = int(sys.argv[3]) if len(sys.argv) > 3 else 10; K.start(W, W * 9 // 16, N, threads=3, **P.START); S = P.build(); CAM = dict(P.CAM); U = P.U0; print('ok', flush=True)
for n in sys.argv[1].split(','):
    c, u, t = V[n]; P.CAM.update({**CAM, **c}); P.U0 = u or U; t0 = time.time(); P.pose(S, t); bpy.context.view_layer.update(); L = K.shoot(); np.savez(f'/dev/shm/p01-{n}.npz', rgb=L['rgb'].astype(np.float16), z=L['z']); rgb = P.post(S, L, t); K.save(K.finish(rgb.astype(np.float32), **P.LOOK), f'look/p01-try-{n}.jpg', 92); q = K.px(P.rim(S))[0]; print(n, 'circle', [round(float(v), 1) for v in K.circle_fit(q)], '나', np.round(K.px(np.array([P.ME, [P.ME[0], P.ME[1], 1.85]]))[0]).tolist(), f'{time.time() - t0:.0f}s', flush=True)
