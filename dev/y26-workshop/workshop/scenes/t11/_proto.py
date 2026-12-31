"""평면 시험: 그려 둔 빛 원본 두 장으로 t11 의 뭉개짐·앞머리·색만 본다"""
import sys, os; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t11', Y + '/scenes/p10', Y + '/scenes/p11', Y + '/k', Y + '/assets']
import numpy as np, cv2, math, k26 as K, film as FL, t11 as T, p10 as A, p11 as B
W, H = 960, 540; a, b = np.load('/dev/shm/p10-a.npz'), np.load('/dev/shm/p11-b.npz'); K.start(W, H, 1, threads=1); k = W / 1280
def warp(img, c0, c1, linear=cv2.INTER_LINEAR):
    s = c1[2] / c0[2]; M = np.float32([[s, 0, (c1[0] - s * c0[0]) * k], [0, s, (c1[1] - s * c0[1]) * k]]); return cv2.warpAffine(img, M, (W, H), flags=linear, borderMode=cv2.BORDER_REPLICATE)
S = {}; B.frame(); C = dict(rgb=b['rgb'].astype(np.float32), z=b['z']); dayimg = B.post({}, C, 0.); LK = {'out': {**dict(ev=0., bloom=.1, thresh=1., bsize=1., vignette=.25, power=1.18, sat=1.22, slope=(1., 1., 1.), sharpen=0.), **A.LOOK}, 'in': {**dict(ev=0., bloom=.1, thresh=1., bsize=1., vignette=.25, power=1.18, sat=1.22, slope=(1., 1., 1.), sharpen=0.), **B.LOOK}}
ts = [float(x) for x in sys.argv[1].split(',')]; out = []
rg = np.random.default_rng(5); n = 1500
for t in ts:
    G = {}; c = T.circle(t)
    if t < T.T1 + .03:
        rgb = warp(a['rgb'].astype(np.float32), (836, 362, 258 * T.BAND), c); z = warp(a['z'].astype(np.float32), (836, 362, 258 * T.BAND), c, cv2.INTER_NEAREST) * (258 * T.BAND) / c[2]; A.frame(c[0], c[1], c[2] / T.BAND); S = dict(sp=None); T.out_build.__globals__; 
        class O: pass
        e = O(); e.data = O(); e.data.energy = 1.; S['fire'] = S['fire2'] = e; T.out_build(S); S['tau'] = t + .9 * t * t; S['spin'] = -T.psi(t); S['calm'] = 1 - FL.ease(t, .05, .7, 2.); S['dust'] = 1 + 2.2 * T.ss((t - .2) / .8); g = 1 + 1.6 * float(T.ss((t - .25) / .75)) ** 1.5; G['out'] = dict(rgb=T.out_post(S, dict(rgb=rgb * g, z=z), t))
    if t > T.T0 - .02:
        d = warp(dayimg, (468, 322, 232), c); r0 = .815 + (B.R_IN / B.R_OUT - .815) * FL.ease(t, 1.1, 2.1, 2.); G['in'] = dict(rgb=T.spin(d, c, T.arc2(t), c[2] * r0 * 1.01, c[2], .02, 1., 0.))
    L = T.mix(t, G); img = K.finish(L.astype(np.float32), **T.look(t, LK)); v = (np.clip(img, 0, 1)[..., ::-1] * 255).astype(np.uint8); v = cv2.resize(v, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(v, f'{t:.2f}', (8, 24), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); out.append(v)
n = 2; out += [out[0] * 0] * (-len(out) % n); cv2.imwrite(sys.argv[2], np.concatenate([np.concatenate(out[i:i + n], 1) for i in range(0, len(out), n)]), [1, 88])
