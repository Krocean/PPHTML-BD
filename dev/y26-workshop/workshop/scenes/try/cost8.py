"""무엇이 비싼가: 빛마다 따로 정한 '받는 것'과 '가리는 것'"""
import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02', Y + '/scenes/t02']
import bpy, numpy as np, cv2, k26 as K, p02, t02, strands
W = 320; K.start(W, W * 9 // 16, 4, threads=4, **p02.START); S = p02.build(); S['page'] = p02; s = t02.SHOTS['in']; s['build'](S); s['pose'](S, 1.25); C = K.SC().cycles; C.samples = 4; ref = None
if 'tubes' in sys.argv: strands.meshes(S)
def run(name):
    global ref
    bpy.context.view_layer.update(); a = time.process_time(); L = K.shoot(); b = time.process_time() - a; m = L['rgb'].mean(axis=(0, 1)); ref = m if ref is None else ref; print(f'{name:28s} {b:6.1f} CPU s  밝기 {np.round(m / ref, 3).tolist()}', flush=True)
Ls = [o for o in bpy.context.scene.objects if o.type == 'LIGHT']; B = {o: o.light_linking.blocker_collection for o in Ls}; R = {o: o.light_linking.receiver_collection for o in Ls}
print([(o.name, o.data.type, bool(R[o]), bool(B[o]), round(o.data.energy, 2)) for o in Ls])
run('all')
for o in Ls: o.light_linking.blocker_collection = None
run('no blockers')
for o in Ls: o.light_linking.blocker_collection = B[o]; o.light_linking.receiver_collection = None
run('no receivers')
for o in Ls: o.light_linking.blocker_collection = None
run('neither')
