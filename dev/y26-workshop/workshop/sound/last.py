"""last.py : 13장의 한 줄 소리 s13-all (r=0 부터 pages.js 의 tail 까지). 때는 deck/src/pages/p13.js 의 AT, 양은 deck/src/ember.js 의 표(시작과 낱말)를 읽는다.
last.py lay air bell_ gaya_ str_ far hush sea sun yes tail lamb   -> tmp/z-NAME.npy (갈래마다 따로)      last.py mix -> wav/s13-all.wav, deck/media/s13-all.mp3
last.py loop -> b13 (그 뒤를 받치는 12초 파도)      last.py when -> 읽은 때와, 어느 갈래를 다시 깔아야 하는지"""
from turns import *
import json
from lib import _k
def clock():
    """p13.js 의 AT, pages.js 의 tail 과 from, ember.js 의 양"""
    a = {k: float(v) for k, v in re.findall(r'(\w+): ([\d.]+)', re.search(r'\bAT = \{(.*?)\}', (Y / 'deck/src/pages/p13.js').read_text()).group(1))}; q = re.search(r'page\(13, \{(.*?)\n\s*trail', (Y / 'deck/src/pages.js').read_text(), re.S).group(1); a['len'] = float(re.search(r'tail: ([\d.]+)', q).group(1)); a['bed'] = float(re.search(r'bed: ([\d.]+)', q).group(1))
    e = json.loads(re.search(r'^\s*13: (\{.*\}),?\s*$', (Y / 'deck/src/ember.js').read_text(), re.M).group(1)); a['lamb'] = 2. + next(c[1] for c in e['cuts'] if c[0] == 'lamb'); a['bleat'] = [[float(t), w] for t, w in e['cues']['lamb']]; return a
def tact():
    """편지의 박자: p13.js 의 BEAT, FIRST. 마지막 화음은 열두 박 뒤"""
    a = re.search(r'BEAT = ([\d.]+), FIRST = ([\d.]+)', (Y / 'deck/src/pages/p13.js').read_text()); return float(a.group(2)), float(a.group(1))
AT = clock(); LEN = AT['len']; N = S(LEN); BELL, OUT, DARK, DAWN = AT['bell'], AT['out'], AT['dark'], AT['dawn']; FIRST, B = tact(); SIGN = FIRST + 12 * B; FILL, AGAIN, FOLD, TURN = (AT[k] for k in ('fill', 'again', 'fold', 'turn')); BEATS = [float(x) for x in re.search(r'BEATS = \[([\d., ]+)\]', (Y / 'deck/src/pages/midnight.js').read_text()).group(1).split(',')]; GO, JUMP, SUN = DAWN + .5, DAWN + 4.75, DAWN + 6.08; YES = tuple(AT['yes'] + .72 * i for i in range(3)); LAMB = AT['lamb']
Z = {}
def stem(f): Z[f.__name__] = f; return f
def P(b, x, t, g=1., p=None): return put(b, x, S(t), g, p, False)
def line(i): return FIRST + B * i
# ---------------------------------------------------------------- 별, 손님, 불꽃, 등
@stem
def air(r):
    o, w = new(N), new(N); n = S(5.9); t = np.arange(n) / SR; br = .55 + .45 * np.sin(2.4 * t - 1.2); f = hz('D6'); star_ = sum(a * np.sin(TAU * f * q * t + p + .6 * np.sin(TAU * .7 * t + p)) for q, a, p in ((1, 1, 0), (1.0021, .7, 1.), (2.003, .20, 2.), (2.996, .08, .5), (4.02, .03, 1.))); e = smooth(-.2, .8, t) * (1 - smooth(2.1, 2.9, t)) * br; P(w, star_ * e * .0105, 0, 1., .0)
    P(o, wind(S(10), r, 260, (.05, .3), .5, wrap=False) * soft(S(10), [(0, .2), (1, .7), (2.2, 1.3), (3.0, .5), (4.4, .30), (4.62, .0), (10, 0)]), 0, .020)
    # 손님: 왼쪽 아래에서 별 위를 넘어 오른쪽 위로
    d = 2.6; m = S(d); t = np.arange(m) / SR; u = np.clip((t - .55) / .85, -.6, 1.6); e = np.where(t < .55, .05 + .30 * (t / .55) ** 2, 1.) * np.exp(-np.maximum(t - 1.05, 0) / .20); e *= .55 + .45 * np.exp(-((u - .5) / .42) ** 2); p = np.clip(-.95 + 1.9 * u, -1, 1); s = sleigh(d, r, 34., 1., None); s = (s if s.ndim == 1 else s.mean(0))[:m]; dop = 1 + .055 * np.tanh((.5 - u) * 3); s = np.interp(np.cumsum(dop) - dop[0], np.arange(m), s); a = (p + 1) * math.pi / 4; s = s * e * 1.25; P(w, np.stack([s * np.cos(a), s * np.sin(a)]) * 1.3, 1.15 - .55, 1.)
    g = gust(1.35, r, 420, 3100, 700, 1., .42, 2., -.8); g = g.mean(0); q = np.linspace(0, 1, g.size); a = (np.clip(-.9 + 2.2 * (q * 1.35 - .25) / .85, -1, 1) + 1) * math.pi / 4; P(w, np.stack([g * np.cos(a), g * np.sin(a)]), 1.15 - .22, .85); [P(o, hoof(k, .35, r, .2), 1.15 + .14 * k + .06, .30, -.5 + .5 * k) for k in range(3)]
    for i in range(22): v = r.random() ** .8; P(w, ting(r, hz(('D7', 'E7', 'G7', 'A7', 'B6', 'D7')[r.integers(6)]) * r.uniform(.998, 1.002), .22 * (1 - .6 * v), .9), 1.35 + 1.5 * v, .16, -.4 + 1.3 * r.random())
    P(w, spin(gust(1.25, r, 700, 2600, 900, 1.1, .45, 1.6, -.5), 1.5, .2, .9), 1.85, .30)                                       # 휘도는 눈
    # 불씨가 불꽃이 된다 -> 다가온다 -> 한지 벽을 지나 밖으로.  G: 이 토막의 때(5.2초부터 적혀 있다)를 TURN 으로 옮긴다. K_: 등이 돌기 시작하는 때(10.22초로 적혀 있다)
    G = TURN - 5.2; K_ = TURN + 4.45 - 10.22
    n = S(5.2); t = np.arange(n) / SR; q = 5.2 + t; e = np.interp(q, [5.2, 5.32, 5.45, 5.78, 5.9, 6.5, 7.2, 7.56, 7.66, 8.2, 10.4], [0, 1.05, .60, .75, 1.35, 1.0, 1.1, 1.25, .16, .06, .03]); fc = np.interp(q, [5.2, 5.32, 5.8, 7.5, 7.62, 7.72, 10.4], [700, 2600, 2900, 5200, 5200, 620, 420]); f = roar(n, r, 45, 2600, (1.6, 19)); P(o, np.stack([svf(c, fc, .7, 'lp') for c in f]) * e, 5.2 + G, .22); P(o, crackle(n, r, 30, .8, False, env=np.interp(q, [5.2, 5.3, 7.4, 7.6, 7.75, 10.4], [0, 1.4, 1.1, 1., .10, .05])), 5.2 + G, .75)
    P(o, warm(np.sin(TAU * hz('D2') * t), 2.) * np.interp(q, [5.2, 6.2, 7.5, 7.7, 9], [0, .4, 1, .25, 0]), 5.2 + G, .055); P(o, boom(r, 58, .35, .9, 1.8, .04, .1), 5.78 + G, .5); P(o, gust(1.1, r, 160, 1250, 260, .8, .55, 2., -2.4), 7.62 - .62 + G, .62)
    for i in range(7): P(o, paper(.22, r, .7, 170), 7.54 + .028 * i + G, .34, r.uniform(-.8, .8))
    P(o, skin(118, .5, .5, r, .3, .02, .24, 900, .3), 7.62 + G, .5); P(w, gust(1.5, r, 420, 260, 160, .7, .25, 1.4, -2.6), 7.85 + G, .40)
    P(o, modes(.25, np.array([310, 690, 1240]), [.05, .035, .02], [1, .6, .35], r), 10.22 + K_, .055, -.25); P(o, gust(3.0, r, 210, 640, 260, .7, .62, 1.5, -2.), 10.3 + K_, .085, -.2); [P(o, paper(.30, r, .35, 120), 10.6 + .40 * i + K_, .05 + .012 * i, r.uniform(-.6, .2)) for i in range(4)]                                                     # 등이 돌기 시작한다: 나무 굴대, 종이
    n = S(OUT - 8.2 - G + .1); P(o, fx(crackle(n, r, 5.5, .5, False), ('lp', 5200, .6)), 8.2 + G, .13); P(o, roar(n, r, 60, 700, (1.4, 11)) * np.minimum(1, np.arange(n) / SR / 2), 8.2 + G, .010)                             # 두 손 안의 작은 불
    return o + verb(o, 'room', False)[:, :N] * .22 + w + verb(w, 'snow', False)[:, :N] * .50
