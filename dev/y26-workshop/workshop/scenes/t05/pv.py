"""넘김의 정지 그림 미리보기. 한 장면씩 만들고 끝나면 스스로 꺼진다.
  python pv.py t05 out 0 .3 .6 .9 1.2        그 순간들의 앞 그림을 tmp/ 에 둔다
  python pv.py t05 mix 0 .3 .6 ...           달·하늘과 겹쳐 look/t05-pv.jpg 로
  python pv.py t05 back .3 .6 ...            뒤 그림(하늘·달·먼 산)만 look/t05-bk.jpg 로"""
import sys, os, time, importlib; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; nm, name = sys.argv[1:3]; T = [float(x) for x in sys.argv[3:]]; D = f'{Y}/scenes/{nm}'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', D]
import numpy as np, cv2, bpy, k26 as K, film as FL
W = int(os.environ.get('PW', 480)); SPP = int(os.environ.get('PS', 6)); m = importlib.import_module(nm); os.makedirs(D + '/tmp', exist_ok=True); f = lambda n, t: f'{D}/tmp/{n}-{t:.3f}.npz'
if name not in ('mix', 'back'):
    s = m.SHOTS[name]; q = importlib.import_module(s['scene']); st = dict(q.START); st.update(s.get('start', {})); t0 = time.time(); K.start(W, W * 9 // 16, SPP, threads=2, **st); S = q.build(); S['page'] = q; s.get('build') and s['build'](S); print('build', round(time.time() - t0, 1), flush=True)
    for t in T:
        t0 = time.time(); (s.get('pose') or q.pose)(S, t); bpy.context.view_layer.update(); t1 = time.time(); L = K.shoot(); rgb = (s.get('post') or q.post)(S, L, t).astype('f4'); a = np.broadcast_to(np.asarray(s['cut'](S, L, t), 'f4'), rgb.shape[:2]) if s.get('cut') else np.ones(rgb.shape[:2], 'f4'); np.savez(f(name, t), rgb=rgb, a=a, z=L['z'].astype('f4')); print(name, t, 'pose', round(t1 - t0, 1), 'render', round(L['sec'], 1), flush=True)
else:
    LK = FL._looks(vars(m)); ns = list(m.SHOTS); first, last = min(ns, key=lambda n: m.SHOTS[n]['t'][0]), max(ns, key=lambda n: m.SHOTS[n]['t'][1]); ta, tb = getattr(m, 'LOOKT', (m.SHOTS[last]['t'][0], m.SHOTS[first]['t'][1])); C = []
    K.camera((0, 0, 0), (0, 1, 0))
    for t in T:
        G = {}; [G.__setitem__(n, {k: v for k, v in np.load(f(n, t)).items()}) for n in ns if name == 'mix' and os.path.exists(f(n, t)) and m.SHOTS[n]['t'][0] - 1e-6 <= t <= m.SHOTS[n]['t'][1] + 1e-6]; t0 = time.time(); o = m.mix(t, G); u = FL.ease(t, ta, tb, 2.); im = K.finish(o.astype('f4'), **FL.blend(LK[first], LK[last], u)); im = (np.clip(im, 0, 1) * 255).astype('u1')[..., ::-1].copy(); cv2.putText(im, f'{t:.2f}', (6, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); C.append(im); print('mix', t, round(time.time() - t0, 1), list(G), flush=True)
    n = 3 if len(C) % 3 == 0 else 2; C += [np.zeros_like(C[0])] * (-len(C) % n); cv2.imwrite(f'{Y}/look/{nm}-{dict(mix="pv", back="bk")[name]}.jpg', np.vstack([np.hstack(C[i:i + n]) for i in range(0, len(C), n)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
