"""첫 1초만 가볍게 본다(올은 거의 없이): P try_eye.py .3,.6,.9 [폭] → look/eye-i01.jpg"""
import sys, time, numpy as np, cv2; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + q) for q in ('/assets', '/scenes/p01', '/scenes/i01', '/k')]
import k26 as K, fire, bpy, p01 as P, i01 as I; T0 = time.time(); ts = [float(x) for x in sys.argv[1].split(',')]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 640; K.start(w, w * 9 // 16, 10, threads=3, world=(.0002, .0003, .0005), bounces=4)
S = dict(F=fire.Horse(P.HS, fur=600, mane=80, tail=40), hl=K.light('POINT', (0, 0, 5), e=1.), cool=K.light('POINT', (0, 0, 9), e=.001), keys={}); K.camera((0, -5, 5), (0, 0, 5)); S.update({f'd{i}': K.mesh(f'd{i}', [(0, 0, -9), (1, 0, -9), (0, 1, -9)], [(0, 1, 2)]) for i in range(4)}); I.build(S); keep = P.pose
def ps(S, t): u, p, d, n, z = I.frame(t + I.DUR); S['F'].pose((t / P.PERIOD * P.STRIDES + .30) % 1, lambda v: P.place(v, u), t, P.PERIOD)
P.pose = ps; out = []; print('build', round(time.time() - T0), flush=True)
for t in ts:
    I.pose(S, t); bpy.context.view_layer.update(); L = K.shoot(); im = K.finish(L['rgb'], **getattr(P, 'LOOK', {})); im = (np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(im, f'{t}', (8, 22), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); out.append(im); print(t, round(L['sec'], 1), 'max', L['rgb'].max().round(1), flush=True)
    r = -(-len(out) // 2); pad = out + [np.zeros_like(im)] * (r * 2 - len(out)); cv2.imwrite(Y + '/look/eye-i01.jpg', np.concatenate([np.concatenate(pad[k * 2:k * 2 + 2], 1) for k in range(r)]) if len(out) > 1 else im, [cv2.IMWRITE_JPEG_QUALITY, 92])
