"""beds.py : 열두 장의 배경 b01~b12 (12초 고리).
    beds.py lay 이름 ...     층을 하나씩 만든다(tmp/*.npy 에 둔다)      beds.py lay 02     그 장에 드는 층 가운데 없는 것만
    beds.py mix 2 3 ...      섞어서 wav/b02.wav                          beds.py mp3 2 3    deck/media/b02.mp3 (앞뒤 PRE 초의 여분)
큰 생각: 1장의 발굽(세 박자)이 장단이 되고, 달마다 악기가 하나씩 더해진다. 그리고 달마다 아리랑의 한 마디가 숨어 있다: 1월 = 첫째 마디, 2월 = 둘째 마디 ... 8월의 일식은 여덟째 마디 '다' 의 긴 한 음.
13장에서 편지를 읽을 때 가야금이 그 마디들을 달 순서대로 이어 붙인다."""
from stuff import *
import json
TMP = HERE / 'tmp'
ARI = [[('D4', 5), ('E4', 1), ('D4', 2), ('E4', 1)], [('G4', 5), ('A4', 1), ('G4', 2), ('A4', 1)], [('B4', 3), ('A4', 2), ('B4', 1), ('G4', 2), ('E4', 1)], [('D4', 5), ('E4', 1), ('D4', 2), ('E4', 1)],
       [('G4', 5), ('A4', 1), ('G4', 2), ('A4', 1)], [('B4', 2), ('A4', 1), ('G4', 2), ('E4', 1), ('D4', 2), ('E4', 1)], [('G4', 5), ('A4', 1), ('G4', 3)], [('G4', 9)],
       [('D5', 6), ('D5', 3)], [('D5', 3), ('B4', 3), ('A4', 3)], [('B4', 3), ('A4', 2), ('B4', 1), ('G4', 2), ('E4', 1)], [('D4', 5), ('E4', 1), ('D4', 2), ('E4', 1)], [('G4', 9)]]
def ari(i, oct_=0):
    """i 번째 마디(0부터)의 [(여덟째 자리, 음, 길이)]"""
    o, p = [], 0
    for n, d in ARI[i]: o.append((p, n[:-1] + str(int(n[-1]) + oct_), d)); p += d
    return o
def at(bar, e, r=None, j=.006): return bar * BAR + e * E8 + (r.normal(0, j) * SR if r is not None else 0)
def loud(x, L, how='I'):
    """층의 크기를 L LUFS 로. I = 고른 크기, M = 가장 큰 0.4초"""
    w = np.concatenate([x, x[:, :S(1)]], 1); a, b = lufs(w); return x * db(L - (a if how == 'I' else b))
# ---------------------------------------------------------------- 1장 말의 길: scenes/p01/p01.py 의 TRACK, CAM 과 같다
def horse(t):
    """초 -> (화면 x -1..1, 카메라까지의 거리 m). 앞에서는 왼쪽에서 오른쪽으로, 6초에 한 바퀴"""
    a, b, cy = 23., 10.4, 1.3; q = np.linspace(0, TAU, 4001); X, Z = -a * np.cos(q), cy - b * np.sin(q); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Z)))]); s /= s[-1]; u = (.30 + np.asarray(t, float) / 6) % 1; q = np.interp(u, s, q); x, z = -a * np.cos(q), cy - b * np.sin(q) + 27.; return np.clip((x + 2.4) / z * 1.417 - .10, -1.25, 1.25), z
NEAR = 17.9                                                    # 렌즈에 가장 가까이 올 때의 거리(m)
def near(z): return ((NEAR + 3) / (z + 3)) ** 2.3
LAY = {}
def lay(f): LAY[f.__name__] = f; return f
@lay
def drone(r):
    """등의 낮은 울림: 레와 라. 아주 느리게 숨 쉰다. 웃배음이 있어 작은 스피커에서도 들린다"""
    n = LOOP; t = np.arange(n) / SR; o = new(); q = lambda f: round(f * 12) / 12
    for f, a in [(hz('D2'), 1.), (hz('A2'), .30), (hz('D3'), .52), (hz('A3'), .17), (hz('D4'), .085), (hz('E4'), .035)]:
        for d, s in ((-1 / 12, 0), (0, 1), (1 / 12, 0)):
            e = a * (.62 + .38 * lfo(n, r, .08, .25, .5)); x = np.sin(TAU * (q(f) + d) * t + r.random() * 6) * e; p = r.uniform(-.7, .7); o += np.stack([x * (1 - p * .5), x * (1 + p * .5)])
    s = np.stack([warm(c / 3.2, 2.2) for c in o]); return fx(s, ('hp', 38, .7), ('lp', 900, .6), wrap=True)
