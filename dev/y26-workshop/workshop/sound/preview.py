"""preview.py : deck/src/sound.js 와 같은 규칙으로 이어 붙인 전체 미리 듣기 -> sound/all.mp3 (여는 영화 + 장마다 6초 + 넘김 + 13장 전체).  실제 mp3 를 풀어서 쓴다"""
from check import *
import turns as W_
STAY = 6.; OPEN = W_.scene(1)['DUR']; BED1 = OPEN - 1.5                                    # 여는 영화의 길이, b01 이 스며드는 때(보고의 제안대로)
def ramp(n, pts): t = np.arange(n) / SR; return np.interp(t, *zip(*pts))
def build():
    dur = {n: W_.times(n)['dur'] for n in range(2, 14)}; at = {1: 0.}; t = OPEN + STAY                                     # at[n] = 그 장(의 넘김)이 시작하는 때
    for n in range(2, 14): at[n] = t; t += dur[n] + (STAY if n < 13 else 66.)
    o = np.zeros((2, S(t + .5))); zero = OPEN; add = lambda x, q, g=1.: o.__setitem__((slice(None), slice(S(q), S(q) + x.shape[1])), o[:, S(q):S(q) + x.shape[1]] + x[:, :o.shape[1] - S(q)] * g)
    for n in range(1, 13):
        x = dec(MEDIA / f'b{n:02d}.mp3')[:, S(PRE):S(PRE) + LOOP]; a = at[n] + (BED1 if n == 1 else 0); b = at[n + 1] + .3; m = S(b) - S(a); i = (np.arange(m) + S(a) - S(zero)) % LOOP; add(x[:, i] * ramp(m, [(0, 0), (.4, 1), (b - a - .3, 1), (b - a, 0)]), a, .8)
    for n in range(1, 14): add(dec(MEDIA / f'w{n:02d}.mp3'), at[n], .9)
    add(dec(MEDIA / 's13-all.mp3'), at[13] + dur[13], 1.); return o, at, dur
if __name__ == '__main__':
    o, at, dur = build(); save('all', o); b = mp3(WAV / 'all.wav', HERE / 'all.mp3', 128); I, M = lufs(o); print(f'all.mp3 {o.shape[1] / SR:.1f}s I {I:.1f} M {M:.1f} tp {tp(o):.1f} {b} bytes'); print({n: round(v, 2) for n, v in at.items()})
