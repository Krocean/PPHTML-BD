"""한 장에 드는 계산 시간 재기: python _prof.py c10-rest 1.0,1.5"""
import sys, time, importlib.util, numpy as np
sys.path.insert(0, '.'); n = sys.argv[1]; ts = [float(x) for x in sys.argv[2].split(',')]; sys.argv = [n]
sp = importlib.util.spec_from_file_location('scn', n + '.py'); g = importlib.util.module_from_spec(sp); t0 = time.process_time(); sp.loader.exec_module(g); import k26 as K, bpy; print('짓기', round(time.process_time() - t0, 1))
c = K.SC().cycles; R = {}
for name, spp, pers, den in (('그대로', 10, False, True), ('표본6', 6, False, True), ('이어쓰기', 10, True, True), ('이어쓰기+6', 6, True, True), ('잡음지우기 없이', 6, True, False)):
    c.samples = spp; K.SC().render.use_persistent_data = pers; c.use_denoising = den; q = []
    for t in ts: a = time.process_time(); g.pose(t); bpy.context.view_layer.update(); b = time.process_time(); L = K.shoot(); q.append((b - a, time.process_time() - b)); R[name, t] = L['rgb']
    print(name, ' '.join(f'{x:.2f}+{y:.2f}' for x, y in q), '차이', ' '.join(f"{np.abs(np.clip(R[name, t], 0, 1) - np.clip(R['그대로', t], 0, 1)).mean():.4f}" for t in ts), flush=True)