@lay
def hoofs(r):
    """1장: 렌즈 앞을 지나 뒤로 도는 발굽 두 바퀴"""
    d, w = new(), new()
    for a, k, v in gallop(18, r):
        x, z = horse(a / SR); g = float(near(z)); h = hoof(k, v, r); h = fx(h, ('lp', float(13000 * ((NEAR + 3) / (z + 3)) ** 3.2), .6)); put(d, h, a, g, float(x) * .85); put(w, h, a, g ** .45 * .5, float(x) * .4)
    return d + verb(w, 'lantern') * .30
@lay
def sec(r):
    """초침: 1초에 한 번, 마른 틱. 언제나 똑같은 소리다(23시 59분 59초에 갇힌 1초). 0초에 첫 틱"""
    o = new(); y, q = tick(); [put(o, y, k * SR - q, 1., -.22) for k in range(12)]; return o + verb(o, 'room') * .10
@lay
def fire(r):
    """말의 몸이 타는 소리: 말을 따라 돈다"""
    n = LOOP; t = np.arange(n) / SR; x, z = horse(t); g = near(z); y = roar(n, r, 55, 700); a = (np.clip(x * .8, -1, 1) + 1) * math.pi / 4; o = np.stack([y[0] * np.cos(a), y[1] * np.sin(a)]) * (.18 + .82 * g) * .11; o += crackle(n, r, 7., .8, env=.25 + .75 * g) * .55; return o + verb(o, 'lantern') * .10
@lay
def lantern(r):
    """한지 벽 스물네 칸이 낮게 떤다"""
    n = LOOP; o = []
    for c in range(2): y = sum(noise(n, r, 0, f * .93, f * 1.07) * a * lfo(n, r, .1, .7, .5) for f, a in ((96.4, 1.), (128.6, .8), (192.9, .5), (257.2, .26), (386, .12))); o.append(y)
    o = np.stack(o) * .3; f = new(); [put(f, paper(.55, r, r.uniform(.2, .5), r.uniform(120, 200)), at(b, e, r), 1, r.uniform(-.9, .9)) for b, e in ((0, 7), (2, 4), (4, 1), (5, 5))]; return o + verb(f, 'lantern') * .25 + f * .10
@lay
def hoof_far(r):
    """2장부터: 발굽이 멀리서 장단이 되어 달린다"""
    d = new()
    for a, k, v in gallop(18, r, vel=(.85, .5, .8)): put(d, fx(hoof(k, v, r, 0.), ('lp', 2100, .6)), a, 1., .18 * math.sin(a / LOOP * TAU))
    return d * .5 + verb(d, 'hall') * .22
def bars(r, pat, voice_, room, wet, ps):
    d = new()
    for b in range(6):
        for e, k, v in pat[b % len(pat)]: put(d, voice_[k](v * r.uniform(.88, 1.08), r), at(b, e, r), 1, ps[k] + r.uniform(-.03, .03))
    return d + verb(d, room) * wet
@lay
def janggu(r):
    """세마치: 덩 ─ ─ 덩 ─ 덕 쿵 ─ 덕. 낮은 가죽이 앞에, 채편은 여리게"""
    A = [(0, 'k', .95), (0, 'd', .30), (3, 'k', .62), (3, 'd', .16), (5, 'd', .34), (6, 'k', .74), (8, 'd', .30)]; B = [(0, 'k', .95), (0, 'd', .28), (3, 'k', .58), (5, 'd', .30), (6, 'k', .78), (7, 'k', .30), (8, 'd', .36)]; C = [(0, 'k', .9), (0, 'd', .26), (3, 'k', .6), (5, 'd', .32), (6, 'k', .7), (6.96, 'd', .16), (7.33, 'd', .2), (7.67, 'd', .24), (8, 'd', .30), (8.33, 'd', .22), (8.67, 'd', .26)]
    return bars(r, [A, A, B, A, A, C], dict(k=kung, d=deok), 'room', .35, dict(k=-.22, d=.28))
@lay
def crisp(r):
    """과자 부서지는 바삭: 드문드문, 엇박에"""
    d = new(); [put(d, crunch(r, v, l, k), at(b, e, r), 1, p) for b, e, v, l, k, p in [(0, 4.5, .8, .22, 2, .35), (1, 7, .45, .14, 1, -.4), (2, 5, .6, .3, 3, .1), (4, 1.5, .75, .24, 3, -.25), (5, 4, .35, .12, 1, .5)]]; return d + verb(d, 'room') * .4
