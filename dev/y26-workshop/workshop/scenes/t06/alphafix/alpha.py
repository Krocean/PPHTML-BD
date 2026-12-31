"""넘김에서도 물체의 투명한 가장자리(alpha)를 열쇠 그림마다 남기고 함께 잇는다. film 은 rgb·z·m 만 남기므로, 부르는 쪽에서 use() 한 번이면 post(S, L, t) 의 L['a'] 가 진짜 값이 된다"""
import sys, numpy as np, cv2, film as FL
class _Np:
    def __getattr__(self, k): return getattr(np, k)
    def savez(self, f, **k):
        if 'm' in k:
            A = (sys._getframe(1).f_locals.get('L') or {}).get('a'); A = _LAST.get('a') if A is None else A                      # 작게 그려 늘린 열쇠(film._grow)는 늘린 뒤의 투명도를 쓴다
            if A is not None and A.shape == k['z'].shape: k['a'] = A.astype(np.float16)
            v = sys._getframe(1).f_locals; CM, i = v.get('CM'), v.get('i')
            if CM and all(q in CM for q in (i - 1, i, i + 1)): k['m'] = _behind(k['z'], np.asarray(k['m'], np.float32), CM[i - 1], CM[i], CM[i + 1]).astype(np.float16)
        return np.savez(f, **k)
_LAST, _REG = {}, {}
def _behind(z, m, A, B, C):
    """이웃 열쇠에서 카메라 뒤로 넘어가는 점(발밑으로 지나가는 지붕 따위)은 Cycles 의 움직임 값이 뒤집혀 나온다(아래로 갈 것이 화면 위로 천 px 넘게 튄다). 그런 점은 반대쪽 움직임을 이어서 쓴다"""
    h, w = z.shape; y, x = np.mgrid[0:h, 0:w]; d = np.minimum(z, 1e5).astype('f8'); M, ln, sx, sy = B; f = ln / 36 * w; P = np.stack([((x + .5 - w / 2) / f + sx * 36 / ln) * d, (-(y + .5 - h / 2) / f + sy * 36 / ln) * d, -d], -1) @ M[:3, :3].T + M[:3, 3]; dep = lambda c: -((P - c[0][:3, 3]) @ c[0][:3, 2]); m = m.copy(); p, n = m[..., :2].copy(), m[..., 2:].copy(); a, b = dep(A) < .12 * d, dep(C) < .12 * d
    m[b & ~a, 2:] = 3 * p[b & ~a]; m[a & ~b, :2] = 3 * n[a & ~b]; m[a & b] = 0; return m
def _mend(r):
    """두 열쇠 모두 못 본 점(가까운 물체 둘레의 한 줄)을 film 은 '덮였다(1)' 로 채운다. 배경이 투명하면 그것이 검은 점선 테두리가 된다. 둘레의 보이는 점들로 빛·덮는 정도·깊이·움직임을 함께 메운다"""
    a, z, m = r.get('a'), r['z'], r['m']; no = (z == 1e5) & (np.abs(m).max(2) == 0)
    if a is None or not no.any(): return r
    ok = (~no).astype('f4'); left = no.copy(); c = r['rgb'].copy(); a = a.copy(); m = m.copy(); z = z.copy(); far = np.where(no | (z > 9e4), 0, z).astype('f4')
    for s in (.9, 2., 5., 14.):
        w = cv2.GaussianBlur(ok, (0, 0), s); hit = left & (w > (.10 if s < 14 else 1e-3))
        if hit.any():
            q = np.maximum(w[hit], 1e-4); g = lambda x: cv2.GaussianBlur(x * (ok if x.ndim == 2 else ok[..., None]), (0, 0), s)[hit]; a[hit] = g(a.astype('f4')) / q; c[hit] = g(c) / q[:, None]; m[hit] = g(m) / q[:, None]; n = 2 * int(2 * s + 1) + 1; d = cv2.dilate(far, np.ones((n, n), np.uint8))[hit]; z[hit] = np.where((d > 0) & (a[hit] > .5), d, 1e5); left &= ~hit
        if not left.any(): break
    return dict(r, a=np.clip(a, 0, 1), rgb=c, z=z, m=m)
def _keep(r):
    if r.get('a') is not None:
        _REG[id(r['rgb'])] = (r['rgb'], r['a'])
        while len(_REG) > 6: del _REG[next(iter(_REG))]
    return r
def use(shots):
    T = FL.T; sh, bt, st = FL.shoot, T.between, T.steady
    def shoot(*a, **k): L = sh(*a, **k); _LAST['a'] = L['a']; return L
    FL.np = _Np(); FL.shoot = shoot; T.between = lambda *a, **k: _keep(_mend(bt(*a, **k))); T.steady = lambda *a, **k: _keep(st(*a, **k))
    for s in shots.values():
        s['post'] = (lambda q: lambda S, L, t: q(S, dict(L, a=_REG[id(L['rgb'])][1]) if id(L['rgb']) in _REG else L, t))(s['post'])
    return shots
