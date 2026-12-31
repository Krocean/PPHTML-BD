"""quick: 1월 장면을 영화로 그릴 때 여덟 배 빠르게, 그림은 그대로.
 'down'·'up' 두 빛은 과자만 그림자를 만들게 모둠을 따로 두었는데(blocker_collection), Cycles 에서 이것이 그리는 시간의 아홉에 여덟이었다(look/cost9: 7.3 → 79 CPU초).
 'up' 은 땅속에서 비스듬히 올라오는 빛이라 땅만 비켜 주면 된다: 땅의 재질이 '그 빛으로 가는 그림자 선' 에게만 투명하다. 다른 빛에게는 그대로 막힌다."""
import bpy, math, numpy as np
def quick(S):
    if S.get('quick_'): return
    for k in ('down', 'up'): S[k].light_linking.blocker_collection = None
    bpy.context.view_layer.update(); l = S['up']; d = np.array(l.matrix_world)[:3, 2]; d = d / np.linalg.norm(d); lim = math.cos(l.data.angle / 2 + .02)
    for s in S['ground'].material_slots:
        t = s.material.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); was = o.inputs['Surface'].links[0].from_socket; new = lambda k: t.nodes.new('ShaderNode' + k)
        g = new('NewGeometry'); v = new('VectorMath'); v.operation = 'DOT_PRODUCT'; t.links.new(g.outputs['Incoming'], v.inputs[0]); v.inputs[1].default_value = tuple(-d); c = new('Math'); c.operation = 'GREATER_THAN'; t.links.new(v.outputs['Value'], c.inputs[0]); c.inputs[1].default_value = lim
        p = new('LightPath'); m = new('Math'); m.operation = 'MULTIPLY'; t.links.new(p.outputs['Is Shadow Ray'], m.inputs[0]); t.links.new(c.outputs[0], m.inputs[1]); x = new('MixShader'); t.links.new(m.outputs[0], x.inputs[0]); t.links.new(was, x.inputs[1]); t.links.new(new('BsdfTransparent').outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs['Surface'])
    S['quick_'] = True