@lay
def geo(r):
    """거문고: 첫째 마디(1월). 낮게"""
    d = new(); L = [(0, e, n, l, .8) for e, n, l in ari(0, -1)] + [(1, 0, 'D3', 9, .6)] + [(3, e, n, l, .65) for e, n, l in ari(0, -1)] + [(4, 0, 'G2', 5, .6), (4, 5, 'A2', 4, .5), (5, 3, 'A2', 6, .45)]
    for b, e, n, l, v in L: put(d, pluck(n, min(4, l * .222 + 1.2), v, 'geo', vib=(.25, 4.6, 40) if l > 3 else None, r=r), at(b, e, r), 1, -.12)
    return d * .7 + verb(d, 'hall') * .20
@lay
def dust(r):
    """코코아 가루 사막의 마른 바람"""
    return wind(LOOP, r, 300, (.08, .3), .75)
@lay
def snow(r):
    """눈바람: 높은 데서 휘파람이 새고, 눈알이 쓸린다"""
    n = LOOP; o = wind(n, r, 640, (.08, .35), 1.15, howl=.55); g = lfo(n, r, .1, .6); h = np.stack([noise(n, r, 1.5, 4200, 12500) * g ** 2 * (.5 + .5 * lfo(n, r, 3, 22, .4)) for _ in 'lr']); return o + h * .10
@lay
def ice(r):
    """유리: 둘째 마디(2월). 솔 라 솔 라, 아주 성기게"""
    d = new(); L = [(0, e, n, .75) for e, n, l in ari(1, 1)] + [(1, 4, 'D6', .4), (2, 0, 'E5', .5), (2, 6, 'B5', .32)] + [(3, 0, 'G5', .6), (3, 5, 'A5', .5), (3, 6, 'D6', .55)] + [(4, 3, 'E6', .28), (5, 0, 'A5', .42), (5, 6, 'E5', .36)]
    for i, (b, e, n, v) in enumerate(L): put(d, glass(n, v * r.uniform(.85, 1.1), r), at(b, e, r, .008), 1, (-1) ** i * r.uniform(.15, .6))
    return d * .45 + verb(d, 'hall') * .42
@lay
def murmur(r):
    """광장의 수만 명"""
    x = babble(LOOP, r, 9, 7); x = fx(x, ('hp', 190, .7), ('pk', 430, .8, -5), ('lp', 2300, .5), wrap=True) * (.7 + .3 * lfo(LOOP, r, .08, .4)); return x * .5 + verb(x, 'square') * .42
@lay
def bukk(r):
    """북: 둥 ─ ─ ─ ─ ─ 둥 ─ (둥)"""
    return bars(r, [[(0, 'b', .95), (6, 'b', .55)], [(0, 'b', .8), (5, 'b', .34), (6, 'b', .6)], [(0, 'b', .95), (6, 'b', .5), (8, 'b', .38)]], dict(b=buk), 'square', .42, dict(b=.05))
@lay
def hum(r):
    """셋째 마디(3월): 광장이 멀리서 함께 흥얼거린다(말은 없다)"""
    d = new()
    for b, g in ((0, 1.), (3, .7)):
        for e, n, l in ari(2) + ([(9, 'D4', 7)] if b == 0 else [(9, 'D4', 5), (14, 'E4', 1), (15, 'D4', 2), (17, 'E4', 1)]):
            for o_, v in ((n[:-1] + str(int(n[-1]) - 1), 1.), (n, .55)): put(d, choir(o_, l * E8 / SR + .28, 'eo', v * g * .8, r, 9, .10, .30, breath=.05, high=o_ == n), at(b, e, r, .012))
    return fx(d, ('lp', 1900, .5), ('pk', 520, 1., 2.5), wrap=True) * .42 + verb(d, 'square') * .40
@lay
def dae(r):
    """대금: 넷째 마디(4월) '요' 를 긴 숨으로"""
    d = new(); a = flute([(0, 'D5'), (5 * .2222, 'E5'), (6 * .2222, 'D5'), (8 * .2222, 'E5'), (9 * .2222, 'D5')], 4.3, r, [(0, 0), (.22, .75), (1.1, .9), (2.2, .8), (3.3, .5), (4.3, 0)]); b = flute([(0, 'A4'), (.30, 'B4'), (1.55, 'A4'), (2.0, 'G4')], 3.6, r, [(0, 0), (.3, .55), (1.5, .7), (2.6, .42), (3.6, 0)]); put(d, a, at(0, 0), 1, .15); put(d, b, at(3, 0), .85, .15); return d * .42 + verb(d, 'valley') * .45
