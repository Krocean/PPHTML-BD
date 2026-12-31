"""assemble: 다 그린 마지막 그림과 영화를 덱에 넣고, 소리의 때를 맞추고, 판을 짓고, 살펴볼 그림을 뽑는다. 있는 것만 넣으므로 중간에도 돌려 볼 수 있다.
    P k/assemble.py [--upto media|sound|look]
  차례: 판(settle) → 영화(media new) → 13장 칸 자리 → 소리(foley, turns) → build → 이음매(joins) → 반짝임(flick)
  마지막에 무엇이 마지막 것이고 무엇이 아직 빠른 판인지 표로 적는다."""
import os, sys, subprocess, time, glob, shutil
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; PY = Y + '/bl/bin/python'; MB = sys.argv[sys.argv.index('--mb') + 1] if '--mb' in sys.argv else '14'; UP = sys.argv[sys.argv.index('--upto') + 1] if '--upto' in sys.argv else 'look'
new = lambda f: os.path.getmtime(f) if os.path.exists(f) else 0
def go(name, cmd, cwd=Y, ok=False, **env):
    t = time.time(); r = subprocess.run(cmd, cwd=cwd, env={**os.environ, 'OMP_NUM_THREADS': '1', **env}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); s = '\n'.join(q for q in r.stdout.splitlines() if q.strip() and 'CUEW' not in q); print(f'== {name} {time.time() - t:.0f}초 {"" if not r.returncode else "실패 " + str(r.returncode)}\n' + s[-1500:], flush=True)
    if r.returncode and not ok: raise SystemExit(name + ' 에서 멈췄다')
SECS = dict(t01=6.66, l01=6, l06=3, l10=2, l13=2.2, **{'x13-turn': 4.2, 'x13-dawn': 8.4})          # 넘김 하나는 약 2.45초. 30장짜리 되풀이는 반으로 친다
FILMS = ['l01', *[f't{n:02d}' for n in range(1, 14)], 'l06', 'l10', 'l13', 'x13-turn', 'x13-dawn']; PLATES = [f'p{n:02d}' for n in range(1, 14)] + ['p13-dark']
def table():
    a = lambda n: os.path.exists(f'{Y}/film/done/{n}'); b = lambda n: os.path.exists(f'{Y}/film/{n}.png')
    print('마지막 판  :', ' '.join(n for n in PLATES if b(n)), '| 아직:', ' '.join(n for n in PLATES if not b(n))); print('마지막 영화:', ' '.join(n for n in FILMS if a(n)), '| 아직:', ' '.join(n for n in FILMS if not a(n)), flush=True)
if __name__ == '__main__':
    if new(Y + '/film/i01.mp4') > new(Y + '/film/t01.mp4'): shutil.copy2(Y + '/film/i01.mp4', Y + '/film/t01.mp4')          # 여는 영화는 i01 이라는 이름으로 나온다
    table(); go('판', [PY, 'k/settle.py']); have = [n for n in FILMS if os.path.exists(f'{Y}/film/done/{n}')]          # 줄이 다 됐다고 적은 것만
    old = [n for n in have if new(f'{Y}/film/{n}.mp4' if os.path.exists(f'{Y}/film/{n}.mp4') else f'{Y}/film/{n}') > new(f'{Y}/deck/media/{n}.mp4')]; print('새로 넣을 영화:', ' '.join(old) or '없다', flush=True)
    go('영화', [PY, 'media.py', 'new', '../film', '../deck/media'], Y + '/tools')          # 새것과 설정이 바뀐 것만 굽는다: 웹과 맥(H.264) → 윈도우(AV1). 화질의 숫자는 media.py 의 NOW 에 있다
    if new(Y + '/film/l13-panels.json') > new(Y + '/deck/src/pages/panels.js'): go('13장 칸', [PY, 'p13.py', 'panels'], Y + '/tools')
    if UP == 'media': raise SystemExit
    go('소리 재료', [PY, 'foley.py'], Y + '/sound'); go('넘김 소리', [PY, 'turns.py'], Y + '/sound')
    if UP == 'sound': raise SystemExit
    go('짓기', ['node', 'deck.mjs', 'build', '../deck'], Y + '/tools'); go('이음매', [PY, 'k/joins.py'], ok=True); [go('반짝임 ' + n, [PY, 'k/flick.py', f'film/{n}.mp4'], ok=True) for n in have if n in old and os.path.exists(f'{Y}/film/{n}.mp4')]
