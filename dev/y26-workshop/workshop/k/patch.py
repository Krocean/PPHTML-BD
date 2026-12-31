"""patch: 다 그린 쉬는 그림(film/pNN-light.npz)에서 네모 몇 군데만 다시 그려 끼운다. 그다음은 `plate.py <같은 이름> --look` 으로 색을 다시 입힌다.
    P k/patch.py p01 [--module p01] x,y,w,h [x,y,w,h ...] [--spp 128] [--threads 2] [--soft 10]      (자리는 1280x720 쪽의 px. 가장자리 soft px 에 걸쳐 섞는다)
처음 것은 film/pNN-light.before.npz 로 남긴다(이미 있으면 그대로 둔다)."""
import sys, os, importlib, argparse, time, shutil; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes', '/tools')]
import numpy as np, k26 as K
a = argparse.ArgumentParser(); a.add_argument('scene'); a.add_argument('box', nargs='+'); [a.add_argument('--' + n, type=t, default=d) for n, t, d in (('module', str, ''), ('spp', int, 128), ('threads', int, 2), ('soft', float, 10.), ('t', float, 0.), ('out', str, ''), ('set', str, ''))]; a = a.parse_args(); out = a.out or a.scene
sys.path.insert(0, f'{Y}/scenes/{a.scene}'); mod = importlib.import_module(a.module or a.scene); RAW = f'{Y}/film/{out}-light.npz'
for kv in filter(None, a.set.split(',')): k, v = kv.split('='); setattr(mod, k, float(v))
D = {k: v for k, v in np.load(RAW).items()}; H, W = D['rgb'].shape[:2]; k = W / 1280; t0 = time.time(); K.start(W, H, a.spp, threads=a.threads, **getattr(mod, 'START', {})); S = mod.build()
if hasattr(mod, 'pose'): mod.pose(S, a.t)
import bpy; bpy.context.view_layer.update(); r = K.SC().render; r.use_persistent_data = True; bak = f'{Y}/film/{out}-light.before.npz'; os.path.exists(bak) or shutil.copy(RAW, bak); X = D['rgb'].astype(np.float32)
for q in a.box:
    x, y, w, h = (float(v) for v in q.split(',')); x0, y0, x1, y1 = max(0, round(x * k)), max(0, round(y * k)), min(W, round((x + w) * k)), min(H, round((y + h) * k)); r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 + .1) / W, (x1 + .1) / W, 1 - (y1 - .1) / H, 1 - (y0 - .1) / H; L = K.shoot(); assert L['rgb'].shape[:2] == (y1 - y0, x1 - x0), (L['rgb'].shape, y1 - y0, x1 - x0); n = a.soft * k
    e = lambda p0, p1, full: np.minimum(1. if p0 == 0 else np.clip((np.arange(p0, p1) - p0 + .5) / n, 0, 1), 1. if p1 == full else np.clip((p1 - np.arange(p0, p1) - .5) / n, 0, 1)) * np.ones(p1 - p0); m = np.minimum(e(y0, y1, H)[:, None], e(x0, x1, W)[None]).astype(np.float32); m = m * m * (3 - 2 * m)
    X[y0:y1, x0:x1] += (L['rgb'] - X[y0:y1, x0:x1]) * m[..., None]; g = m > .5; D['z'][y0:y1, x0:x1][g] = L['z'][g]; D['a'][y0:y1, x0:x1][g] = L['a'][g]; print(out, q, round(time.time() - t0), 's', flush=True)
np.savez(RAW, rgb=np.minimum(X, 6e4).astype(np.float16), z=D['z'], a=D['a']); print(out, '끼움', round(time.time() - t0), 's', flush=True)
