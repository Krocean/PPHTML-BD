import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02']
import bpy, numpy as np, k26 as K, p02
W = 480; K.start(W, W * 9 // 16, 4, threads=4, **p02.START); S = p02.build(); p02.pose(S, 0.); bpy.context.view_layer.update(); s = K.SC(); C = s.cycles; ref = None; h = W * 9 // 16
box = (slice(int(h * .40), int(h * .75)), slice(int(W * .58), int(W * .84)))   # 큰 0 의 자른 면
def run(name):
    global ref
    a = time.process_time(); L = K.shoot(); b = time.process_time() - a; m = np.r_[L['rgb'].mean(axis=(0, 1)), L['rgb'][box].mean(axis=(0, 1))]; ref = m if ref is None else ref; print(f'{name:28s} {b:6.1f} CPU s  밝기(전체, 자른 면) {np.round(m / ref, 3).tolist()}', flush=True); return L['rgb']
print(C.max_bounces, C.diffuse_bounces, C.glossy_bounces, C.transmission_bounces, C.transparent_max_bounces, C.min_light_bounces if hasattr(C, 'min_light_bounces') else '', C.light_sampling_threshold)
run('그대로'); C.diffuse_bounces = 2; run('번짐 2'); C.diffuse_bounces = 1; run('번짐 1'); C.diffuse_bounces = 3; C.glossy_bounces = 1; run('윤 1'); C.diffuse_bounces = 2; C.glossy_bounces = 1; C.transmission_bounces = 1; run('2, 1, 1')
