"""small.py : 손짓에 답하는 작은 소리 s-santa, s-yaho, s-crunch (각 20KB 까지), 12장의 손글씨 s12-pencil, 등이 밝아지는 s-lamp"""
from last import *
def santa(r):
    """방울 + 휙: 왼쪽에서 오른쪽으로 0.85초"""
    n = S(1.5); w = new(n); m = S(1.35); s = sleigh(1.35, r, 38., 1.1, None); s = (s if s.ndim == 1 else s.mean(0))[:m]; t = np.arange(m) / SR; e = np.minimum(1, t / .05) * (.6 + .5 * np.exp(-((t - .38) / .2) ** 2)) * np.exp(-np.maximum(t - .55, 0) / .17); dop = 1 + .06 * np.tanh((.40 - t) * 6); s = np.interp(np.cumsum(dop) - dop[0], np.arange(m), s) * e; p = np.clip(-.9 + 2.1 * t / .85, -1, 1); a = (p + 1) * math.pi / 4; put(w, np.stack([s * np.cos(a), s * np.sin(a)]) * 1.4, 0, 1., None, False)
    g = gust(.95, r, 420, 3300, 700, 1., .42, 2., -.6).mean(0); q = np.arange(g.size) / SR; a = (np.clip(-.9 + 2.1 * q / .85, -1, 1) + 1) * math.pi / 4; put(w, np.stack([g * np.cos(a), g * np.sin(a)]), 0, 1.0, None, False)
    for i in range(12): v = r.random(); put(w, ting(r, hz(('D7', 'E7', 'G7', 'A7', 'B6')[r.integers(5)]), .26 * (1 - .5 * v), .7), S(.30 + .65 * v), .16, -.2 + 1.1 * v, False)
    return w + verb(w, 'snow', False)[:, :n] * .30
def yaho(r):
    """거-제-야-호! 짧게 둘, 길게 둘. 메아리는 '야-호' 만 .36초와 .74초에 작게, 오른쪽으로 멀어지며 돌아온다 (deck/src/pages/p06.js 의 FAR)"""
    import foley as F
    n = S(2.5); o = new(n); y, E = F.geoje(r, 1.4, True); put(o, y, 0, 1., -.25, False); [put(o, e, S(t), 1., p, False) for (t, e), p in zip(E, (.10, .45))]; return o + verb(o, 'valley', False)[:, :n] * .26
def pencil(r):
    """12장의 손글씨(파란 볼펜): 획마다 그 길이만큼. 톡 닿아 눌러 긋고 가볍게 뗀다. 볼이 구르는 매끈한 슥 소리 + 종이와 책상의 울림. 파일의 0초 = 첫 획(r .40)"""
    import json, foley as F
    d = json.loads((Y / 'deck/.build/p12-strokes.json').read_text()); K = d['strokes']; n = S(max(k['to'] for k in K) - d['start'] + 1.); e, f, src = np.zeros(n), np.full(n, 2300.), noise(n, r, -.25, 250, 12000); taps = np.zeros(n)
    for i, k in enumerate(K):
        a = S(k['from'] - d['start']); m = max(S(.005), S(k['to'] - k['from'])); u = np.arange(m) / m; down = i % 2 == 0; press = (1. if down else .74) * r.uniform(.8, 1.12) * (1.15 if i in (0, len(K) - 1) else 1.); g = (1 - .62 * u ** .8) * np.minimum(1, np.arange(m) / S(.0022)) * np.minimum(1, (m - np.arange(m)) / S(.004)); e[a:a + m] = np.maximum(e[a:a + m], g * press); f[a:a + m] = (1950 if down else 2750) * r.uniform(.86, 1.16) * (1 + .28 * np.sin(np.pi * u))
        h = F.hit(r, r.uniform(190, 236), .010, 1.2, .006, .35, 2400) * press; j = min(len(h), n - a); taps[a:a + j] += h[:j] * (.34 if m > S(.03) else .18); h = F.hit(r, r.uniform(1180, 1520), .0035, 1.1, .003, .3, 5200) * press; j = min(len(h), n - a); taps[a:a + j] += h[:j] * (.15 if m > S(.03) else .07)
    grain = .52 + .48 * lfo(n, r, 180, 950, .05); fib = np.zeros(n); q = r.integers(0, n, int(n / SR * 420)); fib[q] = r.exponential(1., len(q)) * r.choice([-1, 1], len(q)); x = np.tanh((src * grain + fib * .8) * .8) * e
    y = svf(x, f, 1.0) + .18 * svf(x, 6200., 1.3) + .42 * svf(x, 1150., 1.4); ring = sum(svf(x, c, q_) * g for c, q_, g in ((212., 7., 1.5), (335., 6., 1.2), (560., 5., .8), (905., 5., .5))); o = new(n); y = y + ring * 1.6 + taps; c = 6.0 * np.sqrt(np.mean(y[e > .05] ** 2)); put(o, c * np.tanh(y / c), 0, 1., -.30, False)
    end = S(K[-1]['to'] - d['start']); put(o, F.lay_(.3, (0, F.hit(r, 640, .010, 1.1, .005, .3, 4000), .5), (0, F.hit(r, 205, .018, 1.2, .008, .1, 1200), .6), (.045, F.hit(r, 700, .008, 1.1, .005, .2, 4000), .22), (.08, F.hit(r, 690, .007, 1.1, .005, .2, 4000), .12)), end + S(.17), .30, -.22, False)      # 펜을 내려놓는다
    return o + verb(o, 'room', False)[:, :n] * .22
