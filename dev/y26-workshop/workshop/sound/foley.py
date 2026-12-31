"""foley.py : 주마등 장면(2~12장)의 소리. deck/src/ember.js (tools/ember.py 가 만드는 표: 차례, 한 바퀴의 길이, 낱말)가 악보다. 표에 낱말이 없으면 scenes/ember/<이름>.py 의 CUES 를 읽는다.
장면과 장면 사이에는 등이 한 칸 돈다: 한지 그림이 휙 지나가고 새 그림이 와서 나무 걸쇠에 딸깍. 때와 빠르기는 deck/src/lantern.js 의 turn() 과 같다. (맨 처음에 등이 확 밝아지는 소리는 small.py 의 s-lamp, sound.js 가 장마다 한 번 튼다)
    foley.py              표가 바뀐 장만 다시 굽는다 -> deck/media/sNN-ember.mp3 (앞 .6초 + 한 바퀴(표의 round 초) + 뒤 .6초, 바퀴의 0초 = 첫 장면의 시작 = r 1.0), 13장은 한 번 울리는 s13-toast.mp3(0초 = 장면의 시작. 양의 소리는 last.py 가 s13-all 에 넣는다)
    foley.py 4 7          그 장은 바뀌지 않았어도 굽는다        foley.py all   모두        foley.py list   무엇이 언제 울리는지, 소리를 못 정한 낱말
낱말마다 합성기 하나(@w). 장면마다 다른 소리가 필요하면 '장면:낱말'. 크기는 낱말마다 정해 둔다(가장 센 0.1초의 LUFS). 모르는 낱말은 비슷한 것으로 울리고 이름을 적는다."""
from turns import *
import hashlib, re
from types import SimpleNamespace as NS
TBL, SCN, MEM = Y / 'deck/src/ember.js', Y / 'scenes/ember', TMP / 'foley.json'
# ---------------------------------------------------------------- 악보 읽기
def lets(body, v):
    """파일 맨 위의 = 만 읽는다(실행하지 않는다). coaster.py 는 NAME == 'c02' 같은 갈래로 들어간다"""
    for q in body:
        if isinstance(q, ast.If) and 'NAME' in v and isinstance(q.test, ast.Compare) and getattr(q.test.left, 'id', '') == 'NAME': lets(q.body if q.test.comparators[0].value == v['NAME'] else q.orelse, v); continue
        if not isinstance(q, ast.Assign): continue
        try: x = eval(compile(ast.Expression(q.value), '', 'eval'), {'__builtins__': {}, 'range': range, 'round': round, 'len': len, 'min': min, 'max': max, 'sorted': sorted, 'list': list, 'float': float, 'int': int, 'abs': abs, 'sum': sum, 'zip': zip, 'enumerate': enumerate, 'tuple': tuple, 'str': str, 'dict': dict, 'math': math, 'np': np, **v})
        except Exception: continue
        for t in q.targets:
            if isinstance(t, ast.Name) and t.id != 'NAME': v[t.id] = x
            elif isinstance(t, ast.Tuple) and isinstance(x, (tuple, list)): v.update({a.id: b for a, b in zip(t.elts, x) if isinstance(a, ast.Name)})
    return v
def score(n, name):
    """-> (짧은 이름, 길이, [(초, 낱말)])"""
    if name == 'moon': return 'moon', 3.9, [(.0, 'signal'), (1.35, 'silence'), (2.1, 'return'), (3.35, 'home')]
    short = re.sub(r'^c\d\d-', '', name); page = name[:3] if name != short else f'c{n:02d}'; f = SCN / f'{page}-{short}.py'; v = {}
    if not f.exists() and short == 'coaster': f = SCN / 'coaster.py'; v = {'NAME': page}
    if not f.exists(): return short, 0., []
    try: v = lets(ast.parse(f.read_text()).body, v)
    except SyntaxError: return short, 0., []
    return short, float(v.get('DUR', 0)), sorted((round(float(c[0]), 3), str(c[1])) for c in v.get('CUES', []))
def table(): return {int(a): json.loads(b) for a, b in re.findall(r'^\s*(\d+): (\{.*\}),?\s*$', TBL.read_text(encoding='utf-8'), re.M)}
# ---------------------------------------------------------------- 연장
W, LV, SAME = {}, {}, {}
def w(names, lv, *same):
    """names: '낱말' 또는 '장면:낱말'(빈칸으로 여럿). lv: 가장 센 0.1초의 크기. same: 같은 소리로 울릴 다른 낱말들"""
    def d(f): [(W.__setitem__(k, f), LV.__setitem__(k, lv)) for k in names.split()]; [SAME.__setitem__(k, names.split()[0]) for s in same for k in s.split()]; return f
    return d
def T_(d): return np.arange(S(d)) / SR
def ad(x, a, tau): t = np.arange(len(x)) / SR; return x * np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / tau)
def hump(d, p=.5, k=1.5): u = np.arange(S(d)) / S(d); return np.where(u < p, u / p, (1 - u) / (1 - p)) ** k
def lay_(d, *L):
    """(초, 소리, 크기) 여럿을 한 줄로"""
    o = np.zeros(S(d))
    for t, x, g in L: i = S(t); x = np.asarray(x); x = x if x.ndim == 1 else x.mean(0); m = min(len(x), len(o) - i); m > 0 and i >= 0 and o.__setitem__(slice(i, i + m), o[i:i + m] + x[:m] * g)
    return o
def nz(d, r, tilt=0., lo=0., hi=0.): return noise(S(d), r, tilt, lo, hi)
def air(d, r, a, b, c, q=1.1, peak=.5, shape=2., tilt=-1.): return gust(d, r, a, b, c, q, peak, shape, tilt)[0]
def hit(r, f, tau, drop=1.5, td=.014, click=.25, hard=2600):
    """쿵·툭·탁의 뼈대: 떨어지는 낮은 음 + 웃배음 + 닿는 순간의 잡음"""
    t = T_(max(.06, tau * 7)); ph = TAU * f * (t + drop * td * (1 - np.exp(-t / td))); y = np.sin(ph) * np.exp(-t / tau) + .34 * np.sin(2.02 * ph + .3) * np.exp(-t / (tau * .6)) + .16 * np.sin(3.1 * ph) * np.exp(-t / (tau * .4)); m = S(.03); y[:m] += noise(m, r, -1.5, 120, hard) * ex(m, .0035) * click * 2; return edge(y, .0006, .02)
def bars_(r, F, T60, A=None, dur=None, j=.02): F = np.array(F, float) * r.uniform(1 - j, 1 + j, len(F)); T60 = np.broadcast_to(np.array(T60, float), F.shape); return modes(dur or min(2.2, float(T60.max()) * 1.15), F, T60, np.ones(len(F)) if A is None else np.array(A, float), r, .0002)
def slap(r, d, lo, hi, tau): return ad(nz(d, r, 0, lo, hi), .0005, tau)
def rub(d, r, f, q=1.4, flutter=(18, 90), depth=.7, tilt=-.5): n = S(d); return svf(noise(n, r, tilt, 90, 12000), np.broadcast_to(f, n) * 1., q) * (1 - depth + depth * lfo(n, r, *flutter, .2))
def squeal(d, r, f, F, q=11., rough=.25, move=1., soft_=1.):
    """끼익·쭈욱: 붙었다 미끄러졌다 하는 마찰. f: 1초에 몇 번(수 또는 배열), F: 몸통의 울림들 [(Hz, 크기)], move: 울림도 함께 오르내리는 배율(배열)"""
    n = S(d); f = np.broadcast_to(np.asarray(f, float), n) * (1 + rough * .12 * lfo(n, r, 5, 40, .3, -1, 1)); g = np.zeros(n); g[1:][np.diff((np.cumsum(f) / SR) % 1) < 0] = 1.; g = g * (1 + rough * r.normal(0, 1, n)); g = fx(g, ('hp', 120, .7), ('lp', 9000 * soft_, .6)); mv = np.broadcast_to(np.asarray(move, float), n); y = sum(svf(g, np.minimum(c * mv, 9000), q) * a for c, a in F); return y * .5 / math.sqrt(np.mean(y * y) + 1e-20)
def bub(f0, f1, d, k=1.6): t = T_(d); u = t / d; return np.sin(TAU * np.cumsum(f0 * (f1 / f0) ** (u ** k)) / SR) * np.sin(np.pi * u ** .55) ** 1.2                    # 물방울 하나
def bell_(note, v, d=1.0, r=None, soft_=.0015): f = hz(note) if isinstance(note, str) else note; return edge(modes(d, f * np.array([1, 1.003, 2.756, 5.404]), np.array([.9, .8, .34, .14]) * d, [1., .6, .22, .07], r, soft_), .0004, .05) * v
def pizz(note, v=.8, r=None, damp=.13): y = pluck(note, .5, v, 'gaya', r=r); return y * np.exp(-np.arange(len(y)) / (SR * damp))
def short(x, tau): return x * np.exp(-np.arange(len(x)) / (SR * tau))
def mono(x): return np.asarray(x).mean(0) if np.ndim(x) > 1 else np.asarray(x)
def folk(d, r, k=8, **a): return mono(cheer(d, r, 1., k, bright=.10 + .012 * min(k, 40), **a))              # 몇 사람의 와아: 적을수록 목소리가 하나하나 들린다
def hush_(d, r, vowel='a', scale=1.): return voice(nz(d, r, -.5, 180, 9000), vowel, scale)               # 목소리 없는 숨
def scat(d, r, k, make, p=1.): return lay_(d + .3, *[(min(d, d * r.random() ** p), make(r), 10 ** (r.normal(-2, 3.5) / 20)) for _ in range(k)])
def lev(y):
    """가장 센 0.1초의 크기(LUFS)"""
    z = np.concatenate([np.zeros(S(.1)), y, np.zeros(S(.1))]); k = _k_(np.stack([z, z])); c = np.concatenate([[0.], np.cumsum((k ** 2).sum(0))]); m = S(.1); return -.691 + 10 * math.log10((c[m:] - c[:-m]).max() / m + 1e-12)
from lib import _k as _k_
# ================================================================ 낱말. f(r, q) -> 소리 또는 (소리, 앞에 붙는 초).  q: i 번째 / n 개 가운데, gap = 다음 낱말까지, left = 장면 끝까지, till('낱말') = 그 낱말까지
# ---- 롤러코스터
@w('clack', -19.5, 'click chain')
def _(r, q):
    p = 1 + .035 * q.i; q.db = .5 * q.i; return lay_(.34, (0, bars_(r, np.array([1040, 1790, 2710, 4230]) * p, [.06, .05, .035, .02], [.7, 1, .7, .4]), .30), (.006, hit(r, 132 * p, .018), .5), (.082, hit(r, 92 * p, .036, 1.6), 1.0), (.084, bars_(r, np.array([318, 492, 760, 1260]) * p, [.09, .07, .05, .03], [1, .8, .6, .4]), .5), (.12, bars_(r, [2300, 3650, 5200], .03), .10), (.155, bars_(r, [2100, 3420, 4900], .025), .06))
@w('coaster:cheer', -18.5)
def _(r, q): d = min(1.25, q.left + .35); return lay_(d, (0, folk(d, r, 9, rise=.10, fall=.75, up=1.42), 1.), (0, air(d, r, 500, 1500, 600, 1., .3, 1.2), .06))
@w('hang', -28, 'freeze hold')
def _(r, q): d = min(.42, q.gap); return lay_(d, (0, hush_(.24, r, 'eo') * np.linspace(.1, 1, S(.24)) ** 1.5 * (1 - smooth(.20, .24, T_(.24))), 1.), (.06, rub(d - .06, r, 1500, 7., (.5, 5)) * hump(d - .06), .25))
@w('fall', -17, 'dive plunge')
def _(r, q): d = q.gap + .02; u = T_(d) / d; return edge(lay_(d, (0, air(d, r, 900, 3600, 700, .9, .86, 1.5, -.5), .8), (0, mono(rumble(S(d), r, 80, 1.2, False)) * u ** 1.5, .4), (.03, folk(d - .03, r, 8, rise=.06, fall=.10, up=.70), 2.4)), .004, .03)
@w('thud', -14.5, 'crash bump fall_down hitground land')
def _(r, q): return lay_(.8, (0, hit(r, 52, .11, 2.2, .022, .5), 1.), (0, hit(r, 118, .035), .6), (.004, bars_(r, [236, 402, 688, 1140, 1870], [.26, .2, .14, .1, .06], [1, .8, .6, .4, .25]), .22), (.02, scat(.32, r, 14, lambda r: slap(r, .012, 500, 4500, .003), 2.), .28))
@w('launch', -17, 'soar shoot rocket')
def _(r, q): d = min(.85, max(.5, q.gap)); u = T_(d) / d; return edge(lay_(d, (0, air(d, r, 260, 3400, 1800, 1., .72, 1.4, -.8), 1.), (0, mono(rumble(S(d), r, 75, 1.3, False)) * np.sin(np.pi * np.clip(u * 1.1, 0, 1)), .6)), .003, .08)
@w('coaster:stop', -15.5)
def _(r, q):
    if q.scene_i == 'c12': return lay_(.75, (0, hit(r, 84, .05), .8), (0, bars_(r, [420, 690, 1130, 1870], .12), .3), (.05, svf(nz(.6, r, 1, 1500, 13000), 3800 * 2 ** (-1.2 * T_(.6) / .6), .8) * np.minimum(1, T_(.6) / .03) * np.exp(-T_(.6) / .17), .55))                                 # 푸쉬이
    return lay_(.75, (0, hit(r, 76, .07, 1.9), 1.), (0, bars_(r, [418, 694, 1127, 1868, 2960], [.22, .18, .13, .09, .05]), .45), (.055, hit(r, 104, .04), .5), (.12, squeal(.42, r, np.linspace(230, 150, S(.42)), [(620, 1.), (1180, .7), (2050, .4)], 9.) * hump(.42, .25), .20))                            # 덜컥, 끼익
@w('stop', -16)
def _(r, q): return lay_(.5, (0, hit(r, 90, .05), 1.), (0, bars_(r, [420, 700, 1150, 1900], .14), .4))
@w('gulp', -24, 'swallow drink')
def _(r, q):
    def one(p): t = T_(.24); f = np.interp(t, [0, .04, .065, .12, .17, .24], [250, 128, 118, 260, 345, 360]) * p; e = np.interp(t, [0, .006, .05, .07, .085, .13, .19, .24], [0, 1, .5, .12, .3, .9, .25, 0]); y = np.sin(TAU * np.cumsum(f) / SR); return voice(y + .5 * np.tanh(3 * y) + nz(.24, r, -2, 100, 2500) * .10, 'o', .9) * e
    return lay_(.75, (0, one(1.), 1.), *([(.27, one(1.16), .55), (.42, one(.88), .35)] if q.scene == 'coaster' else []))
