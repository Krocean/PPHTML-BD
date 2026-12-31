"""publish_bd: 둘째 저장소에 올릴 수 없을 때, 다 된 덱을 PPHTML-BD 작업 브랜치의 2026-2027/ 에 놓는다(커밋과 올리기는 하지 않는다).   P k/publish_bd.py [--deck 파일.pptm]
  2026_2027.pptm, README.md(그 자리의 파일을 가리킨다. ?raw=true 는 누르면 바로 받아지게 한다), SOURCES.md, img/cover.jpg"""
import os, re, shutil, sys
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; O = '/home/user/PPHTML-BD/2026-2027'; deck = sys.argv[sys.argv.index('--deck') + 1] if '--deck' in sys.argv else Y + '/deck/2026_2027.pptm'
os.makedirs(O + '/img', exist_ok=True); n = os.path.getsize(deck); assert n < 99e6, '깃허브는 100MB 까지다'; mb = str(round(n / 1048576)); s = open(Y + '/ship/README.md', encoding='utf-8').read().replace('@MB@', mb)
s = s.replace('](https://krocean.github.io/ppt-html-100-decks/2026-2027/)\n', '](2026_2027.pptm?raw=true)\n', 1)
s = s.replace('**[▶ 브라우저에서 보기](https://krocean.github.io/ppt-html-100-decks/2026-2027/)** · ', '').replace('https://github.com/Krocean/ppt-html-100-decks/raw/main/2026-2027/2026_2027.pptm', '2026_2027.pptm?raw=true').replace('- **브라우저**: `index.html`은 인터넷 없이도 열립니다.\n', '')
s = s.replace('까만 화면에서 시작합니다. PowerPoint에서는 스스로 열리고, 브라우저에서는 한 번 누르면 열립니다. 소리를 켜고 보세요', '까만 화면에서 시작해 스스로 열립니다. 소리를 켜고 보세요')
assert '@MB@' not in s and 'ppt-html-100-decks' not in s and '브라우저' not in s, re.findall(r'.*(?:ppt-html-100-decks|브라우저).*', s)
shutil.copyfile(deck, O + '/2026_2027.pptm'); shutil.copyfile(Y + '/deck/SOURCES.md', O + '/SOURCES.md'); shutil.copyfile(Y + '/ship/cover.jpg', O + '/img/cover.jpg'); open(O + '/README.md', 'w', encoding='utf-8').write(s)
bad = [m for m in re.findall(r'\]\((?!http|#)([^)]+)\)', s) if not os.path.exists(os.path.join(O, m.split('?')[0]))]; print('크기', mb, 'MB  없는 링크:', bad or '없다'); [print(' ', os.path.getsize(os.path.join(d, x)), os.path.relpath(os.path.join(d, x), O)) for d, _, q in os.walk(O) for x in q]
