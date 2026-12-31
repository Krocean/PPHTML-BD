"""actors: 얼굴 없이 몸짓만으로 1초 안에 읽히는 인형과 큰 손 (play.py 의 작은 무대용)
  import play as P, actors as A;  P.stage(wide=4, at=(0,0,1))
[사람] a = A.actor('woman', h=1.65, wear='tee skirt', hair='long', top=(색), bottom=(색))
      몸 woman man kid / wear 위: tee shirt jumper suit jeogori robe(두루마기) gown(곤룡포) space, 아래: pants shorts skirt chima, 더: apron backpack tote scarf hansam(긴 흰 소매) guard(포수 장비, 색 bag=)
      hair none short long bun ponytail curly(갸루) cap capback(챙을 뒤로) chef helmet crown(익선관) gat(갓, 색 hat=) beanie (겹치기 'long+cap').  색 이름: skin top bottom shoes hair_col apron bag(모자도) scarf trim.  glow = 스스로 빛남
[몸짓] a.act('walk', t, at=(-2,0,0), face=90, v=1.2)     t 초. face: 0 = 카메라를 본다, 90 = 화면 오른쪽, -90 = 왼쪽, 180 = 등. v = 나아가는 빠르기(m/s, 발이 안 미끄러진다: walk run carry)
      되풀이: walk run jump clap dance wave laugh sob pray carry   한 번(끝나면 그 자세로 멈춘다. cheer 는 만세한 채 계속 들썩인다): cheer bow sit lie fall point shrug throw catch hug swing smash kick salute
      phase = 어긋나게(초), speed = 빠르기, amp = 크기. 자세 값을 같이 주면 그것만 덮어쓴다: a.act('walk', t, arms=dict(l='hips'), head=(20,0,0))
      A.WHEN['throw'] = 공을 놓는 때(초). sit(to=.27) = 앉는 높이(키의 비율, 0 = 바닥), 엉덩이는 발 뒤 키의 .2.  hug 둘 사이 = A.HUG * 키
[자세] a.pose(at=, face=, lean=(앞,오른쪽), twist=왼쪽으로, head=(끄덕,갸웃,왼쪽으로 돌림), arms=, legs=, hip=(오른쪽,앞,위), hands='fist', lift=, tip=(앞으로 넘어짐,옆))   도와 키의 비율. 안 준 것은 편히 선 자세
      팔 (앞으로 들기, 옆으로 벌리기, 팔꿈치 굽힘, 안으로 비틀기) 하나면 두 팔 다, dict(r=, l=) 로 따로. 이름: down up wide front back hips cross pray face head belly.  다리 (앞으로 들기, 벌리기, 무릎 굽힘, 발끝, 바깥으로 돌리기), 이름: floor(양반다리) kneel heels(꿇어앉기) long hug.  손 open fist point v thumb call
      a.hand('r', (x,y,z), grip='fist')  a.foot('l', (x,y,z))    닿을 곳(월드): 팔다리가 저절로 굽는다. pose/act 다음에 부른다.   a.get('hand.r' 'head' 'chest' 'hip' 'foot.l') = 지금 자리
      a.hold('r', 물건)      만들 때 한 번: 물건을 손에 쥔다(물건의 원점 = 쥐는 곳, +z = 엄지 쪽, +y = 손끝 쪽). lean=60: 손끝 쪽으로 눕힌다(라켓, 응원봉).  a.hide(True) 감추기
      손에 든 것은 wear 에: stick(응원봉, 색 stick=) stick.l sticks phone(빛나는 화면, 색 screen=) phone.l
      a.attach('head', 물건, loc=(키의 비율), rot=(도))  몸에 붙이기(이마 수건, 이름표).  a.local('chest', (0,.1,.05)) = 몸을 기준으로 한 자리(+x 오른손 쪽, +y 앞, +z 위)
[물건] A.box((가로,깊이,높이), 색, at=, glow=)  모서리가 둥근 상자
[떼] c = A.crowd(A.rows(12, 4), 'jump', face=0, sync=0);  c.pose(t)       같은 그물을 나눠 써 수백 명도 가볍다. kind 는 여럿도 된다('cheer','wave'). sync=1 다 함께. wear hair colors(윗옷들) 를 준다
[큰 손] h = A.hand('pinch', side='r', size=.20, sleeve=(색));  h.pose(at=(x,y,z), kind='pinch', to='open', mix=0..1)      집기 -> 펴기. 어떤 kind 끼리도 섞인다
      kind = open flat relax fist point v gyaru thumb call pinch hold. 쪽을 안 주면 종류마다 알맞게 든다: fingers=손끝 쪽, palm=손바닥 쪽(월드), gap=집은 틈, bend=더 굽힘(도), arm=팔 길이(손의 배수).  h.get('grip' 'palm' 'tip' 'thumb' 'wrist') = 자리
      물건을 두 손으로 벌리기: L, R = A.hand('hold', side='l'), A.hand('hold', side='r');  a, b = A.pull(L, R, (0,0,0), apart=.1 -> .26, tilt=0 -> 22)   a, b 자리에 반쪽씩 놓는다
      모은 두 손: p = A.hand('pray');  p.pose(at, rub=-1..1 비비기, yaw=)"""
