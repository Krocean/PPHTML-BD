"""p01: 무엇이 그리는 시간을 먹는가. 물체를 무리로 나누어 하나씩 숨기고 잰다"""
import sys, time, re, collections; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p01']
import bpy, numpy as np, k26 as K, p01 as P; W, SP = 320, 4
K.start(W, W * 9 // 16, SP, threads=2, **P.START); a = time.time(); S = P.build(); P.pose(S, 3.2); C = K.SC().cycles; C.samples = SP; print('만들기', round(time.time() - a, 1), 's  bounces', C.max_bounces, C.diffuse_bounces, C.glossy_bounces, C.transmission_bounces, C.transparent_max_bounces, 'light tree', C.use_light_tree, flush=True)
O = [o for o in bpy.context.scene.objects if o.type != 'CAMERA' and not o.hide_render]; G = collections.defaultdict(list)
for o in O: G[('L:' if o.type == 'LIGHT' else '') + re.sub(r'[\d.]+$', '', o.name)].append(o)
for k, v in sorted(G.items(), key=lambda q: -sum(len(o.data.polygons) if o.type == 'MESH' else 0 for o in q[1]))[:26]: print(f'  {k:16s} {len(v):4d}개  {sum(len(o.data.polygons) if o.type == "MESH" else 0 for o in v):8d} 면', v[0].type, flush=True)
def run(name):
    bpy.context.view_layer.update(); a = time.process_time(); K.shoot(); print(f'{name:28s} {time.process_time() - a:6.1f} CPU s', flush=True)
run('처음'); run('모두')
for k, v in sorted(G.items(), key=lambda q: -sum(len(o.data.polygons) if o.type == 'MESH' else 1 for o in q[1])):
    if len(sys.argv) > 1 and not re.search(sys.argv[1], k): continue
    for o in v: o.hide_render = True
    run('없이 ' + k)
    for o in v: o.hide_render = False
