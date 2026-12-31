"""9월: 등불이 고리 안만 채우는 빛을 몇 가지로 그려 본다. P k/try10.py out.jpg "8.1,11.6,.035,2.9;..." [w spp]"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes/p10')]
import numpy as np, cv2, bpy, k26 as K, p10
w, spp = (int(v) for v in (sys.argv[3:5] + ['800', '20'][len(sys.argv[3:5]):])); C = []; K.start(w, w * 9 // 16, spp, threads=3, **p10.START); S = p10.build(); p10.pose(S, 0.)
m = next(n for n in S['fire'].data.node_tree.nodes if n.type == 'MAP_RANGE')
for q in sys.argv[2].split(';'):
    a, b, r, e, fe, fg, fb, ev = (float(v) for v in q.split(',')); S['fire'].data.energy = fe; S['fire'].data.color = (1, fg, fb); LK = {**p10.LOOK, 'ev': ev}; m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[4].default_value = a, b, r; p10.NEARLY = (a, b, r); S['moon'].data.energy = e; bpy.context.view_layer.update(); L = K.shoot(); im = (np.clip(K.finish(p10.post(S, L, 0.).astype(np.float32), **LK), 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, q, (8, 22), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); C.append(im); print(q, round(L['sec'], 1), flush=True)
if len(C) % 2: C.append(np.zeros_like(C[0]))
cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(C[i:i + 2], 1) for i in range(0, len(C), 2)]), [1, 91])
