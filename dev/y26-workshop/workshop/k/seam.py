"""seam: 두 번에 나눠 그린 영화의 이음매에서 부드러운 빛의 차이를 녹인다. 이음매 앞 그림(old)과 뒤 그림(new)의 흐린 차이를 뒤 그림들에 더하고 n장에 걸쳐 0으로 줄인다.   P k/seam.py <fr 폴더> <앞 이름> <뒤 이름 첫 번호> <n> [sigma]"""
import sys, numpy as np, cv2, os
d, a, b, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); s = float(sys.argv[5]) if len(sys.argv) > 5 else 9.
rd = lambda p: np.load(p); A = rd(f'{d}/{a}.npz'); keys = list(A.keys()); print('칸', {k: A[k].shape for k in keys}, A[keys[0]].dtype)
pre, k0 = b.rsplit('-', 1); k0 = int(k0); B = rd(f'{d}/{b}.npz'); k = keys[0]; x, y = A[k].astype(np.float32), B[k].astype(np.float32)
bl = lambda v: cv2.GaussianBlur(v, (0, 0), s); D = bl(np.minimum(x[..., :3], 4.)) - bl(np.minimum(y[..., :3], 4.)); print('차이 평균', D.mean(), '가장 큰', np.abs(D).max(), '빛 평균', x[..., :3].mean())
for i in range(n):
    p = f'{d}/{pre}-{k0 + i:05d}.npz'; z = dict(rd(p)); u = (i + .0) / n; w = 1 - u * u * (3 - 2 * u); v = z[k].astype(np.float32); v[..., :3] = np.maximum(0, v[..., :3] + D * w); z[k] = v.astype(z[k].dtype); np.savez(p + '.tmp.npz', **z); os.replace(p + '.tmp.npz', p)
print('고침', n)
