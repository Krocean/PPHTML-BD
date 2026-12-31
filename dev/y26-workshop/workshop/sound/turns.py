"""turns.py : 여는 소리 w01 과 넘김 w02~w13.     turns.py 2 3 ...  -> wav/w02.wav 와 deck/media/w02.mp3      turns.py  -> 영화의 때가 바뀐 것만 다시 굽는다      turns.py stale  -> 무엇이 바뀌었는지만 본다
CUES 에 'cut' 이 있으면: 그 순간 모든 소리가 8 ms 만에 끊기고, 그 뒤 첫 shimmer(별)까지 아무 소리도 없다. 바탕음도 같이 끊기도록 deck/src/sound.js 의 HOLE 줄을 여기서 써 넣는다.
시각은 넘김 영화(scenes/tNN/tNN.py)의 DUR, CUES 를 읽어 맞춘다. 아직 없으면 아래 T 의 값(briefs/turn.md 에서 짐작)을 쓴다.
꼴은 언제나 같다: 짧은 들숨 -> 큰 순간(물질이 바뀐다) -> 낮은 잔향. 박자는 넣지 않는다: 배경의 장단이 밑에서 그대로 달리고 있다."""
from beds import *
import re, ast, types
from scipy.interpolate import PchipInterpolator as pchip
# 이름 붙인 순간들(초). 영화 파일이 있으면 그 안의 숫자(HIT, KICK, TF ...)와 CUES 로 바꾼다
T = {2: dict(dur=2.56, glow=.14, hole=.50, pounce=.92, cover=1.14), 3: dict(dur=2.5, roll=.05, cover=.88, burst=1.24, arc=1.70, shine=2.28), 4: dict(dur=2.6, spin=.12, dive=.50, lit=.72, moon=1.10, gate=1.55, crowd=1.72, sticks=1.95, ecl=1.40, full=2.52), 5: dict(dur=2.4, peel=.10, fly=1.0, wolf=2.0),
     6: dict(dur=2.6, leap=.05, thru=.182, swap=.316, horn=.46, dive=1.0, run=1.16, shut=1.365, open=1.58, gleam=2.2), 7: dict(dur=2.4, spin=.05, ball=1.08, land=1.62, bounce=1.99), 8: dict(dur=2.4, kick=.15, sun=1.40), 9: dict(dur=2.4, off=.04, last=.88, ring=1.02, field=1.30), 10: dict(dur=2.5, drop=.40, lamp=.95, fly=1.12, circle=1.65),
     11: dict(dur=2.4, day=1.0, stone=1.24, still=2.20, shine=1.95), 12: dict(dur=2.4, touch=.083, full=.55, cut=.60, star=1.85), 13: dict(dur=2.4, jump=.04, pass_=.48, wall=.92, void=1.62)}
KIND = {4: dict(rush='spin', dive='dive', ignite='lit', bell='moon', hit='moon', crowd='crowd', shimmer='sticks'), 5: dict(shimmer='peel', hit='fly'), 6: dict(hit='shut', bell='shut', ignite='lit')}
last_ = lambda v, kind: max(c[0] for c in v['CUES'] if c[1] == kind)
def first(v, kind):
    try: return min(c[0] for c in v['CUES'] if c[1] == kind)
    except ValueError: raise KeyError(kind)
REAL = {2: lambda v: dict(cover=v['HIT'], hole=last_(v, 'ignite')), 3: lambda v: dict(cover=v['HIT'], burst=v['BURST'], shine=last_(v, 'shimmer'), arc=last_(v, 'rush'), fly=last_(v, 'launch')), 4: lambda v: dict(spin=first(v, 'rush'), dive=first(v, 'dive'), lit=first(v, 'ignite'), moon=first(v, 'hit'), gate=last_(v, 'rush'), crowd=first(v, 'crowd'), sticks=last_(v, 'shimmer'), ecl=v.get('EC0', 1.4), full=v.get('EC1', 2.52)), 6: lambda v: dict(leap=first(v, 'launch'), thru=v.get('THRU', .182), swap=v.get('TS', .316), horn=first(v, 'bell'), dive=first(v, 'dive'), run=last_(v, 'rush'), shut=first(v, 'hit'), open=first(v, 'shimmer'), gleam=last_(v, 'shimmer')), 5: lambda v: dict(fly=last_(v, 'hit')), 7: lambda v: dict(ball=v['TP'], land=v['TL'], bounce=last_(v, 'splash')), 8: lambda v: dict(kick=v['KICK'], sun=v['HIT']), 9: lambda v: dict(ring=v['HIT'], last=v['HIT'] - .14), 10: lambda v: dict(drop=v['TF'], lamp=v['TH']), 11: lambda v: dict(day=v['T0']), 12: lambda v: dict(touch=v['T0'], full=v['TF'], **dict(zip(('cut', 'star'), hole(12, v))))}
def hole(n, v):
    """(끊기는 때, 다시 소리가 나는 때). 낱말이 아직 없어도 12장은 온 화면이 까만 때(TC)가 그 자리다"""
    c = sorted((float(q[0]), q[1]) for q in v.get('CUES', [])); a = [t for t, w in c if w == 'cut'] or ([float(v['TC'])] if n == 12 and 'TC' in v else [])
    if not a: return None
    b = [t for t, w in c if w == 'shimmer' and t > a[0]]; return a[0], (b[0] if b else float(v.get('DUR', 2.4)))
def scene(n):
    """영화 파일의 맨 위 숫자들만 읽는다(실행하지 않는다)"""
    f = Y / (f'scenes/t{n:02d}/t{n:02d}.py' if n > 1 else 'scenes/i01/i01.py'); v = read(f, P=types.SimpleNamespace(**{'U0': .30, 'PERIOD': 6., 'STRIDES': 9, **read(Y / 'scenes/p01/p01.py')}) if n == 1 else None, **({'way': types.SimpleNamespace(**read(f.parent / 'way.py'))} if (f.parent / 'way.py').exists() else {})); v.pop('way', None)
    if n == 1: v.pop('P', None); v.setdefault('DUR', 6.66)
    return v
def read(f, **v):
    v = {a: b for a, b in v.items() if b is not None}
    if not f.exists(): return v
    try: body = ast.parse(f.read_text()).body
    except SyntaxError: return v
    for q in body:
        if not isinstance(q, ast.Assign): continue
        try: x = eval(compile(ast.Expression(q.value), '', 'eval'), {'__builtins__': {}, 'range': range, 'round': round, 'len': len, 'min': min, 'max': max, 'abs': abs, **v})
        except Exception: continue
        for t in q.targets:
            if isinstance(t, ast.Name): v[t.id] = x
            elif isinstance(t, ast.Tuple) and isinstance(x, (tuple, list)): v.update({a.id: b for a, b in zip(t.elts, x) if isinstance(a, ast.Name)})
    return v
def times(n):
    k = dict(T[n]); v = scene(n)
    if 'DUR' in v and n in (4, 6): q = v['DUR'] / k['dur']; k = {a: b * q for a, b in k.items()}
    k['dur'] = v.get('DUR', k['dur'])
    if n in REAL and v:
        try: k.update(REAL[n](v))
        except KeyError as e: print('이름이 없다', n, e)
    elif v.get('CUES'):
        got = set()
        for t, kind, *g in v['CUES']:
            w = KIND.get(n, {}).get(kind)
            if w and w not in got and not (w == 'fly' and t < .5): k[w] = float(t); got.add(w)
    print(f't{n:02d}', 'film' if v else 'guess', {a: round(b, 2) for a, b in k.items()}, [c[:2] for c in v.get('CUES', [])]); return k
# ---------------------------------------------------------------- 큰 순간의 연장
def boom(r, f=41., v=1., dur=2.0, top=2.8, td=.055, click=.3):
    """가슴에 닿는 쿵: 높은 데서 떨어지는 낮은 음 + 웃배음 + 넓은 잡음"""
    n = S(dur); t = np.arange(n) / SR; ph = TAU * f * (t + (top - 1) * td * (1 - np.exp(-t / td))); y = np.sin(ph) * (.75 * np.exp(-t / (dur * .10)) + .25 * np.exp(-t / (dur * .24))); y = warm(y, 3.2) * 1.5 + .26 * np.sin(2 * ph) * np.exp(-t / .14) + .17 * np.sin(3 * ph + .4) * np.exp(-t / .10) + .10 * np.sin(4.5 * ph + 1.) * np.exp(-t / .07); o = np.stack([y, y]); m = S(.35); w = noise2(m, r, -3, 90, 2600, same=.2) * np.exp(-np.arange(m) / (SR * .05)) * click; o[:, :m] += w; return edge(o * v * .7, .0008, .25)
def suck(dur, r, f0=250., f1=2600., v=1., k=3.2, tilt=-1.):
    """들숨: 점점 빨라지며 빨려 들고 뚝 멎는다"""
    n = S(dur); u = np.arange(n) / n; e = (np.exp(k * u) - 1) / (math.exp(k) - 1); f = f0 * (f1 / f0) ** (u ** 1.3); o = np.stack([svf(noise(n, r, tilt, 60, 12000), f * q, 1.3) for q in (.96, 1.05)]) * e; return edge(o * v * 1.6, .01, .006)
def spin(x, turns, p0=0., wide=1., back=.45):
    """머리 둘레를 시계 방향으로 돈다. 뒤에 있을 때는 어둡고 작다"""
    n = x.shape[-1]; m = x if x.ndim == 1 else x.mean(0); q = TAU * (p0 + turns * np.arange(n) / n) if np.isscalar(turns) else TAU * (p0 + turns); s, c = np.sin(q) * wide, np.cos(q); d = fx(m, ('lp', 1500, .6)); k = .5 + .5 * c; y = m * (back + (1 - back) * k) + d * (1 - k) * .6; a = (np.clip(s, -1, 1) + 1) * math.pi / 4; return np.stack([y * np.cos(a), y * np.sin(a)]) * 1.41
def ride(y, *pts):
    """손으로 페이더를 움직이듯: (초, dB) 를 이은 길"""
    t = np.arange(y.shape[1]) / SR; x, g = zip(*pts); return y * db(0) * 10 ** (np.interp(t, x, g) / 20)
def wet(o, room, g, dry=1.): return o * dry + verb(o, room, False)[:, :o.shape[1]] * g
def add(o, x, t, g=1., p=None): return put(o, x, S(t), g, p, False)
def chord(L, dur, r, v=.5, att=.05, rel=1.2, sec=None):
    o = np.zeros((2, S(dur))); 
    for n in L: h = hz(n); s = sec or ('bass' if h < 100 else 'cello' if h < 230 else 'viola' if h < 380 else 'violin'); o += bowed(n, dur, s, v, r, 7, att, rel)[:, :S(dur)]
    return o
def fin(o, M=-14., end=.35, top=-1.6):
    o = fx(o, ('hp', 26, .7)); a, b = lufs(o); o = limit(o * db(M - b), top); a, b = lufs(o); o = limit(o * db(min(M - b, 1.5)), top); return edge(o, .001, end)