# ---------------------------------------------------------------- 자정의 큰 시계: 구석을 떠난다, .97 .98 .99, 숨, (종), 여섯 0이 열린다, 열두 달이 시계의 자리로, 한가운데 불씨로
@stem
def mid(r):
    o, w = new(N), new(N); T0_ = BEATS[0] - .8; g = gust(1.0, r, 500, 2100, 260, 1., .55, 2., -1.6).mean(0); q = np.linspace(.85, -.1, g.size); a = (q + 1) * math.pi / 4; P(w, np.stack([g * np.cos(a), g * np.sin(a)]) * 1.41, T0_ - .05, .42)
    for i in range(11): x, k_ = tick(r, .30 + .03 * i, False); P(o, x[k_ - S(.001):], T0_ + .54 + (10 - i) * .022, .34, -.85 + .17 * i)                                                      # 숫자가 하나씩 제자리에
    for j, t in enumerate(BEATS):                                                                                       # 심장과 시계가 한 몸: 갈수록 크다
        v = (.70, .84, 1.)[j]; P(o, boom(r, 46, v, 1.0, 1.7, .05, .12), t, .95); P(o, skin(58, .6, v, r, .4, .03, .34, 520, .16), t, .55); P(o, skin(52, .5, v * .6, r, .4, .03, .30, 420, .10), t + .17, .50); x, k_ = tick(r, 1., False); P(o, x[k_ - S(.001):], t, .95 * v); P(w, glass('D6', .22 * v, r, .9), t, .30)
    P(o, boom(r, 34, 1.2, 2.8, 2.4, .07, .5), BELL, 1.0); P(o, keunbuk(1., r), BELL, .8); P(w, fx(crackle(S(1.6), r, 70, .6, False, env=np.exp(-np.arange(S(1.6)) / SR / .40)), ('hp', 900, .7)), BELL + .02, .55)                                                       # 숫자가 불티로 흩어진다
    for j, nm in enumerate(('G4', 'A4', 'B4', 'D5', 'E5', 'G5')): t = FILL + .095 * j + .10; p = -.75 + .3 * j; P(o, pluck(nm, 2.6, .62, r=r, bright=1.15), t, .95, p); P(w, glass(nm[0] + str(int(nm[1]) + 1), .22, r, 2.2), t + .02, .55, p); P(o, pluck(nm[0] + str(int(nm[1]) - 1), 2.2, .34, r=r), t + .01, .7, p * .6)
    P(w, spin(gust(1.5, r, 240, 1150, 300, .9, .55, 1.8, -2.), .75, .75, .9), AGAIN - .10, .52)                                             # 두 줄이 시곗바늘처럼 돌아 원이 된다
    for j, nm in enumerate(('G5', 'E5', 'D5', 'B4', 'A4', 'G4', 'D5', 'E5', 'G5', 'A5', 'B5', 'D6')): t = AGAIN + .16 + .078 * j; h = TAU * (j + 1) / 12; P(o, pluck(nm, 2.0, .34 + .02 * j, r=r, bright=1.2), t, .85, .85 * math.sin(h)); P(w, glass(nm, .10 + .01 * j, r, 1.8), t, .5, .85 * math.sin(h))
    P(o, pluck('G2', 4.5, .7, r=r), AGAIN + 1.12, .95, -.1); P(o, pluck('D3', 4.0, .55, r=r, vib=(.4, 4.6, 16)), AGAIN + 1.14, .85, .1); P(w, glass('G6', .34, r, 3.), AGAIN + 1.12, .6)
    P(w, spin(suck(FOLD + .80 - FOLD + .25, r, 200, 3000, .8, 3.6, -1.6), 2., 0., .9), FOLD - .22, .55)                                          # 열두 달이 돌며 한가운데로
    for j, nm in enumerate(('D6', 'B5', 'A5', 'G5', 'E5', 'D5', 'B4', 'A4', 'G4', 'E4', 'D4', 'G3')): t = FOLD + .82 * (j / 12) ** .62; P(o, pluck(nm, 1.3, .30 + .025 * j, r=r, bright=1.2), t, .8, .8 * math.cos(j * 1.2) * (1 - j / 12)); P(w, glass(nm, .12, r, 1.1), t, .4, .8 * math.cos(j * 1.2) * (1 - j / 12))
    P(o, skin(74, .5, .7, r, .5, .03, .3, 600, .15), FOLD + .84, .6); t = np.arange(N) / SR; hold = np.interp(t, [0, BEATS[2] + .42, BELL - .03, BELL - .005, BELL], [1, 1, .02, .0, 1.]); o = o * hold; w = w * hold; return o + verb(o, 'hall', False)[:, :N] * .30 * hold + w + verb(w, 'hall', False)[:, :N] * .40 * hold
