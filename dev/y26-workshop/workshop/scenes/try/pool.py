"""k2/film.py 의 여럿이 나누는 색 입히기가 혼자 할 때와 같은 그림을 내는지, 얼마나 빠른지"""
import sys, time, types, importlib.util; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/t02', Y + '/scenes/p01', Y + '/scenes/p02']
sp = importlib.util.spec_from_file_location('film', Y + '/k2/film.py'); m = importlib.util.module_from_spec(sp); sys.modules['film'] = m; sp.loader.exec_module(m); import t02
for f in (False, True):
    a = types.SimpleNamespace(w=480, spp=6, fps=60., final=f, crf=1, dir=Y + '/film/t02leap', out=Y + f'/look/pool{int(f)}'); t = time.time(); m._compose(vars(t02), a); print('여럿' if f else '혼자', round(time.time() - t, 1), 's', flush=True)
import cv2, numpy as np
A, B = (cv2.VideoCapture(Y + f'/look/pool{i}.mp4') for i in (0, 1)); d = []
while True:
    p, x = A.read(); q, y = B.read()
    if not p or not q: break
    d.append(np.abs(x.astype(int) - y).max())
print(len(d), '장, 가장 큰 차이', max(d))
