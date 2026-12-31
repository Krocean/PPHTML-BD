"""숫자를 비추는 빛의 세기를 고른다: 빛 묶음마다 따로 한 번씩만 그려 두고(빛은 더해진다) 섞는 비율만 바꿔 본다
   P try_keys.py         묶음별 원본 /dev/shm/p01-keys.npz
   P try_keys.py mix     비율 견주기 → look/p01-keys.jpg"""
import sys, time, os, numpy as np; [sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/' + q) for q in ('assets', 'scenes/p01', 'k')]
import k26 as K, bpy, p01 as P, cv2
F = '/dev/shm/p01-keys.npz'; w, h = 720, 405; G = dict(key=('warm', 'cool', 'rose'), soft=('softL', 'softR'), rim=('rimL', 'rimR'))
if len(sys.argv) < 2:
    t = time.time(); K.start(w, h, 10, threads=3, **P.START); S = P.build(); P.pose(S, 0.); bpy.context.view_layer.update(); print('build', round(time.time() - t, 1), flush=True); o = S['keys']; e = {n: q.data.energy for n, q in o.items()}; hl, cool = S['hl'], S['cool']; e0 = (hl.data.energy, cool.data.energy); out = dict(np.load(F)) if os.path.exists(F) else {}
    for name in ('base', 'key', 'soft', 'rim'):
        if name in out: continue
        for n, q in o.items(): q.hide_render = not (name in G and n in G[name])
        if name == 'base': L = K.shoot(); out['z'] = L['z']; out['base'] = P.post(S, L, 0.)
        else:                                                              # 다른 빛은 끄고 이 묶음만
            hl.hide_render = cool.hide_render = True
            for ob in bpy.data.objects:
                if ob.name.startswith(('horse', 'mane', 'tail', 'fire', 'hair')) and ob.type != 'LIGHT': ob.visible_glossy = ob.visible_diffuse = False
            L = K.shoot(); out[name] = L['rgb']
        print(name, round(L['sec'], 1), flush=True); np.savez(F, **{k: v.astype(np.float32) for k, v in out.items()})
