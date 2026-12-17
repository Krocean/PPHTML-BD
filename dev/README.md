# dev — 도구 묶음의 원본

스킬을 **쓰는 데는 필요 없다.** `assets/tools`(Edge 안에서 도는 변환·글꼴 도구), `assets/fonts`(글꼴 묶음), `assets/kit/theme-*.css`(테마)를 다시 만들 때만 쓴다. Node 가 필요하다.

```
npm install
node build.js          # src/convert.js, src/fonttool.js -> ../assets/tools/*.js, ../assets/corejs.min.txt
node build.js themes   # src/themes.js -> ../assets/kit/theme-*.css, themes.json (공개 디자인 값 패키지에서 계산)
node fontpack.js       # 글꼴 패키지와 C:\Windows\Fonts 의 Noto Sans/Serif KR -> ../assets/fonts/*.subset.ttf (build.js 를 먼저 돌린다)
```

- `src/convert.js` — CSS·JavaScript 변환 규칙(PostCSS 플러그인, 격자 정보 추출, Babel 호출).
- `src/fonttool.js` — HarfBuzz 로 글꼴 자르기, WOFF 포장.
- `src/themes.js` — 테마 17종. Material(색 도구로 계산), Fluent·Carbon·Cloudscape·Primer(공개 토큰에서 뽑음), 나머지는 손으로 적은 값. 변수 이름은 모든 테마가 같아야 한다.
- `fontpack.js` — 글꼴마다 자주 쓰는 한글 2,350자 + 영문·기호만 남긴다. 글꼴의 사용 조건은 `../assets/fonts/LICENSE-fonts.txt`.
- 고친 뒤에는 최신 문법 시험 페이지와 키트 템플릿을 `check-html.ps1` 로 다시 그려 비교 그림을 확인한다.

## PowerPoint 없이 하는 확인

스킬의 어느 파일이든 고친 뒤에 돌린다. Node 는 필요 없다. GitHub Actions(`.github/workflows/python-tests.yml`)가 올릴 때마다 같은 것을 돌린다.

- Python 테스트 여섯 묶음(Windows · macOS · Linux, Python 3.9 이상): `test_native_slides.py`, `test_portable_pptm.py`, `test_upgrade_pptm.py`, `test_docs.py`, `test_star.py`, `test_html_prep.py`(페이지 준비: Mac 제작기 쪽은 어디서나, Windows 제작기 쪽과 두 제작기 비교는 Windows 에서만 돈다). 하나씩 돌린다. Windows 는 `py -3 -B dev\test_docs.py -v`, Mac 은 `python3 -B dev/test_docs.py -v`.
- `check-static.ps1`(Windows): PowerShell 스크립트가 Windows PowerShell 5.1 에서 읽히는지, 코드 파일이 ASCII 인지, VBA 원본이 규칙을 지키는지(한 줄 1000자, `#If` 의 짝, `Declare PtrSafe`, Windows 선언이 Mac 이 읽는 쪽에 없는지, 모듈 목록 세 곳이 같은지), C# 도우미가 스크립트와 같은 `Add-Type` 호출로 컴파일되는지, 스크립트와 문서가 가리키는 파일이 있는지, `VERSION` 과 `CHANGELOG.md` 맨 위 항목이 같은지 본다. PowerPoint 도 브라우저도 띄우지 않고, 저장소의 파일을 바꾸지 않는다.

```
powershell -NoProfile -ExecutionPolicy Bypass -File dev\check-static.ps1
```

## PowerPoint 로 하는 확인: 쇼 시험의 판정

쇼 시험(`scripts\lib\show_test.ps1`), `html2ppt.ps1` 의 쇼 보고, 최신 엔진용 연결 코드(`assets\harness-head-wv.txt`, `assets\harness-tail-wv.txt`), 호스트 코드(`scripts\vba`)를 고친 뒤에 돌린다. PowerPoint 와 Edge WebView2 가 있어야 해서 GitHub Actions 에서는 돌지 않는다.