# ---------------------------------------------------------------- 종
@stem
def bell_(r):
    o = new(N); b = bell(33.2, r); b = np.stack([b, b]) if b.ndim == 1 else b; m = b.shape[1]; t = np.arange(m) / SR; b = b * (1 - smooth(OUT - BELL + .05, OUT - BELL + .85, t)); b = fx(b, ('ls', 95, .7, -5), ('pk', 172, 2., 1.5), ('pk', 257, 1.2, 3.), ('hs', 330, .7, 4.5)); w = smooth(2.4, 13., t); b = b * (1 - w) + fx(b, ('ls', 105, .7, -10)) * w; P(o, b, BELL, 1.); back = b[:, S(.02):S(2.2)][:, ::-1]; k = np.linspace(0, 1, back.shape[1]) ** 3.2; x = fx(back * k, ('hp', 90, .7)); P(o, x, BELL - .05 - 2.18, .30); P(o, suck(.95, r, 160, 900, .6, 3, -2.4), BELL - 1.0, .20)
    wet_ = verb(b, 'valley', False)[:, :S(20)]; P(o, wet_, BELL, .20); return o
# ---------------------------------------------------------------- 가야금: 줄마다 아리랑 한 마디
@stem
def gaya_(r):
    o = new(N); e8 = B / 9; low = ['D3', 'G2', 'E3', 'D3', 'G2', 'E3', 'D3', 'G2', 'D3', 'G2', 'E3', 'D3']
    for i in range(12):
        t = line(i); v0 = .50 + .028 * i; P(o, pluck(low[i], 3.0, v0 * .85, r=r, vib=(.35, 4.6, 14)), t - .012, .85, -.18); x = 0; notes = ARI[i + 1] if isinstance(ARI, dict) else ARI[i]
        for j, (nm, k) in enumerate(notes):
            q = t + x * e8 + r.normal(0, .008) + (.010 if x % 3 else 0); v = v0 * (1. if x % 3 == 0 else .74) * r.uniform(.92, 1.06); L = min(2.6, k * e8 + 1.1); vib = (.16, 5.0, 26 + 3 * k) if k >= 2 else (.3, 5., 10)
            if k >= 3 and nm[0] in 'DG' and r.random() < .7: P(o, pluck({'D': 'E', 'G': 'A'}[nm[0]] + nm[1], .5, v * .45, r=r), q - .075, .7, .12)                                                                      # 앞꾸밈음
            P(o, pluck(nm, L, v, r=r, vib=vib, bright=.95), q, 1., .12 + .10 * math.sin(j + i)); 
            if i >= 8 and x % 3 == 0: P(o, pluck(nm[0] + str(int(nm[1]) + 1), L, v * .42, r=r, bright=1.1), q + .018, .8, .42)
            x += k
    P(o, pluck('G3', 5.0, .62, r=r, vib=(.5, 4.2, 20)), SIGN, 1., .05); P(o, pluck('G2', 5.0, .40, r=r), SIGN - .02, .9, -.1); P(o, pluck('G4', 4.0, .30, r=r, vib=(.6, 4.4, 18)), SIGN + .42, .8, .25)
    return o + verb(o, 'hall', False)[:, :N] * .55
# ---------------------------------------------------------------- 현과 합창: 6월 줄에 처음, 11월 줄에서 가장 넓게, 마지막에 솔 하나
CH = {5: ['E3', 'G3'], 6: ['D3', 'G3', 'A3'], 7: ['G2', 'D3', 'G3', 'B3'], 8: ['D3', 'G3', 'A3', 'D4'], 9: ['G2', 'D3', 'G3', 'B3', 'D4'], 10: ['E2', 'B2', 'E3', 'G3', 'B3', 'E4', 'G4', 'B4'], 11: ['D2', 'A2', 'D3', 'G3', 'A3', 'D4', 'G4', 'A4', 'D5']}
@stem
def str_(r):
    o = new(N)
    for a, d, L, v in ((AGAIN + .1, 2.2, ['D3', 'A3'], .34), (AGAIN + 1.3, 2.2, ['D3', 'A3', 'D4', 'E4'], .44), (AGAIN + 2.6, FOLD - AGAIN - 2.4, ['G2', 'D3', 'G3', 'B3', 'D4'], .42)): P(o, chord(L, d + .9, r, v, 1.0, 1.5), a, .32)                                              # 글이 뜨는 동안의 따뜻한 숨
    for i, L in CH.items():
        k = (i - 5) / 6; v = .40 + .50 * k ** 1.2; d = B + (.95 if i < 11 else .55); t = line(i) - .30
        for n in L: h = hz(n); s = 'bass' if h < 90 else 'cello' if h < 210 else 'viola' if h < 330 else 'violin'; P(o, bowed(n, d, s, v * (1.05 if h < 100 else 1.), r, 9, .55 if i < 9 else .38, .85 if i < 11 else .45), t, .30)
        if i >= 8:
            for n in (['D4', 'G4'], ['D4', 'G4'], ['E4', 'G4', 'B4'], ['D4', 'G4', 'D5'])[i - 8]: P(o, choir(n, d, 'u' if i < 10 else 'o', .20 + .13 * (i - 8), r, 10, .6, .8 if i < 11 else .4, high=hz(n) > 330), t, .34)
    # 높은 가락: 9월부터 바이올린이 아리랑을 겹쳐 부른다
    for i in range(8, 12):
        x = 0
        for nm, k in (ARI[i + 1] if isinstance(ARI, dict) else ARI[i]): P(o, bowed(nm, k * B / 9 + .28, 'violin', .34 + .10 * (i - 8), r, 7, .10, .26), line(i) + x * B / 9 - .05, .34, .25); x += k
    P(o, bowed('G3', 3.7, 'viola', .42, r, 5, .5, 1.6), SIGN - .08, .46); P(o, bowed('G4', 3.2, 'violin', .22, r, 4, .9, 1.5), SIGN + .3, .34); return o + verb(o, 'hall', False)[:, :N] * .60