@lay
def bugs(r): return insects(LOOP, r)
@lay
def wolf(r):
    d = new(); put(d, howl(r, 4.4, (287, 455, 515, 470, 292)), at(4, 1.5), .8, -.5); return fx(d, ('lp', 1500, .6), wrap=True) * .18 + verb(d, 'valley') * .6
@lay
def hill(r):
    """밤 언덕: 솔잎을 지나는 바람"""
    return wind(LOOP, r, 900, (.08, .25), 1.0)
@lay
def anvil(r):
    """조선소의 망치: 다섯째 마디(5월) 솔 라 솔 라. 멀리서 다른 망치가 답한다"""
    d, f = new(), new()
    for b, g in ((0, 1.), (3, .8)):
        for e, n, l in ari(4): put(d, hammer(n, .8 * g * (1. if e in (0, 6) else .72) * r.uniform(.9, 1.08), r), at(b, e, r, .008), 1, .34)
    for b, e, n, v in [(1, 0, 'D4', .6), (1, 3, 'D4', .42), (2, 0, 'D4', .5), (2, 6, 'E4', .4), (4, 0, 'D4', .6), (4, 3, 'D4', .4), (4, 6, 'D4', .45), (5, 3, 'E4', .4)]: put(f, hammer(n, v, r), at(b, e, r, .012), 1, -.55)
    return fx(d, ('lp', 6500, .6), wrap=True) * .5 + verb(d, 'dock') * .28 + verb(fx(f, ('lp', 3200, .6), wrap=True), 'dock') * .34
@lay
def dock(r):
    """마른 도크: 쇠벽의 낮은 울림, 물방울, 멀리 용접 불꽃"""
    n = LOOP; o = np.stack([sum(noise(n, r, 0, f * .97, f * 1.03) * a * lfo(n, r, .1, .6) for f, a in ((64.3, 1.), (103, .5), (171, .45), (257, .3), (402, .16))) for _ in 'lr']) * .3; d = new()
    for b, e, f in ((0, 7.4, 1280), (2, 2.2, 1510), (3, 6.7, 1130), (5, 1.1, 1420)): t = np.arange(S(.12)) / SR; put(d, np.sin(TAU * f * (t + 1.8 * t * t)) * np.exp(-t / .018) * .4, at(b, e), 1, r.uniform(-.7, .7))
    for b, e, l in ((1, 5, .7), (4, 4, .9)): m = S(l); w = noise(m, r, 1, 2500, 11000) * (r.random(m) < .5) * lfo(m, r, 20, 90, .1) ** 3 * smooth(0, .05, np.arange(m) / SR) * (1 - smooth(l - .2, l, np.arange(m) / SR)); put(d, w, at(b, e), .28, -.6)
    return o + d * .4 + verb(d, 'dock') * .5
@lay
def stadium(r):
    """함성의 파도: 여섯 마디에 한 번 솟았다 가라앉는다"""
    n = LOOP; t = np.arange(n) / SR; w = .5 - .5 * np.cos(TAU * (t / 12 - .10)); w = w ** 1.6; b = noise2(n, r, -1.5, 200, 7000, same=.15); u = voice(b, 'a', 1.1, True) * (.10 + .90 * w) + voice(b[::-1], 'o', 1.05, True) * (.22 + .10 * w); d = new()
    for a, v in ((3.2, .5), (4.6, .8), (5.6, 1.), (6.7, .85), (8.2, .5)): put(d, cheer(2.6, r, v, 16, .5, 1.3), a * SR)
    return u * .42 + d * .50 + verb(d, 'stadium') * .62
@lay
def heart(r):
    """큰북: 쿵쿵 ─ 쿵쿵 ─ 쿵. 심장처럼"""
    p = lambda k: [(0, 'K', 1. * k), (1, 'K', .50 * k), (3, 'K', .78 * k), (4, 'K', .40 * k), (6, 'K', .9 * k)]; K = lambda v, r: skin(r.uniform(.99, 1.01) * 51.4, 1.1, v, r, .55, .038, .52, 820, .16, .9, wood=.16); return bars(r, [p(.78), p(.85), p(.95), p(1.), p(.95), p(.82)], dict(K=K), 'stadium', .22, dict(K=0.))
