"""play: '불씨 그림'(글 없는 작은 장면)을 위한 작은 무대. 여기서 그린 2~3초 영화를 덱에서 빛 알갱이 6만 개가 따라 그린다.
  import play as P
  S = P.stage(wide=4., at=(0, 0, 1.))        검은 무대. 가로로 보이는 폭(m), 바라보는 곳. 카메라는 -y 쪽에서 +y 를 본다(yaw 로 돌리고 pitch 로 내려다본다)
  ... 물건과 사람을 세운다 (K.mesh, K.tubes, actors.actor ...) ...
  P.write('c04-bus', 2.6, pose)              pose(t): t 초의 자세. 384x256 그림을 30 장/초로 그려 film/ember/c04-bus/ 에 두고 look/c04-bus.jpg(차례 그림), look/c04-bus.mp4 를 만든다
                                             왼쪽 = 색(배경은 새까맣게), 오른쪽 = 깊이(가까울수록 밝다, 배경 0)
알갱이는 '밝은 곳'에 모인다. 그래서: 배경은 검정, 몸은 옆빛과 뒤빛으로 밝게, 어두운 옷도 테두리는 빛나게. 가는 것(끈, 줄)은 두껍게. 한 장면에 주인공 하나, 몸짓 하나."""
import os, sys, math, time, subprocess; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets') if Y + d not in sys.path]
import numpy as np, cv2, bpy, k26 as K
W, H, FPS = 384, 256, 30; CAM = {}; SIZE = dict(wide=(384, 256), tall=(256, 384), band=(1024, 128)); Q = 1. if '--try' in sys.argv else 1.5      # 마지막 그림은 1.5배로 크게(576x384). --try 는 작게
def _wait(need=900):
    """작은 장면은 메모리를 적게 쓴다(0.4 GB 안팎). 자리가 아주 없을 때만 기다린다"""
    f = lambda: int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1]) // 1024; t = time.time()
    while f() < need and time.time() - t < 600: time.sleep(1.5)
def stage(wide=4., at=(0, 0, 1.), yaw=0., pitch=5., lens=60., spp=10, key=1., rim=1., fill=1., cool=(.72, .84, 1.), warm=(1., .93, .82), threads=2, w=W, h=H, size=None):
    """무대와 빛 셋: 왼쪽 앞 위의 큰 빛, 뒤에서 오는 센 테두리 빛 둘(오른쪽 따뜻한 빛, 왼쪽 찬 빛)"""
    """size: 'wide' 384x256, 'tall' 256x384(세로), 'band' 1024x128(긴 띠). wide(m)는 언제나 가로 폭"""
    if size: w, h = SIZE[size]; lens = lens * (1.5 if size == 'tall' else 1)
    _wait(); K._room.done = 1; K.start(int(w * Q), int(h * Q), spp, threads=threads, bounces=2, clamp=4.); s = K.SC(); s.cycles.sample_clamp_direct = 6; at = np.asarray(at, float)
    D = wide / 2 / (18 / lens); a, b = math.radians(yaw), math.radians(pitch); loc = at + D * np.array([math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)])
    K.camera(tuple(loc), tuple(at), lens=lens); CAM.update(at=at, D=D, wide=wide, loc=loc); u = max(wide, wide * h / w * 1.2) / 4 if size != 'band' else wide * h / w * 1.5 / 4; r = np.array([math.cos(a), math.sin(a), 0]); f = np.array([-math.sin(a), math.cos(a), 0]); L = lambda *q: tuple(at + u * (q[0] * r + q[1] * f + np.array([0, 0, q[2]])))
    e = 260 * u * u; K.light('AREA', L(-3.4, -1.7, 4.2), tuple(at), e * .30 * key, warm, 1.6 * u, cam=False); K.light('AREA', L(3.2, 2.8, 2.6), tuple(at), e * 2.6 * rim, warm, 1. * u, cam=False); K.light('AREA', L(-3.2, 3.0, 1.2), tuple(at), e * 1.8 * rim, cool, 1. * u, cam=False); K.light('AREA', L(.5, -4.5, .6), tuple(at), e * .020 * fill, (1, 1, 1), 3 * u, cam=False)
    return s
