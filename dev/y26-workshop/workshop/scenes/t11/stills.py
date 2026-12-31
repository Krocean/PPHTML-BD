"""넘김의 몇 순간을 겹친 결과까지 그대로 본다. 그린 빛 원본은 /dev/shm/st-<영화>-<장면>-<초>-<폭>.npz 에 남아 후처리·겹치기만 다시 할 수 있다.
  P stills.py t11 0,.5,1.1 [--w 480] [--spp 6] [--only out,in] [--fresh out] [--nopost] [--out 그림]      --mixonly: 후처리한 것까지 그대로 두고 mix 만"""
import sys, os, importlib, argparse, time, subprocess; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes')]
import numpy as np, cv2
a = argparse.ArgumentParser(); a.add_argument('film'); a.add_argument('at'); [a.add_argument('--' + n, type=t, default=d) for n, t, d in (('w', int, 480), ('spp', int, 6), ('cols', int, 4), ('threads', int, 2), ('out', str, ''), ('only', str, ''), ('fresh', str, ''), ('shot', str, ''))]; [a.add_argument('--' + n, action='store_true') for n in ('mixonly',)]; a = a.parse_args(); T = [float(x) for x in a.at.split(',')]
sys.path.insert(0, f'{Y}/scenes/{a.film}'); g = importlib.import_module(a.film); h = a.w * 9 // 16; raw = lambda n, t: f'/dev/shm/st-{a.film}-{n}-{t:.3f}-{a.w}.npz'; pst = lambda n, t: raw(n, t).replace('.npz', '-post.npz'); on = lambda n: [t for t in T if g.SHOTS[n]['t'][0] <= t <= g.SHOTS[n]['t'][1]]
if a.shot:
    import bpy, k26 as K; s = g.SHOTS[a.shot]; sys.path.insert(0, f"{Y}/scenes/{s['scene']}"); mod = importlib.import_module(s.get('module', s['scene'])); t0 = time.time(); st = dict(getattr(mod, 'START', {})); st.update(s.get('start', {})); K.start(a.w, h, a.spp, threads=a.threads, **st); S = mod.build(); S['page'] = mod; s.get('build') and s['build'](S); print(a.shot, 'build', round(time.time() - t0, 1), flush=True); post = s.get('post') or getattr(mod, 'post', None)
    for t in on(a.shot):
        f = raw(a.shot, t); have = os.path.exists(f) and a.shot not in a.fresh.split(','); S['fast'] = have; (s.get('pose') or mod.pose)(S, t); bpy.context.view_layer.update()
        if have: q = np.load(f); L = dict(rgb=q['rgb'].astype(np.float32), z=q['z'], a=q['a'], sec=0.)
        else: L = K.shoot(); np.savez(f, rgb=L['rgb'].astype(np.float16), z=L['z'], a=L['a'])
        t1 = time.time(); rgb = post(S, L, t) if post else L['rgb']; np.savez(pst(a.shot, t), rgb=rgb.astype(np.float16)); print(a.shot, t, 'render', round(L['sec'], 1), 'post', round(time.time() - t1, 1), flush=True)
    sys.exit()
import k26 as K, film as FL
for n in (a.only.split(',') if a.only else list(g.SHOTS)):
    if a.mixonly or not on(n): continue
    r = subprocess.run([sys.executable, os.path.abspath(__file__), *sys.argv[1:], '--shot', n], stderr=subprocess.PIPE, text=True); r.returncode and (print(r.stderr[-2500:]), sys.exit(1))
LK = FL._looks(vars(g)); C = []
for t in T:
    G = {n: dict(rgb=np.load(pst(n, t))['rgb'].astype(np.float32), a=np.ones((h, a.w), np.float32)) for n in g.SHOTS if t in on(n) and os.path.exists(pst(n, t))}; L = g.mix(t, G); im = (np.clip(K.finish(L.astype(np.float32), **g.look(t, LK)), 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, f'{t:.2f}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); C.append(im)
C += [np.zeros_like(C[0])] * (-len(C) % a.cols); o = a.out or f'{Y}/look/{a.film}-stills.jpg'; cv2.imwrite(o, np.concatenate([np.concatenate(C[i:i + a.cols], 1) for i in range(0, len(C), a.cols)]), [1, 90]); print(o)