@w('coaster:rush', -17)
def _(r, q):
    d = q.gap + .05; n = S(d); t = T_(d); k = [(a, hit(r, r.uniform(120, 150), .012), .30 * (1 - .4 * a / d)) for a in np.cumsum(np.linspace(.055, .11, 14)) if a < d]; return edge(lay_(d, (0, mono(rumble(n, r, 85, 1.1, False)), .8), (0, air(d, r, 700, 2200, 500, .9, .3, .8), .8), *k), .01, .06)
@w('rush zoom', -19, 'pass speed')
def _(r, q): d = min(.7, max(.3, q.gap)); return air(d, r, 420, 2300, 520, .9, .5, 1.6)
@w('brake', -22, 'screech')
def _(r, q): d = q.gap + .16; u = T_(d) / d; t = T_(d); m = 1 - .07 * u; am = 1 - .35 * lfo(S(d), r, 30, 90, .2); y = sum(np.sin(TAU * np.cumsum(f * m * (1 + .004 * lfo(S(d), r, 4, 30, .3, -1, 1))) / SR) * a for f, a in ((1730, .7), (2610, 1.), (3480, .5), (4390, .25))); return edge((y * .35 + rub(d, r, 2600, 3., (20, 120)) * .8) * am * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .6, .02, .05)
# ---- 사람: 숨, 울음, 함성
def sniff(r, p=1.): d = r.uniform(.10, .16); t = T_(d); return svf(nz(d, r, 0, 500, 9000), np.linspace(1500, 2900, S(d)) * p, 2.2) * (np.sin(np.pi * t / d) ** .8) * (.55 + .45 * np.sin(TAU * r.uniform(21, 30) * t))
def shaky(r, d=.5, p=1.): t = T_(d); return hush_(d, r, 'eo', p) * (.35 + .65 * np.maximum(0, np.sin(TAU * (5.2 * t + 1.2 * t * t)))) * np.exp(-t / (d * .6)) * np.minimum(1, t / .03)     # 흐느끼는 숨: 흐흐흑
@w('sob', -28, 'cry weep tear sniff')
def _(r, q): d = min(1.3, max(.8, q.gap)); k = 3 if q.scene == 'king' else 5; return lay_(d + .2, *[(d * .85 * (j + r.random() * .5) / k, sniff(r, r.uniform(.85, 1.2)), r.uniform(.6, 1.)) for j in range(k)], (.12, shaky(r, .55, 1.05), .55), (.45, shaky(r, .5, .92), .35))
@w('gasp', -23.5, 'shock surprise inhale')
def _(r, q):
    k = 5 if q.scene == 'five' else 1; one = lambda p: (lambda d: hush_(d, r, 'a', p) * np.linspace(.15, 1, S(d)) ** 1.2 * (1 - smooth(d - .03, d, T_(d))))(r.uniform(.17, .22)); y = lay_(.5, *[(abs(r.normal(0, .022)), one(r.uniform(.9, 1.2)), .8) for _ in range(k)]); t = T_(.10); v_ = voice(saws(np.linspace(260, 390, S(.10)) * 1., r, 1, 0, (6, 5), 10, 0, 0)[0], 'eo', 1.1) * np.sin(np.pi * t / .10) ** 1.5; return lay_(.5, (0, y, 1.), (.03, v_, .10 * k ** .5))                    # 헉
@w('breath', -28.5)
def _(r, q): d = min(.55, max(.3, q.gap)); return hush_(d, r, 'eo', .95) * hump(d, .7, 1.4)
@w('sigh relief', -25.5, 'exhale phew')
def _(r, q): d = .85; t = T_(d); y = voice(nz(d, r, -1, 150, 8000), 'a') * (1 - t / d) + voice(nz(d, r, -1, 150, 6000), 'u') * t / d; return lay_(d, (0, y * np.minimum(1, t / .07) * np.exp(-t / .30), 1.), (.05, svf(nz(d - .05, r, 0, 600, 5000), np.linspace(1500, 950, S(d - .05)), 16.) * hump(d - .05, .2, 1.5), .16))
@w('cheer hooray', -17.5, 'yay shout joy ooh wow crowd applause')
def _(r, q): d = min(1.7, q.left + .55) if q.left > .5 else .95; k = dict(goal=40, oscar=24, gate=7, catch=16, fire=22, run=9, fall=12).get(q.scene, 14); return folk(max(d, .7), r, k, rise=.14, fall=min(.9, d * .6), up=1.35)
# ---- 천, 몸, 손
@w('whoosh', -19, 'swoop')
def _(r, q): d = .46; return air(d, r, 380, 1900, 420, 1., .5, 2.), .08
@w('swish sweep', -22, 'wave_hand brush')
def _(r, q): d = .30; a, b = ((520, 2600), (2400, 620))[q.i % 2]; return air(d, r, a, (a * b) ** .5 * 1.5, b, 1.3, .5, 1.7), .05
@w('king:whoosh', -18)
def _(r, q):                                                    # 관객들이 우르르 화면 속으로
    d = q.gap; return lay_(d + .1, *[(d * .92 * (i + r.random()) / 17, lay_(.08, (0, hit(r, r.uniform(95, 150), .016), 1.), (0, slap(r, .02, 700, 4200, .004), .5)), r.uniform(.25, .6) * (.6 + .6 * i / 17)) for i in range(17)], (0, air(.4, r, 400, 1700, 500), .5), (.16, air(.42, r, 420, 2100, 480), .5), (.30, air(.4, r, 380, 1800, 500), .45), (.20, paper(.22, r, 1., 105), .55), (.38, paper(.2, r, 1., 120), .45))
@w('stamp', -14.5)
def _(r, q): return lay_(.6, (0, air(.16, r, 600, 1800, 700, 1.1, .7), .25), *[(.09 + abs(r.normal(0, .012)), hit(r, r.uniform(66, 92), .055, 1.8, .016, .5), .42) for _ in range(6)], (.095, slap(r, .05, 900, 6000, .009), .4)), .09
@w('rise', -25)
def _(r, q): return mono(flute([(0, 'A4'), (.34, 'D5')], 1.35, r, [(0, 0), (.12, .55), (.55, .9), (.9, .6), (1.35, 0)], buzz=.3))   # 어린 왕이 고개를 든다: 대금 한 숨
@w('hug', -21, 'embrace hold_tight')
def _(r, q):
    k = 5 if q.scene == 'five' else 2; warmth = [] if q.scene == 'five' else [(.10, mono(bowed('D3', 1.5, 'cello', .5, r, 6, .5, .8)), .55), (.10, mono(bowed('A3', 1.5, 'viola', .45, r, 6, .5, .8)), .4)]
    return lay_(1.7, *[(abs(r.normal(0, .05)), hit(r, r.uniform(78, 120), .045, 1.4, .012, .12, 900), .5) for _ in range(k)], (0, rub(.36, r, 760, .9, (9, 40), .6, -1.5) * hump(.36, .3, 1.4), .8), (.30, rub(.4, r, 560, 1., (6, 25), .7, -2) * hump(.4, .4), .35), *warmth)
@w('cuddle', -26, 'nuzzle pat stroke_soft')
def _(r, q): t = T_(.75); purr = squeal(.75, r, 25 + 3 * np.sin(TAU * 1.3 * t), [(190, 1.), (430, .7), (820, .3)], 3., .5) * hump(.75, .5, 1.); return lay_(1.0, *[(.19 * j, rub(.19, r, 900 + 260 * (j % 2), 1., (8, 40), .5, -1.5) * hump(.19, .5, 1.3), .8) for j in range(4)], (.10, purr, .22))
@w('stretch', -22.5, 'pull_long elastic')
def _(r, q): d = q.gap + .01; u = T_(d) / d; return edge(squeal(d, r, 150 * 3.2 ** (u ** 1.3), [(640, 1.), (1080, .8), (2100, .4)], 5., .3, 1 + .55 * u, .6) * (.3 + .7 * u) * 1. + rub(d, r, 900 + 900 * u, 2., (12, 60)) * .12 * u, .02, .006)   # 볼이 쭈욱
@w('dujjonku:stretch', -23)
def _(r, q):                                                     # 마시멜로와 카다이프가 쭈욱: 끈적한 늘어짐 + 가는 올이 하나둘 끊어진다
    d = max(.6, q.till('snap') or q.gap); u = T_(d) / d; n = S(d); return edge(lay_(d, (0, squeal(d, r, 95 * 1.9 ** u, [(420, 1.), (760, .7), (1500, .35)], 3.5, .6, 1 + .3 * u, .4) * (.4 + .6 * u), 1.), (0, rub(d, r, 620 + 500 * u, 1.6, (6, 50), .8, -1), .5), (0, mono(crackle(n, r, 26, .4, False, env=.3 + .7 * u)), 1.2)), .03, .05)
@w('snap', -18, 'twang whip')
def _(r, q): t = T_(.30); return lay_(.45, (0, slap(r, .02, 900, 9000, .0028), 1.3), (0, hit(r, 176, .022, 1.8), .8), (.006, rub(.30, r, 1100, 1.2, (3, 9), .1) * (.5 + .5 * np.sin(TAU * 25 * t)) * np.exp(-t / .07), .55))         # 찰싹, 부르르
@w('dujjonku:snap', -22)
def _(r, q): return lay_(.6, (0, slap(r, .014, 1400, 9000, .0022), 1.), (0, bub(500, 230, .07, .8), .5), (.02, rub(.3, r, 480, 2., (4, 12)) * np.exp(-T_(.3) / .08) * (.5 + .5 * np.sin(TAU * 9 * T_(.3))), .7), (.01, mono(crunch(r, .5, .15, 2, .3)), .5))
@w('shrug', -26)
def _(r, q): return lay_(.6, (0, pizz('G4', .7, r), 1.), (.15, pizz('D4', .7, r), .9), (0, rub(.22, r, 900, 1., (10, 40)) * hump(.22), .15))
@w('shoo', -22)
def _(r, q): return lay_(.36, (0, air(.17, r, 520, 2300, 900, 1.3, .55, 1.6), 1.), (.14, air(.17, r, 1900, 1500, 520, 1.3, .4, 1.6), .75))
@w('bow', -20)
def _(r, q): return lay_(.5, (0, air(.22, r, 420, 2400, 500, 1.1, .6, 1.8), 1.), (.10, slap(r, .02, 700, 5200, .004), .8), (.10, hit(r, 165, .016), .6), (.13, rub(.12, r, 1300, 1., (20, 60)) * hump(.12), .3))
@w('jorim:bow', -28)
def _(r, q): return rub(.5, r, 760, 1., (5, 25), .6, -1.5) * hump(.5, .4)
@w('jump hop', -20, 'leap_up bounce')
def _(r, q): return lay_(.6, (0, slap(r, .03, 500, 3500, .006), .6), (0, hit(r, 120, .02), .5), (.01, air(.26, r, 380, 1900, 1300, 1.2, .7, 1.4), .8), (.36, hit(r, 88, .04), .8), (.36, slap(r, .03, 500, 3000, .006), .4))
@w('quit:jump', -19)
def _(r, q): return lay_(.55, (0, squeal(.17, r, np.linspace(85, 150, S(.17)), [(310, 1.), (690, .9), (1330, .5)], 6., .7) * hump(.17, .6, 1.), 1.), (.10, air(.28, r, 420, 2300, 900, 1.1, .5, 1.6), .7), (.12, mono(paper(.3, r, .8, 160)), .5), (.16, rub(.3, r, 3600, 1., (12, 50)) * hump(.3, .3), .25))                   # 의자가 드륵, 벌떡
@w('coaster:hop', -23)
def _(r, q): return lay_(.3, (0, slap(r, .02, 600, 3500, .005), .5), (0, hit(r, 150, .014), .4), (.0, air(.20, r, 420, 2100, 1500, 1.3, .7, 1.3), .9))   # 폴짝(올라타는 덜컥은 stop 이 맡는다)
@w('stretch_up reach', -27, 'extend')
def _(r, q): d = min(.7, max(.4, q.left)); u = T_(d) / d; return lay_(d + .3, (0, rub(d, r, 620 + 700 * u, 1.3, (7, 30), .6) * hump(d, .7, 1.2), 1.), (0, squeal(d, r, 60 + 40 * u, [(480, 1.), (900, .5)], 5., .6, 1 + .4 * u, .5) * u, .10), (d - .04, bell_('B5', .5, .5, r), .20))
@w('shrink', -23, 'wither shrivel')
def _(r, q):                                                    # 감이 쪼글쪼글 줄어든다: 뾰오옹 내려가는 소리 + 마른 껍질 + 마지막에 톡
    d = .40; t = T_(d); u = t / d; f = (820, 930, 1050)[q.i % 3] * .30 ** (u ** .75) * (1 + .035 * np.sin(TAU * 17 * t) * u); y = np.sin(TAU * np.cumsum(f) / SR); y = y + .28 * np.sin(2 * TAU * np.cumsum(f) / SR)
    return lay_(.6, (0, y * hump(d, .14, 1.1), .55), (.02, rub(d, r, 2300 - 1500 * u, 1.3, (16, 60), .85) * hump(d, .45, 1.2), .8), (d - .03, pizz(('D4', 'E4', 'G4')[q.i % 3], .6, r, .06), .75))
