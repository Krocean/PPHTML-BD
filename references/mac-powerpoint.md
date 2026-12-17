# Windows와 Mac에서 같은 PPTM 쓰기

**Windows에서 만들든 Mac에서 만들든 PPTM 한 파일이 두 운영체제에서 같은 페이지를 보여 준다.** 두 제작기는 모든 HTML 장에 두 가지를 함께 넣는다.

- **Windows 실행부**(VBA, Edge WebView2): PowerPoint for Windows(2013 이상)에서 매크로를 허용하면 페이지가 HTML 자리에서 그대로 돈다. 페이지 안의 넘기기(`pptHtml.next()` 등), 파일에 남는 `saveState`, 키트의 장 고르기·고치기·펜이 모두 된다.
- **대화형 콘텐츠 블록**(Microsoft 365): 같은 `htmlArea`에 같은 페이지를 한 번 더 담는다. PowerPoint for Mac과, 이 기능이 있는 Windows PowerPoint(매크로를 막았을 때 포함)가 매크로 없이 이것을 돌린다.

Windows에서 실행부가 돌면 쇼 동안 블록을 숨겨 페이지가 한 번만 돈다(쇼가 끝나면 되돌림). Mac에서는 VBA가 아무 일도 하지 않는다(Windows 코드는 `#If Mac`으로 Mac에서 컴파일되지 않는다).

## 목차

