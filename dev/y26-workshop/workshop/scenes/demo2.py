import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k']
import k26 as K, numpy as np, bpy, math
LOOK = dict(ev=.3, bloom=.12); START = dict(world=(.02, .03, .06))
def build():
    S = {}; bpy.ops.mesh.primitive_plane_add(size=200); f = bpy.context.object; n = K.N('g'); c = n('TexChecker', Vector=n.coord('Object'), Scale=.5).outputs['Color']; f.data.materials.append(n.out(n.bsdf(Base_Color=n.ramp(c, (0., (.05, .04, .03)), (1., (.35, .3, .25))), Roughness=.5)))
    bpy.ops.mesh.primitive_torus_add(major_radius=3, minor_radius=.5, major_segments=160, minor_segments=40, location=(0, 0, 3.6), rotation=(math.pi / 2, 0, 0)); S['ring'] = bpy.context.object; bpy.ops.object.shade_smooth(); S['ring'].data.materials.append(K.plain('gold', (.9, .55, .2), .3, 1.))
    P = np.random.default_rng(1).random((400, 1, 3)) * np.array([.6, .6, 0]) + np.array([-4., -3, 0]); S['h0'] = P + np.linspace(0, 1, 8)[None, :, None] * np.array([0, 0, 2.4]); S['h'] = K.ribbons('h', S['h0'], .03, K.glow('gr', (.2, 1., .3), 2.)); K.light('AREA', (6, 5, 9), (0, 0, 3), e=2500, col=K.kelvin(4200), size=3, cam=False); return S
def pose(S, t=0.): K.ribbons_move(S['h'], S['h0'] + np.linspace(0, 1, 8)[None, :, None] ** 2 * np.array([1.2 * math.sin(6.28 * t), 0, 0]), (0, -26, 3)); S['ring'].rotation_euler[1] = 3 * t; K.camera((0, -26, 3), (0, 0, 6), 30)
if __name__ == '__main__': K.page(globals())
