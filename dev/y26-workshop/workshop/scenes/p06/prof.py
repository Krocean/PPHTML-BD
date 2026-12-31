"""어디에 시간이 드는지 재기: prof.py p06"""
import sys, os, importlib, time, resource; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; n = sys.argv[1]; sys.path[:0] = [Y + '/scenes/' + n, Y + '/k', Y + '/assets']
import k26 as K, bpy, numpy as np
P = importlib.import_module(n); K.start(640, 360, 6, threads=2, **P.START); S = P.build(); P.pose(S, 0.); sc = K.SC(); c = sc.cycles; c.use_denoising = False; u = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_utime; sc.render.use_persistent_data = True
def m(tag, k=6):
    c.samples = 1; bpy.context.view_layer.update(); K.shoot(); a = u(); c.samples = 1; K.shoot(); b = u(); c.samples = 1 + k; K.shoot(); d = u(); print(f'{tag:28s} {((d - b) - (b - a)) / (640 * 360 * k) * 1e6:6.2f} us/sample', flush=True)
m('base'); c.max_bounces = 4; m('bounces 4'); c.max_bounces = 3; c.glossy_bounces = 3; c.diffuse_bounces = 2; m('bounces 3 g3 d2'); c.use_light_tree = False; m('no light tree'); c.use_light_tree = True
def hide(objs, v): [setattr(o, 'hide_render', v) for o in objs]
fam = lambda o: [o, *o.children_recursive]
for k in ('me', 'workers', 'scaffold', 'hull', 'floor', 'blades'):
    if k in S: q = S[k] if isinstance(S[k], (list, tuple)) else [S[k]]; q = [y for x in q for y in fam(x)]; hide(q, True); m('without ' + k); hide(q, False)
L = [S[k] for k in ('rimL', 'rimR', 'rimT', 'rimD', 'under', 'cool', 'top') if k in S]; hide(L, True); m('without 7 lights'); hide(L, False)
g = [o for o in bpy.data.objects if o.type == 'CURVES']; print('curves', len(g)); hide(g, True); m('without curves'); hide(g, False)