1. [Mac에서 만들기](#mac에서-만들기) — 명령, 옵션, 출력 줄과 종료 코드, 페이지를 쓸 때 알 것
2. [받는 사람에게 알릴 것](#받는-사람에게-알릴-것) — 쇼 시작, 매크로 질문, Esc
3. [Windows와 Mac의 차이](#windows와-mac의-차이) — 되는 것과 안 되는 것
4. [예전에 만든 pptm을 양쪽용으로 바꾸기](#예전에-만든-pptm을-양쪽용으로-바꾸기) — `upgrade_pptm.py`, 블록을 빼는 `--no-mac`
5. [Windows에서 만들기](#windows에서-만들기) — `html2ppt.ps1`, `-NoMac`, `-Portable`
6. [예제 열기](#예제-열기) — `examples/mac/Workshop-Mac.pptm`
7. [지원 범위와 검증](#지원-범위와-검증) — 실제 Mac에서 확인한 것과 못 한 것

## Mac에서 만들기

Mac에는 Windows PowerShell과 PowerPoint 자동화가 없다. 그래서 SKILL.md의 절차 가운데 PowerShell 명령(`doctor.ps1`, `new-deck.ps1`, `check-html.ps1`, `html2ppt.ps1`)과 숨은 슬라이드 쇼 시험은 건너뛴다. **Star 물음은 건너뛰지 않는다.** 만들기 전에 SKILL.md "처음 한 번: 저장소 Star 물어보기"를 `star.ps1` 대신 `python3 scripts/star.py`로 한다(나오는 줄은 같고 스위치는 `--yes`·`--no`, 대답은 `~/Library/Application Support/ppt-html/star.json`에 남는다). 내용과 디자인을 정하고 페이지를 쓰는 법(SKILL.md "먼저 세 가지를 정한다", `modern-web.md`, `storytelling.md`)은 그대로 따른다.

덱 폴더는 손으로 시작한다. `assets/kit` 폴더를 덱 폴더의 `kit/`로 복사하고, `assets/page-blank.html`을 `pages/01.html`처럼 복사해 `{{TITLE}}`·`{{LABEL}}`을 채운다(빈 페이지는 `../kit/`의 테마·키트를 건다). 키트가 필요 없으면 그 줄을 지우고 평범한 HTML 한 파일로 써도 된다.

저장소 루트에서 Python 3.9 이상으로 실행한다. 별도 Python 패키지는 필요 없다. 각 입력 파일이 결과 파일의 한 장이 된다.

```sh
python3 scripts/portable_pptm.py -o 발표.pptm 표지.html 계산기.html
```

예제를 다시 만들 때에는 첫 두 장을 일반 슬라이드로 지정하고, 단추와 목적지를 적은 JSON을 넘긴다.

```sh
python3 scripts/portable_pptm.py -o 워크숍.pptm \
  --static-slide 1 --static-slide 2 --links examples/mac/links.json \
  examples/mac/three-teams.html examples/mac/six-teams.html \
  examples/mac/calculator.html examples/mac/workshop-studio.html
```

### 옵션

| 옵션 | 하는 일 |
|---|---|
| `-o 발표.pptm` | 결과 파일(꼭 `.pptm`, 폴더는 이미 있어야 한다) |
| `--static-slide N` | N번째 장(1부터)을 HTML 장이 아닌 일반 슬라이드(그림)로 둔다. 여러 번 쓸 수 있다 |
| `--links 단추.json` | PowerPoint 기본 단추를 넣는다: `[{"slide": 1, "to": 2, "label": "6팀 기준안 보기"}]` |
| `--preview 그림.png` | 장마다의 정지 그림을 직접 준다(장 수만큼 순서대로) |
| `--fonts off` | 스킬 글꼴 묶음을 페이지에 넣지 않는다 |
| `--no-fit` | 1280×720으로 고정해 축소하지 않고 페이지를 그대로 넘긴다 |
| `--no-check` | 제작 전 브라우저 검사를 건너뛴다 |
| `--no-windows-host` | Windows 실행부(VBA)를 넣지 않는다: 매크로 질문이 없어지지만, 대화형 콘텐츠가 없는 Windows PowerPoint에서는 그림만 보인다 |

### 출력 줄과 종료 코드

| 종료 코드 | 뜻 | 나오는 것 |
|---|---|---|
| `0` | 만들었다 | 표준 출력 한 줄 = 결과 파일의 절대 경로 |
| `1` | 입력을 쓸 수 없다. 파일은 만들어지지 않는다 | `portable_pptm.py: 이유` 한 줄. 빠진 로컬 파일(`missing resource`), 인터넷 주소로 건 자원(`use a relative local file or a data URL`. `<base href="https://…">`가 있으면 상대 주소가 모두 여기에 든다), `--no-windows-host`로 만드는데 `<iframe>`이 든 페이지, UTF-8이 아닌데 인코딩을 밝히지 않은 HTML·CSS·스크립트 파일(`파일: the file is not UTF-8 text; save it as UTF-8`), 잘못된 `--links`, PNG가 아닌 `--preview`, 오래된 Windows 실행부(아래) |
| `2` | 페이지를 고쳐야 한다. 파일은 만들어지지 않는다 | `Slide N (파일): ERROR …` 줄들(브라우저 검사), 또는 옵션을 잘못 준 경우의 사용법 안내 |

표준 오류에 함께 나오는 알림 줄(실패가 아니다):

- `Slide N: font pack embedded: 글꼴 (x MB)` — 그 장에 글꼴 묶음의 글꼴을 넣었다.
- `Slide N: note: shown only where installed: 글꼴` — 묶음에 없는 글꼴이라, 그 글꼴이 있는 기기에서만 그 모양이다.
- 그 밖의 `Slide N: note: …` — 페이지와 그 파일들을 한 문서로 만들면서 한 일이다. Windows 제작기 보고의 `note:` 줄과 같은 문장이다(`inlined script app.js`, `3 file(s) that the page loads while it runs were put inside the page: …`, `N module file(s) that the page's scripts import were put inside the page (an import map leads to them)`, `N deferred script(s) …`). `not put inside the page (a file type the build does not embed): …`와 `… were NOT put inside the page`는 그 파일이 들어가지 않았다는 뜻이다. 사용자에게 알린다.
- `Slide N: the page has an iframe; on a Mac this slide shows its picture` — 그 장에는 대화형 블록을 넣지 않았다. Windows 실행부에서는 페이지가 돌고, Mac에서는 그 장의 그림이 보인다(아래 "iframe을 쓰지 않는다").
- `Note: no Chrome or Edge was found …` — 브라우저가 없어 **검사를 하지 못했다.** 파일은 만들어진다. 사용자에게 페이지를 검사하지 못했다고 알린다.
- `Slide N: note: the page could not be checked in …` — 그 장만 검사하지 못했다.
- `Slide N: using a static text preview …` — 정지 그림을 그리지 못해 글자만 있는 미리보기를 넣었다. `--preview`로 그림을 준다.

`assets/vbaProject.bin is older than scripts/vba` 로 멈추면 저장소의 Windows 실행부가 원본보다 오래된 것이다. Windows에서 `dev\make-vba-asset.ps1`을 돌려야 고쳐진다. Mac에서 당장 만들어야 하면 `--no-windows-host`로 Windows 실행부 없이 만든다(그 파일은 Windows에서 대화형 콘텐츠로만 돈다).

### 페이지를 쓸 때 알 것

- **버전을 모르는 여러 사람에게 공유할 때**는 선택 결과를 각각 한 장에 작성한다. 해당 장을 모두 `--static-slide N`으로 지정하고 `--links`로 연결하면 전체 덱을 PowerPoint 기본 기능만으로 발표할 수 있다. 각 단추는 `{"slide": 1, "to": 2, "label": "6팀 기준안 보기"}`처럼 쓰고, 이 항목들을 배열로 저장한다. 장 번호는 1부터 시작한다. [예제 단추 정의](../examples/mac/links.json)
- **계산기·입력 양식처럼 페이지 내부 값이 바뀌는 장**은 기본값인 HTML 장으로 만든다. 글꼴, 이미지, CSS, JavaScript와 페이지가 실행 중에 읽는 로컬 파일(JSON, 모듈, Worker의 스크립트)이 결과 파일 안에 들어간다(바로 아래). 서버 API와 외부 CDN은 쓸 수 없다. 자료는 파일로 받아 페이지 폴더에 두고, 라이브러리도 폴더에 받아 둔다. 슬라이드 이동에는 PowerPoint 기본 단추나 방향키를 사용한다.
- **페이지의 로컬 파일은 Windows 제작기와 같은 방식으로 들어간다.** Mac 제작기의 페이지 준비(`scripts/page_prep.py`)는 Windows 제작기의 최신 엔진용 준비(`scripts/cs/HtmlPrep.cs`)를 Python으로 옮긴 것이다. 같은 페이지 폴더를 주면 두 제작기가 같은 문서를 만든다(시험 페이지 28장에서 글자까지 같다). 그래서 `modern-web.md` 5장의 "실행 중에 부르는 파일"과 "그 밖에 빌드가 맞춰 주는 것"이 Mac 제작기에도 맞는다. `fetch`·`XMLHttpRequest`·`img.src`·`innerHTML`의 그림·`style`의 `url(…)`·`new Audio`·`new Worker`·`data-src`, 다른 파일을 `import` 하는 모듈(import map), `<script defer src>`의 순서, 늦게 붙이는 스타일시트와 `alternate stylesheet`, 사이트 뿌리에서 적은 주소(`/assets/app.js`), `<base href>`, `<use href="icons.svg#id">`, 로컬 `<iframe src>`, `srcset`만 있는 그림, `<object data>`, 그림·소리·동영상 종류, UTF-8이 아닌 페이지(EUC-KR 등)와 거기 걸린 `.js`·`.css`, `<script charset>`, `@charset`, 서버용 CSP `<meta>` 빼기가 모두 같다. 조건도 같다. 실행 중에 부르는 파일은 주소가 스크립트에 따옴표로 적혀 있어야 들어간다. Windows 제작기와 다른 점은 다음과 같다.
  - 인터넷 주소로 건 자원은 경고가 아니라 오류다(종료 코드 1). 블록에는 네트워크가 없다.
  - UTF-8이 아닌 파일은 인코딩을 알 수 있을 때만 읽는다(페이지의 `<meta charset>`, `<script charset>`, `@charset`, BOM). Windows 제작기는 밝히지 않은 파일을 그 PC의 코드 페이지로 읽는다. Mac에는 그런 것이 없으므로 파일 이름과 함께 멈춘다(종료 코드 1).
  - 그림 파일을 그대로 넣는다. Windows 제작기는 300 KB 이상인 PNG·JPEG·BMP를 손본다. 긴 변이 캔버스 긴 변의 3배와 1920px 가운데 큰 쪽을 넘으면 줄이고, 투명한 곳이 없는 사진 PNG·BMP는 JPEG로 바꾸고, 회전 표시가 있는 JPEG는 세운다. Python 표준 라이브러리에는 그림 코덱이 없어 Mac 제작기는 이 일을 하지 않는다. 그래서 큰 사진이 많은 덱은 Mac에서 만든 파일이 더 크다. 쇼에서 무거운 작성법 알림(`heavy in the slide show`)과 기존 엔진(IE11)용 검사·사본도 없다.
  - CSS의 주석과 문자열 안의 `url(…)`, 조건이 붙은 `@import "a.css" print`, `&amp;`가 든 주소, `data:` 주소의 스타일시트는 Mac 제작기 쪽이 브라우저와 같게 다룬다. Windows 제작기는 이 넷에서 빠진 파일이라고 알리거나 조건을 뗀다(`dev/test_html_prep.py`의 `test_known_differences`에 두 쪽의 결과가 적혀 있다).
  - 실제 PowerPoint for Mac 16.115.2 에서 돌려 봤다. Mac 에서 만든 덱과 Windows 에서 만든 덱이 같은 값을 낸다(아래 "지원 범위와 검증").
- **Windows용으로 쓴 페이지도 그대로 넣을 수 있다.** 제작기가 모든 HTML 장에 `pptHtml`을 넣어 준다(`host`는 `"native"`). `pptHtml.next()`·`prev()`·`gotoSlide(n)`은 장을 넘기지 않고 "Esc를 누른 뒤 →로 넘기세요" 안내를 띄운다. `pptshow`(와 `pptHtmlOnShow`)는 페이지가 실제로 보일 때 온다. PowerPoint는 문서의 `load`가 끝난 뒤에 페이지를 넣고, 다음 장의 블록은 숨긴 채(`visibilityState`가 `hidden`) 미리 불러 둔다(실측). 그래서 숨어 있는 동안에는 `pptshow`가 오지 않고, 늦게 붙은 처리기도 한 번 받는다. 문서의 `load`가 따로 오지 않으므로 페이지가 건 `DOMContentLoaded`·`load` 처리기와 `<body onload>`는 장이 보일 때 `pptHtml`이 한 번 불러 주고, `pptshow`는 그 뒤에 온다(브라우저와 Windows 실행부의 순서. 이 순서와 `<body onload>`는 같은 문서 조건을 Chromium으로 흉내 내어 확인했고, 실제 Mac에서는 아직 확인하지 못했다). `--no-fit`으로 만든 장은 html·body 속성을 되살리지 않으므로 `<body onload>`가 불리지 않을 수 있다. `saveState`로 남긴 값은 localStorage에 남지만 파일에는 저장되지 않는다. 키트의 도구 막대(오른쪽 아래 구석)는 연필·펜만 보인다. 장 고르기는 이 경로에 없고, 고친 내용은 슬라이드 그림이나 파일에 남지 않는다.
- **페이지는 1280×720 그대로 그려지고 슬라이드에 맞춰 축소된다.** Windows 호스트처럼 쓴 그대로의 1280×720 화면을 HTML 영역의 너비에 맞춘다. 이를 위해 제작기가 문서 루트를 1280×720으로 고정하고 `transform: scale()`을 걸며(인라인 `!important`), 스타일 시트와 `style` 속성의 `vw`·`vh`·`vmin`·`vmax`(`svh`·`dvh` 등 포함)를 1280×720 기준 px로 바꾸고, `innerWidth`·`innerHeight`는 1280·720을 돌려준다. PowerPoint의 문서는 호환(quirks) 모드라 표가 둘레의 글자 크기·줄 높이·굵기·색·정렬을 물려받지 않는데, 제작기가 이를 되돌려 준다(페이지가 표에 직접 준 값이 먼저다. Chromium의 호환 모드로 확인했고 실제 Mac에서는 아직 보지 못했다). **페이지는 Windows에서처럼 1280×720 창 안에 있다고 읽는다.** `@media`의 너비·높이·비율·방향 조건(`<style>`, `media` 속성, `matchMedia`)은 1280×720 기준으로 답한다. 그래서 큰 외부 화면에서도 `min-width: 1450px` 같은 넓은 화면용 배치로 바뀌지 않는다. 마우스 좌표(`clientX` 등), `getBoundingClientRect`, `elementFromPoint`, SVG의 `getScreenCTM`도 1280×720 기준 px다. 그래서 끌기·그리기·구석 감지 코드가 축소된 화면에서도 맞는다. 자바스크립트가 문자열로 넣는 `vw`와 실행 중에 만드는 스타일 시트의 `@media`는 실제 블록 크기를 본다. 끄려면 `--no-fit`.
- **iframe을 쓰지 않는다.** PowerPoint for Mac은 페이지가 iframe을 만들면 그 장 전체를 "Simulated crash due to iframe addition." 한 줄로 바꾼다(실측). 지도·동영상 퍼가기·다른 페이지 끼워 넣기는 이 경로에서 쓸 수 없다. 제작기는 `<iframe>` 태그가 든 페이지에 블록을 넣지 않고 알린다(`Slide N: the page has an iframe; on a Mac this slide shows its picture`). Windows 제작기와 같다. 그 장은 Windows 실행부에서 돌고, Mac에서는 그림으로 보인다. 로컬 페이지를 가리키는 `<iframe src="안쪽.html">`은 그 페이지를 iframe 안에 넣는데(`srcdoc`), 그 장도 이렇게 된다. `--no-windows-host`로 만들면 그 페이지를 돌릴 것이 없으므로 받지 않는다(종료 코드 1). `--static-slide`로 둔 장은 그림이라 상관없다. 태그는 없는데 스크립트가 실행 중에 iframe을 만드는 페이지는 제작 전 검사가 잡는다(종료 코드 2).
- **PowerPoint가 넣는 스타일은 끈다.** PowerPoint는 문서에 `.html-style`(html을 `width: min-content; height: fit-content; overflow: hidden`), `.no-body-styles`(body를 `display: block; width/height: fit-content`), `:root { color-scheme: light dark }`를 넣는다(실측). 그대로 두면 body 그리드·플렉스 배치가 무너지고 Mac이 다크 모드일 때 기본 색이 바뀐다. 제작기의 축소 코드가 이 스타일 시트를 꺼서 페이지가 쓴 그대로 그려진다. 예전에 쓰던 `html.html-style { width: 100% !important }` 같은 보정은 필요 없다.
- **html·body의 속성을 되살린다.** PowerPoint는 페이지를 자기 문서에 써 넣는다. 그 문서의 html·body에는 이미 `class`가 있어서 페이지의 `class`·`lang`·`style`이 들어가지 않는다(HTML 파서 규칙). 그래서 `<html class="ph-free">` 자유 페이지에 키트의 틀 규칙과 테마의 흰 배경이 돌아왔다(18회차: HYBE 첫 장이 흰 화면, `lang="ko"`도 빠짐). 축소 코드가 페이지에 적힌 html·body 속성을 다시 넣는다. 클래스와 style은 더하고, 나머지는 페이지의 값으로 둔다.
- **문서를 스크롤하는 장도 된다.** 루트에 걸린 `transform` 때문에 `position: fixed`가 루트에 묶인다. 그래서 `window.scrollTo`로 문서를 내리면 고정된 무대가 함께 밀려 올라가 클릭이 엉뚱한 곳에 맞았다(예시 덱 8개의 스크롤 장). 이제 문서 대신 body가 캔버스 안에서 스크롤하고, `scrollTo`·`scrollBy`·`scrollY`·루트의 `scrollTop`·`scrollHeight`·`scroll` 이벤트를 이어 준다. 루트에 `overflow: auto`나 `scroll`을 준 페이지는 휠로도 스크롤된다(Windows와 같다).
- **모달 `<dialog>`도 캔버스 안에 뜬다.** `showModal()`의 최상위 층(top layer)은 루트의 `transform` 밖에 그려져서 1.3배 크게, 다른 자리에 떴다. 축소 코드가 dialog를 캔버스 안에서 열고(`data-pphtml-modal`), 페이지의 `::backdrop`·`:modal` 규칙을 dialog 바로 뒤에 넣는 요소로 옮긴다. backdrop을 누르면 dialog가 받고, Esc를 누르면 `cancel`을 보낸 뒤 닫는다. `popover`는 아직 블록 크기로 뜬다. 겹쳐 띄울 창은 `popover` 대신 `<dialog>`로 쓴다.
- **문서는 호환(quirks) 모드로 돈다.** 페이지에 `<!doctype html>`이 있어도 PowerPoint가 넣는 문서는 `BackCompat`이었다(실측). 표의 글꼴 상속, 인라인 그림의 줄 높이처럼 호환 모드에서 달라지는 세부가 있으니, 표가 많은 장은 미리보기와 비교한다.
- **제작 전에 페이지를 검사한다.** Chrome이나 Edge가 있으면 각 장을 콘텐츠 블록과 같은 조건(옆에 파일이 없음)으로 불러 본다. 스크립트 오류, 불러오지 못한 요소, 페이지 안에 들어 있지 않은 파일이나 인터넷 주소를 부르는 실행 중의 `fetch`·`XMLHttpRequest`, 스크립트가 만든 iframe, 1.8초 안에 끝나지 않는 로딩이 있으면 `ERROR` 줄을 쓰고 아무 파일도 만들지 않는다(종료 코드 2). 검사는 할 수 있는 만큼만 본다. 브라우저가 없으면 건너뛰고(위의 `Note:` 줄), 불러온 뒤 1.8초 동안만 지켜보며, 스크립트가 `fetch`·`XMLHttpRequest` 말고 다른 길로 부르는 인터넷 주소는 잡지 못할 수 있다. 그러니 통과했다고 "오프라인에서도 된다"고 단정하지 않는다. 건너뛰려면 `--no-check`.
- **글꼴.** 페이지의 글꼴 목록에 스킬의 글꼴 묶음(`assets/fonts`: Pretendard, Noto Sans KR, Noto Serif KR, IBM Plex Sans KR, Inter, Geist, Roboto, Open Sans)이 있으면 그 파일을 페이지 안에 넣는다. 목록을 앞에서부터 읽어 한글이 있는 글꼴에서 멈춘다(Windows 제작기와 같은 규칙). Windows 제작기처럼 페이지에 쓰인 글자만 남기지는 못하므로 한글 글꼴 하나에 0.5~2.7 MB짜리 파일이 장마다 따로 들어간다(`Slide N: font pack embedded` 줄의 크기는 글꼴 파일 크기다. 파일 안에서는 글자로 바꿔 담고 Windows 실행부용으로 한 번 더 담으므로 실제로 늘어나는 양은 그 두세 배다). 묶음에 없고 Mac에 기본으로 없는 글꼴은 `note: shown only where installed` 로 알린다. 넣지 않으려면 `--fonts off`. 큰 장이 대화형 콘텐츠에서 열리지 않으면 먼저 이것으로 확인한다.
- **미리보기**는 로컬 Chrome 또는 Edge가 1280×720 레이아웃을 3배 픽셀 밀도로 그린 3840×2160 PNG다. 별도 그림을 쓰려면 장마다 `--preview 표지.png --preview 계산기.png`처럼 순서대로 PNG를 준다(16:9로 준비한다. 제작기는 PNG인지만 확인한다). 브라우저 렌더링을 사용할 수 없으면 제작기가 본문을 바탕으로 간략한 텍스트 미리보기를 만들고 알린다.

## 받는 사람에게 알릴 것

- **여는 법.** PowerPoint 데스크톱 앱에서 열고 **슬라이드 쇼 → 처음부터**. Mac에서는 청중용 슬라이드 쇼 창에서 조작한다. PowerPoint 기본 단추(`--links`)를 넣었으면 단추의 이름을, Microsoft 365 대화형 콘텐츠가 있어야 움직이는 장이 있으면 그 장을 알려 준다.
- **Mac에서 `.pptm`을 열면 매크로 질문이 한 번 나온다.** 질문은 "This presentation contains macros. Do you want to disable macros before opening the file?"이고, Windows 실행부가 들어 있어서 나온다(실측). **어느 쪽을 눌러도 된다.** HTML 장은 매크로와 상관없이 대화형 블록으로 돈다. 모르면 기본 단추인 **Disable Macros**를 누른다. 받는 사람에게 이것을 미리 알려 준다. 질문 없이 열리게 하려면 두 가지 방법이 있다.
  - 슬라이드 쇼 파일(`.ppsm`, PowerPoint의 "PowerPoint 쇼" 형식)로 저장해 보낸다. Mac PowerPoint는 이 파일을 질문 없이 바로 쇼로 열었다(실측).
  - Windows가 필요 없으면 VBA 없는 파일로 만든다. Mac에서는 `--no-windows-host`, Windows에서는 `-Portable`이다.
- **Mac에서 HTML 장을 누른 뒤에는 키보드가 그 페이지로 간다.** 단추나 슬라이더를 누른 뒤의 방향키는 슬라이드를 넘기지 않았다(실측). **Esc를 한 번 눌러 PowerPoint로 돌아간 뒤** 방향키나 리모컨으로 넘긴다. 슬라이더 뒤에도 그렇게 하면 된다. 제작기가 넣는 `pptHtml`이 슬라이더와 Esc 때 포커스를 놓기 때문이다(17회차). 아래 단추 줄(PowerPoint 기본 단추), 쇼 도구 막대의 →, 블록 바깥 클릭은 언제나 동작한다. 발표자에게 이것을 알려 준다.
- **Windows에서 HTML 자리에 추가 기능을 설치할 수 없다는 메시지가 나올 수 있다.** 받는 사람의 PowerPoint에 Microsoft 365 대화형 콘텐츠가 없을 때다. 파일은 멀쩡하다. 메시지를 닫고 **[콘텐츠 사용]** 을 누른 뒤 쇼를 시작하라고 알려 준다. 그런 사람이 많으면 블록을 뺀 Windows 전용 사본을 함께 준다(아래 "Windows와 Mac의 차이").
- 받는 사람에게는 **[Workshop-Mac.pptm](../examples/mac/Workshop-Mac.pptm)**처럼 PPTM 하나만 보낸다. 프로젝트 폴더와 HTML 원본은 제작자에게만 필요하다.
- **확인한 범위.** 제작기의 검사와 브라우저에서 본 것, 실제 PowerPoint for Mac에서 돌려 본 것을 구분해서 전한다. 이 Mac에 PowerPoint가 없으면 "파일과 브라우저 검사까지만 했다"고 말한다.

## Windows와 Mac의 차이

| | Windows, 매크로 허용 | Windows, 매크로 막힘 | Mac |
|---|---|---|---|
| HTML 장 | Windows 실행부 | 대화형 블록(지원하는 빌드). 지원하지 않는 빌드에서는 추가 기능 메시지(아래) | 대화형 블록 |
| 페이지 안의 넘기기 `pptHtml.next()`·`gotoSlide()` | 됨 | 안내만 뜸 | 안내만 뜸("Esc를 누른 뒤 →로 넘기세요") |
| `saveState` | 파일(슬라이드 태그)에 남음 | 페이지가 열려 있는 동안 | 페이지가 열려 있는 동안 |
| 키트 도구 막대 | 장 고르기·연필·펜 | 연필·펜 | 연필·펜 |
| 열 때 | 매크로 허용(노란 줄) | 그대로 | 매크로 질문 한 번(어느 쪽이든) |

Mac의 블록 안에서는 페이지가 PowerPoint의 장을 넘길 방법이 없다. Office.js가 없고, 블록을 담은 상위 프레임은 다른 출처라 접근이 막힌다. Office 추가 기능의 Mac 통로(`window.webkit.messageHandlers.Agave`)로 Office.js와 같은 `goToByIdAsync` 메시지를 보내 보았지만, PowerPoint는 응답하지 않았고 장도 넘어가지 않았다(시간이 지나 저절로 보낸 경우와 단추를 누른 경우 모두, `dev/mac-lab/agave`). 그래서 Mac 블록에서 페이지의 "다음"·"이전" 단추를 누르거나, 페이지가 쓰지 않는 →·←·PageDown을 누르면 화면 아래에 "Esc를 누른 뒤 →로 넘기세요" 안내가 2.6초 뜬다. 눌렀는데 아무 반응이 없는 일은 없다. Mac에서 장을 넘길 때는 PowerPoint 단추(`--links`), 쇼 도구 막대의 →, 블록 바깥 클릭, 또는 Esc 뒤 방향키를 쓴다.

- Windows 제작기(`html2ppt.ps1`)는 제작 PC에 Python 3.9 이상이 있으면 블록을 기본으로 넣는다. 없으면 경고하고 Windows용으로만 만든다. 끄려면 `-NoMac`(job `"mac": false`). `-Engine classic`으로 만들 때는 블록을 넣지 않고 알림도 없다. 그 덱을 Mac에서도 돌게 하려면 만든 뒤 `upgrade_pptm.py`를 돌린다(아래).
- Mac 제작기(`portable_pptm.py`)는 Windows 실행부를 기본으로 넣는다(`assets/vbaProject.bin`). 끄려면 `--no-windows-host`. 그러면 매크로 경고는 없지만, 대화형 콘텐츠가 없는 Windows PowerPoint에서는 그림만 보인다.
- Windows에서 고쳐 저장해도 블록·실행부·페이지 데이터가 그대로 남는다(PowerPoint 16.0.20625에서 글상자를 더해 저장한 뒤 확인).
- Windows에서 쇼 중에 고친 내용(키트의 연필)은 Windows에서는 다시 열어도 남는다. 다만 이런 파일에서는 슬라이드 그림이 바뀌지 않고, Mac의 블록에는 옮겨 가지 않는다.
- iframe이 든 장은 Mac에서 깨지므로 두 제작기 모두 그 장에 블록을 넣지 않고 알린다. Mac에서는 그 장의 그림이 보인다.

**대화형 콘텐츠가 없는 Windows PowerPoint는 블록 자리에 추가 기능 메시지를 보인다.** 블록은 PowerPoint 2013부터 있는 콘텐츠 추가 기능의 틀(`mc:Choice Requires="we pca"`)에 들어가고, 그 틀은 Microsoft 카탈로그의 `fa000000210`(`storeType="sdxcatalog"`)을 가리킨다. 그림은 그 틀의 `mc:Fallback`에 있다. 2013 이후의 PowerPoint는 모두 이 틀을 알기 때문에 그림이 아니라 틀을 고른다. 그런데 Microsoft 365 대화형 콘텐츠가 없는 PowerPoint(영구 라이선스 판, 오래된 Microsoft 365 빌드, 추가 기능이나 스토어를 막은 조직)는 그 추가 기능을 받지 못한다. 그래서 그림 대신 추가 기능을 설치할 수 없다는 메시지가 나온다(공개 예시 덱을 받은 사용자의 제보, 2026-12. 우리가 가진 PowerPoint는 이 기능이 있어서 재현하지 못했고, 메시지의 정확한 문구도 보지 못했다). 파일이 깨진 것은 아니다.

- 매크로를 허용하고 쇼를 시작하면 실행부가 블록을 숨기고(`blocks hidden N`) 그 자리에 페이지를 띄운다. 메시지는 편집 화면에 남는다. 이 순서는 대화형 콘텐츠가 있는 PowerPoint(16.0.20625)에서 확인한 것이고, 메시지가 나오는 PowerPoint의 쇼에서는 확인하지 못했다.
- 매크로가 막혀 있으면(받은 파일의 차단 표식, 조직 정책) 쇼에서도 그 자리에 메시지가 보인다. 블록이 없던 3.2 전의 파일은 이때 그림이 보였다.
- 그런 PowerPoint를 쓰는 사람에게는 블록을 뺀 Windows 전용 파일을 준다. 만들 때는 `html2ppt.ps1 -NoMac`, 이미 만든 파일은 `upgrade_pptm.py --no-mac`이다([아래](#블록을-빼서-windows-전용으로-만들기)). 받는 사람의 PowerPoint를 모르면 두 파일을 함께 주고 어느 쪽이 Mac·Microsoft 365용인지 적는다.

**Windows PowerPoint의 편집 화면에서는 블록이 3초 뒤 쉰다.** 대화형 콘텐츠가 있는 Windows PowerPoint(16.0.20625에서 실측)는 편집 화면에서도 블록 페이지를 실제로 돌린다. 한 번 그린 블록은 다른 장으로 가도, 실행부가 쇼 동안 숨겨도, 쇼가 끝나도 파일을 닫을 때까지 초당 60번 그린다. 그 부하 때문에 실행부의 페이지가 쇼에서 20~100초 늦게 떴다(숨은 쇼 시험에서 8장 중 3~4장만 LIVE). 그래서 블록은 Windows PowerPoint 안에서 화면보다 작게(편집 화면에) 그려져 있으면 나타난 지 3초 뒤 쉰다. 페이지에는 장이 빠질 때처럼 `ppthide`가 가고, CSS 애니메이션과 영상·소리가 멈춘다. 마우스나 키가 닿으면 `pptshow`와 함께 다시 돈다. 쉬는 동안에는 PowerPoint 창이 가려졌다가 다시 보이거나 페이지의 `load`가 늦게 끝나도 `pptshow`가 가지 않는다. 화면을 채운 블록(매크로를 막은 쇼)은 그대로 돈다. Office가 편집 화면인지 쇼인지 알려 주지 않아서 기준은 블록이 그려진 크기 하나다. 너비나 높이가 화면의 80% 이상이면 쇼로 본다. 그래서 매크로를 막은 쇼를 작은 창으로 띄우면 그 블록도 3초 동안 입력이 없을 때 쉰다(코드의 규칙이며, 창으로 띄운 쇼는 실측하지 않았다). 페이지가 직접 돌리는 `requestAnimationFrame`·타이머 루프는 PowerPoint의 로더가 고정해 두어 바깥에서 멈출 수 없다. 그러니 이런 루프는 `ppthide`에서 멈추고 `pptshow`에서 다시 시작하게 쓴다(키트와 Windows 실행부의 약속과 같다). Mac과 웹 브라우저의 블록은 바뀌지 않는다.

## 예전에 만든 pptm을 양쪽용으로 바꾸기

Mac용 블록이 없는 덱(3.2 이전에 Windows에서 만든 덱, 또는 Python이 없는 PC에서 만들어 Mac에서는 그림으로 보이는 덱)은 변환기로 바꾼다. 3.2.0~3.3.0으로 만든 덱도 같은 명령으로 지금 판의 블록(Windows 편집 화면에서 3초 뒤 쉬는 것)으로 바뀐다. 슬라이드, 페이지, 저장된 값은 그대로 두고 두 가지를 한다.
- 각 장을 Mac용 대화형 블록으로 더한다.
- Windows 실행부(VBA)와 페이지 안의 엔진 하네스를 지금 판으로 바꾼다.

Python 3.9 이상이면 Windows·Mac 어디서나 된다. 다시 돌려도 블록이 겹치지 않는다.

```sh
python3 scripts/upgrade_pptm.py --in-place 발표.pptm 다른발표.pptm
python3 scripts/upgrade_pptm.py 발표.pptm -o 발표_양쪽.pptm
```

Windows에서는 `py -3 scripts\upgrade_pptm.py --in-place 발표.pptm`처럼 쓴다.

- 결과 줄(표준 출력): `경로: N page(s) also for PowerPoint for Mac`. 종료 코드는 `0` 모두 됨 · `1` 실패한 덱이 있음(나머지 덱은 계속 바꾼다, 이유는 `덱: 이유` 줄) · `2` 옵션을 잘못 줌.
- 알림 줄(표준 오류): `덱: Slide N: the page has an iframe; on a Mac this slide shows its picture` 처럼 Mac용을 넣지 못한 장과 이유.
- `--in-place`: 새 파일을 덱 옆에 다 쓴 뒤 한 번에 바꿔 넣는다. 도중에 끊기면 원래 덱이 그대로 남는다. Windows에서 그 덱이 PowerPoint에 열려 있으면 바꿔 넣지 못하고, 이유 줄 끝에 `(is the presentation open in PowerPoint? Close it there and run again)`이 붙는다. PowerPoint에서 닫고 다시 돌린다.
- `--keep-host`: Windows 실행부와 페이지 안의 하네스는 그대로 두고 Mac용 블록만 더한다. `assets/vbaProject.bin is older than scripts/vba` 로 멈췄을 때 Mac에서 쓸 수 있는 길이기도 하다.
- `--no-windows-host`로 만든 파일(Windows 페이지 데이터가 없다)과 이 스킬로 만들지 않은 파일은 바꿀 수 없다(`this is not a deck made by ppt-html`).

### 블록을 빼서 Windows 전용으로 만들기

반대로 가는 길이다. 대화형 콘텐츠가 없는 Windows PowerPoint가 블록 자리에 추가 기능 메시지를 보일 때(위 "Windows와 Mac의 차이"), 블록을 뺀 사본을 만들어 준다.

```sh
python3 scripts/upgrade_pptm.py --no-mac 발표.pptm -o 발표_Windows.pptm
python3 scripts/upgrade_pptm.py --no-mac --in-place 발표.pptm 다른발표.pptm
```

- 모든 `htmlArea`가 블록 안에 보관돼 있던 그림(`mc:Fallback`)으로 돌아가고, 블록의 부분(`ppt/webextensions/…`)과 그 관계, 콘텐츠 형식 항목이 파일에서 빠진다. 슬라이드, 페이지 데이터, 저장된 값은 그대로다. 이 스킬의 블록이 아닌 다른 Office 추가 기능은 건드리지 않는다.
- 결과 줄(표준 출력): `경로: N page(s) for Windows only (the copy for PowerPoint for Mac was taken out)`. 블록이 없는 덱이면 `경로: nothing to take out (the deck has no copy for PowerPoint for Mac)`이고 파일은 그대로 나온다. 종료 코드는 위와 같다.
- Windows 실행부와 하네스는 기본으로 지금 판으로 바뀐다. 블록만 빼고 나머지는 한 글자도 바꾸지 않으려면 `--keep-host`를 함께 준다.
- 이 사본은 Mac과 매크로가 막힌 Windows에서 그림으로 보인다. 블록을 다시 넣으려면 `--no-mac` 없이 같은 명령을 돌린다.
- 확인한 것(2026-12-17, Linux의 Python 3.13): 공개 예시 덱 18개(133장)에 `--keep-host`와 함께 돌려, 133장 모두 슬라이드가 보관돼 있던 그림 그대로이고 원래 파일과 다른 부분이 슬라이드·슬라이드 관계·콘텐츠 형식 목록뿐인 것, 3.5~3.6으로 만든 덱 3개와 Mac 제작 예제에서도 블록이 남지 않는 것, 뺀 파일에 블록을 다시 넣을 수 있는 것. 확인하지 못한 것: 이 사본을 실제 PowerPoint에서 여는 것(슬라이드의 모양은 블록을 넣기 전인 3.2 전의 파일과 같다).

iframe이 든 장은 Windows용만 남는다. IE11용 페이지만 든 덱(오래된 classic 제작)은 그 페이지로 Mac용을 만든다. 공개 예시 덱 18개(133장)를 이렇게 바꿨다. Windows 숨은 쇼 시험에서는 133장 모두 LIVE였고 최저 59fps였다.

## Windows에서 만들기

평소처럼 `html2ppt.ps1`로 만들면 Mac용 블록도 들어간다(Python 3.9 이상이 있을 때, 결과 줄 `PowerPoint for Mac: N page(s) ...`). 기존 발표에 넣는 경우도 같다.

VBA가 전혀 없는 파일이 필요하면 `-Portable`(job `"portable": true`)을 쓴다. 기존 슬라이드와 HTML 영역의 위치는 유지하고 Windows 실행부는 넣지 않는다. `-Web`과 `-Share`는 별도 웹 버전 또는 공유 묶음이 필요할 때 선택한다. [job 파일 옵션](job-file.md)

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\html2ppt.ps1 -Job C:\work\job.json -Portable
```

## 예제 열기

1. 파일을 Mac용 Microsoft PowerPoint 데스크톱 앱에서 열고 **슬라이드 쇼 → 처음부터**를 선택한다.
2. 첫 장에서 **6팀 기준안 보기**를 누른다. 3팀, 28분이던 일정이 6팀, 46분으로 바뀐다. **3팀 기준안 보기**를 누르면 돌아온다. 두 장 모두 일반 PowerPoint 슬라이드와 내부 링크만 사용한다. 이 경로는 오프라인으로 발표할 때도 쓸 수 있다. [Microsoft의 Mac용 동작 단추 안내](https://support.microsoft.com/en-us/powerpoint/add-commands-to-your-presentation-with-action-buttons)
3. **팀 수 직접 조절**을 누르고 세 번째 장의 슬라이더를 움직인다. 1팀은 16분, 8팀은 58분이다. PowerPoint for Mac 16.115에서는 Microsoft 365에 로그인하지 않은 읽기 전용 모드에서도 동작했다(아래 "실제 Mac에서 확인한 것"). Mac에서는 청중용 슬라이드 쇼 창에서 조작한다. Microsoft는 대화형 슬라이드 열람에 수신자의 Copilot 라이선스가 필요하지 않다고 안내한다. [Microsoft의 대화형 슬라이드 지원 범위](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint)
4. 첫 장에서 **워크숍 시뮬레이터 열기**를 누르면 네 번째 장으로 바로 간다. **발표 시간 맞추기**는 배정 시간 안에서 가능한 가장 긴 팀당 발표 시간을 계산한다. 기본 6팀 일정에서는 팀당 5분이 6분으로 늘고 총시간은 66분이 된다. 시간표에서 발표나 휴식 구간을 누르면 시작·종료 시각을 볼 수 있다. **A·B안 비교**에서 현재 설정을 저장하고 두 안을 다시 적용할 수 있다. 저장한 안은 그 페이지가 열려 있는 동안 유지된다. [시뮬레이터 HTML 원본](../examples/mac/workshop-studio.html)

HTML 장이 정지 그림이거나 추가 기능을 불러올 수 없다는 메시지가 나오면 **3팀 기준안으로 돌아가기**를 누르거나 방향키로 앞 장에 돌아간다. 앞의 두 기준안은 Microsoft 365 콘텐츠 로더와 독립적으로 쓸 수 있다. Mac에서 발표자 보기로 조작 중이라면 먼저 청중용 창을 확인한다. [Microsoft의 발표 모드 설명](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint)

## 지원 범위와 검증

PowerPoint 기본 단추와 결과 슬라이드는 공개 문서에 나온 표준 기능이다. HTML 장은 Microsoft 365의 내장 대화형 콘텐츠를 이용한다. Microsoft가 안내하는 작성 도구는 Copilot이며, 이 스킬의 자동 작성기는 공개된 실제 PowerPoint 예제에서 확인한 패키지 형식을 쓴다. 이 경로는 실험적이다. HTML과 미리보기는 파일 안에 있지만 특정 Office 빌드, 조직 설정, 최초 오프라인 실행에서 Microsoft 콘텐츠 로더의 사용 가능 여부는 별개다. [Microsoft 지원 문서](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint) · [원본 발표의 작성자와 예제](https://flowaltdelete.ca/2026/09/09/powerpoint-interactive-slides-skill-first-look/)

### 실제 Mac에서 확인한 것 (2026-11-30)

GitHub의 macOS 러너(macOS 26.7, Apple Silicon, 1024×768 화면)에 PowerPoint for Mac 16.115.1을 설치하고 **Microsoft 365에 로그인하지 않은 채** 확인했다. 첫 실행의 구매 안내에서 **Skip to read-only mode → Continue to read-only mode**, 개인정보 안내에서 **No, don't send optional data**를 고르면 읽기 전용 모드로 열린다. 같은 실험은 `dev/mac-lab`(브랜치 `mac-lab`에 push하면 돈다)에 있다.

- 덱이 복구 메시지 없이 열리고, `.ppsm`으로 바꾼 사본은 바로 슬라이드 쇼로 열린다.
- 기본 단추: 첫 장의 **6팀 기준안 보기**가 둘째 장(46분)으로, 셋째 장의 **워크숍 시뮬레이터 열기**가 넷째 장으로 넘어갔다.
- HTML 장은 로그인 없이도 살아서 돌았다. 엔진은 WebKit 605.1.15, 주소는 `osf://fa000000210.resources.office.net`, localStorage는 쓸 수 있고 쿠키는 쓸 수 없다.
- 실제 마우스 입력으로: 계산기 슬라이더를 끝으로 → **8팀 · 58분**, 시뮬레이터의 **발표 시간 맞추기** → **66분 · 10:36 종료 · 4분 여유**, **A·B안 비교** 탭 전환, 단추 누르기와 글자 입력.
- 1280×720으로 쓴 장이 956×538로 보이는 HTML 영역에 잘림 없이 들어갔다(축소 0.7555). 스킬의 빈 페이지 템플릿(키트, body 그리드)도 쓴 대로 가운데에 그려졌다.
- **Windows 제작기로 만든 파일**(VBA 실행부 + 대화형 블록, `html2ppt.ps1`)도 매크로 경고나 VBA 오류 없이 슬라이드 쇼로 열렸고, 계산기 블록이 마우스 입력으로 **8팀 · 58분**이 됐다(14회차).
- 키트의 도구 막대가 오른쪽 아래 구석에서 나타났고, 펜으로 캔버스 (300,200)→(600,400)을 그으면 선이 마우스가 지나간 화면 자리에 그대로 그려졌다. 캔버스 (1159,47)을 누르면 페이지는 `clientX/Y` 1158,46을 읽었고, `matchMedia('(min-width: 1000px)')`는 1280 기준으로 참이었다(14회차).
- 블록은 PowerPoint 페이지 안의 프레임에서 돈다(`window.parent !== window`). 상위 프레임은 다른 출처라 접근이 막혔고(`SecurityError`), `Office`·`OSF`는 없다. `window.webkit.messageHandlers.Agave`(Office 추가 기능의 Mac 통로, `postMessage`)는 있다(14·16회차).
- **매크로 상태와 상관없이 동작한다.** Windows 제작 파일이 매크로를 경고 없이 모두 끈 설정(`DisabledWithoutWarnings`)에서도, 모두 허용한 설정(`EnabledAll`)에서도 VBA 오류 없이 계산기와 시뮬레이터(**66분 · 10:36 · 4분 여유**)가 돌았다. Mac 제작 예제(VBA 포함)도 열 때 매크로 질문에 **Disable Macros**를 고른 뒤 같은 결과였다(15·17회차).
- `.pptm`을 그냥 열면 매크로 질문이 나오고, `.ppsm`은 질문 없이 쇼로 열렸다(15·16회차).
- 슬라이더를 누른 뒤에는 처음에 Esc → 오른쪽 화살표로 다음 장에 가지 않았다. 슬라이더가 키보드 포커스를 쥐고 있었기 때문이다(14·15회차). 지금은 Mac 블록의 `pptHtml`이 마우스로 다룬 슬라이더와 Esc 때 포커스를 놓는다. 그래서 세 경우 모두 Esc + 오른쪽 화살표로 넘어갔다(17회차). 쇼 도구 막대(왼쪽 아래 →)와 블록 바깥 클릭으로도 넘어간다(15회차).
- 공개 예시 덱 18개(133장)를 변환기로 바꿔 장마다 찍었다(18~20회차). PowerPoint는 다음 장의 블록을 숨긴 채(`visibilityState` hidden) 미리 불러 두고, 문서가 이미 `complete`인 채 페이지를 넣어 `load`를 보내지 않으며, 페이지의 `<html>`·`<body>` 속성을 버렸다. 이 셋을 맞춘 뒤 Windows 쇼 화면과의 평균 차이가 44.3에서 20.3으로 줄었다. 실제 클릭으로 스크롤 장의 연도 단추(고정 무대는 제자리), 모달 검색 창(캔버스 크기로 가운데에, 바깥을 누르면 닫힘), 자유 페이지의 검은 배경을 확인했다.
- 확인하지 못한 것: Microsoft 365에 로그인한 Mac, Retina 화면, 발표자 보기, 실제 사람의 트랙패드·리모컨, 오프라인 첫 실행, 가상 Mac 화면 캡처에 검게 찍히는 WebGL(SpaceX 첫 장).

Windows: 이 PC(PowerPoint 16.0.20625)의 숨긴 슬라이드 쇼 시험에서, Windows 제작본과 **Mac 제작기로 만든 예제 덱** 모두 HTML 장이 Windows 실행부(Edge 158)로 살아 돌았다. 그동안 대화형 블록은 숨겨졌다가 쇼가 끝나자 되돌아왔다(실행부 기록 `blocks hidden 2` / `blocks shown 2`). 이전 기록: 무대 축소 이전 빌드를 같은 PowerPoint에서 매크로를 차단한 채 열어 **발표 시간 맞추기**로 60분 → 66분을 확인했다. PPTM에서 꺼낸 HTML은 네트워크를 막은 Chromium과 WebKit에서 1280×720과 실측 창 크기(967×742)로 자동 검사한다(`dev/mac-lab/engine-check.mjs`).

**실행 중에 파일을 부르는 페이지(2026-12-08, PowerPoint for Mac 16.115.2, GitHub 의 arm64 macOS 러너).** 블록은 페이지의 스크립트를 모두 `text/javascript` 스크립트로 다시 만들어 넣는다. 모듈 스크립트(`<script type="module">`)와 import map 도 그렇게 되어, 모듈 스크립트는 모듈이 아니고 import map 은 쓰이지 않는다(스크립트로 직접 만든 `type="module"` 요소는 모듈로 돈다). 문서에서 읽을 수 있는 정책(`<meta http-equiv="Content-Security-Policy">`, 2,676자)은 `script-src` 에 `'unsafe-inline' 'unsafe-eval' blob: data:` 를, `worker-src` 에 `blob:` 를 적고 있다. 그런데도 `data:`·`blob:` 주소의 스크립트와 `import()` 는 거절되고(`script-src-elem` 위반), `new Worker(blob:)` 는 `SecurityError: The operation is insecure`, `data:` 로 가는 `fetch`·`XMLHttpRequest` 는 `connect-src` 위반으로 실패한다. `new Function`, 글로 채운 `<script>`, `data:` 그림과 스타일은 된다(여기까지는 macOS 26.7.2 와 15.8.2 러너에서 같았다). 이 조건에 맞춘 연결 코드(`assets/harness-files.txt`, `assets/harness-modules.txt`: `how-it-works.md`)로, 파일 페이지(모듈·`fetch`·`XMLHttpRequest`·그림·Worker·`import()` 6가지)와 `dev/policy-page`(11가지)를 Mac 제작기로 만든 덱과 Windows 제작기로 만든 덱으로 열었다. 네 덱 모두 Windows 쇼와 같은 값을 냈다(`ALL 6 OK`, `11 of 11`. macOS 15.8.2 러너와 macOS 26.7.2 러너에서 같았다). 확인하지 못한 것: 로그인한 Mac, 16.115.2 가 아닌 판.

Mac 제작기의 페이지 준비(`scripts/page_prep.py`, 2026-12-08)를 PC에서 확인한 것은 다음과 같다(Windows의 Python 3.13과 3.11, 같은 PC의 WSL Ubuntu 22.04의 Python 3.10, 브라우저 시험은 Windows의 헤드리스 Edge). 시험 페이지 28장을 두 제작기로 준비해 견주었고(`dev/test_html_prep.py`의 `Parity`: 안에 든 파일과 그 바이트, 스크립트 순서, note·missing·external이 같고 문서의 글자도 같다), 같은 28장에 대한 확인 29개를 두 제작기에 각각 돌렸다(기존 엔진에 관한 1개는 Mac 제작기에 해당하지 않아 건너뛴다). JSON을 `fetch`하고 다른 파일의 모듈을 `import`하고 Worker를 띄우는 페이지로 덱을 만든 뒤, 덱에서 꺼낸 Windows용 사본과 Mac용 블록 사본을 다른 파일이 없는 폴더에서 헤드리스 Edge로 불러 값이 모두 나오는 것도 보았다(`PPHTML_TEST_BROWSER=1`, `dev/test_portable_pptm.py`). 확인하지 못한 것: 소리·동영상의 재생.

Mac에서 직접 확인할 때는 넷째 장의 **발표 시간 맞추기**를 눌러 **66분 · 10:36 종료 · 4분 여유**가 되는지 보고, 결과를 저장소의 "Mac 실행 결과" 이슈로 알려 주면 좋다.