@w('notice', -26, 'huh question look')
def _(r, q): return lay_(.5, (0, pizz('D4', .7, r, .08), .9), (.10, pizz('B4', .8, r, .12), 1.))
# ---- 하트와 공룡
@w('pop', -21, 'puff_out')
def _(r, q): t = T_(.07); return lay_(.45, (0, bub(270, 1050, .060, 1.3), 1.), (0, slap(r, .012, 300, 2600, .003), .8), (.03, bell_('D6', .4, .4, r), .16))   # 퐁
@w('bath:pop', -23)
def _(r, q): f = 1.35 - .30 * q.i; return lay_(.4, (0, bub(620 * f, 1900 * f, .030, 1.2), .6), (0, slap(r, .006, 2000, 12000, .0012), .5), (.02, bub(170 * f, 420 * f, .13, .8), .9), (.05, rub(.2, r, np.linspace(500, 1100, S(.2)) * f, 2.) * hump(.2), .2))   # 톡, 쑤욱: 자란다
@w('gate:pop cork', -16.5, 'uncork')
def _(r, q): return lay_(.5, (0, bub(190, 980, .055, 1.5), 1.), (0, slap(r, .03, 250, 3500, .005), 1.), (.05, hit(r, 210, .02), .35), (.03, air(.2, r, 1500, 900, 400, 1., .15), .3))   # 뽁
@w('rest:pop burst', -15.5, 'explode')
def _(r, q): return lay_(1.0, (0, bars_(r, [1650, 2780, 4300], .03), .5), (.012, hit(r, 92, .06, 2.2, .018, .8), 1.), (.012, slap(r, .05, 300, 7000, .010), .8), (.04, air(.5, r, 420, 2100, 700, .9, .25, 1.4), .7), *[(.30 + .09 * j + .03 * r.random(), lay_(.2, (0, hit(r, r.uniform(120, 190), .02, 1.2, .01, .1, 900), 1.), (0, rub(.15, r, 900, 1.) * hump(.15, .2), .4)), .30) for j in range(5)])   # 펑, 옷이 솟았다가 툭툭
@w('heartbeat', -18.5, 'beat_heart dugeun')
def _(r, q): q.db = 2.5 * q.i; p = 1 - .14 * q.i; o = lay_(.6, (0, hit(r, 60 * p, .060, 1.6, .02, .06, 500), 1.), (.17, hit(r, 74 * p, .045, 1.4, .016, .05, 500), .72)); return warm(o * 1.3, 3.)
@w('grow', -20, 'swell inflate')
def _(r, q): d = q.gap; u = T_(d) / d; return edge(lay_(d + .05, (0, squeal(d, r, 120 * 2.6 ** u, [(520, 1.), (1010, .7), (1900, .35)], 4., .25, 1 + .6 * u, .5) * (.4 + .6 * u), 1.), *[(d * a, lay_(.12, (0, bub(f, f * 2.6, .05, 1.2), 1.), (0, slap(r, .01, 300, 2600, .003), .6)), .9) for a, f in ((.25, 420), (.55, 300), (.84, 210))]), .02, .02)   # 쑤욱, 뽁 뽁 뽁
@w('stomp', -13.5, 'giant_step')
def _(r, q): t = T_(.55); return lay_(1.0, (0, hit(r, 43, .13, 2.4, .028, .5), 1.1), (0, hit(r, 96, .05, 1.8), .8), (.04, voice(np.sin(TAU * 98 * t + 1.6 * np.sin(TAU * 8.5 * t)), 'o', .8) * (.5 + .5 * np.sin(TAU * 8.5 * t)) * np.exp(-t / .16), .5), *[(.16 + .07 * j + .02 * r.random(), bars_(r, [r.uniform(700, 1500), r.uniform(1800, 3200)], .05), .10) for j in range(6)])   # 쿵, 출렁, 달그락
# ---- 무대
@w('drum', -17, 'buk janggu')
def _(r, q): return lay_(1.0, (0, deok(.8, r), .6), (.055, buk(1., r), 1.), (.055, kkwaeng(.6, r, .3, .5), .14))
@w('oscar:swish', -21)
def _(r, q): a, b = ((420, 1700), (1500, 520))[q.i % 2]; return lay_(.6, (0, air(.44, r, a, max(a, b) * 1.2, b, 1.1, .5, 1.6), 1.), (.05, rub(.32, r, 2400, .9, (14, 45)) * hump(.32, .5), .22), (.05, (deok if q.i % 2 else kung)(.6, r), .30)), .05
# ---- 우주
@w('ratchet', -22.5, 'wrench crank')
def _(r, q): return lay_(.5, *[(a, click(r, .74 + .02 * j, 1., .8, .05), 1. - .05 * j) for j, a in enumerate(np.cumsum([0, .040, .036, .034, .034, .036, .042]))], (.0, bars_(r, [1210, 2690], [.18, .1]), .05), (.27, hit(r, 160, .02), .30))
@w('clink', -23.5, 'ting tink')
def _(r, q): t = T_(1.1); y = bars_(r, [1868, 4012, 6890, 9560], [1.1, .8, .5, .3], [1, .7, .45, .25], 1.1, .005); return lay_(1.2, (0, y * (.62 + .38 * np.cos(TAU * (6.5 * t - 1.6 * t * t))), 1.), (0, slap(r, .006, 2500, 12000, .001), .5))   # 스패너가 빙글 돌며 떠간다
def radio(r, d): n = S(d); return fx(noise(n, r, 0, 300, 3400), ('hp', 420, .9), ('lp', 2900, .9)) * (.45 + .55 * (lfo(n, r, 6, 60, .1) > .45)) + mono(crackle(n, r, 60, .4, False)) * 2.
@w('moon:signal', -29)
def _(r, q): d = q.gap; u = T_(d) / d; t = T_(d); return edge(lay_(d, (0, radio(r, d) * (1 - .8 * u) , .5), (0, np.sin(TAU * 2475 * T_(.22)) * smooth(0, .01, T_(.22)) * (1 - smooth(.20, .22, T_(.22))), .30), (.30, np.sin(TAU * hz('D6') * T_(d - .3)) * np.exp(-T_(d - .3) / .5) * .5, .4)), .01, .10)   # 교신이 멀어진다
@w('moon:silence silence', -60)
def _(r, q): return np.zeros(S(.05))                            # 달 뒤: 아무 소리도 없다
@w('moon:return', -25.5)
def _(r, q): return lay_(1.3, (0, radio(r, .16) * np.exp(-T_(.16) / .06), .8), (.07, bell_('A5', .8, 1.2, r), .8), (.07, bell_('D6', .5, 1., r), .4)), .07                                # 지직, 다시 들린다
@w('moon:home', -23.5)
def _(r, q): return lay_(1.7, (0, bell_('D6', .8, 1.5, r), .8), (.03, bell_('A6', .4, .9, r), .4), (0, mono(bowed('D4', 1.4, 'viola', .4, r, 5, .25, .9)), .35))
# ---- 늑대
@w('dig', -20.5, 'claw')
def _(r, q): d = q.gap; return lay_(d + .15, *[(a, lay_(.10, (0, ad(rub(.075, r, r.uniform(1000, 1700), .9, (30, 160), .6), .008, .022), 1.), (.02, scat(.05, r, 4, lambda r: slap(r, .01, 300, 2200, .003)), .5)), r.uniform(.7, 1.)) for a in np.arange(0, d - .03, .066)])
@w('squeeze', -23, 'wriggle')
def _(r, q): d = q.gap + .05; return lay_(d + .2, (0, rub(d, r, 640, .9, (9, 50), .7, -1.5) * hump(d, .6, 1.), 1.), *[(d * r.random(), bars_(r, np.array([2140, 3370, 5230]) * r.uniform(.9, 1.15), [.16, .1, .06], [.6, 1, .5]), r.uniform(.08, .22)) for _ in range(9)])   # 철조망이 짤랑, 털이 쓸린다
@w('gate:squeeze', -20.5)
def _(r, q): d = q.gap; u = T_(d) / d; return edge(lay_(d, (0, squeal(d, r, 130 * 3. ** (u ** 1.5), [(560, 1.), (1140, .8), (2300, .45)], 6., .35, 1 + .4 * u, .7) * (.35 + .65 * u), 1.), (0, squeal(d, r, 48 + 20 * u, [(240, 1.), (415, .8)], 8., .6), .22), (0, rub(d, r, 1300, 1., (15, 60)), .16)), .02, .004)   # 문틈에 낀 가방이 끄으응
@w('free', -21.5, 'shake')
def _(r, q): d = .20; t = T_(d); return lay_(.35, (0, rub(d, r, 1100, .8, (30, 90), .3) * (.12 + .88 * np.sin(TAU * 11 * t) ** 2) * np.sin(np.pi * t / d) ** .7, 1.), (.02, scat(.16, r, 8, lambda r: slap(r, .008, 1500, 7000, .0015)), .35))   # 푸르르
@w('trot', -24.5, 'tiptap pitpat')
def _(r, q): d = (q.till('home') or q.gap + .3); at_ = np.arange(0, d - .02, .128); return lay_(d + .1, *[(a + r.normal(0, .004), lay_(.07, (0, hit(r, (168, 205, 150, 190)[j % 4], .011, 1.3, .008, .2, 1800), 1.), (.002, slap(r, .008, 2200, 8000, .0013), .35)), (1., .62, .85, .6)[j % 4] * min(1., .5 + a) * (1. if a < d - .4 else .6)) for j, a in enumerate(at_)])   # 총총총총
@w('beam', -27, 'light flash')
def _(r, q): return lay_(.95, (0, air(.40, r, 700, 1900, 800, 3., .5, 1.6, 0), 1.), (.34, air(.44, r, 1500, 2300, 760, 3., .45, 1.6, 0), .9))   # 손전등이 엇갈린다
@w('wolf:home nest', -22.5, 'settle curl')
def _(r, q): return lay_(.8, (0, hit(r, 98, .045, 1.3, .012, .1, 700), 1.), (0, rub(.30, r, 1500, .8, (20, 70), .7) * np.exp(-T_(.30) / .09), .6), (.26, rub(.26, r, 900, 1., (6, 30), .6, -1.5) * hump(.26), .35))   # 폭
# ---- 종려와 조끼
@w('grab', -20.5, 'catch_hand clutch')
def _(r, q): return lay_(.5, (0, slap(r, .03, 400, 3800, .006), 1.), (0, hit(r, 190, .018), .7), (.015, mono(paper(.22, r, .7, 260)), .35), (.02, scat(.2, r, 5, lambda r: bell_(r.choice([2349, 2637, 3136, 3520]) * r.uniform(.99, 1.01), .3, .25, r)), .16))
@w('pull', -22, 'strain tug_long')
def _(r, q): d = min(.44, q.gap); u = T_(d) / d; f = 105 * 1.9 ** (u if q.i % 2 == 0 else 1 - .8 * u); return edge(lay_(d + .1, (0, squeal(d, r, f, [(430, 1.), (880, .8), (1720, .4)], 6., .5, f / 105 * .5 + .6, .6) * hump(d, .6, .9), 1.), (0, rub(d, r, 2100, .8, (16, 60)) * hump(d, .5), .22), (d * .5, scat(.12, r, 4, lambda r: bell_(r.choice([2349, 2637, 3136]), .3, .2, r)), .12)), .01, .03)   # 끙
@w('release', -18.5, 'let_go')
def _(r, q): p = pluck('D3', .8, .9, 'geo', r=r, bend=[(0, 260), (.09, -60), (.17, 40), (.3, 0)]); return lay_(1.0, (0, slap(r, .02, 800, 7000, .003), .7), (0, p, .8), (.01, air(.26, r, 600, 2100, 700, 1.1, .3), .5), *[(a, lay_(.08, (0, hit(r, f, .016), 1.), (0, slap(r, .015, 700, 3500, .003), .4)), g) for a, f, g in ((.16, 130, .45), (.29, 150, .38), (.45, 120, .30))])   # 티잉, 비틀비틀
@w('shine', -20.5, 'sparkle glow glitter')
def _(r, q): return lay_(1.6, *[(.034 * j, bell_(n, .6 - .03 * j, 1.0, r), .7) for j, n in enumerate(('D6', 'E6', 'G6', 'A6', 'B6', 'D7', 'E7'))], (.02, mono(sum(choir(n, 1.15, 'a', .5, r, 6, .16, .6)[:, :S(1.15)] for n in ('D4', 'A4', 'D5'))), .55))   # 샤라랑, 아아
@w('shimmer', -28, 'twinkle')
def _(r, q): d = max(.7, q.left); L = ['D6', 'E6', 'G6', 'A6', 'B6', 'D7', 'E7', 'G7']; return lay_(d + .7, *[(d * (j + .6 * r.random()) / 9, bell_(L[min(7, max(0, j - 1 + r.integers(0, 2)))], .5, .7, r), .6 * (1 - .05 * j)) for j in range(9)], *[(d * r.random(), bub(r.uniform(900, 1500), r.uniform(1900, 3000), .03, 1.2), .25) for _ in range(5)])
@w('vest:roll roll', -21.5, 'unroll')
def _(r, q):
    d = max(.7, q.left - .1); t = T_(d); u = t / d; f = 12 * (1 - u) + 4; k = (.16 + .84 * np.maximum(0, np.sin(TAU * np.cumsum(f) / SR)) ** 1.6); return lay_(d + .2, (0, (noise(S(d), r, -2.5, 120, 760) * .8 + rub(d, r, 1000, .9, (10, 60)) * .5) * k * smooth(0, .05, t) * (1 - u) ** .5, 1.), (d - .06, hit(r, 120, .03, 1.3, .012, .1, 900), .7))   # 도르르르륵, 툭
# ---- 거제 야호
def bugle(r, pts, d, v=1.):
    """밝은 뿔나팔: pts=[(초, 음, 길이, 끝에서 흘러내리는 센트)]. 혀로 한 음씩 떼고, 세게 불수록 밝다"""
    o = np.zeros(S(d))
    for a, n, L, *fall in pts:
        m = S(L); t = np.arange(m) / SR; c = -70 * np.exp(-t / .018) + 13 * np.sin(TAU * 5.6 * t) * smooth(.20, .45, t) - (fall[0] if fall else 0) * smooth(L - .20, L, t) ** 1.5; f = hz(n) * 2 ** (c / 1200); y = mono(saws(f, r, 2, 5., (5.2, 3), 7, .2)); e = smooth(0, .014, t) * (1 - smooth(max(L - (.13 if L > .3 else .03), 0), L, t)) * (1 - .25 * smooth(.03, .15, t)) * (1 + .06 * lfo(m, r, 5, 24, .3, -1, 1)); b = 620 + 3600 * e * (1 - .30 * smooth(0, .6, t)) + 1500 * np.exp(-t / .02)
        z = svf(y, b, .8, 'lp') + .60 * svf(y, 1180, 2.0) + .34 * svf(y, 2380, 2.4) + .12 * svf(y, 3600, 2.5); z = np.tanh((z + noise(m, r, 0, 900, 7000) * (.04 + .16 * np.exp(-t / .012))) * e * 1.3); i = S(a); k = min(m, len(o) - i); o[i:i + k] += z[:k]
    return fx(o, ('hp', 230, .7), ('pk', 520, 1.2, 2.5)) * v
def geoje(r, d=1.9, parts=False):
    """거-제-야-호: 짧게 둘, 길게 둘. 메아리는 '야-호' 만 .36초와 .74초에 작게 (deck/src/pages/p06.js 의 FAR 와 같다)"""
    y = bugle(r, [(0, 'G4', .082), (.092, 'G4', .082), (.186, 'B4', .27), (.465, 'D5', .72, 170)], d); E = [(t, fx(bugle(r, [(0, 'B4', .26), (.27, 'D5', .62, 170)], 1.1), ('lp', lp, .7), ('hp', 260, .7)) * g) for t, g, lp in ((.36, .34, 2600), (.74, .17, 1500))]
    return (y, E) if parts else lay_(d + .3, (0, y, 1.), *[(t, e, 1.) for t, e in E])