def clay(name='clay', col=(.8, .78, .74), rough=.55, glow=0.): return K.plain(name, tuple(col), rough, Emission_Color=tuple(col), Emission_Strength=glow)   # 무광. glow > 0 이면 스스로 빛난다
def picture(L, near, far, ev=0., gamma=2.2):
    """색 | 깊이 (0..1). 밝은 곳은 색을 잃지 않게 눅인다"""
    c = np.maximum(L['rgb'], 0) * 2 ** ev; m = c.max(2, keepdims=True); c = c / np.maximum(m, 1e-6) * (1 - np.exp(-1.25 * m)); a = np.clip(L['a'], 0, 1)[..., None] if 'a' in L else 1
    z = np.clip(1 - (L['z'] - near) / max(far - near, 1e-6), 0, 1) * .88 + .12; z = np.where(L['z'] > 9e4, 0, z); return np.concatenate([np.clip(c, 0, 1) ** (1 / gamma), np.repeat(z[..., None], 3, 2).astype(np.float32)], 1)
def write(name, sec, pose, fps=FPS, deep=None, ev=0., only=None, cols=6, w=None, after=None):
    """deep: 깊이로 나눌 앞뒤 거리(m). 없으면 폭의 0.6. only: 이 초들만 그려 look/<이름>-try.jpg (빠른 확인). after(rgb, t): 그림을 손볼 곳"""
    n = round(sec * fps); q = (deep or CAM['wide'] * .6) / 1.; near, far = CAM['D'] - q, CAM['D'] + q; ks = [round(t * fps) for t in only] if only else range(n); d = f'{Y}/film/ember/{name}'; os.makedirs(d, exist_ok=True); C = []; t0 = time.time()
    for i in ks:
        if not only and '--resume' in sys.argv and os.path.exists(f'{d}/{i:04d}.png') and os.path.getmtime(f'{d}/{i:04d}.png') > os.path.getmtime(sys.argv[0]): C.append(cv2.imread(f'{d}/{i:04d}.png')); continue      # --resume: 끊긴 데서 이어서(장면 파일을 고친 뒤의 그림만)
        pose(i / fps); bpy.context.view_layer.update(); L = draw(); L['rgb'] = after(L['rgb'], i / fps) if after else L['rgb']; im = np.uint8(np.clip(picture(L, near, far, ev), 0, 1)[..., ::-1] * 255 + .5); C.append(im)
        if not only: cv2.imwrite(f'{d}/{i:04d}.png', im)
    pick = C if only else [C[j] for j in np.unique(np.linspace(0, n - 1, 12).round().astype(int))]; g = [cv2.putText(np.ascontiguousarray(p[:, :p.shape[1] // 2]), f'{(ks[j] if only else round(np.linspace(0, n - 1, 12)[j])) / fps:.2f}', (6, 16), 0, .45, (200, 200, 200), 1, cv2.LINE_AA) for j, p in enumerate(pick)]
    while len(g) % cols: g.append(np.zeros_like(g[0]))
    out = f"{Y}/look/{name}{'-try' if only else ''}.jpg"; cv2.imwrite(out, np.vstack([np.hstack(g[j:j + cols]) for j in range(0, len(g), cols)]), [1, 88])
    if not only:
        for f in os.listdir(d):
            if f.endswith('.png') and int(f[:4]) >= n: os.remove(f'{d}/{f}')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{d}/%04d.png', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '18', f'{Y}/look/{name}.mp4'], check=True)
    print(f'{name}: {len(C)}장 {time.time() - t0:.0f}초 -> {out}', flush=True)
def draw():
    """--fast: 찰흙 물감과 넓은 빛·점 빛뿐인 장면은 빠른 그리개(k/fast.py, 계산 1/8)로 그린다. 모르는 것이 있으면 까닭을 적고 느린 그리개로 돌아간다. 쓰기 전에 k/fastcmp.py 로 한 순간을 견줘 본다"""
    if '--fast' in sys.argv and not getattr(draw, 'no', 0):
        try: import fast; return fast.shoot()
        except SystemExit as e: draw.no = 1; print(e, '-> 느린 그리개로 그린다', flush=True)
    return K.shoot()
def ease(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def keys(t, *k):
    """keys(t, (0, 값), (.5, 값) ...): 사이를 부드럽게 이은 값(숫자나 배열)"""
    if t <= k[0][0]: return np.asarray(k[0][1], float) * 1.
    for (a, p), (b, q) in zip(k, k[1:]):
        if t <= b: return np.asarray(p, float) + (np.asarray(q, float) - np.asarray(p, float)) * ease(t, a, b)
    return np.asarray(k[-1][1], float) * 1.
