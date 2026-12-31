"""settle: 다 그린 마지막 판(film/pNN.png + 깊이)을 덱의 재료로 바꾼다. 덱의 것이 더 새것이면 건너뛴다. 줄(film/line.txt)에서도 부른다.
    P k/settle.py [--months]      --months: 2~12장의 판이 모두 마지막 것이면 13장 등 칸의 달 그림도 다시 만든다(하나라도 없으면 멈춘다)"""
import os, subprocess, sys
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; PY = Y + '/bl/bin/python'; new = lambda f: os.path.getmtime(f) if os.path.exists(f) else 0
NAMES = [f'p{n:02d}' for n in range(1, 14)] + ['p13-dark']; done = []
for n in NAMES:
    f, z, o = f'{Y}/film/{n}.png', f'{Y}/film/{n}-depth.png', f'{Y}/deck/media/{n}.webp'
    if not os.path.exists(f): continue
    done.append(n)
    if new(f) < new(o): continue
    subprocess.run([PY, f'{Y}/tools/media.py', 'plate', f, z if os.path.exists(z) else '-', o], check=True); print(n, os.path.getsize(o) // 1024, 'KB', flush=True)
print('마지막 판:', ' '.join(done))
if '--months' in sys.argv:
    miss = [f'p{n:02d}' for n in range(2, 13) if f'p{n:02d}' not in done]
    if miss: raise SystemExit('아직 없는 판: ' + ' '.join(miss))
    subprocess.run([PY, f'{Y}/tools/p13.py', 'months'], check=True)
