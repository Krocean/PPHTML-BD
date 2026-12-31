"""publish: 다 된 덱을 저장소 폴더로 옮긴다(커밋과 올리기는 하지 않는다).   P k/publish.py [--deck 파일.pptm]
  ppt-html-100-decks/2026-2027/  2026_2027.pptm, index.html, README.md, SOURCES.md, img/cover.jpg   +  README.md·README-EN.md 맨 앞의 '새로 추가' 앞에 새 구역(다시 돌리면 갈아 끼운다)"""
import os, re, shutil, sys
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; R = '/home/user/ppt-html-100-decks'; O = R + '/2026-2027'; deck = sys.argv[sys.argv.index('--deck') + 1] if '--deck' in sys.argv else Y + '/deck/2026_2027.pptm'
os.makedirs(O + '/img', exist_ok=True); n = os.path.getsize(deck); assert n < 99e6, '깃허브는 100MB 까지다'; mb = str(round(n / 1048576)); read = lambda f: open(f, encoding='utf-8').read()
def write(f, s): assert '@MB@' not in s; open(f, 'w', encoding='utf-8').write(s)
shutil.copyfile(deck, O + '/2026_2027.pptm'); shutil.copyfile(Y + '/deck/index.html', O + '/index.html'); shutil.copyfile(Y + '/deck/SOURCES.md', O + '/SOURCES.md'); shutil.copyfile(Y + '/ship/cover.jpg', O + '/img/cover.jpg'); write(O + '/README.md', read(Y + '/ship/README.md').replace('@MB@', mb))
for f, part, first in (('README.md', 'section.md', '## 새로 추가: '), ('README-EN.md', 'section-en.md', '## New: ')):
    s, p = read(f'{R}/{f}'), read(f'{Y}/ship/{part}').replace('@MB@', mb).strip() + '\n\n'; head = p.split('\n')[0]
    if head in s: i = s.index(head); j = s.index('\n## ', i + 5) + 1; s = s[:i] + p + s[j:]
    else: i = s.index('\n' + first) + 1; s = s[:i] + p + s[i:]
    write(f'{R}/{f}', s)
bad = [m for f in ('README.md', 'README-EN.md', '2026-2027/README.md') for m in re.findall(r'\]\((?!http|#)([^)]+)\)', read(f'{R}/{f}')) if not os.path.exists(os.path.join(R, os.path.dirname(f), m))]
print('크기', mb, 'MB  없는 링크:', bad or '없다'); [print(' ', os.path.getsize(os.path.join(d, x)), os.path.relpath(os.path.join(d, x), R)) for d, _, q in os.walk(O) for x in q]
