#!/usr/bin/env python3
"""그림과 영화를 덱의 재료로 바꾼다.  $Y/bl/bin/python media.py ...

  media.py plate 그림.png 깊이.png|- 나올곳/p02.webp      판: 2560x1440 WebP + 작은 판 p02-s.webp(1600x900) + 깊이 p02-z.webp(640x360, 가까울수록 밝다)
  media.py film  장면폴더|영화파일 나올곳/t02.mp4 [--fps 60] [--w 1600] [--crf 23]
  media.py santa 색폴더 가림폴더 나올곳/santa.mp4          왼쪽 반 = 색, 오른쪽 반 = 가림
  media.py still 영화.mp4 몇째그림 나올곳.webp [--w 1600]     영화의 그림 한 장을 WebP 로
  media.py ink 골.png 차례.png 나올곳/p03-ink.webp           빛이 획을 따라 지나갈 글씨: 골 안(흰색)과 획의 차례(어두운 데서 밝은 데로). 왼쪽 반 = 골과 그 둘레의 번짐, 오른쪽 반 = 차례
  media.py seven ../film/c04-seven ../deck/media/c04-seven.mp4 [--kb 700]   4장의 일곱 사람(투명 그림 0000.png.. 와 발밑 stage.png). 왼쪽 반 = 가림을 곱한 색, 오른쪽 반 = 가림.
                                                          처음 36장은 한 번, 그 뒤가 되풀이라 0과 36이 키 프레임이다
  media.py fit   ../film ../deck/media --mb 13            웹의 벌만: 다 그린 영화(film/tNN.mp4 xNN-*.mp4 lNN)를 모두 같은 화질로, 더한 크기가 13MB 를 넘지 않는 가장 좋은 화질로 굽는다 [--only t02,t03]
  media.py new   ../film ../deck/media                     film/ 에 새로 온 것만 골라 지금 쓰는 벌(NOW: 웹과 맥의 H.264, 윈도우의 AV1)로 굽는다. 구워 둔 것과 원본·화질·설정이 같으면 지나간다 [--only t05,l01]
                                                          다른 화질(crf)로는 --web 26 --win 46, 맥의 HEVC 벌까지는 --mac 32 를 붙인다(파일이 너무 커질 때만)
  media.py bake  ../film ../deck/media --for mac --mb 20    한 벌만: 맥 쪽 = HEVC(media/mac/), 윈도우 쪽(--for win) = AV1(media/win/). film/ 의 tNN.mp4, xNN-*.mp4, lNN 을 모두 같은 화질로,
                                                          더한 크기가 그 아래인 가장 좋은 화질로 굽는다. --crf 31 을 주면 재지 않고 그 화질로 [--only t01,t08] [--threads 2] [--preset 이름] [--tiles 0|1|2]
                                                          한 번 구운 것은 deck/.build/bake 에 남아 같은 원본을 같은 화질로 두 번 굽지 않는다: 영화가 하나 올 때마다 new 로 굽고, 다 모이면 bake --mb 로 맞춘다
    되풀이 lNN 은 film/lNN.mp4 나 그림 폴더 film/lNN/0000.png 에서 온다. 폴더의 빠르기는 표 RATE 나 폴더 안의 fps.txt, 또는 --fps. 폴더는 film/done/lNN 이 생긴 뒤에만(아직 그리는 중일 수 있다) 굽고, --only 로 부르면 그래도 굽는다
파일 이름 (덱의 media/ 폴더):
  pNN.webp 판   pNN-s.webp 작은 판   pNN-z.webp 깊이   tNN.mp4 앞 장에서 NN장으로 오는 넘김   lNN.mp4 되풀이(판 대신 바탕)
  cNN-이름.mp4 NN장의 작은 되풀이(영상 구역)   xNN-이름.mp4 NN장의 다른 영화(13장)   santa.mp4   bNN.mp3 배경 소리   wNN.mp3 넘김 소리   sNN-이름.mp3 그 밖의 소리
  mac/, win/ 폴더: 같은 이름의 다른 벌. 거기 없는 것은 media/ 의 것을 쓴다. 맥 쪽과 윈도우 쪽을 모두 H.264 로 되돌리려면 두 폴더의 영화를 치우면 된다
영화: H.264 High 8비트 4:2:0(맥 HEVC Main, 윈도우 AV1 Main), BT.709, 첫 장만 키 프레임, B 프레임 없음. 되풀이 영화는 끝 다음이 바로 첫 장이다."""
import os, re, subprocess, sys, json, numpy as np, cv2
from pathlib import Path
def webp(img, out, q=82):
    ok, b = cv2.imencode('.webp', np.uint8(np.clip(img, 0, 1) * 255 + .5) if img.dtype != np.uint8 else img, [cv2.IMWRITE_WEBP_QUALITY, q]); Path(out).write_bytes(b.tobytes())