# ---------------------------------------------------------------- 줄마다 그 달의 먼 메아리
@stem
def far(r):
    o = new(N); oo = [new(S(4.6)) for _ in range(12)]; L = lambda i, x, g, p, d=0.: P(oo[i], x, .35 + d, g, p); L(0, crunch(r, .8, .3, 4, .8), .27, .5); L(0, crunch(r, .5, .2, 3, .8), .19, .6, .34)
    L(1, gust(.9, r, 900, 2600, 1400, 1., .3, 1.4, -.5), .095, None); L(1, glass('A6', .35, r, 1.6), .22, .5, .25); L(2, cheer(1.6, r, .8, 24, .5, .8), .16, None); L(3, howl(r, 1.9, (290, 430, 455, 420, 300)), .20, .6)
    for j in range(3): L(4, horn(r, .5, 'G3', 'D4'), .24 * .55 ** j, (.2, .7, -.3)[j], .42 * j)
    L(5, skin(66, .5, 1., r, .7, .018, .22, 700, .3), .50, .3); L(5, cheer(1.3, r, .7, 20, .2, .8), .13, None, .2); L(6, cheer(1.7, r, 1., 26, .3, 1.), .20, None); L(7, glass('D6', .4, r, 1.8), .28, .5); L(7, glass('G6', .3, r, 1.8), .22, .6, .04)
    for j in range(6): L(8, skin(r.uniform(75, 100), .2, .7, r, .4, .012, .14, 800, .3), .22, r.uniform(-.2, .8), (0, .02, .66, .68, 1.32, 1.35)[j])
    L(8, jing(.6, r, 2.), .16, .4); n = S(1.9); L(9, rumble(n, r, 74, 1.4, False) * np.sin(np.pi * np.linspace(0, 1, n)) ** .8, .22, None); [L(10, scratch(r, .28, 3, .8), .36, .5, .5 * j) for j in range(3)]; L(11, fx(crackle(S(1.4), r, 60, .5, False), ('hp', 1500, .7)), .40, None); [L(11, ting(r, 2350 * q, .5, .5), .20, .5, d) for q, d in ((1, .30), (1.12, .52))]
    want = (-29.5, -29, -27.5, -27.5, -28, -28, -27.5, -28.5, -28, -26.5, -26, -29)                                                 # 달마다 메아리의 크기(가장 큰 0.4초)
    for i, x in enumerate(oo): P(o, x * db(want[i] - lufs(x)[1]), line(i), 1.)
    for i in range(12): P(o, fx(crackle(S(1.3), r, 26, .5, False, env=np.exp(-np.arange(S(1.3)) / SR / .5)), ('hp', 900, .7)), line(i), .040, .35)                                                              # 불씨로 글이 쓰인다
    d = fx(o, ('hp', 150, .7), ('lp', 5600, .6)); d = d * np.array([[.72], [1.12]]); y = d * .50 + verb(d, 'valley', False)[:, :N] * .62; got = [lufs(y[:, S(line(i)):S(line(i) + B)])[1] for i in range(12)]; y = y * db(float(np.mean(np.array(want) - got))); say('메아리', ' '.join(f'{q + np.mean(np.array(want) - got):.0f}' for q in got)); return y
def horn(r, v, a, b, dur=.62):
    """뿔피리: 아래에서 밀어 올리는 두 음"""
    n = S(dur); t = np.arange(n) / SR; f = hz(a) * (hz(b) / hz(a)) ** smooth(.10, .26, t); f = f * (1 + .012 * np.sin(TAU * 5.2 * t) * smooth(.25, .5, t)) * (1 + .03 * np.exp(-t / .02)); y = saws(f, r, 2, 4, (5, 4), 4, .2); y = y.mean(0) if y.ndim > 1 else y; e = smooth(0, .05, t) * (1 - smooth(dur - .2, dur, t)); c = svf(y, 420 + 1500 * e, .8, 'lp') + .5 * svf(y, 1150, 2.5); return warm((c + noise(n, r, -1, 300, 5000) * .05) * e * v * 1.6, 1.4) * .8
# ---------------------------------------------------------------- 바다와 거인의 걸음
@stem
def sea(r):
    o, h = new(N), new(N); D0 = DAWN - 1.6; W = [(-.5, .30), (1.7, .55), (4.0, .60), (7.1, 1.), (9.7, .8), (12.1, .7), (14.2, .6)]; n = N - S(D0); w = waves(n, r, [(t + 1.6, v) for t, v in W], 1., False); t = np.arange(n) / SR - 1.6; P(o, w * np.interp(t, [-.8, .4, 4.7, 5.1, 6.0, 6.6, 8.6, 14.6, 15.8], [0, .8, .8, .8, .8, 1., .95, .62, 0]), D0, .30)
    P(o, wind(n, r, 210, (.05, .25), .5, wrap=False) * np.interp(t, [-.8, .8, 4.8, 5.1, 6.1, 15.8], [0, 1, 1.4, 1.2, .6, .0]), D0, .06); S9 = (.86, 1.34, 1.81, 2.33, 2.81, 3.28, 3.80, 4.28, 4.75)
    for j, q in enumerate(S9):                                                                                          # 거인의 말: 낮고 멀고 느리다
        a = DAWN + q; k = j % 3; v = (.62, .5, 1.)[k] * (.55 + .45 * j / 8); x = hoof(k, v, r, .4); x = x.mean(0) if x.ndim > 1 else x; x = np.interp(np.arange(int(x.size / .55)) * .55, np.arange(x.size), x); p = -.75 + .72 * j / 8; P(h, fx(x, ('lp', 2400, .6)), a, .62, p); P(h, skin(44, 1.3, v, r, .5, .05, .8, 420, .12), a, .75, p * .6)
    n = S(5.2); t = np.arange(n) / SR; P(o, chord(['D2', 'A2'], 5.0, r, .5, 2.8, .10, 'bass'), DAWN + .1, .34); P(o, chord(['D3', 'A3', 'D4'], 3.6, r, .5, 2.8, .10), DAWN + 1.5, .24)                         # 낮은 현이 조금씩 차오르다 함께 끊긴다
    P(o, choir('A3', 2.6, 'u', .4, r, 10, 2., .10), DAWN + 2.4, .26); a_ = new(N); P(a_, suck(1.02, r, 140, 2600, .8, 4.2, -2.2), SUN - 1.05, .62); b = glass('D6', .5, r, 3.); b = b[..., ::-1][..., -S(1.0):]; P(a_, b * np.linspace(0, 1, b.shape[-1]) ** 2.5, SUN - 1.03, .34)                                  # 뛰어오름: 들숨만 남는다
    T_ = np.arange(N) / SR; g = np.interp(T_, [0, JUMP + .10, JUMP + .36, SUN - .02, SUN], [1, 1, .055, .035, 1]); w_ = np.interp(T_, [0, JUMP + .16, JUMP + .62, SUN - .02, SUN], [1, 1, .10, .035, 1])                    # 뛰어오르는 순간 발굽도 바람도 물러난다
    return o * g + h * .55 * g + verb(h, 'valley', False)[:, :N] * .85 * w_ + a_ + verb(a_, 'hall', False)[:, :N] * .15
