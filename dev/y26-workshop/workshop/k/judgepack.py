"""judgepack: 처음 보는 심사위원에게 줄 그림 묶음. look/judge/ 에 NN.jpg(쉬는 장), NN-more.jpg(그 장에서 저절로 바뀌는 장면들), NN-turn.jpg(그 장으로 들어오는 영화).
  P k/judgepack.py rest|more|turns [--deck ../deck] [--tools 폴더] [--only 3,4]     셋을 따로 부른다(크로미움은 한 번에 하나)"""
import subprocess, sys, os, glob
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; J = Y + '/look/' + os.environ.get('JDIR', 'judge'); os.makedirs(J, exist_ok=True); deck = sys.argv[sys.argv.index('--deck') + 1] if '--deck' in sys.argv else '../deck'; PY = Y + '/bl/bin/python'; TOOLS = sys.argv[sys.argv.index('--tools') + 1] if '--tools' in sys.argv else Y + '/tools'; ONLY = [int(q) for q in sys.argv[sys.argv.index('--only') + 1].split(',')] if '--only' in sys.argv else list(range(1, 14))
DUR = {2: 2.56, 3: 2.5, 4: 2.6, 5: 2.4, 6: 2.6, 7: 2.4, 8: 2.4, 9: 2.4, 10: 2.5, 11: 2.4, 12: 2.4, 13: 2.4}
def shot(spec, out, *o): r = subprocess.run(['node', 'deck.mjs', 'shot', deck, spec, out, *o], cwd=TOOLS, capture_output=True, text=True); print(out.rsplit('/', 1)[-1], r.returncode, (r.stdout + r.stderr).strip()[-200:] if r.returncode else '', flush=True)
what = sys.argv[1]
np_ = lambda n: [1.2 + i for i in range(12)] if os.environ.get('FINE') else (1.2, 2.6, 5.2, 7.8, 10.4, 13., 15.6, 18.2, 20.8)      # FINE=1: 열두 순간을 1초 간격으로
if what == 'rest':
    shot(';'.join(['01=intro@6.6', *[f'{n:02d}={n - 1}>{n}@{DUR[n] + 4.4:.2f}' for n in range(2, 14) if n in ONLY]][0 if 1 in ONLY else 1:]), J + '/%.jpg', '--each', '--w', '1600')
if what == 'more':
    for n in [q for q in range(2, 13) if q in ONLY]: shot(f'{n - 1}>{n}@' + ','.join(f'{DUR[n] + r:.2f}' for r in np_(n)), f'{J}/{n:02d}-more.jpg', '--cols', '3', '--cell', '760', '--w', '1280')
    if 13 in ONLY: shot('12>13@' + ','.join(f'{DUR[13] + r:.2f}' for r in (.5, 1.45, 2.6, 4.6, 6.2, 7.6, 9., 11.5, 13.6, 16.8, 21, 26, 32, 38, 41, 44, 46.4, 48.4, 51, 54.4, 56.6, 59.4, 61, 63.4, 67, 70)), f'{J}/13-more.jpg', '--cols', '3', '--cell', '760', '--w', '1280')
if what == 'turns':
    for n in ONLY:
        name = f't{n:02d}'; f = next((q for q in ([f'{Y}/film/i01.mp4'] if n == 1 else []) + [f'{Y}/film/{name}.mp4', f'{Y}/look/{name}.mp4', f'{Y}/deck/media/{name}.mp4'] if os.path.exists(q)), None)
        r = subprocess.run([PY, 'k/vsheet.py', f'{J}/{n:02d}-turn.jpg', f, '--n', '16' if n == 1 else '12', '--w', '760', '--cols', '3'], cwd=Y, capture_output=True, text=True); print(n, f, r.stdout.strip()[-120:], flush=True)
