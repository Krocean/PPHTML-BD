#!/usr/bin/env python3
"""등불에 비칠 종이 그림자 장면(film/cut/<이름>/0000.png…, 960x640 · 640x960 · 2048x256, 30장/초: 빛이 지나가는 만큼 밝은 색종이 그림)을 장마다 한 파일로 잇는다.   $Y/bl/bin/python ember.py [4 6 …] [--kb 700]   |   ember.py stills (표의 rest 와 eNN-s.webp 만 다시)   |   ember.py win [4 6 …] [--crf 40] (윈도우용 AV1 벌)

  나오는 것: deck/media/eNN.mp4, 으뜸 장면의 마지막 그림 eNN-s.webp (맥에서 다음 장의 쪽이 앞 장의 모습을 그릴 때, 슬라이드에 깔리는 그림도 이때다: 표의 rest) 와 자르는 표 deck/src/ember.js
  - 다 오린 장면만 쓴다(film/cut/<이름>/done 에 적힌 장수만큼 있으면 다 된 것). 없는 장면은 건너뛴다.
  - 한 장면은 제 길이 + HOLD(마지막 자세로 멈춰 읽을 틈), 장면 사이는 GAP(등이 돌아가는 시간). 한 바퀴의 길이는 거기서 나온다.
  번호를 주면 그 장만 다시 만들고 표의 나머지는 그대로 둔다. 그림을 오리는 것은 k/cut.py, 색종이는 scenes/ember/paper.py, 비추는 것은 deck/src/lantern.js"""
import sys, os, ast, json, re, cv2, numpy as np
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import media as M
Y = Path(__file__).resolve().parent.parent; SRC, OUT, JS = Y / 'film/cut', Y / 'deck/media', Y / 'deck/src/ember.js'; CODE = Y / 'scenes/ember'; GAP, HOLD, FPS = .6, .5, 30
ORDER = {2: 'jorim coaster', 3: 'fall king', 4: 'dino oscar coaster', 5: 'wolf toilet', 6: 'yaho vest', 7: 'goal pray coaster', 8: 'bath', 9: 'run sun', 10: 'quit smash', 11: 'gotgam coin', 12: 'gate catch coaster', 13: 'lamb'}   # 말이 나온 장면이 먼저
STAR = {9: 'run'}          # 으뜸 장면이 첫 자리가 아닌 장
LONG = {'bath': 3.5}      # 끝 자세로 더 오래 멈춰 있을 장면(그 장에 그 장면 하나뿐이다): 초
WEB = {5: (1, 'moon', 3.9)}   # 5장의 둘째 장면은 영화가 아니라 웹이 그린다: 몇 번째 자리, 이름, 길이
AT13 = {'lamb': 60.0}   # 13장은 장면마다 때가 따로 있다(pages.js 의 play.from, r 2.0초부터 센 초). 나머지는 0초에서 차례로
def frames(name):
    """다 오린 장면의 그림들. 아직이면 빈 목록. 양은 비치는 그림(알파)이다"""
    if name == 'c13-lamb': return sorted((Y / 'film/lamb-low').glob('[0-9]*.png'))
    d = SRC / name; done = d / 'done'; f = sorted(d.glob('[0-9]*.png')) if done.exists() else []; return f if f and len(f) == int(done.read_text()) else []