# ---------------------------------------------------------------- 해: 열두 달의 소리가 한꺼번에
@stem
def sun(r):
    o, h, d = new(N), new(N), new(N); a = SUN; bt = BEAT / SR; P(d, boom(r, hz('G1'), 1.25, 2.6, 2.8, .06, .8), a, 1.2); P(d, keunbuk(1.2, r), a, .9); P(h, jing(1.0, r, 7.), a, .75, -.35); P(h, kkwaeng(1.2, r, 2.5, 1.6), a, .55, .35); b = fx(bell(9.5, r), ('ls', 100, .7, -4)); P(h, b * .8, a, .70)
    for n, v in (('G2', 1.), ('D3', .9), ('G3', .9), ('B3', .8), ('D4', .9), ('G4', .95), ('B4', .85), ('D5', .9), ('G5', .7)): h0 = hz(n); P(h, bowed(n, 4.2, 'bass' if h0 < 100 else 'cello' if h0 < 200 else 'viola' if h0 < 300 else 'violin', v, r, 11, .035, 2.6), a - .02, .62)
    for n, v in (('G3', .8), ('D4', .85), ('G4', .9), ('B4', .8), ('D5', .8), ('G5', .5)): P(h, choir(n, 4.0, 'a', v, r, 14, .07, 2.5, high=hz(n) > 330), a, .66)
    L = [('G4', 1), ('A4', 1), ('B4', 1), ('D5', 1), ('E5', 1), ('G5', 1), ('A5', 1), ('B5', 1), ('D6', 1)]; [P(h, pluck(n, 1.8, .95, r=r, bright=1.4), a + .02 + i * bt / 6, 1.25, -.7 + 1.4 * i / 8) for i, (n, _) in enumerate(L)]; [P(h, pluck(n, 1.8, .8, r=r, bright=1.3), a + bt * (2 + i / 6), 1.05, .7 - 1.4 * i / 8) for i, n in enumerate(('G5', 'E5', 'D5', 'B4', 'A4', 'G4', 'D4', 'B3', 'G3'))]
    for q, k, v in gallop(4, r):                                                                                       # 땅 위의 말들이 한꺼번에 달린다
        s = q / SR
        if s < 2.65: f = .75 + .25 * (1 - s / 2.7); [P(d, hoof(k, v * f * r.uniform(.8, 1.), r, 1.), a + s + r.normal(0, .012), .72 if j == 0 else .40, (0, -.7, .7)[j]) for j in range(3)]
    for i in range(4):
        s = i * bt; v = 1 - .16 * i; P(d, buk(v, r), a + s, .75, -.2); P(d, keunbuk(v * .8, r), a + s, .45); [P(h, kkwaeng(v * w * .8, r, dm), a + s + x * bt / 3, .48, .45) for x, w, dm in ((0, 1., .6), (1, .4, 2.), (1.5, .35, 2.), (2, .7, 1.2))]; [P(d, deok(v * w, r), a + s + x * bt / 3, .85, .3) for x, w in ((1, .6), (2, .9), (2.5, .5))]; P(h, hammer('G4' if i % 2 else 'D4', v * .7, r, 1.6), a + s + bt * 2 / 3, .34, .6)
    P(h, cheer(3.2, r, 1.2, 40, .06, 1.6, up=1.2), a, .55); P(h, crunch(r, 1., .3, 5, 1.), a, .5, -.5); P(h, crunch(r, .9, .3, 5, 1.), a + .02, .5, .5); P(h, howl(r, 2.4, (300, 455, 470, 440, 330)), a + .25, .16, -.7); sl = sleigh(2.2, r, 26., .8, None); P(h, sl * np.linspace(1, 0, sl.shape[-1]), a, .28, None); n = S(2.6); t = np.arange(n) / SR; P(d, rumble(n, r, 84, 1.3, False) * np.exp(-t / .9), a, .30); P(h, noise2(n, r, 1, 3500, 14000, same=0.) * np.exp(-t / .50) * .5, a, .55)
    P(h, flute([(0, hz('D5')), (.10, hz('G5')), (2.4, hz('G5')), (2.7, hz('A5')), (2.8, hz('G5'))], 3.3, r, None), a + .1, .30, -.25) if False else None
    for i in range(26): u = r.random() ** .8; P(h, glass(('D6', 'E6', 'G6', 'A6', 'B6', 'D7', 'G7')[r.integers(7)], r.uniform(.1, .35) * (1 - .5 * u), r, 1.6), a + .15 + 2.5 * u, .95, r.uniform(-.95, .95))                                                                         # 물 위의 윤슬
    y = d + h * .85 + verb(h, 'square', False)[:, :N] * .40 + verb(d, 'hall', False)[:, :N] * .22; t = np.arange(N) / SR; y *= np.interp(t, [0, a + 1.4, a + 2.45, a + 3.5, a + 6.5, a + 8], [1, 1, .55, .20, .06, 0]); k = np.abs(y).max() * .36; y = k * np.tanh(y / k)
    return y
