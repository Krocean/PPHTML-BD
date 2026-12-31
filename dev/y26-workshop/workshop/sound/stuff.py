"""stuff.py : 세상의 소리. 발굽, 불, 바람, 눈, 과자, 군중, 풀벌레, 늑대, 로켓, 종이, 파도, 방울, 종"""
from lib import *
def ex(n, tau): return np.exp(-np.arange(n) / (SR * tau))
# ---------------------------------------------------------------- 불의 말
def hoof(k, v, r, fire=1.):
    """발굽 하나. k=0 뒷발(둔하고 낮다) 1 가운데 2 앞발(가장 또렷하다). 옻칠한 마루 위: 낮은 쿵 + 속 빈 딱 + 불꽃 한 줌"""
    n = S(.34); t = np.arange(n) / SR; f0 = (62, 71, 82)[k] * r.uniform(.95, 1.05); y = np.sin(TAU * f0 * (t + .55 * .016 * (1 - np.exp(-t / .016)))) * np.exp(-t / .055) * (1.1, .85, .9)[k]
    F = np.array((410, 655, 980, 1490, 2350)) * (.86, .95, 1.06)[k] * r.uniform(.95, 1.05, 5); y += modes(.34, F, np.array([.085, .07, .05, .035, .022]) * r.uniform(.85, 1.2), np.array([.55, 1., .62, .34, .16]) * (.55, .7, 1.)[k] * r.uniform(.7, 1.25, 5), ph=np.zeros(5))
    m = S(.03); y[:m] += noise(m, r, 0, 700, 7000) * ex(m, .0026) * (.22, .30, .46)[k]; m = S(.05); q = S(.004); y[q:q + m] += noise(m, r, -2, 200, 2400) * ex(m, .012) * .16
    if fire: w = noise(n, r, -3, 160, 3200); e = smooth(0, .035, t) * np.exp(-t / .085); y += w * e * .17 * fire
    return edge(y * v * .62, .0004, .05)
def gallop(n_beats, r, swing=(0., .325, .645), vel=(.72, .62, 1.)):
    """[(표본, 발, 세기)] 걸음마다 세 번"""
    o = []
    for b in range(n_beats):
        for k in range(3): o.append(((b + swing[k] + r.normal(0, .007)) * BEAT, k, vel[k] * r.uniform(.82, 1.12)))
    return o
def crackle(n, r, rate=9., size=1., wrap=True, env=None):
    """불씨가 튀는 소리: 드문드문, 가끔 몰려서"""
    o = np.zeros((2, n)); T = n / SR; k = r.poisson(rate * T); at = r.random(k) * T; m = r.random(k) < .35; at = np.concatenate([at, *[a + np.cumsum(r.exponential(.022, r.integers(2, 7))) for a in at[m]]])
    for a in at:
        g = 10 ** (r.normal(-14, 7.5) / 20); 
        if env is not None: g *= env[int(a * SR) % n]
        if g < 1e-3: continue
        g = min(g, .9); d = r.uniform(.0012, .006) * (1 + size); q = S(d * 7); f = 10 ** r.uniform(2.95, 3.82); t = np.arange(q) / SR; x = np.sin(TAU * f * t * (1 - .18 * t / (d * 7)) + r.random() * 6) * np.exp(-t / d) + noise(q, r, 0, 1200, 11000) * np.exp(-t / (d * .5)) * .5
        if r.random() < .22: x = x + np.sin(TAU * f * .23 * t) * np.exp(-t / (d * 1.6)) * .8
        put(o, x, a * SR, g * .5, r.uniform(-.8, .8), wrap)
    return o
def roar(n, r, lo=45, hi=900, flick=(1.2, 13)):
    """불이 숨 쉬는 소리: 갈색 잡음이 빠르게 일렁인다"""
    o = []
    for c in range(2): a = noise(n, r, -4.5, lo, hi); b = noise(n, r, -2, 500, 4200); w = lfo(n, r, *flick, .55); o.append(a * (.35 + .9 * w ** 1.6) + b * .10 * w ** 3)
    return np.stack(o)
def snort(r, v=.7, dur=.55):
    """말의 콧김: 푸르르. 콧구멍의 바람이 입술처럼 떨린다"""
    n = S(dur); t = np.arange(n) / SR; f = 27 - 9 * t / dur; ph = np.cumsum(f) / SR; fl = .30 + .70 * np.maximum(0, np.sin(TAU * ph)) ** 1.4; e = smooth(0, .05, t) * np.exp(-np.maximum(0, t - .10) / (dur * .30)); w = noise(n, r, -2, 120, 7000); y = (svf(w, 700 + 500 * e, 1.6) * 1.2 + .7 * svf(w, 1900, 1.8) + .5 * noise(n, r, -4, 60, 380)) * fl * e; return edge(y * v, .004, .06)