import os, sys, math; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets') if Y + d not in sys.path]
import numpy as np, bpy, k26 as K
from scipy.interpolate import PchipInterpolator
from mathutils import Matrix
rad = math.radians
def _n(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def _frame(z, y):
    z = _n(z); y = np.asarray(y, float); y = y - z * (y @ z)
    if np.linalg.norm(y) < 1e-4: y = np.cross(z, (1., .01, 0)); y = y - z * (y @ z)
    y = _n(y); return np.stack([np.cross(y, z), y, z], 1)
def ease(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- 그물 조각: 고리를 쌓아 만든다(위에서 아래로)
def _faces(nr, n):
    i = np.arange(n); j = (i + 1) % n; F = []
    for r in range(nr - 1): a, b = r * n + i, r * n + j; F += [np.stack([a, a + n, b], 1), np.stack([b, a + n, b + n], 1)]
    p, l = nr * n, (nr - 1) * n; return np.concatenate(F + [np.stack([np.full(n, p), i, j], 1), np.stack([np.full(n, p + 1), l + j, l + i], 1)])
def _rings(C, A, B, n=16, X=(1, 0, 0), Yv=(0, 1, 0), box=1.):
    """가운데 C(m,3), 반지름 A, B, 축 X, Y -> 점들(고리 m x n + 양끝)"""
    C = np.asarray(C, float); m = len(C); th = np.arange(n) / n * 2 * np.pi; c, s = np.cos(th), np.sin(th)
    if box != 1.: c, s = np.sign(c) * np.abs(c) ** box, np.sign(s) * np.abs(s) ** box
    X, Yv = [np.broadcast_to(np.asarray(q, float), (m, 3)) for q in (X, Yv)]; A, B = [np.broadcast_to(np.asarray(q, float), (m,)) for q in (A, B)]
    V = C[:, None] + (A[:, None] * c)[..., None] * X[:, None] + (B[:, None] * s)[..., None] * Yv[:, None]; return np.concatenate([V.reshape(-1, 3), C[:1], C[-1:]])
def limb(L, prof, n=14, sx=1., sy=1., bow=0.):
    """(0,0,0) 에서 아래로 L: prof = ((s, 반지름) ...). 양끝은 공처럼 둥글다"""
    s, r = np.array(prof, float).T; q = PchipInterpolator(s, r); r0, r1 = r[0], r[-1]; ph = np.radians([12, 34, 58, 80]); u = np.linspace(0, 1, 9)
    z = np.r_[r0 * np.cos(ph), -u * L, -L - r1 * np.cos(ph[::-1])]; R = np.r_[r0 * np.sin(ph), q(u), r1 * np.sin(ph[::-1])]; C = np.zeros((len(z), 3)); C[:, 2] = z; C[:, 1] = bow * np.sin(np.pi * np.clip(-z / max(L, 1e-6), 0, 1))
    return _rings(C, R * sx, R * sy, n), _faces(len(z), n)
def ball(c, r, n=16, m=11):
    """타원 공"""
    r = np.broadcast_to(np.asarray(r, float), (3,)); ph = np.linspace(8, 172, m) * np.pi / 180; C = np.zeros((m, 3)) + np.asarray(c, float); C[:, 2] += r[2] * np.cos(ph); return _rings(C, r[0] * np.sin(ph), r[1] * np.sin(ph), n), _faces(m, n)

# ---------------------------------------------------------------- 뼈대. 길이는 모두 키에 대한 비율. 몸의 축: +x = 오른손 쪽, +y = 앞, +z = 위
BONES = ['pel', 'wai', 'che', 'nec', 'hea'] + [f'{b}.{s}' for s in 'rl' for b in ('ua', 'fa', 'open', 'fist', 'idx', 'mid', 'thm', 'tool', 'th', 'sh', 'ft')]; BI = {b: i for i, b in enumerate(BONES)}; SG = dict(r=1., l=-1.)
BODY = dict(woman=dict(sw=.094, hw=.050, arm=.93, leg=1., tor=(.92, .95, 1.06), head=1.02), man=dict(sw=.112, hw=.050, arm=1.06, leg=1.04, tor=(1.10, 1.05, .96), head=1.), kid=dict(sw=.096, hw=.052, arm=1.12, leg=1.12, tor=(1.02, 1.12, 1.02), head=1.34))
ZH, ZK, ZA = .490, .265, .045; ZW, ZC, ZS, ZN, ZD = .585, .680, .786, .825, .852; LU, LF, LT, LS = .158, .142, ZH - ZK, ZK - ZA; ANK = .045; TOE = np.array([0, .082, -ANK]); HEEL = np.array([0, -.034, -ANK])
REST = dict(hip=(0, 0, 0), lean=(0, 0), hunch=0., twist=0., yaw=0., head=(0, 0, 0), tip=(0, 0), lift=0., lag=(0, 0, 0), arm_r=(3, 9, 16, 12), arm_l=(3, 9, 16, 12), leg_r=(0, 4, 4, 0, 0), leg_l=(0, 4, 4, 0, 0), fk_r=0., fk_l=0., foot_r=(.055, 0, 0, 0), foot_l=(-.055, 0, 0, 0), toe=10.,
            to_r=(0, 0, 0, 0), to_l=(0, 0, 0, 0), in_r='c', in_l='c', el_r=(.55, -.55, -.62), el_l=(-.55, -.55, -.62), dir_r=(0,) * 6, dir_l=(0,) * 6, grip_r='open', grip_l='open')
ARMS = dict(down=(3, 9, 16, 12), up=(172, 14, 14, 0), wide=(8, 86, 8, 0), front=(88, 6, 8, 0), back=(-38, 10, 14, 0))
LEGS = dict(floor=(80, 40, 128, 10, 84), kneel=(4, 9, 96, -40), heels=(66, 12, 150, -42), long=(84, 7, 6, 0), hug=(145, 8, 132, 0))         # 양반다리, 무릎 서기, 무릎 꿇고 앉기, 다리 뻗고 앉기, 무릎 안고 앉기
SPOT = dict(hips=('p', (.112, .012, .055), (.95, -.35, -.1), 'fist'), cross=('c', (-.060, .105, .030), (.8, .2, -.6), 'open'), pray=('c', (.010, .118, .075), (.75, -.05, -.65), 'open'), face=('h', (.034, .100, .060), (.6, .3, -.75), 'open'), head=('h', (.075, .0, .125), (1., .1, .2), 'open'), belly=('c', (-.012, .100, -.060), (.8, -.2, -.5), 'open'))

class Actor:
    def __init__(s, kind='woman', h=None, wear='tee pants', hair='short', skin=(.95, .60, .42), top=(.95, .93, .88), bottom=(.16, .26, .55), shoes=(.92, .90, .86), hair_col=(.10, .065, .05), apron=(.95, .90, .78), bag=(.85, .30, .14), scarf=(.85, .08, .06), stick=(1., .82, .10), screen=(.55, .80, 1.), hat=(.30, .33, .50), trim=None, glow=.03, rough=.6, name='actor', col=None):
        s.k = BODY[kind]; s.h = h or dict(woman=1.64, man=1.75, kid=1.2)[kind]; s.kind = kind; s.wear = set(wear.replace('+', ' ').split()); s.cols = dict(skin=skin, top=top, bottom=bottom, shoes=shoes, hair=hair_col, apron=apron, bag=bag, scarf=scarf, stick=stick, screen=screen, hat=hat, trim=trim or tuple(min(1, c * 1.35 + .12) for c in top), white=(.96, .95, .92), gold=(1., .62, .16), dark=(.05, .05, .06)); s.parts = []; s.soft = []; s.props = []; s.fix = []; s.grips = set(); s.vt = {}; s.quiet = False; s.q = None; s.t = None
        s.sw, s.hw = s.k['sw'], s.k['hw']; s.rest = np.zeros((len(BONES), 3)); s.rest[:5, 2] = ZH + .02, ZW, ZC, ZN, ZD
        for c, g in SG.items():
            for b, p in dict(ua=(g * s.sw, 0, ZS), fa=(g * s.sw, 0, ZS - LU), th=(g * s.hw, 0, ZH), sh=(g * s.hw, 0, ZK), ft=(g * s.hw, 0, ZA)).items(): s.rest[BI[f'{b}.{c}']] = p
            for b in ('open', 'fist', 'idx', 'mid', 'thm', 'tool'): s.rest[BI[f'{b}.{c}']] = (g * s.sw, 0, ZS - LU - LF)
        s._body(); [s._hair(x) for x in hair.split('+')]; s._build(name, glow, rough, col); s.pose()
    # ---- 조각을 보탠다
    def add(s, geo, bone, mat, at=(0, 0, 0)): V, F = geo; s.parts.append((np.asarray(V) + at + s.rest[BI[bone]], F, np.eye(len(BONES))[BI[bone]][None].repeat(len(V), 0), mat))
    def add_w(s, V, F, W, mat): s.parts.append((V, F, W, mat))
    def _wt(s, z):
        """몸통의 높이 -> 골반, 허리, 가슴의 무게"""
        W = np.zeros((len(z), len(BONES))); a = ease(z, .525, .60); b = ease(z, .60, .70); W[:, 0] = 1 - a; W[:, 1] = a * (1 - b); W[:, 2] = a * b; return W
    def _torso(s, rows, mat, n=22, box=.92):
        z, a, b, y = np.array(rows, float).T; zz = np.linspace(z[0], z[-1], 17); q = lambda v: PchipInterpolator(z[::-1], v[::-1])(zz); C = np.stack([zz * 0, q(y), zz], 1); V = _rings(C, q(a), q(b), n, box=box); s.add_w(V, _faces(len(zz), n), s._wt(V[:, 2]), mat)
    def _body(s):
        w = s.wear; k = s.k; A, L = k['arm'], k['leg']; ta, tb, th = k['tor']; W = s.sw / .10; thick = 1.42 if 'jumper' in w else 1.62 if 'space' in w else 1.16 if w & {'suit', 'shirt'} else 1.10; robe = w & {'robe', 'gown', 'jeogori'}; long = w & {'shirt', 'jumper', 'suit', 'space'} or robe; low = 'bottom' if not w & {'space'} else 'top'; pants = not w & {'shorts', 'skirt', 'chima'}; up = 'top'
        # 몸통: (높이, 반너비, 반두께, 앞뒤)
        f = {1.42: 1.24, 1.62: 1.34}.get(thick, 1.); s._torso([(.838, .034, .034, -.004), (.825, .050 * W, .040, -.004), (.805, .086 * W * f ** .4, .050 * tb * f ** .5, -.004), (.765, .096 * W * f ** .6, .061 * tb * f, .002), (.71, .088 * W * f, .064 * tb * f, .005), (.60, .071 * ta * f, .053 * tb * f, .002), (.545, .083 * th * f, .060 * f, 0.), (.49, .086 * th * f ** .5, .060 * f ** .5, -.003), (.452, .058 * th, .042, 0.)], up)
        if w & {'pants', 'shorts'} or not w & {'skirt', 'chima', 'space', 'robe', 'gown'}: s._torso([(.575, .073 * ta, .054, .002), (.545, .088 * th, .064, 0.), (.49, .092 * th, .066, -.003), (.45, .062 * th, .046, 0.)], 'bottom')
        s.add(limb(.030, ((0, .031 * A), (1, .031 * A))), 'nec', 'skin', (0, .002, .032)); e = k['head']
        # 머리: 턱이 조금 좁은 알
        V, F = ball((0, .006, .072), (.0635, .070, .078), 22, 17); t = np.clip(-(V[:, 2] - .072) / .078, 0, 1); V[:, 0] *= 1 - .24 * t ** 1.6; V[:, 1] = V[:, 1] * (1 - .10 * t ** 1.6) + .008 * t; s.add((V * e, F), 'hea', 'skin'); s.e = e
        for c, g in SG.items():
            r = [.036 * A, .034 * A, .028 * A, .0235 * A]
            if long and not robe: s.add(limb(LU, ((0, r[0] * thick), (.5, r[1] * thick), (1, r[2] * thick * 1.03))), f'ua.{c}', up); s.add(limb(LF - .006, ((0, r[2] * thick * 1.03), (.5, r[2] * thick * 1.0), (.9, r[3] * thick * 1.12), (1, r[3] * thick * 1.0))), f'fa.{c}', up)
            elif robe:
                big = 1.7 if 'jeogori' in w else 2.3 if 'robe' in w else 2.9; s.add(limb(LU, ((0, r[0] * 1.2), (.5, r[1] * 1.35), (1, r[2] * 1.6))), f'ua.{c}', up)
                V, F = limb(LF * .93, ((0, r[2] * 1.5), (.45, r[3] * (1 + big) * .62), (.92, r[3] * big), (1, r[3] * big * .96)), sx=.62); z = np.clip(-V[:, 2] / LF, 0, 1); V[:, 1] -= z ** 1.3 * r[3] * (big - 1) * .72; s.add((V, F), f'fa.{c}', up)              # 배래: 소매가 아래로(팔을 들면 뒤로) 처진다
                V, F = limb(.012, ((0, r[3] * big * .98), (1, r[3] * big * .98)), sx=.62); V[:, 1] -= r[3] * (big - 1) * .72; s.add((V, F), f'fa.{c}', 'trim', (0, 0, -LF * .90))
            else: s.add(limb(LU, ((0, r[0]), (.5, r[1]), (1, r[2]))), f'ua.{c}', 'skin'); s.add(limb(LF, ((0, r[2]), (.35, r[2] * 1.03), (1, r[3]))), f'fa.{c}', 'skin'); s.add(limb(LU * .56, ((0, r[0] * 1.17), (.6, r[1] * 1.24), (1, r[1] * 1.28))), f'ua.{c}', up)
            glove = 'white' if 'space' in w else 'skin'; m = 1.18 if 'space' in w else 1.
            V, F = limb(.058, ((0, .0225), (.35, .0295), (1, .0265)), sx=.62, sy=1.12); V[:, 0] -= g * .012 * np.clip(-V[:, 2] / .07, 0, 1) ** 2; s.add((V * m, F), f'open.{c}', glove, (0, 0, -.018)); s.add(limb(.030, ((0, .0145 * m), (1, .0125 * m))), f'open.{c}', glove); s.parts[-1] = s._thumb(c, g, m, glove)
            s.add(ball((-g * .002, 0, -.030), (.0265 * m, .031 * m, .032 * m), 14, 9), f'fist.{c}', glove); s.add(limb(.056, ((0, .0135), (1, .0118))), f'idx.{c}', glove, (0, .013, -.040)); V, F = limb(.056, ((0, .0135), (1, .0118))); s.add((V @ rx(rad(26)).T, F), f'mid.{c}', glove, (0, -.012, -.040)); V, F = limb(.040, ((0, .0145), (1, .0125))); s.add((V @ rx(rad(95)).T, F), f'thm.{c}', glove, (0, .016, -.026))
            # 다리
            q = [.058 * L, .050 * L, .039 * L, .040 * L, .027 * L]; lt = 1.42 if 'space' in w else 1.12
            if pants: s.add(limb(LT, ((0, q[0] * lt), (.5, q[1] * lt), (1, q[2] * lt * 1.05))), f'th.{c}', low); s.add(limb(LS - .012, ((0, q[2] * lt * 1.05), (.35, q[3] * lt), (.9, q[4] * lt * 1.20), (1, q[4] * lt * 1.22))), f'sh.{c}', low)
            else:
                s.add(limb(LT, ((0, q[0] * (1. if 'shorts' in w else .80)), (.5, q[1]), (1, q[2]))), f'th.{c}', 'skin'); s.add(limb(LS, ((0, q[2]), (.33, q[3]), (1, q[4]))), f'sh.{c}', 'skin')
                if 'shorts' in w: s.add(limb(LT * .62, ((0, q[0] * 1.13), (.6, q[1] * 1.26), (1, q[1] * 1.30))), f'th.{c}', 'bottom')
            V, F = limb(.092, ((0, .031), (.35, .0335), (.75, .0365), (1, .030))); V = V @ rx(rad(90)).T; V[:, 2] = np.where(V[:, 2] < 0, V[:, 2], V[:, 2] * np.interp(V[:, 1], [-.03, .02, .10], [1.25, 1.15, .72])); V = V * (1.18 if 'space' in w else 1., 1, 1) + (0, -.012, -.018); V[:, 2] = np.maximum(V[:, 2], -ANK); s.add((V, F), f'ft.{c}', 'white' if 'space' in w else 'shoes')
        s._cloth()
    def _thumb(s, c, g, m, mat): V, F = limb(.040, ((0, .0155 * m), (1, .0135 * m))); b = f'open.{c}'; V = V @ rx(rad(46)).T; return V + s.rest[BI[b]] + (-g * .004, .014, -.024), F, np.eye(len(BONES))[BI[b]][None].repeat(len(V), 0), mat
    def _cloth(s):
        w = s.wear
        if 'skirt' in w: s.gown([(.575, .076, .056), (.545, .092, .068), (.49, .108, .082), (.40, .132, .104), (.315, .158, .128), (.300, .158, .128)], 'bottom', fold=.05)
        if 'chima' in w: s.gown([(.735, .092, .068), (.70, .104, .080), (.60, .150, .130), (.45, .205, .185), (.28, .240, .222), (.10, .252, .238), (.022, .250, .236)], 'bottom', fold=.035)
        if 'robe' in w: s.gown([(.70, .098, .070), (.60, .096, .074), (.50, .122, .092), (.36, .150, .120), (.20, .176, .146), (.130, .182, .152), (.122, .180, .150)], 'top', fold=.04)
        if 'gown' in w: s.gown([(.70, .108, .078), (.60, .112, .086), (.50, .140, .110), (.36, .172, .142), (.16, .205, .172), (.060, .212, .180), (.052, .210, .178)], 'top', fold=.035); s.add(ball((0, .066, .046), (.047, .016, .047), 20, 11), 'che', 'gold'); s._torso([(.612, .108, .082, .002), (.606, .116, .090, .002), (.586, .116, .090, .002), (.580, .108, .082, .002)], 'trim', box=1.)
        if 'jeogori' in w: s._torso([(.80, .088, .056, 0), (.76, .104 * s.sw / .1, .070, .002), (.71, .102 * s.sw / .1, .074, .004), (.685, .104, .076, .004), (.680, .098, .070, .004)], 'top', box=1.)
        if 'hansam' in w: s._hansam()
        if 'apron' in w:                                                                                                            # 앞치마: 가슴과 허벅지 앞을 덮는 천
            s.gown([(.745, .060, .074), (.70, .070, .082), (.60, .084, .080), (.545, .100, .088), (.49, .108, .094), (.40, .116, .102), (.300, .122, .108), (.292, .121, .107)], 'apron', fold=.02, front=True)
        if 'jumper' in w: V, F = limb(.012, ((0, .055), (1, .058)), 18, sy=.86); s.add((V, F), 'che', 'trim', (0, -.004, ZN - ZC + .006)); s._torso([(.530, .108, .082, 0), (.522, .114, .088, 0), (.498, .114, .088, 0), (.490, .108, .082, 0)], 'trim')
        if 'suit' in w: s.gown([(.60, .080, .060), (.545, .097, .073), (.47, .106, .080), (.445, .106, .080)], 'top', fold=.0)
        if 'space' in w: s.add(ball((0, -.110, .045), (.080, .052, .115), 16, 11), 'che', 'white'); V, F = limb(.010, ((0, .064), (1, .066)), 18); s.add((V, F), 'che', 'trim', (0, 0, ZN - ZC + .012)); s.add(ball((0, .078, -.005), (.034, .016, .024), 12, 7), 'che', 'trim')
        if 'backpack' in w:
            V, F = ball((0, -.098, .030), (.078, .058, .108), 18, 13); s.add((V, F), 'che', 'bag'); s.add(ball((0, -.148, .000), (.052, .028, .054), 14, 9), 'che', 'bag')
            for g in (1, -1): V = _rings(np.array([(g * .060, -.060, .118), (g * .064, -.02, .150), (g * .064, .030, .136), (g * .062, .066, .085), (g * .064, .068, .02), (g * .070, .030, -.045), (g * .070, -.030, -.055)]), .011, .017, 8, X=(0, 0, 1), Yv=(1, 0, 0)); s.add((V, _faces(7, 8)), 'che', 'bag')
        for c, g in SG.items():                                                                                                     # 손에 든 것: 응원봉(stick), 휴대폰(phone). 왼손은 stick.l phone.l
            if ('stick' if g > 0 else 'stick.l') in w or 'sticks' in w: M = rx(-rad(128)) @ rx(rad(180)); V, F = limb(.105, ((0, .0125), (1, .0140))); s.add((V @ M.T + (0, 0, -.038), F), 'tool.' + c, 'white'); V, F = limb(.074, ((0, .030), (.5, .039), (1, .034)), 18); s.add((V @ M.T + (0, 0, -.038) + M @ np.array([0, 0, -.112]), F), 'tool.' + c, 'stick'); s.grips.add(c)
            if ('phone' if g > 0 else 'phone.l') in w: V, F = ball((0, 0, 0), 1., 16, 9); V = np.sign(V) * np.abs(V) ** .45; s.add((V * (.0065, .026, .052) + (-g * .024, .004, -.052), F), 'tool.' + c, 'dark'); s.add((V * (.0050, .022, .047) + (-g * .0285, .004, -.052), F), 'tool.' + c, 'screen')
        if 'tote' in w: V, F = ball((s.sw + .034, .0, -.135), (.020, .070, .078), 16, 11); s.add((V, F), 'che', 'bag'); s.add_strap()
        if 'guard' in w:                                                                                                             # 포수 장비: 가슴받이와 정강이받이
            for z0, a, b in ((.100, .094, .034), (.050, .100, .040), (.000, .092, .040), (-.050, .080, .036)): V, F = ball((0, .046, z0), (a, b, .032), 20, 9); s.add((V, F), 'che' if z0 > -.04 else 'wai', 'bag', (0, 0, 0 if z0 > -.04 else ZC - ZW))
            for c in 'rl': V, F = ball((0, .018, -.100), (.042, .040, .098), 16, 11); s.add((V, F), 'sh.' + c, 'bag'); s.add(ball((0, .026, .008), (.044, .040, .042), 14, 9), 'sh.' + c, 'bag'); s.add(ball((0, .026, -.012), (.034, .034, .022), 12, 9), 'ft.' + c, 'bag')
        if 'scarf' in w: V, F = limb(.020, ((0, .056), (.5, .064), (1, .058)), 18, sy=.92); s.add((V, F), 'che', 'scarf', (0, 0, ZN - ZC + .022)); s.tail('hea', (-.030, -.030, -.012), .30, ((0, .022), (.5, .026), (1, .024)), 'scarf', back=.55, flat=.55, drag=1.5)
    def _hansam(s):
        for c in 'rl': s.tail('fa.' + c, (0, 0, -LF * .93), .27, ((0, .040), (.35, .052), (1, .060)), 'white', back=.0, flat=.30, drag=1., n=14, m=12); s.soft[-1][1]['hand'] = c
    def add_strap(s): V = _rings(np.array([(s.sw + .040, .0, -.062), (s.sw + .030, .0, .02), (s.sw - .015, .0, .128), (s.sw - .050, -.030, .146)]), .009, .015, 8, X=(1, 0, .4), Yv=(0, 1, 0)); s.add((V, _faces(4, 8)), 'che', 'bag')
    # ---- 부드러운 조각: 자세마다 다시 놓는다
    def gown(s, rows, mat, fold=.04, front=False, n=36):
        """다리를 따라 흔들리는 치마와 옷자락. rows = (선 자세의 높이, 반너비, 반두께). 두 다리를 감싸는 둥근 꼴"""
        z, a, b = np.array(rows, float).T; m = 18; zz = np.r_[np.linspace(z[0], z[-2], m - 1), z[-1]]; q = lambda v: PchipInterpolator(z[::-1], v[::-1])(zz); s.soft.append((s._gown, dict(z=zz, a=q(a), b=q(b), fold=fold, front=front, n=n, W=s._wt(zz)), _faces(m, n), mat))
    def _gown(s, g):
        z, n = g['z'], g['n']; m = len(z); th = np.arange(n) / n * 2 * np.pi; c, sn = np.cos(th), np.sin(th); Cn, X, Yv, D, A, B = np.zeros((m, 3)), np.zeros((m, 3)), np.zeros((m, 3)), np.zeros((m, 3)), g['a'].copy(), g['b'].copy(); T = s._mats(); h = s.h
        lag = np.asarray(s.q['lag'], float) @ s.Rf.T * h; u = np.clip((z[0] - z) / (z[0] - z[-1]), 0, 1); legs = {}
        for k in 'rl':
            H, Kn, An = s.p[BI['th.' + k]], s.p[BI['sh.' + k]], s.p[BI['ft.' + k]]; legs[k] = (H, Kn, An)
        for i in range(m):
            if z[i] >= ZH: M = (g['W'][i] @ T).reshape(4, 3); R = M[:3].T; Cn[i] = R @ np.array([0, 0, z[i]]) + M[3]; X[i] = _n(R[:, 0]); Yv[i] = _n(R[:, 1] - X[i] * (R[:, 1] @ X[i]))
            else:
                P2 = []; dd = 0
                for k in 'rl':
                    H, Kn, An = legs[k]; f = (ZH - z[i]) / LT; f2 = (ZK - z[i]) / LS; w = ease(z[i], ZK + .05, ZK - .05); pt = H + (Kn - H) * f if f <= 1 else Kn + (An - Kn) * min(f2, 1.15); P2.append(pt); dd = dd + _n(Kn - H) * (1 - w) + _n(An - Kn) * w
                hold = ease(z[i], ZH, ZH - .06); Cn[i] = (P2[0] + P2[1]) / 2; D[i] = (P2[0] - P2[1]) / 2; d = _n(dd * .5 + np.array([0, 0, -.35])); fw = s.Rp[:, 1]; F = _frame(-d, fw); X[i], Yv[i] = F[:, 0], F[:, 1]
                if hold < 1: d0 = -s.R[0][:, 2]; F = _frame(-_n(d * hold + d0 * (1 - hold)), fw); X[i], Yv[i] = F[:, 0], F[:, 1]
        V = np.zeros((m, n, 3)); wave = 1 + g['fold'] * u[:, None] ** .7 * (np.cos(7 * th + 1.)[None] + .5 * np.cos(11 * th + 2. + 3 * u[:, None]))
        dx, dy = (D * X).sum(1), (D * Yv).sum(1); L = np.hypot(dx, dy); k = np.where(L > 1e-5, 1 / np.maximum(L, 1e-5), 0); e = np.tanh(4. * (dx[:, None] * c + dy[:, None] * sn) * k[:, None]); lr = np.interp(z, [.05, ZK, ZH, ZH + .03], [.040, .052, .072, 0]) * h; A = np.maximum(A * h - np.minimum(L, s.hw * h), lr); B = np.maximum(B * h, lr)
        V = Cn[:, None] + D[:, None] * e[..., None] + (A[:, None] * c * wave)[..., None] * X[:, None] + (B[:, None] * sn * wave)[..., None] * Yv[:, None] + (u ** 1.6)[:, None, None] * lag
        if g['front']: t = np.clip(sn * 1.5 + .35, -1, 1); V = np.where((sn < -.05)[None, :, None], Cn[:, None] + (A[:, None] * .98 * np.sign(c))[..., None] * X[:, None] * np.abs(c)[None, :, None] ** .3 + D[:, None] * e[..., None] + (B[:, None] * .04)[..., None] * Yv[:, None], V)
        V[..., 2] = np.maximum(V[..., 2], s.floor + .004 * h); return np.concatenate([V.reshape(-1, 3), V[:1].mean(1), V[-1:].mean(1) + (Cn[max(m - 3, 0)] - V[-1].mean(0)) * .25])
    def tail(s, bone, at, length, prof, mat, back=.3, flat=1., drag=1., side=0., n=12, m=12, curl=0., bump=0.):
        """매달린 것(긴 머리, 꽁지머리, 목도리 끝): 아래로 처지고 움직임에 뒤처진다"""
        s.soft.append((s._tail, dict(b=BI[bone], at=np.asarray(at, float), L=length, r=PchipInterpolator(*np.array(prof, float).T)(np.linspace(0, 1, m)), back=back, flat=flat, drag=drag, side=side, n=n, m=m, curl=curl, bump=bump), _faces(m, n), mat))
    def _tail(s, g):
        h, m = s.h, g['m']; R = s.R[g['b']]; p = s.p[g['b']] + R @ g['at'] * h; lag = np.asarray(s.q['lag'], float) @ s.Rf.T; P = [p]; u = np.linspace(0, 1, m); Rc = s.R[2]; hd = g.get('hand'); vt = s.vt.get(hd, np.zeros(3)) if hd else 0
        for i in range(1, m):
            f = u[i]; d = _n(np.array([0, 0, -1.]) * (.35 + f) + R @ np.array([g['side'], -1., -.2]) * g['back'] * (1 - f) ** 1.5 + lag * 9 * g['drag'] * f) if not hd else _n(-R[:, 2] * 1.6 * (1 - f) ** 2 - vt * 1.5 * (.25 + f) + np.array([0, 0, -.9]) * (.3 + f)); P.append(P[-1] + d * g['L'] * h / (m - 1))
        P = np.array(P)
        for i in range(1, m) if not hd else ():                                                                                     # 몸을 뚫지 않게 등과 가슴 밖으로 민다
            zf = s.floor + .4 * g['r'][i] * h * g['flat'] + .006 * h
            if P[i][2] < zf: o = R[:, 2] * (1, 1, 0) + 1e-4; P[i] = P[i - 1] * (1, 1, 0) + (0, 0, zf) + _n(o) * g['L'] * h / (m - 1) * .8                 # 바닥에 닿으면 옆으로 퍼진다
            q = Rc.T @ (P[i] - s.p[2]) / h; z = np.clip((q[2] + .10) / .22, 0, 1); a, b = .100 * s.sw / .1 + .012, .072 + .010
            if -.16 < q[2] < .15:
                r = math.hypot(q[0] / a, q[1] / b)
                if r < 1: q[:2] = q[:2] / max(r, 1e-3) if r > .15 else (q[0], -b); P[i] = s.p[2] + Rc @ q * h
        d = np.gradient(P, axis=0); X = np.array([_frame(-x, R[:, 1])[:, 0] for x in d]); Z = -d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); Yv = np.cross(Z, X); r = g['r'] * h * (1 + g['bump'] * np.sin(u * 22.)); return _rings(P, r, r * g['flat'], g['n'], X, Yv)
    # ---- 머리카락과 모자
    def _shell(s, mat, t=.012, line=lambda x, y, z: 0. * x, n=26, m=19, c=(0, .0, .078), r=(.066, .074, .080), grow=None):
        """머리를 감싸는 껍질. line > 0 인 곳(얼굴)은 살 밑으로 숨는다"""
        V, F = ball((0, 0, 0), 1., n, m); x, y, z = V.T; k = ease(line(x, y, z), -.12, .12); R = np.array(r) + t * (1 - k)[:, None] - .012 * k[:, None]; V2 = V * R * (1 + (grow(x, y, z) if grow else 0.))[:, None] + c if grow else V * R + c; s.add((V2 * s.e, F), 'hea', mat)
    def _hair(s, kind):
        e = s.e; face = lambda x, y, z: (y - .10 + .55 * np.maximum(z, 0) ** 2 * -1.6 + .10 * (z < 0)) - .30 * np.abs(x) ** 3 * 0; nape = lambda x, y, z: np.maximum(face(x, y, z), -(z + .72) - .25 * y)
        if kind == 'none': return
        if kind == 'short': s._shell('hair', .014, nape, grow=lambda x, y, z: .05 * np.maximum(z, 0) * np.maximum(y, 0))
        if kind == 'long': s._shell('hair', .013, face); s.tail('hea', (0, -.050 * e, .070 * e), .30, ((0, .052 * e), (.25, .066 * e), (.6, .064), (.88, .050), (1, .022)), 'hair', back=.30, flat=.46, n=18, m=14, drag=.9)
        if kind == 'bun': s._shell('hair', .012, nape); s.add(ball((0, -.052 * e, .150 * e), .036 * e, 14, 9), 'hea', 'hair')
        if kind == 'ponytail': s._shell('hair', .012, nape); s.add(ball((0, -.078 * e, .112 * e), .020 * e, 10, 7), 'hea', 'top'); s.tail('hea', (0, -.082 * e, .112 * e), .25, ((0, .018), (.3, .036), (.7, .030), (1, .010)), 'hair', back=1.7, drag=2., n=12)
        if kind == 'curly':                                                                                                          # 크게 부푼 갸루 머리: 정수리가 높고 굵은 고불머리가 가슴까지
            s._shell('hair', .026, face, grow=lambda x, y, z: .22 * np.maximum(z, 0) ** 1.5 + .05 * np.sin(5 * np.arctan2(y, x)) * np.sin(4 * z))
            for x, y, sd, L, r in ((.066, .012, .6, .29, .031), (-.066, .012, -.6, .29, .031), (.058, -.030, .7, .30, .036), (-.058, -.030, -.7, .30, .036), (.022, -.058, .25, .31, .038), (-.022, -.058, -.25, .31, .038)): s.tail('hea', (x * e, y * e, .075 * e), L, ((0, r * .8), (.3, r * 1.1), (.8, r * 1.05), (1, r * .45)), 'hair', back=.5, side=sd, n=10, m=18, bump=.20)
        if kind in ('cap', 'capback', 'beanie', 'chef', 'crown'): s._shell('hair', .010, nape)
        rim = lambda q: (lambda x, y, z: q - z)
        if kind == 'cap': s._shell('top' if 'gown' in s.wear else 'bag', .020, rim(.18)); V, F = ball((0, .0, .0), (.056, .060, .010), 18, 7); V[:, 2] -= .10 * (V[:, 0]) ** 2 / .056; s.add(((V + (0, .092, .098)) * e, F), 'hea', 'bag')
        if kind == 'capback': s._shell('bag', .020, lambda x, y, z: .26 - z - .22 * np.minimum(y, 0)); V, F = ball((0, .0, .0), (.054, .050, .010), 18, 7); V[:, 2] -= .10 * (V[:, 0]) ** 2 / .054; s.add(((V @ rx(rad(24)).T + (0, -.106, .070)) * e, F), 'hea', 'bag')        # 챙을 뒤로 돌려 쓴 모자
        if kind == 'beanie': s._shell('bag', .020, rim(.10), grow=lambda x, y, z: .10 * np.maximum(z, 0) ** 2); V, F = limb(.022, ((0, .083), (1, .085)), 22, sy=1.10); s.add((np.c_[V[:, 0], V[:, 1], V[:, 2] * .55] * e, F), 'hea', 'trim', (0, 0, .110 * e)); s.add(ball((0, 0, .188 * e), .021 * e, 12, 7), 'hea', 'trim')
        if kind == 'chef':
            V, F = limb(.050, ((0, .068), (1, .066)), 22, sy=1.08); s.add((V * (1, 1, .9) * e, F), 'hea', 'white', (0, -.004, .172 * e)); V, F = ball((0, -.004, .205), (.094, .096, .052), 28, 13); a = np.arctan2(V[:, 1], V[:, 0]); V[:, :2] *= (1 + .07 * np.cos(9 * a))[:, None]; s.add((V * e, F), 'hea', 'white')
        if kind == 'helmet':
            s._shell('white', .034, lambda x, y, z: np.minimum(y - .30, .55 - np.abs(z - .02)) * 1.6, r=(.074, .080, .084)) if 'space' in s.wear else s._shell('bag', .026, lambda x, y, z: np.maximum(np.minimum(y - .15, .55 - z), -(z + .45)))
            if 'space' in s.wear: s.add(ball((0, .022 * e, .078 * e), (.078 * e, .082 * e, .070 * e), 22, 15), 'hea', 'gold')
        if kind == 'gat':                                                                                                            # 갓: 높은 대우와 넓은 양태, 갓끈
            s._shell('hair', .010, nape); V, F = limb(.062, ((0, .050), (1, .062)), 22); s.add((V * (1, 1.05, .82) * e, F), 'hea', 'hat', (0, -.004, .212 * e)); th = _rings(np.array([(0, -.004, .158), (0, -.004, .156), (0, -.004, .150), (0, -.004, .144), (0, -.004, .142)]), (.05, .155, .162, .155, .05), (.05, .155, .162, .155, .05), 34); s.add((th * e, _faces(5, 34)), 'hea', 'hat')
            for g in (1, -1): V = _rings(np.array([(g * .062, .010, .145), (g * .060, .030, .06), (g * .030, .055, -.015), (g * .012, .070, -.08)]) * e, .005, .008, 8, X=(0, 1, 0), Yv=(1, 0, 0)); s.add((V, _faces(4, 8)), 'hea', 'trim')
        if kind == 'crown':                                                                                                          # 익선관: 앞이 낮고 뒤가 높은 두 단, 뒤에서 곧게 선 두 날개
            s._shell('dark', .016, rim(.12)); V, F = ball((0, -.026, .150), (.056, .050, .050), 20, 11); s.add((V * e, F), 'hea', 'dark')
            for g in (1, -1): V, F = ball((0, 0, 0), (.026, .010, .040), 14, 9); V = V @ ry(rad(16 * g)).T; s.add(((V + (g * .025, -.070, .176)) * e, F), 'hea', 'dark')
    # ---- 그물 하나로
    def _build(s, name, glow, rough, col):
        off = 0; Vs, Fs, Ws, M = [], [], [], []; mats = list(dict.fromkeys([p[3] for p in s.parts] + [p[3] for p in s.soft]))
        for V, F, W, m in s.parts: Vs.append(V); Fs.append(F + off); Ws.append(W); M.append(np.full(len(F), mats.index(m))); off += len(V)
        s.V0, s.W = np.concatenate(Vs), np.concatenate(Ws); s.nr = len(s.V0); s.off = []; s.one = s.W.argmax(1); s.mix = np.where(s.W.max(1) < .9999)[0]
        for f, g, F, m in s.soft: n = g['n'] * (len(g['z']) if 'z' in g else g['m']) + 2; s.off.append((off, n)); Fs.append(F + off); M.append(np.full(len(F), mats.index(m))); off += n
        s.F, s.mi = np.concatenate(Fs), np.concatenate(M).astype(np.int32); s.n = off; s.mats = mats
        V = np.random.default_rng(0).normal(size=(off, 3)); s.o = K.mesh(name, V, s.F, None, True, col); [s.o.data.materials.append(K.plain(f'{name}-{m}', tuple(s.cols[m]), .32 if m == 'gold' else rough, Emission_Color=tuple(s.cols[m]), Emission_Strength=dict(stick=2.6, screen=2.6).get(m, glow))) for m in mats]; s.o.data.polygons.foreach_set('material_index', s.mi)
    # ---- 자세 풀기
    def _solve(s):
        q, h, k = s.q, s.h, s.k; R, p = np.zeros((len(BONES), 3, 3)), np.zeros((len(BONES), 3)); f = lambda v: np.asarray(v, float); at = f(q['at']); s.Rf = rz(rad(q['face']) + math.pi); s.floor = at[2]; lf, ls = q['lean']; tw = rad(q['twist']); hu = q['hunch']
        R0 = s.Rf @ rx(-rad(q['tip'][0])) @ ry(rad(q['tip'][1])); s.Rp = Rl = R0 @ rz(rad(q['yaw'])); R[0] = Rl @ rx(-rad(lf * .50)) @ ry(rad(ls * .4)); R[1] = R[0] @ rx(-rad(lf * .27 + hu * .4)) @ ry(rad(ls * .3)) @ rz(tw * .4); R[2] = R[1] @ rx(-rad(lf * .23 + hu * .6)) @ ry(rad(ls * .3)) @ rz(tw * .6); nod, tilt, turn = q['head']; R[3] = R[2] @ rz(rad(turn * .4)) @ rx(-rad(nod * .4)) @ ry(rad(tilt * .4)); R[4] = R[2] @ rz(rad(turn)) @ rx(-rad(nod)) @ ry(rad(tilt))
        up = R0 @ np.array([0, 0, ZH + .02]); p[0] = at + (up + s.Rf @ f(q['hip'])) * h; r = s.rest; p[0][2] += q['lift'] * h
        for i in range(1, 5): p[i] = p[i - 1] + R[i - 1] @ (r[i] - r[i - 1]) * h
        for c, g in SG.items():
            t, sh, ft = BI['th.' + c], BI['sh.' + c], BI['ft.' + c]; p[t] = p[0] + R[0] @ (r[t] - r[0]) * h; a = q['leg_' + c]; w = q['fk_' + c]; Rt = Rl @ rx(rad(a[0])) @ ry(-g * rad(a[1])) @ rz(-g * rad(6 + a[4])); Rs = Rt @ rx(-rad(a[2])); kn = p[t] - Rt[:, 2] * LT * h; an = kn - Rs[:, 2] * LS * h; Rfoot = Rs @ rx(rad(a[3]))
            if w < 1:
                x, y, z, pit = q['foot_' + c][:4]; yaw = -g * rad(q['toe']); F = s.Rf @ rz(yaw); P0 = f(s.world['foot.' + c]) if 'foot.' + c in s.world else at + s.Rf @ np.array([x, y, 0]) * h + np.array([0, 0, z * h]); piv = TOE if pit < 0 else HEEL; Rg = F @ rx(rad(pit)); tg = P0 + (F @ (piv + (0, 0, ANK)) - Rg @ piv) * h
                pole = _n(s.Rf @ np.array([g * .16, 1., .15])); kn2, an2 = ik(p[t], tg, LT * h, LS * h, pole); kn, an = kn2 * (1 - w) + kn * w, an2 * (1 - w) + an * w; Rt = _frame(p[t] - kn, kn - (p[t] + an) / 2 + Rl[:, 1] * 1e-3 + s.Rf[:, 1] * .02 * h); Rs = _frame(kn - an, kn - (p[t] + an) / 2 + s.Rf[:, 1] * .02 * h); Rfoot = Rg if w < .02 else _blend(Rg, Rfoot, w)
            R[t], R[sh], R[ft] = Rt, Rs, Rfoot; p[sh], p[ft] = kn, an
        if q['fk_r'] >= 1 and q['fk_l'] >= 1 and q.get('ground', 1):                                                                  # 두 다리를 각도로 준 자세: 가장 낮은 곳이 바닥에 닿게
            lo = min(min((p[BI['ft.' + c]] + R[BI['ft.' + c]] @ v * h)[2] for v in (TOE, HEEL)) for c in 'rl'); lo = min(lo, p[0][2] - .070 * h, *(p[BI['sh.' + c]][2] - .045 * h for c in 'rl')); p[:, 2] += at[2] + q['lift'] * h - lo
        for c, g in SG.items():
            u, fa = BI['ua.' + c], BI['fa.' + c]; sc = np.clip((q['arm_' + c][0] - 60) / 110, 0, 1) * np.clip(1 - abs(q['arm_' + c][1]) / 90, 0, 1) + np.clip((q['arm_' + c][1] - 60) / 60, 0, 1) * .5; p[u] = p[2] + R[2] @ (r[u] - r[2] + np.array([-g * .010, 0, .026]) * sc) * h; a = q['arm_' + c]; Ru = R[2] @ rx(rad(a[0])) @ ry(-g * rad(a[1])) @ rz(g * rad(a[3])); Ra = Ru @ rx(rad(a[2])); el = p[u] - Ru[:, 2] * LU * h; wr = el - Ra[:, 2] * LF * h; W = s.world.get('hand.' + c); T = q['to_' + c]; w = 1. if W is not None else T[3]
            if w > 0:
                fr = q['in_' + c]; B = dict(c=2, h=4, p=0).get(fr); tg = f(W) if W is not None else p[B] + R[B] @ f(T[:3]) * h; pole = _n((el - (p[u] + wr) / 2) / h * (1 - w) * 4 + R[2] @ f(q['el_' + c]) * w); tg = tg if W is None else tg; tg = wr * (1 - w) + tg * w; el, wr = ik(p[u], tg, LU * h, LF * h, pole); fl = (p[u] + wr) / 2 - el + 1e-6; Ru = _frame(p[u] - el, fl); Ra = _frame(el - wr, (p[u] - el) + fl * .2)
            zf = s.floor + .026 * h
            if q.get('ground', 1) and W is None and min(wr[2], el[2]) < zf:                                                                 # 손과 팔꿈치가 바닥을 뚫지 않게
                tg = np.array([wr[0], wr[1], max(wr[2], zf)]); pole = el - (p[u] + wr) / 2; pole[2] = abs(pole[2]) + .02 * h; el, wr = ik(p[u], tg, LU * h, LF * h, pole); fl = (p[u] + wr) / 2 - el + 1e-6; Ru = _frame(p[u] - el, fl); Ra = _frame(el - wr, Ra[:, 1])
            D = f(q['dir_' + c]); Rh = Ra @ rx(rad(8)); wd = np.linalg.norm(D[:3]); Rh = _blend(Rh, _frame(-R[2] @ D[:3], R[2] @ D[3:]), min(wd, 1.)) if wd > .02 else Rh; Rh = _frame(-f(s.world['dir.' + c][0]), f(s.world['dir.' + c][1])) if 'dir.' + c in s.world else Rh
            R[u], R[fa] = Ru, Ra; p[fa] = el; show = dict(open=('open',), fist=('fist',), point=('fist', 'idx'), v=('fist', 'idx', 'mid'), thumb=('fist', 'thm'), call=('fist', 'thm', 'mid'))['fist' if c in s.grips and q['grip_' + c] == 'open' else q['grip_' + c]]
            for b in ('open', 'fist', 'idx', 'mid', 'thm', 'tool'): i = BI[f'{b}.{c}']; R[i] = Rh * (1. if b in show or b == 'tool' else 1e-3); p[i] = wr
            s.Rh[c] = Rh; s.pw[c] = wr
        s.R, s.p = R, p
    def _mats(s):
        """뼈마다 (R | 옮김) 을 한 줄 12수로: 점' = R (점 - 쉬는 자리) h + 자리"""
        R = s.R * s.h; t = s.p - np.einsum('bij,bj->bi', R, s.rest); return np.concatenate([R.transpose(0, 2, 1).reshape(-1, 9), t], 1)
    def _move(s):
        T = s._mats(); M = T[s.one]; M[s.mix] = s.W[s.mix] @ T; M = M.reshape(-1, 4, 3); V = np.empty((s.n, 3), np.float32); V[:s.nr] = np.einsum('ni,nij->nj', s.V0, M[:, :3]) + M[:, 3]
        if abs(s.q['tip'][0]) + abs(s.q['tip'][1]) > 40 and s.q.get('ground', 1):                                                       # 누운 몸은 가장 낮은 곳이 바닥에 놓이게
            dz = s.floor - V[:s.nr, 2].min()
            if dz > 0: V[:s.nr, 2] += dz; s.p[:, 2] += dz; T = s._mats(); [s.pw.__setitem__(c, s.pw[c] + (0, 0, dz)) for c in s.pw]
        T0 = s._mats; s._mats = lambda: T
        for (f, g, F, m), (a, n) in zip(s.soft, s.off): V[a:a + n] = f(g)
        s._mats = T0; s.verts = V; K.move(s.o, V)
        for i, o, L, Q in s.fix: m = np.eye(4); m[:3, :3] = s.R[i] @ Q; m[:3, 3] = s.p[i] + s.R[i] @ L * s.h; o.matrix_world = Matrix(m.tolist())
        for c, o, L, Q in s.props: Rh = s.Rh[c]; H = np.stack([Rh[:, 0], -Rh[:, 2], Rh[:, 1]], 1); m = np.eye(4); m[:3, :3] = H @ Q; m[:3, 3] = s.get('hand.' + c) + H @ L; o.matrix_world = Matrix(m.tolist())
    Rh, pw, world = {}, {}, {}
    def _apply(s): s._solve(); 0 if s.quiet else s._move(); return s
    # ---- 쓰는 쪽
    def pose(s, at=(0, 0, 0), face=0., **k):
        s.Rh, s.pw, s.world = {}, {}, {}; q = {a: b for a, b in REST.items()}; q.update(at=at, face=face); _fill(q, k); s.q = q; return s._apply()
    def act(s, name, t, at=(0, 0, 0), face=0., phase=0., speed=1., amp=1., v=None, **k):
        u = max((t + phase) * speed, 0.) if name in ONCE else (t + phase) * speed; q = {a: b for a, b in REST.items()}; q.update(at=at, face=face); kw = {x: k.pop(x) for x in list(k) if x in ('side', 'to', 'dur')}; d = ACT[name](u, amp, s, v=v, **kw) if name in ('walk', 'run', 'carry') else ACT[name](u, amp, s, **kw); go = d.pop('go', 0.); _fill(q, d); _fill(q, k)
        if go: f = rad(face); q['at'] = tuple(np.asarray(at, float) + np.array([math.sin(f), -math.cos(f), 0]) * go)
        s.Rh, s.pw, s.world = {}, {}, {}; s.q = q
        if 'hansam' in s.wear and not s.quiet: s.quiet = True; s.wind(lambda u: s.act(name, u, at=at, face=face, phase=phase, speed=speed, amp=amp, v=v, **kw, **k), t); return s
        return s._apply()
    def hand(s, c, p, grip=None, fingers=None, thumb=(0, 0, 1)):
        """손바닥이 p(월드)에 닿게. fingers, thumb = 손가락과 엄지가 향할 쪽(월드)"""
        if grip: s.q['grip_' + c] = grip
        if fingers is not None: s.world['dir.' + c] = (_n(fingers), _n(thumb))
        p = np.asarray(p, float); s.world['hand.' + c] = p
        for _ in range(3): s._solve(); s.world['hand.' + c] = s.world['hand.' + c] + p - s.get('hand.' + c)                              # 손목이 아니라 손바닥이 닿게 몇 번 고친다
        return s._apply()
    def foot(s, c, p): s.world['foot.' + c] = np.asarray(p, float); s.q['fk_' + c] = 0.; return s._apply()
    def get(s, w):
        """'hand.r' 손바닥, 'head' 머리 가운데, 'chest' 'hip' 'foot.l' 의 월드 자리"""
        b, _, c = w.partition('.'); h = s.h
        if b == 'hand': return s.pw[c] - s.Rh[c][:, 2] * .040 * h
        if b == 'foot': return s.p[BI['ft.' + c]] - np.array([0, 0, ANK * h])
        return dict(head=lambda: s.p[4] + s.R[4] @ np.array([0, .006, .075]) * s.e * h, chest=lambda: s.p[2] + s.R[2] @ np.array([0, 0, .06]) * h, hip=lambda: s.p[0].copy())[b]()
    def hold(s, c, o, loc=(0, 0, 0), rot=(0, 0, 0), lean=0.): s.props.append((c, o, np.asarray(loc, float), rx(-rad(lean)) @ rz(rad(rot[2])) @ ry(rad(rot[1])) @ rx(rad(rot[0])))); return s._apply()
    PART = dict(head='hea', neck='nec', chest='che', waist='wai', hip='pel')
    def _bone(s, b): return BI[s.PART.get(b, b)]
    def local(s, b, p): """뼈(head chest hip fa.r ...) 를 기준으로 한 자리(키의 비율; +x 오른손 쪽, +y 앞, +z 위) -> 월드"""; i = s._bone(b); return s.p[i] + s.R[i] @ np.asarray(p, float) * s.h
    def attach(s, b, o, loc=(0, 0, 0), rot=(0, 0, 0)):
        """물건을 몸에 붙인다(이마 수건, 이름표, 조끼). loc = 키의 비율, rot = 도"""
        s.fix.append((s._bone(b), o, np.asarray(loc, float), rz(rad(rot[2])) @ ry(rad(rot[1])) @ rx(rad(rot[0])))); return s._apply()
    def wind(s, f, t, dt=.045):
        """손끝의 긴 소매(hansam)가 손을 따라 흐르게: a.wind(lambda u: a.pose(...), t). act 는 저절로 된다"""
        s.quiet = True; f(t - dt); a = {c: s.pw[c].copy() for c in 'rl'}; f(t); s.vt = {c: (s.pw[c] - a[c]) / dt / s.h for c in 'rl'}; s.quiet = False; return s._apply()
    def hide(s, on=True): on = bool(on); s.o.hide_render = on; [setattr(p[1], 'hide_render', on) for p in s.fix]; [setattr(p[1], 'hide_render', on) for p in s.props]; return s
def _blend(A, B, w): M = A * (1 - w) + B * w; u, _, v = np.linalg.svd(M); R = u @ v; return R if np.linalg.det(R) > 0 else (B if w > .5 else A)
def ik(A, T, a, b, pole):
    """뿌리 A 에서 T 로: 두 마디(길이 a, b). pole = 가운데 마디가 나올 쪽 -> (가운데, 끝)"""
    d = np.asarray(T, float) - A; L = np.linalg.norm(d); u = d / max(L, 1e-6); L = np.clip(L, abs(a - b) + .02 * a, (a + b) * .9985); n = pole - u * (pole @ u); n = _n(n) if np.linalg.norm(n) > 1e-4 else _n(np.cross(u, (.3, .2, 1.))); c = np.clip((a * a + L * L - b * b) / (2 * a * L), -1, 1); return A + (u * c + n * math.sqrt(1 - c * c)) * a, A + u * L
def _fill(q, k):
    """사람이 쓰기 쉬운 꼴(arms=, legs=, hands= ...)을 낱낱의 값으로"""
    for n, v in k.items():
        if v is None: continue
        if n in ('arms', 'legs', 'hands', 'feet'):
            two = v if isinstance(v, dict) else dict(r=v, l=v)
            for c, x in two.items():
                g = SG[c]
                if n == 'arms':
                    if isinstance(x, str) and x in SPOT: fr, p, el, gr = SPOT[x]; q['in_' + c] = fr; q['to_' + c] = (p[0] * g, p[1], p[2], 1.); q['el_' + c] = (el[0] * g, el[1], el[2]); q['grip_' + c] = gr; q['dir_' + c] = dict(pray=(0, .25, 1, 0, -1, .25), face=(-.35 * g, .1, 1, 0, .2, .3), cross=(-1. * g, .15, .1, 0, .3, 1), belly=(-1. * g, 0, -.1, 0, .2, 1)).get(x, (0,) * 6)
                    else: a = tuple(ARMS[x] if isinstance(x, str) else x); q['arm_' + c] = a + REST['arm_r'][len(a):] if len(a) < 4 else a; q['to_' + c] = (0, 0, 0, 0); q['dir_' + c] = (0,) * 6
                elif n == 'legs': a = tuple(LEGS[x] if isinstance(x, str) else x); q['leg_' + c] = a + (0,) * (5 - len(a)); q['fk_' + c] = 1.
                elif n == 'hands': q['grip_' + c] = x
                else: a = tuple(x); q['foot_' + c] = a + (0,) * (4 - len(a)); q['fk_' + c] = 0.
        elif n == 'lean' and np.ndim(v) == 0: q['lean'] = (v, 0)
        elif n == 'hip' and np.ndim(v) == 0: q['hip'] = (0, 0, v)
        else: q[n] = v
def actor(kind='woman', **k): return Actor(kind, **k)
def box(size, col, at=(0, 0, 0), glow=0., round=.30, name='box', rough=.6):
    """모서리가 둥근 상자(의자, 상자, 판). 원점 = 가운데"""
    V, F = ball((0, 0, 0), 1., 28, 15); V = np.sign(V) * np.abs(V) ** round; V /= np.abs(V).max(0); o = K.mesh(name, V * np.asarray(size, float) / 2, F, K.plain(name + 'm', tuple(col), rough, Emission_Color=tuple(col), Emission_Strength=glow)); o.location = tuple(at); return o

# ---------------------------------------------------------------- 몸짓. f(t, 크기, 인형) -> 자세 값. 준비 -> 본 동작 -> 여운
def keyed(t, *ks):
    """(초, 값들) 여러 개 사이를 부드럽게 잇는다. 빠진 값은 앞의 것을 잇는다"""
    st = {}; T = []; cur = {}
    for a, d in ks: cur = {**cur, **d}; T.append((a, cur))
    names = set().union(*(d for _, d in T)); out = {}
    for n in names:
        F = [(a, d.get(n, REST.get(n))) for a, d in T]
        if isinstance(F[0][1], str) or isinstance(F[-1][1], str): out[n] = [v for a, v in F if a <= t + 1e-6 or a == F[0][0]][-1]; continue
        V = [(a, np.asarray(v, float)) for a, v in F]
        if t <= V[0][0]: r = V[0][1]
        elif t >= V[-1][0]: r = V[-1][1]
        else: i = max(j for j, (a, _) in enumerate(V) if a <= t); (a, x), (b, y) = V[i], V[i + 1]; r = x + (y - x) * ease(t, a, b)
        out[n] = float(r) if r.ndim == 0 else tuple(r)
    return out
def _gait(ph, S, duty, hi, back):
    """한 발의 자리 (앞뒤, 높이, 발끝 각도): 디딘 동안은 뒤로 곧게, 뜬 동안은 앞으로 휘어 온다"""
    ph %= 1.
    if ph < duty: u = ph / duty; return S * duty * (.5 - u), 0., 16 * (1 - ease(u, 0, .22)) - 48 * ease(u, .58, 1.)
    u = (ph - duty) / (1 - duty); return S * duty * (-.5 + ease(u) * 1.), hi * math.sin(math.pi * u ** back), -48 * (1 - ease(u, 0, .62)) + 16 * ease(u, .55, 1)
def walk(t, m, s, v=None, **k):
    S = .80 * m; T = 1.02; T = S * s.h / v if v else T; ph = t / T; a, b = _gait(ph, S, .60, .060, .8), _gait(ph + .5, S, .60, .060, .8); w = 2 * math.pi * ph; c = math.cos(w - .55)
    return dict(foot_r=(.030, a[0], a[1], a[2]), foot_l=(-.030, b[0], b[1], b[2]), hip=(.014 * math.sin(w), .012, -.022 + .013 * math.cos(2 * w + 2.4)), yaw=7 * c * m, twist=-15 * c * m, lean=(4, 0), head=(0, 0, 6 * c), arm_r=(-34 * c * m + 4, 7, 24 - 14 * c, 8), arm_l=(34 * c * m + 4, 7, 24 + 14 * c, 8), toe=4., lag=(0, -.020 * (v or 1.2), .004 * math.cos(2 * w)), go=v * t if v else 0.)
def run(t, m, s, v=None, **k):
    S = 1.45 * m; T = .62; T = S * s.h / v if v else T; ph = t / T; a, b = _gait(ph, S, .34, .27, .72), _gait(ph + .5, S, .34, .27, .72); w = 2 * math.pi * ph; c = math.cos(w - .35); up = .5 - .5 * math.cos(2 * w - 2.05)
    return dict(foot_r=(.024, a[0] + .03, a[1] + .02 * up, a[2] * 1.3), foot_l=(-.024, b[0] + .03, b[1] + .02 * up, b[2] * 1.3), hip=(0, .03, -.055 + .055 * up), yaw=10 * c, twist=-24 * c, lean=(17, 0), head=(-10, 0, 10 * c), arm_r=(-52 * c * m - 2, 12, 96 - 18 * c, 14), arm_l=(52 * c * m - 2, 12, 96 + 18 * c, 14), grip_r='fist', grip_l='fist', toe=2., lag=(0, -.060, .010 * math.cos(2 * w)), go=v * t if v else 0.)
def cheer(t, m, s, **k):
    u = ease(t, .10, .34); q = max(t - .30, 0) / .46; b = abs(math.sin(math.pi * q)) if t > .30 else 0; x = math.sin(math.pi * q); ready = ease(t, 0, .12) * (1 - ease(t, .12, .30))
    A = lambda g: (-30 * ready + (168 + 8 * b) * u, 10 + (24 + 6 * g * x) * u, 16 + 60 * ready + (52 * (1 - b)) * u, 0); return dict(arm_r=A(1), arm_l=A(-1), hip=(0, 0, -.075 * ready - .030 * (1 - b) * u), lift=.085 * b * u * m, lean=(10 * ready - 6 * u, 3 * x * u), head=(8 * ready - 16 * u, 6 * x * u, 0), grip_r='fist', grip_l='fist', foot_r=(.075, 0, 0, -34 * b * u), foot_l=(-.075, 0, 0, -34 * b * u), lag=(0, 0, .030 * math.cos(math.pi * q) * u))
WHEN = dict(throw=.62, catch=.45, swing=.55, smash=.62, kick=.52, clap=.17)
def throw(t, m, s, **k):
    return keyed(t, (0., dict(arm_r=(12, 12, 50, 10), arm_l=(20, 10, 50, 10), lean=(2, 0), twist=0., yaw=0., hip=(0, 0, -.01), head=(0, 0, 0), foot_r=(.055, 0, 0, 0), foot_l=(-.055, 0, 0, 0), grip_r='fist', lag=(0, 0, 0))),
        (.42, dict(arm_r=(112, 98, 104, 0), arm_l=(96, 22, 6, 0), lean=(-13, 12), twist=-46., yaw=-34., hip=(.030, -.085, -.045), head=(-6, 0, 62), foot_r=(.075, -.10, 0, 0), foot_l=(-.05, .12, .13, 14), lag=(0, .01, 0))),
        (.62, dict(arm_r=(128, 50, 22, 0), arm_l=(20, 30, 70, 0), lean=(15, -8), twist=26., yaw=16., hip=(-.010, .115, -.070), head=(2, 0, -26), foot_r=(.075, -.14, 0, -46), foot_l=(-.055, .27, 0, 0), lag=(0, -.05, .01))),
        (.86, dict(arm_r=(52, -14, 14, 10), arm_l=(-26, 24, 50, 0), lean=(34, -6), twist=44., yaw=24., hip=(-.012, .150, -.085), head=(-24, 0, -40), foot_r=(.06, -.08, .055, -58), grip_r='open', lag=(0, -.02, 0))), (1.5, dict(lean=(20, -4), head=(-14, 0, -34), hip=(-.010, .130, -.060), lag=(0, 0, 0))))
def _sym(r):
    """오른쪽에 준 값(_r)을 거울에 비춰 왼쪽에도 준다"""
    o = dict(r)
    for n, v in r.items():
        if n.endswith('_r') and n[:-1] + 'l' not in r: o[n[:-1] + 'l'] = v if n[:2] in ('ar', 'gr', 'le', 'fk', 'in') else (-v[0],) + tuple(v[1:]) if n[:2] in ('to', 'el', 'fo') else (-v[0], v[1], v[2], -v[3], v[4], v[5])
    return o
def _d(f, t): f, t = _n(f), _n(t); f = _n(f - t * (f @ t)); return tuple(f) + tuple(t)                                             # 손가락 쪽, 엄지 쪽(엄지를 꼭 지킨다)
def jump(t, m, s, dur=1.05, **k):
    p = t / dur % 1; x = np.clip((p - .34) / .44, 0, 1); air = 4 * x * (1 - x)
    return _sym({**keyed(p, (0, dict(hip=(0, 0, -.03), lean=(5, 0), arm_r=(-10, 14, 24, 8), head=(0, 0, 0), foot_r=(.06, 0, 0, 0), lag=(0, 0, 0))), (.22, dict(hip=(0, -.05, -.175), lean=(34, 0), arm_r=(-62, 16, 20, 8), head=(-20, 0, 0))), (.36, dict(hip=(0, .01, .012), lean=(-4, 0), arm_r=(150, 22, 14, 0), head=(-18, 0, 0), foot_r=(.06, 0, 0, -44), lag=(0, 0, -.05))),
        (.56, dict(hip=(0, .02, 0), lean=(-10, 0), arm_r=(172, 34, 8, 0), foot_r=(.085, -.10, .13, -62), lag=(0, 0, .02))), (.78, dict(hip=(0, 0, -.02), lean=(8, 0), arm_r=(130, 48, 20, 0), foot_r=(.075, 0, 0, -10), lag=(0, 0, .07))), (.87, dict(hip=(0, -.04, -.125), lean=(24, 0), arm_r=(50, 40, 36, 0), head=(6, 0, 0), foot_r=(.07, 0, 0, 0))), (1, dict(hip=(0, 0, -.03), lean=(5, 0), arm_r=(-10, 14, 24, 8), head=(0, 0, 0), lag=(0, 0, 0)))), 'lift': .30 * m * air})
def clap(t, m, s, dur=.36, **k):
    c = abs(math.cos(math.pi * t / dur)) ** .8; b = 1 - c; return _sym(dict(to_r=(.014 + .125 * c * m, .150, .060 + .02 * c, 1.), in_r='c', el_r=(.8, -.1, -.6), dir_r=_d((-.05 + .35 * c, .75, .65), (.25 * c, -.6, .7)), lean=(5 + 3 * b, 0), head=(-6 + 5 * b, 4 * math.sin(math.pi * t / dur / 2), 0), hip=(0, 0, -.012 - .010 * b), foot_r=(.065, 0, 0, 0)))
def bow(t, m, s, **k):
    return _sym(keyed(t, (0, dict(lean=(0, 0), hip=(0, 0, 0), head=(0, 0, 0), arm_r=(3, 7, 10, 10), foot_r=(.036, 0, 0, 0), toe=6., lag=(0, 0, 0))), (.10, dict(lean=(-5, 0), head=(-6, 0, 0))), (.62, dict(lean=(82 * m, 0), hip=(0, -.095, -.012), head=(16, 0, 0), arm_r=(62, 5, 6, 10), lag=(0, .02, 0))), (1.15, dict(lean=(82 * m, 0))), (1.75, dict(lean=(0, 0), hip=(0, 0, 0), head=(0, 0, 0), arm_r=(3, 7, 10, 10), lag=(0, 0, 0)))))
def sit(t, m, s, to=.27, **k):
    """to = 앉는 곳의 높이(키의 비율). 발은 제자리, 엉덩이는 뒤로. 0 이면 바닥에 무릎을 세우고 앉는다"""
    z = to + .062 - (ZH + .02) + .02; y = -.215 if to > .12 else -.34; return _sym(keyed(t, (0, dict(hip=(0, 0, 0), lean=(0, 0), hunch=0., head=(0, 0, 0), arm_r=(3, 9, 16, 12), to_r=(.066, .215, .020, 0.), in_r='p', el_r=(.8, -.5, -.2), foot_r=(.062, 0, 0, 0))), (.38, dict(hip=(0, y * .8, z * .52), lean=(44, 0), arm_r=(40, 10, 24, 10), head=(-14, 0, 0))), (.72, dict(hip=(0, y, z - .014), lean=(16, 0), to_r=(.066, .19, .030, 1.))), (.92, dict(hip=(0, y, z), lean=(4, 0), hunch=8., head=(2, 0, 0)))))
def lie(t, m, s, **k):
    """뒤로 벌렁 눕는다. at = 발, 머리는 등 쪽"""
    return _sym(keyed(t, (0, dict(tip=(0, 0), hip=(0, 0, 0), lean=(0, 0), arm_r=(10, 14, 20, 0), head=(0, 0, 0), foot_r=(.06, 0, 0, 0), toe=12., lag=(0, 0, 0))), (.16, dict(tip=(5, 0), arm_r=(60, 40, 20, 0))), (.62, dict(tip=(-90, 0), hip=(0, 0, .055), arm_r=(120, 72, 14, 0), foot_r=(.085, 0, .15, 40), head=(10, 0, 0), lag=(0, .03, 0))), (.74, dict(hip=(0, 0, .085), foot_r=(.085, 0, .05, 70))), (.92, dict(tip=(-90, 0), hip=(0, 0, .062), arm_r=(140, 66, 18, 0), head=(-4, 0, 0), foot_r=(.085, 0, 0, 74), toe=26., lag=(0, 0, 0)))))
def fall(t, m, s, **k):
    """발이 걸려 앞으로 철퍼덕"""
    w = math.sin(t * 26) * (1 - ease(t, .42, .58)); return {**keyed(t, (0, dict(tip=(0, 0), hip=(0, 0, -.01), lean=(6, 0), head=(0, 0, 0), foot_r=(.05, 0, 0, 0), foot_l=(-.05, -.10, .03, -30), toe=5., lag=(0, 0, 0))), (.18, dict(tip=(13, 0), lean=(-14, 0), head=(-22, 0, 0), foot_l=(-.05, -.22, .16, -60), lag=(0, -.03, 0))), (.42, dict(tip=(34, 0), lean=(6, 0), foot_r=(.05, -.04, .03, -50), foot_l=(-.05, -.16, .24, -80))), (.66, dict(tip=(88, 0), hip=(0, 0, .055), lean=(2, 0), head=(-14, 0, 0), foot_r=(.06, -.02, .10, -80), foot_l=(-.06, -.02, .22, -88), lag=(0, .02, .02))), (.76, dict(tip=(86, 0), hip=(0, 0, .085))), (.94, dict(tip=(90, 0), hip=(0, 0, .058), head=(-30, 0, 30), foot_r=(.07, -.05, 0, -84), foot_l=(-.07, -.05, 0, -84), lag=(0, 0, 0)))),
        'arm_r': tuple(np.array([70 + 70 * w, 50, 20, 0]) * (1 - ease(t, .46, .66)) + np.array([150, 42, 30, 0]) * ease(t, .46, .66)), 'arm_l': tuple(np.array([70 - 70 * w, 50, 20, 0]) * (1 - ease(t, .46, .66)) + np.array([165, 30, 12, 0]) * ease(t, .46, .66))}
def sob(t, m, s, **k):
    b = max(0, math.sin(2 * math.pi * t / .30)) * (.55 + .45 * math.sin(2 * math.pi * t / 1.9)); return _sym(dict(to_r=(.026, .098, .066 - .006 * b, 1.), in_r='h', el_r=(.55, .35, -.8), dir_r=_d((-.30, .10, 1), (.35, -.55, .1)), lean=(22 + 4 * b * m, 0), hunch=26 + 9 * b * m, head=(24 - 4 * b, 0, 5 * math.sin(2 * math.pi * t / 1.9)), hip=(0, -.03, -.030 - .010 * b * m), foot_r=(.045, 0, 0, 0), toe=-4., lag=(0, 0, .006 * b)))
def laugh(t, m, s, dur=2.2, **k):
    p = t / dur % 1; b = abs(math.sin(2 * math.pi * t / .30)); f = .5 - .5 * math.cos(2 * math.pi * p); return dict(lean=(-13 * (1 - f) * m + 46 * f * m + 3 * b, 0), hunch=16 * f, head=(-30 * (1 - f) + 8 * f + 4 * b, 0, 0), hip=(0, .02 * (1 - f) - .05 * f, -.03 - .045 * f - .012 * b), to_r=(.030, .100 + .01 * b, -.070, 1.), in_r='c', el_r=(.9, -.1, -.3), dir_r=_d((-1, .25, 0), (0, .2, 1)), arm_l=(-10 + 95 * f, 40 - 20 * f, 70 - 40 * f, 0), foot_r=(.075, 0, 0, 0), foot_l=(-.075, 0, 0, 0), lag=(0, .02 * f, .012 * b))
def dance(t, m, s, dur=1.9, **k):
    """네 박자: 골반을 좌우로 튕기며 한 팔씩 하늘을 찌른다"""
    p = t / dur * 2 * math.pi; x = math.sin(p); q = np.tanh(2.6 * x) * m; b = abs(math.sin(2 * p)); r, l = .5 + .5 * q, .5 - .5 * q
    A = lambda u: tuple(np.array([20, 38, 108, -30]) * (1 - u) + np.array([158, 34, 6, 0]) * u); return dict(hip=(.060 * q, 0, -.050 + .032 * b), lean=(2, -13 * q), twist=-16 * q, yaw=10 * q, head=(-4 - 5 * b, 12 * q, -14 * q), arm_r=A(r), arm_l=A(l), grip_r='point' if r > .5 else 'fist', grip_l='point' if l > .5 else 'fist', foot_r=(.105, 0, 0, -34 * l), foot_l=(-.105, 0, 0, -34 * r), toe=16., lag=(-.02 * math.cos(p), 0, .02 * math.cos(4 * p)))
def wave(t, m, s, dur=.62, **k):
    u = ease(t + .3, 0, .3); x = math.sin(2 * math.pi * t / dur); return dict(arm_r=(90, 112 + 7 * x, 36 - 38 * x * m, 0), arm_l=(2, 10, 14, 10), lean=(0, -7), head=(-6, 8 + 3 * x, 0), hip=(-.016, 0, -.008 + .005 * x), lag=(0, 0, 0), dir_r=(0,) * 6)
def point(t, m, s, to=0., **k):
    """앞을 가리킨다. to = 위로 드는 각도"""
    return keyed(t, (0, dict(arm_r=(3, 9, 16, 12), arm_l=(3, 9, 16, 12), lean=(0, 0), twist=0., hip=(0, 0, 0), head=(0, 0, 0), foot_l=(-.055, 0, 0, 0), grip_r='open')), (.20, dict(arm_r=(-20, 22, 105, 20), lean=(-7, 0), twist=-24., hip=(0, -.035, -.02), grip_r='point')), (.40, dict(arm_r=(96 + to, -6, 0, 0), arm_l=(-22, 14, 34, 0), lean=(15, 0), twist=22., hip=(0, .075, -.045), head=(-8 - to * .5, 0, -14), foot_l=(-.055, .17, 0, 0))), (.52, dict(arm_r=(90 + to, -4, 4, 0), lean=(12, 0))))
def pray(t, m, s, dur=.9, **k):
    x = math.sin(2 * math.pi * t / dur) * m; return _sym(dict(to_r=(.012, .122, .085 + .012 * x, 1.), in_r='c', el_r=(.85, -.05, -.5), dir_r=_d((0, .30, 1), (0, -1, .3)), lean=(9 + 2 * x, 0), hunch=10., head=(24 + 3 * x, 0, 0), foot_r=(.036, 0, 0, 0), hip=(0, -.01, -.004), toe=6.))
def shrug(t, m, s, **k):
    return _sym(keyed(t, (0, dict(arm_r=(3, 9, 16, 12), head=(0, 0, 0), hip=(0, 0, 0), lean=(0, 0), dir_r=(0,) * 6)), (.14, dict(arm_r=(10, 4, 30, 20), hip=(0, 0, -.022), head=(8, 0, 0))), (.40, dict(arm_r=(18, 30, 100, -52), dir_r=_d((.9, .45, .15), (.3, -.9, .1)), hip=(0, 0, .0), lean=(-5, 0), head=(-4, 17, 0))), (1.05, dict(head=(-2, 15, 0))), (1.5, dict(arm_r=(8, 18, 60, -20), head=(2, 5, 0), lean=(0, 0)))))
def carry(t, m, s, v=None, **k): d = walk(t, m * .8, s, v); [d.pop(x) for x in ('arm_r', 'arm_l')]; d.update(_sym(dict(to_r=(.095, .215, -.075, 1.), in_r='c', el_r=(.75, -.65, -.4), dir_r=_d((-.35, .9, .1), (.2, .1, 1)))), lean=(-9, 0), twist=0., head=(4, 0, 0)); return d
def catch(t, m, s, **k):
    f = dict(in_r='c', el_r=(.8, -.2, -.6), dir_r=_d((-.1, .35, 1), (-1, .1, .1))); return _sym({**f, **keyed(t, (0, dict(to_r=(.10, .16, -.04, .8), lean=(16, 0), hip=(0, -.02, -.070), head=(-10, 0, 0), foot_r=(.095, 0, 0, 0))), (.38, dict(to_r=(.034, .255, .135, 1.), lean=(8, 0), hip=(0, .03, -.025), head=(-14, 0, 0))), (.47, dict(to_r=(.034, .240, .120, 1.))), (.70, dict(to_r=(.036, .130, .010, 1.), lean=(26, 0), hunch=14., hip=(0, -.075, -.085), head=(14, 0, 0))), (1.1, dict(lean=(10, 0), hip=(0, -.04, -.03), head=(4, 0, 0))))})
def hug(t, m, s, to=None, **k):
    """팔을 활짝 벌렸다가 와락. 마주 선 둘의 사이는 키의 .15 (A.HUG * h)"""
    a = keyed(t, (0, dict(arm_r=(20, 20, 20, 0), to_r=(.0, .20, .07, 0.), to_l=(.0, .20, -.02, 0.), lean=(0, 0), hip=(0, 0, 0), head=(0, 0, 0))), (.34, dict(arm_r=(66, 80, 14, 0), lean=(-7, 0), head=(-10, 0, 0), hip=(0, -.03, -.01))), (.70, dict(arm_r=(84, -2, 58, -30), to_r=(-.026, .240, .080, 1.), to_l=(.026, .234, -.024, 1.), lean=(9, 0), hip=(0, .015, -.006), head=(8, 14, 18))), (.88, dict(to_r=(-.032, .226, .074, 1.), to_l=(.032, .220, -.030, 1.), lean=(11, 0), head=(12, 17, 22))))
    a['arm_l'] = a['arm_r']; q = 1 + .0 * t; a['hip'] = (.010 * math.sin(2.6 * max(t - .9, 0)) * q,) + tuple(a['hip'][1:]); return {**a, **dict(in_r='c', in_l='c', el_r=(.9, .1, -.15), el_l=(-.9, .1, -.35), dir_r=(-.95 * ease(t, .4, .7), -.25 * ease(t, .4, .7), 0, 0, .1, 1), dir_l=(.95 * ease(t, .4, .7), -.25 * ease(t, .4, .7), 0, 0, .1, 1))}
HUG = .15
def swing(t, m, s, **k):
    """야구 방망이(오른손 타자). 공은 왼손 쪽에서 온다. a.hold('r', 방망이)"""
    P = lambda x, y, z, f, th: dict(to_r=(x, y, z, 1.), to_l=(x - .012, y + .004, z - .042, 1.), dir_r=_d(f, th), dir_l=_d(f, th)); b = dict(in_r='c', in_l='c', grip_r='fist', grip_l='fist', el_r=(.9, -.3, -.2), el_l=(-.5, .5, -.7))
    return {**b, **keyed(t, (0, {**P(.080, .110, .095, (-.6, .6, 0), (.35, -.15, 1)), **dict(lean=(14, 0), twist=-16., yaw=0., hip=(.012, -.01, -.060), head=(0, 0, 58), foot_r=(.105, 0, 0, 0), foot_l=(-.105, 0, 0, 0))}), (.32, {**P(.122, .060, .120, (-.6, .6, 0), (.55, -.55, .8)), **dict(twist=-42., yaw=-12., hip=(.045, -.01, -.065), head=(0, 0, 84), foot_l=(-.12, .02, .085, 8))}), (.46, {**P(.085, .150, .040, (-.5, .8, 0), (.95, .10, .15)), **dict(twist=-8., yaw=22., hip=(-.010, .0, -.080), head=(4, 0, 40), foot_l=(-.175, .01, 0, 0))}), (.55, {**P(-.010, .205, .000, (-.9, .3, 0), (.35, .95, -.05)), **dict(twist=22., yaw=48., lean=(12, -6), hip=(-.035, .0, -.075), head=(8, 0, -10), foot_r=(.105, .01, 0, -34))}), (.66, {**P(-.095, .165, .060, (-.6, -.6, 0), (-.85, .45, .25)), **dict(twist=44., yaw=66., head=(4, 0, -44))}), (.88, {**P(-.125, .070, .135, (-.2, -.9, 0), (-.35, -.80, .30)), **dict(twist=52., yaw=74., lean=(4, -8), hip=(-.045, .0, -.050), head=(-12, 0, -40), foot_r=(.09, .02, 0, -52))}))}
def smash(t, m, s, **k):
    """뛰어올라 내리꽂는 배드민턴 스매시(오른손). a.hold('r', 라켓, lean=60)"""
    x = np.clip((t - .40) / .46, 0, 1); return {**keyed(t, (0, dict(arm_r=(40, 30, 90, 0), arm_l=(40, 20, 60, 0), lean=(8, 0), twist=0., yaw=0., hip=(0, 0, -.05), head=(-10, 0, 0), foot_r=(.08, 0, 0, 0), foot_l=(-.08, 0, 0, 0), grip_r='fist', lag=(0, 0, 0))), (.36, dict(arm_r=(104, 96, 118, 0), arm_l=(142, 14, 8, 0), lean=(-8, 14), twist=-40., yaw=-42., hip=(.02, -.03, -.135), head=(-26, 0, 62), foot_r=(.085, -.13, 0, 0), foot_l=(-.05, .10, 0, 0))), (.52, dict(arm_r=(118, 80, 128, 0), arm_l=(120, 24, 30, 0), lean=(-18, 8), hip=(0, 0, 0), foot_r=(.08, -.22, .08, -60), foot_l=(-.05, .02, .02, -50), lag=(0, 0, -.05))), (.62, dict(arm_r=(166, 14, 4, 0), arm_l=(60, 30, 80, 0), lean=(8, -8), twist=20., yaw=12., head=(-14, 0, -20), foot_r=(.07, -.20, .13, -64), lag=(0, -.03, 0))), (.76, dict(arm_r=(70, -18, 8, 0), arm_l=(-10, 30, 70, 0), lean=(34, -4), twist=40., yaw=26., head=(-22, 0, -36), foot_r=(.06, .16, .10, 10), foot_l=(-.06, -.12, .06, -40), lag=(0, -.02, .05))), (.95, dict(arm_r=(28, -26, 16, 0), lean=(38, 0), hip=(0, .02, -.110), foot_r=(.06, .20, 0, 0), foot_l=(-.07, -.16, 0, -46), head=(-26, 0, -30))), (1.4, dict(lean=(22, 0), hip=(0, .02, -.07), arm_r=(24, 0, 40, 0), lag=(0, 0, 0)))), 'lift': .20 * m * 4 * x * (1 - x)}
def kick(t, m, s, **k):
    return keyed(t, (0, dict(arm_r=(10, 14, 30, 0), arm_l=(10, 14, 30, 0), lean=(4, 0), twist=0., yaw=0., hip=(0, 0, 0), leg_r=(0, 4, 6, 0, 0), fk_r=1., head=(6, 0, 0), foot_l=(-.045, 0, 0, 0), lag=(0, 0, 0))), (.34, dict(arm_r=(-30, 40, 20, 0), arm_l=(86, 60, 14, 0), lean=(10, -8), twist=26., yaw=-24., hip=(0, .015, -.030), leg_r=(-46, 10, 96, -30, 0), head=(16, 0, 0), lag=(0, -.02, 0))), (.52, dict(arm_r=(56, 40, 10, 0), arm_l=(-34, 50, 14, 0), lean=(-6, -8), twist=-24., yaw=14., hip=(0, .04, -.020), leg_r=(52, 2, 4, -40, 0), head=(20, 0, 0), foot_l=(-.045, 0, 0, -8), lag=(0, .03, 0))), (.70, dict(arm_r=(80, 34, 10, 0), arm_l=(-50, 52, 14, 0), lean=(-17, -6), twist=-32., yaw=24., hip=(0, .06, .012), leg_r=(104 * m, -10, 10, -40, 0), head=(4, 0, 0), foot_l=(-.045, 0, 0, -44))), (1.15, dict(arm_r=(20, 24, 24, 0), arm_l=(4, 24, 24, 0), lean=(6, 0), twist=0., yaw=6., hip=(0, .03, -.03), leg_r=(34, 4, 26, 0, 0), foot_l=(-.045, 0, 0, 0), lag=(0, 0, 0))))
def salute(t, m, s, **k):
    b = dict(in_r='h', el_r=(1., .15, -.05), toe=22., foot_r=(.026, 0, 0, 0), foot_l=(-.026, 0, 0, 0), arm_l=(0, 3, 4, 8)); return {**b, **keyed(t, (0, dict(to_r=(.080, .060, .100, 0.), arm_r=(0, 3, 4, 8), lean=(4, 0), head=(4, 0, 0), dir_r=(0,) * 6, hip=(0, 0, -.006))), (.12, dict(arm_r=(-10, 14, 20, 8), hip=(0, 0, -.014))), (.32, dict(to_r=(.128, .034, .058, 1.), dir_r=(-.70, .26, .56, -.25, .80, -.62), lean=(-5, 0), head=(-6, 0, 0), hip=(0, 0, .004))), (.40, dict(to_r=(.126, .034, .056, 1.), lean=(-3, 0), head=(-4, 0, 0))))}
ACT = {f.__name__: f for f in (walk, run, jump, cheer, clap, bow, sit, lie, fall, sob, laugh, dance, wave, point, pray, shrug, carry, throw, catch, hug, swing, smash, kick, salute)}; ONCE = {'throw', 'cheer', 'bow', 'sit', 'lie', 'fall', 'point', 'shrug', 'catch', 'hug', 'swing', 'smash', 'kick', 'salute'}

# ---------------------------------------------------------------- 떼: 몇 사람만 움직이고 나머지는 같은 그물을 나눠 쓴다
PAL = ((.95, .32, .24), (.98, .74, .22), (.30, .62, .95), (.95, .93, .88), (.42, .80, .58), (.96, .52, .66), (.62, .46, .90))
class Crowd:
    """c = A.crowd(점들(n,2|3), 'jump', face=0);  c.pose(t).  kind = 몸짓 이름 하나나 여럿, sync = 0 제각각 .. 1 다 함께, kinds = 서로 다른 사람의 수(8)"""
    def __init__(s, points, kind='jump', phase=0., face=0., sync=0., kinds=8, h=1.62, wear=('tee pants', 'shirt pants', 'tee skirt', 'jumper pants'), hair=('short', 'long', 'bun', 'ponytail', 'cap', 'beanie'), colors=PAL, bottoms=((.20, .30, .60), (.85, .80, .70), (.35, .30, .32)), seed=1, name='crowd', **k):
        r = np.random.default_rng(seed); P = np.asarray(points, float); P = np.c_[P, np.zeros(len(P))] if P.shape[1] == 2 else P; n = len(P); kinds = min(kinds, n); L = lambda v: (v,) if isinstance(v, str) else v; s.kind, s.phase, s.sync = L(kind), phase, sync; wear, hair = L(wear), L(hair); colors = (colors,) if np.ndim(colors) == 1 else colors
        s.who = [Actor(('woman', 'man')[i % 2], h=h * (1.04 if i % 2 else .97), wear=wear[i % len(wear)], hair=hair[(i * 5 + i // 6) % len(hair)], top=colors[i % len(colors)], bottom=bottoms[i % len(bottoms)], name=f'{name}{i}', **k) for i in range(kinds)]; s.off = r.permutation(kinds) / kinds; s.pick = np.r_[r.permutation(kinds), r.integers(0, kinds, max(n - kinds, 0))][:n]; s.o = []; s.P = P; f = np.broadcast_to(np.asarray(face, float), (n,)) + r.normal(0, 7, n); z = 1 + r.normal(0, .035, n)
        for i in range(n): m = np.eye(4); m[:3, :3] = rz(rad(f[i])) * z[i]; m[:3, 3] = P[i]; o = bpy.data.objects.new(f'{name}-{i}', s.who[s.pick[i]].o.data); K.link(o); o.matrix_world = Matrix(m.tolist()); s.o.append(o)
        [w.hide() for w in s.who]; s.pose(0.)
    def pose(s, t, kind=None, amp=1., speed=1., **k):
        kd = (kind,) if isinstance(kind, str) else kind or s.kind; [w.act(kd[i % len(kd)], t, phase=s.phase + s.off[i] * (1 - s.sync) * 1.1, amp=amp, speed=speed, **k) for i, w in enumerate(s.who)]; return s
    def hide(s, on=True): [setattr(o, 'hide_render', on) for o in s.o]; return s
def crowd(points, kind='jump', phase=0., **k): return Crowd(points, kind, phase, **k)
def rows(n, m, dx=.62, dy=.75, at=(0, 0), seed=3):
    """n 사람씩 m 줄로 엇갈려 선 자리"""
    r = np.random.default_rng(seed); return np.array([((i - (n - 1) / 2 + (j % 2) * .5) * dx + r.normal(0, .06), j * dy + r.normal(0, .07)) for j in range(m) for i in range(n)]) + np.asarray(at, float)[:2]

# ---------------------------------------------------------------- 큰 손. 길이 1 = 손목에서 가운뎃손가락 끝. x = 엄지 쪽, y = 손등, z = 손끝(오른손). 왼손은 x 를 뒤집는다
_MCP = np.array([(.155, .010, .490), (.055, .022, .520), (-.045, .014, .500), (-.137, -.004, .452)]); _SEG = np.array([(.215, .128, .092), (.235, .148, .095), (.220, .138, .092), (.165, .096, .085)]); _RAD = np.array([(.060, .054, .049, .043), (.061, .055, .050, .044), (.058, .052, .047, .042), (.052, .046, .042, .038)]); _CMC, _TS, _TR = np.array([.120, -.045, .105]), (.215, .170, .115), (.082, .064, .056, .047)
#            검지, 중지, 약지, 새끼: (벌림, 첫마디, 둘째, 끝)                                          엄지: 뿌리 뼈의 쪽, 끝 자리, 튀어나올 쪽
_HK = dict(open=(((9, 4, 7, 5), (1, 2, 6, 5), (-7, 5, 8, 6), (-17, 8, 10, 7)), ((.74, -.28, .62), (.530, -.080, .425), (1, -.2, -.6))), flat=(((1, 2, 3, 2), (0, 2, 3, 2), (-1, 2, 3, 2), (-3, 3, 4, 3)), ((.40, -.32, .86), (.272, -.110, .545), (1, -.3, 0))), relax=(((5, 16, 24, 14), (1, 20, 28, 16), (-4, 24, 32, 18), (-10, 26, 34, 18)), ((.60, -.50, .64), (.350, -.255, .455), (1, -.2, -.3))),
           fist=(((2, 80, 100, 62), (0, 84, 102, 62), (-2, 86, 102, 62), (-5, 88, 100, 60)), ((.44, -.66, .60), (.030, -.262, .300), (.9, -.5, .3))), gyaru=(((17, 3, 3, 2), (-15, 3, 3, 2), (-2, 84, 100, 60), (-5, 86, 100, 60)), ((.36, -.68, .60), (-.030, -.245, .315), (.9, -.5, .3))), point=(((2, 3, 3, 2), (0, 82, 102, 62), (-2, 86, 102, 62), (-5, 88, 100, 60)), ((.44, -.66, .60), (.030, -.255, .330), (.9, -.5, .3))), v=(((13, 3, 3, 2), (-11, 3, 3, 2), (-2, 84, 100, 60), (-5, 86, 100, 60)), ((.36, -.68, .60), (-.030, -.245, .315), (.9, -.5, .3))),
           thumb=(((2, 80, 100, 62), (0, 84, 102, 62), (-2, 86, 102, 62), (-5, 88, 100, 60)), ((.80, -.10, .56), (.610, .020, .395), (.5, .3, -1))), call=(((2, 80, 100, 62), (0, 84, 102, 62), (-2, 84, 102, 62), (-24, 3, 5, 3)), ((.82, -.12, .52), (.610, .010, .330), (.5, .3, -1))), pinch=(((3, 50, 46, 30), (0, 42, 50, 32), (-3, 34, 44, 28), (-8, 26, 38, 24)), ((.40, -.62, .68), None, (1, -.5, 0))), hold=(((3, 34, 34, 24), (0, 36, 36, 24), (-2, 36, 36, 24), (-6, 36, 34, 22)), ((.45, -.72, .52), None, (1, -.5, -.2))))
_HO = dict(thumb=((-1, -.10, .10), (0, -1, 0)), call=((-.42, 0, .9), (0, -1, 0)), gyaru=((-.08, -.52, -.85), (0, -.85, .52)), pinch=((-.62, -.12, -.78), (.78, 0, -.62)), hold=((-.9, .12, .35), (0, -1, .05)), point=((-.9, -.25, .35), (0, -1, 0)))      # 안 주면 이 쪽으로 든다(오른손)
def _chain(i, a, gap=0.):
    """손가락 하나의 마디 자리 넷과 끝마디의 손바닥 쪽"""
    s, a1, a2, a3 = a; R = ry(rad(s)); p = [_MCP[i]]; b = 0.
    for L, d in zip(_SEG[i], (a1, a2, a3)): b += d; p.append(p[-1] + R @ np.array([0, -math.sin(rad(b)), math.cos(rad(b))]) * L)
    return np.array(p), R @ np.array([0, -math.cos(rad(b)), -math.sin(rad(b))])
class Hand:
    """h = A.hand('pinch', side='r', size=.20, sleeve=(색));  h.pose(at=, fingers=손끝이 향할 쪽, palm=손바닥이 향할 쪽, kind='pinch', to='open', mix=0..1, gap=집은 틈(손 길이의 비율))"""
    def __init__(s, kind='open', side='r', size=.20, skin=(.95, .60, .42), sleeve=None, glow=.03, name='hand', rough=.55, cuff=(.96, .95, .92), arm=.62):
        s.side, s.size, s.kind, s.arm = side, size, kind, arm; s.g = SG[side]; s.o = bpy.data.objects.new(name + '.' + side, bpy.data.meshes.new(name)); K.link(s.o); s.key = None; s.mats = [K.plain(f'{name}-{i}', tuple(c), rough, Emission_Color=tuple(c), Emission_Strength=glow) for i, c in enumerate((skin, sleeve or skin, cuff))]; s.sleeve = sleeve; s.pose()
    def _state(s, k, gap):
        F, (d, tip, pole) = _HK[k]; F = np.array(F, float)
        if tip is None:
            F[:, 1:3] *= 1 - .55 * min(gap, 1.); p, n = _chain(0, F[0]); p2, n2 = _chain(1, F[1]); w = .0 if k == 'pinch' else .5; tip = p[3] * (1 - w) + p2[3] * w + _n(n * (1 - w) + n2 * w) * (.082 + gap)
        return F, np.array(d, float), np.array(tip, float), np.array(pole, float)
    def _bones(s, F, d, tip, pole):
        L = [(_chain(i, F[i])[0], _RAD[i]) for i in range(4)]; m = _CMC + _n(d) * _TS[0]; e, t = ik(m, tip, _TS[1], _TS[2], _n(pole)); return L, (np.array([_CMC, m, e, t]), np.array(_TR))
    def _mesh(s, key):
        from skimage.measure import marching_cubes
        L, T = s._bones(*key); h = .0165; pts = np.concatenate([p for p, _ in L] + [T[0]]); lo = np.minimum(pts.min(0) - .10, (-.24, -.17, -.10)); hi = np.maximum(pts.max(0) + .10, (.24, .13, .60)); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [np.float32(lo[i] + h * np.arange(n[i])) for i in range(3)]; D = np.full(n, 1., np.float32)
        def cap(A, B, ra, rb, box):
            X, Yy, Z = [ax[i][box[i]] - np.float32(A[i]) for i in range(3)]; X, Yy, Z = X[:, None, None], Yy[None, :, None], Z[None, None, :]; ab = np.float32(B - A); t = np.clip((X * ab[0] + Yy * ab[1] + Z * ab[2]) / max(float(ab @ ab), 1e-9), 0, 1); return np.sqrt((X - t * ab[0]) ** 2 + (Yy - t * ab[1]) ** 2 + (Z - t * ab[2]) ** 2) - (ra + (rb - ra) * t)
        def smin(a, b, k): q = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * q - k * q * (1 - q)
        full = tuple(slice(0, k) for k in n); W = np.array([.0, .0, .02]); P = cap(W + (.02, 0, -.16), W + (.015, 0, .02), .108, .112, full)
        for i, (w, r0, r1) in enumerate(((.050, .098, .080), (.016, .098, .082), (-.026, .095, .078), (-.062, .092, .072))): P = smin(P, cap(np.array([w, 0, .05]), _MCP[i] + (0, -.012, -.02), r0, r1, full), .05)
        P = smin(P, cap(np.array([.075, -.055, .10]), np.array([.105, -.060, .27]), .090, .060, full), .06); P = smin(P, cap(np.array([-.085, -.045, .12]), np.array([-.110, -.035, .33]), .078, .060, full), .06); D = P.copy()
        for (p, r), k in [(l, .045) for l in L] + [((T[0], T[1]), .075)]:
            a, b = p.min(0) - .16, p.max(0) + .16; box = tuple(slice(max(0, int((a[i] - lo[i]) / h)), min(n[i], int((b[i] - lo[i]) / h) + 2)) for i in range(3)); d = None
            for j in range(3): c = cap(p[j], p[j + 1], r[j], r[j + 1], box); d = c if d is None else smin(d, c, .010)
            D[box] = np.minimum(D[box], smin(P[box], d, k))
        D[:, :, 0] = 1.; V, Fc, _, _ = marching_cubes(D, 0., spacing=(h,) * 3); V = V + lo; Fc = Fc[:, ::-1]; Fc = Fc[V[Fc][:, :, 2].max(1) > lo[2] + 1.6 * h]; Vs, Fs, M = [V], [Fc], [np.zeros(len(Fc), np.int32)]; off = len(V)
        def more(G, m): nonlocal off; v, f = G; Vs.append(v); Fs.append(f + off); M.append(np.full(len(f), m, np.int32)); off += len(v)
        if s.sleeve: v, f = limb(s.arm, ((0, .150), (.3, .165), (1, .190)), 24); more((v + (.012, 0, -.10), f), 1); v, f = limb(.030, ((0, .140), (1, .146)), 24); more((v + (.012, 0, -.02), f), 2)
        else: v, f = limb(s.arm, ((0, .104), (.35, .122), (1, .150)), 24); more((v + (.018, 0, -.09), f), 0)
        V = np.concatenate(Vs) * (s.g, 1, 1); F = np.concatenate(Fs); F = F if s.g > 0 else F[:, ::-1]; o = K.mesh('h', V, F.astype(np.int32), None); me = o.data; bpy.data.objects.remove(o); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set('material_index', np.concatenate(M)); old = s.o.data; s.o.data = me; bpy.data.meshes.remove(old); s.L, s.T = L, T
    def pose(s, at=(0, 0, 0), fingers=None, palm=None, kind=None, to=None, mix=0., gap=0., anchor=None, size=None, bend=None):
        """at = 집은 곳(pinch, hold) 이나 손바닥 가운데(나머지)가 놓일 자리. anchor = 'grip' 'palm' 'wrist' 'tip' 로 바꾼다. bend = 네 손가락에 더할 굽힘(도)"""
        s.kind = kind or s.kind; S = s._state(s.kind, gap); df, dp = _HO.get(s.kind, ((0, 0, 1), (0, -1, 0))); fingers = (df[0] * s.g, df[1], df[2]) if fingers is None else fingers; palm = (dp[0] * s.g, dp[1], dp[2]) if palm is None else palm
        if to and mix > 0: S2 = s._state(to, gap); S = tuple(a * (1 - mix) + b * mix for a, b in zip(S, S2))
        if bend: F = S[0].copy(); F[:, 1:] += np.asarray(bend, float).reshape(-1, 1) * (1, 1, .6); S = (F,) + S[1:]
        key = np.concatenate([np.ravel(x) for x in S]).round(3).tobytes()
        if key != s.key: s._mesh(S); s.key = key
        s.size = size or s.size; Z = _n(fingers); Yv = -np.asarray(palm, float); Yv = _n(Yv - Z * (Yv @ Z)); X = np.cross(Yv, Z); s.R = np.stack([X, Yv, Z], 1); s.p = np.zeros(3); a = anchor or ('grip' if s.kind in ('pinch', 'hold') else 'palm'); s.p = np.asarray(at, float) - s.get(a); s.world = s.p; m = np.eye(4); m[:3, :3] = s.R * s.size; m[:3, 3] = s.p; s.o.matrix_world = Matrix(m.tolist()); return s
    def get(s, w='grip'):
        """'grip' 엄지와 손가락 사이, 'palm' 손바닥 가운데, 'wrist', 'tip' 검지 끝, 'thumb' 엄지 끝 (월드)"""
        i, m = s.L[0][0][3], s.L[1][0][3]; q = dict(grip=((i if s.kind == 'pinch' else (i + m) / 2) + s.T[0][3]) / 2, palm=np.array([.0, -.10, .30]), wrist=np.zeros(3), tip=i, thumb=s.T[0][3])[w]; return s.p + s.R @ (q * (s.g, 1, 1)) * s.size
class Pray:
    """두 손을 모은다: p.pose(at, fingers=, rub=-1..1 비비기, apart=벌림(m))"""
    def __init__(s, size=.20, name='pray', **k): s.a, s.b, s.size = Hand('flat', side='r', size=size, name=name + 'r', **k), Hand('flat', side='l', size=size, name=name + 'l', **k), size; s.pose()
    def pose(s, at=(0, 0, 0), fingers=(0, -.12, 1), rub=0., apart=0., yaw=0.):
        at = np.asarray(at, float); M = rz(rad(yaw)); f = M @ np.asarray(fingers, float); x = M @ np.array([1., 0, 0]); u = _n(f)
        for h, g in ((s.a, 1), (s.b, -1)): h.pose(at + x * g * (apart / 2 + .006 * s.size) + u * g * rub * .06 * s.size, fingers=f, palm=-x * g)
        return s
def hand(kind='open', **k):
    """kind = open flat relax fist point v gyaru thumb call pinch hold pray"""
    k.pop('side', 0) if kind == 'pray' else 0; return Pray(**k) if kind == 'pray' else Hand(kind, **k)
def pull(L, R, at, apart, thick=.22, tilt=0., drop=0., kind='hold'):
    """내 눈으로 본 두 손이 물건을 잡고 벌린다(엄지는 앞, 네 손가락은 뒤). L = A.hand('hold', side='l') 화면 왼쪽, R = A.hand('hold', side='r') 화면 오른쪽. at = 가운데, apart = 두 집은 곳의 사이(m), thick = 물건 두께(손 길이의 비율), tilt = 바깥으로 꺾는 각(도) -> 두 집은 자리"""
    at = np.asarray(at, float); a, b = at + (-apart / 2, 0, -drop), at + (apart / 2, 0, -drop); t = rad(tilt)
    for h, p, g in ((L, a, 1.), (R, b, -1.)): c, n = math.cos(t), math.sin(t); f = np.array([.90, 0, .42]); f = np.array([f[0] * c - f[2] * n, .10, f[0] * n + f[2] * c]); h.pose(p, fingers=(g * f[0], f[1], f[2]), palm=(0, -1, .12), kind=kind, gap=thick, anchor='grip')
    return a, b