# ---------------------------------------------------------------- 응: 세 획이 한 화음으로 쌓인다
@stem
def yes(r):
    """위의 ㅇ(레 라: 열려 있다) -> ㅡ(솔 레가 얹혀 기다린다) -> 물속의 ㅇ(낮은 솔과 시가 들어와 으뜸화음이 된다). 획이 그어지는 동안 부풀고, 마지막 획이 닫히는 순간에 완성된다"""
    c, w = new(N), new(N); y1, y2, y3 = YES; END = y3 + .46; hold = END + .55; sec = lambda h: 'bass' if h < 90 else 'cello' if h < 210 else 'viola' if h < 330 else 'violin'
    for nm, v, t, att, to, rel in (('D2', .62, y1, .30, y3 + .10, .7), ('D3', .74, y1, .28, hold, 2.4), ('A3', .66, y1, .28, y3 + .16, .8), ('G3', .74, y2, .20, hold, 2.4), ('D4', .72, y2, .20, hold, 2.4), ('G2', 1., y3, .20, hold + .3, 2.8), ('B3', .92, y3, .30, hold, 2.4), ('G4', .92, y3, .32, hold, 2.3), ('B4', .74, y3, .36, hold, 2.2), ('D5', .62, y3, .40, hold, 2.0)):
        h = hz(nm); P(c, bowed(nm, to - t + rel, sec(h), v, r, 9, att, rel), t - .02, .62)
    for nm, vw, v, t, to in (('D3', 'u', .40, y1, hold), ('A3', 'u', .40, y1, y3 + .2), ('D4', 'o', .46, y2, hold), ('G3', 'o', .42, y2, hold), ('B3', 'a', .62, y3, hold), ('G4', 'a', .62, y3, hold), ('D5', 'a', .42, y3, hold)): P(c, choir(nm, to - t + 2.2, vw, v, r, 12, .30, 2.1, high=hz(nm) > 330), t, .42)
    for t, L, v, big in ((y1, ('D3', 'A3', 'D4'), .80, 0), (y2, ('G3', 'D4', 'G4'), .92, .3), (y3, ('G2', 'D3', 'G3', 'B3', 'D4', 'G4'), 1., 1)):                                                                # 획이 닿는 순간: 줄과 북
        [P(c, pluck(nm, 3.4, v * (1 - .05 * j), kind='geo' if hz(nm) < 200 else 'gaya', r=r), t + .014 * j, .86, -.3 + .12 * j) for j, nm in enumerate(L)]; P(c, buk(.62 + .28 * big, r), t, .72); big == 1 and P(c, keunbuk(.62, r), t, .60)
    P(c, fx(jing(.42, r, 5.), ('lp', 2600, .6)), END - .02, .42, .1); [P(c, glass(nm, v, r, 3.2), END + d, .62, pn) for nm, v, d, pn in (('G5', .40, 0, -.2), ('D6', .30, .05, .3), ('B6', .18, .10, 0))]                    # 닫힌다
    # 빛의 붓: 위의 고리는 왼쪽으로 한 바퀴, 가로획은 왼쪽에서 오른쪽, 물속의 고리는 어둡고 젖었다
    g = lambda d, f: gust(d, r, f, f * 3.1, f * 1.3, 1., .62, 1.5, -1.2); P(w, spin(g(.62, 520), -1., 0., .8), y1 - .04, .34); q = g(.50, 640).mean(0); a = (np.linspace(-.8, .8, q.size) + 1) * math.pi / 4; P(w, np.stack([q * np.cos(a), q * np.sin(a)]) * 1.41, y2 - .04, .34); P(w, fx(spin(g(.66, 380), -1., 0., .7), ('lp', 2600, .6)), y3 - .04, .42)
    for i in range(9): u = r.random(); P(w, glass(('D6', 'G6', 'A6', 'B6')[r.integers(4)], r.uniform(.08, .20) * (1 - .5 * u), r, 1.4), END + .10 + 1.5 * u, .60, r.uniform(-.7, .7))                                                  # 물 위에 번지는 빛
    y = c + verb(c, 'hall', False)[:, :N] * .46 + w + verb(w, 'space', False)[:, :N] * .16; t = np.arange(N) / SR; return y * np.interp(t, [0, END + .5, END + 1.3, END + 2.4, END + 4.4, END + 5.4], [1, 1, .50, .26, .08, 0])          # 양이 태어나기 전에 물러난다
# ---------------------------------------------------------------- 불이 꺼진 뒤: 거의 침묵
@stem
def hush(r):
    """돌아오지 못한 사람들: 자정에 친 종의 여운이 들릴 듯 말 듯 두 번 숨 쉬고 스러진다. 찬 공기 한 겹. 그뿐이다"""
    o = new(N); a = DARK - .5; n = S(DAWN - .7 - a); b = bell(17., r); i = S(9.); b = b[:, i:i + n]; t = np.arange(b.shape[1]) / SR; b = b / (np.sqrt((_k(b)[:, S(1.):S(3.)] ** 2).mean() * 2) + 1e-12) * db(-45.) * smooth(.3, 1.6, t) * (1 - smooth(n / SR - 2.6, n / SR - .1, t)); P(o, b, a)
    w = wind(n, r, 230, (.05, .2), .5, wrap=False); t = np.arange(n) / SR; w = w / (np.sqrt((_k(w) ** 2).mean() * 2) + 1e-12) * db(-56.) * smooth(.3, 1.5, t) * (1 - smooth(n / SR - 1., n / SR, t)); P(o, w, a); return o
# ---------------------------------------------------------------- 마지막 물가: 응이 다 그어진 때부터 끝까지 고른 파도, 그리고 어린 양
@stem
def tail(r):
    o = new(N); a = DAWN + 8.8; n = N - S(a); t = a + np.arange(n) / SR; w = waves(n, r, [(q, v) for q, v in ((.6, .70), (2.7, .74), (4.8, .66), (6.8, .74), (8.7, .68), (10.5, .7))], 1., False); P(o, w, a, .30); P(o, wind(n, r, 210, (.05, .25), .5, wrap=False), a, .018); return o
def sand(r, v=1., deep=1.):
    """젖은 모래에 콩: 둥글고 짧은 울림 + 물먹은 모래알이 눌렸다 놓인다"""
    import foley as F
    return F.lay_(.45, (0, F.hit(r, 126 * deep, .034, 1.5, .012, .12, 900), 1.), (0, F.hit(r, 305 * deep, .016, 1.3, .007, .1, 1500), .55), (.002, F.rub(.07, r, 1500, .9, (60, 260), .7, -.5) * np.exp(-F.T_(.07) / .022), .75), (.05, F.svf(noise(S(.10), r, 0, 400, 7000), np.linspace(900, 2300, S(.10)), 2.4) * F.hump(.10, .35), .22)) * v
