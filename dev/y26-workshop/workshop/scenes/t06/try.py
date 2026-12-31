"""한 순간을 다 겹쳐서 본다: try.py 초[,초] [너비] [표본] [장면…]. 층은 scenes/t06/tmp/<장면>-<초>.npz 로 남겨 post 만 고칠 때 다시 그리지 않는다(--post)"""
import sys, os, time, importlib; Y26 = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y26 + '/k', Y26 + '/assets', Y26 + '/scenes', Y26 + '/scenes/t06', Y26 + '/scenes/p05', Y26 + '/scenes/p06', Y26 + '/scenes/t04']
import t06 as X, k26 as K, film as FL, numpy as np, bpy, cv2
po = '--post' in sys.argv; av = [q for q in sys.argv[1:] if not q.startswith('--')]; T = [float(q) for q in av[0].split(',')]; w = int(av[1]) if len(av) > 1 else 640; spp = int(av[2]) if len(av) > 2 else 8; only = av[3:]; h = w * 9 // 16; D = Y26 + '/scenes/t06/tmp'; os.makedirs(D, exist_ok=True); G = {t: {} for t in T}; X.NAME = 't06'
for n, s in X.SHOTS.items():
    ts = [t for t in T if s['t'][0] - 1e-6 <= t <= s['t'][1] + 1e-6]
    if not ts or (only and n not in only): continue
    m = importlib.import_module(s.get('module', s['scene'])); need = [t for t in ts if not (po and os.path.exists(f'{D}/{n}-{t:.3f}.npz'))]; t0 = time.time(); st = {**getattr(m, 'START', {}), **s.get('start', {})}
    if need or not po: K.start(w, h, spp, threads=2, **st); S = m.build(); S['page'] = m; s.get('build') and s['build'](S)
    else: K.start(w, h, 1, threads=2); S = dict(page=m)
    for t in ts:
        f = f'{D}/{n}-{t:.3f}.npz'
        if t in need or not po: s['pose'](S, t); bpy.context.view_layer.update(); L = K.shoot(); np.savez(f, rgb=L['rgb'], z=L['z'], a=L['a']); print(n, t, round(L['sec'], 1), 's', flush=True)
        else:
            L = dict(np.load(f)); c = X.way.cam(t); L['sec'] = 0.
            if n == 'hill': X.out_pose.__globals__; keep = K.camera; X.out_pose(dict(page=m), t)
            else: K.camera(**X.way.place(c))
        raw = s['post'](S, L, t); G[t][n] = dict(rgb=raw.astype(np.float32), a=np.asarray(s['cut'](S, L, t), np.float32) if s.get('cut') else np.ones(L['z'].shape, np.float32))
    print(n, round(time.time() - t0, 1), 's 모두', flush=True)
LK = FL._looks(vars(X)); C = []
for t in T:
    if not G[t]: continue
    img = K.finish(X.mix(t, G[t]), **X.look(t, LK)); K.save(img, f'{Y26}/look/t06-try-{t:.2f}.jpg'); b = (np.clip(img, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(b, f'{t:.2f}', (8, 22), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); C.append(b)
n = 2 if len(C) <= 4 else 3; C += [np.zeros_like(C[0])] * (-len(C) % n); cv2.imwrite(Y26 + '/look/t06-try.jpg', np.concatenate([np.concatenate(C[i:i + n], 1) for i in range(0, len(C), n)]), [1, 90])
