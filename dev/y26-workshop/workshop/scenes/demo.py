import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import k26 as K, people, numpy as np, bpy, math
CIRCLE = (640, 300, 150); FLAME = (420, 560); QUIET = [(40, 60, 400, 400)]
LOOK = dict(ev=.3, bloom=.12); START = dict(world=(.002, .003, .006)); PERIOD = 2.
def build():
    S = {}; bpy.ops.mesh.primitive_plane_add(size=200); S['floor'] = bpy.context.object; S['floor'].data.materials.append(K.lacquer('floor', (.01, .01, .012), .12))
    bpy.ops.mesh.primitive_torus_add(major_radius=3, minor_radius=.5, major_segments=160, minor_segments=40, location=(0, 0, 3.6), rotation=(math.pi / 2, 0, 0)); S['ring'] = bpy.context.object; bpy.ops.object.shade_smooth(); S['ring'].data.materials.append(K.plain('gold', (.9, .55, .2), .22, 1.))
    S['me'] = people.me('lookup'); S['me'].location = (-2.6, -6, 0); K.light('AREA', (6, 5, 9), (0, 0, 3), e=1500, col=K.kelvin(4200), size=3); K.light('AREA', (-9, -4, 6), (0, 0, 3), e=250, col=(.4, .6, 1), size=5); return S
def pose(S, t=0.): K.camera((0, -14, 1.7), (0, 0, 3.3), lens=36, fstop=4, focus=13); S['ring'].rotation_euler[1] = math.pi * t / PERIOD
def rim(S): t = np.linspace(0, 6.28, 40); return np.stack([3 * np.cos(t), 0 * t, 3.6 + 3 * np.sin(t)], 1)
def post(S, L, t=0.): return K.haze(L['rgb'], L['z'], 60, (.02, .03, .05), height=2.)
if __name__ == '__main__': K.page(globals())
