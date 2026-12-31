import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t11', Y + '/scenes/p10', Y + '/scenes/p11', Y + '/k', Y + '/assets']
import numpy as np, math, bpy, k26 as K, t11 as T, p11 as B
K.start(480, 270, 1, threads=1, **B.START); S = B.build(); S['page'] = B; a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
for t in (.98, 1.1, 1.25, 1.4, 1.55, 1.7, 1.85, 1.94, 2.1, 2.4):
    for n, f in (('in', T.in_pose), ('world', T.world_pose)):
        S['fast'] = False; f(S, t); bpy.context.view_layer.update(); M = np.array(S['ring'].matrix_world); P = np.stack([20 * np.cos(a), 0 * a, 20 * np.sin(a)], 1) @ M[:3, :3].T + M[:3, 3]; c = K.circle_fit(K.px(P)[0]); q, z = K.px(np.array(S['launch'].matrix_world.translation)); g, _ = K.px(np.array([S['me'].matrix_world.translation, (0, 45.9, .2), (0, 4900, 0)])); print(f'{t:.2f} {n:5s} want', np.round(T.circle(t), 1), 'got %.1f %.1f %.1f off %.2f' % tuple(c), 'tail', np.round(q[0], 1), 'me', np.round(g[0]), 'horizon', np.round(g[2]))
B.pose(S, 0); q, z = K.px(np.array(S['launch'].matrix_world.translation)); print('rest tail', q, S['tail'], np.array(S['launch'].matrix_world.translation), S['smoke'].location)
