import re; f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p06/p06.py'; s=open(f).read()
new='''SEA = .86                                                                             # 색 나누기의 세기(0 이면 본디의 갈색)
_LUM = np.array([.2126, .7152, .0722], np.float32)
def _ease(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bronze(z, c=None):
    """프로펠러(날과 허브)가 보이는 화면 점에서 1: 축 둘레 5 m 안, 바닥보다 위"""
    W = K.where(z); d = W - np.asarray(AX if c is None else c, np.float32); m = (np.hypot(d[..., 0], d[..., 2]) < prop.R * 1.02) & (d[..., 1] > -3.2) & (d[..., 1] < 1.6) & (W[..., 2] > .22); return cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8 * z.shape[1] / K.W)
def sea(rgb, z=None, k=SEA, c=None):
    """색만 나눈다(밝기는 그대로): 그늘과 먼 곳은 깊은 바닷빛, 금빛은 프로펠러와 해에만, 하늘 틈은 푸르게. 이미 이어 붙인 그림(선형 rgb)에는 z 없이 부르면 밝기와 빛깔만 보고 나눈다"""
    if k <= 0: return rgb
    L = rgb @ _LUM; e = np.log2(np.maximum(L, 1e-5)); q = rgb[..., 0] / np.maximum(rgb[..., 1], 1e-5); m = k * (1 - _ease(e, -4.6, -.75)) * (1 - .85 * _ease(q, 3.7, 5.6)); T = np.array([.13, 1., 1.20], np.float32); T = T / (T @ _LUM)
    if z is not None:
        z = np.minimum(z, 3000.); cam = np.array(K.SC().camera.location, np.float32); d = K.where(np.ones_like(z)) - cam; d /= np.linalg.norm(d, axis=2, keepdims=True); a = np.degrees(np.arccos(np.clip(d @ SUN.astype(np.float32), -1, 1))); g = bronze(z, c); m = m * (1 - .9 * np.exp(-(a / 8.5) ** 2)) * (1 - .84 * g)
    out = rgb * (1 - m[..., None]) + L[..., None] * T * m[..., None]
    if z is not None: B = np.array([.075, .37, .60], np.float32); B = B / (B @ _LUM); s = (min(k * 1.05, 1.) * (z > 900) * _ease(a, 4.5, 19.))[..., None]; out = out * (1 - s) + .92 * L[..., None] * B * s
    return out
def post(S, L, t=0.):
'''
assert s.count('def post(S, L, t=0.):\n')==1; s=s.replace('def post(S, L, t=0.):\n',new)
a='    return weld(out.astype(np.float32), z, t).astype(np.float32)\n'; assert s.count(a)==1
s=s.replace(a,"    return sea(weld(out.astype(np.float32), z, t).astype(np.float32), L['z'], c=None if S is None else np.array(S['prop'].matrix_world.translation)).astype(np.float32)\n")
s=s.replace('import k26 as K, people, prop, dock, kit, bake, numpy as np, bpy\n','import k26 as K, people, prop, dock, kit, bake, numpy as np, bpy, cv2\n',1); open(f,'w').write(s)
