#!/usr/bin/env python3
"""hand: 작업실(Y)과 저장소의 이 폴더(H) 사이를 잇는다.
  python3 hand.py unpack        새 컨테이너에서 한 번: workshop/ 을 작업실의 제자리에 푼다(파일 날짜까지). setup.sh 가 부른다
  python3 hand.py push -m 말    작업실에서 고친 것을 저장소로 옮겨 커밋하고 푸시한다
옮기는 것은 가벼운 원본뿐이다: 글, 코드, 덱에 들어가는 그림·영화·소리. 원본 영화(film/*.mp4), 3D 재료, 시험 녹화, 다 된 .pptm 은 옮기지 않는다.
저장소를 통째로 받는 사람(git clone)은 이 브랜치의 지난 기록까지 모두 받게 되기 때문이다. 그래서 묶음이 120 MB 를 넘으면 멈춘다.
작업실의 hand/ 에 두는 것(올리지 않는다): branch.txt 올릴 브랜치가 따로 정해져 있을 때 그 이름, tail.txt 커밋 끝에 붙일 줄, private.txt 더 막을 말(한 줄에 하나)"""
import glob, json, os, re, shutil, subprocess, sys, time
Y = os.environ.get('HAND_Y', '/tmp/claude-0/s/062179889096/scratchpad/y26'); R = os.environ.get('HAND_R', '/home/user/PPHTML-BD'); H = R + '/dev/y26-workshop'; W = H + '/workshop'; BRANCH = 'claude/clever-dijkstra-c7ex9p'; MOST = 120e6
note = lambda name, other='': open(f'{Y}/hand/{name}', encoding='utf-8').read() if os.path.exists(f'{Y}/hand/{name}') else other
def git(*a, ok=False):
    r = subprocess.run(['git', '-C', R, '-c', 'core.quotepath=off', '-c', 'http.postBuffer=300000000', *a], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode and not ok: raise SystemExit('git ' + ' '.join(a) + '\n' + r.stdout[-1500:])
    return r
# 옮기는 것
CODE = ['deck/deck.json', 'deck/notes-raw.js', 'deck/*.md', 'deck/cover.jpg', 'deck/src/**/*', 'deck/media/**/*', 'tools/*.py', 'tools/*.mjs', 'tools/*.cjs', 'tools/kit/*', 'tools/run19/*.sh', 'tools/run19/*.py',
        'k/*.py', 'k/*.sh', 'k/*.c', 'k/*.cjs', 'k/*.txt', 'sound/*.py', 'scenes/**/*.py', 'scenes/**/*.sh', 'scenes/**/*.json', 'assets/*.py', 'look/*.sh', 'look/horse-lap.json', 'film/jobs.txt', 'film/l13-panels.json',
        'ship/README.md', 'ship/cover.jpg', 'ship/section.md', 'ship/section-en.md', 'ship/src/sources.py', 'ship/src/SOURCES.new.md']
SKIP = re.compile(r'__pycache__|\.pyc$|\.bak|\.prev|\.before|\.old$|/cmp/|/tmp/|reports\.py$|\.so$')
BAKED = ['sound/tmp/foley.json', 'sound/tmp/used.json']                     # 소리마다 언제의 표로 구웠는지: 이것이 있어야 again.py 가 바뀐 것만 다시 굽는다
wanted = lambda: {p for g in CODE for p in (os.path.relpath(f, Y) for f in glob.glob(f'{Y}/{g}', recursive=True) if os.path.isfile(f)) if not SKIP.search('/' + p)} | {p for p in BAKED if os.path.exists(f'{Y}/{p}')}
there = lambda: {os.path.relpath(os.path.join(d, f), W) for d, _, F in os.walk(W) for f in F if not f.startswith('.')}
times = lambda: json.load(open(W + '/.times.json')) if os.path.exists(W + '/.times.json') else {}
def collect():
    want, have, T, n = wanted(), there(), times(), 0; words = [l.strip().encode() for l in note('private.txt').split('\n') if l.strip()]
    if len(want) < len(have) * .7: raise SystemExit(f'작업실에 파일이 {len(want)}개뿐이다(저장소에는 {len(have)}개). 먼저 setup.sh 로 작업실을 세운다')
    private = re.compile(b'|'.join([rb'[\w.+-]+@(?:gmail|naver|daum|kakao|hanmail)\.', rb'ghp_[A-Za-z0-9]{20}', rb'BEGIN [A-Z ]*PRIVATE KEY', *map(re.escape, words)]))
    size = sum(os.path.getsize(f'{Y}/{p}') for p in want)
    if size > MOST: raise SystemExit(f'묶음이 {size / 1e6:.0f} MB 다. {MOST / 1e6:.0f} MB 를 넘으면 저장소를 받는 사람이 모두 무거워진다. 무엇이 늘었는지 본다')
    for p in sorted(want):
        a, b = f'{Y}/{p}', f'{W}/{p}'; m = os.path.getmtime(a); d = open(a, 'rb').read()
        if os.path.exists(b) and open(b, 'rb').read() == d: continue
        q = None if p.endswith(('.mp4', '.webp', '.png', '.jpg', '.mp3')) else private.search(d)
        if q: raise SystemExit(f'공개하면 안 되는 말이 있다: {p}: {q[0][:20]!r}')
        os.makedirs(os.path.dirname(b), exist_ok=True); open(b, 'wb').write(d); os.chmod(b, os.stat(a).st_mode & 0o777); T[p] = round(m, 3); n += 1; print('  바뀌었다:', p)
    for p in sorted(have - want): os.remove(f'{W}/{p}'); n += 1; print('  없어졌다:', p)
    json.dump({p: t for p, t in T.items() if p in want}, open(W + '/.times.json', 'w'), ensure_ascii=False, indent=0, sort_keys=True); print(f'옮긴 파일 {n}개, 묶음 {size / 1e6:.0f} MB', flush=True)
def unpack():
    T, n = times(), 0
    for p in sorted(there()):
        a, b = f'{W}/{p}', f'{Y}/{p}'
        if os.path.exists(b) and os.path.getmtime(b) > T.get(p, 0) + 1: continue                 # 작업실의 것이 더 새것이면 그대로 둔다
        os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy(a, b); os.utime(b, (T.get(p, 0) or time.time(),) * 2); n += 1
    for q in ('hand', 'film/done', 'film/keep', 'film/cut', 'look/cut', 'sound/tmp', 'sound/wav', 'tools/cache', 'tools/queue', 'tools/slots', 'deck/.build'): os.makedirs(f'{Y}/{q}', exist_ok=True)
    print('작업실에 푼 파일', n, '개')
def push(text):
    branch = note('branch.txt').strip() or BRANCH; collect(); git('add', '-A', '--', 'dev/y26-workshop', 'dev/y26-check', 'scripts/vba', 'assets/vbaProject.bin', 'assets/vbaProject.sources.txt')
    if git('diff', '--cached', '--quiet', ok=True).returncode: git('commit', '-q', '-m', text + ' [skip ci]' + note('tail.txt'))
    for i in range(5):
        r = git('push', '-q', 'origin', 'HEAD:refs/heads/' + branch, ok=True)
        if not r.returncode: print(time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), '푸시했다', branch, git('rev-parse', '--short', 'HEAD').stdout.strip()); return
        if 'fetch first' in r.stdout or 'non-fast-forward' in r.stdout:
            git('fetch', '-q', 'origin', branch)
            if git('merge', '--no-edit', '-q', 'FETCH_HEAD', ok=True).returncode: git('merge', '--abort', ok=True); raise SystemExit('저장소에 먼저 올라간 것과 겹친다. 손으로 합친다: git -C ' + R + ' merge FETCH_HEAD')
        elif '403' in r.stdout or 'denied' in r.stdout or 'not allowed' in r.stdout: raise SystemExit(r.stdout[-600:] + f'\n이 브랜치({branch})에는 올릴 수 없다. 이 세션에 정해진 브랜치 이름을 {Y}/hand/branch.txt 에 적고 다시 한다')
        else: print(r.stdout[-300:], flush=True); time.sleep(4 * 2 ** i)
    raise SystemExit('푸시하지 못했다')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['unpack']: unpack()
    elif a[:1] == ['push']: push(a[a.index('-m') + 1] if '-m' in a else '덱의 원본을 고쳤다')
    else: print(__doc__)