# ---------------------------------------------------------------- 하늘과 땅
def wind(n, r, base=420., gust=(.08, .5), bright=1., howl=.0, wrap=True):
    """바람: 띠마다 따로 밀려오고, 세질수록 밝아진다. howl: 틈새로 새는 휘파람"""
    g = lfo(n, r, *gust, .7); o = np.zeros((2, n))
    for j, c in enumerate([90, 160, 280, 480, 820, 1400, 2400, 4200, 7000]):
        u = math.log2(c / base); a = 2 ** (-abs(u) * (.62 if u < 0 else .95 / bright)); e = (.25 + .75 * g) ** (1 + .45 * max(u, 0)) * (.6 + .4 * lfo(n, r, .2, 2.5, .6))
        for s in (0, 1): o[s] += noise(n, r, 0, c * .75, c * 1.33) * e * (.85 + .15 * lfo(n, r, .1, .9)) * a
    if howl:
        for s in (0, 1): f = 380 * 2 ** (1.1 * g + .35 * lfo(n, r, .1, .8)); o[s] += howl * 3.2 * svf(noise(n, r, -1, 200, 3000), f, 14., 'bp', wrap) * g ** 2
    return o / 2.2
def gust(dur, r, f0, f1, f2, q=1.1, peak=.5, shape=2., tilt=-1.5):
    """한 번 휩쓰는 바람. 가운데 주파수 f0 -> f1(peak 자리) -> f2"""
    n = S(dur); u = np.arange(n) / n; f = np.where(u < peak, f0 * (f1 / f0) ** smooth(0, peak, u), f1 * (f2 / f1) ** smooth(peak, 1, u)); e = np.where(u < peak, (np.clip(u / peak, 0, 1)) ** shape, (1 - np.clip((u - peak) / (1 - peak), 0, 1)) ** (shape * .8)); o = []
    for c in range(2): w = noise(n, r, tilt, 40, 13000); o.append((svf(w, f * (1.04, .96)[c], q) * 1.5 + .25 * svf(w, f * 2.3, q)) * e)
    return np.stack(o)
def crunch(r, v=.8, dur=.26, bursts=3, bite=1.):
    """바삭: 가는 가닥 수백 개가 부러진다"""
    n = S(dur + .1); o = np.zeros(n); k = int(150 * dur / .26); c = np.sort(r.random(bursts)) * dur * .7; at = np.abs(c[r.integers(0, bursts, k)] + r.exponential(.022, k)); 
    for a in at[at < dur]:
        d = r.uniform(.0006, .0032); q = S(d * 6); f = 10 ** r.uniform(3.1, 3.95); t = np.arange(q) / SR; i = S(a); x = (np.sin(TAU * f * t + r.random() * 6) + .7 * r.standard_normal(q)) * np.exp(-t / d) * 10 ** (r.normal(-10, 6) / 20); m = min(q, n - i); o[i:i + m] += x[:m]
    t = np.arange(n) / SR
    for a in c: o += bite * .5 * np.where(t > a, np.exp(-(t - a) / .02), 0) * np.sin(TAU * r.uniform(240, 420) * (t - a)) * .6
    return edge(fx(o, ('hp', 160, .7), ('pk', 2600, .9, 4), ('lp', 11000, .7)) * v * .55, .0004, .03)
def insects(n, r):
    """풀벌레 네 마리: 귀뚜라미 둘, 여치 하나, 멀리 방울벌레"""
    o = np.zeros((2, n)); t = np.arange(n) / SR; T = n / SR
    for f, pr, per, duty, p, g in [(4380, 29, 1.0, .42, -.7, .5), (4710, 33, .75, .36, .55, .32), (3260, 21, 3.0, .7, .2, .3), (5900, 47, 1.5, .55, -.2, .16)]:
        per = T / round(T / per); f = round(f * T) / T; pr = round(pr * per) / per; u = (t / per + r.random()) % 1; e = smooth(0, .05, u) * (1 - smooth(duty - .06, duty, u)) * (.5 - .5 * np.cos(TAU * pr * u * per)) ** 1.5 * (.55 + .45 * lfo(n, r, .08, .4)); x = np.sin(TAU * f * t + .6 * np.sin(TAU * round(3 * T) / T * t)) * e; o += pan(x, p)[:, :n] * g
    return o
