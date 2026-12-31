"""여는 영화의 장마다: 눈의 자리와 크기, 사람과 등의 자리, 시계 바늘. 그림을 다시 그리지 않고 색만 고칠 때 쓴다 -> scenes/i01/where.npz"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/i01']
import i01 as I, numpy as np
K, P = I.K, I.P; N = round(I.DUR * 60); E = []; C = []; H = []; G = []; M = []
class Tick:                                                        # clock() 이 만지는 물건 대신
    hide_render = False
K.move = lambda *a, **k: None
A0, A1 = int(sys.argv[1]), int(sys.argv[2])
for i in range(A0, min(N, A1)):
    T = i / 60; w = I.cam(T); K.camera(**w); cam = K.SC().camera; e = I.eye(T); q, z = K.px(e[None]); E.append([*q[0], cam.data.lens / 36 * 1280 / z[0], z[0]])
    S = dict(tick60=Tick()); I.clock(S, T, T - I.H); h = np.zeros((3, 12)); 
    for j, x in enumerate(S['hands']): h[j] = [*x[:6], *x[6], x[7], 0, 0]
    H.append(h); G.append(S['dial']); C.append([*cam.matrix_world.translation, *cam.matrix_world.to_quaternion(), cam.data.lens])
np.savez('/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/i01/where-%d.npz' % A0, eye=np.array(E), cam=np.array(C), hands=np.array(H), on=np.array(G)); E = np.array(E)
