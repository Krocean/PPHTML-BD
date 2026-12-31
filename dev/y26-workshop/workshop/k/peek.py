"""peek: 영화의 몇 순간을 한 번에 그려 한 장에 모은다(장면은 한 번만 만든다).  P peek.py <영화 파일> <장면 이름> 0.2,0.5,1.0 [--w 400] [--spp 5] [--cols 4]  ->  look/<이름>-peek.jpg"""
import sys, os, importlib, argparse, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes')]
import numpy as np, cv2, bpy, k26 as K
a = argparse.ArgumentParser(); a.add_argument('file'); a.add_argument('shot'); a.add_argument('at'); [a.add_argument('--' + n, type=t, default=d) for n, t, d in (('w', int, 400), ('spp', int, 5), ('cols', int, 4), ('threads', int, 2), ('out', str, ''), ('ev', float, 0.))]; a = a.parse_args()
f = os.path.abspath(a.file); name = os.path.splitext(os.path.basename(f))[0]; sys.path.insert(0, os.path.dirname(f)); g = importlib.import_module(name); s = g.SHOTS[a.shot]; sys.path.insert(0, f"{Y}/scenes/{s['scene']}"); mod = importlib.import_module(s.get('module', s['scene'])); t0 = time.time()
h = a.w * 9 // 16; st = dict(getattr(mod, 'START', {})); st.update(s.get('start', {})); K.start(a.w, h, a.spp, threads=a.threads, **st); S = mod.build(); S['page'] = mod; s.get('build') and s['build'](S); print('build', round(time.time() - t0, 1), flush=True); post = s.get('post') or getattr(mod, 'post', None); C = []
for q in a.at.split(','):
    t = float(q); (s.get('pose') or mod.pose)(S, t); bpy.context.view_layer.update(); L = K.shoot(); rgb = post(S, L, t) if post else L['rgb']; look = {**getattr(mod, 'LOOK', {}), **s.get('look', {})}; look['ev'] = look.get('ev', 0.) + a.ev
    if s.get('cut'): rgb = rgb * np.asarray(s['cut'](S, L, t), np.float32)[..., None]
    im = (np.clip(K.finish(rgb.astype(np.float32), **look), 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, q, (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); C.append(im); print(q, round(L['sec'], 1), flush=True)
    n = -len(C) % a.cols; D = C + [np.zeros_like(im)] * n; cv2.imwrite(a.out or f'{Y}/look/{name}-peek.jpg', np.concatenate([np.concatenate(D[i:i + a.cols], 1) for i in range(0, len(D), a.cols)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
