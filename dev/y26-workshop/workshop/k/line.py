"""line: 마지막 그림들을 한 줄로 세워 차례로 그린다. film/line.txt 한 줄에 하나씩  이름 | 명령(파이썬 뒤에 올 것) . 끝난 것은 film/done/<이름> 이 생기고 다시 하지 않는다. 줄은 도는 동안에도 고칠 수 있다.
    P line.py [--until 분] [--jobs 2]      (둘이 나란히: 한 영화가 장면을 세우는 동안 놀던 코어를 다른 영화가 쓴다)
영화의 열쇠 그림(film/<영화>-1600-*/keys)은 다 되면 지워지므로, 도는 동안 film/keep/<영화>/keys 에 이름만 하나 더 단다(자리를 더 먹지 않는다). 다 된 영화를 눈으로 본 뒤 색이나 빛만 고칠 일이 있으면
    P scenes/i01/i01.py --final --resume --keep --spp 8 --dir film/keep/i01-1600-8-60
로 다시 굽는다. 남겨 두는 것은 바로 앞 영화 하나까지이고, 자리가 4GB 아래로 내려가면 그것도 지운다."""
import glob, os, shutil, subprocess, sys, threading, time
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; D = Y + '/film/done'; KEEP = Y + '/film/keep'; os.makedirs(D, exist_ok=True); os.makedirs(KEEP, exist_ok=True); t0 = time.time(); lim = float(sys.argv[sys.argv.index('--until') + 1]) * 60 if '--until' in sys.argv else 1e9; bad = {}
def jobs(): return [[q.strip() for q in l.split('|', 1)] for l in open(Y + '/film/line.txt') if '|' in l and not l.lstrip().startswith('#')]
def link():
    """그리고 있는 영화의 열쇠에 이름을 하나 더 단다. 남겨 둔 것은 최근 둘(지금 것과 바로 앞 것)까지"""
    live = [os.path.dirname(k) for k in glob.glob(Y + '/film/*-1600-*/keys')]
    for d in live:
        o = f'{KEEP}/{os.path.basename(d)}/keys'; os.makedirs(o, exist_ok=True)
        for f in glob.glob(d + '/keys/*.npz'):
            q = f'{o}/{os.path.basename(f)}'
            if not f.endswith('.tmp.npz') and not (os.path.exists(q) and os.path.samefile(f, q)):
                try: os.path.exists(q) and os.remove(q); os.link(f, q)
                except OSError: pass
    now = {os.path.basename(d) for d in live}; old = sorted((k for k in os.listdir(KEEP) if k not in now), key=lambda k: os.path.getmtime(f'{KEEP}/{k}/keys') if os.path.exists(f'{KEEP}/{k}/keys') else 0); free = shutil.disk_usage(Y).free / 1e9
    for k in (old if free < 4 else old[:-1]): shutil.rmtree(f'{KEEP}/{k}', ignore_errors=True); print(time.strftime('%H:%M'), '남겨 둔 열쇠를 지웠다', k, flush=True)
def watch():
    while True:
        try: link()
        except Exception as e: print('link', e, flush=True)
        time.sleep(15)
if __name__ == '__main__':
    if '--link' in sys.argv: link(); print(os.listdir(KEEP), len(glob.glob(KEEP + '/*/keys/*.npz')), '장', f'{shutil.disk_usage(Y).free / 1e9:.1f}GB 남음'); raise SystemExit
    threading.Thread(target=watch, daemon=True).start()
    N = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 1; L = threading.Lock(); mine = set(); last = [0.]; ENV = {**os.environ, 'FILM_NOLOCK': '1', 'FILM_JOIN': '3' if N == 1 else '2'}
    free = lambda: int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1]) / 1048576
    def work(w):
        """줄 앞에서부터 하나씩 맡는다. 둘이 한꺼번에 시작하지 않고, 메모리가 넉넉할 때만 시작한다"""
        while time.time() - t0 < lim:
            if w >= int((open(Y + '/film/jobs.txt').read() if os.path.exists(Y + '/film/jobs.txt') else '1').strip() or 1): time.sleep(10); continue      # film/jobs.txt: 나란히 돌 수(도는 동안 고칠 수 있다)
            with L:
                j = next(((n, c) for n, c in jobs() if not os.path.exists(f'{D}/{n}') and n not in mine and bad.get(n, 0) < 2), None)
                if j: mine.add(j[0])
            if not j:
                if not mine: print('줄이 비었다', flush=True); return
                time.sleep(20); continue
            while time.time() - last[0] < 70 or free() < (3.4 if len(mine) > 1 else 2.6): time.sleep(2)
            last[0] = time.time(); n, c = j; t = time.time(); print(time.strftime('%H:%M'), n, '시작', flush=True); r = subprocess.run(f'{Y}/bl/bin/python {c}', shell=True, cwd=Y, env=ENV, stdout=open(f'{Y}/film/{n}.log', 'a'), stderr=subprocess.STDOUT)
            if r.returncode: bad[n] = bad.get(n, 0) + 1; print(time.strftime('%H:%M'), n, '실패', r.returncode, open(f'{Y}/film/{n}.log').read()[-400:], flush=True)
            else: open(f'{D}/{n}', 'w').write(f'{time.time() - t:.0f}s\n'); print(time.strftime('%H:%M'), n, f'{(time.time() - t) / 60:.1f}분', flush=True)
            with L: mine.discard(n)
    W = [threading.Thread(target=work, args=(i,)) for i in range(N)]; [w.start() for w in W]; [w.join() for w in W]