# ---------------------------------------------------------------- 여는 소리 (영화 5.4초. 시각은 감독이 정했다)
def breath(r, dur=.50):
    """코앞에서 듣는 큰 짐승의 들숨: 가슴(170), 목(600), 콧구멍의 바람(2300), 떨리는 콧살, 목 깊은 데의 그르렁"""
    n = S(dur); t = np.arange(n) / SR; u = t / dur; e = np.sin(np.pi * u ** .82) ** 1.5; fl = np.cumsum(23 + 9 * u + 3 * lfo(n, r, 4, 12, 1, -1, 1)) / SR; am = 1 - .55 * (.5 + .5 * np.sin(TAU * fl)) ** 1.5; o = []
    for c in range(2): q = noise(n, r, -1.5, 60, 9000); o.append(svf(q, 165 + 90 * u, 1.5) * 1.35 + svf(q, 520 + 260 * u, 2.2) * .85 + svf(q, 1900 + 900 * u, 1.1) * .55 + svf(q, 4600 + 900 * u, 1.) * .16)
    g = (.5 + .5 * np.sin(TAU * fl + 1.2)) ** 7 * (1 + .25 * noise(n, r, -2, 20, 400)); g = svf(g - g.mean(), 78., 2.) * 1.2 + svf(g - g.mean(), 196., 4.) * 1.6 + svf(g - g.mean(), 410., 5.) * 1.1 + svf(g - g.mean(), 760., 5.) * .5; g = warm(g * 1.6, 2.5); return (np.stack(o) * am * .9 + g * np.array([[1.], [.92]]) * .42) * e
def w01(r):
    """칠흑 -> 눈을 뜬다 -> 2026 -> 진공 -> 불이 터진다 -> 달린다 -> 구멍을 빠져나온다 -> 종 넷 -> 0 이 시계가 된다: 눈금 예순 개, 한 해를 달리는 바늘 -> 철컥 -> 고요 -> 틱"""
    v = scene(1); H, DUR = v['H'], v['DUR']; F = H + v['FIRE']; BELLS = [H + q for q in v['STRIKE']]; HOLE = H + 2.86; STOP = DUR - .72; TICKS = [H + 3.36 + .55 * (i / 60) ** .85 + .06 for i in range(60)]; RUN = H + v.get('SPIN', (3.45,))[0]; N = S(DUR + .30); eye, o, room, big = new(N), new(N), new(N), new(N); B = 12. - DUR; print('i01', {a: np.round(b, 2).tolist() for a, b in dict(dur=DUR, fire=F, hole=HOLE, bells=BELLS, marks=TICKS[::59], run=RUN, stop=STOP).items()})
    # ---- 첫 1초: 눈
    add(eye, breath(r), .085, 1.15)
    for t, f, d, g in ((.100, 720, .010, .5), (.104, 1850, .006, .5), (.131, 1300, .005, .30), (.150, 2300, .004, .22), (.171, 1050, .006, .26), (.214, 1700, .004, .22), (.243, 2600, .003, .16), (.262, 1200, .005, .20), (.322, 2100, .004, .13), (.371, 1500, .004, .12), (.455, 1900, .003, .08)):                       # 젖은 눈꺼풀이 떨어진다
        m = S(.05); tt = np.arange(m) / SR; y = np.sin(TAU * f * (tt + 7 * tt * tt)) * np.exp(-tt / d) * smooth(0, .0006, tt); y[:S(.004)] += noise(S(.004), r, 1, 2500, 12000) * ex(S(.004), .0007) * .35; add(eye, y, t, g * .62, r.uniform(-.32, .32))
    for a, d, g in ((.150, .045, .16), (.262, .05, .26), (.345, .09, .42), (.470, .10, .75)):                              # 홍채에 불씨가 붙는다: 지직, 지지직
        m = S(d); tt = np.arange(m) / SR; gate = (lfo(m, r, 70, 240, 0, 0, 1) > .52) * np.exp(-tt / (d * .7)); y = np.stack([svf(noise(m, r, 1, 1500, 14000), 5200 + 900 * c, .9) for c in (0, 1)]) * fx(gate, ('lp', 2600, .6)); add(eye, y, a, g * .75); add(eye, crackle(m, r, 90, .5, False), a, g * 1.0)
    n = S(.66); t = np.arange(n) / SR; bend = 2 ** (-(3.2 / 12) * smooth(.16, .60, t) ** 1.5); f = hz('D6'); y = sum(a * np.sin(TAU * np.cumsum(f * q * bend) / SR + p) * np.exp(-t / d) for q, a, d, p in ((1, 1, .50, 0), (1.0025, .6, .46, 1.), (2.756, .30, .20, .4), (3.0, .16, .26, 2.), (5.404, .10, .09, 1.), (8.93, .04, .04, .2))) * smooth(0, .0015, t); add(eye, np.stack([y, np.roll(y, 11)]), .62, .27)                          # 눈동자에 비친 2026
    n = S(.46); t = np.arange(n) / SR; u = t / .46; fc = 620 * (7200 / 620) ** (u ** .85); z = np.stack([svf(noise(n, r, -.5, 200, 15000), fc * q, 1.2 + 6 * u) for q in (1., 1.03)]); w = z.mean(0); wide = 1 - smooth(.2, .9, u); z = (z - w) * wide + w; add(eye, z * smooth(0, .16, u) * (1 - u) ** 1.1, .72, 1.05)                                                                 # 바늘구멍으로 빨려 든다
    add(eye, fx(skin(47, .4, .8, r, .35, .03, .20, 260, .02), ('lp', 230, .7)), .885, .46); n = S(1.2); t = np.arange(n) / SR; add(eye, np.sin(TAU * 34 * t) * soft(n, [(0, 0), (.45, .3), (.80, 1), (1.02, 0), (1.2, 0)]) * .10, 0, 1.)                                                                                        # 심장 한 번, 귀를 누르는 낮은 압력
    c = np.interp(np.arange(N) / SR, [0, .79, 1.04, F - .125, F - .12], [1, 1, .40, .02, 0]); eye *= c
    # ---- 폭발
    m = S(.05); add(o, noise2(m, r, .5, 900, 15000, same=.6) * ex(m, .0040), F, 2.6); add(o, modes(.12, np.array([870, 1530, 2650, 4100, 6300]), [.035, .026, .018, .012, .008], [1, 1, .9, .7, .5], r), F, 1.2, .0)                                                                            # 딱! 부싯돌
    n = S(2.2); t = np.arange(n) / SR; ph = TAU * (45 * t + (185 - 45) * .038 * (1 - np.exp(-t / .038))); y = np.sin(ph) * (.80 * np.exp(-t / .24) + .30 * np.exp(-t / .85)); y = warm(y * 1.25, 4.); y = y + .46 * np.sin(2 * ph + .3) * np.exp(-t / .22) + .40 * np.sin(3 * ph) * np.exp(-t / .19) + .30 * np.sin(5 * ph) * np.exp(-t / .15) + .20 * np.sin(8 * ph + 1.) * np.exp(-t / .11); add(o, edge(y, .0005, .3), F, 2.1)     # 배를 친다
    add(o, skin(88, .5, 1.4, r, .9, .018, .17, 1700, .8), F, 2.0); add(o, skin(190, .2, 1.2, r, .5, .010, .08, 3000, .8), F + .001, 1.7)
    n = S(1.6); t = np.arange(n) / SR; e = soft(n, [(0, 0), (.010, 1.), (.10, .66), (.30, .70), (.58, .44), (1.0, .17), (1.6, 0)]); fc = np.interp(t, [0, .03, .26, .6, 1.6], [1100, 620, 1900, 950, 500]); w = noise2(n, r, -2.2, 45, 12000, same=.5); fw = 1 + .30 * lfo(n, r, 9, 26, .2, -1, 1); add(o, np.stack([svf(x, fc * q, .75) for x, q in zip(w, (1., 1.07))]) * e * fw, F, 1.9); add(o, noise2(n, r, -4.4, 32, 260, same=.8) * e, F, .75)                # 확, 화르르륵: 불이 온몸으로
    n = S(.75); t = np.arange(n) / SR; f = 50 + 46 * smooth(0, .20, t) - 30 * smooth(.3, .75, t); g = saws(f, r, 5, 30, (7, 40), 22, .9); g = fx(voice(g, 'o', .78), ('hp', 120, .7)) * soft(n, [(0, 0), (.03, .8), (.22, 1.), (.5, .45), (.75, 0)]); add(o, warm(g, 2.), F + .01, .20)                                                                                                    # 불 속의 짐승
    n = S(4.6); t = np.arange(n) / SR; e = soft(n, [(0, 0), (.05, .8), (.55, 1.), (1.35, .70), (1.85, .22), (3.4, 0), (4.6, 0)]); x = np.interp(t + F - H, [.5, 1.1, 2.62, 3.8, 4.9], [.0, .40, -.22, -.7, -.5]); a = (x + 1) * math.pi / 4; f = roar(n, r, 50, 1100, (2, 19)); add(o, np.stack([f[0] * np.cos(a), f[1] * np.sin(a)]) * e, F, .22); add(o, crackle(S(3.4), r, 60, .9, False, env=soft(S(3.4), [(0, 1.), (.5, .9), (1.4, .5), (2.4, .2), (3.4, .05)])), F, 1.0)
    # ---- 내달린다
    P = [(H + q, x) for q, x in ((1.0, .42), (1.7, .20), (2.2, 0.), (2.62, -.20), (3.2, -.5), (3.8, -.80), (4.3, -.9), (4.75, -.65), (5.2, -.25))]; G = [(H + q, x) for q, x in ((.65, .28), (.95, .60), (1.15, 1.25), (1.45, 1.05), (2.0, .92), (2.62, .85), (2.9, .40), (3.6, .28), (4.1, .26), (4.6, .42), (5.2, .62))]
    for a, k, v_ in gallop(18, dice('lay hoofs')):                                                                       # b01 과 같은 자리의 발굽
        s = a / SR - B
        if not H + .65 < s < STOP - .02: continue
        g, q = (float(np.interp(s, *np.array(z).T)) for z in (G, P)); h = hoof(k, v_, r, 1.2)
        if H + 1.7 < s < H + 2.6: h = fx(h, ('lp', 6500, .6))
        add(room if s < HOLE else big, h, s, g * 3.2, q)
    y = gust(.80, r, 230, 1900, 280, .75, .46, 2., -1.6).mean(0); x = np.linspace(.75, -.65, y.size); a = (x + 1) * math.pi / 4; add(o, np.stack([y * np.cos(a), y * np.sin(a)]), H + 1.15 - .36, 1.25); add(room, fx(snort(r, .8, .30), ('lp', 3200, .6)), H + 1.42, .40, .25)                                            # 옆을 스친다, 콧김
    # ---- 구멍을 빠져나온다: 방이 전각이 된다
    add(o, gust(.75, r, 260, 2100, 130, .7, .42, 2.2, -1.5), HOLE - .33, 1.05); add(big, boom(r, 42, .62, 1.6, 2.4, .09, .25), HOLE + .01, .75)
    for i, (t, C, g) in enumerate(zip(BELLS, (['D3', 'A3', 'D4'], ['A2', 'A3', 'E4'], ['C3', 'C4', 'G4'], ['D2', 'D3', 'D4', 'A4']), (.60, .68, .80, 1.15))):                                                              # 숫자 넷
        for j, c in enumerate(C): add(big, stone(c, g * (.95, 1., .55, .42)[j], r, 3.2), t + r.uniform(0, .006), .92, (-.45, -.15, .15, .45)[i])
        y = modes(2.6, hz(C[-1] if i < 3 else 'D4') * np.array([1, 2.0, 3.01, 4.17, 5.43, 6.8]), [2.2, 1.6, 1.0, .6, .4, .25], [.8, 1., .55, .4, .28, .18], r, .001); add(big, y, t, .16 * g, (-.45, -.15, .15, .45)[i])                                                                                           # 맑은 쇠의 빛
        add(big, chord(C[:3], 2.4, r, g * .5, .03, 2.1), t, .24); [add(big, glass(q, .16, r, 1.4), t + .02 + z * .035, .6, r.uniform(-.7, .7)) for z, q in enumerate(('D6', 'A6', 'E7'))]
    add(big, boom(r, 48, .5, 1.3, 2., .05, .2), BELLS[-1], .5)
    q = o + verb(o, 'room', False)[:, :N] * .22 + room + verb(room, 'room', False)[:, :N] * .5 + big + verb(big, 'lantern', False)[:, :N] * .85
    q = ride(q, (0, 0), (F, 1), (F + .15, 1), (F + .45, 0), (F + .9, 0), (BELLS[-1] + .2, 0), (BELLS[-1] + .7, -5), (DUR, -7)); c = np.abs(q).max() * .30; q = c * np.tanh(q / c); y = q + eye * .62 + clockwork(r, N, TICKS, RUN, STOP); t = np.arange(N) / SR; y *= 1 - smooth(STOP - .100, STOP - .066, t); z, at_ = clunk(r); put(y, z, S(STOP) - at_, 3.1, None, False); return y                       # 폭발은 부드럽게 눌러 두껍게
