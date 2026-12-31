"""hostpub: 웹판(deck/.build/hosted)을 링크로 올릴 폴더로 옮기고, 찾기용 한 줄을 넣고, 크기를 본다. 올리지는 않는다.
  P k/hostpub.py [--from 폴더]   -> ship/hosted/ (index.html, m1.txt ...)"""
import sys, os, re, shutil, glob
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; src = sys.argv[sys.argv.index('--from') + 1] if '--from' in sys.argv else Y + '/deck/.build/hosted'; out = Y + '/ship/hosted'
SEARCH = '2026년의 마지막 1초 안에서 열두 달을 되돌아보는 13쪽짜리 발표입니다. 달마다 그달에 실제로 쓰인 한마디가 하나씩 있고, 나머지는 그림과 움직임과 소리가 이야기합니다. 누르면 다음 장으로 넘어가고 소리가 납니다. 개인이 만든 비공식 작품입니다.'
F = sorted(f for f in os.listdir(src) if not f.startswith('.')); assert 'index.html' in F, src
os.makedirs(out, exist_ok=True); [os.remove(f) for f in glob.glob(out + '/*') if os.path.isfile(f)]
for f in F: shutil.copyfile(f'{src}/{f}', f'{out}/{f}')
s = open(out + '/index.html', encoding='utf-8').read(); assert s.lstrip().lower().startswith('<!doctype html>') and '<title>' in s and 'width=device-width' in s and s.count('<meta name="theme-color"') == 1
if 'claude:search' not in s: s = s.replace('<meta name="theme-color"', f'<meta name="claude:search" content="{SEARCH}"><meta name="theme-color"', 1); open(out + '/index.html', 'w', encoding='utf-8').write(s)
size = {f: os.path.getsize(f'{out}/{f}') / 1048576 for f in F}; print(*[f'{f} {v:.2f}' for f, v in size.items()], f'= {sum(size.values()):.1f} MB'); assert max(size.values()) < 32 and sum(size.values()) < 64 and size['index.html'] < 16
bad = [w for w in re.findall(r'https?://[^\s"\'<>)]+', s) if not re.search(r'w3\.org|schemas', w)]; print('밖으로 나가는 주소:', sorted(set(bad))[:6] or '없음')
print('파일 목록:', [dict(**{'as': f, 'path': f'{out}/{f}'}) for f in F])
