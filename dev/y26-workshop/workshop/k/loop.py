"""loop: 되풀이 영상과 여는 영화를 한 장도 빠짐없이 진짜로 그린다(움직임 흐림 포함: 거울에 비친 것까지 흐른다). 끊겨도 이어서 그린다.
    P loop.py <장면·영화 파일> --name l01 --n 180 --fps 30 [--shot a] [--t0 0] [--w 1600] [--spp 16] [--blur .5] [--threads 4] [--only 0,30,60] [--part 0/1]
    장면 파일이면 pose(S,t)·post·LOOK 을, 영화 파일(SHOTS)이면 그 shot 의 것을 쓴다. 빛 원본 film/<이름>-raw/0000.npz, 다 그리면 film/<이름>/0000.png"""
import sys, os, importlib, argparse, time, fcntl; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes')]
import numpy as np, cv2, bpy, k26 as K, tween as T
a = argparse.ArgumentParser(); a.add_argument('file'); [a.add_argument('--' + n, type=t, default=d) for n, t, d in (('name', str, ''), ('n', int, 180), ('fps', float, 30.), ('shot', str, ''), ('t0', float, 0.), ('w', int, 1600), ('spp', int, 16), ('blur', float, .5), ('threads', int, 4), ('only', str, ''), ('part', str, '0/1'), ('bounces', int, 0))]; [a.add_argument('--' + n, action='store_true') for n in ('lock', 'look', 'sheet')]; a = a.parse_args()
f = os.path.abspath(a.file); name = os.path.splitext(os.path.basename(f))[0]; sys.path.insert(0, os.path.dirname(f)); g = importlib.import_module(name); s = g.SHOTS[a.shot or next(iter(g.SHOTS))] if hasattr(g, 'SHOTS') else {}
if s: sys.path.insert(0, f"{Y}/scenes/{s['scene']}"); mod = importlib.import_module(s.get('module', s['scene']))
else: mod = g
OUT = f'{Y}/film/{a.name or name}'; os.makedirs(OUT, exist_ok=True); os.makedirs(OUT + '-raw', exist_ok=True); h = a.w * 9 // 16; pose = s.get('pose') or mod.pose; post = s.get('post') or getattr(mod, 'post', None); look = {**getattr(mod, 'LOOK', {}), **s.get('look', {})}
todo = [int(x) for x in a.only.split(',')] if a.only else list(range(a.n)); i0, m = [int(x) for x in a.part.split('/')]; todo = [i for k, i in enumerate(todo) if k % m == i0]; raw = lambda i: f'{OUT}-raw/{i:04d}.npz'
def grade(L, i):
    img = T.fxaa(K.finish(L.astype(np.float32), **look)) if a.w < 2000 else K.finish(L.astype(np.float32), **look); b = (np.clip(img, 0, 1) * 255 + np.random.default_rng(i % 7).random((*img.shape[:2], 1)) - .5).round().clip(0, 255).astype(np.uint8)[..., ::-1]; cv2.imwrite(f'{OUT}/{i:04d}.png', b); return b
left = [i for i in todo if not os.path.exists(raw(i))]
if left and not a.look:
    lock = open('/dev/shm/film.lock', 'w'); a.lock and fcntl.flock(lock, fcntl.LOCK_EX); t0 = time.time(); st = dict(getattr(mod, 'START', {})); st.update(s.get('start', {})); a.bounces and st.update(bounces=a.bounces); K.start(a.w, h, a.spp, threads=a.threads, animate=True, **st); S = mod.build(); S['page'] = mod; s.get('build') and s['build'](S); sc = K.SC(); now = lambda x: a.t0 + x / a.fps
    if a.blur: sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = a.blur; sc.render.motion_blur_position = 'CENTER'
    bpy.app.handlers.frame_change_pre.append(lambda x, dg=None: pose(S, now(x.frame_current_final))); print('build', round(time.time() - t0, 1), 'left', len(left), flush=True); t0 = time.time()
    for k, i in enumerate(left):
        sc.cycles.seed = i * 7 + 1; S['fast'] = False; sc.frame_set(i); L = K.shoot(); S['fast'] = True; pose(S, now(i)); bpy.context.view_layer.update(); rgb = post(S, L, now(i)) if post else L['rgb']; np.savez(raw(i) + '.tmp.npz', rgb=np.minimum(rgb, 6e4).astype(np.float16)); os.replace(raw(i) + '.tmp.npz', raw(i)); grade(rgb.astype(np.float32), i)
        if k < 3 or k % 10 == 0 or i == left[-1]: print(f'{i}  {L["sec"]:.1f}s  남은 {(time.time() - t0) / (k + 1) * (len(left) - k - 1) / 60:.0f}분', flush=True)
if a.look: [grade(np.load(raw(i))['rgb'], i) for i in todo if os.path.exists(raw(i))]
if a.sheet:
    have = [i for i in todo if os.path.exists(f'{OUT}/{i:04d}.png')]; C = [cv2.resize(cv2.imread(f'{OUT}/{have[j]:04d}.png'), (480, 270), interpolation=cv2.INTER_AREA) for j in np.unique(np.linspace(0, len(have) - 1, min(12, len(have))).round().astype(int))]; C += [np.zeros_like(C[0])] * (-len(C) % 4); cv2.imwrite(f'{Y}/look/{a.name or name}-loop.jpg', np.concatenate([np.concatenate(C[q:q + 4], 1) for q in range(0, len(C), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