@w('yaho', -15.5, 'horn call')
def _(r, q):
    if q.i == 0: return geoje(r)
    q.db = -4.; return bugle(r, [(0, 'B4', .18), (.17, 'D5', .50)], .8)
@w('echo', -29)
def _(r, q):
    if q.has('yaho', -1.2): return None                           # 메아리는 외침 안에 이미 있다
    return fx(bugle(r, [(0, 'B4', .19), (.19, 'D5', .5)], .9), ('lp', 2000, .7))
@w('spin', -21, 'twirl turn')
def _(r, q): d = min(.75, q.gap); t = T_(d); ph = 2.6 * (t / d) ** 1.4; am = .35 + .65 * (.5 - .5 * np.cos(TAU * ph)) ** 1.3; return edge(lay_(d + .15, (0, rub(d, r, 700 + 1500 * (t / d), 1., (10, 40), .3) * am * hump(d, .7, .8), 1.), (0, scat(d, r, 9, lambda r: ting(r, r.uniform(3600, 5400), .5, .2)), .12)), .01, .04)
@w('hit', -17.5, 'accent tada')
def _(r, q): q.db = -2. * q.i; return lay_(1.0, (0, air(.13, r, 500, 3200, 2600, 1.1, .92, 1.6), .7), (.12, slap(r, .05, 900, 9000, .006), 1.), (.12, hit(r, 128, .03, 1.8), .8), *[(.125 + .02 * j, bell_(n, .5, .7, r), .32) for j, n in enumerate(('A5', 'D6', 'A6'))]), .12   # 짠!
# ---- 유월
@w('goal:kick', -14)
def _(r, q): return lay_(.5, (0, hit(r, 92, .045, 2.6, .014, .5), 1.1), (0, slap(r, .03, 700, 5500, .005), 1.2), (.01, air(.42, r, 1700, 1500, 600, 1.2, .1, 1.3), .35))   # 뻥
@w('quit:kick kick', -13.5, 'smash')
def _(r, q): return lay_(1.0, (0, hit(r, 66, .08, 2.2, .02, .7), 1.1), (0, bars_(r, [148, 231, 356, 540, 865, 1420], [.20, .17, .13, .1, .07, .04], [1, 1, .8, .6, .45, .3]), .6), (0, slap(r, .05, 500, 6000, .007), .9), (.02, bars_(r, [1500, 2450, 3900], [.12, .08, .05]), .16), (.17, hit(r, 88, .05), .55), (.17, bars_(r, [190, 300, 470, 780], .10), .3))   # 쾅, 문이 벽에 부딪는다
@w('net', -17)
def _(r, q): t = T_(.55); return lay_(.7, (0, svf(nz(.55, r, .5, 900, 12000), 2600 + 2200 * np.exp(-t / .06), .8) * np.exp(-t / .085) * (.65 + .35 * np.sin(TAU * (30 * t - 20 * t * t))), 1.), (0, hit(r, 124, .03), .6), (.12, rub(.4, r, 1700, .9, (9, 28)) * hump(.4, .2), .3))   # 철썩, 출렁
@w('plop', -19, 'splat')
def _(r, q): return lay_(.6, (0, slap(r, .07, 180, 1700, .014), 1.1), (0, hit(r, 150, .025, 1.2), .6), (.015, svf(nz(.12, r, -1, 200, 5000), np.linspace(420, 1500, S(.12)), 3.) * hump(.12, .3), .6), *[(.08 + .09 * j + .03 * r.random(), bub(r.uniform(700, 1200), r.uniform(1500, 2500), .022, 1.2), .28) for j in range(4)])   # 철퍽
def clap(r, v=1.): return lay_(.22, *[(a, slap(r, .012, 850, 3600, .0026), g) for a, g in ((0, .5), (.009, .6), (.019, .7))], (.027, slap(r, .15, 700, 4200, .016), 1.)) * v
RIFF = ['D5', 'E5', 'G5', 'A5', 'B5', 'A5', 'G5', 'B5']
@w('beat', -17.5, 'clap step_dance')
def _(r, q): return lay_(.55, (0, clap(r), .8), (0, short((kung if q.i % 2 == 0 else deok)(.8, r), .07), .55), (.012, pizz(RIFF[q.i % 8], .9, r, .16), .8))    # 착: 손뼉 + 장구 + 가야금 한 음씩
@w('para:hit', -15.5)
def _(r, q): return lay_(1.1, (0, clap(r, 1.2), .9), (0, buk(.9, r), .5), (0, kkwaeng(.8, r, .35, .6), .22), *[(.012 * j, pluck(n, 1., .9, 'gaya', r=r), .6) for j, n in enumerate(('D4', 'A4', 'D5', 'D6'))])
@w('drop', -21, 'fall_off')
def _(r, q): return lay_(.4, (0, hit(r, 150, .024, 1.4, .012, .3, 1800), 1.), (0, slap(r, .03, 400, 3200, .006), .6), (.10, hit(r, 165, .014), .25))   # 툭
@w('para:drop rod', -22)
def _(r, q): return lay_(.6, *[(a, bars_(r, np.array([735, 1340, 2215, 3480]) * p, [.06, .045, .03, .02], [1, .7, .45, .25]), g) for a, g, p in ((0, 1., 1.), (.115, .6, 1.05), (.19, .4, .96), (.24, .25, 1.02))])   # 달그락
OUTS = ['B5', 'A5', 'G5', 'D5', 'B4']
@w('out', -25.5, 'extinguish off')
def _(r, q): t = T_(.7); f = hz(OUTS[min(q.i, 4)]); y = np.sin(TAU * np.cumsum(f * 2 ** (-.10 * smooth(0, .5, t))) / SR) * np.exp(-t / .17) * smooth(0, .004, t); return lay_(.8, (0, air(.20, r, 900, 500, 180, .8, .12, 1.4, -1.5), 1.), (.01, y, .22))   # 푸, 꺼진다
@w('flicker', -29.5, 'flutter waver')
def _(r, q): d = q.gap; t = T_(d); k = .3 + .7 * lfo(S(d), r, 7, 22, .1); return edge(lay_(d, (0, noise(S(d), r, -2.5, 120, 2600) * k, 1.), (0, np.sin(TAU * hz('D5') * t) * k ** 2, .25)), .03, .03)
# ---- 물
@w('water', -26, 'wash ripple')
def _(r, q): d = min(1.6, q.left); t = T_(d); k = .35 + .65 * (.5 + .5 * np.sin(TAU * 1.9 * t - 1)) ** 1.5; return edge(lay_(d + .1, (0, svf(nz(d, r, -1.5, 200, 7000), 560 + 700 * k, 1.1) * k, 1.), *[(d * r.random(), bub(r.uniform(380, 900), r.uniform(900, 2100), r.uniform(.025, .06), 1.3), r.uniform(.1, .32)) for _ in range(16)]), .05, .25)
@w('splash', -21, 'dip')
def _(r, q): return lay_(.8, (0, svf(nz(.3, r, 0, 500, 11000), 2600 - 1300 * T_(.3) / .3, .7) * ad(np.ones(S(.3)), .006, .055), 1.), (0, hit(r, 170, .02, 1.2), .3), *[(.03 + .4 * r.random() ** 1.5, bub(r.uniform(450, 1100), r.uniform(1100, 2700), r.uniform(.02, .045), 1.3), r.uniform(.12, .4)) for _ in range(11)])
@w('rain', -24, 'shower pour')
def _(r, q): d = q.left + .3; t = T_(d); return edge(lay_(d, (0, nz(d, r, 0, 900, 11000) * smooth(0, .8, t), .35), *[(d * r.random() ** .7, bub(r.uniform(700, 1500), r.uniform(1700, 3800), .018, 1.2), r.uniform(.15, .6)) for _ in range(int(60 * d))]), .03, .35)
@w('drip', -24, 'raindrop droplet')
def _(r, q): return lay_(.35, (0, bub(620, 1750, .035, 1.2), 1.), (0, slap(r, .004, 1500, 9000, .001), .3), (.07, bub(900, 2100, .022, 1.2), .25))
@w('thunder', -19)
def _(r, q): return mono(boom(r, 40, .7, 1.8, 1.6, .2, .4)) * smooth(0, .05, T_(1.8))
# ---- 사직
@w('quit:thud', -15.5)
def _(r, q): return lay_(.7, (0, hit(r, 64, .06, 1.8, .018, .4), 1.), (0, slap(r, .05, 250, 2600, .010), .9), (.03, mono(paper(.3, r, .8, 130)), .35), (.06, rub(.35, r, 3200, .8, (14, 50)) * hump(.35, .15), .25))   # 서류 더미가 쿵
@w('gotgam:thud sit', -18.5, 'flop slump')
def _(r, q): return lay_(.8, (0, hit(r, 84, .055, 1.5, .016, .15, 900), 1.), (.05, hit(r, 120, .03, 1.3, .01, .1, 900), .5), (0, rub(.3, r, 800, .9, (12, 50), .6, -1) * np.exp(-T_(.3) / .08), .6), (.24, hush_(.45, r, 'eo') * hump(.45, .2, 1.4), .35))   # 털썩, 에휴
@w('slam', -14.5, 'smack')
def _(r, q): return lay_(.6, (0, slap(r, .04, 700, 9000, .0045), 1.3), (0, hit(r, 118, .03, 1.8), .9), (0, bars_(r, [182, 311, 523, 884, 1500], [.12, .1, .07, .05, .03]), .45), (.05, bars_(r, [2900, 4600], .03), .10), (.10, bars_(r, [2700, 4400], .025), .06))   # 탁!
@w('whirl', -21, 'lasso swirl')
def _(r, q): d = q.gap + .05; k = max(3, int(d / .11)); a = np.linspace(0, 1, k + 1)[:-1] ** .85 * d; return lay_(d + .15, *[(x, air(.17, r, 480 + 60 * j, 1500 + 260 * j, 520, 1.6, .5, 1.5), .75 + .05 * j) for j, x in enumerate(a)])   # 휭휭휭휭
@w('gotgam:whirl', -23)
def _(r, q):                                                     # 해와 달이 몇 바퀴: 태엽이 휘리릭, 낮마다 새, 밤마다 귀뚜라미
    d = q.gap; t = T_(d); o = [(0, air(d, r, 500, 1500, 500, 1.2, .5, 1.2), .13)]; a = 0.
    while a < d: x = a / d; o.append((a, click(r, 1.05 + .3 * math.sin(np.pi * x), 1., .2), .45 * math.sin(np.pi * min(1, x + .06)) ** .5)); a += .016 + .055 * abs(2 * x - 1) ** 2
    for j in range(3):
        b = d * (j + .25) / 3; f = r.uniform(2900, 3500); [o.append((b + .055 * k, np.sin(TAU * np.cumsum(f * (1.12 - .25 * T_(.04) / .04)) / SR) * hump(.04, .3, 1.), .42)) for k in range(3)]
        c = d * (j + .72) / 3; m = T_(.18); o.append((c, np.sin(TAU * 4350 * m) * (np.sin(TAU * 26 * m) > 0) * hump(.18, .5, .6), .26))
    return edge(lay_(d + .05, *o), .01, .04)
@w('throw', -20.5, 'fling')
def _(r, q): return lay_(.5, (0, air(.34, r, 700, 3000, 600, 1.3, .28, 1.4), 1.), (.36, bars_(r, [2300, 3900, 5600], .04), .16), (.42, bars_(r, [2100, 3700, 5200], .03), .10))
@w('dance', -18.5)
def _(r, q): d = max(.8, q.left); o = []; [o.append((a, x(r), g)) for a, x, g in ((0, lambda r: kkwaeng(.8, r, .22, .3), .5), (.23, lambda r: kkwaeng(.6, r, .12, .2), .3), (.345, lambda r: kkwaeng(.7, r, .14, .2), .4), (.46, lambda r: kkwaeng(.8, r, .22, .3), .5), (.69, lambda r: kkwaeng(.6, r, .12, .2), .3), (.805, lambda r: kkwaeng(.7, r, .14, .2), .4)) if a < d]; [o.append((a, lay_(.12, (0, hit(r, 112, .02), 1.), (0, slap(r, .02, 700, 3500, .004), .5)), .55)) for a in np.arange(0, d, .23)]; return lay_(d + .25, *o)   # 갱 개갱, 발 구르기
@w('pose', -16.5, 'finish')
def _(r, q): return lay_(.9, (0, kkwaeng(1., r, .5, .8), .5), (0, hit(r, 84, .05), .9), (0, slap(r, .03, 700, 5000, .005), .5), (.01, air(.2, r, 1500, 2300, 700, 1.1, .2), .3))
@w('scratch', -25.5, 'itch')
def _(r, q): return lay_(.45, *[(.11 * j, rub(.085, r, (2100, 1700)[j % 2], .9, (60, 240), .6) * hump(.085, .4, .8), 1. - .15 * j) for j in range(3)])   # 벅벅벅
@w('run', -21, 'dash_feet sprint chase')
def _(r, q):
    d = min(x for x in (q.till('run'), q.till('pop'), q.till('burst'), q.left) if x); t = T_(d); wheels = squeal(d, r, 26 + 5 * np.sin(TAU * 1.1 * t), [(310, 1.), (720, .7), (1500, .35)], 2.5, .8) if q.scene == 'rest' else np.zeros(S(d)); return edge(lay_(d + .05, (0, wheels, .20), *[(a + r.normal(0, .005), lay_(.09, (0, hit(r, (128, 146)[j % 2], .015), 1.), (0, slap(r, .02, 800, 4600, .004), .6)), (1., .8)[j % 2]) for j, a in enumerate(np.arange(0, d - .03, .118))]), .004, .03)   # 다다다다 + 바퀴 드르르르