def howl(r, dur=4.2, f=(290, 470, 505, 440, 300)):
    """늑대 울음 하나: 미끄러져 올라가 오래 머물다 흘러내린다"""
    n = S(dur); t = np.arange(n) / SR; k = dur / 4.2; c = np.exp(np.interp(t, np.array([0, .55, 1.6, 3.1, 4.2]) * k, np.log(f))); c = c * 2 ** ((9 * np.sin(TAU * 4.6 * t) * smooth(1.2, 2.6, t) + 14 * lfo(n, r, .5, 7, .7, -1, 1)) / 1200); e = smooth(0, .5 * k, t) * (1 - smooth(2.9 * k, dur, t)) * (.8 + .2 * smooth(.4, 1.8, t)); ph = TAU * np.cumsum(c) / SR; y = sum(a * np.sin(h * ph + h) for h, a in enumerate([1, .55, .34, .14, .07, .035], 1)); y = y * (1 + .06 * np.sin(ph * .5)) + noise(n, r, -1, 400, 3000) * .035; return fx(y * e, ('pk', 560, 1.2, 5), ('pk', 1100, 1.4, 3), ('lp', 2600, .7)) * .5
# ---------------------------------------------------------------- 사람들
@njit(cache=True, fastmath=True)
def _talk(f, a, uv, f1, f2, f3, nz, out):
    ph = 0.; s = np.zeros((3, 2)); g1 = 0.; lp = 0.
    for i in range(f.shape[0]):
        d = f[i] / 44100; ph += d
        if ph >= 1: ph -= 1
        x = (1 - (ph / .6) ** 2 * 1.) * ph * 6.75 if ph < .6 else 0.          # 성대: 둥근 톱니
        x = (x - g1); g1 += x; x = x * 14 * a[i] + nz[i] * uv[i]
        y = 0.; j = 0
        for fc, bw, g in ((f1[i], 90., 1.), (f2[i], 120., .6), (f3[i], 200., .3)):
            G = math.tan(math.pi * fc / 44100); K = bw / fc; a1 = 1 / (1 + G * (G + K)); a2 = G * a1; v3 = x - s[j, 1]; v1 = a1 * s[j, 0] + a2 * v3; v2 = s[j, 1] + a2 * s[j, 0] + G * a2 * v3; s[j, 0] = 2 * v1 - s[j, 0]; s[j, 1] = 2 * v2 - s[j, 1]; y += v1 * K * g; j += 1
        out[i] = y
def talker(n, r, f0, rate=4.6, busy=.62):
    """말소리의 껍데기: 높낮이와 모음의 움직임만 있고 말은 없다"""
    T = n / SR; k = int(T * rate) + 2; te = np.sort(r.random(k)) * .6 + np.arange(k) / k * T * 1.; t = np.arange(n) / SR; on = (r.random(k) < busy).astype(float); I = lambda v: np.interp(t, te, v); ph = r.random() * 9
    f = f0 * 2 ** ((I(r.normal(0, 2.2, k)) + 1.6 * np.sin(TAU * t / r.uniform(1.8, 3.4) + ph)) / 12); a = np.repeat(on * r.uniform(.4, 1, k), 1); e = np.maximum(I(a), 0) * (.35 + .65 * np.abs(np.sin(np.pi * rate * t + 2 * np.sin(1.7 * t + ph)))); sc = 1. if f0 < 165 else 1.15; uv = np.maximum(0, I(r.uniform(-1.2, .5, k))) * .10; out = np.empty(n); _talk(f, e, uv, I(r.uniform(300, 820, k)) * sc, I(r.uniform(820, 2150, k)) * sc, I(r.uniform(2300, 2900, k)) * sc, r.standard_normal(n), out); return out
def babble(n, r, people=14, copies=5):
    """멀리 수만 명의 웅성임(고리): 열몇 사람의 말 껍데기를 밀고 늘여 겹친다"""
    o = np.zeros((2, n))
    for i in range(people):
        x = talker(n, r, r.choice([105, 118, 132, 150, 195, 215, 235, 255]) * r.uniform(.94, 1.06), r.uniform(4, 5.4)); x *= np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / S(.05)); x /= np.sqrt((x ** 2).mean()) + 1e-9
        for j in range(copies): k = r.uniform(.9, 1.12) if j else 1.; m = int(n / k); y = np.interp(np.arange(m) * k, np.arange(n), x); put(o, y, r.integers(0, n), r.uniform(.4, 1.), r.uniform(-1, 1))
    return o / math.sqrt(people * copies)