def plate(img, out, z=None, q=82):
    """img: BGR 0..1 (h,w,3); z: (h,w) 0..1 가까울수록 밝다"""
    out = Path(out); webp(cv2.resize(img, (2560, 1440), interpolation=cv2.INTER_AREA if img.shape[1] > 2560 else cv2.INTER_CUBIC), out, q); webp(cv2.resize(img, (1600, 900), interpolation=cv2.INTER_AREA), out.with_name(out.stem + '-s.webp'), 78)
    if z is not None: webp(cv2.GaussianBlur(cv2.resize(z.astype(np.float32), (640, 360), interpolation=cv2.INTER_AREA), (0, 0), 1.2), out.with_name(out.stem + '-z.webp'), 88)
ZONES = dict(l01='0,0,q=21/342,359,q=26') # 되풀이의 이음새: 첫 그림과 마지막 0.3초만 더 곱게 굽는다. 그러지 않으면 되풀이할 때마다 멈춰 있는 숫자의 질감이 한 번 움찔한다(왼쪽 2: 7.6 → 4.5, 원본 3.8)
X264 = 'keyint=infinite:min-keyint=1:scenecut=0:bframes=0:ref=3:aq-mode=3:aq-strength=0.9:deblock=0,0:open-gop=0:stitchable=0:colorprim=bt709:transfer=bt709:colormatrix=bt709'
def film(frames, out, fps=60, crf=23, preset='slow', w=None, h=None, keys=(), nice=0):
    """frames: BGR 0..1 그림들(차례로) 또는 ffmpeg 이 읽는 입력(문자열 목록). keys: 첫 장 말고도 키 프레임이 될 그림 번호들"""
    out = Path(out); part = out.with_name('.' + out.name) # 다 된 것만 제 이름을 얻는다
    cmd = [*(['nice', '-n', str(nice)] if nice else []), 'ffmpeg', '-y', '-loglevel', 'error', '-threads', '3']; vf = 'scale=out_color_matrix=bt709:out_range=tv' + (f':w={w}:h={h or round(w * 9 / 16)}:flags=lanczos' if w else '') + ',format=yuv420p'
    end = ['-an', '-vf', vf, '-c:v', 'libx264', '-profile:v', 'high', '-preset', preset, '-crf', str(crf), '-x264-params', X264 + (f':zones={ZONES[out.stem]}' if out.stem in ZONES else ''), *(['-force_key_frames', ','.join(f'{max(0, k - .25) / fps:.6f}' for k in keys)] if keys else []), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-r', str(fps), '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', str(part)]
    if isinstance(frames, list): subprocess.run(cmd + frames + end, check=True); return part.replace(out)
    p = None
    for f in frames:
        b = np.uint8(np.clip(f, 0, 1) * 255 + .5) if f.dtype != np.uint8 else f
        if p is None: p = subprocess.Popen(cmd + ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{b.shape[1]}x{b.shape[0]}', '-r', str(fps), '-i', '-'] + end, stdin=subprocess.PIPE)
        p.stdin.write(b.tobytes())
    p.stdin.close(); assert p.wait() == 0; part.replace(out)
FAKES = Path(__file__).resolve().parent.parent / 'deck/.build/fake.json'
def free(out):
    """임시 그림을 써도 되는가: film/done/ 에 이름이 있거나 남이 넣은 파일이면 안 된다"""
    out = Path(out); d = Path(__file__).resolve().parent.parent / 'film/done'; known = json.loads(FAKES.read_text()) if FAKES.exists() else {}
    if d.exists() and any(f.name.split('.')[0] == out.stem for f in d.iterdir()): return False
    return not out.exists() or known.get(out.name) == out.stat().st_mtime
def fake(out):
    """임시로 만든 파일을 적어 둔다(남의 것과 가려내려고)"""
    known = json.loads(FAKES.read_text()) if FAKES.exists() else {}
    for f in Path(out).parent.glob(Path(out).stem + '*'):
        if f.stem in (Path(out).stem, Path(out).stem + '-s', Path(out).stem + '-z'): known[f.name] = f.stat().st_mtime
    FAKES.write_text(json.dumps(known, indent=0))
class safe:
    """plate 와 film 과 같지만 남의 파일은 두고, 만든 것은 적어 둔다"""
    @staticmethod
    def plate(img, out, *a, **k): free(out) and (plate(img, out, *a, **k), fake(out))
    @staticmethod
    def film(frames, out, *a, **k): free(out) and (film(frames, out, *a, **k), fake(out))
def folder(d, fps):
    d = Path(d)
    if d.is_file(): return ['-i', str(d)]
    f = sorted(x for x in d.iterdir() if x.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp', '.tif')); l = d / '.list.txt'; l.write_text(''.join(f"file '{x.resolve()}'\nduration {1 / fps:.8f}\n" for x in f)); return ['-f', 'concat', '-safe', '0', '-r', str(fps), '-i', str(l)]
def fit(src, out, mb, only=None, fps=None):
    """모두 같은 crf(같은 화질)로 굽되 더한 크기가 mb 를 넘지 않게 한다. 크기는 crf 가 6 늘 때마다 거의 반이 된다: 어림으로 한 번, 진짜로 한두 번"""
    import tempfile; from math import log2; src, out = Path(src), Path(out); M = masters(src, only, fps, r'|c\d\d-(?!seven$)\w+'); J = {k: (j['put'], j['r']) for k, j in M.items()}
    if not J: raise SystemExit('구울 영화가 없다')
    want = mb * 1048576; T = Path(tempfile.mkdtemp(prefix='fit', dir=out)); size = {}
    def bake(c, preset):
        for k, (i, r) in J.items(): film(i, T / f'{k}.mp4', r, round(c, 1), preset); size[k] = (T / f'{k}.mp4').stat().st_size
        t = sum(size.values()); print(f'  crf {c:.1f} {preset}: {t / 1048576:.2f} MB', flush=True); return t
    clip = lambda c: min(34, max(16, c)); c0 = 26.; t0 = bake(c0, 'veryfast'); c = clip(c0 + 6 * log2(t0 / want)); t = bake(c, 'slow'); k = 1 / 6 # k: 크기가 반이 되는 빠르기(crf 하나에)
    for _ in range(2):
        if t <= want and (t > .92 * want or c <= 16): break
        c0, t0, c = c, t, clip(c + log2(t / want / .97) / k)
        if c == c0: break
        t = bake(c, 'slow'); k = min(.3, max(.08, log2(t0 / t) / (c - c0)))
    for f in T.iterdir(): f.replace(out / f.name); made(out, 'web', f.stem, M[f.stem], float(round(c, 1)))
    T.rmdir(); print(f'crf {c:.1f}, 모두 {t / 1048576:.1f} MB: ' + '  '.join(f'{k} {v // 1024}' for k, v in size.items()) + ' KB'); return c
WHO = dict(mac=dict(name='HEVC', step=.5, guess=31., least=18, most=40, half=6.), win=dict(name='AV1', step=1, guess=44, least=20, most=60, half=10.))
# SVT-AV1 은 root 로 돌면 제 일꾼을 실시간 등급에 넣어 다른 일을 모두 밀어낸다(nice 도 듣지 않는다): 그럴 권리 없이 부른다
CALM = ['setpriv', '--inh-caps=-sys_nice', '--bounding-set=-sys_nice'] if __import__('shutil').which('setpriv') and __import__('os').geteuid() == 0 else []
def coded(who, crf, preset, threads, tiles):
    c = 'colorprim=bt709:transfer=bt709:colormatrix=bt709:range=limited'
    if who == 'mac': return ['-c:v', 'libx265', '-preset', preset or 'slow', '-crf', f'{crf:g}', '-tag:v', 'hvc1', '-x265-params', f'keyint=9999:min-keyint=9999:scenecut=0:bframes=0:aq-mode=3:info=0:pools={threads}:frame-threads={min(2, threads)}:log-level=error:{c}']
    # fast-decode 는 5 이상의 preset 에서만 듣는다: 프로그램으로 풀 때 그림 한 장에 드는 일이 15~20% 준다(7.1 → 5.9ms). 4 보다 5 를 쓰는 까닭이다
    return ['-c:v', 'libsvtav1', '-preset', preset or '5', '-crf', str(round(crf)), '-g', '9999', '-svtav1-params', f'tune=0:enable-overlays=0:scd=0:tile-columns={tiles}:lp={threads}' + (':fast-decode=1' if int(preset or 5) > 4 else '')]
NOW = dict(web=26., win=46.) # 지금 쓰는 벌과 화질. 맥은 웹의 H.264 를 그대로 쓴다
def way(who, preset=None, tiles=2):
    """굽는 설정의 지문(화질의 숫자는 뺀다). 설정이 바뀌면 new 가 다시 굽는다"""
    import hashlib; return hashlib.sha1((X264 if who == 'web' else ' '.join(coded(who, 0, preset, 0, tiles))).encode()).hexdigest()[:6]
FIRST = dict(web='9a7ddf', mac='d4cb03', win='539481') # 지문을 적기 시작하기 전에 구운 것들의 설정
NICE = int(os.environ.get('BAKE_NICE', 10))
RATE = dict(l01=60, l13=60) # 그림 폴더로 온 되풀이의 빠르기. 여기 없으면 30
probe = lambda f, *w: subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', *w, '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.split()
def masters(src, only=None, fps=None, more=''):
    """film/ 에 있는 영화들: 이름 → 넣을 것(ffmpeg 의 말), 빠르기 r, 그림 수 n, 원본의 지문 sign"""
    src, J = Path(src), {}
    for f in sorted(src.iterdir()):
        k = 't01' if f.stem == 'i01' else f.stem # (여는 영화의 원본은 i01 이라고도 한다: 둘 다 있으면 새것)
        if not re.fullmatch(r't\d\d|l\d\d|x\d\d-\w+' + more, k) or only and k not in only: continue
        if f.suffix == '.mp4':
            st = f.stat(); r = probe(f, '-show_entries', 'stream=r_frame_rate')
            if not r: print(f'{f.name}: 읽을 수 없다(아직 쓰는 중인가)'); continue
            if k not in J or J[k]['at'] < st.st_mtime: J[k] = dict(at=st.st_mtime, put=['-i', str(f)], r=r[0], n=len(probe(f, '-show_entries', 'packet=flags')), sign=f'{f.name} {st.st_size} {st.st_mtime_ns}')
        elif k[0] == 'l' and (f / '0000.png').exists() and not (src / f'{k}.mp4').exists():
            L = sorted(f.glob('[0-9][0-9][0-9][0-9].png')); note = f / 'fps.txt'; r = fps or (int(note.read_text()) if note.exists() else RATE.get(k, 30))
            if not only and not (src / 'done' / k).exists(): print(f'{k}: 지나간다. 그림이 {len(L)}장 있지만 film/done/{k} 가 없다'); continue
            if [int(x.stem) for x in L] != list(range(len(L))): raise SystemExit(f'{k}: 빠진 그림이 있다({len(L)}장, 마지막 {L[-1].name})')
            st = [x.stat() for x in L]; J[k] = dict(at=max(x.st_mtime for x in st), put=['-framerate', str(r), '-i', str(f / '%04d.png')], r=f'{r}/1', n=len(L), sign=f'{k}/ {len(L)} {r} {sum(x.st_size for x in st)} {max(x.st_mtime_ns for x in st)}')
    return J
def seam(k, j, o):
    """되풀이의 이음새: 끝 그림에서 첫 그림으로 넘어갈 때 원본보다 얼마나 더 튀는가(0..255 의 밝기, 평균). 키 프레임은 그 앞의 그림들과 다르게 뭉개지므로 되풀이마다 화면이 한 번 움찔할 수 있다"""
    def ends(put): r = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '2', *put, '-vf', f"select='lt(n,2)+gte(n,{j['n'] - 2})',scale=800:450:flags=area,format=gray", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(4, 450, 800).astype(np.float32)
    a, b = ends(j['put']), ends(['-i', str(o)]); d = lambda p, q: float(np.abs(p - q).mean()); print(f'  {k}: 끝에서 처음으로 {d(b[3], b[0]):.2f} (원본 {d(a[3], a[0]):.2f}), 그 앞뒤의 그림 사이 {d(b[2], b[3]):.2f} {d(b[0], b[1]):.2f} (원본 {d(a[2], a[3]):.2f} {d(a[0], a[1]):.2f})')
def bake(src, out, who, mb=None, crf=None, only=None, preset=None, threads=2, tiles=2, fps=None):
    """tNN, xNN-*, lNN 을 맥(HEVC) 이나 윈도우(AV1) 쪽으로 굽는다. 모두 같은 crf 다. 크기를 맞출 때: 빠른 설정으로 한 번 재어 어림하고, 진짜 설정으로 한두 번"""
    import hashlib; from math import log2, ceil; out, W, J = Path(out), WHO[who], masters(src, only, fps); T = out.parent / '.build/bake' / who; T.mkdir(parents=True, exist_ok=True)
    if not J: raise SystemExit('구울 영화가 없다')
    def make(k, c, how=preset):
        j = J[k]; sig = hashlib.sha1(f'{j["sign"]} {coded(who, c, how, 0, tiles)}'.encode()).hexdigest()[:8]; o = T / f'{k}-{c:g}{"-" + how if how else ""}-{sig}.mp4'
        if not o.exists():
            part = o.with_name('.' + o.name)
            subprocess.run([*CALM, 'nice', '-n', str(NICE), 'ffmpeg', '-y', '-loglevel', 'error', '-threads', str(threads), *j['put'], '-an', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', *coded(who, c, how, threads, tiles), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                '-r', j['r'], '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', str(part)], check=True, stderr=subprocess.DEVNULL if who == 'win' else None)
            b = probe(part, '-show_entries', 'packet=flags'); keys = [i for i, x in enumerate(b) if x[0] == 'K']
            if len(b) != j['n'] or keys != [0]: raise SystemExit(f'{k}: 그림 {j["n"]}장이 {len(b)}장이 되었거나 키 프레임이 첫 장만이 아니다 {keys[:5]}')
            part.replace(o); print(f'  {k} crf {c:g}{" " + how if how else ""}: {o.stat().st_size / 1024:.0f} KB, 그림 한 장에 {o.stat().st_size / len(b) / 1024:.1f} KB', flush=True)
            if k[0] == 'l' and len(b) > 3: seam(k, j, o)
        return o
    total = lambda c, *a: sum(make(k, c, *a).stat().st_size for k in J); MB = 1048576
    if crf is None:
        want, quick = mb * MB, {'mac': 'veryfast', 'win': '9'}[who]; g, half = W['guess'], W['half']; fit_ = lambda c, t: max(W['least'], min(W['most'], ceil((c + half * log2(t / want)) / W['step'] - .1) * W['step'])); done = {}
        c = fit_(g, total(g, quick)) if len(J) > 1 and not preset else g
        for _ in range(3):
            t = done[c] = total(c); print(f'  crf {c:g}: 모두 {t / MB:.2f} MB', flush=True)
            if len(done) > 1: (c1, t1), (c2, t2) = sorted(done.items())[:2]; half = min(16., max(4., (c2 - c1) / max(.05, log2(t1 / t2))))
            n = fit_(c, t)
            if n in done or t <= want and t > .93 * want: break
            c = n
        fits = [c for c, t in done.items() if t <= want]; crf = min(fits) if fits else max(done)
        if not fits: print(f'  {mb} MB 안에 들지 않는다')
    D = out / who; D.mkdir(exist_ok=True); size = {}
    for k in J: o = make(k, crf); p = D / ('.' + k + '.mp4'); p.write_bytes(o.read_bytes()); p.replace(D / f'{k}.mp4'); size[k] = o.stat().st_size; made(out, who, k, J[k], crf, how=way(who, preset, tiles))
    print(f'{W["name"]} crf {crf:g}: 이번 것 {sum(size.values()) / MB:.1f} MB, {D} 의 영화 모두 {sum(f.stat().st_size for f in D.glob("*.mp4")) / MB:.1f} MB: ' + '  '.join(f'{k} {v // 1024}' for k, v in size.items()) + ' KB'); return crf
def made(out, who, k, j, crf, ask=False, how=None):
    """어느 원본을 어떤 화질, 어떤 설정(way)으로 구워 두었는지(<덱>/.build/bake/made.json). ask: 이미 그대로 있는가"""
    f = Path(out).parent / '.build/bake/made.json'; f.parent.mkdir(parents=True, exist_ok=True); l = json.loads(f.read_text()) if f.exists() else {}; to = Path(out) / ('' if who == 'web' else who) / f'{k}.mp4'
    how = how or way(who)
    if ask: e = l.get(f'{who}/{k}'); return bool(e) and to.exists() and (e if len(e) > 3 else [*e, FIRST[who]]) == [j['sign'], crf, to.stat().st_size, how]
    l[f'{who}/{k}'] = [j['sign'], crf, to.stat().st_size, how]; f.write_text(json.dumps(l, indent=0, ensure_ascii=False))
def new(src, out, want, only=None, fps=None, **how):
    """film/ 에 새로 온 것만 세 벌로. want: {'web': 26, 'win': 46, 'mac': 32}"""
    src, out = Path(src), Path(out); J = masters(src, only, fps); did = 0
    for k, j in J.items():
        for who, crf in want.items():
            if made(out, who, k, j, crf, ask=True, how=None if who == 'web' else way(who, tiles=how.get('tiles', 2))): continue
            did += 1; print(f'{k} → {who}, crf {crf:g}', flush=True)
            if who != 'web': bake(src, out, who, crf=crf, only=[k], fps=fps, **how); continue
            film(j['put'], out / f'{k}.mp4', j['r'], f'{crf:g}', nice=NICE); n = len(probe(out / f'{k}.mp4', '-show_entries', 'packet=flags'))
            if n != j['n']: raise SystemExit(f'{k}: 그림 {j["n"]}장이 {n}장이 되었다')
            made(out, who, k, j, crf); print(f'  {(out / f"{k}.mp4").stat().st_size / 1024:.0f} KB')
            if k[0] == 'l' and n > 3: seam(k, j, out / f'{k}.mp4')
    print(f'구운 것 {did}' if did else '새로 온 것이 없다: ' + ' '.join(J))
def seven(src, out, kb=700, fps=30, intro=36):
    """일곱 사람. 발밑의 무대(stage.png)는 처음 .55초 동안 켜지고, 사람은 그 위에 선다. 색에는 가림을 미리 곱한다(가장자리에 딴 색이 돌지 않게)"""
    from math import log2; src = Path(src); L = sorted(src.glob('[0-9]*.png')); rgba = lambda f: cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; g = rgba(src / 'stage.png') if (src / 'stage.png').exists() else None
    if len(L) < 156: raise SystemExit(f'아직 {len(L)}장뿐이다(156장이어야 한다)')
    def pics():
        for i, f in enumerate(L):
            q = rgba(f); a = q[..., 3:]; c = q[..., :3] * a
            if g is not None: u = min(1, i / fps / .55); u = u * u * (3 - 2 * u); b = g[..., 3:] * u; c = c + g[..., :3] * b * (1 - a); a = a + b * (1 - a)
            yield np.concatenate([c, np.repeat(a, 3, 2)], 1)
    P = [np.uint8(np.clip(x, 0, 1) * 255 + .5) for x in pics()]; crf = 25.
    for _ in range(4):
        film(iter(P), out, fps, round(crf, 1), keys=(0, intro)); s = Path(out).stat().st_size / 1024; print(f'  crf {crf:.1f}: {s:.0f} KB')
        if s <= kb: break
        crf += max(.6, 6 * log2(s / kb / .96))
if __name__ == '__main__':
    a = [x for i, x in enumerate(sys.argv[1:]) if not x.startswith('--') and not sys.argv[i].startswith('--')]; o = {x[2:]: sys.argv[i + 2] for i, x in enumerate(sys.argv[1:]) if x.startswith('--')}
    if not a: raise SystemExit(__doc__)
    if a[0] == 'plate': plate(cv2.imread(a[1]).astype(np.float32) / 255, a[3], None if a[2] == '-' else cv2.imread(a[2], 0).astype(np.float32) / 255, int(o.get('q', 82)))
    elif a[0] == 'film': fps = int(o.get('fps', 60)); film(folder(a[1], fps), a[2], fps, o.get('crf', 23), o.get('preset', 'slow'), int(o['w']) if 'w' in o else None)
    elif a[0] == 'still':
        v = cv2.VideoCapture(a[1]); im = None
        for _ in range(int(a[2]) + 1): im = v.read()[1]
        w = int(o.get('w', 1600)); webp(cv2.resize(im, (w, round(w * 9 / 16)), interpolation=cv2.INTER_AREA) if im.shape[1] != w else im, a[3], int(o.get('q', 78))); raise SystemExit
    elif a[0] == 'ink':
        m, s = (cv2.imread(f, 0).astype(np.float32) / 255 for f in a[1:3]); halo = np.clip(cv2.GaussianBlur(m, (0, 0), m.shape[1] / 70) * 1.7, 0, 1); webp(np.repeat(np.hstack([.5 * halo + .5 * m, s])[..., None], 3, 2), a[3], int(o.get('q', 82))); print(a[3], Path(a[3]).stat().st_size); raise SystemExit
    elif a[0] == 'seven': seven(a[1], a[2], float(o.get('kb', 700)))
    elif a[0] == 'fit': fit(a[1], a[2], float(o.get('mb', 13)), o['only'].split(',') if 'only' in o else None, int(o['fps']) if 'fps' in o else None); raise SystemExit
    elif a[0] == 'bake':
        if o.get('for') not in WHO or not ('mb' in o or 'crf' in o): raise SystemExit('--for mac|win 과 --mb 나 --crf 가 있어야 한다')
        bake(a[1], a[2], o['for'], float(o['mb']) if 'mb' in o else None, float(o['crf']) if 'crf' in o else None, o['only'].split(',') if 'only' in o else None, o.get('preset'), int(o.get("threads", 2)), int(o.get("tiles", 2)), int(o['fps']) if 'fps' in o else None); raise SystemExit
    elif a[0] == 'new':
        w = {k: float(o[k]) for k in ('web', 'win', 'mac') if k in o} or NOW
        new(a[1], a[2], w, o['only'].split(',') if 'only' in o else None, int(o['fps']) if 'fps' in o else None, threads=int(o.get("threads", 2)), tiles=int(o.get("tiles", 2))); raise SystemExit
    elif a[0] == 'santa':
        fps = int(o.get('fps', 60)); g = lambda d: sorted(x for x in Path(d).iterdir() if x.suffix.lower() in ('.png', '.jpg')); film((np.concatenate([cv2.imread(str(c)), cv2.cvtColor(cv2.imread(str(m), 0), cv2.COLOR_GRAY2BGR)], 1) for c, m in zip(g(a[1]), g(a[2]))), a[3], fps, o.get('crf', 24))
    else: raise SystemExit(__doc__)
    print(*[f'{f.name} {f.stat().st_size / 1024:.0f} KB' for f in Path(a[-1]).parent.glob(Path(a[-1]).stem + '*')])