# ---- 동전
def won(r): f = r.choice([4650, 5320, 6180]) * r.uniform(.985, 1.015); return modes(.34, f * np.array([1, 1.006, 1.62, 2.31]), [.26, .22, .12, .07], [1., .6, .5, .3], r, .0002)
@w('coin', -26, 'cash')
def _(r, q): return lay_(.4, (0, won(r), .8), (0, hit(r, 255, .010, 1.2, .006, .2, 1800), .8), (0, slap(r, .004, 2500, 12000, .0008), .4))
@w('coins', -21, 'jackpot pile_of_coins')
def _(r, q): d = .30; return lay_(.8, *[(d * (i + r.random()) / 24, won(r), r.uniform(.25, .7)) for i in range(24)], (0, rub(.42, r, 4200, .8, (30, 120), .6) * hump(.42, .4), .35))
@w('coins:burst coins:fountain fountain', -19)
def _(r, q): d = max(.8, min(1.6, q.gap)); return lay_(d + .4, *[(d * i / 70 + .02 * r.random(), won(r), r.uniform(.2, .6)) for i in range(70)], (0, air(d, r, 400, 1900, 1500, 1., .3, 1.), .3))
@w('suck vacuum', -19, 'coins:suck')
def _(r, q): d = min(.7, max(.35, q.gap)); return mono(suck(d, r, 400, 4200, 1., 3.4, -.5))
@w('hush quiet', -36, 'pause wait still')
def _(r, q): return hush_(.32, r, 'u') * hump(.32, .6, 1.4)     # 멈춘다: 숨 하나
@w('zip', -24.5, 'zipper')
def _(r, q): d = min(.30, max(.2, q.gap)); u = T_(d) / d; return edge(rub(d, r, 2400 * 2.1 ** u, 2., (70, 220), .75, .5) * (.5 + .5 * u), .004, .02)
@w('slide', -25, 'push drag')
def _(r, q): d = .38; return rub(d, r, 760 + 260 * T_(d) / d, 1., (20, 110), .6, -1.) * hump(d, .4, .9)
@w('tiptoe', -25.5, 'sneak creep')
def _(r, q): L = ['D3', 'A3', 'E3', 'B3']; return lay_(.75, *[(.17 * j, pizz(L[j], .75, r, .10), .9) for j in range(3)], *[(.17 * j, lay_(.06, (0, hit(r, 190, .010, 1.1, .006, .1, 900), 1.)), .30) for j in range(3)])   # 살금 살금
@w('creak', -25, 'door_open hinge')
def _(r, q): d = min(.55, q.gap + .15); u = T_(d) / d; return squeal(d, r, 62 + 78 * u ** 1.4 + 10 * np.sin(TAU * 3 * u), [(610, 1.), (1130, .8), (2080, .45), (3300, .2)], 13., .45, 1 + .10 * u) * hump(d, .6, .8)   # 끼이익
@w('touch', -24, 'gentle')
def _(r, q): return lay_(1.9, (0, hit(r, 176, .018, 1.1, .008, .08, 900), .5), (.02, pluck('A4', 1.8, .55, 'gaya', r=r), .7), (.10, pluck('D5', 1.7, .5, 'gaya', r=r), .6))   # 작은 손이 얹힌다
# ---- 곶감
@w('tick', -28, 'tock')
def _(r, q): y, k = tick(dice('small tick'), 1., False); return lay_(.1, (0, y[k - S(.001):], 1.), (0, click(r, 1.5, 1., .3), .5))
@w('ding', -20.5, 'message bell notify chime')
def _(r, q): return lay_(1.3, (0, bell_('E6', .8, 1.1, r, .0006), 1.), (0, bell_('B6', .4, .8, r), .35), (0, slap(r, .004, 3000, 12000, .001), .15))   # 띵
# ---- 로봇과 바나나
@w('boing', -21.5, 'spring')
def _(r, q): d = .40; t = T_(d); f = 118 * 2 ** (.55 * np.exp(-t / .05)) * (1 + .10 * np.sin(TAU * 13 * t) * np.exp(-t / .16)); y = squeal(d, r, f, [(420, 1.), (860, .8), (1500, .5), (2500, .25)], 5., .05, 1 + .35 * np.sin(TAU * 13 * t) * np.exp(-t / .16)); return lay_(d, (0, y * np.exp(-t / .13), 1.), (0, hit(r, 145, .02), .3))   # 띠요옹(자 튕기기)
@w('beep', -27, 'robot blip')
def _(r, q): one = lambda f: (lambda t: fx(np.tanh(2.2 * np.sin(TAU * f * t)), ('hp', 700, .8), ('pk', 1900, 2., 6), ('lp', 3800, .7)) * smooth(0, .003, t) * (1 - smooth(.05, .062, t)))(T_(.065)); return lay_(.22, (0, one(980), .8), (.09, one(740), .8))   # 삐빅(안 돼)
@w('dash', -22.5, 'scoot')
def _(r, q): d = q.gap; u = T_(d) / d; return edge(lay_(d + .05, (0, squeal(d, r, 95 * 2.6 ** u, [(520, 1.), (1250, .6), (2600, .3)], 3., .2, 1 + .3 * u) * .8, 1.), *[(a, hit(r, 230, .008, 1.1, .005, .3), .35) for a in np.arange(0, d, .048)]), .005, .02)   # 쪼르르
@w('banana:grab', -18.5)
def _(r, q): return lay_(.5, (0, bars_(r, [1240, 2130, 3380, 5200], [.07, .05, .035, .02]), .5), (.004, hit(r, 165, .025), .9), (.055, bars_(r, [980, 1720, 2600], .05), .35), (.07, squeal(.12, r, np.linspace(140, 90, S(.12)), [(600, 1.), (1300, .5)], 4., .2) * hump(.12, .2), .18))   # 철컥
@w('tug', -22, 'yank')
def _(r, q): d = .30; u = T_(d) / d; return lay_(.42, (0, squeal(d, r, (165 + 18 * q.i) * (1 + .5 * np.sin(np.pi * u) ** .8), [(560, 1.), (1180, .7), (2350, .35)], 5., .18, 1.) * hump(d, .45, .8), 1.), (.05, squeal(.2, r, np.linspace(420, 640, S(.2)), [(1500, 1.), (2700, .5)], 9., .5) * hump(.2, .5), .16))   # 끼잉
# ---- 포수
@w('toss', -20.5)
def _(r, q): return lay_(.95, (0, air(.34, r, 500, 1900, 500, 1.2, .4, 1.6), .9), *[(a, lay_(.3, (0, bars_(r, np.array([1180, 2290, 3710, 5150]) * p, [.16, .12, .08, .05]), .6), (0, hit(r, 170, .02), .6)), g) for a, g, p in ((.36, .8, 1.), (.50, .45, 1.06), (.59, .25, .97))])   # 휙, 텅그랑
@w('knees', -17, 'kneel')
def _(r, q): return lay_(.6, (0, hit(r, 78, .05, 1.6, .016, .3, 1300), 1.), (.055, hit(r, 90, .045, 1.5, .014, .3, 1300), .8), (.01, scat(.25, r, 18, lambda r: slap(r, .010, 700, 5200, .0022), 2.), .35))
@w('pile', -16, 'tackle')
def _(r, q): d = .42; return lay_(1.1, *[(d * (j + .7 * r.random()) / 7, lay_(.3, (0, hit(r, r.uniform(68, 110), .045, 1.5, .014, .25, 1200), 1.), (0, rub(.16, r, 900, .8, (15, 60)) * hump(.16, .15), .4)), .62) for j in range(7)], (.05, folk(.95, r, 9, rise=.10, fall=.5, up=1.25, vowel='o'), .8))
@w('heave', -17.5, 'lift')
def _(r, q): return lay_(.7, (0, folk(.42, r, 9, rise=.03, fall=.22, up=1.5, vowel='eo'), 1.), (.03, air(.36, r, 350, 1700, 900, 1., .7, 1.5), .35), (.30, hit(r, 100, .03), .3))   # 영차
# ---- 교문
@w('siren', -26)
def _(r, q): one = lambda f, d: (lambda t: fx(mono(saws(f * (1 - .018 * t / d), r, 2, 5, (5, 2), 4, .1)), ('hp', 500, .8), ('pk', 1300, 1.6, 6), ('lp', 3200, .7)) * smooth(0, .012, t) * (1 - smooth(d - .02, d, t)))(T_(d)); return lay_(.62, (0, one(np.full(S(.20), 760.), .20), .9), (.21, one(np.full(S(.24), 570.), .24), .8))   # 삐뽀(멀리, 짧게)
@w('skid', -19.5, 'drift')
def _(r, q): d = min(.42, q.gap + .08); u = T_(d) / d; y = squeal(d, r, 150 - 40 * u, [(760, 1.), (1130, .9), (1510, .6), (2300, .3)], 16., .5, 1 + .05 * np.sin(TAU * 11 * u) - .06 * u); return lay_(d + .15, (0, y * hump(d, .35, .7), 1.), (0, rub(d, r, 1900, .8, (30, 120)) * hump(d, .3), .35), (d - .02, hit(r, 96, .04), .5))   # 끼익
@w('leap', -21.5, 'vault')
def _(r, q): return lay_(.45, (0, slap(r, .02, 600, 3500, .005), .5), (.01, air(.30, r, 480, 2200, 900, 1.2, .55, 1.5), 1.), (.03, rub(.22, r, 1500, .9, (15, 50)) * hump(.22), .2))
@w('step footstep', -19.5, 'steps foot')
def _(r, q): return lay_(.22, (0, hit(r, (126, 142)[q.i % 2], .018), 1.), (0, slap(r, .03, 800, 5200, .005), .8), (.03, bars_(r, [3100, 4700], .03), .08))
@w('clang shut', -14, 'gate_close lock')
def _(r, q): return lay_(1.5, (0, bars_(r, [1500, 2520, 4100], .05), .35), (.045, hit(r, 70, .07, 1.8, .02, .4), 1.), (.045, bars_(r, [172, 293, 419, 663, 944, 1412, 2231, 3390], [1.2, 1.05, .9, .7, .5, .36, .24, .15], [.8, 1, 1, .8, .7, .5, .35, .22]), .42)), .045   # 철컹
# ---- 토스트
@w('sizzle', -27, 'fry')
def _(r, q): d = max(1., q.left - .2); return edge(lay_(d, (0, nz(d, r, 1, 2500, 13000) * (.6 + .4 * lfo(S(d), r, 5, 40, .2)), .5), (0, mono(crackle(S(d), r, 70, .5, False)), 1.4)), .06, .3)
@w('flip', -19, 'turn_over')
def _(r, q): return lay_(.3, (0, bars_(r, [2060, 3480, 5400], [.05, .035, .02]), .4), (.01, air(.10, r, 900, 2400, 900, 1.2), .4), (.075, slap(r, .04, 260, 2400, .009), 1.), (.075, hit(r, 165, .02), .6))   # 착, 타닥
@w('squirt', -21.5, 'squeeze_sauce')
def _(r, q): d = .30; u = T_(d) / d; return edge(rub(d, r, 700 + 900 * u, 2.6, (28, 120), .75, 0) * (.6 + .4 * np.sin(TAU * 17 * T_(d))) + squeal(d, r, 60 + 90 * u, [(700, 1.), (1500, .5)], 4., .8) * .22, .01, .04)
@w('fold', -21, 'close')
def _(r, q): return lay_(.3, (0, air(.12, r, 500, 1500, 700), .5), (.09, slap(r, .05, 250, 2200, .010), 1.), (.09, hit(r, 150, .02), .5))
@w('wrap', -21.5, 'rustle paper crumple')
def _(r, q): return lay_(.5, *[(.30 * r.random(), slap(r, .02, 1800, 10000, r.uniform(.001, .005)), r.uniform(.2, .9)) for _ in range(34)], (0, rub(.32, r, 3400, .8, (18, 90), .8) * hump(.32), .5))
@w('plate dish', -23, 'stack')
def _(r, q): p = 1 + .045 * q.i; q.db = .25 * q.i; return lay_(.4, (0, bars_(r, np.array([1160, 2440, 3980, 5870]) * p, [.16, .12, .08, .05], [1, .8, .5, .3], j=.006), .6), (0, slap(r, .006, 2000, 11000, .0012), .5), (.018, bars_(r, np.array([1230, 2590, 4150]) * p, [.09, .07, .05]), .22))   # 달그락, 달그락
@w('thumb', -18.5, 'thumbs_up')
def _(r, q): return lay_(1.1, (0, air(.12, r, 500, 2400, 1900, 1.1, .9), .5), (.11, clap(r), .5), (.11, bell_('D6', .8, .9, r), .5), (.15, bell_('A6', .6, .8, r), .35)), .11
@w('toast:paper', -29.5)
def _(r, q): return lay_(.2, (0, slap(r, .010, 1500, 9000, .0018), .8), (0, hit(r, 380 + 25 * (q.i % 3), .008, 1.1, .005, .2), .6), (.012, rub(.07, r, 3600, 1., (40, 160), .8) * np.exp(-T_(.07) / .02), .5))   # 주문 쪽지가 톡
@w('toast:drop', -21.5)
def _(r, q): return lay_(.6, (0, hit(r, 170 + 9 * q.i, .022, 1.3, .010, .25, 1800), 1.), (0, slap(r, .05, 260, 2400, .009), .7), (.015, nz(.5, r, 1, 2500, 13000) * np.exp(-T_(.5) / .13), .22), (.015, mono(crackle(S(.5), r, 120, .5, False, env=np.exp(-T_(.5) / .12))), .8))   # 폭, 치익
@w('toast:bite', -20)
def _(r, q): return lay_(.6, (0, mono(crunch(r, 1., .22, 4, 1.3)), 1.), (.10, mono(crunch(r, .6, .18, 3, .8)), .5), (.02, hit(r, 230, .012), .25))   # 와삭
# ---- 잘못 들어온 동전(3장)
@w('coins:coin', -21.5)
def _(r, q): return lay_(.6, (0, bub(420, 1300, .05, 1.2), .35), (.03, won(r), 1.), (.03, bell_('B6', .4, .5, r), .3), (.21, won(r), .30))   # 뾱, 팅
@w('coins:fountain', -18.5)
def _(r, q):
    d = max(.8, q.till('suck') or q.gap); k = int(75 * d); return lay_(d + .25, *[(d * ((i + r.random()) / k) ** .8, won(r), r.uniform(.2, .6)) for i in range(k)], (0, air(.7, r, 350, 1900, 900, 1., .35, 1.2), .35), (0, rub(d, r, 4300, .8, (25, 110), .7) * hump(d, .4, .6), .40))   # 촤르르르, 목까지
@w('coins:cheer', -21)
def _(r, q): return folk(.75, r, 2, rise=.05, fall=.45, up=1.3)
@w('coins:suck', -17.5)
def _(r, q):                                                     # 모두 빨려 들어간다: 쟁그랑이 거꾸로, 점점 높게, 뚝
    d = max(.35, q.gap - .03); y = lay_(d, *[(d * r.random() ** 1.6, won(r), r.uniform(.3, .7)) for i in range(34)])[::-1]; u = T_(d) / d; return edge(lay_(d, (0, y * (.3 + .7 * u), .8), (0, air(d, r, 420, 3800, 4200, 1.1, .96, 1.6, -.5), 1.)), .01, .004)