@lay
def chant(r):
    """여섯째 마디(6월): 붉은 관중이 멀리서 함께 부르는 가락(말은 없다)"""
    d = new()
    for b, g in ((1, .8), (3, 1.)):
        for e, n, l in ari(5) + [(9, 'G4', 8)]:
            for o_, v in ((n[:-1] + str(int(n[-1]) - 1), 1.), (n, .6)): put(d, choir(o_, l * E8 / SR + .22, 'a', v * g, r, 12, .06, .22, breath=.10, high=o_ == n), at(b, e, r, .015))
    return fx(d, ('lp', 2300, .5), wrap=True) * .3 + verb(d, 'stadium') * .5
CH = [['D3', 'G3', 'B3', 'D4', 'G4'], ['D3', 'E3', 'B3', 'E4', 'G4'], ['D3', 'G3', 'C4', 'E4', 'G4'], ['D3', 'A3', 'D4', 'E4', 'A4'], ['D3', 'G3', 'B3', 'D4', 'B4'], ['D3', 'A3', 'D4', 'E4', 'A4']]     # 언제나 레 위에 선다
@lay
def strings(r):
    """따뜻한 현: 여섯 마디의 화음, 낮은 레 위에서. 맨 위에 일곱째 마디(7월) 솔 라 솔"""
    d = new(); T = BAR / SR; sec = ['bass', 'cello', 'cello', 'viola', 'violin']
    for b, c in enumerate(CH):
        for i, n in enumerate(c): put(d, bowed(n, T + .9, sec[i], (.62, .55, .5, .46, .40)[i], r, 8, .55, .85), at(b, 0) - S(.32))
    for b, L in ((0, ari(6, 1)), (3, [(0, 'E5', 6), (6, 'D5', 3)]), (4, ari(6, 1)[:2] + [(6, 'B5', 3)]), (5, [(0, 'A5', 9)])):
        for e, n, l in L: put(d, bowed(n, l * E8 / SR + .35, 'violin', .34, r, 9, .16, .32), at(b, e) - S(.06))
    u = (np.arange(LOOP) / BAR + .06) % 1; e = .50 + .50 * np.sin(np.pi * u) ** .9 * (1 - .35 * u); y = d * e; return y * .55 + verb(y, 'hall') * .40
@lay
def flakes(r):
    """금빛 종이 가루: 높은 음들이 하나씩 떨어진다"""
    d = new(); N = ['D7', 'B6', 'A6', 'G6', 'E6', 'D6', 'B5', 'A5']; k = 0
    for b in range(6):
        for e in sorted(r.choice(18, 7, replace=False) / 2): i = int(np.clip((e / 9 + b % 2) * 4 + r.integers(-1, 2), 0, 7)); put(d, glass(N[i], r.uniform(.15, .5), r, 1.8), at(b, e, r, .02), 1, r.uniform(-.9, .9)); k += 1
    return d * .4 + verb(d, 'hall') * .4
@lay
def hush(r):
    """일식의 정적: 여덟째 마디(8월) '다'. 솔 한 음을 아주 여리게"""
    d = new()
    for t0, n, v, vo in [(0, 'G4', .5, 'u'), (4.0, 'G4', .55, 'u'), (8.0, 'G4', .5, 'u'), (0, 'D4', .42, 'u'), (6., 'D4', .42, 'u'), (2., 'B4', .20, 'u'), (8.6, 'D5', .15, 'u'), (1., 'G3', .36, 'o'), (7., 'G3', .36, 'o')]: put(d, choir(n, 5.6 if n != 'D4' else 7.4, vo, v, r, 9, 1.7, 1.9, high=n[-1] in '45', breath=.05), t0 * SR)
    return d * .22 + verb(d, 'space') * .55
@lay
def low(r):
    """낮은 한 음"""
    n = LOOP; f = np.full(n + S(1.5), hz('D2')); y = saws(f, r, 6, 4, (4.8, 5), 3, .5); y = fx(y, ('lp', 420, .7), ('pk', 64, 1.2, -5), ('pk', 128, 1.5, 5), ('pk', 193, 1.6, 5), ('pk', 322, 2., 3)); y = edge(y, 1.5, 1.5); o = new(); put(o, y, 0); e = .7 + .3 * lfo(n, r, .08, .2); return np.stack([warm(c, 1.6) for c in o * e])
