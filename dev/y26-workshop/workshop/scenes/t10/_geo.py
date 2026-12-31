import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t10', Y + '/scenes/p09', Y + '/scenes/p10', Y + '/k', Y + '/assets']
import numpy as np, math, bpy, importlib, k26 as K, t10 as T
w = sys.argv[1]; P = importlib.import_module('p09' if w == 'out' else 'p10'); K.start(480, 270, 1, threads=1, **P.START); S = P.build(); S['page'] = P; T.SHOTS[w]['build'](S); f = T.SHOTS[w]['pose']
P.pose(S, 0); bpy.context.view_layer.update(); q, z = K.px(T.lamp(S)); print('rest lamp', q, z, 'cam', K.SC().camera.location)
for t in ([0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, 1., 1.05, 1.1, 1.18] if w == 'out' else [.98, 1.02, 1.06, 1.1, 1.15, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 2.0, 2.2, 2.4, 2.5]):
    f(S, t); bpy.context.view_layer.update(); L = T.lamp(S); q, z = K.px(L); c = K.SC().camera; r = .13 * (1.22 if w == 'in' else 1.) * c.data.lens / 36 * 1280 / z[0]; ex = ''
    if w == 'out': d = P.disc(S); ex = 'sun %.0f %.0f r %.1f  unfurl %.2f twist %.2f' % (*d, S['unfurl'], S['twist'])
    else: ex = 'ring ' + ' '.join('%.0f' % v for v in K.circle_fit(K.px(P.rim(S))[0])) + ' fire z %.2f' % S['fire'].location.z
    print('%.2f lamp %.0f %.0f r %.1f  cam %.2f %.2f %.2f  %s' % (t, *q[0], r, *c.location, ex))