@w('plink', -23.5, 'plunk last_coin')
def _(r, q): return lay_(.8, (0, won(r), .9), (0, slap(r, .004, 2500, 12000, .0008), .3), (.17, pizz('A3', .7, r, .10), .6), (.33, pizz('E3', .7, r, .14), .6))   # 팅. ...띠융
# ---- 열나는 선수(7장)
@w('shiver tremble', -26, 'chatter cold')
def _(r, q):                                                     # 덜덜덜: 이 부딪는 소리와 떨리는 숨
    d = max(.4, min(1.4, q.gap)); a, o = 0., []
    while a < d - .03: o.append((a, lay_(.03, (0, bars_(r, [1450, 2600, 4100], .012), .8), (0, hit(r, 420, .005, 1.1, .004, .2), .4)), r.uniform(.4, 1.))); a += r.uniform(.055, .085) + (.10 if r.random() < .12 else 0)
    t = T_(d); return edge(lay_(d + .05, *o, (0, hush_(d, r, 'eo') * (.4 + .6 * np.sin(TAU * 8.5 * t) ** 2) * hump(d, .5, .5), .55)), .02, .05)
@w('goal:pop', -18.5)
def _(r, q): return lay_(.7, (0, bub(230, 1050, .05, 1.5), 1.), (0, slap(r, .02, 300, 3500, .004), .8), (.03, svf(nz(.55, r, 1, 1500, 12000), 4200 * 2 ** (-1.1 * T_(.55) / .55), .8) * ad(np.ones(S(.55)), .02, .13), .40))   # 뽕, 푸쉬(열이 싹)
# ---- 하프타임(8장): 북은 박에, 노는 엇박에
@w('half:beat', -16.5)
def _(r, q): return lay_(.8, (0, buk(1., r), .9), (0, short(kung(.9, r), .10), .5), (0, kkwaeng(.6, r, .16, .25), .16), *[(abs(r.normal(0, .007)), hit(r, r.uniform(78, 118), .028, 1.6, .012, .4, 2400), .26) for _ in range(5)])
@w('half:row', -18)
def _(r, q): return lay_(.6, (0, short(deok(.9, r), .08), .6), (0, folk(.30, r, 26, rise=.02, fall=.16, up=1.05, vowel='eo'), .8), (.02, air(.34, r, 380, 1300, 420, 1., .35, 1.5), .5))   # 영차
@w('half:hit', -15)
def _(r, q): return lay_(1.6, (0, keunbuk(1., r), .8), (0, kkwaeng(1., r, .8, 1.), .32), (0, jing(.7, r, 1.5), .30), (0, slap(r, .04, 600, 7000, .006), .5))
@w('crowd', -16.5, 'roar ovation')
def _(r, q): d = q.left + .75; return folk(max(1., d), r, 40, rise=.16, fall=.75, up=1.3)
# ---- 동전 봉지와 피자(11장): 조용한 장면. 다 작고 부드럽게
def bag(r, k=16, d=.30, v=1.): return lay_(d + .35, *[(d * r.random() ** 1.1, svf(won(r), 5200., .6, 'lp'), r.uniform(.25, .7)) for _ in range(k)], (0, rub(d + .1, r, 3000, .8, (30, 140), .8) * hump(d + .1, .35), .25), (.02, hit(r, 175, .018, 1.2, .008, .15, 1200), .30)) * v   # 비닐 속 동전 한 움큼
@w('coin:coins', -24.5)
def _(r, q): return bag(r, (18, 9, 12, 8)[min(q.i, 3)], (.22, .16, .26, .16)[min(q.i, 3)])
@w('coin:run', -22.5)
def _(r, q): d = max(.35, (q.till('thud') or q.gap) - .02); return feet(r, d, .145, 1.)
@w('coin:door door', -23, 'close_door shut_door')
def _(r, q): return lay_(.45, (0, squeal(.12, r, np.linspace(95, 70, S(.12)), [(640, 1.), (1240, .6)], 9., .4) * hump(.12, .4), .06), (.09, hit(r, 112, .035, 1.4, .012, .15, 1200), 1.), (.10, bars_(r, [860, 1730, 2900], [.05, .035, .02]), .18), (.135, bars_(r, [2100, 3600], .025), .10))   # 끼, 툭, 찰칵
@w('coin:ting', -25)
def _(r, q): return lay_(1.2, (0, won(r), .35), (.02, bell_('B6', .5, 1., r), .8), (.07, bell_('E7', .3, .8, r), .4))   # 반짝
@w('coin:coin', -26.5)
def _(r, q): return lay_(.4, (0, svf(won(r), 5600., .6, 'lp'), .8), (0, hit(r, 240, .010, 1.2, .006, .15, 1500), .5))
@w('coin:thud', -22.5)
def _(r, q): return lay_(.5, (0, hit(r, 120, .035, 1.3, .012, .12, 1100), 1.), (0, rub(.16, r, 1200, .8, (15, 60)) * np.exp(-T_(.16) / .05), .45), (.03, mono(paper(.18, r, .5, 150)), .2))   # 상자를 살며시
@w('coin:bow', -29)
def _(r, q): return rub(.34, r, 860, 1., (6, 28), .6, -1.5) * hump(.34, .4)
@w('coin:hug', -23.5)
def _(r, q): return lay_(1.7, (0, bag(r, 9, .14), .35), (0, rub(.34, r, 700, .9, (9, 40), .6, -1.5) * hump(.34, .3, 1.4), .7), (.12, mono(bowed('D4', 1.5, 'viola', .45, r, 6, .45, .9)), .5), (.12, mono(bowed('A4', 1.5, 'violin', .32, r, 6, .5, .9)), .3))   # 봉지를 꼭 안는다
# ---- 앞으로 생길 장면을 위해
@w('steam', -31, 'boil simmer')
def _(r, q): d = min(1.2, max(.5, q.gap)); return lay_(d, (0, nz(d, r, 0, 1500, 9000) * hump(d, .3, 1.), .4), *[(d * r.random(), bub(r.uniform(200, 420), r.uniform(500, 900), .04), .4) for _ in range(9)])
@w('scoop ladle', -22.5, 'serve pour_soup')
def _(r, q): return lay_(.8, (0, bars_(r, [1420, 2980, 4600], [.2, .14, .08]), .25), (.10, svf(nz(.45, r, -1, 200, 6000), np.linspace(520, 1250, S(.45)), 2.) * hump(.45, .4, 1.), .8), *[(.12 + .35 * r.random(), bub(r.uniform(350, 700), r.uniform(800, 1600), .035), .35) for _ in range(9)])
@w('set put place', -20.5, 'bowl cup down')
def _(r, q): return lay_(.6, (0, hit(r, 150, .025), .8), (0, bars_(r, [920, 2010, 3420, 5100], [.22, .16, .1, .06], [1, .7, .4, .25]), .45))
@w('fan umbrella', -17.5, 'parasol open')
def _(r, q): p = 1 + .05 * q.i; return lay_(.5, (0, bars_(r, np.array([1900, 3100]) * p, .03), .3), (.02, hit(r, 120 * p, .035, 1.8), 1.), (.02, slap(r, .06, 300, 5000, .012), .9), (.03, rub(.2, r, 1800, .8, (20, 60)) * hump(.2, .15), .3))   # 펑
@w('flag', -21, 'banner')
def _(r, q): d = min(1.6, max(.6, q.gap)); t = T_(d); k = np.maximum(0, np.sin(TAU * np.cumsum(7.5 + 2 * lfo(S(d), r, 1, 5)) / SR)) ** 3; return edge(rub(d, r, 900, .8, (20, 80), .5) * (.15 + .85 * k) + noise(S(d), r, -4, 40, 260) * k * .6, .04, .1)   # 펄럭
@w('fire:burst boom firework bang', -14.5, 'explosion')
def _(r, q): return lay_(1.6, (0, hit(r, 50 + 5 * q.i, .14, 2., .03, .7), 1.1), (0, slap(r, .06, 300, 6000, .012), .7), (.10, mono(crackle(S(1.3), r, 150, .7, False, env=np.exp(-T_(1.3) / .35))), 1.8))
@w('whistle', -25, 'fuse')
def _(r, q): d = min(.8, max(.3, q.gap)); u = T_(d) / d; return edge(svf(nz(d, r, 0, 600, 8000), 900 + 1700 * u ** .7, 14.) * (1 - u) ** .5, .02, .05)
@w('ham:crash clatter tumble cans', -17, 'topple collapse')
def _(r, q): d = .75; return lay_(1.2, *[(d * (r.random() ** 1.2), lay_(.2, (0, bars_(r, np.array([640, 1180, 1990, 3150]) * r.uniform(.85, 1.2), [.10, .08, .05, .035]), .7), (0, hit(r, r.uniform(150, 230), .015), .7)), r.uniform(.3, .8)) for _ in range(17)])   # 와르르
@w('row oar', -19.5, 'paddle')
def _(r, q): return lay_(.8, (0, air(.45, r, 350, 1100, 400, 1., .4, 1.6), .7), (.10, svf(nz(.35, r, -1, 200, 6000), 900, 1.) * hump(.35, .3), .7), (0, folk(.4, r, 14, rise=.03, fall=.22, up=1.1, vowel='eo'), .7))
@w('heat', -31, 'cicada sun')
def _(r, q): d = min(1.6, max(.8, q.gap)); t = T_(d); return edge(svf(nz(d, r, 0, 2500, 12000), 5200., 5.) * (.55 + .45 * np.sin(TAU * 58 * t)) * (.6 + .4 * np.sin(TAU * 2.2 * t)), .2, .3)
@w('spray snow', -21, 'powder')
def _(r, q): return svf(nz(.6, r, 0, 700, 11000), 3200 * 2 ** (-1.2 * T_(.6) / .6), .8) * ad(np.ones(S(.6)), .015, .14)
@w('tap type', -27, 'key phone')
def _(r, q): return lay_(.08, (0, hit(r, 420, .006, 1.1, .004, .3), 1.), (0, slap(r, .006, 1500, 8000, .0012), .5))
@w('dujjonku:crack crack', -18.5, 'crunch bite crisp')
def _(r, q): return lay_(.6, (0, mono(crunch(r, 1., .34, 6, 1.2)), 1.), (0, hit(r, 210, .015), .3), (.03, mono(crunch(r, .7, .22, 3, .6)), .6))   # 바사삭
@w('thread', -26, 'strand')
def _(r, q): return lay_(.3, (0, slap(r, .008, 1800, 9000, .0014), 1.), (0, bub(900 - 180 * q.i, 420, .05, .8), .45), (.01, mono(crunch(r, .4, .10, 2, .2)), .35))   # 톡
@w('fall:crash', -14.5, 'wipeout')
def _(r, q): q.db = .8 * q.i; return lay_(1.0, (0, hit(r, 58, .09, 2., .02, .4, 1500), 1.), (.01, hit(r, 104, .04, 1.4, .014, .3, 1200), .5), (0, svf(nz(.8, r, 0, 500, 11000), 3600 * 2 ** (-1.6 * T_(.8) / .8), .7) * ad(np.ones(S(.8)), .02, .17), .62), (.06, mono(crunch(r, .8, .3, 4, .8)), .4))   # 쿵, 눈보라
@w('fall:rise', -24.5)
def _(r, q): return lay_(.9, *[(.07 * j + .02 * r.random(), rub(.06, r, 1500 + 260 * j, 2.2, (90, 260), .8) * hump(.06, .4, .8), .8) for j in range(4)], (.32, hush_(.34, r, 'eo') * np.linspace(.1, 1, S(.34)) ** 1.4 * (1 - smooth(.30, .34, T_(.34))), .8))   # 뽀드득, 흡
@w('fall:launch', -17.5)
def _(r, q): d = q.gap; return edge(lay_(d + .05, (0, svf(nz(.24, r, 0, 700, 12000), 3400., .8) * hump(.24, .35, 1.), .8), (.05, air(d - .05, r, 500, 2600, 900, 1.1, .5, 1.1), 1.), (.10, rub(d - .10, r, 1700, 2.4, (5, 11), .8) * hump(d - .10), .3)), .004, .06)   # 촤악, 난다
@w('fall:land', -16.5)
def _(r, q): return lay_(.8, (0, hit(r, 82, .05, 1.6, .016, .3, 1400), 1.), (0, svf(nz(.5, r, 0, 600, 11000), 2900 * 2 ** (-1.2 * T_(.5) / .5), .8) * ad(np.ones(S(.5)), .012, .10), .7))
@w('five:roll count numbers', -22.5, 'counter')
def _(r, q):                                                    # 숫자판이 주르륵 줄다가 느려져 멎는다
    d = q.till('ding') or q.gap; o, a, i = [], 0., 0
    while a < d - .02: x = a / d; p = 1.25 - .45 * x; o.append((a, lay_(.04, (0, slap(r, .012, 900, 5200, .0016), 1.), (0, hit(r, 430 * p, .008, 1.2, .005, .2), .8)), .55 + .45 * x)); a += .021 + .15 * x ** 3.2; i += 1
    return lay_(d + .05, *o)
