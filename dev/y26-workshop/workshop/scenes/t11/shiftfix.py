"""Cycles 의 Vector 층은 렌즈 틀 밀기(shift)의 변화를 재지 않는다: 잰 움직임에 더해 준다. film.py 가 스스로 하면(FL.SHIFT) 아무 일도 하지 않는다"""
import numpy as np, film as FL, k26 as K
BOX = {}                                                     # pose 가 부를 때마다 S 를 담아 둔다(그물을 다시 만들지 않고 카메라 자리만 다시 재려고)
def install():
    if getattr(FL, 'SHIFT', False) or getattr(FL.shoot, 'shift', False): return
    old = FL.shoot
    def shoot(vector=True):
        L = old(vector)
        if not vector: return L
        sc = K.SC(); i = sc.frame_current; S = BOX.get('S', {}); f = S.get('fast'); S['fast'] = True; q = []
        for j in (i - 1, i + 1, i): sc.frame_set(j); c = sc.camera.data; q.append((c.shift_x, c.shift_y))
        S['fast'] = f; (x0, y0), (x2, y2), (x1, y1) = q; w = L['z'].shape[1]; ok = ~((np.abs(L['m']).max(2) < 1e-6) | (L['z'] > 9e4)); L['m'] = L['m'] + ok[..., None] * (np.array([x0 - x1, y1 - y0, x1 - x2, y2 - y1], np.float32) * w); return L
    shoot.shift = True; FL.shoot = shoot