@stem
def lamb(r):
    """불티 톡톡 -> 태어난다 -> 콩 콩 콩 -> 몸 털기 -> (폴짝, 콩) -> 탁, 탁 -> 음매 한 번. 뒤에 되풀이되는 토막에는 소리가 없다"""
    import foley as F
    o = new(N); q = lambda **k: F.NS(**{**dict(i=0, n=3, gap=.4, left=1., till=lambda z: None, has=lambda z, b: False, scene='lamb', scene_i='c13', lap=0, db=0., t=0.), **k}); to = lambda y, L: y * db(L - F.lev(y)); C = AT['bleat']; at_ = lambda w: [t for t, x in C if x == w]
    P(o, to(mono_(crackle(S(.75), r, 26, .5, False, env=np.interp(np.arange(S(.75)) / SR, [0, .2, .5, .75], [.2, .7, 1.2, 0]))), -33), LAMB - .02, 1., -.24)
    for j, t in enumerate(at_('tik')): P(o, to(F.W['tik'](r, q(i=j)), -28.5 + j), LAMB + t, 1., -.24)
    for t in at_('pop'): P(o, to(F.lay_(.7, (0, F.bub(300, 900, .06, 1.3), .5), (0, F.slap(r, .010, 500, 5200, .0025), .7), (.0, mono_(crackle(S(.5), r, 60, .6, False, env=np.exp(-np.arange(S(.5)) / SR / .10))), 1.3), (.01, mono_(gust(.34, r, 300, 1300, 500, .9, .3, 1.5, -2.)), .5)), -25), LAMB + t, 1., -.24)
    H = [t for t, x in C if x == 'hop']; [(P(o, to(F.air(.17, r, 480, 1500, 900, 1.3, .7, 1.4), -36 - j), LAMB + t - .15, 1., -.27 - .03 * j), P(o, to(sand(r, 1., (1., 1.06, 1.12)[j % 3]), (-22.5, -23.5, -25)[j % 3]), LAMB + t, 1., -.27 - .03 * j)) for j, t in enumerate(H)]
    for t in at_('shake'): P(o, to(F.W['free'](r, q(scene='wolf')), -29.5), LAMB + t, 1., -.34)
    for t in at_('jump'): P(o, to(F.lay_(.4, (0, F.rub(.08, r, 1300, .9, (50, 200)) * F.hump(.08, .3), .5), (.02, F.air(.24, r, 420, 1700, 1100, 1.3, .7, 1.4), .6)), -33), LAMB + t, 1., -.34)
    for t in at_('land'): P(o, to(sand(r, 1., 1.03), -24), LAMB + t, 1., -.34)
    for j, t in enumerate(at_('stomp')): P(o, to(F.lay_(.4, (0, F.toe(r, .80), 1.1), (0, F.hit(r, 104, .034, 1.7, .012, .3, 2600), .9), (.004, F.rub(.10, r, 1900, .8, (60, 240), .7) * np.exp(-F.T_(.10) / .025), .45)), (-19.5, -18.3)[j % 2]), LAMB + t, 1., -.34)
    for t in at_('baa')[:1]: P(o, to(bleat(r), -18.5), LAMB + t, 1., -.32)
    return o + verb(o, 'field', False)[:, :N] * .20
def bleat(r):
    """음매: 새끼 양 한 마리. 다문 입의 콧소리(음)에서 입이 열리며(매) 목이 잘게 떤다"""
    d = .80; n = S(d); t = np.arange(n) / SR; ph = TAU * np.cumsum(9.0 + 1.6 * smooth(.1, .5, t) + .5 * lfo(n, r, 1, 4, .3, -1, 1)) / SR; wob = np.sin(ph); on = smooth(.10, .20, t); f = np.interp(t, [0, .07, .16, .34, .60, d], [452, 505, 560, 548, 498, 432]) * (1 + .048 * wob * on) * (1 + .012 * lfo(n, r, 25, 90, .3, -1, 1)); m = smooth(.085, .165, t) * (1 - .45 * smooth(.58, d, t))
    y = mono_(saws(f, r, 1, 0, (5, 2), 6, .1)); y = fx(y, ('hs', 1500, .7, 9.)); y = y / (np.sqrt((y * y).mean()) + 1e-9); rough = 1 + .42 * fx(np.sin(ph * 3 + 2.5 * lfo(n, r, 20, 70, .2, -1, 1)), ('lp', 400, .7)) * on + .34 * lfo(n, r, 50, 190, .2, -1, 1); air = noise(n, r, -.7, 600, 9000); y = y * rough + air * (.10 + .16 * m) * (1 - .5 * wob * on); nose = svf(y, 330., 2.2) * 1.1 + svf(y, 1050., 5.) * .10
    mouth = svf(y, 720 + 260 * m, 2.6) * 1.0 + svf(y, 1500 + 480 * m, 3.4) * .95 + svf(y, 2850 + 250 * m, 3.8) * .80 + svf(y, 4300., 3.6) * .42; y = nose * (1 - m) * .9 + nose * .18 * m + mouth * m; am = 1 - on * (.66 * (.5 - .5 * wob) ** 1.3)
    return y * am * smooth(0, .035, t) * (1 - smooth(.50, d, t)) ** 1.15
def mono_(x): return np.asarray(x).mean(0) if np.ndim(x) > 1 else np.asarray(x)
def loop13(r):
    """b13: s13-all 이 끝난 뒤를 받치는 12초 파도. 같은 물결, 같은 크기"""
    o = waves(LOOP, r, [(.4, .70), (2.5, .66), (4.4, .74), (6.6, .68), (8.6, .72), (10.4, .66)], 1., True) * .30 + wind(LOOP, r, 210, (.05, .25), .5, wrap=True) * .018; return o
