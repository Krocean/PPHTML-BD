"""장면 하나에서 '가리는 모둠'(blocker_collection)이 값을 얼마나 차지하는가:  cost11.py p03 [w spp]"""
import sys, time, importlib; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; N = sys.argv[1]; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/' + N]
import bpy, numpy as np, cv2, k26 as K; P = importlib.import_module(N); W = int(sys.argv[2]) if len(sys.argv) > 2 else 320; SP = int(sys.argv[3]) if len(sys.argv) > 3 else 4
K.start(W, W * 9 // 16, SP, threads=4, **P.START); S = P.build(); P.pose(S, 0.); C = K.SC().cycles; C.samples = SP; ref = None
def run(name):
    global ref
    bpy.context.view_layer.update(); a = time.process_time(); L = K.shoot(); b = time.process_time() - a; m = L['rgb'].mean(axis=(0, 1)); ref = m if ref is None else ref; print(f'{N} {name:28s} {b:6.1f} CPU s  밝기 {np.round(m / ref, 3).tolist()}', flush=True)
Ls = [o for o in bpy.context.scene.objects if o.type == 'LIGHT']; B = {o: o.light_linking.blocker_collection for o in Ls}; R = {o: o.light_linking.receiver_collection for o in Ls}
print(N, [(o.name, o.data.type, 'r' * bool(R[o]) + 'b' * bool(B[o]), round(o.data.energy, 2)) for o in Ls])
run('all')
for o in Ls: o.light_linking.blocker_collection = None
run('no blockers')
for o in [o for o in Ls if B[o]]:
    for q in Ls: q.light_linking.blocker_collection = B[q] if q is o else None
    run('only ' + o.name)
