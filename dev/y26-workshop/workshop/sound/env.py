"""env.py name [a b step] : 귀에 들리는 크기(K 무게)를 step 초마다 숫자로"""
from lib import *
def env(x, step=.1): k = _k(x); m = S(step); n = k.shape[1] // m; return -.691 + 10 * np.log10((k[:, :n * m] ** 2).reshape(2, n, m).mean(2).sum(0) + 1e-10)
from lib import _k
if __name__ == '__main__':
    st = .1; names = []; rng = []
    for q in sys.argv[1:]:
        try: rng.append(float(q))
        except ValueError: names.append(q)
    a, b = (rng + [0, 0])[:2] if len(rng) > 1 else (0, 0); st = rng[2] if len(rng) > 2 else .1
    for n in names:
        x = load(n); x = x[:, S(a):S(b) if b else None]; e = env(x, st); h = env(fx(x, ('hp', 200, .7), ('hp', 200, .7)), st); print(f'{n}'); 
        for c in range(0, len(e), 20): print('  t   ' + ' '.join(f'{a + (c + i) * st:5.1f}' for i in range(len(e[c:c + 20])))); print('  all ' + ' '.join(f'{v:5.0f}' for v in e[c:c + 20])); print('  >200' + ' '.join(f'{v:5.0f}' for v in h[c:c + 20]))