@w('crown', -21.5, 'gold')
def _(r, q): return lay_(1.3, (0, hit(r, 240, .012), .3), *[(.045 * j, bell_(n, .7 - .08 * j, 1., r), .7) for j, n in enumerate(('A5', 'D6', 'E6', 'A6', 'D7'))])
@w('run:run', -21.5)
def _(r, q): return feet(r, (q.till('cheer') or q.left) - .15, .150, 1.)
def feet(r, d, step, v): d = max(.3, d); return edge(lay_(d + .1, *[(a + r.normal(0, .006), lay_(.10, (0, hit(r, (108, 124)[j % 2] * r.uniform(.96, 1.04), .017), 1.), (0, slap(r, .02, 600, 3800, .004), .5)), (1., .82)[j % 2] * v) for j, a in enumerate(np.arange(r.uniform(0, .05), d, step))]), .002, .04)
@w('join', -23.5, 'follow')
def _(r, q): d = (q.till('cheer') or q.left) - .15; return lay_(d + .1, (0, air(.24, r, 500, 1900, 600, 1.2, .5, 1.6), .5), (.10, feet(r, d - .10, r.uniform(.142, .168), 1.), .8))   # 깃발이 스치고, 한 사람 더 뛴다
@w('sun:pop', -18.5)
def _(r, q): p = 2 ** (q.i / 14); q.db = -.35 * q.i; return lay_(.45, (0, bars_(r, np.array([1900, 3100]) * p, .025), .22), (.016, hit(r, 124 * p, .030, 1.9), 1.), (.016, slap(r, .05, 320, 5200, .010), .9), (.03, rub(.16, r, 1800 * p, .8, (20, 60)) * hump(.16, .15), .25)), .016   # 펑, 펑, 펑
@w('cicada', -30.5)
def _(r, q): d = max(.8, min(2.4, q.till('breeze') or q.gap)); t = T_(d); return edge(svf(nz(d, r, 0, 2500, 12000), 5200., 5.) * (.5 + .5 * np.sin(TAU * 58 * t)) * (.6 + .4 * np.sin(TAU * 2.2 * t)) * (1 - .6 * smooth(.3, 1, t / d)), .12, .3)   # 매앰
@w('breeze', -25, 'wind_soft draft')
def _(r, q): d = max(.8, q.left + .2); t = T_(d); return lay_(d, (0, air(d, r, 420, 1300, 500, .9, .4, 1.1), 1.), (0, rub(d, r, 2600, .9, (6, 24), .8) * hump(d, .4), .25), (.10, bell_('A6', .3, .8, r), .10), (.28, bell_('D7', .3, .8, r), .08))
@w('fire:whistle', -26)
def _(r, q): d = min(.3, q.gap + .02); u = T_(d) / d; return edge(svf(nz(d, r, 0, 600, 8000), 1100 + 1900 * u ** .7, 16.) * (.4 + .6 * u), .02, .02)   # 휘이
@w('fire:boom', -14.5)
def _(r, q): big = q.i == 2; q.db = 1.5 if big else -1. * (1 - q.i); return lay_(2.0, (0, hit(r, (60, 56, 46)[min(q.i, 2)], .16 if big else .11, 2.2, .03, .6), 1.1), (0, slap(r, .06, 300, 6000, .012), .7), (.08, mono(crackle(S(1.0), r, 110, .7, False, env=np.exp(-T_(1.0) / .25))), 1.5), *([(.30, folk(1.2, r, 14, rise=.2, fall=.8, up=1.12, vowel='o'), .22)] if big else []))   # 펑. 마지막은 크고, 우와
@w('crackle', -24.5, 'glitter_fall embers')
def _(r, q): d = max(.9, q.left + .1); return mono(crackle(S(d), r, 130, .5, False, env=np.exp(-T_(d) / .5)))   # 자글자글
@w('wave', -25, 'wave_off')
def _(r, q): return lay_(.6, *[(.14 * j, air(.15, r, *((500, 1700, 800) if j % 2 == 0 else (1500, 1300, 480)), 1.3, .5, 1.6), .8) for j in range(3)], (.0, pizz('G4', .6, r, .09), .5), (.14, pizz('E4', .6, r, .09), .5))   # 아유, 별거 아니에요
@w('ham:creak', -24)
def _(r, q): d = min(.2, q.gap); return squeal(d, r, np.linspace(170, 260, S(d)), [(1260, 1.), (2350, .8), (3700, .5)], 9., .4) * hump(d, .7, 1.)   # 삐죽
# ---- 조림 한 그릇, 금메달, 비, 넥타이와 노래
@w('jorim:pour', -22, 'ladle_pour')
def _(r, q):                                                    # 국자가 냄비에서 떠서 그릇에: 김, 국자 한 번 딸깍, 걸쭉하게 흐르는 소리
    d = max(.45, q.gap); n = S(d); u = T_(d) / d; return edge(lay_(d + .1, (0, bars_(r, [1420, 2980, 4600], [.2, .14, .08]), .16), (.06, svf(nz(d - .06, r, -1, 180, 5000), np.linspace(480, 1150, S(d - .06)), 2.) * hump(d - .06, .45, .8), .8), *[(.08 + (d - .14) * r.random(), bub(r.uniform(280, 560), r.uniform(650, 1300), r.uniform(.025, .05), 1.3), r.uniform(.25, .6)) for _ in range(15)]), .01, .05)
@w('sip', -27.5, 'slurp taste')
def _(r, q): d = .20; u = T_(d) / d; return lay_(.6, (0, svf(nz(d, r, 0, 700, 9000), 1300 + 1700 * u, 2.6) * (.35 + .65 * lfo(S(d), r, 25, 90, .2)) * hump(d, .7, 1.), .9), (.24, W['gulp'](r, NS(scene='', i=0))[:S(.26)], .8))   # 호록, 꿀꺽
@w('medal', -21, 'gold_medal award')
def _(r, q): return lay_(1.6, *[(.022 * j + .01 * r.random(), ting(r, 2600 + 260 * j, .5, .25), .30) for j in range(8)], (.17, bars_(r, [1174.7, 2960, 4730, 6320], [1.0, .5, .3, .2], [1, .5, .3, .15], 1.3, .004), .9), (.17, bell_('A5', .6, 1.1, r), .5), (.17, slap(r, .005, 2500, 12000, .001), .4), (.30, bars_(r, [1310, 3120, 5000], [.2, .14, .1]), .14)), .17   # 스르르 모여, 짤랑
@w('rain:drop', -23)
def _(r, q): p = 1 + .16 * q.i; return lay_(.45, (0, bub(560 * p, 1550 * p, .038, 1.2), 1.), (0, hit(r, 330 * p, .012, 1.1, .006, .15, 1500), .8), (.055, bub(820 * p, 1900 * p, .022, 1.2), .3))   # 톡
@w('drops', -23.5)
def _(r, q): d = q.gap; return lay_(d + .15, *[(d * ((j + .6 * r.random()) / 9) ** .75, bub(r.uniform(520, 900), r.uniform(1400, 2300), r.uniform(.022, .038), 1.2), r.uniform(.4, .9)) for j in range(9)])   # 톡 토톡 토도독
@w('rain:rain', -26)
def _(r, q): d = q.left + .35; t = T_(d); return edge(lay_(d, (0, nz(d, r, 0, 900, 11000) * smooth(0, .7, t), .30), (0, svf(nz(d, r, -1, 200, 4000), 700., .7) * smooth(0, .9, t), .22), *[(d * r.random() ** .7, bub(r.uniform(700, 1500), r.uniform(1700, 3800), .018, 1.2), r.uniform(.15, .55)) for _ in range(int(70 * d))]), .03, .35)
@w('rain:splash', -18.5)
def _(r, q): f = W['splash'](r, q); return lay_(.8, (0, f, .7), (0, short((kung if q.i % 2 == 0 else deok)(.9, r), .09), .7), *[(abs(r.normal(0, .014)), lay_(.09, (0, hit(r, r.uniform(110, 160), .016), 1.), (0, slap(r, .03, 600, 5200, .006), .8)), .34) for _ in range(5)])   # 여덟 사람이 한 박에 철벅
@w('whip', -21, 'yank_off')
def _(r, q): return lay_(.45, (0, air(.20, r, 520, 3000, 1500, 1.4, .7, 1.5), 1.), (.17, slap(r, .015, 1200, 9000, .002), .7), (.17, rub(.12, r, 1700, 1.2, (8, 30)) * np.exp(-T_(.12) / .04), .5)), .10   # 휙, 넥타이가 풀려 나온다
@w('tight', -20.5, 'tie knot fasten cinch')
def _(r, q): u = T_(.13) / .13; return lay_(.4, (0, rub(.13, r, 700 + 1900 * u, 1.8, (60, 180), .6) * (.3 + .7 * u), .8), (.125, hit(r, 205, .020, 1.6), .9), (.125, slap(r, .02, 600, 4500, .004), .7)), .06   # 질끈
@w('song', -17, 'sing karaoke mic')
def _(r, q):                                                     # 마이크를 잡고: 태평소 한 가락 + 갱 개갱 + 발 구르기 (사람 목소리는 흉내 내지 않는다)
    d = max(.7, q.gap); o = [(0, W['dance'](r, NS(left=d, i=0)), .62)]; e = .115
    m = lay_(d + .25, *[(e * a, piri(r, n, e * k + .02), 1.) for a, n, k in ((0, 'D5', 1), (1, 'E5', 1), (2, 'G5', 2), (4, 'A5', 1), (5, 'G5', 1), (6, 'A5', 2)) if e * a < d]); return lay_(d + .3, *o, (0, m, .55))
def piri(r, n, L, v=1.):
    """태평소: 콧소리 나는 겹서. 아래에서 밀어 올리고 끝을 흔든다"""
    t = T_(L); c = -160 * np.exp(-t / .016) + 32 * np.sin(TAU * 6.4 * t) * smooth(.08, .2, t); y = mono(saws(hz(n) * 2 ** (c / 1200), r, 1, 0, (6, 4), 8, .1)); y = np.tanh(2.2 * y / (np.abs(y).max() + 1e-9)); y = fx(y, ('hp', 420, .7), ('pk', 1250, 1.6, 9), ('pk', 2900, 1.8, 7), ('lp', 6500, .7)); return y * smooth(0, .010, t) * (1 - smooth(L - .03, L, t)) * v
# ---- 마지막 양
@w('tik', -27, 'ember_land')
def _(r, q): return lay_(.3, (0, slap(r, .004, 1800, 9000, .0009), .8), (0, ting(r, 3100 + 700 * q.i, .5, .2), .3), (.02, mono(crackle(S(.2), r, 40, .4, False, env=np.exp(-T_(.2) / .05))), .8))
def toe(r, p=1., v=1.): return lay_(.10, (0, hit(r, 236 * p, .013, 1.4, .006, .3, 2600), 1.), (0, bars_(r, np.array([620, 1130, 1890]) * p, [.03, .02, .015]), .35)) * v   # 작은 발굽 하나
@w('lamb:pop', -20.5)
def _(r, q): return lay_(1.0, (0, W['pop'](r, q), 1.), *[(.05 + .03 * j, bell_(n, .4, .6, r), .20) for j, n in enumerate(('D6', 'G6', 'A6'))])
@w('lamb:hop', -20)
def _(r, q): n = ('D5', 'E5', 'G5', 'A5')[q.i % 4]; return lay_(.6, (0, air(.16, r, 500, 1500, 900, 1.3, .7, 1.4), .30), (.12, toe(r), .9), (.155, toe(r, 1.12), .75), (.12, pizz(n, .8, r, .12), .55)), .12   # 토독(내려앉는 때)
@w('lamb:jump', -21)
def _(r, q): return lay_(.6, (0, toe(r, .9), .6), (.0, bub(330, 880, .20, 1.), .30), (.02, air(.26, r, 420, 1900, 1200, 1.3, .7, 1.4), .7), (.0, pizz('A4', .7, r, .10), .5))   # 뿅
@w('lamb:land', -19.5)
def _(r, q): return lay_(.4, (0, toe(r, .92), 1.), (.035, toe(r, 1.05), .85), (0, pizz('D5', .8, r, .12), .5))
@w('lamb:stomp', -18.5)
def _(r, q): return lay_(.5, (0, toe(r, .72), 1.), (0, hit(r, 92, .035, 1.6), .8), (.012, scat(.12, r, 7, lambda r: slap(r, .008, 800, 5200, .002)), .3))   # 탁(덤벼 봐)
@w('baa bleat', -19, 'meh')
def _(r, q):                                                    # 매애: 새끼 양
    d = .62; t = T_(d); wob = np.sin(TAU * np.cumsum(9.2 + 1.2 * np.sin(TAU * 1.3 * t)) / SR); f = np.interp(t, [0, .05, .16, .40, d], [470, 560, 545, 500, 430]) * (1 + .035 * wob) * (1 + .010 * lfo(S(d), r, 20, 60, .3, -1, 1)); y = mono(saws(f, r, 1, 0, (5, 2), 6, .1)) + nz(d, r, -.5, 600, 7000) * .05
    m = .25 + .75 * smooth(0, .11, t); z = svf(y, 330 + 520 * m, 4.) * .9 + svf(y, 1150 + 850 * m, 5.) * .9 + svf(y, 2900., 5.) * .45 + svf(y, 3900., 5.) * .16; return z * (.60 + .40 * wob) * smooth(0, .03, t) * (1 - smooth(.42, d, t)) ** 1.2
# ---------------------------------------------------------------- 낱말 찾기
NEAR = [tuple(x.split(':', 1)) for x in """heart:heartbeat applau:crowd crowd:crowd cheer:cheer hooray:cheer yell:cheer shout:cheer scream:cheer laugh:cheer giggle:cheer sing:song song:song music:song clap:beat drum:drum tiptoe:tiptoe step:step foot:step feet:step
walk:step march:step stomp:lamb:stomp run:run dash:dash jump:jump leap:leap hop:coaster:hop bounce:coaster:hop vault:leap land:gotgam:thud slam:slam crash:thud smash:quit:kick kick:goal:kick punch:slam hit:hit bang:fire:boom boom:fire:boom explo:fire:boom burst:burst firework:fire:boom
coin:coin money:coin cash:coin jingle:coin:coins rain:rain:rain drop:drop drip:rain:drop splash:splash wave:wave water:water swim:water pour:jorim:pour bubble:bath:pop foam:bath:pop sizzle:sizzle fry:sizzle boil:steam steam:steam smoke:steam fire:sizzle flame:whoosh wind:breeze breeze:breeze
blow:out puff:out fan:fan umbrella:fan parasol:fan flap:flag flag:flag wing:flag cloth:swish swing:swish swipe:swish sweep:swish fly:whoosh glide:whoosh soar:whoosh zoom:rush pass:rush speed:rush spin:spin turn:spin rotate:spin whirl:whirl twirl:spin roll:vest:roll slide:slide push:slide drag:slide
pull:pull tug:tug yank:whip stretch:stretch squeeze:squeeze press:squeeze pinch:stretch snap:snap break:crack crack:crack crunch:crack bite:toast:bite chew:toast:bite eat:toast:bite slurp:sip drink:sip gulp:gulp swallow:gulp door:door gate:clang lock:tight close:door open:creak knock:lamb:stomp
creak:creak squeak:dash hinge:creak metal:clang iron:clang clang:clang gear:ratchet ratchet:ratchet tool:clink glass:clink clink:clink chime:ding bell:ding ding:ding ring:ding phone:ding alarm:ding tick:tick clock:tick beep:beep robot:beep siren:siren horn:yaho paper:toast:paper page:toast:paper card:toast:paper
envelope:slam write:scratch draw:scratch scratch:scratch rub:scratch brush:scratch dig:dig snow:spray sand:spray dust:spray sniff:sob cry:sob sob:sob tear:sob weep:sob breath:breath inhale:gasp gasp:gasp sigh:sigh hug:hug embrace:hug hold:grab grab:grab catch:grab take:grab pick:grab put:set place:set stack:plate
dish:plate bowl:set cup:set light:beam lamp:beam flash:beam glow:shine shine:shine spark:shimmer star:shimmer twinkle:shimmer gold:crown crown:crown medal:medal sit:gotgam:thud stand:jump rise:rise kneel:knees fall:gotgam:thud tumble:knees topple:ham:crash stumble:knees shiver:shiver shake:free wag:free nod:notice look:notice peek:notice
think:notice wink:notice smile:notice point:swish bow:bow salute:bow lift:heave carry:heave throw:throw toss:toss pose:pose dance:dance freeze:hang stop:stop brake:brake horse:trot dog:trot wolf:trot bird:shimmer sheep:baa lamb:baa""".split()]
def find(scene, word):
    """-> (합성기의 이름, 짐작인가)"""
    for k in (f'{scene}:{word}', word):
        if k in W: return k, False
    if word in SAME or f'{scene}:{word}' in SAME: return SAME.get(f'{scene}:{word}', SAME.get(word)), False
    for a, b in NEAR:
        if a in word.lower() and b in W: return b, True
    return 'notice', True