def months(N, s, inv, t0, t1):
    """한 해가 휙 지나간다: 덱의 열두 달 소리에서 가장 큰 자리를 조금씩 떼어, 바늘이 그 달을 지나는 동안만 들려준다"""
    o = new(N)
    for m in range(2, 13):
        f = WAV / f'b{m:02d}.wav'
        if not f.exists(): continue
        x = fx(load(f'b{m:02d}'), ('hp', 260, .7)); e = np.convolve((x ** 2).sum(0)[::50], np.ones(150), 'same'); a, b = inv((m - 2) / 11), inv((m - 1) / 11); n = S(b - a + .05); i = max(0, int(e[:len(e) - n // 50 - 1].argmax()) * 50 - S(.02)); y = x[:, i:i + n] * db(-20 - lufs(x)[0]); y = edge(y, .012, .045); put(o, y, S(a), 1., None, False)
    return o
def clockwork(r, N, marks, a, b, k=4.2):
    """0 이 시계가 된다. marks: 눈금 예순 개가 켜지는 때, a..b: 바늘이 도는 동안(그림과 같은 빠르기: 처음이 가장 빠르고 느려진다). 톱니는 느려지는데 태엽은 조여들고 현은 오른다"""
    o, h = new(N), new(N); D = b - a; K_ = 1 - math.exp(-k); inv = lambda s: a - math.log(1 - min(s, .9999) * K_) / k * D; t = np.arange(N) / SR; u = np.clip((t - a) / D, 0, 1); s = (1 - np.exp(-k * u)) / K_; w = np.where((t > a) & (t < b), k * np.exp(-k * u) / K_, 0.)            # s: 돈 만큼(0..1), w: 빠르기
    for i, q in enumerate(marks):                                # 따르르륵: 다섯째 눈금마다 굵게, 두 옥타브를 오른다
        big = i % 5 == 0; f = 880 * 2 ** (2 * i / 59); y = modes(.06 if big else .03, np.array([1, 2.41, 4.1]) * f, np.array([.050, .030, .018]) * (1.7 if big else 1), np.array([1, .55, .28]), ph=np.zeros(3)); m = S(.002); y[:m] += noise(m, r, 1, 3000, 12000) * ex(m, .0005) * .5; put(h, edge(y, .0004, .008), S(q), (.60 if big else .30) * (.75 + .5 * i / 59), -.22 + .30 * math.sin(i * TAU / 60), False)
    T = 9 * 24; last = -1.                                       # 톱니: 분침 한 바퀴에 스물넷
    for i in range(1, T):
        q = inv(i / T); rate = T * k * math.exp(-k * (q - a) / D) / K_ / D
        if q > b - .10: break
        p = 1.0 * 2 ** (.75 * ((q - a) / D) ** 1.4); slow = float(1 - smooth(18, 90, rate)); g = min(1., (60 / rate) ** .42) * (.55 + .75 * slow); put(h, click(r, p * (.94 if i % 2 else 1.), g * r.uniform(.8, 1.15), .9 * slow, .05), S(q) + int(r.normal(0, 14)), 2.3, -.22 + .16 * math.sin(TAU * 9 * i / T), False); last = q
    ph = 9 * s; am = (.5 + .5 * np.cos(TAU * ph)) ** 2.5; am = am * smooth(0, 1.2, t - a) * .8 + .35; z = noise2(N, r, -1., 150, 12000, same=.4); fc = 420 + 2500 * (w / w.max()) ** .55; y = np.stack([svf(c, fc * q, 1.5) for c, q in zip(z, (1., 1.09))]) * am * (w / w.max()) ** .55 * smooth(a - .02, a + .10, t); add(o, y, 0, .85)                                       # 바늘이 바람을 가른다: 휙휙휙 휙 휙 -- 휙
    e = np.clip((t - a - .10) / (b - a - .16), 0, 1); up = e ** 1.7 * (t < b)
    f0 = 58 * 2 ** (1.55 * e); tr = ((np.cumsum(f0) / SR) % 1.); g = np.zeros(N); g[1:][np.diff(tr) < 0] = 1.; g *= 1 + .5 * r.normal(0, 1, N); g = fx(g, ('hp', 300, .7)); y = sum(svf(g, f * 2 ** (.70 * e), q) * a_ for f, q, a_ in ((610, 9., 1.), (985, 11., .9), (1490, 11., .7), (2230, 12., .45), (3400, 10., .25))); add(o, np.stack([y, np.roll(y, 9)]) * e ** 1.5 * (t < b), 0, 4.2)                          # 태엽이 조여든다: 끼리리리릭
    L = b - a - .12
    for n, g_, p in (('D3', .55, -.5), ('A3', .6, .4), ('E4', .55, -.2), ('A4', .42, .6), ('D5', .30, -.7)): y = bowed(n, L, 'cello' if n[1] == '3' else 'violin', .75, r, 6, .5, .02, swell=lambda x: .04 + .96 * x ** 2.2, glide=[(0, 0), (.4 * L, 300), (L, 1200)]); m = min(y.shape[1], S(L)); q = np.arange(m) / SR; trem = .62 + .38 * np.sin(TAU * np.cumsum(9 + 7 * q / L) / SR) ; add(o, y[:, :m] * trem, a + .12, g_ * 1.75)                          # 활을 떨며 오르는 현
    y = months(N, s, inv, a, b); add(o, y, 0, .80)
    y = rumble(N, r, 58, .8, False) * up * .62 + warm(np.sin(TAU * np.cumsum(41 + 23 * e) / SR), 2.5) * up * .34; add(o, y, 0, 1.); add(o, suck(b - .10 - (a + .75), r, 300, 3800, .5, 3.6, -1.), a + .75, 1.25)                                                  # 바닥이 차오르고, 숨을 들이쉰다
    return ride(o, (0, 0), (a + .85, 0), (b - .10, 7)) * .60 + wet(h, 'lantern', .10)
# ---------------------------------------------------------------- 넘김
def rewind(r, end, a=.02, b=.56, k=3.):
    """태엽이 풀린다: 톱니가 거꾸로 돌며 점점 빨라지고 음은 내려간다. 그림의 바늘과 같은 빠르기(film.rush), end 초에 끊긴다"""
    N = S(end); o = new(N); T = 6 * 24; K_ = math.exp(k) - 1; t = np.arange(N) / SR; u = np.clip((t - a) / (b - a), 0, 1); s = (np.exp(k * u) - 1) / K_; w = np.exp(k * u) / math.exp(k)
    for f, d, g in ((520, .05, .9), (1180, .035, 1.), (2050, .026, .8), (3300, .018, .55)): y = modes(.08, [f, f * 1.51], [d * 1.6, d], [g, g * .5], r); put(o, y, 0, .50, -.2, False)                                                                       # 딸깍: 빗장이 풀린다
    put(o, buk(.5, r)[:S(.2)] * np.linspace(1, 0, S(.2)) ** 2, 0, .55, None, False)
    for i in range(1, T):
        q = a + math.log(1 + i / T * K_) / k * (b - a); x = (q - a) / (b - a); rate = T * k * math.exp(k * x) / K_ / (b - a)
        if q > end - .015: break
        y = click(r, 1.55 * 2 ** (-1.75 * x), 1., .5 * (1 - x), .040); y = y[::-1] * .55 + np.roll(y, 0) * .75; put(o, y, S(q) - int(.6 * S(.040)), 2.6 * min(1., (70 / rate) ** .40) * (.7 + .6 * x) * r.uniform(.8, 1.15), -.22 - .3 * math.sin(TAU * 6 * i / T), False)          # 톱니: 뒤집힌 소리를 섞는다
    f0 = 170 * 2 ** (-1.9 * u); tr = (np.cumsum(f0) / SR) % 1.; g = np.zeros(N); g[1:][np.diff(tr) < 0] = 1.; g *= 1 + .5 * r.normal(0, 1, N); g = fx(g, ('hp', 250, .7)); y = sum(svf(g, f * 2 ** (.9 - 1.8 * u), q_) * a_ for f, q_, a_ in ((640, 9., 1.), (1010, 11., .9), (1530, 11., .7), (2350, 12., .5), (3600, 10., .3))); put(o, np.stack([y, np.roll(y, 9)]) * (.25 + .75 * u) * smooth(0, .03, t), 0, 3.4, None, False)               # 풀리는 태엽
    z = noise2(N, r, -1., 150, 12000, same=.4); am = .4 + .6 * (.5 + .5 * np.cos(TAU * 6 * s)) ** 2; fc = 3000 * 2 ** (-2.3 * u); y = np.stack([svf(c, fc * e, 1.4) for c, e in zip(z, (1., 1.1))]) * am * (.15 + .85 * u ** 1.4); put(o, y, 0, .75, None, False)                                                                 # 거꾸로 부는 바람
    return edge(o, .0005, .008)
def shatter(r, n=52):
    """쨍그랑: 시계 유리와 놋쇠 바늘이 불티로 흩어진다. 처음에 몰리고 느린 동안 하나둘 반짝인다"""
    o = np.zeros((2, S(1.1))); m = S(.02); put(o, noise2(m, r, .5, 1500, 15000, same=.3) * ex(m, .004), 0, .9, None, False); y = kkwaeng(.8, r, .30, .5); put(o, y, 0, .55, -.2, False); y = modes(.4, [742, 1190, 1833, 2710, 3950, 5600], [.34, .28, .22, .16, .11, .08], [.8, 1., .9, .7, .5, .35], r); put(o, y, S(.004), .50, .25, False)
    for i in range(n):
        a = min(abs(r.exponential(.085)), .62) if i > 9 else r.uniform(0, .02); f = 2 ** r.uniform(10.5, 12.95); d = r.uniform(.10, .42) * (2600 / f) ** .5; y = modes(min(d * 1.1, .45), np.array([1, 2.32, 3.9]) * f, np.array([1, .5, .3]) * d, [1., .5, .3], r, .0002); k = S(.0025); y[:k] += noise(k, r, 1, 3000, 14000) * ex(k, .0006) * .35; put(o, edge(y, .0002, .01), S(a), .36 * 10 ** (r.normal(-3, 4) / 20) * (1 - .55 * a / .62), r.uniform(-.95, .95), False)
    x = crackle(S(.7), r, 110, .6, False, env=np.exp(-np.arange(S(.7)) / (SR * .16))); put(o, x, 0, .9, None, False); return o
def w02(r, k):
    """딸깍, 시계가 거꾸로 풀린다 -> 불의 말이 시계를 뚫고 바늘이 불티로 흩어진다(쾅, 쨍그랑) -> 몸을 뻗고 느려진다(숨을 참는다) -> 불의 포효가 덮친다 -> 바삭! 넓은 1월의 바람"""
    N = S(k['dur'] + .75); o, h, b = new(N), new(N), new(N); g, q, w_, c = k['glow'], k['hole'], k['pounce'], k['cover']
    add(o, gust(.13, r, 620, 300, 120, .7, .18, 1.3, -2.2), 0, .16); add(o, rewind(r, q - .028), 0, 1.)                                                       # 푸: 등이 꺼진다. 태엽이 풀린다
    n = S(q - g + .10); t = np.arange(n) / SR; u = np.clip(t / (q - g), 0, 1.2); e = np.clip(u, 0, 1) ** 2.4 * (1 - smooth(1., 1.2, u)); fc = 240 * (6000 / 240) ** np.clip(u, 0, 1) ** 1.6; add(o, np.stack([svf(x, fc, .7, 'lp') for x in roar(n, r, 50, 2600, (4, 24))]) * e, g, .50); add(o, crackle(n, r, 90, .5, False, env=e), g, .6)
    for a, z, v, f0 in ((g + .055, 0, .35, 700), (g + .155, 1, .5, 1300), (g + .235, 2, .8, 2600), (q - .075, 0, 1., 6000)): add(o, fx(hoof(z, v, r, 1.2), ('lp', f0, .6)), a, .95, .0)                             # 깊은 데서 가까이
    add(o, gust(.34, r, 380, 2600, 500, .8, .62, 1.8, -1.2), q - .20, .9); add(o, boom(r, 54, .8, .6, 2.3, .034, .7), q, 1.25); add(o, shatter(r), q, 1.0); [add(o, paper(.10, r, .8, 170), q + .012 * i, .4, r.uniform(-.6, .6)) for i in range(3)]                                  # 뚫는다
    n = S(c - q); t = np.arange(n) / SR; u = t / (w_ - q); hold = smooth(0, .25, u) * (1 - smooth(1.0, 1.3, u)); f0 = 96 * 2 ** (-.75 * smooth(0, 1, u)); y = warm(np.sin(TAU * np.cumsum(f0) / SR) + .35 * np.sin(TAU * np.cumsum(f0 * 2.005) / SR), 2.); add(o, y * hold, q, .115)                              # 늘어지는 낮은 소리
    m = roar(n, r, 60, 900, (.8, 5)); add(o, np.stack([svf(x, 230 + 120 * hold, .8, 'lp') for x in m]) * hold, q, .16); a = suck(w_ - q - .04, r, 420, 1250, .5, 2.2, -1.4); add(o, a, q + .04, .17); add(o, y * 0 + np.sin(TAU * hz('D6') * t * (1 - .01 * u)) * hold * .012, q, 1.)                                 # 참는 숨
    n = S(c - w_ + .05); t = np.arange(n) / SR; u = np.clip(t / (c - w_), 0, 1); e = (.10 + .90 * u ** 1.6) * np.where(t < c - w_, 1, np.exp(-np.maximum(t - c + w_, 0) / .012)); fc = 500 * (7000 / 500) ** u; add(o, np.stack([svf(x, fc, .75, 'lp') for x in roar(n, r, 45, 3400, (5, 30))]) * e, w_, 1.25); add(o, rumble(n, r, 95, 1.4, False) * e, w_, .55); add(o, crackle(n, r, 160, .8, False, env=e), w_, 1.)                        # 포효
    z = boom(r, 46, 1.05, 1.0, 2.7, .040, .8) * 1.1; put(z, skin(92, .4, 1.3, r, .8, .016, .14, 1900, .9), 0, 1.3, 0, False); add(h, .62 * np.tanh(z / .62), c, 1.); add(h, crunch(r, 1.2, .5, 8, 1.4), c + .001, 2.6, -.2); add(h, crunch(r, 1.1, .3, 5, 1.2), c + .004, 1.9, .25); add(h, crunch(r, 1., .42, 6, 1.2), c + .03, 1.1, .35)
    for i in range(12): add(h, crunch(r, r.uniform(.5, .95), r.uniform(.14, .36), 3, .6), c + .05 + abs(r.normal(0, .16)), .85 * (1 - i * .05), r.uniform(-.95, .95))
    n = S(1.0); t = np.arange(n) / SR; add(h, np.stack([noise(n, r, 1, 2600, 13000) * (r.random(n) < .05) for _ in 'lr']) * np.exp(-t / .26) * smooth(0, .03, t), c + .06, .75)                                                      # 부스러기
    n = N - S(c); t = np.arange(n) / SR; v = noise2(n, r, -1.8, 70, 9000, same=.05); fc = 340 + 520 * np.exp(-t / .5) + 90 * lfo(n, r, .4, 2.5, 1, -1, 1); add(b, np.stack([svf(x, fc * z, .75) for x, z in zip(v, (1., 1.12))]) * smooth(.02, .30, t) * (1 - smooth(.8, n / SR, t)) ** .8, c, .80)      # 넓은 1월의 바람
    return ride(wet(o, 'lantern', .28) + wet(h, 'field', .24) + wet(b, 'snow', .5), (0, 6), (q - .034, 5), (q - .026, -11), (q - .003, -11), (q, 4), (q + .06, 2), (q + .22, -4), (w_, -2), (c - .046, 2), (c - .034, -15), (c - .003, -15), (c, 8), (c + .10, 5), (c + .30, 0), (c + .55, -4), (c + 1., -8), (k['dur'], -10))
def w03(r, k):
    """코코아를 튀기며 구르는 무게 -> 쿵, 렌즈를 덮는다 -> 눈이 묻어 먹먹하다 -> 금이 가고 -> 눈이 터진다 -> 눈을 가르는 원, 빛"""
    N = S(k['dur'] + .8); o, h = new(N), new(N); c, b = k['cover'], k['burst']; n = S(c + .05); t = np.arange(n) / SR; u = np.clip(t / c, 0, 1); s = u ** 2.25; sp = u ** 1.25; ph = 6. * s; lump = .35 + .65 * np.maximum(0, np.sin(TAU * ph)) ** 2; cut = 1 - smooth(c - .01, c + .05, t)
    a = noise2(n, r, -4.2, 34, 280, same=.7) * lump; g = np.stack([svf(noise(n, r, -1, 200, 7000), 480 + 900 * sp, 1.) for _ in 'lr']) * lump ** 2 * .42; z = noise2(n, r, .5, 2600, 10000, same=.1) * sp ** 2 * .10; add(o, (a + g + z) * sp * cut, 0, 1.15)
    for i in range(14): q = c * r.random() ** .45; add(o, crunch(r, .25 + .6 * (q / c) ** 2, r.uniform(.06, .16), 2, .5), q, .55, r.uniform(-.8, .8))
    add(o, boom(r, 50, 1., .8, 2.3, .04, .5), c, 1.0); add(o, skin(74, .5, 1.1, r, .6, .018, .22, 800, .4), c, .8); add(o, fx(crunch(r, 1.1, .4, 6, 1.), ('lp', 3600, .6)), c, .9)                                              # 쿵
    n = S(b - c); t = np.arange(n) / SR; u = t / (b - c); add(o, noise2(n, r, -1.5, 90, 1100, same=.3) * np.sin(np.pi * u ** .7) ** .8, c, .13); add(h, suck(.20, r, 900, 5600, .5, 3, 0), b - .20, .55)                                                                          # 눈이 묻는다: 먹먹
    for i in range(9): q = b - .20 * (1 - i / 9) ** 1.6; add(h, modes(.10, np.array([980, 1730, 2900, 4700]) * r.uniform(.7, 1.4), [.03, .02, .014, .008], [1, .8, .6, .4], r), q, .16 + .025 * i, r.uniform(-.7, .7))              # 금이 간다
    add(h, boom(r, 45, .9, 1.0, 2.6, .045, .3), b, .95); m = S(1.4); t = np.arange(m) / SR; add(h, noise2(m, r, -.5, 380, 13000, same=.05) * (np.exp(-t / .04) + .30 * np.exp(-t / .20)), b, 1.0); add(h, np.stack([noise(m, r, 1.5, 3000, 13000) * (r.random(m) < .2) for _ in 'lr']) * np.exp(-t / .33) * smooth(0, .02, t), b, .55); add(h, gust(1.1, r, 1300, 650, 900, .6, .10, 1., -.5), b, .30)
    a = k['arc']; e = k['shine']; d = e - a + .25; add(h, spin(gust(d, r, 1500, 4800, 2600, 1.6, .55, 1.5, 0), .55, .62), a - .18, .62); add(h, spin(gust(d * .9, r, 260, 520, 300, 1., .5, 1.6, -2.5), .55, .62), a - .15, .5)                                                          # 보드가 눈을 가른다
    f = k.get('fly', a + .2); add(h, crunch(r, .8, .09, 4, 1.), f - .03, .95, -.6); add(h, skin(120, .2, .8, r, .3, .010, .07, 1600, .5), f - .01, .7, -.6); add(h, gust(e - f + .1, r, 700, 3300, 1500, 1.1, .35, 1.6, -1.), f, .55, -.3)                                                                # 턱을 박차고 난다: 탁, 그리고 바람만
    for i, q in enumerate(('D5', 'G5', 'A5', 'D6', 'G6')): add(h, glass(q, .30 + .06 * i, r, 1.4), e - .22 + .055 * i, 1.0, -.6 + .3 * i)
    return ride(wet(o, 'field', .18) + wet(h, 'snow', .38), (0, 0), (c + .06, 0), (c + .17, -9), (b - .10, -7), (b - .02, -5), (b, 1), (b + .3, 0))
def w04(r, k):
    """원통의 축으로 빨려 들며 한 바퀴 -> 고리가 하얗게 달아올라 보름달이 찬다 -> 지구 그림자가 달을 먹는 만큼 화음이 어두워지고 -> 그만큼 사람들의 불이 앞에서 뒤로 켜진다"""
    N = S(k['dur'] + .7); o, h, z = new(N), new(N), new(N); m, di, li, ga, e0, e1 = k['moon'], k['dive'], k['lit'], k['gate'], k['ecl'], k['full']; n = S(2.2); t = np.arange(n) / SR; q = pchip([0, .40, .80, 1.15, 1.60, 2.05, 2.2], [0, .055, .270, .560, .855, .975, .985])(t); e = np.gradient(q, 1 / SR); e = sf_smooth(e, S(.10)); e = .16 + .84 * (e / e.max()) ** 1.1; e = e * smooth(0, .06, t) * (1 - smooth(1.9, 2.2, t))
    w = noise(n, r, -1, 60, 9000); add(o, spin(svf(w, 320 + 1700 * e, 1.3) * e * 1.3 + noise(n, r, -4, 40, 300) * e * .4, q), 0, .55); add(o, gust(m - di + .15, r, 240, 2100, 700, .8, .80, 1.8, -1.6), di, .60)
    a = m - li; x = S(a + .5); tt = np.arange(x) / SR; g = smooth(0, a * .95, tt) ** 1.5 * (1 - smooth(a - .02, a + .06, tt)); add(h, roar(x, r, 90, 2600, (2, 16)) * g, li, .45); add(h, choir('D4', a + .5, 'a', .6, r, 10, a * .8, .1) * g, li, .8); add(h, choir('A3', a + .5, 'o', .6, r, 10, a * .8, .1) * g, li, .8); add(h, suck(.26, r, 300, 2600, .5, 3, -2), m - .27)              # 고리가 달아오른다
    c = new(N); add(c, chord(['D2', 'A2', 'D3', 'A3', 'D4', 'E4', 'A4'], 2.0, r, .8, .04, 1.5), m - .02, 1.0); add(c, choir('D4', 1.9, 'a', .7, r, 12, .06, 1.5), m, .55); add(c, choir('A3', 1.9, 'o', .5, r, 10, .08, 1.5), m, .45); [add(c, glass(nm, v, r, 1.6), m + .01 * i, .8, pn) for i, (nm, v, pn) in enumerate((('D6', .5, 0), ('A6', .35, .5), ('E7', .2, -.5)))]
    T_ = np.arange(N) / SR; fc = 7500 * (620 / 7500) ** smooth(e0, e1 - .25, T_); add(h, np.stack([svf(q_, fc, .75, 'lp') for q_ in c]), 0, 1.); add(h, boom(r, hz('D2') / 1.5, .8, 1.3, 2.2, .06, .2), m); add(h, fx(jing(.7, r, 1.8), ('lp', 2400, .6)), m, .35)                                                                             # 보름달. 그림자가 오는 만큼 화음의 높은 데부터 사라진다
    v = S(e1 - e0 + .5); u = np.arange(v) / SR / (e1 - e0); add(z, chord(['D2', 'A2'], (e1 - e0) + .5, r, .7, .7, .45, 'bass') * np.minimum(1, u * 1.2), e0, .62); add(z, choir('D3', e1 - e0 + .5, 'u', .6, r, 10, .7, .4), e0, .42)                                                                                             # 붉어지는 낮은 숨
    add(o, gust(.62, r, 130, 620, 150, .7, .5, 1.6, -3.), ga - .22, .42); add(z, keunbuk(.55, r), ga + .46, .42)            # 문이 돌아 내려와 선다
    for i, p_ in enumerate((.6, -.1, -.6, .2)): add(z, cheer(1.3, r, .85 - .12 * i, 14, .25, .8), k['crowd'] + .13 * i, .20, None)
    for i in range(46): v = r.random() ** .8; add(z, glass(r.choice(['D6', 'E6', 'G6', 'A6', 'B6', 'D7']), .20 * (1 - .75 * v), r, .6), k['sticks'] - .16 + .75 * v, 1.05, r.uniform(-1, 1) * (1 - .6 * v))                                                                                                            # 응원봉이 앞에서 뒤로 켜진다
    return ride(wet(o, 'snow', .30), (0, 0), (m - .18, 0), (m - .03, -13), (m + .1, -10), (m + .3, -5), (ga + .1, -2)) + ride(wet(h, 'square', .45), (0, 0), (m - .10, 0), (m - .025, -15), (m - .004, -15), (m, 5.5), (m + .22, 4), (m + .7, 0), (m + 1.3, -2)) + wet(z, 'square', .45)
def sf_smooth(x, n):
    w = np.hanning(n | 1); return np.convolve(np.pad(x, (n // 2, n // 2), 'edge'), w / w.sum(), 'same')[n // 2:n // 2 + len(x)]
def w05(r, k):
    """은빛으로 벗겨지고 -> 지붕을 넘어 솟는 바람, 사람들이 아래로 멀어진다 -> 달의 고요, 늑대의 숨"""
    N = S(k['dur'] + .9); o, h = new(N), new(N); f = k['fly']; n = S(f); t = np.arange(n) / SR; c = cheer(f, r, 1., 16, .1, f * .7); fc = 3200 * (180 / 3200) ** smooth(.1, f, t); add(o, np.stack([svf(x, fc, .7, 'lp') for x in c]) * np.linspace(1, .2, n), 0, .55)
    for i, q in enumerate(('A5', 'B5', 'D6', 'E6', 'G6', 'A6', 'B6', 'D7')): add(h, glass(q, .16 + .025 * i, r, 1.8), k['peel'] + (f - .1) * (i / 8) ** .8, .7, .6 - .16 * i)
    add(o, gust(f + .75, r, 130, 1700, 380, .85, f / (f + .75), 2., -1.8), 0, 1.25); add(o, suck(f * .6, r, 300, 3400, .35), f * .4); add(h, boom(r, 38, .85, 1.3, 2.2, .09, .15), f, .95)
    for q, v in (('D3', .5), ('G3', .5), ('B3', .34), ('D4', .45), ('G4', .3)): add(h, choir(q, 1.95, 'u', v, r, 9, .30, 1.4, high=q[-1] == '4'), f - .08, .75)
    m = S(1.4); add(h, wind(S(1.8), r, 1100, (.4, 1.2), 1., wrap=False) * soft(S(1.8), [(0, 0), (.5, 1), (1.8, 0)]), f, .10); add(h, fx(snort(r, .5, .5), ('lp', 1700, .6)), k['wolf'], .34, -.35); add(h, crunch(r, .22, .09, 1, .4), k['wolf'] - .12, .5, -.3)
    add(h, skin(64, .5, .9, r, .7, .02, .22, 700, .3), f, .8); add(h, gust(.9, r, 900, 420, 260, .7, .06, 1., -2.), f, .8); return ride(wet(o, 'square', .3), (0, 0), (f - .22, 0), (f - .05, -13), (f + .04, -13), (f + .20, -4), (k['dur'] + .9, -4)) + ride(wet(h, 'valley', .55), (0, 0), (f - .10, 0), (f - .03, -8), (f, 3), (f + .5, 1))
def horn_ship(r, d, up=.05, off=.35, bend=(9., 9.1, 0)):
    """뱃고동: 가슴이 떨리는 두 음(레, 라)과 그 위의 쉰 소리. bend=(언제부터, 언제까지, 센트)"""
    n = S(d); t = np.arange(n) / SR; c = np.interp(t, [bend[0], bend[1]], [0, bend[2]]) - 90 * np.exp(-t / .05); e = smooth(0, up, t) * (1 - smooth(d - off, d, t)); o = new(n)
    for nm, a, p in (('D2', 1., -.2), ('A2', .8, .2), ('D3', .45, 0.)): y = saws(hz(nm) * 2 ** (c / 1200), r, 3, 5, (4, 2), 4, .5); y = np.tanh(1.6 * y / (np.abs(y).max() + 1e-9)); add(o, fx(y, ('pk', 210, 1.3, 5), ('pk', 430, 1.5, 6), ('pk', 860, 1.6, 4), ('lp', 1900, .7)) * a, 0, .5, p if y.ndim == 1 else None)
    return (o + noise2(n, r, -2, 200, 2600) * .05) * e
def path_(f, name, d):
    """영화 파일에 적힌 표(np.array 안의 튜플들)를 읽는다. 없으면 d"""
    try: return np.array(eval('[' + re.search(name + r' = np\.array\(\[(.*?)\](?:, float)?\)', (Y / f).read_text(), re.S).group(1) + ']', {'__builtins__': {}}), float)
    except Exception: return np.array(d, float)
def wolf_by(r, k):
    """달을 보던 그 늑대가 철망 구멍으로 뛰어들어 코앞을 스친다: 발톱이 바위를 찬다 -> 커지는 숨 -> 훅, 온 화면이 털이다 -> 오른쪽 귀 뒤로 꼬리가 빠진다. 거리와 자리는 영화의 표(leap.py 의 KEY)"""
    K_ = path_('scenes/t06/leap.py', 'KEY', [(.075, 322, 0, 17.6), (.11, 336, 0, 13.0), (.15, 362, 0, 8.2), (.19, 404, 0, 4.5), (.225, 470, 0, 2.55), (.257, 566, 0, 1.50), (.285, 690, 0, .95), (.31, 820, 0, .67), (.335, 1080, 0, .60), (.365, 1640, 0, .66), (.40, 2500, 0, .80), (.44, 3700, 0, 1.0)]); T_, X, D = K_[:, 0], K_[:, 1], K_[:, 3]; i = int(np.argmin(D)); nr = float(T_[i])
    n = S(nr + .42); t = np.arange(n) / SR; dd = np.exp(np.interp(t, np.r_[0, T_, T_[-1] + .25], np.log(np.r_[D[0] * 1.3, D, 7.]))); g = (D[i] / dd) ** 1.15; x = np.clip(np.interp(t, T_, X) / 640 - 1, -.8, 1.); past = smooth(nr - .02, nr + .07, t); o = new(n)
    q = (x + 1) * math.pi / 4; LR = np.stack([np.cos(q), np.sin(q)]) * 1.41
    w = noise2(n, r, -2.4, 45, 5000, same=.6); fc = (110 + 620 * g ** .8) * (1 - .45 * past); add(o, np.stack([svf(c, fc * m, .8) for c, m in zip(w, (1., 1.06))]) * g * LR, 0, 2.6); add(o, noise2(n, r, -4.6, 30, 180, same=.9) * g ** 1.3, 0, 1.0)                              # 몸이 미는 공기
    hair = np.stack([fx(noise(n, r, -.6, 700, 9500) * (.35 + .65 * lfo(n, r, 45, 240, .1, 0, 1) ** 1.6), ('pk', 2300, .8, 4)) for _ in 'lr']); add(o, hair * g ** 2.6 * (1 + .9 * np.exp(-((t - nr - .035) / .03) ** 2)) * LR, 0, .95)                                             # 털이 뺨을 스친다
    e = soft(n, [(0, 0), (nr - .17, 0), (nr - .085, 1.), (nr - .02, .75), (nr + .06, 0)]); fl = np.cumsum(31 + 9 * lfo(n, r, 4, 14, 1, -1, 1)) / SR; am = 1 - .6 * (.5 + .5 * np.sin(TAU * fl)) ** 1.4; h = noise(n, r, -1.4, 80, 8000); y = svf(h, 300 + 120 * e, 1.6) * 1.2 + svf(h, 980, 2.2) * .8 + svf(h, 2500, 1.6) * .32; add(o, y * e * am * LR, 0, 1.0)                              # 뜨거운 입김: 허억
    f = 92 + 26 * e; z = saws(f, r, 3, 18, (7, 30), 40, .3); z = z if z.ndim == 1 else z.mean(0); z = z * (1 + .8 * noise(n, r, -1, 18, 160)); z = svf(z, 260., 2.) + svf(z, 640., 3.) * .8 + svf(z, 1250., 4.) * .5; add(o, warm(z * e * am * 1.4, 2.) * LR, 0, .30)                                              # 목 깊은 데의 그르렁
    j = S(k['leap']); m = n - j; tt = np.arange(m) / SR; far = np.interp(k['leap'], t, g) ** .0 * .10; add(o, skin(74, .3, 1., r, .4, .014, .10, 900, .4)[:m], k['leap'], far * 1.6, -.4); [add(o, edge(noise(S(.022), r, 0, 900, 7000), .001, .016), k['leap'] + .012 * i_, far * r.uniform(.5, 1.), -.45) for i_ in range(4)]     # 바위를 차는 발
    add(o, boom(r, 52, .55, .40, 1.9, .03, .2), nr - .015, .9, .25); return o, nr
def mesh(r, a, thru, end):
    """팽팽한 철망이 구멍에서부터 튕겨 열린다: 티잉, 촤라라랑. 그리고 두 귀 옆을 지나간다"""
    N = S(end + .5); o = new(N)
    for i in range(70): u = r.random() ** 1.5; q = a + .018 + (end - a) * u; add(o, modes(.16, np.array([1720, 2850, 4260, 6100, 8300]) * r.uniform(.72, 1.3), [.075, .055, .04, .028, .02], [.55, 1, .75, .5, .3], r, .0002), q, (.16 + .10 * u) * r.uniform(.35, 1.) * (1 - .55 * u), np.clip(r.choice([-1, 1]) * (.15 + .85 * u ** .6) - .12, -1, 1))        # 고리와 고리가 부딪친다
    for f0, d, v, p_ in ((172, 0., 1., -.35), (236, .012, .8, .1), (311, .030, .6, -.6), (418, .046, .4, .4)):                                                                                                                                                                 # 철사가 운다
        n = S(.42); t = np.arange(n) / SR; b = 1 + .16 * np.exp(-t / .035); ph = TAU * np.cumsum(f0 * b) / SR; y = sum(np.sin(m * math.sqrt(1 + .0016 * m * m) * ph + r.uniform(0, 6)) * m ** -.7 * np.exp(-t * (7 + 2.6 * m)) for m in range(1, 13)); y *= smooth(0, .001, t) * (.7 + .3 * np.sin(75 * t + p_ * 3)); add(o, edge(y, .0005, .05), a + d, .16 * v, p_)
    add(o, gust(end - thru + .22, r, 420, 3600, 900, 1., .55, 1.7, -.8), thru - .02, .55); return o
def w06(r, k):
    """철망이 구멍에서부터 튕겨 열린다(티잉, 촤라랑) -> 늑대가 그 구멍으로 뛰어들어 코앞을 스친다(허억, 훅) -> 새벽: 배 한 척이 통째로, 뱃고동 -> 크레인 다리 사이로 내리꽂힌다(훅 훅) -> 기둥이 스친다(텅) -> 뱃바닥 밑, 청동의 날개가 달처럼 차오른다"""
    N = S(k['dur'] + .9); o, h, w = new(N), new(N), new(N); ho, di, ru, sh, op, gl = k['horn'], k['dive'], k['run'], k['shut'], k['open'], k['gleam']; W_, near = wolf_by(r, k); H = near + .03
    add(o, mesh(r, k['leap'] - .005, k['thru'], k['swap']), 0, 1.75); add(o, W_, 0, .70); add(o, gust(.34, r, 500, 2100, 700, .9, .30, 1.6, -1.2), near + .02, .34, .85)                                                                                                      # 꼬리
    add(h, horn_ship(r, sh - ho + .10, .06, .22, (di + .04 - ho, sh - ho, -170)), ho, .66); add(h, chord(['G2', 'D3', 'G3', 'B3', 'D4', 'G4'], di - ho + .55, r, .62, .10, .45), ho - .03, .55); add(h, choir('D4', di - ho + .5, 'a', .5, r, 10, .14, .4), ho, .34); [add(h, glass(nm, .3, r, 1.), ho + .05 + .07 * i, .6, pn) for i, (nm, pn) in enumerate((('D6', -.4), ('G6', .4), ('B6', .1)))]   # 새벽빛
    add(w, gust(sh - di + .10, r, 300, 4200, 1500, .9, .80, 1.7, -.6), di, 1.0); add(w, fx(rumble(S(sh - ru + .16), r, 70, 1.2, False), ('lp', 420, .7)) * np.linspace(.2, 1, S(sh - ru + .16)), ru - .06, .55)
    for t, p_ in ((ru - .08, -.85), (ru - .03, .85)): add(w, gust(.17, r, 180, 1300, 200, .8, .5, 1.5, -2.), t - .085, 1.0, p_); add(w, boom(r, 66, .35, .36, 1.5, .02, .3), t, .9, p_ * .7)                                                                                                              # 크레인 다리 둘
    for i in range(10): t = ru + .035 + .0125 * i; add(w, edge(noise(S(.012), r, -1.5, 200, 5200), .001, .006), t, .55, .8 * (-1) ** i)                                                                                                                                                      # 비계와 받침목
    a = new(N); add(a, boom(r, 46, 1.7, 1.2, 2.3, .04, .5), sh); add(a, modes(.9, np.array([97, 163, 291, 437, 622, 910, 1480]), [.55, .45, .34, .26, .18, .12, .07], [.9, 1, .9, .7, .5, .35, .2], r, .0006), sh, .95); add(a, edge(noise2(S(.10), r, -2, 120, 5200), .001, .06), sh, 1.1)                            # 텅
    for t, f in ((op + .10, 720), (op + .47, 910), (gl + .16, 640)): q = S(.05); tt = np.arange(q) / SR; add(a, np.sin(TAU * np.cumsum(f * 2.6 ** (tt / .05)) / SR) * np.sin(np.pi * tt / .05), t, .10, r.uniform(-.7, .7))                                                                                      # 물방울
    kk = np.array([1, 1.5, 2.01, 2.52, 3.02, 4.05, 5.1, 6.3, 7.6, 9.2]); A_ = np.array([1, .6, .8, .5, .5, .4, .3, .22, .16, .1]); d = N - S(sh + .04); t = np.arange(d) / SR; u = np.clip(t / (gl - sh), 0, 1); B = []
    for det in (1., 1.0035): B.append(sum(np.sin(TAU * hz('D3') * q * det * t + 1.7 * i) * v * smooth(.06 * i * .5, .35 + .055 * i, t) * np.exp(-np.maximum(0, t - (gl - sh)) / (1.6 * q ** -.5)) for i, (q, v) in enumerate(zip(kk, A_))))
    B = np.stack(B) * (.70 + .30 * np.sin(TAU * np.cumsum(3.4 - 1.9 * u) / SR + np.array([[0.], [1.3]]))); add(a, B, sh + .04, .40)                                                                                                                                                        # 청동 날개가 돌며 열린다
    add(a, chord(['D3', 'G3', 'B3', 'D4', 'G4'], k['dur'] - op + .8, r, .55, .42, .6), op - .12, .50); add(a, choir('G3', k['dur'] - op + .7, 'o', .5, r, 10, .5, .5), op - .1, .34); [add(a, glass(nm, v, r, 1.4), t, .8, pn) for t, nm, v, pn in ((op, 'D6', .3, .3), (op + .10, 'G6', .22, -.2), (gl, 'A6', .30, .4), (gl + .05, 'D7', .2, .1))]
    return ride(wet(o, 'field', .16), (0, 0), (H, 0), (H + .25, -5)) + ride(wet(h, 'dock', .42), (0, 0), (di, 0), (sh - .10, -5), (sh - .02, -16), (sh + .5, -8)) + ride(wet(w, 'dock', .20), (0, 0), (sh - .07, 0), (sh - .012, -13), (sh + .02, -6)) + wet(a, 'dock', .55)
def w07(r, k):
    """프로펠러가 빨라져 원반이 되고(카메라가 축으로 돌진) -> 그대로 도는 공이 되어 떨어진다 -> 툭, 젖은 잔디"""
    N = S(k['dur'] + .8); o, h = new(N), new(N); b, l, z = k['ball'], k['land'], k['bounce']; n = S(b + .12); t = np.arange(n) / SR; u = np.clip(t / b, 0, 1); fr = 2.4 * (30 / 2.4) ** (u ** 1.15); ph = np.cumsum(fr) / SR; am = (.5 + .5 * np.sin(TAU * ph)) ** (2.2 - 1.3 * u); w = noise(n, r, -2, 50, 7000); y = svf(w, 170 + 1100 * u ** 1.6, 1.1) * am; tone = fx(np.sin(TAU * np.cumsum(fr * 5) / SR) + .5 * np.sin(TAU * np.cumsum(fr * 10) / SR), ('hp', 60, .7)); e = (.16 + .84 * u ** 2.2) * (1 - smooth(b, b + .11, t)); add(o, spin(y * e * 1.7 + tone * e * .13, np.cumsum(fr) / SR / 5, 0, .7), 0, .66)
    add(o, suck(.30, r, 420, 3000, .35), b - .30, .8); add(o, boom(r, 50, .55, .6, 2., .035, .25), b, .8)
    n = S(l - b); t = np.arange(n) / SR; u = t / (l - b); fr = 26 * (7 / 26) ** (u ** .8); am = .30 + .70 * (.5 + .5 * np.sin(TAU * np.cumsum(fr) / SR)) ** 2; y = svf(noise(n, r, -1, 200, 9000), 1500 - 950 * u, 1.6) * am * (1 - .80 * smooth(.35, 1., u)) * smooth(0, .04, t); add(o, spin(y, .9 * (1 - (1 - u) ** 2), 0, .6), b, .52)                                         # 도는 공이 떨어지며 숨을 참는다
    for t0, v in ((l, 1.), (z, .34)):
        add(h, skin(66, .4, v * 1.2, r, .8, .016, .17, 900, .5), t0, 1.35); add(h, skin(172, .14, v * .8, r, .35, .009, .07, 2200, .6), t0, 1.1); add(h, boom(r, 52, .75 * v, .9, 2.4, .04, .3), t0, .95); m = S(.7); t = np.arange(m) / SR
        for _ in range(int(60 * v)): a = abs(r.normal(.04, .15)); f0 = r.uniform(900, 3800); q = S(.03); tt = np.arange(q) / SR; add(h, np.sin(TAU * f0 * (tt + 5 * tt * tt)) * np.exp(-tt / r.uniform(.003, .010)) * r.uniform(.05, .30) * v, t0 + a, 1., r.uniform(-.9, .9))
        add(h, noise2(m, r, .5, 900, 11000, same=.1) * (np.exp(-t / .045) + .22 * np.exp(-t / .16)) * smooth(0, .004, t), t0, .50 * v)
    add(h, cheer(k['dur'] + .6 - b, r, .7, 18, .7, .7), b + .10, .15); q = ride(wet(o, 'dock', .25) + wet(h, 'stadium', .34), (0, 0), (b - .3, 0), (b, -5), (l - .12, -5), (l - .02, -8), (l, 5), (l + .35, 3)); c = np.abs(q).max() * .24; return c * np.tanh(q / c)
def w08(r, k):
    """퍽! -> 솟는 바람 -> 햇살과 함성"""
    N = S(k['dur'] + .9); o, h = new(N), new(N); a, s = k['kick'], k['sun']; add(o, suck(a, r, 150, 700, .4, 2, -3), 0); y = skin(58, .5, 1.2, r, 1.1, .02, .25, 1500, .8); add(h, y, a, 1.2); add(h, skin(215, .14, .8, r, .4, .008, .07, 4000, .9), a, 1.); add(h, boom(r, 48, .7, .9, 2.6, .03, .5), a, .8)
    n = S(s - a + .15); u = np.arange(n) / n; f = 260 * (4200 / 260) ** (u ** .8); e = np.minimum(1, u / .08) * (1 - .45 * u) * (1 - smooth(.88, 1, u)); w = noise2(n, r, -1, 100, 12000, same=.4); add(o, np.stack([svf(c, f * q, 1.6) for c, q in zip(w, (1., 1.05))]) * e, a + .02, 1.35)
    for _ in range(16): m = S(.16); t = np.arange(m) / SR; f0 = r.uniform(1400, 3400); add(o, np.sin(TAU * f0 * (t + 1.6 * t * t)) * np.exp(-t / .035) * .05, a + abs(r.normal(.05, .25)), 1, r.uniform(-1, 1))
    n = S(s - a); u = np.arange(n) / n; f = 150 * 2 ** (1.1 * u ** 1.4); v = voice(fx(saws(f, r, 22, 45, (5, 30), 25, 1.), ('lp', 1700, .5)) + noise2(n, r, -2, 200) * .12, 'o', 1.05) * u ** 1.4; add(o, v, a, .62)
    add(h, cheer(k['dur'] - s + .75, r, 1.2, 34, .07, 1.0, up=1.12), s, .52); add(h, boom(r, 41, .9, 1.7, 2.3, .06, .2), s, .85); add(h, chord(['D3', 'G3', 'B3', 'D4', 'G4', 'B4'], 1.75, r, .75, .05, 1.35), s - .02, .50)
    for i in range(18): add(h, glass(r.choice(['D6', 'E6', 'G6', 'A6', 'B6', 'D7', 'E7']), r.uniform(.08, .26), r, 1.1), s + r.random() ** .7 * 1.2, .9, r.uniform(-.9, .9))
    return ride(wet(o, 'stadium', .25) + wet(h, 'stadium', .36), (0, -1), (a - .01, -1), (a, 5), (a + .14, 2), (a + .28, -8), (a + .7, -6), (s - .22, -1), (s - .05, -13), (s - .005, -13), (s, 3), (s + .35, 1), (k['dur'], -3))
def w09(r, k):
    """지붕의 등이 시계 방향으로 하나씩 꺼지며 함성이 잠긴다 -> 숨 한 번 -> 반짝, 은빛 -> 바람 부는 들판"""
    N = S(k['dur'] + .9); o, h = new(N), new(N); a, l, g = k['off'], k['last'], k['ring']; n = S(l + .02); t = np.arange(n) / SR; c = cheer(l + .02, r, 1., 14, .02, .05); u_ = np.clip(t / l, 0, 1); fc = 4200 * (110 / 4200) ** smooth(0, l * .95, t); add(o, np.stack([svf(x, fc, .7, 'lp') for x in c]) * (1 - smooth(0, l, t)) ** 1.1, 0, .42); add(o, rumble(n, r, 60, .8, False) * (1 - u_) ** 1.5, 0, .10)
    K = 15
    for i in range(K): x = (i + 1) / K; q = a + (l - a) * (1 - (1 - x) ** 1.35); p = math.sin(TAU * x); y = modes(.09, np.array([310, 820, 1460, 2900]) * (1 + .02 * i) * r.uniform(.98, 1.02), [.05, .035, .02, .012], [1., .7, .5, .35], r); m = S(.02); y[:m] += noise(m, r, 1, 1500, 9000) * ex(m, .0016) * .9; add(o, y, q, .42 + .30 * x, .9 * p); add(o, skin(74, .2, .3, r, .5, .01, .09, 700, .2), q, .45, .6 * p)
    add(h, suck(g - l + .01, r, 900, 6500, .15, 4, 1), l); m = S(1.9); t = np.arange(m) / SR
    for q, v in (('D6', .5), ('G6', .5), ('D7', .42), ('A6', .28), ('B6', .25), ('E7', .16)): add(h, glass(q, v, r, 1.9), g + r.uniform(0, .012), 1.5, r.uniform(-.5, .5))
    add(h, noise2(m, r, 2, 5000, 14000, same=.1) * (np.exp(-t / .03) * .5 + .10 * np.exp(-t / .5)) * (.6 + .4 * lfo(m, r, 5, 22)), g, .80); add(h, boom(r, 46, .8, 1.2, 1.9, .06, .2), g, 1.)
    for q, v in (('G3', .36), ('D4', .40), ('G4', .44), ('B4', .2)): add(h, choir(q, 1.95, 'u', v, r, 9, .5, 1.2, high=q[-1] == '4', breath=.05), g + .02, .75)
    add(h, gust(1.7, r, 200, 620, 260, .7, .45, 1.2, -2.2), k['field'] - .3, .20); return wet(o, 'stadium', .32) + wet(h, 'space', .42)
def w10(r, k):
    """빛이 안으로 말려 들고 -> 또르르 톡, 등불에 담긴다 -> 하늘로 솟으면 사람들의 원과 징"""
    N = S(k['dur'] + .8); o, h = new(N), new(N); d, l, f, c = k['drop'], k['lamp'], k['fly'], k['circle']; y = sum(glass(q, .4, r, 1.2) for q in ('G6', 'D7', 'B6', 'E7')); y = y[:S(d)][::-1] * np.linspace(0, 1, S(d)) ** 1.6; add(o, y, 0, .95); add(o, suck(d, r, 3500, 700, .26, 3, 0), 0, 2.2)
    n = S(l - d); t = np.arange(n) / SR; u = t / (l - d); f0 = hz('D7') * (hz('D5') / hz('D7')) ** (u ** 1.5); y = np.sin(TAU * np.cumsum(f0) / SR) * (.4 + .6 * np.abs(np.sin(TAU * 13 * t * (1 + u)))) * (.25 + .75 * u) * (1 - smooth(.93, 1, u)); add(o, y, d, .38, .1)
    add(h, glass('D5', .5, r, 1.3), l, 1.3, .05); add(h, glass('A5', .4, r, 1.3), l + .012, .9, .05); m = S(.6); t = np.arange(m) / SR; add(h, roar(m, r, 80, 1300, (4, 20)) * smooth(0, .05, t) * np.exp(-t / .17), l, .62); add(h, crackle(S(.8), r, 20, .4, False), l, .4); add(h, boom(r, 54, .6, .7, 1.8, .04, .2), l + .01, .9)
    add(h, gust(c - f + .8, r, 170, 1900, 420, .8, (c - f) / (c - f + .8), 1.9, -1.7), f, .62); add(h, spin(gust(1.2, r, 900, 3000, 1300, .9, .5, 1.3, 0), 1.1), c - .45, .16)
    for i in range(16): add(h, skin(r.uniform(70, 105), .2, r.uniform(.4, .9), r, .4, .012, .14, 800, .3), c + r.normal(0, .02) + (0 if i < 10 else .1), .42, r.uniform(-.9, .9))
    add(h, fx(jing(1.1, r, 1.8), ('lp', 3600, .6)), c, 1.35, -.1); add(h, boom(r, 44, .9, 1.1, 2., .05, .3), c, .9); add(h, chord(['D3', 'G3', 'D4', 'G4'], 1.6, r, .5, .2, 1.2), c - .06, .60); return ride(wet(o, 'space', .5) + wet(h, 'valley', .30), (0, 0), (l - .12, 0), (l - .02, -8), (l, 7), (l + .25, 4), (c - .16, 1), (c - .04, -7), (c, -1.5), (c + .4, 0))
def w11(r, k):
    """발 구름이 빨라져 한 줄기로 뭉개진다 -> 등불에서 대낮이 터진다(로켓 점화) -> 돌고리가 무겁게 갈리며 멎는다"""
    N = S(k['dur'] + .9); o, h = new(N), new(N); d, s, e = k['day'], k['stone'], k['still']; t = .02; g = .235
    while t < d - .02: [add(o, skin(r.uniform(72, 104), .18, r.uniform(.5, 1.) * (1 - .45 * t / d), r, .4, .012, .12, 900, .4), t + r.normal(0, .010), .36, r.uniform(-.9, .9)) for _ in range(5)]; add(o, spin(gust(g * 1.7, r, 700, 2300, 1000, .8, .5, 1.4, -.6), .5, t * 2, .8), t, .42); t += g; g = max(.042, g * .82)
    n = S(d); t = np.arange(n) / SR; u = t / d; am = .55 + .45 * np.sin(TAU * np.cumsum(4 * (22 / 4) ** (u ** 1.2)) / SR); add(o, spin(svf(noise(n, r, -1, 100, 9000), 300 + 1700 * u ** 1.6, 1.3) * am * u ** 1.7, np.cumsum(1 + 6 * u ** 1.5) / SR, 0, .8), 0, 1.0); add(h, suck(.26, r, 300, 2600, .45, 3, -2), d - .26)
    n = N - S(d); t = np.arange(n) / SR; v = (.50 * np.exp(-t / .22) + .55) * smooth(0, .035, t) * (1 - .55 * smooth(.35, 1.7, t)); add(h, rumble(n, r, 82, 1.5, False) * v, d, .55); add(h, roar(n, r, 150, 3600, (6, 40)) * v, d, .15); add(h, boom(r, 38, 1.1, 1.9, 3., .07, .6), d, 1.)
    add(h, chord(['D3', 'G3', 'B3', 'D4', 'G4', 'D5'], 1.8, r, .8, .10, 1.3), d + .02, .42)
    n = S(e - s + .10); t = np.arange(n) / SR; u = np.clip(t / (e - s), 0, 1); sp = (1 - u) ** 1.5; gr = np.zeros(n); ph = np.cumsum(5 + 26 * sp) / SR; k_ = np.floor(ph); hit = np.flatnonzero(np.diff(k_, prepend=0) > 0)                                    # 돌이 갈리는 알갱이: 느려질수록 드문드문
    for i in hit: m = min(S(.05), n - i); gr[i:i + m] += np.exp(-np.arange(m) / (SR * .011)) * r.uniform(.4, 1.)
    y = np.stack([svf(noise(n, r, -1.3, 70, 6000), 330 + 700 * sp, 1.3) * gr + noise(n, r, -4, 35, 230) * (.25 + .8 * gr) for _ in 'lr']); add(h, y * smooth(0, .06, t) * (.35 + .65 * sp ** .5), s, .95)
    for i in hit[::3]: add(h, modes(.12, np.array([520, 1180, 2100, 3300]) * r.uniform(.8, 1.2), [.05, .04, .025, .015], [1, .8, .5, .3], r), s + i / SR, .13, r.uniform(-.7, .7))
    add(h, skin(54, .7, .9, r, .5, .02, .3, 700, .4, wood=.4), e, .75); [add(h, pluck(q, 1.3, .75, r=r, bright=1.3), k['shine'] - .28 + i * .07, 1.15, -.5 + i * .14) for i, q in enumerate(('D4', 'G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5'))]
    return ride(wet(o, 'field', .35) + wet(h, 'field', .34), (0, -3), (.5, -3), (d - .20, 0), (d - .05, -14), (d - .005, -14), (d, 4), (d + .22, 2), (d + .55, -4), (e, -6), (k['dur'], -5))
def w12(r, k):
    """어마어마하게 큰 사인펜 촉이 하늘에 닿는다(툭) -> 슥슥슥, 빙글빙글 칠해 간다. 로켓도 사람들도 먹 밑에서 먹먹해진다 -> 그 까만 속으로 빨려 든다 -> 온 화면이 까만 순간, 뚝. 이 발표에서 하나뿐인 진짜 침묵 -> 별 하나"""
    c, st, a, f = k['cut'], k['star'], k['touch'], k['full']; N = S(k['dur'] + .9); o, h = new(N), new(N); n = S(c + .05); t = np.arange(n) / SR; u = np.clip((t - a) / (f - a), 0, 1); q = 3.6 * u ** .92; ang = math.radians(72.) + TAU * (q - 3.6); R = np.minimum(.55 + 4.25 * q, 12.45) / 14.8; on = smooth(a, a + .012, t)
    z = np.clip((t - .03) / (c - .03), 0, 1); z = (np.exp(4.4 * z) - 1 - 4.4 * z) / (math.exp(4.4) - 5.4); scr = 172 * (960 / 172) ** z; x = np.clip((468 + 172 * z + scr * R * np.cos(ang)) / 640 - 1, -1, 1) * .85; al = (x + 1) * math.pi / 4; LR = np.stack([np.cos(al), np.sin(al)]) * 1.41                                                                                                 # 촉의 화면 자리
    w = rumble(n, r, 88, 1.2, False) * .9 + roar(n, r, 100, 4200, (5, 30)) * .34 + cheer(n / SR + .01, r, .8, 26, .01, .05)[:, :n] * .16; fc = 9000 * (70 / 9000) ** (np.clip((q / 3.6) ** 1.25, 0, 1)); add(o, np.stack([svf(y, fc, .8, 'lp') for y in w]) * (1 - .45 * u), 0, .55)                  # 세상이 먹 밑으로 잠긴다
    add(o, suck(a + .01, r, 120, 620, .9, 2.4, -2.6), 0, .9, .35); add(o, boom(r, 47, 1.0, .55, 2.2, .035, .25), a, 1.0, .05); add(o, skin(83, .25, 1., r, .35, .012, .08, 700, .5), a, .85); m = S(.09); tt = np.arange(m) / SR; add(o, noise2(m, r, -1.4, 160, 3800, same=.6) * np.exp(-tt / .020) * smooth(0, .002, tt), a, 1.2)                                                # 툭: 펠트가 하늘에 눌린다
    v = (.35 + .65 * R / R.max()) * on * (1 - smooth(f, f + .03, t)); st_ = .30 + .70 * np.abs(np.sin(ang * .5 + .5)) ** 1.3; tooth = .45 + .55 * lfo(n, r, 70, 330, .2, 0, 1) ** 1.5; e = v * st_ * tooth
    y = np.stack([svf(noise(n, r, -1.6, 90, 9000), 210 + 260 * v * st_, 1.1) * 1.3 + svf(noise(n, r, -.6, 300, 11000), 1150 + 1500 * v * st_, 1.0) * .62 for _ in 'lr']); add(o, y * e * LR, 0, 2.3)                                                                                                                                                                                         # 슥, 슥, 슥
    fs = 415 * 2 ** (.50 * np.sin(ang - .4) + .34 * u) * (1 + .02 * lfo(n, r, 30, 120, .3, -1, 1)); y = saws(fs, r, 2, 9, (9, 30), 60, .2); y = y if y.ndim == 1 else y.mean(0); y = svf(y, 880., 4.) + svf(y, 1750., 5.) * .9 + svf(y, 3300., 6.) * .5; add(o, y * v * np.clip(np.sin(ang + .9), 0, 1) ** 2.2 * (.6 + .4 * tooth) * LR, 0, .34)                                                                         # 뽀득
    for i in range(9): d = r.uniform(.05, .11); m = S(d); tt = np.arange(m) / SR; f0 = r.uniform(95, 260); add(o, np.sin(TAU * f0 * (tt + r.uniform(1.5, 4.5) * tt * tt)) * np.sin(np.pi * tt / d) ** .7, a + .02 + (f - a) * (i + r.random()) / 9, .20 * r.uniform(.5, 1), r.uniform(-.6, .6))                                                                                              # 꿀렁: 먹이 고인다
    L_ = .36; add(o, suck(L_, r, 190, 2300, 1., 3.4, -1.4), c - L_, 1.5); m = S(L_); uu = np.arange(m) / m; add(o, warm(np.sin(TAU * np.cumsum(34 + 40 * uu ** 1.6) / SR) * uu ** 2.2, 2.2), c - L_, .95); wide = np.interp(np.arange(N) / SR, [0, c - .16, c], [1, 1, .12]); mid = o.mean(0); o = (o - mid) * wide + mid                                                                # 빨려 든다: 두 귀 사이가 한 점으로 모인다
    add(h, glass('D6', .55, r, 2.2), st, 1., .22); add(h, glass('A6', .16, r, 1.6), st + .004, 1., .25); return ride(o, (0, -5), (a, -1), (a + .06, -3), (f - .10, 0), (c, 4)), wet(h, 'space', .60)
def w13(r, k):
    """어깨를 스쳐 구멍으로 떨어진다 -> 두꺼운 종이 벽이 지나간다 -> 우주: 별이 선으로 늘어나는 힘 -> 스르르 진공, 별 하나"""
    N = S(k['dur'] + .5); o, h = new(N), new(N); a, w_, v = k['jump'], k['wall'], k['void']; add(o, scratch(r, .12, 1, .4), 0, .5, -.1); add(o, suck(.30, r, 300, 1300, .35, 2, -2), 0)
    n = S(w_ + .10); t = np.arange(n) / SR; u = t / w_; e = np.clip(u, 0, 1) ** 1.7 * (1 - smooth(w_, w_ + .1, t)); fc = 260 * (2600 / 260) ** (np.clip(u, 0, 1) ** 1.4); fl = 1 + .35 * lfo(n, r, 5, 26, .3, -1, 1); w = noise2(n, r, -1.5, 45, 12000, same=.35); add(o, np.stack([svf(c, fc * q, 1.2) for c, q in zip(w, (1, 1.06))]) * e * fl + noise2(n, r, -4.5, 35, 260, same=.7) * e * .8, 0, 1.15)
    add(o, gust(.42, r, 350, 1500, 300, .9, .5, 1.6, -1.5), k['pass_'] - .20, .8, .75); add(h, boom(r, 40, .85, 1.0, 2.4, .05, .4), w_, .9)                                                                # 어깨를 스친다 / 종이 벽
    for i in range(6): add(h, paper(.16, r, .8, 150), w_ - .02 + .024 * i, .55, (-.8, .7, -.6, .8, -.7, .6)[i])
    n = S(v - w_ + .12); t = np.arange(n) / SR; u = np.clip(t / (v - w_), 0, 1); e = np.minimum(1, t / .06) * (1 - smooth(.50, 1., u)) ** 1.6; f0 = 74 * 2 ** (1.3 * smooth(0, .55, u) - 1.6 * smooth(.6, 1, u)); y = saws(f0, r, 9, 14, (5, 14), 8, .9); y = np.stack([svf(c, 420 + 1700 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 1.5, .8, 'lp') for c in y]); add(h, y * e, w_ + .03, .62); add(h, noise2(n, r, 1, 2500, 13000, same=.0) * e * (u ** .7) * .5, w_ + .03, .26)
    for i in range(34): q = w_ + .08 + (v - w_ - .25) * r.random(); d = r.uniform(.12, .32); m = S(d); tt = np.arange(m) / SR; f1 = r.uniform(1500, 6000); add(h, np.sin(TAU * f1 * (tt - .35 * tt * tt / d)) * np.sin(np.pi * tt / d) ** 2, q, .05, r.uniform(-1, 1))
    y = ride(o + wet(h, 'space', .18), (0, 0), (.42, -3), (w_ - .1, 0), (w_ + .08, 0), (w_ + .2, 4), (v, 4)); i = S(v + .10); m = S(.30); y[:, i - m:i] *= (1 - smooth(0, 1, np.linspace(0, 1, m))) ** 1.5; y[:, i:] = 0; z = new(N); add(z, glass('D6', .5, r, k['dur'] + .4 - v), v + .14, .05); return y + z                                    # 진공
M = {1: -11.6, 9: -15, 12: -15, 13: -15}
def now_(n): v = scene(n); return {'cues': [[round(float(c[0]), 3), c[1]] for c in v.get('CUES', [])], **{k: round(float(v[k]), 3) for k in ('DUR', 'HIT', 'KICK', 'FIRE', 'BURST', 'TF', 'TH', 'T0', 'TI', 'TP', 'TL', 'TC') if isinstance(v.get(k), (int, float))}}
USED = TMP / 'used.json'; STAR = -27.; JS = Y / 'deck/src/sound.js'
def line(): H = {n: hole(n, scene(n)) for n in range(2, 14)}; return 'const HOLE = {' + ', '.join(f' {n}: [{g[0]:g}, {g[1]:g}]' for n, g in H.items() if g) + ' };'
def have(): return re.search(r'const HOLE = \{.*?\};', JS.read_text()).group(0)
if __name__ == '__main__':
    import json; used = json.loads(USED.read_text()) if USED.exists() else {}; a = sys.argv[1:]
    if a == ['stale']:                                          # 영화의 때가 구운 뒤에 바뀐 것
        for n in range(1, 14):
            q = now_(n); u = used.get(str(n))
            if q != u: print(n, '바뀜' if u else '기록 없음', {k: (u or {}).get(k) for k in q if (u or {}).get(k) != q[k]}, '->', {k: v for k, v in q.items() if (u or {}).get(k) != v})
        print('sound.js 의 침묵:', have(), '' if have() == line() else '-> ' + line()); print('확인 끝'); sys.exit()
    if not a: a = [n for n in range(1, 14) if now_(n) != used.get(str(n))]; print('바뀐 넘김:', a or '없다')
    for x in a:
        n = int(x); f = globals()[f'w{n:02d}']; q = now_(n); o = f(dice(f'w{n:02d}'), times(n)) if n > 1 else f(dice('w01')); gap = hole(n, scene(n)) if n > 1 else None; star = None
        if isinstance(o, tuple): o, star = o                                                      # 끊긴 뒤에 다시 나는 소리는 따로 받는다
        if gap: o[:, S(gap[0]):] = 0
        o = fin(o, M.get(n, -14.), .01 if n == 1 else .4)
        if gap:
            i, m = S(gap[0]), S(.008); o[:, i - m:i] *= .5 + .5 * np.cos(np.pi * np.arange(m) / m); o[:, i:] = 0; mid = [c[:2] for c in scene(n)['CUES'] if gap[0] < c[0] < gap[1]]; print(f'   뚝 {gap[0]:.3f} ~ {gap[1]:.3f}', '그 사이의 낱말은 소리가 없다:' if mid else '', mid or '')
            if star is not None: j = S(gap[1]); star[:, :j] = 0; star[:, j:j + S(.004)] *= np.linspace(0, 1, S(.004)); o += edge(star * db(STAR - lufs(star)[1]), .0001, .4)
        if n == 1: y, k = tick(); i = S(q['DUR']) - k; b1 = np.abs(load('b01')[:, S(3) - 40:S(3) + 200]).max(); a_ = np.zeros((2, len(y))); put(a_, y, 0, 1., -.22, False); g = b1 / np.abs(a_).max() * .8 / .9; o[:, S(q['DUR'] - .5):] = 0; put(o, a_, i, g, None, False)
        name = f'w{n:02d}'; save(name, o); b = mp3(WAV / f'{name}.wav', MEDIA / f'{name}.mp3', 96); I, Mx = lufs(o); say(f'{name}  {o.shape[1] / SR:.2f}s  I {I:.1f} M {Mx:.1f} peak {tp(o):.1f}  {b} bytes'); used[str(n)] = q; USED.write_text(json.dumps(used, ensure_ascii=False))
    if line() != have(): JS.write_text(re.sub(r'const HOLE = \{.*?\};', lambda _: line(), JS.read_text(), count=1)); print('sound.js:', line())
