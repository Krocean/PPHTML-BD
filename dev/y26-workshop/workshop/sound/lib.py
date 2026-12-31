"""lib.py : 소리의 연장통. 전부 계산(numpy + scipy.fft + numba)이다. 녹음은 하나도 없다.

시간  한 걸음 = 점4분음표 = 2/3초 = 29400표본, 한 마디(9/8) = 2초, 되풀이 = 여섯 마디 = 12초 = 529200표본 (44.1kHz 에서 모두 딱 떨어진다)
조율  모든 장의 낮은 '레'(D2) = 13장 종의 기본음 64.297Hz. 일 년 내내 깔린 한 음이 마지막에 울리는 종의 음이다
음    레 미 솔 라 시 (평조). 아리랑은 솔 라 도 레 미 = 레 미 솔 라 시
고리  되풀이는 처음부터 고리로 만든다: 사건은 끝을 넘으면 앞으로 감기고(put wrap), 거르기와 울림도 고리 FFT 로 한다. 그래서 이음매가 없다"""
import os
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS'): os.environ[k] = '1'
import math, time, zlib, subprocess, sys
from pathlib import Path
import numpy as np, scipy.fft as sf
from numba import njit
HERE = Path(__file__).resolve().parent; Y = HERE.parent; WAV = HERE / 'wav'; LOOK = HERE / 'look'; MEDIA = Y / 'deck/media'
SR = 44100; E8 = 9800; BEAT = 3 * E8; BAR = 9 * E8; LOOP = 6 * BAR; TAU = 2 * math.pi; T0 = time.time()
PRE = .6                                                       # 되풀이 파일 앞뒤에 붙는 여분(초) = deck/src/sound.js 의 LEAD
def say(*a): print(f'{time.time() - T0:6.1f}s', *a, flush=True)
def dice(name): return np.random.default_rng(zlib.crc32(str(name).encode()))
def db(d): return 10. ** (d / 20)
def S(t): return int(round(t * SR))
D2 = 64.2972; STEP = dict(C=-2, D=0, E=2, F=3, G=5, A=7, B=9)
def hz(n):
    """'D4' 'F#3' 또는 헤르츠"""
    if not isinstance(n, str): return float(n)
    s = STEP[n[0]] + (1 if '#' in n else 0); return D2 * 2 ** ((12 * (int(n[-1]) - 2) + s) / 12)
def smooth(a, b, x): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)