def cheer(dur, r, v=1., people=26, rise=.35, fall=1.1, vowel='a', up=1.25, bright=1.):
    """와아: 저마다 다른 높이로 솟았다가 가라앉는 함성 하나"""
    n = S(dur); o = np.zeros((2, n)); t = np.arange(n) / SR
    for i in range(people):
        a = min(r.exponential(rise * .5), dur * .5); L = min(dur - a, r.uniform(.45, 1.) * dur); f0 = r.choice([190, 230, 280, 330, 390, 460]) * r.uniform(.88, 1.12); m = S(L); u = np.arange(m) / m; f = f0 * (1 + (up - 1) * smooth(0, .25, u) - .22 * smooth(.55, 1, u)) * 2 ** (r.normal(0, .25) * np.sin(TAU * u * r.uniform(.5, 2)) / 12); y = saws(f, r, 1, 0, (6, 25), 20, 0, 0)[0]; e = smooth(0, .10, u) * (1 - smooth(.5, 1, u)); put(o, y * e, a * SR, r.uniform(.4, 1.), r.uniform(-1, 1), False)
    e = smooth(0, rise, t) * np.where(t < dur - fall, 1., 1 - smooth(dur - fall, dur, t)); o = fx(o, ('lp', 2200, .5)) / math.sqrt(people); w = noise2(n, r, -1, 250, 9000, same=.1) * e * (.8 + .2 * lfo(n, r, 2, 9)); y = voice(o, vowel, 1.12) * 1.5 + voice(w, vowel, 1.12) * .9 * bright + fx(w, ('bp', 2600, .6)) * .10 * bright; return y * v
# ---------------------------------------------------------------- 무거운 것, 종이, 물
def rumble(n, r, f=70., rough=1., wrap=True):
    """로켓·땅울림: 낮은 떨림과 찢어지는 터짐(한쪽으로 치우친 잡음)"""
    o = []
    for c in range(2): a = noise(n, r, -4, 24, f * 2.2); w = noise(n, r, -2.5, 90, 2600); k = np.maximum(0, noise(n, r, 0, 30, 420)) ** 2.4; o.append(a * (.8 + .3 * lfo(n, r, 3, 17, .3)) + rough * w * k * .22)
    return np.stack(o) * .6
def scratch(r, dur=.42, passes=5, v=.6):
    """종이에 사인펜 긋는 소리: 오가는 획마다 결이 바뀐다"""
    n = S(dur); t = np.arange(n) / SR; u = (t / dur * passes) % 1; k = (t / dur * passes).astype(int); sp = np.sin(np.pi * u) ** .6; f = np.where(k % 2, 3100., 2500.) * (1 + .5 * sp); w = noise(n, r, 0, 300, 11000); y = svf(w, f, 1.4) * sp * (.75 + .5 * lfo(n, r, 40, 220, .1)) + .35 * svf(w, 620 + 300 * sp, 3.) * sp; q = S(.012); y[:q] += modes(.012, [380, 900, 1700], [.02, .012, .006], [1, .8, .5])[:q] * .5; return edge(y * v, .004, .02)
def paper(dur, r, v=.6, body_=180.):
    """한지: 팽팽한 종이가 떨린다"""
    n = S(dur); t = np.arange(n) / SR; y = noise(n, r, 0, 600, 7000) * np.exp(-t / (dur * .28)) * (.4 + .6 * np.abs(np.sin(TAU * 31 * t + 3 * np.sin(17 * t)))) * .5 + skin(body_, dur, .9, r, .2, .02, dur * .6, 900, .2)[:n]; return edge(y * v, .001, .05)
def waves(n, r, t_waves, near=1., wrap=False):
    """바닷가: 밀려와 부서지고 자갈 사이로 빠진다. t_waves=[(초, 세기), ...]"""
    o = noise2(n, r, -3.5, 40, 700, same=.4) * .10 * near
    for t0, v in t_waves:
        d = r.uniform(4.6, 5.8); m = S(d); t = np.arange(m) / SR; e1 = np.clip(t / 1.7, 0, 1) ** 2.6 * np.where(t < 1.7, 1, np.exp(-(t - 1.7) / .75)); e2 = smooth(1.3, 2.4, t) * np.exp(-np.maximum(0, t - 2.4) / 1.05)
        for c in range(2): a = svf(noise(m, r, -2, 60, 9000), 300 + 1300 * e1, .7) * e1 * 1.3 + noise(m, r, -4, 30, 260) * e1 * .55; b = noise(m, r, .5, 1500, 11000) * e2 * (.55 + .45 * lfo(m, r, 6, 45, .3)) * .34; q = np.stack([a + b if c == 0 else 0 * a, a + b if c else 0 * a]); put(o, q, (t0 + c * .06) * SR, v * near, None, wrap)
    return o
