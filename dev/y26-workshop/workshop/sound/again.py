"""again.py : 표(deck/src/ember.js)나 영화(scenes/tNN)나 13장(p13.js)의 때가 바뀌었으면 그 소리만 다시 굽는다. 장면 소리(foley) -> 넘김과 침묵(turns) -> 13장 한 줄 소리(last)
새 작업실에서 처음 부르면 무엇이 바뀌었는지 모르므로 모두 한 번 굽는다(몇 분). 그다음부터는 바뀐 것만."""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); go = lambda *a: subprocess.run([sys.executable, *a], cwd=H, env={**os.environ, 'OMP_NUM_THREADS': '1'}, stdout=subprocess.PIPE if a[-1] == 'when' else None, text=True, check=True)
[os.makedirs(H + '/' + d, exist_ok=True) for d in ('tmp', 'wav')]
if not os.path.exists(H + '/wav/b01.wav'): go('beds.py', 'lay', '1'); go('beds.py', 'mix', '1')          # 새 작업실: 여는 소리(w01)의 끝이 1장의 첫 똑딱 소리 크기를 여기서 잰다
go('foley.py'); go('turns.py'); w = [x for x in go('last.py', 'when').stdout.strip().splitlines()[-1].split(':')[1].split() if x != '없다']
if w: print('13장 한 줄 소리, 다시 깔 갈래:', *w, flush=True); go('last.py', 'lay', *w); go('last.py', 'mix')
else: print('13장 한 줄 소리: 바뀐 때가 없다')
