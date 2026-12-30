# 동작 원리와 유지보수

스킬을 고치거나 이상한 일을 쫓을 때 읽는다. 덱을 만드는 데에는 필요 없다.

## 목차

1. [파일 안에 든 것](#1-파일-안에-든-것)
2. [만드는 순서](#2-만드는-순서)
3. [Windows 의 쇼](#3-windows-의-쇼)
4. [Mac 의 쇼](#4-mac-의-쇼)
5. [페이지와 쇼 사이의 약속](#5-페이지와-쇼-사이의-약속)
6. [폴더](#6-폴더)
7. [고칠 때](#7-고칠-때)
8. [이 스킬이 하지 않는 것](#8-이-스킬이-하지-않는-것)

## 1. 파일 안에 든 것

`.pptm` 은 zip 이고, `scripts/deck.py` 가 PowerPoint 없이 직접 쓴다. HTML 자리 하나에 들어가는 것:

| 이름 | 무엇 | 누가 쓰나 |
|---|---|---|
| `htmlArea` (`mc:Fallback`) | 페이지의 그림. 누르면 매크로를 깨운다 | 새 이름공간을 모르는 PowerPoint. Windows 의 매크로는 이 자리에 페이지를 띄운다 |
| `htmlArea` (`mc:Choice`) | 대화형 콘텐츠 블록. 페이지 전체가 `ppt/webextensions/` 에 들어 있다 | 새 이름공간을 아는 PowerPoint(Mac, 새 Microsoft 365) |
| `htmlStill` | 블록 뒤의 첫 모습(그림). 페이지가 뜨기 전에 보여서 넘길 때 깜빡이지 않는다 | 〃 |
| 블록 위의 `htmlArea` | 다 나타난 모습(그림). 편집 화면과 인쇄에 보이고, 쇼에서는 등장 효과가 걸려 있어 나오지 않는다. 그 효과의 방아쇠가 슬라이드 밖의 `htmlCue` 다 | 〃 |
| `customXml` (`urn:ppt-html:inline:v1`) | Windows 가 돌릴 페이지: `<page><bg><w><h><settle><htmlm>` | Windows 의 매크로 |
| `ppt/vbaProject.bin`, `customUI14.xml` | 매크로와, 파일을 열 때 그것을 깨우는 리본 | Windows |
| 태그 `HtmlPage`, `HTMLSTATE0…`, `InlineHtml` | 몇 번째 페이지인지, 페이지가 남긴 값, 이 스킬의 덱이라는 표시 | |

블록의 조건은 `Requires="we pca new"` 이고 `new` 는 2026년의 이름공간이다. 그것을 모르는 PowerPoint 는 블록을 읽지 않으므로 추가 기능 오류가 나지 않는다. 이 한 줄이 파일 하나로 두 시스템을 되게 한다.

## 2. 만드는 순서

`scripts/pptm.py` → `pages.py`(장마다, 여덟 장씩 함께) → `deck.py`.

1. **읽기** (`page_prep.py`): 페이지가 부르는 그림·글꼴·CSS·스크립트·모듈·데이터를 페이지 안에 넣는다. 인터넷 주소는 이때 한 번 받는다. 실행 중에 부르는 파일은 `files.js` 가, 모듈은 import map 이나 `modules.js` 가 내준다.
2. **글꼴** (`fonts.py`): 페이지가 쓰는 글꼴을 묶음(`assets/fonts`)이나 이 컴퓨터에서 찾아 쓰인 글자만 남겨 넣는다. 자르기는 숨은 브라우저 안의 HarfBuzz(`assets/tools/fonttool.js`)가 하고, 이때 글꼴의 표를 고쳐 Chromium 과 WebKit 이 같은 폭으로 놓게 한다(빈칸, 가운뎃점, `tabular-nums`).
3. **보기** (`browser.py`): 숨은 Chrome·Edge 하나에 장마다 탭 하나. 첫 모습을 찍고, 등장이 끝나 페이지가 잠잠해지면(길어도 5초) 다 나타난 모습을 찍고, 오류·빠진 파일·넘침·무거운 작성법을 적는다.
4. **나누기**: 페이지를 하나만 받았고 그 안에 키를 듣는 스크립트나 줄지은 화면이 있으면, `find-slides.js` 가 → 를 눌러 보며 화면이 통째로 바뀌는 만큼 장을 센다. 장마다 같은 문서가 들어가고(다른 장의 큰 그림은 뺀다), 쇼에서는 `step.js` 가 페이지를 제 장의 바로 앞까지 보이지 않게 걷게 한다: 키를 누르고 페이지의 시계를 한꺼번에 보내 움직임을 끝낸다. 마지막 한 걸음은 장이 나올 때 하므로 덱의 화면 전환이 그대로 보인다.
5. **쓰기** (`deck.py`, `block.py`): 새 덱은 `assets/template.pptx` 에서, 기존 덱은 받은 파일의 부분들을 그대로 두고 필요한 것만 더한다. 초안을 다 쓴 뒤 한 번에 바꿔 넣는다.

도형으로 바꾸기(`shapes.py`)는 3의 탭에서 `kit-shapes.js` 가 화면을 요소 목록으로 읽고, 목록을 DrawingML 로 쓴다. 웹 버전(`web.py`)은 같은 페이지들을 `assets/viewer.html` 에 넣는다.

## 3. Windows 의 쇼

PowerPoint 는 슬라이드에 브라우저 컨트롤을 올리지 못하게 한다. 그래서 매크로(`dev/vba`)가 쇼 창 안에 Edge WebView2 창을 만들어 `htmlArea` 자리에 정확히 얹는다.

- **시작**: 리본의 `onLoad` → 응용 프로그램 이벤트. 안 되면 `OnSlideShowPageChange`, 그림의 실행 설정(`InlineHtml_Activate`).
- **엔진**: Office 옆의 `WebView2Loader.dll`, 없으면 설치된 런타임의 `EmbeddedBrowserWebView.dll`. COM 은 메서드 표의 번호로 부른다(`DispCallFunc`, 등록할 것 없음). 프로필은 `%LOCALAPPDATA%\ppt-html\wv2`(Office 의 것과 함께 쓰면 `8007139F` 로 실패한다).
- **페이지**: 주소는 `https://ppt-html.example/…` 이고 답은 메모리에서 준다. 디스크에 쓰지 않아 문서 보안 프로그램과 부딪히지 않는다.
- **넘기기**: 다음 장은 미리 불러 두고(그 페이지의 시계는 장이 나올 때 간다: 5장), 새 장이 그려졌다고 답하면(`warm`, 길어도 0.4초) 앞 장과 바꾼다. 살아 있는 페이지는 10장까지, 오래된 것부터 내린다.
- **남기기**: 페이지의 `saveState` 는 슬라이드 태그에 적힌다. 쇼가 끝나면 값을 남긴 장의 그림을 다시 찍는다.
- **영역 위의 도형**: `ShapeRange.Export` 로 그림 한 장을 만들어 페이지 위에 띄운다. 끄려면 `ActivePresentation.Tags.Add "HtmlOver", "0"`.
- **진단 매크로**: `InlineHtml_Status`, `InlineHtml_Probe n`, `InlineHtml_Eval n, "식"`, 도형은 `InlineHtml_Shapes(파일이름, 슬라이드, json, [left, top, width, height])`. 쇼가 시작되고 2.5초 안에는 부르지 않는다(PowerPoint 가 매크로를 읽는 중에 부르면 뒤의 호출이 모두 실패한다).

잰 값(PowerPoint 16.0.17932·16.0.20625): 시작 뒤 0.5~2.0초에 살아 있고, 미리 불러 둔 장은 넘긴 뒤 0.02~0.12초에 뜬다.

## 4. Mac 의 쇼

PowerPoint 가 블록의 HTML 을 제 WebKit 프레임에 써 넣는다. Office.js 도, 슬라이드를 넘길 통로도 없다. 그 문서가 보통 웹 페이지와 다른 점은 `block.py`(CSS 와 속성), `block-shim.js`(시작·신호·저장·옛 배치 방식), `block-stage.js`(1280 × 720 캔버스)가 되돌린다. 무엇이 다른지는 각 파일의 주석에 잰 대로 적혀 있다.

- 키: Space 와 → 는 페이지가 막지 않으면 PowerPoint 가 받아 넘긴다. 스크롤하는 페이지는 끝에 닿을 때까지 페이지가 갖고, 끝에서 놓아준다.
- 다음 장의 블록은 PowerPoint 가 미리 불러 둔다. 그때는 보이지 않고 창의 폭이 0 이다. 그래도 1280 × 720 에 배치해 두고(크기를 재서 그리는 차트가 제 크기로 나온다), 보이는 순간 화면에 맞추고 `pptshow` 를 보낸다.
- 블록은 페이지가 한 번 그려지면 불투명해서 뒤의 그림이 더는 비치지 않는다. 그래서 쇼에 나오기 전의 페이지는 다 나타난 모습의 그림(`cover`)을 덮고 기다린다. 이 덮개는 문서의 첫머리에 적혀 있어서(`block.py` 의 `LID`), 준비가 끝나기 전에 불려 나온 페이지도 날것이 아니라 배경색에서 시작한다.
- 쇼가 끝나도 페이지는 살아 있고 다음 쇼에 다시 쓰인다(다시 불러올 방법은 없다). 편집 화면으로 돌아가거나 20초 동안 보이지 않으면 `again` 이 등장을 처음으로 돌려놓는다: 스타일의 움직임은 새로 시작하고, 전환과 `element.animate()` 는 같은 것을 하나 더 만들고, 스크립트가 처음 몇 초 동안 쓴 글과 스타일은 적어 둔 대로(`film`) 다시 보여 준다. 페이지의 스크립트는 그것을 모른다(`animationend` 같은 신호가 두 번 가지 않는다). 페이지가 `pptshow` 에서 스스로 다시 쓰는 자리와 보는 사람이 바꾼 것(닫은 창, 고른 탭)은 건드리지 않고, 타이머로 계속 가는 페이지는 가던 데서 잇는다.
- 화면보다 긴 페이지는 처음부터 `<body>` 가 스크롤 상자다. 배율이 걸린 `<html>` 안에서는 창이 스크롤되면 `position: fixed` 가 따라 움직이기 때문이다. 스타일·클래스·높이가 바뀌면 상자를 걷고 다시 놓는다(`block-stage.js` 의 `enter`, `still`, `again`).
- PowerPoint 는 휠을 스크롤 상자나 레이어가 있는 페이지에만 준다. 휠을 듣는 짧은 페이지(지도, 차트)에는 보이지 않는 1픽셀 레이어를 둔다.
- 창은 보이는 곳보다 높다(쇼에서 720 가운데 543픽셀쯤만 보인다). 브라우저가 맨 위에 따로 그리는 팝오버와 대화 상자는 그 창에 서고 `<html>` 의 배율도 받지 않으므로, 크기와 자리를 캔버스에 맞춰 준다(`lift`, `moor`, `lay`).
- PowerPoint 는 화면이 클수록 문서를 더 키운다(1024 × 768 에서 1.06배, 1920 × 1080 에서 2배). WebKit 이 그 배율을 두 번 세거나 빠뜨리는 길이가 있어서 `block-stage.js` 의 `zoom` 이 재고, 여기와 `block-shim.js` 의 `mend` 가 되돌린다. 옛 배치 방식이 옮기는 것(줄의 높이, `%` 높이, 비율 상자, 표의 열)도 `mend` 가 고친다: 처음에 한 번, 그 뒤로는 바뀐 요소와 새로 보이게 된 요소만.
- 배율이 걸린 페이지의 배경을 WebKit 은 창의 폭까지만 칠한다. 그래서 `<html>` 이나 `<body>` 의 배경은 그 옆에 둔 상자가 같은 자리에 칠한다(`__pphtmlGround`). SVG 안의 HTML(`<foreignObject>`)에서 레이어가 생기는 요소는 그림의 배율 없이 그려져서, 그 요소에 배율을 직접 준다(`__pphtmlFrames`).
- 파일에 적힌 JSON 이 5,242,880자를 넘는 문서는 하얗게 남는다. `block.py` 의 `packed` 가 그런 문서를 압축해 글자마다 15비트씩 담고, `packed.js` 가 풀어 놓는다.
- 누르기 전의 WebKit 은 화면 갱신을 절반만 알려 준다. `block-shim.js` 의 시계가 메워서 처음부터 초당 60번이다.
- 페이지의 스크립트에서 `requestAnimationFrame`, 타이머와 주소를 바꾸는 자리(`location.href = …`)는 다른 이름으로 바뀌어 들어간다(`block.py` 의 `NAMES`, 나중에 오는 코드는 `__ihCode`). 앞의 둘은 PowerPoint 가 못 바꾸게 묶어 두었고, 뒤의 것을 그대로 두면 페이지가 블록에서 사라진다.

## 5. 페이지와 쇼 사이의 약속

모든 페이지는 머리(`time.js` + `keys.js` + `page-head.js`)와 끝(`page-tail.js`)을, 블록에서는 `time.js` + `keys.js` + `block-shim.js` + `block-stage.js` 를 달고 있다(나눈 덱은 `step.js` 도). 키와 링크는 페이지의 첫 스크립트보다 먼저 듣는다. 페이지가 쓰는 것은 [modern-web.md](modern-web.md) 에 있다. 안쪽의 약속:

- 페이지의 시계(`time.js`)는 그 장이 처음 나올 때 간다. 미리 불린 페이지의 스크립트는 바로 돌지만, 10ms 가 넘는 타이머, 두 번째부터의 `requestAnimationFrame`, `performance.now()`, 웹 애니메이션, `IntersectionObserver` 의 알림은 그때까지 기다린다. 첫 그림이 정지 그림과 같고, 등장은 아무도 못 본 채 끝나지 않는다. `Date` 로 재는 라이브러리(ECharts, jQuery, Anime, Chart.js, Highcharts, GSAP)는 제 손잡이로 세워 둔다. 페이지를 읽는 동안 스크립트가 시작한 0.5초 안의 전환은 등장이 아니라 시작 상태(선택된 단추, 슬라이더의 자리)를 잡는 것이라 바로 끝낸다.
- 페이지 → Windows: `chrome.webview.postMessage("명령\n인자")`: `ready` `vp` `err` `tick`(0.4초마다) `warm` `key<번호>` `next` `prev` `goto<n>` `save` `shapes`. 통로는 페이지의 스크립트보다 먼저 `window.__ihWv` 에 잡아 둔다.
- Windows → 페이지: `show` `hide` `warm` `over:…` `shapes:…`. 웹 버전은 같은 말을 `postMessage({ ppthtml: 1, cmd })` 로 한다.
- 어디서나 장이 나오고 나갈 때 `pptshow` / `ppthide` 이벤트와 옛 콜백 `pptHtmlOnShow` / `pptHtmlOnHide` 를 한 번씩 보낸다.

## 6. 폴더

| 곳 | 무엇 |
|---|---|
| `scripts/pptm.py` | 유일한 명령. `pptm.cmd` 는 Windows 의 시동(Python 이 없으면 받아 온다) |
| `scripts/` 의 나머지 | `pages` 페이지 보기, `page_prep` 한 파일로 합치기, `fonts` 글꼴, `browser` 숨은 브라우저, `block` Mac 블록, `deck` 파일 쓰기, `shapes` 도형, `web` 웹 버전, `new` 새 덱, `style` 디자인 읽기, `check` 점검·눌러 보기·끊김 재기, `star`, `slides.ps1`(PPT 를 그림으로, Windows) |
| `assets/js` | 페이지에 들어가는 코드. 빌드가 한 줄로 접으므로 `//` 주석 앞에는 빈칸이 있어야 한다 |
| `assets/kit` · `templates` · `fonts` | 키트와 테마, 예시 페이지와 추천 구성(`index.json`), 글꼴 묶음 |
| `assets/template.pptx` · `vbaProject.bin` · `viewer.html` | 빈 덱, 매크로, 웹 버전의 틀 |
| `dev/` | 매크로의 원본(`vba/`), 시험, 글꼴·테마 만들기. 쓰는 사람에게는 필요 없다 |

## 7. 고칠 때

시험은 설치할 것 없이 돈다: `python3 dev/test_prep.py` · `test_show.py` · `test_deck.py` · `test_docs.py` · `test_star.py`. 앞의 셋은 Chrome 이나 Edge 를 쓴다. PR 마다 GitHub 에서 Windows·Mac·Linux 로 돈다.

- **매크로**: `dev/vba` 를 고친 뒤 `python3 dev/vba.py` 로 `assets/vbaProject.bin` 을 다시 만든다. ASCII, 한 줄 1,000자 이하, Windows API 는 `#If Mac` 의 Windows 쪽에만. 그다음 PowerPoint for Windows 에서 `dev/show.ps1` 로 실제 쇼를 돌려 본다(장마다 살아 있는지, 얼마나 걸렸는지 적는다).
- **페이지 코드**(`assets/js`): `dev/test_show.py` 가 Windows 와 블록의 대역에서 돌린다. 진짜 PowerPoint for Mac 에서는 GitHub 의 Actions 에 있는 **Mac check** 로 본다([dev/README.md](../dev/README.md)).
- **키트**: 고친 뒤 `pptm.py assets/templates --check` 로 23장을 모두 본다. 공개 함수(`PH.*`)와 클래스 이름은 이미 만든 덱과 사용자의 페이지가 쓴다.
- **테마·글꼴·글꼴 도구**: `dev/` 에서 `npm install` 뒤 `node build.js themes`, `node fontpack.js`, `node build.js`. 새 테마와 예시 페이지는 `assets/templates/index.json` 에도 적는다.
- **판 올리기**: `VERSION` 과 `CHANGELOG.md` 의 맨 위를 함께 고친다. main 에 들어가면 GitHub 가 릴리스를 만든다.

## 8. 이 스킬이 하지 않는 것

- 사용자의 PowerPoint 창과 열린 파일을 건드리지 않는다. 원본 덱은 읽기만 하고, 결과는 새 파일이다. 같은 이름에 쓰는 것은 이 스킬이 만든 뒤 아무도 저장하지 않은 `.pptm` 과, 새 판으로 바꿔 달라고 준 예전 판뿐이다.
- 레지스트리, 보안 설정, 신뢰 위치를 바꾸지 않고, 받은 파일의 차단 표식을 대신 풀지 않는다. 매크로 허용은 받는 사람이 한다.
- 다른 매크로가 든 덱은 거부한다(덮어쓰지 않는다).
- 보안 프로그램이 막은 파일을 다른 길로 읽어 내지 않는다. 막혔다고 알리고 멈춘다.
- 페이지가 바깥으로 보내는 것은 없다. 만들 때 페이지에 적힌 인터넷 주소를 한 번 받을 뿐이다.