# ------------------------------------------------------------------ 거르개 (biquad 를 주파수에서 곱한다. wrap 이면 고리)
def _bq(kind, f, q=.7071, g=0.):
    w = TAU * min(f, SR * .49) / SR; c, s = math.cos(w), math.sin(w); al = s / (2 * q); A = 10 ** (g / 40)
    if kind == 'lp': b = [(1 - c) / 2, 1 - c, (1 - c) / 2]; a = [1 + al, -2 * c, 1 - al]
    elif kind == 'hp': b = [(1 + c) / 2, -1 - c, (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]
    elif kind == 'bp': b = [al, 0, -al]; a = [1 + al, -2 * c, 1 - al]
    elif kind == 'pk': b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    else:
        k = 2 * math.sqrt(A) * al; m = 1 if kind == 'ls' else -1
        b = [A * ((A + 1) - m * (A - 1) * c + k), m * 2 * A * ((A - 1) - m * (A + 1) * c), A * ((A + 1) - m * (A - 1) * c - k)]; a = [(A + 1) + m * (A - 1) * c + k, -m * 2 * ((A - 1) + m * (A + 1) * c), (A + 1) + m * (A - 1) * c - k]
    return b, a
_RESP = {}
def resp(specs, nf):
    key = (tuple(specs), nf)
    if key in _RESP: return _RESP[key]
    z = np.exp(-1j * TAU * np.arange(nf // 2 + 1) / nf); h = np.ones(nf // 2 + 1, complex)
    for s in specs: b, a = _bq(*s); h *= (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    if len(_RESP) > 40: _RESP.clear()
    _RESP[key] = h; return h
def fx(x, *specs, wrap=False):
    n = x.shape[-1]; nf = n if wrap else sf.next_fast_len(n + min(max(4096, n // 4), 22050), True); return sf.irfft(sf.rfft(x, nf) * resp(specs, nf), nf)[..., :n]
@njit(cache=True, fastmath=True)
def _svf(x, g, k, lp, bp):
    a = 0.; b = 0.
    for i in range(x.shape[0]):
        G = g[i]; K = k[i]; a1 = 1 / (1 + G * (G + K)); a2 = G * a1; v3 = x[i] - b; v1 = a1 * a + a2 * v3; v2 = b + a2 * a + G * a2 * v3; a = 2 * v1 - a; b = 2 * v2 - b; lp[i] = v2; bp[i] = v1 * K
def svf(x, fc, q=.7, out='bp', wrap=False):
    """가운데 주파수가 움직이는 거르개. fc, q 는 수 또는 표본마다의 배열"""
    n = len(x); fc = np.broadcast_to(np.clip(np.asarray(fc, float), 15, SR * .46), (n,)); k = np.broadcast_to(1 / np.asarray(q, float), (n,)); g = np.tan(math.pi * fc / SR)
    if wrap: x, g, k = np.concatenate([x, x]), np.concatenate([g, g]), np.concatenate([k, k])
    l = np.empty(len(x)); b = np.empty(len(x)); _svf(np.ascontiguousarray(x, float), np.ascontiguousarray(g), np.ascontiguousarray(k), l, b); r = b if out == 'bp' else l if out == 'lp' else x - b - l; return r[-n:]

# ------------------------------------------------------------------ 잡음과 느린 흔들림
def noise(n, r, tilt=0., lo=0., hi=0.):
    """고리로 이어지는 잡음(크기 1). tilt: 옥타브마다 dB(-3 = 분홍, -6 = 갈색). lo, hi: 부드러운 끝"""
    f = np.arange(n // 2 + 1) * SR / n; m = np.zeros(len(f)); m[1:] = (np.maximum(f[1:], 12) / 1000) ** (tilt / 6.0206); m[:max(2, int(15 * n / SR))] = 0
    if lo: m *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4)
    if hi: m *= 1 / np.sqrt(1 + (f / hi) ** 4)
    x = sf.irfft(m * (r.standard_normal(len(f)) + 1j * r.standard_normal(len(f))), n); return x / np.sqrt(np.mean(x * x) + 1e-20)
def noise2(n, r, *a, same=.3, **k): c = noise(n, r, *a, **k) * math.sqrt(same); s = math.sqrt(1 - same); return np.stack([c + s * noise(n, r, *a, **k), c + s * noise(n, r, *a, **k)])
def lfo(n, r, slow=.08, fast=1., p=1., lo=0., hi=1.):
    """고리로 이어지는 느린 무작위 물결 lo..hi. slow..fast 헤르츠, 빠를수록 fast^-p 로 약하다"""
    ks = np.arange(max(1, int(round(slow * n / SR))), max(2, int(round(fast * n / SR))) + 1); X = np.zeros(n // 2 + 1, complex); X[ks] = (r.standard_normal(len(ks)) + 1j * r.standard_normal(len(ks))) / ks ** p; x = sf.irfft(X, n); a, b = x.min(), x.max(); return lo + (hi - lo) * (x - a) / (b - a + 1e-12)
def curve(n, pts, exp=False):
    """(초, 값) 을 잇는다. exp 면 배율로(음높이·데시벨)"""
    x = np.arange(n) / SR; px, py = np.array(pts, float).T; return np.exp(np.interp(x, px, np.log(np.maximum(py, 1e-7)))) if exp else np.interp(x, px, py)
def soft(n, pts):
    """(초, 값) 을 둥글게 잇는다"""
    x = np.arange(n) / SR; o = np.full(n, float(pts[0][1])); [np.copyto(o, a[1] + (b[1] - a[1]) * smooth(a[0], b[0], x), where=x >= a[0]) for a, b in zip(pts, pts[1:])]; return o
def edge(x, a=.002, r=.01):
    x = np.array(x, float); n = x.shape[-1]; i, o = min(n, max(1, S(a))), min(n, max(1, S(r))); x[..., :i] *= .5 - .5 * np.cos(np.pi * np.arange(i) / i); x[..., n - o:] *= .5 + .5 * np.cos(np.pi * (np.arange(o) + 1) / o); return x

# ------------------------------------------------------------------ 놓기: 자리, 크기, 왼쪽 오른쪽
def pan(x, p):
    """p -1..1. 크기와 귀 사이의 작은 시간 차(최대 0.45ms)로"""
    a = (np.clip(p, -1, 1) + 1) * math.pi / 4; d = int(round(abs(p) * 20)); l, r = x * math.cos(a) * 1.4142, x * math.sin(a) * 1.4142
    if d: (l, r) = (np.concatenate([np.zeros(d), l]), np.concatenate([r, np.zeros(d)])) if p > 0 else (np.concatenate([l, np.zeros(d)]), np.concatenate([np.zeros(d), r]))
    return np.stack([l, r])
def put(buf, x, at, g=1., p=None, wrap=True):
    """buf(2,N) 의 at 표본 자리에 더한다. wrap 이면 고리로 감긴다"""
    x = np.asarray(x); x = (pan(x, p or 0.) if x.ndim == 1 else x) * g; n = buf.shape[1]; at = int(round(at)); m = x.shape[1]
    if not wrap: a, b = max(0, at), min(n, at + m); (b > a) and buf.__setitem__((slice(None), slice(a, b)), buf[:, a:b] + x[:, a - at:b - at]); return buf
    at %= n; i = 0
    while i < m: k = min(n - at, m - i); buf[:, at:at + k] += x[:, i:i + k]; i += k; at = 0
    return buf
def new(n=LOOP): return np.zeros((2, n))

# ------------------------------------------------------------------ 울림: 띠마다 다르게 스러지는 잡음 + 첫 되울림
_IR = {}
ROOMS = dict(                                                  # 길이(1kHz 에서 60dB 스러지는 초), 낮은 쪽 배, 높은 쪽 배, 첫 되울림(ms, 세기), 앞 틈(ms)
    lantern=(2.7, 1.25, .34, [(23, .5), (41, .42), (67, .34), (97, .26), (131, .2)], 14), hall=(2.9, 1.15, .45, [(17, .4), (29, .36), (43, .3), (61, .25)], 22), field=(1.1, .8, .5, [(37, .3), (83, .22), (190, .16)], 8),
    dock=(3.3, 1.0, .55, [(31, .6), (74, .5), (118, .42), (236, .38), (354, .24)], 10), stadium=(2.6, 1.1, .4, [(52, .4), (148, .4), (262, .32), (391, .2)], 30), square=(1.7, 1., .4, [(64, .34), (171, .34), (243, .2)], 20), valley=(4.6, 1.2, .3, [(210, .3), (480, .26), (760, .18)], 40), space=(6.5, 1.3, .22, [], 30), room=(.45, 1., .6, [(5, .5), (9, .4), (14, .35), (21, .3)], 2), snow=(1.5, .7, .3, [(33, .2)], 12))
def ir(name):
    if name in _IR: return _IR[name]
    T, lo, hi, early, pre = ROOMS[name]; r = dice('ir' + name); n = S(T * max(lo, 1) * 1.05 + .1); t = np.arange(n) / SR; out = np.zeros((2, n)); ed = [30, 180, 420, 900, 1800, 3600, 7000, 15000]
    for a, b in zip(ed, ed[1:]):
        c = math.sqrt(a * b); u = math.log2(c / 1000); q = T * (lo ** min(1, -u / 2.5) if u < 0 else hi ** min(1, u / 3)); w = np.stack([noise(n, r, 0, a, b) for _ in 'lr']); out += w * np.exp(-6.908 * t / q) * math.sqrt(b - a) / (1 + (c / 6000) ** 2)
    out *= smooth(0, .012 + .004 * T, t); out /= np.sqrt((out ** 2).sum(1).mean()); p = S(pre / 1000); o = np.zeros((2, n + p)); o[:, p:] = out * .9
    for ms, g in early: [o.__setitem__((c, S(ms / 1000 * r.uniform(.93, 1.07))), o[c, S(ms / 1000)] + g * r.choice([-1, 1]) * .55) for c in (0, 1)]
    _IR[name] = o; return o
def conv(x, h, wrap=False, tail=True):
    n, m = x.shape[-1], h.shape[-1]
    if wrap:
        k = np.zeros((h.shape[0], n)) if h.ndim > 1 else np.zeros(n); i = 0
        while i < m: j = min(n, m - i); k[..., :j] += h[..., i:i + j]; i += j
        return sf.irfft(sf.rfft(x, n) * sf.rfft(k, n), n)
    nf = sf.next_fast_len(n + m, True); y = sf.irfft(sf.rfft(x, nf) * sf.rfft(h, nf), nf); return y[..., :n + m if tail else n]
def verb(x, room, wrap=True, tail=False):
    """젖은 소리만. x(2,N) 또는 (N)"""
    return conv(x if x.ndim == 2 else np.stack([x, x]), ir(room), wrap, tail)

# ------------------------------------------------------------------ 울리는 것들: 모드의 합
@njit(cache=True, fastmath=True)
def _modes(n, f, t60, a, ph, atk, out):
    for m in range(f.shape[0]):
        r = math.exp(-6.9078 / (t60[m] * 44100)); w = 2 * math.pi * f[m] / 44100; c = r * math.cos(w); s = r * math.sin(w); x = a[m] * math.cos(ph[m]); y = a[m] * math.sin(ph[m]); e = 1.; k = math.exp(-1 / (max(atk[m], 1e-5) * 44100))
        for i in range(n): x, y = c * x - s * y, s * x + c * y; e *= k; out[i] += y * (1 - e)
def modes(dur, f, t60, a, r=None, atk=0., ph=None):
    f = np.atleast_1d(np.asarray(f, float)); m = len(f); w = lambda v: np.array(np.broadcast_to(np.asarray(v, float), (m,))); k = f < SR * .45; o = np.zeros(S(dur)); p = w(ph) if ph is not None else (r.random(m) * TAU if r is not None else np.zeros(m)); _modes(len(o), f[k], w(t60)[k], w(a)[k], p[k], w(atk)[k], o); return o

# ------------------------------------------------------------------ 줄: 가야금 거문고 (고리 지연선. 손가락, 두 방향의 떨림, 농현, 오동나무 몸통)
@njit(cache=True, fastmath=True)
def _ks(exc, fr, b, g, out):
    L = 8192; buf = np.zeros(L); s = 0.; w = 0; pd = 0.; m = exc.shape[0]
    for i in range(out.shape[0]):
        f = fr[i]
        if i % 16 == 0: om = 2 * math.pi * f / 44100; pd = math.atan(b * math.sin(om) / (1 - b * math.cos(om))) / om
        p = w - (44100. / f - pd)
        if p < 0: p += L
        j = int(p); u = p - j; a = buf[(j - 1) & 8191]; c = buf[j & 8191]; d = buf[(j + 1) & 8191]; e = buf[(j + 2) & 8191]
        y = -u * (u - 1) * (u - 2) / 6 * a + (u + 1) * (u - 1) * (u - 2) / 2 * c - (u + 1) * u * (u - 2) / 2 * d + (u + 1) * u * (u - 1) / 6 * e
        s = (1 - b) * y + b * s; v = (g ** (44100. / f)) * s + (exc[i] if i < m else 0.); buf[w] = v; out[i] = v; w = (w + 1) & 8191
def _damp(f, t1, t2, fh=2200.):
    """바탕음이 t1 초, fh 가 t2 초에 스러지게 하는 한 극의 b"""
    k = 60 / (t2 * f) - 60 / (t1 * f); q = 10 ** (-max(k, 1e-4) / 10); w = 1 - math.cos(TAU * fh / SR); z = 2 * w * q / (1 - q); return float(np.clip((2 + z - math.sqrt((2 + z) ** 2 - 4)) / 2, .001, .97))
def body(kind):
    """몸통의 울림: 나무 판과 속 빈 통의 짧은 모드들"""
    if ('b', kind) in _IR: return _IR['b', kind]
    r = dice('body' + kind); F, Q, A = dict(gaya=([98, 187, 236, 318, 402, 517, 655, 812, 1010, 1290, 1640, 2150, 2900, 3900], (.16, .035), 1.), geo=([72, 118, 164, 221, 305, 398, 520, 690, 905, 1200, 1700, 2500], (.22, .04), 1.))[kind]
    F = np.array(F) * r.uniform(.98, 1.02, len(F)); T = Q[0] * (F[0] / F) ** .55 + Q[1]; h = modes(.3, F, T, A * r.choice([-1, 1], len(F)) * (F / 400) ** -.15 * r.uniform(.6, 1.2, len(F)) * F / 26000, ph=np.zeros(len(F))); h[0] += .62; _IR['b', kind] = h; return h
def pluck(n, dur=3., v=.7, kind='gaya', vib=None, bend=None, r=None, bright=1., snap=None):
    """뜯는 줄. vib=(시작 초, 빠르기, 깊이 센트) 농현, bend=[(초, 센트), ...] 밀고 흘러내리기"""
    r = r or dice(n); f = hz(n) * 2 ** (r.normal(0, 2.) / 1200); N = S(dur); t = np.arange(N) / SR; c = np.zeros(N) if not bend else curve(N, bend)
    if vib: a, q, d = vib; w = np.maximum(t - a, 0); c = c + d * (.5 - .5 * np.cos(TAU * q * w * (1 + .04 * np.sin(w * 2.1)))) * smooth(0, .35, w) * np.exp(-w * .35)
    geo = kind == 'geo'; c = c + 14 * v * v * np.exp(-t / .035); fr = f * 2 ** (c / 1200)
    lo, hi = ((3.4, .55) if geo else (3.2 * (260 / f) ** .45, .62)); D = SR / f; k = int(D * (.11 if geo else .135 + .02 * r.normal())); m = S(.03) + k; e = np.zeros(m); e[2] = 1.
    fc = (700 if geo else 620) + f * 1.2; e = fx(e, ('lp', min(fc * (.6 + .8 * v), 9000), .5), ('lp', (2600 + 5200 * v * v) * bright, .6)); w = noise(m, r, -2, 400, 6500) * np.exp(-np.arange(m) / (SR * (.006 if geo else .0028))) * (.030 if geo else .010) * (1 + v); e = e / np.abs(e).max() + w; e = e - .82 * np.concatenate([np.zeros(k), e[:-k]]); o = np.zeros(N); o2 = np.zeros(N)
    g = lambda T: 10 ** (-3 / (T * SR)); _ks(e, fr, _damp(f, lo * .42, hi * .55), g(lo * .42), o); _ks(e, fr * 2 ** (1.1 / 1200), _damp(f, lo, hi), g(lo), o2); y = .72 * o + .42 * o2; y = conv(y, body(kind), tail=False)
    if geo or snap: q = S(.09); y[:q] += (noise(q, r, -3, 180, 3800) * np.exp(-np.arange(q) / (SR * .009)) + 1.6 * modes(q / SR, [172, 263, 415, 760], [.07, .06, .045, .03], [.5, .5, .35, .2])[:q]) * (.16 if geo else snap) * v
    y = fx(y, ('hp', 45, .7), ('pk', 330, 1.1, 2.), ('hs', 5200, .7, -4)); return edge(y * v ** 1.15 / max(np.abs(y).max(), 1e-9), .0004, .12)

# ------------------------------------------------------------------ 가죽: 장구 북 큰북
def skin(f, dur, v=.8, r=None, drop=.35, td=.028, t60=.6, hard=1500., slap=.12, ring=1., wood=0., snap=0.):
    """둥근 막의 모드들. 처음에 조금 높다가 내려앉는다. hard: 채의 단단함(Hz), slap: 치는 순간의 잡음, wood: 통의 울림"""
    r = r or dice(f); N = S(dur); t = np.arange(N) / SR; R = np.array([1, 1.59, 2.14, 2.30, 2.65, 2.92, 3.16, 3.50, 4.06, 4.60, 5.13]); A = np.array([1, .55, .34, .30, .2, .17, .13, .1, .08, .06, .05]) * r.uniform(.6, 1.35, 11); A[0] = 1.; A = A * np.exp(-f * R / hard) * np.where(R > 1, ring, 1)
    ph = TAU * f * (t + drop * td * (1 - np.exp(-t / td))); y = np.zeros(N)
    for q, a in zip(R, A): y += a * np.sin(ph * q * r.uniform(.992, 1.008) + (0 if q == 1 else r.random() * .8)) * np.exp(-6.908 * t / (t60 * q ** -1.1))
    y *= smooth(0, .0016, t); m = S(.09); w = noise(m, r, -2, 120, hard * 2.2) * np.exp(-np.arange(m) / (SR * .0075)); y[:m] += w * slap
    if wood: y += wood * modes(dur, np.array([212, 337, 521, 790, 1130]) * r.uniform(.98, 1.02), [.09, .07, .05, .04, .03], [.6, 1, .7, .4, .25])
    if snap: m = S(.05); y[:m] += snap * noise(m, r, 1, 1800, 8500) * np.exp(-np.arange(m) / (SR * .0042))
    return edge(y * v, .0003, .04)
def kung(v=.8, r=None): return skin(r.uniform(.985, 1.015) * 96.4, .9, v, r, .30, .030, .62, 1100, .13, .8, wood=.12)                              # 장구 왼쪽 두꺼운 가죽 '쿵' (라에 가깝게)
def deok(v=.6, r=None): return skin(r.uniform(.98, 1.02) * 343., .35, v * .55, r, .10, .012, .17, 5200, .30, 1.1, wood=.16, snap=.42)             # 오른쪽 얇은 가죽 '덕'
def buk(v=.8, r=None): return skin(r.uniform(.985, 1.015) * 64.3, 1.5, v, r, .42, .034, 1.0, 900, .11, 1., wood=.20)                             # 북 '둥' (레)
def keunbuk(v=.9, r=None): return skin(r.uniform(.99, 1.01) * 48.2, 2.4, v, r, .55, .045, 1.7, 620, .10, 1.15, wood=.10)                         # 큰북

# ------------------------------------------------------------------ 쇠: 징 꽹과리 망치
def jing(v=.8, r=None, dur=6.5):
    r = r or dice('jing'); f0 = 128.6; k = np.array([1, 1.51, 2.02, 2.49, 2.74, 3.17, 3.62, 4.05, 4.6, 5.2, 5.9, 6.6, 7.5, 8.4, 9.6, 11, 12.7, 14.6, 17, 20, 24]); m = len(k); F = f0 * k * r.uniform(.994, 1.006, m); T = 6.2 * k ** -.62; A = np.array([1, .62, .8, .4, .5, .36, .3, .3] + [.26 * (9 / (i + 9)) ** 1.6 for i in range(m - 8)]) * r.uniform(.7, 1.2, m); at = .004 + .13 * (k / 24) ** .6
    y = modes(dur, F, T, A, r, at) + .7 * modes(dur, F * (1 + .0042 * r.uniform(.4, 1.3, m)), T * .9, A, r, at); t = np.arange(len(y)) / SR; w = y * (1 + .10 * np.sin(TAU * 2.1 * t) * np.exp(-t / 2.4)); q = S(.12); w[:q] += noise(q, r, -4, 90, 1500) * np.exp(-np.arange(q) / (SR * .012)) * .5; return edge(w * v / 3.2, .001, .8)
def kkwaeng(v=.7, r=None, damp=1., dur=1.2):
    r = r or dice('kk'); k = np.array([1, 1.34, 1.77, 2.11, 2.62, 3.08, 3.71, 4.3, 5.2, 6.1, 7.3, 8.8, 10.4]); F = 612 * k * r.uniform(.992, 1.008, 13); T = .95 * damp * k ** -.55; A = np.array([.7, 1, .8, .95, .8, .75, .7, .55, .5, .42, .34, .25, .18]) * r.uniform(.6, 1.3, 13); y = modes(dur, F, T, A, r, .0006) + .6 * modes(dur, F * 1.006, T, A, r, .0006); q = S(.02); y[:q] += noise(q, r, 2, 2000, 9000) * np.exp(-np.arange(q) / (SR * .002)) * 1.4; return edge(y * v / 5, .0002, .1)
def hammer(n='G4', v=.8, r=None, dur=2.2):
    """쇠판을 치는 망치. 가장 굵은 울림이 n 의 음높이"""
    r = r or dice(n); f = hz(n); k = np.array([.5, 1, 1.0035, 1.62, 2.41, 2.76, 3.33, 4.18, 5.4, 6.37, 7.9, 9.4, 11.8]); F = f * k * r.uniform(.997, 1.003, 13); F[1] = f; F[2] = f * 1.0035; T = np.array([.5, 1.9, 1.7, 1.1, .9, 1.0, .6, .5, .42, .3, .22, .16, .11]); A = np.array([.35, 1, .7, .45, .5, .55, .4, .36, .3, .24, .2, .15, .1]) * r.uniform(.7, 1.25, 13); y = modes(dur, F, T, A, r, .0004); q = S(.03); y[:q] += noise(q, r, 1, 900, 9000) * np.exp(-np.arange(q) / (SR * .0022)) * 1.8; q = S(.12); y[:q] += modes(.12, [88, 141, 233], [.1, .08, .06], [1, .8, .6])[:q]; return edge(y * v / 3.6, .0002, .2)
def glass(n, v=.6, r=None, dur=4.):
    """맑은 얼음·유리"""
    r = r or dice(n); f = hz(n); k = np.array([1, 1.0016, 2.003, 2.76, 5.404, 8.933]); T = np.array([3.4, 3., 1.5, 1.3, .5, .22]) * (900 / f) ** .3; A = np.array([1, .7, .10, .26, .12, .05]) * r.uniform(.8, 1.2, 6); y = modes(dur, f * k, T, A, r, .0022); q = S(.02); y[:q] += noise(q, r, 3, 3500, 12000) * np.exp(-np.arange(q) / (SR * .0016)) * .10; return edge(y * v / 1.9, .0006, .3)

# ------------------------------------------------------------------ 켜고 부는 것들
@njit(cache=True, fastmath=True)
def _saws(f, det, vr, vd, vp, dr, dd, pl, pr, ph0, ve, out):
    n = f.shape[0]
    for v in range(det.shape[0]):
        ph = ph0[v]; c = 1.
        for i in range(n):
            if i % 32 == 0: t = i / 44100; c = 2 ** ((det[v] + ve[i] * vd[v] * math.sin(6.283185 * (vr[v] * t + vp[v])) + dd[v] * math.sin(6.283185 * (dr[v] * t + vp[v] * 3.1)) + .5 * dd[v] * math.sin(6.283185 * (dr[v] * 2.37 * t + vp[v] * 1.7))) / 1200)
            d = f[i] * c / 44100; ph += d
            if ph >= 1: ph -= 1
            s = 2 * ph - 1
            if ph < d: u = ph / d; s -= u + u - u * u - 1
            elif ph > 1 - d: u = (ph - 1) / d; s -= u * u + u + u + 1
            out[0, i] += s * pl[v]; out[1, i] += s * pr[v]
def saws(f, r, n=8, det=7., vib=(5.4, 11.), drift=5., width=.7, at=0., ve=None):
    """어긋난 톱니파 여럿 = 여러 사람. f: 표본마다의 음높이"""
    N = len(f); a = (np.clip(at + width * r.uniform(-1, 1, n), -1, 1) + 1) * math.pi / 4; o = np.zeros((2, N)); ve = np.ones(N) if ve is None else ve; _saws(np.ascontiguousarray(f, float), r.normal(0, det, n), vib[0] * r.uniform(.88, 1.12, n), vib[1] * r.uniform(.6, 1.4, n), r.random(n), r.uniform(.11, .33, n), drift * r.uniform(.5, 1.5, n), np.cos(a) / math.sqrt(n), np.sin(a) / math.sqrt(n), r.random(n), ve, o); return o * 1.2
BOW = dict(bass=[('lp', 900, .6), ('pk', 110, 1.2, 4), ('pk', 260, 1.4, 3)], cello=[('pk', 240, 1.6, 4), ('pk', 430, 2., 3), ('pk', 680, 1.5, -3), ('pk', 1250, 1.2, 2), ('lp', 2600, .55)], viola=[('pk', 330, 1.6, 4), ('pk', 620, 1.8, 3), ('pk', 1150, 1.6, 2), ('lp', 3200, .55)], violin=[('hp', 190, .7), ('pk', 290, 2., 3), ('pk', 530, 1.8, 3.5), ('pk', 1050, 1.5, -2), ('pk', 2600, 1.2, 3.5), ('lp', 4400, .6)])
def bowed(n, dur, sec='cello', v=.6, r=None, voices=9, att=.5, rel=.7, swell=None, glide=None):
    """현 한 무리의 한 음. 세게 켤수록 밝다"""
    r = r or dice((n, sec)); N = S(dur); t = np.arange(N) / SR; f = np.full(N, hz(n)) * (2 ** (curve(N, glide) / 1200) if glide else 1.); e = smooth(0, att, t) * (1 - smooth(dur - rel, dur, t)); e = e * (swell(t / dur) if swell else (.82 + .18 * np.sin(np.pi * np.clip(t / dur, 0, 1)))); y = saws(f, r, voices, 6.5, (5.3, 12.), 4.5, .55, dict(bass=.25, cello=.3, viola=.05, violin=-.35)[sec], smooth(.15, .9, t)); y = y * (1 + .05 * lfo(N, r, 1.5, 7, .3, -1, 1)); a = fx(y, *BOW[sec]); b = fx(y, *BOW[sec][:-1], ('lp', 1300 if sec in ('bass', 'cello') else 1900, .6)); k = np.clip(e * v * 1.5, 0, 1); y = b * (1 - k) + a * k; y += fx(noise2(N, r, -1.5), ('bp', 2400, .8)) * .020 * v; return y * e * v * .5
VOW = dict(a=[(760, 80, 1.), (1180, 95, .55), (2750, 140, .22), (3500, 180, .12)], o=[(430, 65, 1.), (800, 80, .42), (2600, 130, .10), (3300, 170, .06)], u=[(340, 60, 1.), (690, 80, .28), (2450, 130, .05), (3200, 170, .03)], eo=[(600, 75, 1.), (1020, 90, .45), (2600, 140, .14), (3400, 180, .08)])
def voice(y, vowel='a', scale=1., wrap=False):
    """목소리의 울림(여러 봉우리를 나란히)"""
    n = y.shape[-1]; nf = n if wrap else sf.next_fast_len(n + 4096, True); Y_ = sf.rfft(y, nf); h = 0
    for f, bw, g in VOW[vowel]: h = h + g * resp((('bp', f * scale, f / bw),), nf)
    return sf.irfft(Y_ * (h + .015) * resp((('lp', 4200, .6),), nf), nf)[..., :n]
def choir(n, dur, vowel='u', v=.5, r=None, voices=10, att=.9, rel=1.2, high=False, breath=.03, swell=None, glide=None, width=.9):
    """여럿이 한 모음으로. 노랫말은 없다"""
    r = r or dice((n, vowel)); N = S(dur); t = np.arange(N) / SR; f = np.full(N, hz(n)) * (2 ** (curve(N, glide) / 1200) if glide else 1.); y = saws(f, r, voices, 9., (5.0, 17.), 7., width, 0., smooth(.3, 1.4, t)); y = fx(y, ('lp', 1500, .5)); y = y + noise2(N, r, -2, 200) * breath; e = smooth(0, att, t) * (1 - smooth(dur - rel, dur, t)) * (swell(t / dur) if swell else 1.); return voice(y, vowel, 1.12 if high else 1.) * e * v * 1.6
def flute(pts, dur, r, amp, vib=(4.4, 34.), buzz=.5, breath=.16):
    """대금: 긴 숨 하나로 이어 부는 선율. pts=[(초, 음), ...], amp=[(초, 세기), ...]. 음은 밀어 올리며 바뀌고 끝으로 갈수록 크게 떤다(농음), 센 곳에서 갈대청이 떤다"""
    N = S(dur); t = np.arange(N) / SR; c = np.zeros(N); base = hz(pts[0][1]); T = [p[0] for p in pts] + [dur]
    for i, (a, n) in enumerate(pts):
        q = 1200 * math.log2(hz(n) / base); pv = c[max(0, S(a) - 1)] if i else q - 130; g = .09 if i else .14; w = smooth(a, a + g, t); m = t >= a; c[m] = (pv + (q - pv) * w)[m]
    e = soft(N, amp); d = np.zeros(N)
    for a, b in zip(T, T[1:]): m = (t >= a) & (t < b); d[m] = (smooth(.25, max(.6, (b - a) * .8), t - a) * smooth(0, .12, b - t))[m]
    c = c + vib[1] * d * np.sin(TAU * vib[0] * t + 1.2 * np.sin(TAU * .31 * t)) + 5 * lfo(N, r, .3, 6, .6, -1, 1); f = base * 2 ** (c / 1200); ph = TAU * np.cumsum(f) / SR; e2 = e * (1 + .10 * d * np.sin(TAU * vib[0] * t + .9)); y = np.zeros(N)
    for h, a in enumerate([1, .42, .30, .13, .10, .055, .035, .022, .014], 1): y += a * e2 ** (1 + .28 * (h - 1)) * np.sin(h * ph + h * .7)
    w = noise(N, r, -1, 200, 9000); y += breath * e ** .7 * (1.6 * svf(w, f, 9.) + .8 * svf(w, f * 2, 7.) + .10 * fx(w, ('hp', 1800, .6)))
    x = np.sin(ph) + .4 * np.sin(2 * ph + .5); z = fx(np.tanh(5 * x * np.clip(e, 0, 1.2) ** 1.4), ('hp', 2300, .8), ('pk', 3600, 1.5, 6), ('lp', 7500, .7)); y += buzz * .30 * z * np.clip(e, 0, 1.2) ** 2.2; return y * .5

# ------------------------------------------------------------------ 다듬기, 저장, 재기
@njit(cache=True, fastmath=True)
def _limit(pk, look, rel, g):
    n = pk.shape[0]; h = 1.
    for i in range(n):
        m = 1.
        t = pk[i]
        if t > 1.: m = 1. / t
        h = m if m < h else h + (1. - h) * rel
        g[i] = h
def limit(x, top=-1.2, wrap=False):
    """앞을 내다보는 순한 누름. 꼭대기(4배로 잰 참값)가 top dB 를 넘지 않게"""
    c = db(top); y = np.concatenate([x, x, x], 1) if wrap else x; n = y.shape[1]; p = np.abs(up4(y)).reshape(2, n, 4).max((0, 2)) / c; k = 132; q = np.maximum.accumulate(np.lib.stride_tricks.sliding_window_view(np.concatenate([p, np.zeros(k)]), k + 1)[:, ::-1], 1)[:, -1] if n < 4e5 else _wmax(np.concatenate([p, np.zeros(k)]), k + 1)
    g = np.empty(n); _limit(q, k, 1 / (SR * .09), g); w = np.hanning(k + 2)[1:-1]; g = np.convolve(np.concatenate([np.full(k, g[0]), g]), w / w.sum(), 'valid')[:n]; y = y * g; return y[:, n // 3:2 * n // 3] if wrap else y
def _wmax(p, k):
    from scipy.ndimage import maximum_filter1d
    return maximum_filter1d(p, k, origin=-(k // 2))[:len(p) - k + 1]
def up4(x): n = x.shape[-1]; X = sf.rfft(x, n); return sf.irfft(X, n * 4) * 4
def warm(x, d=1.5):
    """아주 순한 찌그러짐: 낮은 소리에 웃배음이 생겨 작은 스피커에서도 들린다"""
    return np.tanh(x * d + .08) / d - math.tanh(.08) / d
def save(name, x):
    """32비트 부동 wav"""
    from scipy.io import wavfile
    WAV.mkdir(exist_ok=True); wavfile.write(WAV / f'{name}.wav', SR, np.asarray(x, np.float32).T)
def load(name): from scipy.io import wavfile; return wavfile.read(WAV / f'{name}.wav')[1].T.astype(float)
def _k(x): return fx(x, ('hs', 1681.97, .7072, 4.), ('hp', 38.135, .5003))
def lufs(x, hold=None):
    """BS.1770. (고른 크기, 400ms 최대). 짧은 확인용. 마지막 값은 ffmpeg ebur128 로 잰다"""
    y = _k(np.asarray(x, float)); n, h = S(.4), S(.1); c = np.concatenate([[0], np.cumsum((y ** 2).sum(0))]); i = np.arange(0, max(1, y.shape[1] - n + 1), h); p = (c[np.minimum(i + n, y.shape[1])] - c[i]) / n; L = -.691 + 10 * np.log10(np.maximum(p, 1e-12)); a = p[L > -70]
    if not len(a): return -99., -99.
    g = -.691 + 10 * np.log10(a.mean()) - 10; b = a[-.691 + 10 * np.log10(a) > g]; return -.691 + 10 * np.log10(b.mean()), L.max()
def tp(x): return 20 * math.log10(np.abs(up4(x)).max() + 1e-9)
def mp3(src, out, kbps, sr=44100, mode='joint', lowpass=None):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-threads', '1', '-i', str(src), '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-ar', str(sr), '-compression_level', '0', '-joint_stereo', '1'] + (['-cutoff', str(lowpass)] if lowpass else []) + [str(out)]; subprocess.run(cmd, check=True); return os.path.getsize(out)