def lamp(r):
    """'나'의 등이 확 밝아진다(훅): 불이 한 번 크게 숨을 쉬고 빛 웅덩이가 열린다. 첫 종이 그림이 미끄러져 와 나무 걸쇠에 딸깍. 파일의 0초 = 첫 장면이 시작하기 .62초 전 (sound.js 의 OPEN)"""
    import foley as F
    n = S(1.15); o = new(n); t = np.arange(n) / SR; e = smooth(0, .17, t) * (.18 + .82 * np.exp(-np.maximum(0, t - .21) / .10)) * (1 - smooth(.42, .95, t)); f = roar(n, r, 70, 1500, (5, 24)); fc = 380 + 2300 * e ** 1.3; put(o, np.stack([svf(c, fc, .8, 'lp') for c in f]) * e, 0, 1., None, False)
    g = gust(.40, r, 210, 1050, 330, .9, .36, 1.7, -2.2); put(o, g, S(.0), .75, None, False); put(o, F.hit(r, 74, .045, 1.2, .03, .0, 400), S(.05), .30, 0, False)                                                    # 훅
    put(o, crackle(S(.9), r, 30, .5, False, env=np.interp(np.arange(S(.9)) / SR, [0, .08, .3, .9], [0, 1.6, .7, .15])), S(.03), .55, 0, False)
    y, c, at = F.wheel(r, .6); y = y[S(.32):]; put(o, edge(y, .05, .03) * db(-9 - F.lev(y) + F.lev(o.mean(0))), S(.20), 1., .10, False); put(o, c * db(-6.5 - F.lev(c) + F.lev(o.mean(0))), S(.62 - .064), 1., .10, False)                      # 첫 그림이 와서 멎는다
    return o + verb(o, 'room', False)[:, :n] * .20
def bite(r):
    """와삭: 바삭한 올 -> 쫀득 -> 부스러기"""
    n = S(.95); o = new(n)
    for t, v, p, d in ((0, 1.2, -.2, .24), (.045, 1., .25, .20), (.13, .75, -.4, .2), (.22, .6, .4, .16), (.33, .4, 0, .14)): put(o, crunch(r, v, d, 5, 1.3), S(t), 1., p, False)
    put(o, skin(150, .12, .5, r, .5, .012, .08, 1500, .3), 0, .6, 0, False); m = S(.16); t = np.arange(m) / SR; q = svf(noise(m, r, -1, 120, 5000), 420 + 900 * np.sin(np.pi * t / .16), 3.) * np.sin(np.pi * t / .16) ** 2; put(o, q, S(.40), .5, 0, False)
    for i in range(14): put(o, modes(.05, np.array([2300, 3900, 6100]) * r.uniform(.7, 1.3), [.018, .012, .008], [1, .7, .5], r), S(.12 + .6 * r.random() ** 1.4), .10, r.uniform(-.8, .8), False)
    return o + verb(o, 'room', False)[:, :n] * .18
ALL = {'s-santa': (santa, -15.5, 96, .30), 's-yaho': (yaho, -16., 56, .5), 's12-pencil': (pencil, -26., 64, .05), 's-crunch': (bite, -15.5, 96, .12), 's-lamp': (lamp, -24., 64, .15)}
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: f, M_, kb, end = ALL[k]; y = fin(f(dice(k)), M_, end); save(k, y); b = mp3(WAV / f'{k}.wav', MEDIA / f'{k}.mp3', kb); I, Mx = lufs(y); say(f'{k} {y.shape[1] / SR:.2f}s I {I:.1f} M {Mx:.1f} tp {tp(y):.1f} {b} bytes')