def ting(r, f, v, dur=.9):
    """작은 방울 하나(속에서 구슬이 구른다)"""
    k = np.array([1, 1.006, 2.32, 3.88, 5.1]); y = modes(dur, f * k * r.uniform(.998, 1.002, 5), np.array([.55, .5, .28, .16, .1]), np.array([1, .8, .55, .3, .18]), r, .0003); return y * v * .4
def sleigh(dur, r, rate=26., v=.6, env=None):
    """썰매 방울 한 다발"""
    n = S(dur); o = np.zeros((2, n + S(.6))); F = [2210, 2490, 2790, 3130, 3520, 3950, 4430]
    for a in np.arange(0, dur, 1 / rate): a = abs(a + r.normal(0, .009)); g = 1. if env is None else float(np.interp(a, *env)); [put(o, ting(r, r.choice(F) * r.uniform(.985, 1.015), r.uniform(.25, 1.) * g, .55), a * SR, v, r.uniform(-.35, .35), False) for _ in range(2)]
    return o
def stone(n, v=.7, r=None, dur=3.2):
    """편경: 옥돌 한 장. 맑고 낮고 곧다. 돌판의 휘는 모드 1 : 2.76 : 5.4 + 치는 뿔망치의 딱"""
    r = r or dice(n); f = hz(n); k = np.array([1, 1.0024, 1.53, 2.756, 4.08, 5.404, 7.6, 8.93]); T = np.array([2.6, 2.3, 1.0, 1.1, .6, .42, .25, .18]) * (400 / f) ** .25; A = np.array([1, .75, .22, .5, .2, .24, .12, .10]) * r.uniform(.85, 1.15, 8); y = modes(dur, f * k, T, A, r, .0005); q = S(.03); y[:q] += noise(q, r, 0, 800, 7000) * np.exp(-np.arange(q) / (SR * .002)) * .5; return edge(y * v / 2.6, .0003, .4)
def bell(dur, r, beat=2.2):
    """종 한 번. 성덕대왕신종의 부분음 64.07 168.52 360 477 을 본떴다. 두 소리의 차이 = 1/beat 이라 여운이 beat 초마다 되살아난다.
    128·256 은 작은 스피커를 위한 배음. 치는 순간: 통나무(당목)가 쇠에 닿는 둔한 나무 소리"""
    d = 1 / beat; L = [(64.07, 60., 1.05, .92), (128.14, 34., .62, .9), (171.41, 15., .60, .75), (256.4, 17., .34, .85), (360.2, 6.5, .30, .6), (385.8, 9., .13, .8), (477.3, 5.2, .24, .5), (546., 3.4, .13, .4), (677., 2.8, .12, .4), (846., 2.2, .10, .4), (1012., 1.8, .08, .3), (1210., 1.4, .07, .3), (1503., 1.1, .055, .3), (1880., .8, .045, .2), (2380., .55, .035, .2), (3050., .4, .025, .2)]
    n = S(dur); t = np.arange(n) / SR; o = np.zeros((2, n))
    for i, (f, T, a, m) in enumerate(L):
        e = a * np.exp(-6.908 * t / T) * (1 - np.exp(-t / (.0012 if f > 300 else .004)));  q = r.uniform(.0, .5) if f > 300 else 0.
        for c, s in ((0, -1), (1, 1)): o[c] += e * (np.sin(TAU * f * t + s * q) + m * np.sin(TAU * (f + d) * t + s * q)) / (1 + m)
    k = S(.16); w = modes(.16, [118, 205, 322, 540, 860], [.13, .1, .07, .045, .03], [1., .9, .7, .4, .25]) * .9 + noise(k, r, -3, 90, 1900) * np.exp(-np.arange(k) / (SR * .012)) * .42; o[:, :k] += w; return o * .5
