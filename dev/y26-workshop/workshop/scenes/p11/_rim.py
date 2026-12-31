import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/p11', Y + '/k', Y + '/assets']
import p11 as P, k26 as K, bpy, numpy as np, cv2
W = 2560; K.start(W, W * 9 // 16, 6, threads=2, **P.START); t0 = time.time(); S = P.build(); P.pose(S); bpy.context.view_layer.update(); print('build', round(time.time() - t0, 1), flush=True)
r = K.SC().render; r.use_border = True; r.use_crop_to_border = False; x0, y0, x1, y1 = 632, 545, 722, 665; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1280, x1 / 1280, 1 - y1 / 720, 1 - y0 / 720
def shot(name):
    L = K.shoot(); rgb = L['rgb'] if name == 'rim' else P.post(S, L); v = K.finish(rgb.astype(np.float32), **P.LOOK)[y0 * 2:y1 * 2, x0 * 2:x1 * 2]; v = (np.clip(v, 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(v, name, (4, 14), 0, .45, (255, 255, 255), 1); print(name, round(L['sec'], 1), rgb[y0 * 2:y1 * 2, x0 * 2:x1 * 2].max(), flush=True); return v
C = [shot('now')]; R = S['rim']; print('rim', R.data.type, R.data.energy, tuple(R.matrix_world.to_quaternion() @ __import__('mathutils').Vector((0, 0, -1))), len(R.light_linking.receiver_collection.objects))
sun, w = S['sun'].data, K.SC().world; e = sun.energy; sun.energy = 0; S['rake'].hide_render = True; g = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND']; q = [n.inputs['Strength'].default_value for n in g]
for n in g:
    for l in list(n.inputs['Strength'].links): w.node_tree.links.remove(l)
    n.inputs['Strength'].default_value = 0
C.append(shot('rim')); R.light_linking.receiver_collection = None; C.append(shot('rim'))
cv2.imwrite(Y + '/look/p11-rim.jpg', np.concatenate(C, 1), [1, 93])
