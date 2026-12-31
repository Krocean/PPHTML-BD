"""올을 곡선 대신 가는 관으로: 같은 그림이 나오는지, 얼마나 빨라지는지"""
import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02', Y + '/scenes/t02']
import bpy, numpy as np, cv2, k26 as K, p02, t02, strands, resource
W = int(sys.argv[1]) if len(sys.argv) > 1 else 480; SP = int(sys.argv[2]) if len(sys.argv) > 2 else 8; TT = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '1.25').split(',')]
K.start(W, W * 9 // 16, SP, threads=4, **p02.START); S = p02.build(); S['page'] = p02; s = t02.SHOTS['in']; s['build'](S); C = K.SC().cycles; out = []
def run(name, t):
    s['pose'](S, t); C.samples = SP; bpy.context.view_layer.update(); a = time.process_time(); w = time.time(); L = K.shoot(); b = time.process_time() - a; print(f'{name:10s} t={t:.2f} {b:6.1f} CPU s {time.time() - w:5.1f} s  평균 {np.round(L["rgb"].mean(axis=(0, 1)), 4).tolist()}  메모리 {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB', flush=True)
    q = (np.clip(K.finish(L['rgb'].astype(np.float32), **p02.LOOK), 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(q, f'{name.encode("ascii", "ignore").decode()} {t:.2f} {b:.0f}', (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); out.append(q)
SK = len(sys.argv) > 4
for t in TT: run('curves', t) if not (SK and t == TT[0]) else out.append(cv2.imread(Y + '/look/cost7a.png'))
a = time.time(); strands.meshes(S); print(f'바꾸기 {time.time() - a:.1f} s')
for t in TT: run('tubes', t)
n = len(TT); cv2.imwrite(Y + '/look/cost7.jpg', np.vstack([np.hstack([out[i], out[i + n]]) for i in range(n)]), [1, 92])
