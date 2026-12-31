"""plate: 장의 쉬는 그림을 큰 판으로 그린다 -> film/pNN.png(2560x1440), film/pNN-depth.png, 그리고 deck/media/pNN.webp 세 장.
    P plate.py p05 [--module sea] [--out p13] [--w 2560] [--spp 96] [--t 0] [--threads 4] [--set lit=0] [--look](다시 그리지 않고 색만)"""
import sys, os, importlib, argparse, time, fcntl; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes', '/tools')]
import numpy as np, cv2, bpy, k26 as K
a = argparse.ArgumentParser(); a.add_argument('scene'); [a.add_argument('--' + n, type=t, default=d) for n, t, d in (('module', str, ''), ('out', str, ''), ('w', int, 2560), ('spp', int, 96), ('t', float, 0.), ('threads', int, 4), ('set', str, ''), ('q', int, 84), ('strips', int, 0), ('pieces', str, ''))]; [a.add_argument('--' + n, action='store_true') for n in ('lock', 'look', 'nomedia')]; a = a.parse_args(); out = a.out or a.scene; sys.path.insert(0, f'{Y}/scenes/{a.scene}'); mod = importlib.import_module(a.module or a.scene); os.makedirs(Y + '/film', exist_ok=True)
for kv in filter(None, a.set.split(',')): k, v = kv.split('='); setattr(mod, k, float(v))
def strips(n, M=20):
    """가로로 n 조각씩 그려 이어 붙인다(이음매는 2M px 에 걸쳐 섞는다). 조각마다 film/<이름>-strip-*.npz 로 남아서 끊겨도 이어 간다"""
    s = K.SC(); r = s.render; r.use_persistent_data = True; h = a.w * 9 // 16; X = np.zeros((h, a.w, 3), np.float32); A = np.zeros((h, a.w), np.float32); Z = np.zeros((h, a.w), np.float32); W = np.zeros((h, 1), np.float32); F = []; sec = 0.
    P = [(a.spp, i, n) for i in range(n)] if not a.pieces else [(int(q.split('-')[0]), *map(int, q.split('-')[1].split('of'))) for q in a.pieces.split(',')]          # --pieces 44-0of4,44-1of4,32-4of8,...: 조각마다 표본과 자리를 따로
    for spp, i, n in P:
        y0, y1 = round(h * i / n), round(h * (i + 1) / n); b0, b1 = max(0, y0 - M), min(h, y1 + M); s.cycles.samples = spp; f = f'{Y}/film/{out}-strip-{a.w}-{spp}-{i}of{n}.npz'; F.append(f)
        if not os.path.exists(f):
            r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0., 1., 1 - b1 / h, 1 - b0 / h; L = K.shoot(); assert L['rgb'].shape[:2] == (b1 - b0, a.w), L['rgb'].shape; np.savez(f + '.tmp.npz', rgb=L['rgb'], a=L['a'], z=L['z'], sec=L['sec']); os.replace(f + '.tmp.npz', f); print(out, f'조각 {i + 1}/{n}', round(L['sec']), 's', flush=True)
        L = np.load(f); y = np.arange(b0, b1); w = np.minimum(np.clip((y - b0 + .5) / (2 * M), 0, 1) if b0 else 1., np.clip((b1 - y - .5) / (2 * M), 0, 1) if b1 < h else 1.) * np.ones(b1 - b0); w = w.astype(np.float32)[:, None]; X[b0:b1] += L['rgb'] * w[..., None]; A[b0:b1] += L['a'] * w; W[b0:b1] += w; Z[y0:y1] = L['z'][y0 - b0:y1 - b0]; sec += float(L['sec'])
    r.use_border = r.use_crop_to_border = False; strips.files = F; return dict(rgb=X / W[..., None], a=A / W, z=Z, sec=sec)
RAW = f'{Y}/film/{out}-light.npz'; h = a.w * 9 // 16; lock = open('/dev/shm/film.lock', 'w'); a.lock and fcntl.flock(lock, fcntl.LOCK_EX); t0 = time.time(); K.start(a.w, h, a.spp, threads=a.threads, **getattr(mod, 'START', {})); S = mod.build(); S['page'] = mod; mod.pose(S, a.t); bpy.context.view_layer.update(); print(out, 'build', round(time.time() - t0, 1), flush=True)
if a.look and os.path.exists(RAW): L = {k: v for k, v in np.load(RAW).items()}; L['rgb'] = L['rgb'].astype(np.float32); L['sec'] = 0.
else: L = strips(a.strips) if a.strips or a.pieces else K.shoot(); np.savez(RAW, rgb=np.minimum(L['rgb'], 6e4).astype(np.float16), z=L['z'], a=L['a']); print(out, 'render', round(L['sec']), 's', flush=True)
rgb = mod.post(S, L, a.t) if hasattr(mod, 'post') else L['rgb']; img = K.finish(rgb.astype(np.float32), **getattr(mod, 'LOOK', {})); r = np.random.default_rng(1).random((*img.shape[:2], 1)) - .5; b = (np.clip(img, 0, 1) * 255 + r).round().clip(0, 255).astype(np.uint8)[..., ::-1]; cv2.imwrite(f'{Y}/film/{out}.png', b)
z = np.minimum(L['z'], 1e4); q = np.log(np.maximum(z, .3)); lo, hi = np.percentile(q, 1), np.percentile(q, 97); d = np.clip(1 - (q - lo) / max(hi - lo, 1e-3), 0, 1); cv2.imwrite(f'{Y}/film/{out}-depth.png', (d * 255).astype(np.uint8))
if not a.nomedia: import media; media.plate(b.astype(np.float32) / 255, f'{Y}/deck/media/{out}.webp', d, a.q)
print(out, '모두', round(time.time() - t0), 's', flush=True)
for f in getattr(strips, 'files', []): os.remove(f)
