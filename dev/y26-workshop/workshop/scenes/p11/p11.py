"""11장 10월: 새파란 대낮, 물 깔린 광장에 선 높이 40 m 돌 ㅇ. 그 한가운데를 로켓이 뚫고 오른다."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', HERE]
import k26 as K, people, glyphs, sky11, grove, gam, numpy as np, bpy, cv2
from scipy import ndimage as ndi
CIRCLE = (468, 322, 232); QUIET = [(760, 60, 1240, 470)]; PERIOD = None
LOOK = dict(ev=-.15, bloom=.06, thresh=1.6, vignette=.18, sat=1.20); START = dict(world=(.2, .4, .9), bounces=5)
R_OUT, R_IN, DEEP = 20., 14.8, 6.                              # 돌고리: 바깥 반지름, 안 반지름, 앞뒤 두께 (m)
LENS = 24; F = LENS / 36 * 1280; HC = 2.7; PX = CIRCLE[2] / R_OUT; D = F / PX           # 앞면에서 1 m = 11.6 px, 카메라까지 73.6 m
SINK = .25; ZC = R_OUT - SINK; CAMX = (640 - CIRCLE[0]) / PX; HOR = CIRCLE[1] + (ZC - HC) * PX   # 고리는 25 cm 잠겨 선다
def at(px, py, d): """화면 자리와 앞쪽 거리(m) -> 월드"""; return np.array([CAMX + (px - 640) * d / F, d - D, HC + (HOR - py) * d / F])
FLAME = (700, 611); MEK = 1.07; MED = F * (HC - .8306 * MEK) / (FLAME[1] - HOR)                  # 등불 자리, '나'의 크기, 거리 17 m (키 92 px)
SUN_E, SUN_F = math.radians(12.5), math.radians(12.5); SUN = np.array([-math.cos(SUN_E) * math.cos(SUN_F), -math.cos(SUN_E) * math.sin(SUN_F), math.sin(SUN_E)]); AMB = .62                       # 왼쪽에서 비스듬히 드는 낮은 해, 그늘에 드는 하늘빛의 세기
CAM = dict(loc=(CAMX, -D, HC), look=(CAMX, 0, HC), lens=LENS, shift=(0., (HOR - 360) / 1280), roll=0.)
ROCKET_D = 480.; TAILY = 358; RS, FAT = 2.09, 1.36; RK = F / ROCKET_D                                                  # 로켓까지의 거리, 노즐 끝의 y, 배율, 몸통만 더 굵게, 거기서 1 m 의 px

# ---------------------------------------------------------------- 돌고리
UW, UH = 28 * 300, 400                                                                     # 고리를 편 그림(열 = 각도, 행 = 안 -> 밖)
def stone_maps():
    """고리의 겉: (높이, 때) 0..1. 돌마다 결의 방향이 다른 정 자국, 다듬은 테두리, 글자 둘레의 고른 자리, 위에서 흘러내린 비 자국"""
    f = os.path.join(HERE, 'stone.jpg')
    if os.path.exists(f): a = cv2.imread(f).astype(np.float32) / 255; return a[..., 0], a[..., 1]
    rg = np.random.default_rng(21); g = cv2.resize(glyphs.band(300, R_OUT - R_IN, (R_OUT + R_IN) / 2), (UW, UH), interpolation=cv2.INTER_AREA); m = UH / (R_OUT - R_IN); h = np.zeros((UH, UW), np.float32); y, x = np.mgrid[0:UH, 0:UW].astype(np.float32); cell = x / 300; jd = np.abs(cell - np.round(cell)) * 2 * math.pi * (R_IN + y / m) / 28; ed = np.minimum(np.minimum(y / m, R_OUT - R_IN - y / m), jd)
    for i in range(28):
        psi = rg.uniform(-.9, .9) + (math.pi / 2 if rg.random() < .35 else 0); lay = np.zeros((UH, 300 + 80), np.float32)
        for _ in range(2300): cx, cy = rg.uniform(0, 380), rg.uniform(0, UH); a = psi + rg.normal(0, .13); L_ = rg.uniform(.16, .52) * m / 2; c = math.cos(a) * L_, math.sin(a) * L_; cv2.line(lay, (int((cx - c[0]) * 8), int((cy - c[1]) * 8)), (int((cx + c[0]) * 8), int((cy + c[1]) * 8)), float(rg.uniform(.25, 1.)), int(rg.integers(2, 6)), cv2.LINE_AA, 3)
        h[:, i * 300:(i + 1) * 300] = lay[:, 40:340]
    halo = np.clip(1 - cv2.distanceTransform((g < .3).astype(np.uint8), cv2.DIST_L2, 5) / (.17 * m), 0, 1); smooth = np.clip((ed - .16) / .07, 0, 1) * (1 - .9 * halo); nz = lambda sy, sx: (lambda a: a / a.std())(cv2.resize(rg.standard_normal((max(int(UH / sy), 4), int(UW / sx))).astype(np.float32), (UW, UH), interpolation=cv2.INTER_CUBIC)); H = .5 - .34 * (cv2.GaussianBlur(h, (0, 0), .9) - .45) * smooth + .035 * nz(3, 3) + .03 * nz(14, 14)
    th = math.pi / 2 - (x + .5) / UW * 2 * math.pi; r = R_IN + y / m; X, Z = r * np.cos(th), r * np.sin(th); T = lambda fx, fz, sd: cv2.remap(cv2.GaussianBlur(np.random.default_rng(sd).standard_normal((512, 2048)).astype(np.float32), (0, 0), 1.6), ((X * fx) % 2046).astype(np.float32), ((Z * fz + 40 * sd) % 510).astype(np.float32), cv2.INTER_LINEAR) / .18
    run = .55 * T(9., .55, 1) + .45 * T(22., 1.1, 2); run = np.clip((run - .35) / 1.5, 0, 1); soak = np.clip(.5 + .5 * T(1.3, .8, 3), 0, 1); top = np.clip((R_OUT - r) / 5.2, 0, 1); dirt = run * (.25 + .75 * soak) * np.where(Z > 0, 1 - .55 * top, .45 + .55 * top) + .35 * np.exp(-(jd / .05) ** 2) + .42 * g + .05 * np.abs(nz(5, 5)) + .06 * np.clip(nz(60, 60), 0, 2); cv2.imwrite(f, np.stack([np.clip(H, 0, 1), np.clip(dirt, 0, 1), np.repeat(rg.random(28), 300)[None].repeat(UH, 0)], -1) * 255, [cv2.IMWRITE_JPEG_QUALITY, 93]); return stone_maps()
def ring_uv():
    """꼭짓점마다 (각도 0..1, 안→밖 0..1, 옆면 0/1)"""
    u = (np.arange(NA) + .5) / NA; v = np.concatenate([np.linspace(0, 1, NF), np.linspace(1, 0, NS), np.linspace(1, 0, NB), np.linspace(0, 1, NI)]); return np.stack([np.tile(u, len(v)), np.repeat(v, NA), np.repeat(np.arange(len(v)) >= NF, NA)], 1).astype(np.float32)
NA, NF, NS, NB, NI = 28 * 120, 112, 26, 18, 44
def ring_data():
    f = os.path.join(HERE, 'ring.npz')
    if os.path.exists(f): z = np.load(f); return {k: z[k].astype(np.float32) for k in z}
    g = glyphs.band(120, R_OUT - R_IN, (R_OUT + R_IN) / 2); g = cv2.resize(g, (NA, NF), interpolation=cv2.INTER_AREA); g = np.roll(g, 0, 1); rg = np.random.default_rng(4)
    n = lambda s, w=1: ndi.gaussian_filter(rg.standard_normal((NF, NA)), s, mode=('nearest', 'wrap'))
    big = n((14, 40)); big /= big.std(); mid = n((3, 6)); mid /= mid.std(); fine = n((.8, 1.2)); fine /= fine.std(); np.savez_compressed(f, glyph=(g * 255).astype(np.uint8), big=big.astype(np.float16), mid=mid.astype(np.float16), fine=fine.astype(np.float16)); return ring_data()
def ring_verts(r_in=R_IN, r_out=R_OUT, deep=DEEP, carve=.26):
    """고리의 꼭짓점. 안·바깥 반지름을 바꿔도 그물의 짜임은 같다"""
    d = ring_data(); th = math.pi / 2 - (np.arange(NA) + .0) / NA * 2 * math.pi; rb = .32; q = np.linspace(0, 1, NF)
    r = r_in + (r_out - r_in) * q; e = np.minimum(r - r_in, r_out - r); y = np.where(e < rb, rb - np.sqrt(np.maximum(rb ** 2 - (rb - np.minimum(e, rb)) ** 2, 0)), 0.)
    cell = np.arange(NA) / 120.; jd = np.abs(cell - np.round(cell)) * 120 * (2 * math.pi * 17.4 / NA); joint = np.exp(-(jd / .055) ** 2)[None]; soft = np.clip(1 - jd / .30, 0, 1)[None] ** 2
    ed = np.clip(e / .5, 0, 1)[:, None]; tone = np.random.default_rng(8).normal(0, 1, 28)[np.floor(cell).astype(int) % 28][None]
    Yf = y[:, None] + carve * d['glyph'] / 255. * ed + .14 * joint + .025 * soft + .012 * d['big'] + .006 * d['mid'] + .003 * d['fine'] + .014 * tone * ed
    Rf = np.broadcast_to(r[:, None], Yf.shape); s = np.linspace(0, 1, NS + 2)[1:-1]; Yo = rb + (deep - 2 * rb) * s; Ro = np.full(NS, r_out)[:, None] - .08 * joint - .008 * np.abs(np.random.default_rng(3).normal(0, 1, (NS, NA))); Yo = np.broadcast_to(Yo[:, None], Ro.shape)
    rb_ = np.linspace(r_out, r_in, NB); eb = np.minimum(rb_ - r_in, r_out - rb_); Yb = deep - np.where(eb < rb, rb - np.sqrt(np.maximum(rb ** 2 - (rb - np.minimum(eb, rb)) ** 2, 0)), 0.); Yb = np.broadcast_to(Yb[:, None], (NB, NA)); Rb = np.broadcast_to(rb_[:, None], (NB, NA))
    s = np.linspace(1, 0, NI + 2)[1:-1]; Yi = rb + (deep - 2 * rb) * s; Ri = np.full((NI, NA), r_in) + .012 * np.sin(np.arange(NA) / NA * 2 * math.pi * 56)[None] + .010 * np.sin(s * 40)[:, None]; Yi = np.broadcast_to(Yi[:, None], Ri.shape)
    Rr = np.concatenate([Rf, Ro, Rb, Ri]); Yy = np.concatenate([Yf, Yo, Yb, Yi]); return np.stack([Rr * np.cos(th), Yy, Rr * np.sin(th)], -1).reshape(-1, 3).astype(np.float32)
def ring_size(S, r_in, r_out):
    """손잡이: 고리의 안·바깥 반지름(m)을 바꾼다. 아래 끝은 늘 땅에 닿는다"""
    if (r_in, r_out) != (S['r_in'], S['r_out']): K.move(S['ring'], ring_verts(r_in, r_out)); S['ring'].location = (0, 0, r_out - SINK); S['r_in'], S['r_out'] = r_in, r_out
def ring_faces():
    n = NF + NS + NB + NI; a = np.arange(n)[:, None] * NA + np.arange(NA)[None]; b = np.roll(a, -1, 1); c = np.roll(b, -1, 0); d = np.roll(a, -1, 0); return np.stack([a, b, c, d], -1).reshape(-1, 4), np.repeat((np.arange(n) >= NF + NS + NB - 1).astype(np.int32), NA)
def m_stone():
    """흰 화강암: 정으로 쪼은 결, 검은 알갱이, 위에서 흘러내린 비 자국"""
    n = K.N('granite'); H, A = stone_maps(); im = n('TexImage', Vector=n('Attribute', attribute_name='pol').outputs['Vector']); i = bpy.data.images.new('stone', UW, UH, alpha=False); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.stack([H, A, 0 * H, 0 * H + 1], -1).astype(np.float32).ravel()); i.update(); i.pack(); im.image = i; im.extension = 'EXTEND'; s = n('SeparateColor', [im.outputs[0]])
    c = n.coord('Object'); big = n('TexNoise', Vector=c, Scale=.22, Detail=4, Roughness=.6); mid = n('TexNoise', Vector=c, Scale=2.2, Detail=5, Roughness=.7); speck = n('TexNoise', Vector=c, Scale=16., Detail=2, Roughness=.6)
    col = n.mix(big.outputs[0], (.66, .60, .52), (.76, .72, .66)); col = n.mix(n.map(mid.outputs[0], .45, .70, 0., .6), col, (.66, .60, .51)); col = n.mix(n.map(speck.outputs[0], .60, .70, 0., .55), col, (.22, .21, .21)); col = n.mix(n.math('MULTIPLY', s.outputs[1], .78), col, (.20, .19, .175))
    h = n.math('ADD', s.outputs[0], n.math('MULTIPLY', speck.outputs[0], .05)); return n.out(n.bsdf(Base_Color=col, Roughness=.8, Specular_IOR_Level=.3, Normal=n.bump(h, .8, .075)))
def m_gold():
    """안쪽의 금: 금박 조각의 이음매, 문질러 흐린 자리, 지평선의 빛과 불기둥이 길게 비친다"""
    n = K.N('gold'); c = n.coord('Object'); p = n('SeparateXYZ', [n('Attribute', attribute_name='pol').outputs['Vector']]); y = n('SeparateXYZ', [c]).outputs[1]; v = n('CombineXYZ', [n.math('MULTIPLY', p.outputs[0], 96.), n.math('MULTIPLY', y, 1.02), 0.]); br = n('TexBrick', Vector=v, Scale=1., Color1=(.80, .80, .80), Color2=(1.12, 1.12, 1.12), Mortar=(.35, .35, .35)); br.inputs['Brick Width'].default_value = 1.; br.inputs['Row Height'].default_value = 1.; br.inputs['Mortar Size'].default_value = .012; br.offset = 0.
    a = n('TexNoise', Vector=c, Scale=.8, Detail=4); f = n('TexNoise', Vector=c, Scale=5., Detail=4); col = n.mix(1., n.mix(f.outputs[0], (1., .50, .11), (1., .66, .24)), br.outputs[0], 'MULTIPLY'); b = n.bump(a.outputs[0], .16, .3, n.bump(f.outputs[0], .14, .03))
    R_ = n('VectorMath', [n('TexCoord').outputs['Reflection'], n('VectorMath', [n('VectorMath', [n('TexNoise', Vector=c, Scale=1.1, Detail=4).outputs['Color'], (.5, .5, .5)], operation='SUBTRACT'), (.16, .0, .20)], operation='MULTIPLY')], operation='ADD'); q = n('SeparateXYZ', [R_]); G = lambda s, m, w: n.math('EXPONENT', n.math('MULTIPLY', n.math('POWER', n.math('DIVIDE', n.math('SUBTRACT', s, m), w), 2.), -1.))
    hor = n.math('MULTIPLY', G(q.outputs[2], .02, .15), 1.25); fl = n.math('MULTIPLY', G(q.outputs[0], .10, .035), 5.); em = n('Emission', Color=n.mix(1., col, (1., .80, .55), 'MULTIPLY'), Strength=n.math('ADD', n.math('ADD', hor, fl), .10))
    return n.out(n('AddShader', [n.bsdf(Base_Color=col, Metallic=1., Roughness=n.map(a.outputs[0], .3, .7, .14, .34), Normal=b), em]))
# ---------------------------------------------------------------- 로켓
def lathe(name, prof, mat, n=64, loc=(0, 0, 0)):
    p = np.asarray(prof, float); t = np.linspace(0, 2 * math.pi, n, endpoint=False); v = np.stack([p[:, :1] * np.cos(t), p[:, :1] * np.sin(t), np.repeat(p[:, 1:2], n, 1)], -1).reshape(-1, 3); o = K.mesh(name, v, people.grid_faces(n, len(p)), mat); o.location = loc; return o
def taegeukgi(h=360, ss=3):
    """태극기(규격: 가로 3, 세로 2, 태극 지름 = 세로의 반, 괘는 대각선 위 태극에서 지름의 1/4 떨어진 곳). 건 왼쪽 위, 감 오른쪽 위, 리 왼쪽 아래, 곤 오른쪽 아래"""
    H_, W_ = h * ss, h * ss * 3 // 2; y, x = np.mgrid[0:H_, 0:W_].astype(np.float32); x = (x + .5) / H_ * 2 - 1.5; y = 1 - (y + .5) / H_ * 2; th = math.atan2(2, 3); a = x * math.cos(th) - y * math.sin(th); b = x * math.sin(th) + y * math.cos(th)           # a: 왼쪽 위 -> 오른쪽 아래, b: 그 위쪽
    img = np.ones((H_, W_, 3), np.float32); red, blue, blk = np.array([205, 46, 58]) / 255, np.array([0, 71, 160]) / 255, np.array([0, 0, 0.]); disc = a * a + b * b < .25; r_ = ((b > 0) | ((a + .25) ** 2 + b * b < .0625)) & ~((a - .25) ** 2 + b * b < .0625); img[disc & r_] = red; img[disc & ~r_] = blue
    for sx, sy, bars in ((-1, 1, (1, 1, 1)), (1, 1, (0, 1, 0)), (-1, -1, (1, 0, 1)), (1, -1, (0, 0, 0))):                                                  # 1 = 이어진 막대, 0 = 끊어진 막대
        u = x * sx * math.cos(th) + y * sy * math.sin(th) - 11 / 12; v = -x * sx * math.sin(th) + y * sy * math.cos(th)                               # u: 가운데에서 모서리로, v: 막대가 뻗는 쪽
        for k, full in zip((-1, 0, 1), bars): img[(np.abs(u - k * .125) < 1 / 24) & (np.abs(v) < .25) & (np.abs(v) > (-1 if full else 1 / 48))] = blk
    return img.reshape(h, ss, h * 3 // 2, ss, 3).mean((1, 3))
R1 = 2.02                                                                                    # 1단의 반지름(m): 태극기가 크게 놓이도록 굵다
def hangul(word='대한민국', px=128, fat=.020):
    """세로로 쌓은 글자(바탕 0, 먹 1). Blender 에 든 Noto Sans CJK(OFL) 를 고르게 살찌워 굵은 고딕으로 쓴다. 한 번 그려 word.npz 에 둔다"""
    p = os.path.join(HERE, 'word.npz')
    if os.path.exists(p): return np.load(p)['a'].astype(np.float32) / 255
    from PIL import Image, ImageDraw, ImageFont; f = ImageFont.truetype(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'Noto Sans CJK Regular.woff2'), 800); R = []; g = round(px * .10)
    for c in word: im = Image.new('L', (1100, 1200), 0); ImageDraw.Draw(im).text((150, 0), c, font=f, fill=255); d = ndi.distance_transform_edt(np.asarray(im) < 128) < fat * 800; y, x = np.nonzero(d); q = d[y.min():y.max() + 1, x.min():x.max() + 1].astype(np.float32); R.append(np.pad(cv2.resize(q, (px, px), interpolation=cv2.INTER_AREA), ((0, g if len(R) < len(word) - 1 else 0), (0, 0))))
    np.savez_compressed(p, a=(np.concatenate(R) * 255).round().astype(np.uint8)); return hangul(word)
def decal(name, z0, z1, w, mat, r=R1 + .012, n=41):
    """몸통 앞에 붙은 그림: 카메라에서 보아 가로로 고르게 놓인다(둥근 몸통에 눌려 보이지 않게). w = 화면에서의 너비(m)"""
    x = np.linspace(-.5, .5, n) * w; q = np.stack([x, -np.sqrt(r * r - x * x)], 1); v = np.concatenate([np.c_[q, np.full(n, z)] for z in (z0, z1)]); uv = np.concatenate([np.stack([np.linspace(0, 1, n), 0 * x + g], 1) for g in (0., 1.)]); return K.mesh(name, v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mat, uv=uv)
def livery():
    """1단 앞면: 태극기와 그 아래 세로 글씨 '대한민국'"""
    w = 3.5; h = w * FAT / 1.5; m = K.N('taegeukgi'); t = m('TexImage', Vector=m('UVMap')); a = taegeukgi(); e = 5; a[:e] = a[-e:] = a[:, :e] = a[:, -e:] = .42; t.extension = 'EXTEND'; t.image = K.image(cv2.resize(a, (270, 180), interpolation=cv2.INTER_AREA), 'taegeukgi rocket'); z = 21.0; P = [decal('taegeukgi', z - h, z, w, m.out(m.bsdf(Base_Color=t.outputs['Color'], Roughness=.55, Specular_IOR_Level=.12)))]
    T = hangul(); lw = 2.25; lh = lw * FAT * T.shape[0] / T.shape[1]; m = K.N('daehanminguk'); t = m('TexImage', Vector=m('UVMap')); t.extension = 'EXTEND'; t.image = K.image(np.repeat(T[..., None], 3, 2), 'daehanminguk'); t.image.colorspace_settings.name = 'Non-Color'; z -= h + .95; return P + [decal('daehanminguk', z - lh, z, lw, m.out(m.bsdf(Base_Color=m.mix(t.outputs['Color'], WHITE, (.006, .009, .022)), Roughness=.55, Specular_IOR_Level=.12)))]
WHITE = (.86, .87, .88)
def rocket():
    """상표 없는 흰 3단 로켓. 원점 = 노즐 끝, 위(+z). 길이 47 m"""
    root = people._empty('rocket', 5); w = K.plain('rocket white', WHITE, .32); k = K.plain('rocket dark', (.045, .05, .06), .5); g = K.plain('rocket steel', (.32, .33, .35), .35, .9)
    parts = [lathe('stage1', [(R1 - .07, 1.6), (R1, 1.9), (R1, 22.), (R1 - .03, 22.3)], w), lathe('inter1', [(R1 + .01, 22.2), (R1 + .01, 24.0), (1.36, 26.4)], k), lathe('stage2', [(1.36, 26.1), (1.36, 33.6)], w), lathe('inter2', [(1.38, 33.5), (1.38, 35.1)], k), lathe('stage3', [(1.36, 35.), (1.36, 38.4)], w), lathe('fairing', [(1.36, 38.4), (1.42, 38.9), (1.42, 41.8)] + [(1.42 * math.cos(a) ** .85, 41.8 + 5.2 * math.sin(a)) for a in np.linspace(.05, math.pi / 2 - .02, 16)], w)]
    parts += [lathe(f'band{i}', [(R1 + .015, z), (R1 + .015, z + h)], k) for i, (z, h) in enumerate(((1.9, .5), (21.75, .3)))]
    parts += [lathe(f'nozzle{i}', [(.38, 1.7), (.45, 1.2), (.68, .5), (.80, 0.), (.73, .05), (.55, .6)], g, 32, (1.0 * math.cos(a), 1.0 * math.sin(a), 0)) for i, a in enumerate(np.arange(4) * math.pi / 2 + math.pi / 4)]
    for i in range(4): a = i * math.pi / 2 + math.pi / 4 * (1.12 if i % 2 else .88); v = [(q, g_ * .06, z) for g_ in (-1, 1) for q, z in ((1.95, 1.7), (3.3, 1.2), (3.3, 2.7), (1.95, 5.6))]; o = K.mesh(f'fin{i}', v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], w, smooth=False); o.rotation_euler[2] = a; parts.append(o)
    parts += livery()
    for o in parts: o.parent = root
    return root
def flame(length=62.):
    """불기둥: 겹겹의 껍질이 빛을 더한다. 노즐 가까이에 충격파 마디"""
    root = people._empty('flame', 4); s = np.linspace(0, 1, 90); z = -length * s
    for i, (w, e, col0, col1, pw) in enumerate(((.46, 11., (1., .74, .34), (1., .46, .10), 1.0), (.76, 4.2, (1., .50, .12), (1., .27, .04), 1.4), (1.12, 1.5, (1., .33, .06), (.9, .17, .02), 1.8))):
        r = w * (1.55 + 2.3 * np.clip(s / .18, 0, 1) ** .7 + 1.1 * s) * (1 - .55 * np.clip((s - .72) / .28, 0, 1) ** 1.5) * (1 + (.05 + .10 * s) * np.sin(s * 34 + i * 1.7) * np.minimum(s * 6, 1)); n = K.N(f'flame{i}'); c = n.coord('Object'); sp = n('SeparateXYZ', [c]); u = n.math('DIVIDE', n.math('MULTIPLY', sp.outputs[2], -1.), length)
        fac = n('LayerWeight', Blend=.5).outputs['Facing']; body = n.math('POWER', n.math('SUBTRACT', 1., fac, clamp=True), pw); tail = n.math('MULTIPLY', n.map(u, .55, 1., 1., 0.), n.map(u, 0., .02)); tex = n('TexNoise', Vector=n('Mapping', [c, None, None, (.55, .55, .12)]), Scale=1., Detail=5, Distortion=.4); q = n.map(tex.outputs[0], .3, .7, .55, 1.35)
        k = n.math('MULTIPLY', n.math('MULTIPLY', body, tail), q)
        if i == 0: d = n.math('MULTIPLY', n.math('ADD', n.math('COSINE', n.math('MULTIPLY', n.math('POWER', u, .82), 95.)), 1.), .5); d = n.math('POWER', d, 2.2); k = n.math('MULTIPLY', k, n.math('ADD', n.map(u, 0., .45, .30, .75), n.math('MULTIPLY', d, n.map(u, 0., .45, 2.6, .15))))
        em = n('Emission', Color=n.mix(u, col0, col1), Strength=n.math('MULTIPLY', k, e)); m = n.out(n('AddShader', [em, n('BsdfTransparent')])); m.cycles.emission_sampling = 'NONE'; o = lathe(f'flame{i}', np.stack([r, z], 1), m, 40); o.parent = root; o.visible_shadow = False
    return root
# ---------------------------------------------------------------- 연기
def smoke_mesh(top=78., seed=6):
    """뭉게뭉게 덩어리진 연기: 큰 덩이에 작은 덩이를 세 겹으로 붙여 녹인 겉면. 원점 = 발사대, 위로 top m"""
    f = os.path.join(HERE, 'smoke.npz')
    if os.path.exists(f): z = np.load(f); return z['v'].astype(np.float32), z['f'].astype(np.int32)
    from skimage.measure import marching_cubes
    rg = np.random.default_rng(seed); B = []
    for z in np.arange(3, top, 2.1): u = z / top; r = 4.4 + 13. * (1 - u) ** 1.15; tw = z * .21; B += [(r * .52 * math.cos(tw + a) + 2.4 * math.sin(z * .06), r * .52 * math.sin(tw + a), z + rg.normal(0, 1.2), r * rg.uniform(.46, .72)) for a in np.arange(5) * 2 * math.pi / 5 + rg.normal(0, .35, 5)]
    for _ in range(170): a = rg.uniform(0, 2 * math.pi); q = rg.uniform(0, 1) ** .7; r = rg.uniform(5, 13) * (1.2 - .6 * q); B.append((q * 116 * math.cos(a), q * 32 * math.sin(a), max(r * .4, rg.uniform(.1, 1) * 36 * (1 - q) ** .6), r))
    B = np.array(B); C = [B]
    for n, k, o in ((10, .44, .80), (8, .42, .82)):                                      # 덩이 위의 덩이
        P = C[-1]; d = rg.normal(0, 1, (len(P) * n, 3)); d[:, 2] = np.abs(d[:, 2]) * .9; d[:, 1] -= .5; d /= np.linalg.norm(d, axis=1)[:, None]; b = np.repeat(P, n, 0); r = b[:, 3] * k * rg.uniform(.65, 1.25, len(b)); C.append(np.c_[b[:, :3] + d * (b[:, 3:4] * o), r])
    A = np.concatenate(C); h = .62; lo = np.array([-134., -46., -1.]); hi = np.array([134., 30., top + 9]); n = np.ceil((hi - lo) / h).astype(int); F_ = np.full(n, 3., np.float32)
    for x, y, z, r in A:
        i0 = np.maximum(((np.array([x, y, z]) - r - 1.3 - lo) / h).astype(int), 0); i1 = np.minimum(((np.array([x, y, z]) + r + 1.3 - lo) / h).astype(int) + 2, n)
        if (i1 <= i0).any(): continue
        g = np.ogrid[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]; d = np.sqrt(sum((q * h + l - c) ** 2 for q, l, c in zip(g, lo, (x, y, z)))) - r; s = tuple(slice(a, b) for a, b in zip(i0, i1)); F_[s] = np.minimum(F_[s], d)
    F_ = ndi.gaussian_filter(F_, .6); v, f_, _, _ = marching_cubes(F_, 0., spacing=(h,) * 3); v += lo; np.savez_compressed(f, v=v.astype(np.float32), f=f_.astype(np.int32)); return smoke_mesh(top)
def m_smoke(top):
    """흰 연기: 햇빛 쪽은 눈부시고 그늘은 푸르다. 가장자리는 풀어지고, 위 끝은 불기둥에서 엉겨 나오며 안에서 주황빛이 밴다"""
    n = K.N('smoke'); c = n.coord('Object'); z = n('SeparateXYZ', [c]).outputs[2]; f = n('TexNoise', Vector=c, Scale=.55, Detail=5, Roughness=.62); v = n('TexVoronoi', Vector=n('VectorMath', [c, n('VectorMath', [f.outputs['Color'], (2.2, 2.2, 2.2)], operation='MULTIPLY')], operation='ADD'), Scale=.26, feature='SMOOTH_F1', Smoothness=.35); b = n.bump(f.outputs[0], .55, 1.3, n.bump(n.math('SUBTRACT', 1., v.outputs[0]), .75, 3.2))
    hot = n.math('POWER', n.map(z, top * .50, top), 2.6); em = n('Emission', Color=n.mix(hot, (1., .27, .05), (1., .50, .14)), Strength=n.math('MULTIPLY', hot, 2.6)); fill = n('Emission', Color=(.74, .50, .62), Strength=.13)
    d = n('MixShader', [.25, n('BsdfDiffuse', Color=(.86, .83, .82), Normal=b), n('BsdfTranslucent', Color=(.86, .83, .82), Normal=b)]); s = n('AddShader', [n('AddShader', [d, em]), fill]); w = n('LayerWeight', Blend=.5).outputs['Facing']; k = n.math('SUBTRACT', f.outputs[0], .5); edge = n.map(n.math('ADD', w, n.math('MULTIPLY', k, .7)), 1.0, .52); thin = n.map(n.math('ADD', z, n.math('MULTIPLY', k, 34.)), top - 1., top - 24.); return n.out(n('MixShader', [n.math('MULTIPLY', edge, thin), n('BsdfTransparent'), s]))
# ---------------------------------------------------------------- 하늘·물
def sky():
    """시월 말 늦은 오후의 하늘(sky11.py): 위쪽만 짙은 파랑, 옅은 금빛, 복숭아빛 지평선. 높고 엷은 구름이 아래에서 빛을 받는다. 그늘에 드는 빛은 구름 없이 조금 약하게"""
    w = K.SC().world; t = w.node_tree; A = lambda k, *l, **q: _link(t, k, l, q); az, el = np.meshgrid(np.linspace(-180, 180, 361), np.linspace(-10, 90, 501)); g = sky11.grad(az, np.maximum(el, 0)); i = _float('sky', g); j = _float('lit', np.repeat(sky11.lit(0 * el[:, :1], np.maximum(el[:, :1], 0)), 4, 1)); d, l = sky11.clouds(); c = bpy.data.images.new('cirrus', d.shape[1], d.shape[0], alpha=False); c.colorspace_settings.name = 'Non-Color'; c.pixels.foreach_set(np.stack([d, l, 0 * d, 0 * d + 1], -1)[::-1].astype(np.float32).ravel()); c.update()
    M = lambda op, a, b=0.: A('Math', a, b, operation=op).outputs[0]; q = A('SeparateXYZ', A('TexCoord').outputs['Generated']); a = M('MULTIPLY', M('ARCTAN2', q.outputs[0], q.outputs[1]), 180 / math.pi); e = M('MULTIPLY', M('ARCSINE', q.outputs[2]), 180 / math.pi); uv = lambda x0, x1, y0, y1: A('CombineXYZ', M('DIVIDE', M('SUBTRACT', a, x0), x1 - x0), M('DIVIDE', M('SUBTRACT', e, y0), y1 - y0), 0.).outputs[0]; T = lambda im, v, ext='EXTEND': A('TexImage', v, image=im, extension=ext, interpolation='Cubic').outputs[0]
    base = T(i, uv(-180.5, 180.5, -10.1, 90.1)); lit = T(j, uv(-180, 180, -10.1, 90.1)); k = A('SeparateColor', T(c, uv(sky11.AZ0, sky11.AZ1, 0., sky11.EL1), 'CLIP')); mix = lambda f, x, y: _mix(t, f, x, y); cl = mix(k.outputs[1], _scale(t, base, .82), lit); col = mix(k.outputs[0], base, cl); b = t.nodes['Background']; t.links.new(col, b.inputs[0]); b.inputs[1].default_value = 1.; f = A('Background', base, AMB); m = A('MixShader', A('LightPath').outputs['Is Diffuse Ray'], b.outputs[0], f.outputs[0]); t.links.new(m.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_WORLD').inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
def _link(t, kind, args, props):
    n = t.nodes.new('ShaderNode' + kind); [setattr(n, k, v) for k, v in props.items()]
    for p, v in zip(n.inputs, args): t.links.new(v, p) if isinstance(v, bpy.types.NodeSocket) else setattr(p, 'default_value', v)
    return n
def _mix(t, f, x, y): n = t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; I = [i for i in n.inputs if i.enabled]; [t.links.new(v, p) for p, v in zip(I, (f, x, y))]; return next(o for o in n.outputs if o.enabled)
def _scale(t, x, k): n = t.nodes.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; t.links.new(x, n.inputs[0]); n.inputs['Scale'].default_value = k; return n.outputs[0]
def _float(name, a): h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.concatenate([a, np.ones_like(a[..., :1])], 2).astype(np.float32).ravel()); i.update(); i.pack(); return i          # 첫 줄 = 아래
def m_pool():
    """얕은 물이 덮인 돌바닥"""
    n = K.N('pool'); c = n.coord('Object'); br = n('TexBrick', Vector=c, Scale=1., Color1=(.40, .38, .34), Color2=(.50, .475, .43), Mortar=(.05, .05, .055)); br.inputs['Brick Width'].default_value = 1.8; br.inputs['Row Height'].default_value = .9; br.inputs['Mortar Size'].default_value = .012; a = n('TexNoise', Vector=c, Scale=.5, Detail=8, Roughness=.65); col = n.mix(a.outputs[0], (.45, .45, .45), (1.3, 1.3, 1.3)); col = n.mix(1., br.outputs[0], col, 'MULTIPLY')
    w1 = n('TexNoise', Vector=n('Mapping', [c, None, None, (1., 1.6, 1.)]), Scale=.9, Detail=3, Roughness=.5); w2 = n('TexNoise', Vector=n('Mapping', [c, None, None, (1., 1.8, 1.)]), Scale=5., Detail=3); rip = n.bump(w2.outputs[0], .10, .006, n.bump(w1.outputs[0], .16, .03)); return n.out(n.bsdf(Base_Color=col, Roughness=.55, Specular_IOR_Level=.3, Coat_Weight=1., Coat_Roughness=.015, Coat_IOR=1.45, Coat_Normal=rip))
def m_sea():
    n = K.N('sea'); c = n.coord('Object'); w = n('TexNoise', Vector=n('Mapping', [c, None, None, (.6, 1.8, 1.)]), Scale=.12, Detail=9, Roughness=.62); return n.out(n.bsdf(Base_Color=(.012, .05, .085), Roughness=.22, Specular_IOR_Level=.5, Normal=n.bump(w.outputs[0], .5, 1.2)))

STEP0, STEPW, STEPH, STEPN = 54.6, 1.35, .19, 5                                              # 물가 돌계단: 첫 단이 꺾이는 곳(y), 디딤판 너비, 높이, 단 수
def quay():
    """물마당 끝의 물가: 가장자리 긴 돌, 판돌 깐 길, 바다로 내려가는 돌계단(아래로 갈수록 젖고 이끼 낀다)"""
    P = [(46., -.6), (46., .22), (STEP0, .22)]
    for i in range(STEPN): P += [(STEP0 + i * STEPW, .22 - (i + 1) * STEPH), (STEP0 + (i + 1) * STEPW, .22 - (i + 1) * STEPH)]
    V = [(x, y, z) for x in (-260., 290.) for y, z in P]; m = len(P); F_ = [(i, i + m, i + m + 1, i + 1) for i in range(m - 1)]
    s = 40; LX, LY = 64, STEP0 + STEPN * STEPW - 46; w, h = LX * s, int(round(LY * s)); rg = np.random.default_rng(77); y = (np.arange(h) + .5) / s; x = (np.arange(w) + .5) / s; A = np.ones((h, w), np.float32); J = np.zeros((h, w), np.float32); top = STEP0 - 46
    def noise(sx, sy, k): q = ndi.gaussian_filter(np.random.default_rng(k).standard_normal((h // 4 + 1, w // 4)).astype(np.float32), (sy * s / 4, sx * s / 4), mode=('reflect', 'wrap')); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC); return q / q.std()
    rows = [0., 1.0] + list(1.0 + .95 * np.arange(1, 8)) + [top] + [top + STEPW * (i + 1) for i in range(STEPN)]
    for j, (a, b) in enumerate(zip(rows[:-1], rows[1:])):                                            # 줄마다 돌의 길이와 빛깔이 조금씩 다르다
        long = 3.2 if j == 0 or a >= top - .01 else 1.55; k = int(LX / long); e = (np.arange(k) + rg.uniform(-.13, .13, k) + .5 * (j % 2)) * LX / k; i0 = np.searchsorted(e, x) % k; m_ = (y >= a) & (y < b); tone = np.exp(rg.normal(0, .17, k)); tone[rg.random(k) < .08] *= .72; A[m_] *= tone[i0].astype(np.float32); d = np.abs((x[:, None] - e[None] + LX / 2) % LX - LX / 2).min(1); J[m_] = np.maximum(J[m_], np.exp(-(d / .020) ** 2)); J = np.maximum(J, np.exp(-((y - a) / .020) ** 2)[:, None].astype(np.float32))
    st, st2, g = noise(1.6, 1.1, 1), noise(.22, 1.5, 2), noise(.05, .05, 3); A *= np.exp(.20 * st + .10 * st2 + .07 * g).astype(np.float32); C = A[..., None] * np.array([.268, .262, .248], np.float32); wet = np.clip((y[:, None] - top - STEPW * 1.6 + .55 * noise(.9, .3, 4)) / (STEPW * 1.9), 0, 1)[..., None]; C *= 1 - wet * np.array([.62, .54, .60], np.float32); soak = (np.clip(noise(.30, 2.2, 5) - .55, 0, 1) * np.exp(-y / 5.)[:, None])[..., None]; C *= 1 - .55 * soak        # 젖은 아랫단, 물마당에서 넘친 물 자국
    for i in range(STEPN): yn = top + i * STEPW; q = y - yn; C *= (1 - .72 * np.where(q >= 0, np.exp(-np.maximum(q, 0) / .17), 0) + .42 * np.where(q < 0, np.exp(q / .05), 0))[:, None, None]    # 단 밑의 그늘과 닳아 밝은 모서리
    C *= (1 + .30 * np.exp(-((y - .10) / .07) ** 2))[:, None, None]; C *= 1 - .74 * J[..., None]; C[0] = np.array([.075, .080, .078]) * A[0][:, None]                                  # 앞면은 그늘지고 젖었다(맨 앞줄의 빛깔이 앞면에 묻는다)
    im = bpy.data.images.new('quay', w, h, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([C, np.ones_like(C[..., :1])], 2).astype(np.float32).ravel()); im.pack()
    n = K.N('quay'); c = n('SeparateXYZ', Vector=n.coord('Object')); uv = n('CombineXYZ', X=n.math('DIVIDE', c.outputs[0], LX), Y=n.math('DIVIDE', n.math('SUBTRACT', c.outputs[1], 46.), LY)); t = n('TexImage', Vector=uv.outputs[0]); t.image = im; t.extension = 'REPEAT'; big = n('TexNoise', Vector=n.coord('Object'), Scale=.05, Detail=3); col = n.mix(1., t.outputs[0], n.mix(big.outputs[0], (.72, .72, .74), (1.28, 1.27, 1.24)), 'MULTIPLY')
    return K.mesh('curb', V, F_, n.out(n.bsdf(Base_Color=col, Roughness=.72, Specular_IOR_Level=.3)), smooth=False)

# ---------------------------------------------------------------- 사람들, 은행나무, 섬
# 무리: (화면의 x, 카메라에서의 거리 m, [(누구, 옆으로 m, 앞뒤 m, 뒤집음, 몸을 돌린 각도, 옷 빛깔, 깃발)])
GROUPS = [
    (262, 33., [('ride', 0., 0., 0, 4, 'navy', 1), ('phone', .98, .20, 0, -6, 'camel', 0), ('crouch', -1.42, -.25, 0, -12, 'char', 0)]),
    (384, 47., [('pair', 0., 0., 0, 8, 'olive', 0), ('look', 1.75, .9, 1, -14, 'rust', 0)]),
    (470, 58., [('old', -2.10, .1, 0, -6, 'grey', 0), ('cane', -1.25, -.2, 1, 10, 'char', 0), ('hand', .15, .3, 0, 4, 'cream', 0), ('point', 1.75, -.2, 0, -4, 'navy', 1)]),
    (561, 44., [('cheer', 0., 0., 0, 6, 'must', 0), ('phone1', 1.02, .3, 0, -10, 'wine', 0), ('jump', -1.0, -.25, 0, 0, 'navy', 0)]),
    (806, 51., [('shade', -.95, .35, 0, -8, 'blue', 0), ('pocket', .0, .0, 1, 10, 'camel', 0), ('hand', 1.05, .1, 1, 6, 'olive', 0)]),
    (934, 36., [('point', -1.15, .2, 1, 8, 'char', 0), ('phone', -.10, -.1, 0, 0, 'wine', 0), ('ride', 1.05, .35, 1, -8, 'olive', 0)]),
    (1052, 63., [('cheer', -1.3, .0, 1, 4, 'blue', 1), ('look', -.35, .5, 0, 14, 'char', 0), ('pocket', .55, .1, 0, -10, 'cream', 0), ('jump', 1.55, -.3, 1, 0, 'navy', 0)]),
    (1152, 43., [('pair', -.55, 0., 1, -6, 'navy', 0), ('old', 1.25, .4, 1, 8, 'rust', 0)]),
    (1243, 56., [('ride', .0, .0, 0, -4, 'char', 1), ('phone1', -1.05, .2, 1, 6, 'grey', 0)]),
    (128, 66., [('look', -.4, .0, 0, 0, 'camel', 0), ('hand', .7, .4, 0, 6, 'wine', 0)]),
    (205, 88., [('pocket', -1.2, .0, 0, 8, 'char', 0), ('phone1', -.2, .6, 0, -8, 'olive', 0), ('look', .9, .1, 1, 0, 'blue', 0)]),
    (322, 95., [('cheer', -.9, .2, 0, 0, 'wine', 0), ('pair', .5, .0, 0, 8, 'navy', 0)]),
    (741, 92., [('old', -.8, .0, 0, -10, 'olive', 0), ('cane', .1, .2, 0, 10, 'grey', 0), ('look', 1.3, -.4, 1, 0, 'navy', 0)]),
    (872, 101., [('point', -1.4, .0, 0, 0, 'rust', 0), ('look', -.4, .4, 1, 0, 'char', 0), ('phone', .6, .0, 0, 0, 'cream', 0)]),
    (1001, 97., [('crouch', -.6, .0, 1, 0, 'navy', 0), ('shade', .9, .3, 0, 0, 'camel', 0)]),
    (1104, 108., [('ride', -1.6, .0, 0, 0, 'olive', 1), ('look', -.5, .5, 0, 0, 'wine', 0), ('pocket', .5, .0, 1, 0, 'char', 0), ('cheer', 1.7, .4, 0, 0, 'must', 0)]),
    (1199, 90., [('hand', -.5, .0, 0, 0, 'char', 0), ('look', 1.2, .4, 1, 0, 'grey', 0)])]
CLOTHS = dict(navy=(.030, .040, .068), char=(.034, .034, .038), camel=(.155, .088, .040), olive=(.048, .055, .030), rust=(.130, .045, .018), grey=(.105, .100, .098), cream=(.260, .215, .160), must=(.190, .105, .020), wine=(.085, .020, .022), blue=(.052, .078, .112))
def crowd(S, seed=5):
    """물가의 사람들: 얕은 물에 비친 채 서너 명씩 모여 서서 로켓을 올려다본다. 아이를 목말 태운 사람, 가리키는 팔, 손전화를 든 팔. 우리에게는 등을 보인다"""
    import folk; rg = np.random.default_rng(seed); D_ = folk.kinds(); mats = folk.materials(K); base = {}; S['folk'] = []
    for n, (v, f, m) in D_.items(): o = K.mesh('folk ' + n, v, f); [o.data.materials.append(q) for q in mats]; o.data.polygons.foreach_set('material_index', m); o.location = (0, -400, -50); base[n] = o
    for px, d, who in GROUPS:
        for n, dx, dy, flip, turn, col, flag in who:
            x, y = CAMX + (px - 640) * d / F + dx, d - D + dy; a = math.atan2(407 - y, -80 - x) - math.pi / 2 + math.radians(turn); k = rg.uniform(.96, 1.04); o = bpy.data.objects.new(f'folk.{len(S["folk"])}', base[n].data); K.link(o); o.location = (x, y, -.035); o.rotation_euler[2] = a; o.scale = (-k if flip else k, k, k); o.color = (*(np.array(CLOTHS[col]) * rg.uniform(.85, 1.15)), 1.); S['folk'].append(o)
            if flag: h = np.array(folk.HAND[n]) * k * [-1 if flip else 1, 1, 1]; waving(S, (x + h[0] * math.cos(a) - h[1] * math.sin(a), y + h[0] * math.sin(a) + h[1] * math.cos(a), h[2]), rg)
    return len(S['folk'])
def waving(S, at_, rg, big=1.3):
    """손에 든 작은 태극기(바람은 왼쪽에서). 자루는 손에, 천은 오른쪽으로 나부낀다"""
    if 'flags' not in S:
        S['flags'] = []; n = K.N('hand flag'); t = n('TexImage', Vector=n('UVMap')); t.image = K.image(taegeukgi(), 'taegeukgi hand'); m = n.out(n('MixShader', [.42, n('BsdfDiffuse', Color=t.outputs['Color']), n('BsdfTranslucent', Color=t.outputs['Color'])])); w = K.plain('flag stick', (.55, .42, .25), .6); S['cloths'] = []
        for v in range(4): u, z = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 7)); P = np.stack([.012 + .51 * u * (1 - .05 * v), (.012 + .05 * u) * np.sin(u * (6.5 + v) + z * 1.3 + v * 1.7), .40 + .34 * z - .05 * u ** 1.6 * (1 + .3 * v) + .012 * np.sin(u * 7 + v)], -1).reshape(-1, 3); j = (np.arange(6)[:, None] * 15 + np.arange(14)[None]).ravel(); sv, sf = people.tube(np.array([[0, 0, -.12], [0, 0, .3], [0, 0, .76]]), .010, 5); o = K.mesh(f'hand flag{v}', np.concatenate([P, sv]), np.concatenate([np.stack([j, j + 1, j + 16, j + 15], 1), sf + len(P)]), m, uv=np.concatenate([np.stack([u, z], -1).reshape(-1, 2), 0 * sv[:, :2] + .02])); o.data.materials.append(w); o.data.polygons.foreach_set('material_index', np.r_[np.zeros(len(j), np.int32), np.ones(len(sf), np.int32)]); o.location = (0, -400, -50); S['cloths'].append(o)
    o = bpy.data.objects.new(f'flag.{len(S["flags"])}', S['cloths'][len(S['flags']) % 4].data); K.link(o); o.location = at_; o.rotation_euler = (rg.normal(0, .08), rg.normal(.12, .12), rg.normal(0, .25)); o.scale = (big,) * 3; S['flags'].append(o)
def ginkgo(S, seed=9):
    """노란 은행나무 줄: 오른쪽과 왼쪽 물가 끝"""
    rg = np.random.default_rng(seed); n = K.N('ginkgo'); r = n('ObjectInfo').outputs['Random']; w = n('TexNoise', Vector=n.coord('Object'), Scale=.9, Detail=3); c = n.mix(w.outputs[0], (.80, .40, .015), (.98, .66, .05)); m = n.out(n('MixShader', [.4, n('BsdfDiffuse', Color=c), n('BsdfTranslucent', Color=c)])); bark = K.plain('bark', (.10, .075, .055), .9); T = []
    for v in range(5):
        H = rg.uniform(6.4, 9.0); W_ = H * rg.uniform(.27, .36); nb = 26; bz = rg.uniform(.30, .92, nb); ba = rg.uniform(0, 6.28, nb); br = W_ * np.sin(np.pi * np.clip((bz - .16) / .90, 0, 1)) ** .75 * rg.uniform(.35, .85, nb); C_ = np.stack([br * np.cos(ba), br * np.sin(ba), H * bz], 1); cr = W_ * rg.uniform(.30, .52, nb); k = 4600; i = rg.integers(0, nb, k); d = rg.normal(0, 1, (k, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = C_[i] + d * (cr[i] * rg.random(k) ** .28)[:, None] * [1, 1, .85]; e1 = rg.normal(0, 1, (k, 3)); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(e1, rg.normal(0, 1, (k, 3))); e2 /= np.linalg.norm(e2, axis=1)[:, None]; q = rg.uniform(.09, .19, k)[:, None]; V = np.stack([p - e1 * q - e2 * q, p + e1 * q - e2 * q, p + e1 * q + e2 * q, p - e1 * q + e2 * q], 1).reshape(-1, 3); f = np.arange(4 * k).reshape(-1, 4); T_ = [people.tube(np.array([[0, 0, 0], [.05, 0, H * .25], [0, .04, H * .8]]), [.21, .16, .04], 8)] + [people.tube(np.array([[0, 0, H * (.18 + .3 * rg.random())], (C_[j] * [.5, .5, .85]), C_[j]]), [.08, .05, .02], 5) for j in range(0, nb, 3)]; tv = np.concatenate([a_ for a_, _ in T_]); off = np.cumsum([0] + [len(a_) for a_, _ in T_[:-1]]); tf = np.concatenate([b_ + o_ for (_, b_), o_ in zip(T_, off)]); o = K.mesh(f'ginkgo{v}', np.concatenate([V, tv]), np.concatenate([f, tf + 4 * k]), smooth=False); o.data.materials.append(m); o.data.materials.append(bark); o.data.polygons.foreach_set('material_index', np.r_[np.zeros(k, np.int32), np.ones(len(tf), np.int32)]); o.location = (0, -400, -50); T.append(o)
    S['ginkgo'] = []; X = []
    for a_, b_, n_ in ((66, 100, 6), (104, 176, 21), (-176, -92, 17), (-84, -66, 2)): X += list(rg.uniform(a_, b_, n_))
    for i, x in enumerate(X): o = bpy.data.objects.new(f'tree.{i}', T[int(rg.integers(0, 5))].data); K.link(o); o.location = (x, 45.5 + rg.uniform(-1.5, 9.) * (rg.random() < .6), 0); o.rotation_euler[2] = rg.uniform(0, 6.28); o.scale = (rg.uniform(.62, 1.10),) * 3; S['ginkgo'].append(o)
def leaf_mesh():
    """은행잎 하나: 부채꼴, 가운데 갈라진 틈, 가는 꼭지. 폭 8 cm"""
    a = np.radians(np.linspace(28, 152, 15)); r = .058 + .003 * np.sin(a * 9); r[7] *= .72; r[6] *= .93; r[8] *= .93; e = np.stack([r * np.cos(a), r * np.sin(a), .010 * np.cos(2 * a)], 1); return np.concatenate([[[0, 0, 0]], e, [[-.0016, -.045, .006], [.0016, -.045, .006], [.0016, .002, 0], [-.0016, .002, 0]]]), [(0, i, i + 1) for i in range(1, 15)] + [(16, 17, 18, 19)]
def leaves(S, seed=13):
    """물에 뜬 은행잎"""
    rg = np.random.default_rng(seed); n = K.N('leaf'); c = n.mix(n('ObjectInfo').outputs['Random'], (.86, .46, .02), (1., .74, .08)); m = n.out(n('MixShader', [.25, n.bsdf(Base_Color=c, Roughness=.5), n('BsdfTranslucent', Color=c)])); v, f = leaf_mesh(); o = K.mesh('ginkgo leaf', v, f, m); o.location = (0, -400, -50); k = 320; d = 10.5 + 44 * rg.random(k) ** 1.5; x = rg.uniform(-.85, .85, k) * d + CAMX; x += 1.6 * np.sin(d * .8 + 1.) ; P = np.stack([x, d - D, rg.uniform(.002, .006, k)], 1); S['leaves'] = K.scatter('leaf', o, P, rg.uniform(.85, 1.5, k), np.stack([rg.normal(0, .10, k), rg.normal(0, .10, k), rg.uniform(0, 6.28, k)], 1))
def isles(S):
    """먼바다의 섬들: 겹겹이 옅어지는 능선. 맨 앞의 것이 발사대가 있는 섬"""
    rg = np.random.default_rng(31); m = K.N('isle'); w = m('TexNoise', Vector=m.coord('Object'), Scale=.03, Detail=6); mat = m.out(m.bsdf(Base_Color=m.mix(w.outputs[0], (.018, .040, .018), (.070, .095, .040)), Roughness=.9)); S['isles'] = []
    for i, (px, wd, hh, d) in enumerate(((470, 330, 17, 700), (150, 300, 20, 1150), (-20, 260, 30, 1800), (800, 300, 15, 1350), (1010, 420, 26, 2100), (1230, 300, 19, 1550), (640, 500, 21, 3250), (330, 420, 25, 2800), (1120, 700, 30, 4500))):
        k = d / F; x = np.linspace(-1, 1, 220); h = np.clip(1 - np.abs(x) ** 2.2, 0, 1) ** .8 * (.55 + .28 * np.sin(x * 4 + i * 2.1) + .20 * np.sin(x * 9 + i) + .07 * np.sin(x * 23 + 2 * i)); h = np.maximum(h, 0) + .05 * np.clip(1 - np.abs(x) ** 8, 0, 1) + .012 * np.abs(rg.normal(0, 1, 220)) * (np.abs(x) < .97); c = at(px, HOR, d); X = c[0] + x * wd / 2 * k; Z = h * hh * k; V = np.concatenate([np.stack([X, 0 * X + c[1], 0 * X - 2], 1), np.stack([X, 0 * X + c[1] + Z * .8, Z], 1)]); f = [(a, a + 1, a + 221, a + 220) for a in range(219)]; S['isles'].append(K.mesh(f'isle{i}', V, f, mat))
# ---------------------------------------------------------------- 장면
def build():
    S = {}; sky(); v = ring_verts(); f, mi = ring_faces(); o = K.mesh('ring', v, f, m_stone(), attrs=dict(pol=ring_uv())); o.data.materials.append(m_gold()); o.data.polygons.foreach_set('material_index', mi); S['ring'] = o; o.location = (0, 0, ZC); S['r_in'], S['r_out'] = R_IN, R_OUT
    S['pool'] = K.mesh('pool', [(-260, -260, 0), (290, -260, 0), (290, 46, 0), (-260, 46, 0)], [(0, 1, 2, 3)], m_pool(), smooth=False); S['sea'] = K.mesh('sea', [(-9000, 40, -.6), (9000, 40, -.6), (9000, 16000, -.6), (-9000, 16000, -.6)], [(0, 1, 2, 3)], m_sea(), smooth=False); S['curb'] = quay()
    base = at(CIRCLE[0], HOR, ROCKET_D); tail = at(CIRCLE[0], TAILY, ROCKET_D); S['pad'] = (base[0], base[1], 0.)
    S['launch'] = people._empty('launch', 10); S['launch'].location = tail; S['rocket'] = rocket(); S['rocket'].parent = S['launch']; S['flame'] = flame(); S['flame'].parent = S['launch']; S['rocket'].scale = (RS * FAT, RS * FAT, RS); S['rocket'].rotation_euler[2] = math.atan2(CAMX - tail[0], ROCKET_D); S['flame'].scale = (RS * 1.04, RS * 1.04, RS * .84); S['tail'] = tuple(tail); t0 = at(CIRCLE[0], 300, ROCKET_D)[2] - 44.; top = t0 * .82; v, f = smoke_mesh(t0); v = v * np.float32([1, 1, top / t0]); S['smoke'] = K.mesh('smoke', v, f, m_smoke(top)); S['smoke'].location = (base[0], base[1], -1.)
    S['fireglow'] = K.light('POINT', (0, -7, -42), e=5.4e5, col=(1., .40, .09), size=6, name='fireglow', cam=False); S['fireglow'].parent = S['launch']
    S['sun'] = K.light('SUN', SUN * 50, e=10.5, col=(1., .60, .27), size=2.2, name='sun')
    S['isles'] = grove.ranges(at, HOR, F); S['bank'], S['ginkgo'] = grove.shore(CAMX, D, F); crowd(S); leaves(S); S['gam'], S['fruit'] = gam.build(at, F, HOR, HC); S['me'] = people.me(page=11, power=30., scale=MEK); p = at(*FLAME, MED); a = math.radians(13); lx, ly, lz = S['me']['lantern']; S['me'].rotation_euler[2] = a; S['me'].location = (p[0] - (lx * math.cos(a) - ly * math.sin(a)), p[1] - (lx * math.sin(a) + ly * math.cos(a)), 0)
    # 저무는 볕의 두 몫: 사람·연기·로켓의 왼쪽 가장자리를 두르는 금빛과, 돌고리를 왼쪽에서 비스듬히 훑는 금빛(오른쪽으로 갈수록 잦아든다)
    S['rim'] = only(K.light('SUN', (-40, 25, 11), e=36., col=(1., .56, .22), size=2., name='rim'), S['folk']); S['rim3'] = only(K.light('SUN', (-36, 38, 13), e=95., col=(1., .55, .20), size=2., name='rim3'), S['me'].children_recursive); S['rim2'] = only(K.light('SUN', (-46, 17, 11.5), e=13., col=(1., .57, .23), size=2., name='rim2'), [S['smoke'], S['rocket'], *S['rocket'].children_recursive]); S['feet'] = tuple(S['me'].location)
    S['rake'] = only(K.light('AREA', (-90, -34, 34), (0, 0, ZC), e=1.5e5, col=(1., .54, .19), size=16, name='rake', cam=False), [S['ring']])
    for m in ('gold', 'smoke', 'persimmon'): bpy.data.materials[m].cycles.emission_sampling = 'NONE'              # 은은히 빛나는 겉면을 빛으로 뽑지 않는다(그림은 같고 값은 반)
    return S
def only(o, objs):
    """이 빛은 적힌 물체만 비춘다"""
    c = bpy.data.collections.new(o.name + ' only'); [c.objects.link(x) for x in objs if x.type == 'MESH']; o.light_linking.receiver_collection = c; return o
def frame(cx=CIRCLE[0], cy=CIRCLE[1], r=CIRCLE[2], camx=CAMX, camz=HC, lens=LENS):
    """고리(바깥 반지름)가 화면의 (cx,cy) 에 반지름 r px 의 완전한 원으로 서도록 카메라를 놓는다. 렌즈 틀만 밀어서 고리는 언제나 정면. lens 를 그대로 두면 다가가고, r 에 맞춰 바꾸면 당긴다"""
    k = r / R_OUT; d = lens / 36 * 1280 / k; K.camera((camx, -d, camz), (camx, 0, camz), lens=lens, shift=((640 - cx - camx * k) / 1280, (cy - 360 + (ZC - camz) * k) / 1280), clip=(.1, 5000)); return d
def pose(S, t=0.): frame()
def rim(S): t = np.linspace(0, 2 * math.pi, 60, endpoint=False); return np.stack([R_OUT * np.cos(t), 0 * t, ZC + R_OUT * np.sin(t)], 1)
def air(rgb, Z, e=None):
    """먼 공기: 멀수록 그쪽 지평선의 빛깔에 잠긴다"""
    h, w = Z.shape; q = K.where(np.ones((h // 8 + 1, w // 8 + 1), np.float32)); o = np.array(K.SC().camera.location, np.float32); v = q - o; az = np.degrees(np.arctan2(v[..., 0], v[..., 1])); c = cv2.resize(sky11.grad(az, 0 * az + 2.6), (w, h), interpolation=cv2.INTER_LINEAR); u = np.exp(-Z / 7000.)[..., None].astype(np.float32) * .62; c = c * (1 - u) + c.mean(2, keepdims=True) * np.array([.50, .34, .56], np.float32) * u; k = (.97 * (1 - np.exp(-np.maximum(np.where(Z > 1.5e4, 0, Z) - 60, 0) / HAZE))).astype(np.float32); k = k if e is None else k + (K.blur(k, 1.5 * w / 1280) - k) * np.clip(e * 20, 0, 1) * (e < .98); k = k[..., None]; return rgb * (1 - k) + c * k
HAZE = 4200.
def _cloth(seed, a, b, n=256):
    q = np.random.default_rng(seed).standard_normal((n, n)).astype(np.float32); q = ndi.gaussian_filter(q, (a, b), mode='wrap'); return q / q.std()
def floor(Z, loose=0.):
    """마당(z = 0)의 자리와 그 자리인지(0..1). 자리는 눈길과 땅이 만나는 점으로 셈하고 깊이는 견주기만 한다: 이은 그림의 깊이가 조금 틀려도 줄무늬가 지지 않는다"""
    C = np.array(K.SC().camera.matrix_world)[:3, 3]; R = K.where(np.ones_like(Z)) - C; d = np.where(R[..., 2] < -1e-5, -C[2] / np.minimum(R[..., 2], -1e-5), 1e6); e = np.abs(Z / d - 1); a = .012 + loose; q = np.clip((e - a) / (.35 * a), 0, 1); return C + R * np.minimum(d, 1e5)[..., None], ((1 - q * q * (3 - 2 * q)) * (d < 5e3)).astype(np.float32)
_LEAF = []
def shade(S, rgb, Z):
    """저무는 볕이 젖은 마당에 눕히는 긴 그늘: 왼쪽 화면 밖 나무들의 그늘 몇 줄기와 '나'의 그림자. 땅의 자리만으로 정해지므로 카메라가 움직여도 제자리다"""
    X, m = floor(Z, S.get('loose', 0.)); m = m * (X[..., 1] < 46)
    if not _LEAF: _LEAF.extend([_cloth(4, 7, 26), _cloth(8, 5, 9), _cloth(15, 3, 6)])
    c, s_ = math.cos(SUN_F), math.sin(SUN_F); u = X[..., 0] * c + X[..., 1] * s_; v = -X[..., 0] * s_ + X[..., 1] * c; get = lambda q, a, b, o: cv2.remap(q, ((u / a + o) % 1 * 256).astype(np.float32), ((v / b) % 1 * 256).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); ss = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
    n = get(_LEAF[0], 70., 14., .1) + .55 * get(_LEAF[1], 16., 7., .3) + .30 * get(_LEAF[2], 6., 3.2, .7); near = ss((-55.0 - X[..., 1]) / 5.) * ss((X[..., 1] + 80) / 6.); tree = ss((n + .25) / 1.3) * near
    a, b = u - (S['feet'][0] * c + S['feet'][1] * s_), v - (-S['feet'][0] * s_ + S['feet'][1] * c); q = np.clip(a / 8., 0, 1); wide = .13 + .16 * ss(a / 2.6) - .10 * ss((a - 6.4) / 1.4); soft = .05 + .030 * np.maximum(a, 0); man = ss(.5 + (wide - np.abs(b)) / (2 * soft)) * ss(a / .12) * ss((8. - a) / .8) * (1 - .45 * q); k = (m * np.maximum(.62 * tree, .80 * man))[..., None]
    return rgb * (1 - k * np.array([.62, .55, .40], np.float32)) * (1 + .10 * (m * near)[..., None] * (1 - k) * np.array([1., .5, .1], np.float32))
def body(S, Z):
    """로켓의 몸통이 보이는 자리"""
    M = np.array(S['launch'].matrix_world.inverted(), np.float32); P = K.where(Z); a = P @ M[:3, :3].T + M[:3, 3]; return (a[..., 2] > -1) & (a[..., 2] < 48 * RS) & (np.hypot(a[..., 0], a[..., 1]) < 3.5 * RS * FAT)
def post(S, L, t=0.):
    Z = L['z']; h, w = Z.shape; k = w / 1280; g = S.get('k', 1.); u0 = min(max((g - .6) / .4, 0.), 1.); far = (Z > 428 * g).astype(np.float32); m = far * (Z < 560 * g); b = body(S, Z); e = np.where(b, m, K.blur(m, 1.5 * k))       # e: 연기가 옅어지는 데서는 거리가 점점이 섞여 나오므로 고르게 편 것
    rgb = air(shade(S, L['rgb'], Z), np.where(b, .25 * Z, Z), e * far)                                          # 몸통은 먼 공기에 덜 잠기게 한다(태극기와 글씨가 또렷하도록)
    if u0 > 0:                                                                                                  # 연기의 가장자리를 푼다(로켓 덩이는 거리 428..560 m)
        for s, a in ((1.6, .55), (5., .38), (14., .16)): q = K.blur(m, s * k); c = K.blur(rgb * m[..., None], s * k) / np.maximum(q, 1e-3)[..., None]; u = (np.clip(q * 1.25, 0, 1) * a * u0 * far * (1 - e))[..., None]; rgb = rgb * (1 - u) + np.minimum(c, 1.2) * u
    return rgb.astype(np.float32)
if __name__ == '__main__': K.page(globals())