# ---------------------------------------------------------------- 한 장
ROOM = {2: ('field', .10), 3: ('square', .16), 4: ('hall', .14), 5: ('space', .16), 6: ('dock', .15), 7: ('stadium', .15), 8: ('field', .14), 9: ('field', .12), 10: ('lantern', .10), 11: ('room', .16), 12: ('square', .12), 13: ('room', .14)}
UNDER = 8.5                                                    # 등이 도는 소리는 그 장 장면들의 큰 순간(0.4초)보다 이만큼 아래
SHIFT = {5: -1., 9: -1.5, 12: -4.}                               # 배경이 작은 장은 장면도 조금 작게
FPS, AWAY, BARS = 30, 1.25, 1.5 * 2.6                            # lantern.js: 그림이 비켜나는 너비, 한 너비에 지나가는 살의 수(가로세로 3:2)
def pace(t, gap):
    """등이 도는 빠르기(그림 너비/초). 0초 = 장면이 끝나기 .14초 전. 떠나는 그림은 점점 빨라지고(.30초), 새 그림은 빨리 들어와 다음 장면이 시작할 때 스르르 멎는다"""
    IN = min(.44, max(.22, gap - .18)); q = .14 + gap - t; return np.where(q <= IN, 2 * AWAY * np.clip(q, 0, IN) / IN ** 2, np.where(t < .30, 2 * AWAY * np.clip(t, 0, .30) / .30 ** 2, np.interp(t, [.30, max(.301, .14 + gap - IN)], [2 * AWAY / .30, 2 * AWAY / IN])))
def latch(r):
    """나무 걸쇠: '딸'(이를 넘는다) .034초 뒤 '깍'(박힌다)"""
    return lay_(.32, (0, bars_(r, [1510, 2720, 4200], [.030, .020, .013], [1, .6, .3], .06), .34), (0, slap(r, .004, 1800, 9000, .0007), .28), (.034, bars_(r, [690, 1270, 2110, 3400], [.060, .042, .026, .016], [1, .85, .5, .3], .10), 1.), (.034, hit(r, 226, .012, 1.2, .006, .2, 2000), .55), (.034, slap(r, .004, 1100, 8000, .0008), .5))
def wheel(r, gap, web=False, dark=False):
    """등이 한 칸 돈다. web: 떠나는 것이 웹이 그린 장면(종이가 없었다: 불이 다시 살아나며 새 그림이 온다). dark: 다음이 웹의 장면(그림이 떠나고 불이 스르르 줄어든다, 걸쇠 없음). -> (바람, 걸쇠나 불, 그 자리)"""
    d = .14 + gap; n = S(d + .10); t = np.arange(n) / SR; v = pace(t, gap); x = np.cumsum(v) / SR * BARS; u = v * .30 / (2 * AWAY); u = u * (smooth(.20, .34, t) if web else 1.) * ((1 - smooth(.20, .40, t)) if dark else 1.); k = np.hanning(S(.022) | 1); u = np.convolve(u, k / k.sum(), 'same')
    f = np.abs((x + .5) % 1 - .5); bar = 1 - smooth(.0, .20, f)                                                     # 살이 빛 앞을 지날 때마다 종이가 한 번 펄럭인다
    y = svf(noise(n, r, -.8, 240, 11000), 460 + 2300 * u ** 1.2, 1.1) * u ** 1.4 * (.40 + .80 * bar) + svf(noise(n, r, -.3, 900, 12000), 2700 + 2600 * u, .9) * u ** 1.9 * (.25 + .75 * lfo(n, r, 70, 420, .1)) * (.30 + .75 * bar) * .85; y = fx(y, ('hp', 190, .7)); i = np.flatnonzero(np.diff(np.floor(x + .5)) > 0)
    for j in i: h = bars_(r, [1180, 2230, 3700], [.016, .011, .008], [1, .6, .3], .06, .12); m = min(len(h), n - j); y[j:j + m] += h[:m] * .10 * u[j]
    y = edge(y, .004, .03)
    if dark: q = .85; w = T_(q); g = smooth(0, .05, w) * (1 - smooth(.10, .72, w)); z = svf(noise(S(q), r, -2.6, 70, 6000) * (.62 + .38 * lfo(S(q), r, 8, 30, .4)), 1700 * (170 / 1700) ** smooth(.04, .62, w), .8, 'lp') * g; return y, z + crack(q, r, 10, g) * .5, .04
    if web: q = gap + .25; w = T_(q); g = smooth(0, gap, w) ** 1.6 * (1 - smooth(gap - .04, gap + .22, w)); z = svf(noise(S(q), r, -2.6, 70, 6000) * (.62 + .38 * lfo(S(q), r, 8, 30, .4)), 200 * (1500 / 200) ** smooth(0, gap, w), .8, 'lp') * g; return y, lay_(q + .2, (0, z, 1.), (gap - .064, latch(r) * (np.abs(z).max() / .9), 1.)), .14
    return y, latch(r), .14 + gap - .064                                                                          # '깍' 은 그림이 멎기 .03초 전(그때 남은 거리는 3px): 고리가 처음 시작할 때 s-lamp 의 걸쇠와 겹치지 않는다
def crack(d, r, rate, env): return mono(crackle(S(d), r, rate, .5, False, env=env))
def notes(n, cuts, cues=None, round_=None):
    """[(고리 안의 초, 장면, 낱말, 합성기, 짐작인가, q)]"""
    o, seen = [], {}
    for num, (name, a, length, *more) in enumerate(cuts):
        short, D, C = score(n, name); C = sorted((float(x), str(y)) for x, y in cues[name]) if cues and cues.get(name) else C; m = more[3] if len(more) > 3 else 0; D = m / FPS if m else length or D; lap = seen.get(name, 0); seen[name] = lap + 1; cnt = {}; C = [c for c in C if c[0] < length + .05]
        for i, (t, word) in enumerate(C):
            k, guess = find(short, word); j = cnt.get(word, 0); cnt[word] = j + 1; nxt = next((x for x, y in C[i + 1:] if x > t + 1e-6), D)
            def till(z, t=t, C=C): return next((x - t for x, y in C if y == z and x > t + 1e-6), None)
            def has(z, back, t=t, C=C): return any(y == z and back <= x - t <= 0 for x, y in C)
            o.append((a + t, short, word, k, guess, NS(i=j, n=sum(y == word for _, y in C), gap=max(.05, nxt - t), left=max(.05, D - t), till=till, has=has, scene=short, scene_i=(name[:3] if re.match(r'c\d\d-', name) else f'c{n:02d}'), lap=lap, db=0., t=t)))
        b = cuts[(num + 1) % len(cuts)]; web = lambda c: bool(c[4]) if len(c) > 4 else False; gap = (b[1] if num + 1 < len(cuts) else b[1] + (round_ or 0)) - a - length
        if round_ and .3 < gap < 3: o.append((a + length - .14, short, '(등이 돈다)', None, False, NS(lap=lap, gap=gap, web=web(cuts[num]), dark=web(b), t=num)))
        elif not round_: o.append((a + length - .06, short, '(빛이 걷힌다)', None, False, NS(lap=lap, gap=.6, web=False, dark=True, t=num)))
    return sorted(o, key=lambda x: x[0])
def cap(x, top, wrap, h=64):
    """가벼운 제한기: 64표본 덩어리마다 필요한 만큼만, 9ms 앞서 부드럽게 누른다"""
    from scipy.ndimage import minimum_filter1d, convolve1d
    n = x.shape[1]; k = -(-n // h); g = np.minimum(1, db(top) / np.maximum(np.abs(np.pad(x, ((0, 0), (0, k * h - n)))).reshape(2, k, h).max((0, 2)), 1e-9))
    if g.min() >= 1: return x
    m = 'wrap' if wrap else 'nearest'; w_ = np.hanning(15)[1:-1]; g = convolve1d(minimum_filter1d(g, 15, mode=m), w_ / w_.sum(), mode=m); return x * np.interp(np.arange(n), (np.arange(k) + .5) * h, g)
def cook(n, cuts, once=False, cues=None, round_=12.):
    N = S(max(a + b for _, a, b, *_ in cuts) + 1.6) if once else S(round_); o, z = new(N), new(N); L = notes(n, cuts, cues, None if once else round_); shift = SHIFT.get(n, 0.)
    turns = []
    for a, scene, word, k, guess, q in L:
        r = dice(f'foley {n} {scene} {word} {getattr(q, "t", 0)} {q.lap}')
        if k is None:
            turns.append((a, wheel(r, q.gap, q.web, q.dark), q)); continue
        y = W[k](r, q)
        if y is None: continue
        y, lead = y if isinstance(y, tuple) else (y, 0.); y = np.nan_to_num(np.asarray(y, float)); top = np.abs(y).max()
        if top < 1e-9: continue
        g = db(LV[k] + q.db + shift - (1.2 if q.lap else 0.) - (3. if guess else 0.) - lev(y)); g = min(g, db(-4.) / top); put(o, edge(y, .0004, .012) * g, S(a) - S(lead), 1., None, not once)          # 되풀이되는 장면은 조금 작게
    top = [lufs(o[:, S(a):S(a + b)])[1] for _, a, b, *_ in cuts]; low = float(np.median([v for v in top if v > -60] or [-24.])) - UNDER
    for a, (y, e, t), q in turns:
        if not once: put(z, y * db(low + 3.5 - lev(y)), S(a), 1., None, True)
        put(z, e * db(low + (0. if q.dark or q.web else 2.) - lev(e)), S(a + t), 1., None, not once)
    room, g = ROOM.get(n, ('room', .12)); h = fx(o, ('hp', 170, .7)); o = o + verb(h, room, not once)[:, :N] * g + z + verb(z, room, not once)[:, :N] * g * .6; o = fx(o, ('hp', 38, .7), wrap=not once); return cap(o, -3., not once), L
def out_name(n, cuts): return f's{n:02d}-' + ('ember' if n != 13 else 'toast')
def bake(n, cuts, cues=None, round_=12.):
    """-> (파일 이름, 바이트, 재 본 크기)"""
    once = n == 13; o, L = cook(n, cuts, once, cues, round_); most = 61000 * (1 if once else round_ / 12); name = out_name(n, cuts); save(name, o); p = S(PRE); z = o if once else np.concatenate([o[:, -p:], o, o[:, :p]], 1); save('tmp-' + name, z); out = MEDIA / f'{name}.mp3'
    for kb, sr in ((40, 32000), (36, 32000), (33, 32000), (38, 24000), (35, 24000), (33, 24000), (31, 24000), (29, 24000), (27, 24000), (24, 24000)):                              # 12초에 60KB 까지(한 바퀴가 길면 그만큼 더)
        b = tiny(WAV / f'tmp-{name}.wav', out, kb, sr)
        if b <= most: break
    I, M_ = lufs(np.concatenate([o, o[:, :S(.4)]], 1)); return name, b, I, M_, tp(o), L, f'{kb}/{sr // 1000}'
def tiny(src, out, kb, sr=32000):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-threads', '1', '-i', str(src), '-map_metadata', '-1', '-ac', '1', '-c:a', 'libmp3lame', '-abr', '1', '-b:a', f'{kb}k', '-ar', str(sr), '-compression_level', '0', str(out)], check=True); return os.path.getsize(out)
ME = hashlib.md5(Path(__file__).read_bytes()).hexdigest()[:8]
def mark(n, cuts, cues=None, round_=12.): return hashlib.md5(json.dumps([ME, round_, cuts, [(cues or {}).get(c[0]) or score(n, c[0]) for c in cuts]], ensure_ascii=False).encode()).hexdigest()
if __name__ == '__main__':
    a = sys.argv[1:]; tb = table(); mem = json.loads(MEM.read_text()) if MEM.exists() else {}; lost = {}
    if a and a[0] == 'list':
        for n in sorted(tb):
            print(f'--- {n}장'); [print(f'  {t:6.2f}  {s:9s} {w_:10s} {"" if k == w_ or not k else "= " + k}{"   <- 짐작" if g else ""}') for t, s, w_, k, g, _ in notes(n, tb[n]['cuts'], tb[n].get('cues'), tb[n].get('round') if n != 13 else None)]
        sys.exit()
    pick = sorted(tb) if not a or a == ['all'] else [int(x) for x in a]; jobs = [(n, tb[n]['cuts'], tb[n].get('cues'), tb[n].get('round', 12.), str(n)) for n in pick if n in tb and n != 13]; [print(f'{n}장: 표(ember.js)에 아직 없다') for n in pick if n not in tb]
    if 0 and 13 in pick: jobs += [(13, [c], tb[13].get('cues'), 999., '13') for c in tb.get(13, {}).get('cuts', [])[:1]]
    for n, cuts, cues, round_, key in jobs:
        m = mark(n, cuts, cues, round_); f = MEDIA / (out_name(n, cuts) + '.mp3')
        if not a and mem.get(key) == m and f.exists(): print(f'{f.name}: 그대로'); continue
        if not any(k for _, _, _, k, *_ in notes(n, cuts, cues)): print(f'{n}장: 악보(CUES)가 있는 장면이 아직 없다'); continue
        name, b, I, M_, p, L, kb = bake(n, cuts, cues, round_); mem[key] = m; MEM.write_text(json.dumps(mem)); [lost.setdefault(f'{s}:{w_}', k) for _, s, w_, k, g, _ in L if g]; say(f'{name}.mp3  {b} bytes ({kb}k)  I {I:.1f} M {M_:.1f} peak {p:.1f}   ' + ' '.join(f'{c[0]}@{c[1]:g}' for c in cuts))
    if lost: print('소리를 못 정해 비슷한 것으로 둔 낱말:', ', '.join(f'{k} -> {v}' for k, v in lost.items()))