- `show-cases\<사례>\` — 쇼 시험이 한때 틀리게 판정한 덱을 작게 줄인 것. 페이지(`*.html`), 작업 파일(`job.json`), 보고에 있어야 할 것(`expect.json`: 종료 코드, `LIVE` · `NOT LIVE` 여야 하는 장, 보고에 있어야 할 글과 없어야 할 글).
  - `slide-shift` — 2번 장의 시험 동작이 `pptHtml.addShapes(.., "new")` 를 불러 덱 가운데에 슬라이드가 하나 생긴다. 뒤의 3·4번 장도 `LIVE` 여야 하고, 보고가 덱이 늘었다고 말해야 한다.
  - `chrome-global` — 페이지가 최상위에 `var chrome = …` 을 둔다. `LIVE` 여야 한다.
  - `never-ready` — 슬라이드 쇼에서만 페이지 끝이 잘려(1~3번 장), 또는 없는 주소로 떠나서(4번 장) `ready` 를 보내지 못한다. `NOT LIVE` 가 맞고, 보고는 PC 가 바쁘다는 말 대신 무엇을 찾아볼지 말해야 하며, 두 번째 방문은 없어야 한다.
  - `slow-start` — 멀쩡하지만 쇼에서 12초·22초 동안 바쁜 페이지. 쇼 시험이 "왜 조용한가" 를 물을 때 늦게 답하거나 제때 답하지 못한다. 그래도 `LIVE` 여야 하고, 그 뒤의 `eval` 답이 제 것이어야 한다.
  - `late-answer` — 1번 장의 시험 동작(`spin()`)이 그 페이지를 바쁘게 붙잡아 두어 호스트가 8초 뒤에 기다리기를 그만둔다. 2번 장의 시험 동작(`hold()`)이 1번 장을 풀어 주고, 1번 장의 늦은 답들이 호스트에 닿는 동안 제 답을 미룬다. `hold()` 와 바로 뒤의 `who()` 에 적힌 답이 2번 장의 것이어야 한다(호스트가 답을 받는 자리가 하나이던 때에는 `hold() => 0`, 1번 장의 늦은 답이었다). 두 페이지는 서로 다른 브라우저 프로세스라서 쿠키로 신호를 주고받는다(`document.cookie` 는 스크립트 도중에도 브라우저에서 새로 읽힌다).
- `check-show.ps1` — 사례마다 `html2ppt.ps1` 로 덱을 만들어 숨은 슬라이드 쇼로 돌리고, 그 보고를 `expect.json` 과 맞춰 본다. PowerPoint 창이 열려 있으면 아무것도 시작하지 않고 종료 코드 75 로 끝난다(`-Anyway` 를 주면 돌린다). 덱은 스킬의 작업 폴더에 만들고 저장소의 파일은 바꾸지 않는다.

```
powershell -NoProfile -ExecutionPolicy Bypass -File dev\check-show.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File dev\check-show.ps1 -Case slide-shift
```

## 다 만든 덱을 확인하기: run-deck.ps1

이미 만들어진 `.pptm`을 숨은 슬라이드 쇼로 돌려 장마다 `LIVE` / `NOT LIVE`를 말한다. 다시 만들지 않으므로 공개한 예시 덱이나 받은 파일을 확인할 때 쓴다. 덱 파일은 바꾸지 않는다. 종료 코드는 `0` 모두 LIVE · `1` 아닌 장이 있음 · `3` 돌리지 못함.

```
powershell -NoProfile -ExecutionPolicy Bypass -File dev\run-deck.ps1 C:\work\덱.pptm
powershell -NoProfile -ExecutionPolicy Bypass -File dev\run-deck.ps1 C:\work\덱.pptm -Protect -Only 1,2 -Shots C:\work\shots
```

- `-Protect` — 문서 보안(DRM) 프로그램이 있는 PC를 흉내 낸다. 시작한 뒤에 `%TEMP%`에 새로 생긴 페이지 파일을 알아볼 수 없게 바꾼다. 3.6까지의 실행부는 여기서 `NOT LIVE`가 되고, 3.7부터는 파일을 쓰지 않아 `LIVE`다.
- `-Engine classic` · `-Engine runtime` — 기존 엔진(IE11)으로, 또는 Office의 `WebView2Loader.dll` 없이 설치된 런타임을 직접 불러 돌린다.