# ---------------------------------------------------------------- 섞기.  (갈래, 크기를 맞출 구간, LUFS, 재는 법)
MIX = [('air', (.8, 2.6), -19.5, 'M'), ('mid', (BEATS[2] - .1, BEATS[2] + .5), -17.5, 'M'), ('bell_', (BELL - .1, BELL + 2.1), -14.0, 'M'), ('gaya_', (FIRST, SIGN), -24.2, 'I'), ('str_', (SIGN - 5, SIGN + .2), -21.6, 'I'), ('far', (FIRST - .6, SIGN), None, 'I'), ('sea', (DAWN + .4, DAWN + 4.7), -22.5, 'I'), ('sun', (DAWN + 5.8, DAWN + 8.2), -11.8, 'M'), ('yes', (YES[2], YES[2] + 1.3), -15.6, 'M')]
def stem_(k): x = np.load(TMP / f'z-{k}.npy').astype(float)[:, :N]; return np.pad(x, ((0, 0), (0, N - x.shape[1])))
def lev(x, a, b, how): I, M = lufs(x[:, S(a):S(b)]); return I if how == 'I' else M
def mix13():
    y = new(N); t = np.arange(N) / SR
    for k, (a, b), L, how in MIX:
        x = stem_(k); q = lev(x, a, b, how); g = 1. if L is None else db(L - q); say(f'{k:6s} {q:7.1f} -> {L}')
        if k == 'sea': w = stem_('tail'); a_ = DAWN + 9.2; w *= db(lev(x * g, a_, a_ + 2., 'I') - .5 - lev(w, a_ + 2.6, a_ + 10.1, 'I')); u = np.clip((t - a_ - 1.5) / 1.3, 0, 1); w = w * np.interp(t, [0, YES[0] - .25, YES[0] + .02, YES[1], YES[2], YES[2] + 1.6, YES[2] + 2.6], [1, 1, .62, .56, .52, .75, 1.]); y += w * np.sqrt(u); say(f'   마지막 파도 {lev(w, a_ + 2.6, a_ + 10.1, "I"):.1f} LUFS'); np.save(TMP / 'tail-level.npy', lev(w, a_ + 2.6, a_ + 10.1, 'I')); x = x * np.sqrt(1 - u)
        if k in ('sun', 'sea'): x = x * np.interp(t, [0, YES[0] - .25, YES[0] + .02, YES[1], YES[2], YES[2] + 1.6, YES[2] + 2.6], [1, 1, .50, .32, .22, .2, .2] if k == 'sun' else [1, 1, .62, .56, .52, .75, 1.])      # 획마다 자리를 내준다
        y += x * g
    y += stem_('lamb')
    puff = new(N); r = dice('puff'); P(puff, gust(.46, r, 700, 340, 150, .7, .22, 1.3, -2.4), OUT - .04, .060); P(puff, fx(crackle(S(1.0), r, 34, .5, False, env=np.exp(-np.arange(S(1.)) / SR / .3)), ('hp', 900, .7)), OUT + .08, .10); y += puff
    g = np.interp(t, [0, OUT + .15, DARK - .05, DARK, DAWN - .85, DAWN - .8, LEN - 1.6, LEN - .02], [1, 1, .05, 0, 0, 1, 1, 0]); y = fx(y, ('hp', 24, .7)) * g + stem_('hush'); y = limit(y, -1.6); return y
def needs():
    """갈래마다 때가 묻은 것: 이것이 바뀌면 그 갈래를 다시 깐다"""
    v = lambda *k: [AT[x] for x in k]; return dict(air=v('guest', 'turn', 'out'), mid=[BEATS, *v('bell', 'fill', 'again', 'fold', 'turn')], bell_=v('bell', 'out'), gaya_=[FIRST, B], str_=[FIRST, B, AGAIN, FOLD], far=[FIRST, B], hush=v('bell', 'dark', 'dawn'), sea=v('dawn', 'len'), sun=v('dawn', 'len'), yes=v('yes', 'len'), tail=v('dawn', 'len'), lamb=v('lamb', 'bleat', 'len'))
if __name__ == '__main__':
    LAID = TMP / 'laid.json'; laid = json.loads(LAID.read_text()) if LAID.exists() else {}
    if sys.argv[1] == 'when': print({k: v for k, v in AT.items() if k != 'bleat'}); print('다시 깔 갈래:', ' '.join(k for k, v in needs().items() if laid.get(k) != v) or '없다'); sys.exit()
    if sys.argv[1] == 'loop':                                    # 엔진은 bNN 을 .8 로 튼다: 그만큼 크게 굽는다
        o = loop13(dice('loop13')); L = float(np.load(TMP / 'tail-level.npy')) - 20 * math.log10(.8); o = o * db(L - lufs(np.concatenate([o, o], 1))[0]); save('b13', o); p = S(PRE); save('tmp-b13', np.concatenate([o[:, -p:], o, o[:, :p]], 1)); (HERE / 'out').mkdir(exist_ok=True); b = mp3(WAV / 'tmp-b13.wav', HERE / 'out/b13.mp3', 64); I, M = lufs(np.concatenate([o, o], 1)); say(f'b13 I {I:.1f} M {M:.1f} tp {tp(o):.1f} {b} bytes')
    elif sys.argv[1] == 'lay':
        for k in sys.argv[2:]: a = time.time(); x = Z[k](dice('z-' + k)); np.save(TMP / f'z-{k}.npy', x.astype(np.float32)); laid[k] = needs()[k]; LAID.write_text(json.dumps(laid)); I, M = lufs(x); say(f'{k} {time.time() - a:.1f}s {x.shape} I {I:.1f} M {M:.1f} peak {20 * math.log10(np.abs(x).max() + 1e-9):.1f} nan {np.isnan(x).any()}')
    else:
        y = mix13(); save('s13-all', y); b = mp3(WAV / 's13-all.wav', MEDIA / 's13-all.mp3', 96); I, M = lufs(y); say(f's13-all {y.shape[1] / SR:.1f}s I {I:.1f} M {M:.1f} tp {tp(y):.1f} {b} bytes')
        d, q, l = DAWN, YES, LAMB
        for a, b, w in ((0, 1.1, '별'), (1.1, 2.8, '손님'), (BEATS[0] - .1, BEATS[0] + .5, '심장 1'), (BEATS[2] - .1, BEATS[2] + .4, '심장 3'), (BELL - .25, BELL - .02, '숨'), (BELL, BELL + 2.1, '종'), (FILL, AGAIN, '여섯 0'), (AGAIN, FOLD, '열두 달'), (FOLD, TURN, '모인다'), (TURN, TURN + 3, '불꽃'), (FIRST, FIRST + 5 * B, '편지 1~5'), (FIRST + 5 * B, FIRST + 10 * B, '6~10'), (FIRST + 10 * B, SIGN, '11~12'), (SIGN, SIGN + 2.8, '드림'), (DARK + .5, d - .9, '고요'), (d + .4, d + 4.7, '바다'), (d + 4.8, d + 6., '들숨'), (d + 6., d + 8.4, '해'), (q[0], q[1], '응 1'), (q[1], q[2], '응 2'), (q[2], q[2] + 1.2, '응 3'), (l + .4, l + .8, '태어남'), (l + .85, l + 1.6, '콩콩콩'), (l + 1.9, l + 3.6, '물결'), (l + 4.7, l + 5.2, '탁 탁'), (l + 5.2, l + 6.1, '음매'), (l + 6.2, LEN - 1.6, '물결')): i, m = lufs(y[:, S(a):S(b)]); print(f'   {w:8s} {a:5.1f}~{b:5.1f}  I {i:6.1f}  M {m:6.1f}')