@lay
def still(r):
    """해가 사라진 들판의 서늘한 바람"""
    return wind(LOOP, r, 260, (.08, .2), .7, howl=.18)
@lay
def ring(r):
    """강강술래: 마흔 사람의 발 구름(걸음마다), 치맛자락"""
    d = new(); n = LOOP
    for b in range(18):
        for i in range(9): a = b * BEAT + r.normal(0, .020) * SR; v = r.uniform(.4, 1.) * (1. if b % 3 == 0 else .8); y = skin(r.uniform(72, 104), .22, v, r, .4, .012, .14, 700, .30, .6); put(d, y, a, .4, r.uniform(-.9, .9))
        y = gust(.60, r, 520, 1300, 620, .8, .45, 1.6, -1.6) * (.055 if b % 3 == 0 else .022); put(d, y, b * BEAT - S(.14) + r.normal(0, .02) * SR, r.uniform(.7, 1.1), r.uniform(-.5, .5))
    return d * .6 + verb(d, 'field') * .5
@lay
def farm(r):
    """멀리 풍물: 꽹과리와 징"""
    d = new(); P = [(0, .9, 1.), (2, .4, .4), (3, .7, .7), (5, .5, .4), (6, .8, .8), (7, .35, .35), (8, .55, .4)]
    for b in range(6):
        for e, v, dm in P + ([(8.5, .4, .3)] if b % 3 == 2 else []): put(d, kkwaeng(v * r.uniform(.85, 1.1), r, dm), at(b, e, r, .007), .55, .42)
    for b in (0, 3): put(d, jing(.9, r, 5.5), at(b, 0), 1.2, -.35)
    return fx(d, ('lp', 2600, .6), ('hp', 110, .7), wrap=True) * .30 + verb(fx(d, ('lp', 3400, .6), wrap=True), 'valley') * .34
@lay
def hae(r):
    """해금 느낌의 높은 줄: 아홉째 마디(9월) 레 ─ 레"""
    d = new()
    for b, L in ((0, [(0, 'D5', 6), (6, 'D5', 3)]), (1, [(0, 'B4', 3), (3, 'A4', 6)]), (3, [(0, 'D5', 6), (6, 'E5', 3)]), (4, [(0, 'D5', 9)])):
        for e, n, l in L:
            m = S(l * E8 / SR + .22); t = np.arange(m) / SR; g = curve(m, [(0, -160), (.09, 0), (9, 0)]); f = hz(n) * 2 ** ((g + 34 * smooth(.25, .8, t) * np.sin(TAU * 5.1 * t)) / 1200); y = saws(f, r, 2, 3, (5, 4), 5, .1)[0]; w = noise(m, r, -1, 400, 7000) * .05; e_ = smooth(0, .07, t) * (1 - smooth(t[-1] - .22, t[-1], t)) * (.8 + .2 * np.sin(np.pi * t / t[-1])); y = fx(y + w, ('hp', 300, .7), ('pk', 620, 2.2, 5), ('pk', 1050, 2.4, 6), ('pk', 1900, 2., 4), ('lp', 4200, .6)) * e_; put(d, y, at(b, e, r), .5, -.3)
    return d * .35 + verb(d, 'valley') * .30
@lay
def reed(r):
    """달밤의 억새밭"""
    n = LOOP; o = wind(n, r, 1500, (.1, .4), 1.2); return fx(o, ('hp', 380, .7), wrap=True)
@lay
def gaya(r):
    """밝은 가야금 아르페지오. 센 자리 셋이 열째 마디(10월) 레 시 라"""
    d = new(); P = [['D5', 'G4', 'B4', 'B4', 'E4', 'G4', 'A4', 'D4', 'E4'], ['G4', 'B3', 'D4', 'E4', 'G4', 'B4', 'D5', 'B4', 'G4'], ['E5', 'G4', 'C5', 'B4', 'E4', 'G4', 'A4', 'G4', 'E4'], ['D5', 'A4', 'E4', 'B4', 'G4', 'E4', 'A4', 'E4', 'D4'], ['G4', 'D4', 'B3', 'A4', 'E4', 'D4', 'B4', 'G4', 'D4'], ['A4', 'E4', 'A3', 'D4', 'E4', 'A4', 'B4', 'D5', 'E5']]
    for b, L in enumerate(P):
        put(d, pluck(['D3', 'D3', 'C3', 'D3', 'G3', 'A2'][b], 3.4, .7, r=r), at(b, 0, r), .75, -.25)
        for e, n in enumerate(L): v = (.82 if e % 3 == 0 else .46) * r.uniform(.88, 1.1); put(d, pluck(n, 1.9, v, r=r, bright=1.25, vib=(.18, 5.2, 26) if e % 3 == 0 else None), at(b, e, r, .007), .8, (hz(n) - 330) / 520)
    return d * .55 + verb(d, 'hall') * .20