# ---------------------------------------------------------------- 시계
def tick(r=None, v=1., shiver=True):
    """큰 시계의 마른 '틱' 하나: 놋쇠 톱니가 쇠 닻에 걸린다 + 나무 집의 아주 작은 '톡'. 뒤에 못 넘어가고 떠는 소리 둘(.03초 사이)"""
    r = r or dice('tick'); o = np.zeros(S(.20)); q = S(.0075)
    def one(p, g, body, w):
        y = modes(.10, np.array([1240, 2380, 3510, 4920, 7050, 9300]) * p, [.034, .030, .024, .017, .011, .008], np.array([.42, 1., .85, .62, .36, .2]) * w, ph=np.zeros(6)); y += body * modes(.10, np.array([286, 574, 910]), [.060, .046, .034], [.62, .55, .42], ph=np.zeros(3)); m = S(.004); y[:m] += noise(m, r, 1, 2200, 12000) * ex(m, .0006) * .42 * w; return y * g
    for t, p, g, b, w in ((0, 1.07, .13, .1, 1.), (.0075, 1., 1., 1., 1.)) + (((.0375, 1.10, .19, .12, .9), (.0675, 1.16, .095, .05, .9)) if shiver else ()): y = one(p, g, b, w); i = S(t); m = min(len(y), len(o) - i); o[i:i + m] += y[:m]
    return edge(o, .0004, .04) * v * .42, q                      # q: 큰 '틱' 이 있는 표본 자리
def click(r, p=1., v=1., wood=.0, dur=.030):
    """톱니 하나: 쇠 혀가 놋쇠 바퀴의 이를 넘는다. p 는 조여든 만큼 높아진다"""
    y = modes(dur, np.array([1390, 2510, 3870, 5560, 7600]) * p * r.uniform(.985, 1.015, 5), [.020, .016, .012, .009, .007], np.array([.75, 1., .72, .42, .24]) * r.uniform(.75, 1.25, 5), ph=np.zeros(5)); m = S(.003); y[:m] += noise(m, r, .5, 1800, 11000) * ex(m, .0007) * .45
    if wood: y += wood * modes(dur, np.array([330, 545, 830]) * p ** .5, [.040, .032, .024], [.8, .7, .45], ph=np.zeros(3))
    return edge(y, .0003, .006) * v * .3
def clunk(r, v=1.):
    """철컥: 무거운 쇠 빗장이 나무 틀에 들어가 박힌다. '철'(걸쇠가 미끄러진다) .062초 뒤에 '컥'. 울림은 .16초 안에 끊긴다. -> (소리, '컥' 의 표본 자리)"""
    lead = .062; N = S(lead + .30); o = np.zeros((2, N)); a = S(lead); t = np.arange(N - a) / SR
    y = modes(.06, [1720, 2790, 4260, 6350, 8800], [.055, .045, .032, .022, .015], [.8, 1., .8, .55, .3], r); put(o, y * .20, 0, 1., -.12, False); m = S(.046); z = svf(noise(m, r, .5, 900, 12000), np.linspace(2300, 5200, m), 1.6) * np.linspace(.25, 1, m) ** 2 * (.6 + .4 * np.sin(TAU * 210 * np.arange(m) / SR)); put(o, z * .16, S(.010), 1., .1, False)                 # 철: 쇠가 미끄러진다
    ph = TAU * (47 * t + (190 - 47) * .020 * (1 - np.exp(-t / .020))); sub = np.sin(ph) * np.exp(-t / .085) * 1.25 + .5 * np.sin(2 * ph + .2) * np.exp(-t / .06) + .34 * np.sin(3 * ph) * np.exp(-t / .045); iron = modes(.26, [143, 214, 297, 438, 655, 921, 1370, 1980, 2850, 4100], [.30, .28, .26, .22, .19, .15, .12, .09, .06, .04], [.7, .9, 1., 1., .85, .75, .62, .46, .34, .22], r); wood = modes(.26, [96, 172, 268, 391, 560], [.20, .17, .14, .11, .08], [1., 1., .8, .6, .45], ph=np.zeros(5)); m = S(.030); crack = np.zeros(N - a); crack[:m] = noise(m, r, -.5, 350, 11000) * ex(m, .0035) * 1.5; k = min(len(iron), N - a)
    y = sub * 1.15 + crack; y[:k] += iron[:k] * .62 + wood[:k] * .9; g = 1 - smooth(.085, .165, t); y = 1.5 * np.tanh(y * 1.25) * g; w = modes(.2, [1130, 1690, 2440, 3300], [.12, .1, .08, .05], [.5, .5, .4, .3], r); e = np.zeros(N - a); e[:len(w)] = w; e *= g * .22; o[:, a:] += np.stack([y + e, y - e]); return o * v, a