def fit(p, w, h):
    im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 4:                                          # 비치는 그림(양): 왼쪽 위에 색(가려진 만큼 곱해서), 오른쪽 위에 가리는 만큼 (deck/src/lantern.js 의 cutout)
        q = cv2.resize(np.float32(np.dstack([im[..., :3] * (im[..., 3:] / 255.), im[..., 3:]])), (w // 2, h // 2), interpolation=cv2.INTER_AREA); o = np.zeros((h, w, 3), np.uint8); q = np.uint8(np.clip(q + .5, 0, 255)); o[:h // 2, :w // 2] = q[..., :3]; o[:h // 2, w // 2:] = q[..., 3:]; return o
    return im if im.shape[1::-1] == (w, h) else cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC)
PLAIN = {'__builtins__': {}, 'np': np, **{f.__name__: f for f in (range, round, len, min, max, sorted, list, float, int, abs, sum, zip, enumerate)}}
def cues(n, name):
    """장면 파일 맨 위의 CUES [[초, 낱말]] 와 LOOP(뒤 토막이 끝없이 되풀이되는 장면: 그 길이). 파일을 돌리지 않고 = 줄만 셈한다. 없으면 빈 목록, 0"""
    page, short = (name[:3], name[4:]) if re.match(r'c\d\d-', name) else (f'c{n:02d}', name); f = CODE / f'{page}-{short}.py'; v = {}
    if not f.exists() and short == 'coaster': f = CODE / 'coaster.py'; v['NAME'] = page
    def read(body):
        for q in body:
            if isinstance(q, ast.If) and isinstance(q.test, ast.Compare) and getattr(q.test.left, 'id', '') == 'NAME' and 'NAME' in v: read(q.body if q.test.comparators[0].value == v['NAME'] else q.orelse)
            elif isinstance(q, ast.Assign):
                try: x = eval(compile(ast.Expression(q.value), '', 'eval'), {**PLAIN, **v})
                except Exception: continue
                for t in q.targets:
                    if isinstance(t, ast.Name) and t.id != 'NAME': v[t.id] = x
                    elif isinstance(t, ast.Tuple): v.update({a.id: b for a, b in zip(t.elts, x) if isinstance(a, ast.Name)})
    if f.exists():
        try: read(ast.parse(f.read_text(encoding='utf-8')).body)
        except SyntaxError: pass
        film = Y / 'look' / f'{page}-{short}.mp4'
        if film.exists() and f.name != 'coaster.py' and f.stat().st_mtime > film.stat().st_mtime + 1: print(f'{page}-{short}: 장면 파일이 영화보다 새것이다. 영화를 다시 그려야 소리와 글의 때가 맞는다')
    return sorted([round(float(t), 3), str(w)] for t, w in v.get('CUES', [])), round(v['LOOP'][1] - v['LOOP'][0], 3) if 'LOOP' in v else 0
def plan(n):
    """[(이름, 그림들, 초)] 한 바퀴에 나올 차례대로"""
    have = [(k, frames(f'c{n:02d}-{k}')) for k in ORDER[n].split()]; have = [(k, f, len(f) / FPS) for k, f in have if f]
    if n in WEB and have: i, k, s = WEB[n]; have.insert(min(i, len(have)), (k, [], s))
    return have
SIZES = [('band', 8.), ('wide', 1.5), ('tall', 2 / 3)]
def make(n, kb=700):
    L = plan(n)
    if not L: return None
    cuts, at, pics = [], 0., []
    for k, f, s in L:
        if n == 13: at = AT13.get(k, at)
        again = cues(n, k)[1]; hold = 0 if again or not f else .1 if n == 13 else HOLD + LONG.get(k, 0); cuts.append([k, round(at, 3), round(s + hold, 3), len(pics), 0 if f else 1, again, len(f)]); pics += f; at += s + hold + GAP
    S = {cv2.imread(str(f[0])).shape[1::-1] for _, f, _ in L if f}; w, h = max(S); size = min(SIZES, key=lambda x: abs(np.log(w / h / x[1])))[0]; out = OUT / f'e{n:02d}.mp4'; crf = 24.; cap = kb * 1024 * max(1, len(pics) / 330); first = {c[3] for c in cuts} | {c[3] + c[6] - round(c[5] * FPS) for c in cuts if c[5]}   # (끝없이 되풀이되는 토막도 열쇠 그림에서 시작한다: 돌아갈 때 앞을 다시 풀지 않게)
    for _ in range(5):
        M.film((fit(p, w, h) for p in pics), out, FPS, crf, keys=sorted(first - {0, len(pics)})); b = out.stat().st_size   # (그림 크기가 섞여 있으면 큰 쪽에 맞춘다)
        if b <= cap: break
        crf += max(1., 6 * np.log2(b / cap))
    round_ = 999. if n == 13 else round(at, 3); print(f'{out.name}: {len(L)} 장면, 한 바퀴 {round_:.1f}초, 그림 {len(pics)}장 {w}x{h}, crf {crf:.0f}, {b // 1024} KB: ' + ', '.join(f'{k} {a:.1f}~{a + s:.1f}' for k, a, s, *_ in cuts), flush=True)
    return dict(size=size, round=round_, n=len(pics), cuts=cuts, cues={k: c for k, _, _ in L if (c := cues(n, k)[0])})
def win(n, crf=40, threads=3):
    """윈도우 쪽(파워포인트의 한 쪽)에 실을 벌: 같은 그림을 AV1 로. 토막마다 따로 굽고(토막의 첫 그림이 열쇠 그림이 된다) 다시 굽지 않고 잇는다 -> media/win/eNN.mp4"""
    import subprocess, tempfile; pics = [p for _, f, _ in plan(n) for p in f]; e = table()[n]
    if len(pics) != e['n']: raise SystemExit(f'{n}장: 그림이 {len(pics)}장인데 표에는 {e["n"]}장이다. ember.py {n} 를 먼저 돌린다')
    S = {cv2.imread(str(f[0])).shape[1::-1] for _, f, _ in plan(n) if f}; w, h = max(S); at = sorted({0} | set(keys_of(n))); at = [a for a in at if a < len(pics)] + [len(pics)]; out = OUT / 'win' / f'e{n:02d}.mp4'; out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        for i, (a, b) in enumerate(zip(at, at[1:])):
            q = subprocess.Popen([*M.CALM, 'nice', '-n', str(M.NICE), 'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', *M.coded('win', crf, '4', threads, 1), '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', f'{d}/{i:02d}.mp4'], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
            for p in pics[a:b]: q.stdin.write(fit(p, w, h).tobytes())
            q.stdin.close(); assert q.wait() == 0, (n, i)
        open(f'{d}/list', 'w').write(''.join(f"file '{d}/{i:02d}.mp4'\n" for i in range(len(at) - 1))); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{d}/list', '-c', 'copy', '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', str(out)], check=True)
    print(f'win/{out.name}: {len(pics)}장 {w}x{h}, 토막 {len(at) - 1}, crf {crf:g}, {out.stat().st_size // 1024} KB (웹 {(OUT / out.name).stat().st_size // 1024} KB)', flush=True)
def keys_of(n):
    """열쇠 그림의 자리: 웹의 벌에서 읽는다"""
    import subprocess; r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=flags', '-of', 'csv=p=0', str(OUT / f'e{n:02d}.mp4')], capture_output=True, text=True).stdout.split(); return [i for i, f in enumerate(r) if 'K' in f]
def still(n, e):
    """쉬는 때 = 으뜸 장면이 마지막 자세로 멈춰 있을 때. 그 그림 한 장을 따로 둔다"""
    if n == 13: return e
    name, at, s, first, *web = next((c for c in e['cuts'] if c[0] == STAR.get(n)), e['cuts'][0]); m = web[2]; v = cv2.VideoCapture(str(OUT / f'e{n:02d}.mp4')); im = None
    for _ in range(first + m): im = v.read()[1]
    M.webp(im, OUT / f'e{n:02d}-s.webp', 84); return {**e, 'rest': round(at + s - HOLD * .5, 3)}
def table():
    s = JS.read_text(encoding='utf-8') if JS.exists() else ''; return {int(a): json.loads(b) for a, b in re.findall(r'^  (\d+): (\{.*\}),?$', s, re.M)}
def write(T):
    JS.write_text('/* made by tools/ember.py : the scenes of light. page: { size, round: seconds, n: pictures in the file, rest: the second of the round in which the page is photographed, cuts: [[name, when it begins in the round, how long, its first picture, 1 = the web draws it, how much of its end goes on and on], ...], cues: { name: [[second, what happens], ...] } } */\nexport const EMBER = {\n' + ',\n'.join(f'  {n}: {json.dumps(T[n], ensure_ascii=False)}' for n in sorted(T)) + '\n};\n', encoding='utf-8')
if __name__ == '__main__':
    a = [x for i, x in enumerate(sys.argv[1:]) if not x.startswith('--') and not sys.argv[i].startswith('--')]; o = {x[2:]: sys.argv[i + 2] for i, x in enumerate(sys.argv[1:]) if x.startswith('--')}
    if '-h' in a or 'help' in o: raise SystemExit(__doc__)
    T = table()
    if 'stills' in sys.argv[1:]: a = [0]; T = {n: still(n, e) for n, e in T.items()}
    if 'win' in sys.argv[1:]: [win(n, float(o.get('crf', 40))) for n in ([int(x) for x in a if x.isdigit()] or ORDER)]; raise SystemExit
    for n in [int(x) for x in a if int(x)] if a else ORDER:
        e = make(n, float(o.get('kb', 700)))
        if e: e = still(n, e); T = {**table(), n: e}; write(T)
        elif n in T and not a: del T[n]; print(f'{n}장: 다 된 장면이 없다')
    write(T)