@lay
def rocket(r):
    """로켓의 낮은 떨림"""
    return rumble(LOOP, r, 62, .8)
@lay
def beat(r):
    """심장 하나: 걸음의 두 배 느리게(1.333초)"""
    d = new()
    for i in range(9):
        for off, f, v in ((0, 52, 1.), (.27, 61, .62)): y = skin(f * r.uniform(.98, 1.02), .42, v, r, .5, .02, .24, 420, .05, .35); t = np.arange(len(y)) / SR; y = warm(y, 2.6) + .20 * v * np.sin(TAU * f * 3.02 * t) * np.exp(-t / .05) * smooth(0, .004, t); put(d, y, i * 2 * BEAT + S(off))
    return fx(d, ('lp', 420, .6), wrap=True) + verb(d, 'room') * .10
@lay
def pen(r):
    """사인펜으로 동그라미를 메우는 소리. 드문드문, 그리고 시험지 한 장 넘어가는 기척"""
    d = new(); [put(d, scratch(r, l, k, v), at(b, e), 1, p) for b, e, l, k, v, p in ((0, 4, .55, 6, .6, .25), (2, 2, .38, 4, .45, .30), (3, 7, .62, 7, .55, .22), (5, 1, .34, 4, .4, .28))]; return d * .8 + verb(d, 'hall') * .10
@lay
def sheet(r):
    """종이 울림: 심장이 뛸 때마다 책상 위 큰 종이가 아주 얕게 떤다. 한 바퀴에 한 번, 옆자리에서 시험지 한 장이 넘어간다"""
    import foley as F
    d, z = new(), new()
    for i in range(9):
        for off, v in ((0, 1.), (.27, .55)): m = S(.42); t = np.arange(m) / SR; x = noise(m, r, -1, 90, 2600) * np.exp(-t / .055); y = svf(x, 188., 9.) * 1.2 + svf(x, 297., 8.) + svf(x, 468., 7.) * .5; put(d, y * v * np.minimum(1, t / .004), i * 2 * BEAT + S(off + .012), .5, -.12)
    flip = F.lay_(1.2, (0, F.rub(.34, r, np.linspace(1500, 2600, S(.34)), 1., (12, 60), .8) * F.hump(.34, .75, 1.6), .5), (.05, F.scat(.45, r, 26, lambda r: F.slap(r, .008, 1400, 9000, r.uniform(.0008, .002)), .8), .5), (.30, F.air(.36, r, 700, 2300, 620, 1., .4, 1.4), .8), (.34, F.rub(.26, r, 1700, .8, (24, 44), .85) * F.hump(.26, .4), .6), (.62, F.hit(r, 128, .03, 1.3, .012, .15, 900), .35), (.62, F.scat(.22, r, 12, lambda r: F.slap(r, .008, 1200, 7000, .0014)), .35)); put(z, flip, S(5.78), 1.15, .42); d = loud(d, -35.5, 'M') + loud(z, -29.5, 'M')
    return d + verb(d, 'hall') * .16
@lay
def ears(r):
    """귀가 먹먹한 높은 한 줄"""
    n = LOOP; t = np.arange(n) / SR; o = np.stack([np.sin(TAU * f * t) * (.55 + .45 * lfo(n, r, .08, .3)) for f in (6172., 6171. + 1 / 3)]); return o + noise2(n, r, -2, 90, 900) * .10
@lay
def nothing(r):
    """아무도 숨 쉬지 않는 교실의 공기"""
    return noise2(LOOP, r, -4, 60, 1400)

