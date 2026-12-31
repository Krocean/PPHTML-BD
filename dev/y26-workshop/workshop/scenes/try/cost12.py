"""t03 의 값: 빠른 꼴에서 'lead' 빛의 그림자 모둠까지 없애면?"""
import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02', Y + '/scenes/p03', Y + '/scenes/t03']
import bpy, numpy as np, cv2, k26 as K, p02, t03
W = 480; K.start(W, W * 9 // 16, 8, threads=4, **p02.START); S = p02.build(); S['page'] = p02; t03.out_build(S); C = K.SC().cycles; ref = None; out = []
def run(name, t):
    global ref
    t03.out_pose(S, t); C.samples = 8; bpy.context.view_layer.update(); a = time.process_time(); L = K.shoot(); b = time.process_time() - a; m = L['rgb'].mean(axis=(0, 1)); print(f'{name:16s} t={t:.2f} {b:6.1f} CPU s  {np.round(m, 4).tolist()}', flush=True)
    q = (np.clip(K.finish(L['rgb'].astype(np.float32), **p02.LOOK), 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(q, f'{name} {t:.2f} {b:.0f}', (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); out.append(q)
T = (.02, .40, .62, .80)
for t in T: run('quick', t)
b = S['lead'].light_linking.blocker_collection; S['lead'].light_linking.blocker_collection = None
for t in T[1:]: run('no lead block', t)
cv2.imwrite(Y + '/look/cost12.jpg', np.vstack([np.hstack(out[1:4]), np.hstack(out[4:7])]), [1, 92])