# 장마다의 섞음: (층, LUFS, 재는 법). 새로 온 악기가 앞에, 먼저 온 악기는 뒤로 물러나 받친다
MIX = {
    1: [('hoofs', -18.5, 'M'), ('sec', -31.5, 'M'), ('fire', -34.5, 'I'), ('lantern', -39.5, 'I'), ('drone', -38, 'I')],
    2: [('janggu', -20.5, 'M'), ('geo', -23.5, 'M'), ('crisp', -23.5, 'M'), ('hoof_far', -31, 'M'), ('drone', -39, 'I'), ('dust', -39, 'I')],
    3: [('ice', -19.5, 'M'), ('snow', -34.5, 'I'), ('janggu', -28, 'M'), ('hoof_far', -31, 'M'), ('drone', -38, 'I')],
    4: [('bukk', -21, 'M'), ('murmur', -33, 'I'), ('hum', -21, 'M'), ('janggu', -28, 'M'), ('ice', -34, 'M'), ('hoof_far', -34, 'M'), ('drone', -40, 'I')],
    5: [('dae', -20.5, 'M'), ('bugs', -35, 'I'), ('wolf', -27, 'M'), ('hill', -37, 'I'), ('bukk', -28, 'M'), ('ice', -33, 'M'), ('hoof_far', -33, 'M'), ('drone', -37, 'I')],
    6: [('anvil', -20, 'M'), ('dock', -35, 'I'), ('janggu', -26, 'M'), ('bukk', -26.5, 'M'), ('dae', -30.5, 'M'), ('hoof_far', -33, 'M'), ('drone', -39, 'I')],
    7: [('heart', -20, 'M'), ('stadium', -24.5, 'I'), ('chant', -23, 'M'), ('janggu', -26, 'M'), ('anvil', -34, 'M')],
    8: [('strings', -24, 'I'), ('flakes', -25.5, 'M'), ('bukk', -30, 'M'), ('janggu', -29.5, 'M')],
    9: [('hush', -27, 'I'), ('low', -31, 'I'), ('still', -35, 'I')],
    10: [('ring', -23.5, 'M'), ('farm', -21.5, 'M'), ('janggu', -24, 'M'), ('bukk', -26.5, 'M'), ('hae', -24.5, 'M'), ('strings', -34, 'I'), ('reed', -40, 'I')],
    11: [('gaya', -19.5, 'M'), ('rocket', -36.5, 'I'), ('strings', -29.5, 'I'), ('bukk', -25.5, 'M'), ('janggu', -27, 'M'), ('flakes', -33, 'M')],
    12: [('beat', -26.5, 'M'), ('pen', -30, 'M'), ('sheet', -29, 'M'), ('ears', -50, 'I'), ('nothing', -45, 'I')]}
GOAL = {1: -24, 2: -23.5, 3: -24.5, 4: -23.5, 5: -25, 6: -23.5, 7: -22.5, 8: -23, 9: -26.5, 10: -23, 11: -22.5, 12: -30}
def layer(name):
    f = TMP / f'{name}.npy'
    if not f.exists(): a = time.time(); x = LAY[name](dice('lay ' + name)); np.save(f, x.astype(np.float32)); say(f'{name}: {time.time() - a:.1f}s  I {lufs(x)[0]:.1f} M {lufs(x)[1]:.1f}')
    return np.load(f).astype(float)
def mix(n):
    o = new()
    for k, L, how in MIX[n]: o += loud(layer(k), L, how)
    o = fx(o, ('hp', 30, .7), ('pk', 320, .9, -1.5), ('lp', 14500, .7), wrap=True); o = o * db(GOAL[n] - lufs(np.concatenate([o, o[:, :S(.4)]], 1))[0]); return limit(o, -3., wrap=True)
if __name__ == '__main__':
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == 'lay':
        for x in a: [layer(k) for k in ([m[0] for m in MIX[int(x)]] if x.isdigit() else [x])]
    if cmd == 'redo':                                          # 층을 다시 만든다
        for x in a: a_ = time.time(); q = LAY[x](dice('lay ' + x)); np.save(TMP / f'{x}.npy', q.astype(np.float32)); say(f'{x}: {time.time() - a_:.1f}s  I {lufs(q)[0]:.1f} M {lufs(q)[1]:.1f}')
    if cmd == 'mix':
        for x in a: n = int(x); y = mix(n); save(f'b{n:02d}', y); I, M = lufs(np.concatenate([y, y[:, :S(.4)]], 1)); say(f'b{n:02d}  {I:.1f} LUFS  max {M:.1f}  peak {tp(y):.1f}')
    if cmd == 'mp3':
        for x in a: n = int(x); y = load(f'b{n:02d}'); p = S(PRE); z = np.concatenate([y[:, -p:], y, y[:, :p]], 1); save(f'tmp-b{n:02d}', z); say(f'b{n:02d}.mp3', mp3(WAV / f'tmp-b{n:02d}.wav', MEDIA / f'b{n:02d}.mp3', 64, 44100), 'bytes')
