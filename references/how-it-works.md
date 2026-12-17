# 동작 원리 · 파일 구성 · 유지보수

이 문서는 Windows VBA 제작 경로를 설명한다. Mac 공유본은 PowerPoint 기본 슬라이드 이동과 Microsoft 365 대화형 콘텐츠를 사용한다. [Mac 파일 형식과 검증 범위](mac-powerpoint.md)

## 목차

1. 슬라이드 위에서 HTML이 도는 원리: 두 엔진, 페이지와 VBA가 주고받는 약속
2. 빌드 파이프라인: `html2ppt.ps1` 의 여섯 단계
3. 숨은 PowerPoint: 사용자의 PowerPoint 를 건드리지 않는 방법
4. 폴더 구성: 어느 파일이 무슨 일을 하나
5. 다른 PC로 스킬 옮기기
6. 이 스킬이 조심하는 것
7. 유지보수: 스크립트·VBA·하네스를 고칠 때 함께 고칠 것
8. 실측한 것 / 못 한 것
9. 도형 엔진 (3.5): HTML 을 PowerPoint 도형으로, 쇼 중 추가, 영역 위의 도형

## 1. 슬라이드 위에서 HTML이 도는 원리

**엔진이 둘이다(v3).** 쇼가 시작되면 호스트 코드가 먼저 **최신 엔진**(Edge WebView2: 페이지를 쓴 그대로 돌린다)을 띄워 보고, 그 PC 에 없거나 뜨지 않으면 **기존 엔진**(Internet Explorer 11 브라우저 컨트롤: 빌드가 변환해 둔 사본)으로 내려간다.
둘 다 "페이지를 슬라이드 쇼 창의 자식 창에 띄워 `htmlArea` 그림 자리에 정확히 얹는다"는 점은 같다. 아래 1~4번은 공통의 뼈대와 기존 엔진의 방식이고, 최신 엔진의 방식은 이 장 끝의 "최신 엔진"에 있다.

PowerPoint는 슬라이드에 웹 브라우저 컨트롤(ActiveX)을 직접 올리는 것을 막아 두었다(Office 2024 LTSC 기준: `AddOLEObject("Shell.Explorer.2")` 실패, XML에 직접 써넣어도 개체를 만들지 않음, 웹 브라우저 CLSID에 Office 킬 비트). 추가 기능(웹 add-in)은 서버·등록이 필요하다. 그래서 다음 방식을 쓴다.

1. **파일 안에 들어가는 것**
   - 슬라이드의 HTML 자리에는 그 페이지의 **정지 그림**(이름 `htmlArea`)이 놓인다. 편집 화면, 매크로가 꺼진 PC, Mac·웹에서는 이 그림이 보인다.
   - 슬라이드에는 태그 `HtmlPage=N`, 프레젠테이션에는 태그 `InlineHtml=1`.
   - 페이지(준비된 HTML 전체)는 **사용자 지정 XML 파트**(네임스페이스 `urn:ppt-html:inline:v1`)에 들어간다: `<page><bg>배경색</bg><w>캔버스 폭</w><h>높이</h><settle>ms</settle><html>기존 엔진용 문서</html><htmlm>최신 엔진용 문서</htmlm></page>`. 둘 중 하나는 비어 있을 수 있다.
   - VBA 프로젝트(모든 덱에 같은 코드) + 파일을 열 때 코드를 시작시키는 리본 파트(`customUI14.xml` 의 `onLoad`).
2. **슬라이드 쇼가 시작되면** VBA가
   - XML 파트에서 페이지를 읽어 `%TEMP%\ppthtml_<프로세스>_N.html` 로 쓰고(UTF-8, CR LF, 인터넷 영역 표식 포함),
   - 테두리·제목 줄 없는 폼에 페이지마다 브라우저 컨트롤을 하나씩 만들어 불러오고,
   - 그 폼을 **슬라이드 쇼 창의 자식 창**으로 넣어 `htmlArea` 도형 자리에 정확히 맞춘다. 별도 창이 아니라 슬라이드 표면의 일부가 된다.
   - 브라우저 확대 기능(OLECMDID_OPTICAL_ZOOM)으로 페이지의 창 폭을 캔버스 폭에 맞춘다(화면 배율·해상도와 무관하게).
3. **쇼 동안** 슬라이드가 바뀌면 해당 페이지를 보이고 나머지는 숨긴다(상태 유지). 페이지는 숨은 요소 `#ihCmd` 를 "클릭"하는 방식으로 VBA에 말을 건다(`tick`/`focus`/`key..`/`next`/`prev`/`goto..`). 0.4초마다의 `tick` 으로 위치·슬라이드·종료 상태를 스스로 맞춘다.
4. **쇼가 끝나면** 폼을 떼어 내고 임시 파일을 지운다.

시작 경로는 셋이다(앞의 것이 안 되면 뒤의 것): 리본 `onLoad` → 응용 프로그램 이벤트, PowerPoint 자동 매크로 `OnSlideShowPageChange`, 정지 그림의 실행 설정(클릭·마우스 오버 → `InlineHtml_Activate`).
쇼 창에 넣는 방법도 셋이다: 직접 자식 창 → 혼합 DPI 컨테이너를 거친 자식 창(고해상도 PC에서 보통 이것, 로그의 `mode=2`) → 쇼 창이 소유한 테두리 없는 창(`mode=3`).

진단 매크로(Application.Run 으로 호출, 문자열 반환): `InlineHtml_Status`(상태와 로그), `InlineHtml_Probe n`(n번 페이지의 데이터·임시 파일·브라우저 상태),
`InlineHtml_Eval n, "식"`(n번 페이지 안에서 계산한 값. 쇼 시험의 값 읽기와 프레임 재기가 이것을 쓴다).

**페이지가 보관하는 값** (v2.1). 페이지가 `pptHtml.saveState("글자")` 를 부르면 그 글자를 URI 인코딩해 `#ihCmd` 의 `data-arg` 에 싣고 `save` 명령을 보낸다.
VBA는 그것을 그 슬라이드의 꼬리표 `HtmlState0`, `HtmlState1`, … (4,000자씩)에 적고 프레젠테이션을 "바뀜"으로 표시한다(그래서 닫을 때 저장을 묻는다).
쇼를 시작할 때 VBA는 임시 페이지 파일을 쓰면서 머리 끝(`<!--/ih:head-->`) 뒤에 `<script>window.__ihState="…";</script>` 를 넣고, `pptHtml.loadState()` 가 그것을 푼다.
웹 버전에서는 같은 함수가 `localStorage` 의 `ppthtml:<덱 id>:<장>` 을 쓴다. 따옴표·꺾쇠·줄바꿈이 든 값이나 40만 자를 넘는 값은 VBA가 받지 않는다(인코딩된 글자만 온다).

**고친 내용이 쇼 밖에서도 보이게** (v2.2). 쇼 동안 `save` 를 보낸 페이지는 표시해 둔다. 쇼가 끝나면(`InlineShowEnded`) 호스트 폼을 떼어 낸 뒤, 표시된 페이지마다
보관한 내용을 넣은 문서를 **새 이름의 임시 파일**(`ppthtml_<프로세스>_<N>s.html`)로 써서 그 페이지의 브라우저에 다시 불러오고, 캔버스 배율을 맞추고, 빌드 때의 `settleMs`(페이지 데이터의 `<settle>`)만큼 기다린 뒤
문서를 `OleDraw` 로 메모리 그림에 그려 GDI+ 로 PNG 를 만들고, 슬라이드의 `htmlArea` 그림을 같은 자리·크기·이름·겹침 순서·실행 설정의 새 그림으로 바꾼다(`RefreshStills`, `frmInline.Snap`, `ReplaceStill`).
그림의 크기는 그 화면에서의 페이지 크기다(4K 전체 화면이면 3840×2160). 그 뒤에 폼을 내리고 임시 파일을 지운다. 이 동안 다른 진입점은 `mBusy` 로 기다린다.
여기서 걸렸던 것 세 가지: ① 컨트롤이 이미 보여 주고 있는 파일 이름으로 다시 `Navigate` 하면 캐시된 옛 문서가 나온다 → 다른 이름의 파일로 부른다.
② 쇼가 끝나는 동안 `SlideShowWindows` 에 창이 남아 있어도 그 `Presentation` 은 읽히지 않는다. `On Error Resume Next` 아래에서 실패한 `If` 조건은 블록 **안으로** 들어가므로 `FindShow` 가 죽은 창을 돌려줬다 →
값을 먼저 변수에 읽고 판단하며, 문서를 만들 때는 호스트가 기억해 둔 덱(`mShowPres`)을 먼저 쓴다. ③ MSForms 가 감싼 브라우저 컨트롤(`.Object`)은 `OleDraw` 를 받지 않는다(DV_E_NOIVIEWOBJECT) → 문서 개체(`.Document`)에 그리게 한다.
웹 쪽: `deck_extract.ps1` 이 슬라이드 꼬리표의 보관 내용을 읽고 `webdeck.ps1` 이 해당 페이지에 `window.__ihState` 로 넣는다. 웹용 연결 코드의 `loadState` 는 브라우저에 저장된 것이 없을 때 그것을 쓴다.

**최신 엔진** (v3, `vba\modWv2.bas` + `modInline.bas` 의 "modern engine" 부분).
- VBA 가 Office 에 들어 있는 `WebView2Loader.dll`(POWERPNT.EXE 옆)을 불러 `CreateCoreWebView2EnvironmentWithOptions` 를 부른다. 그 파일이 없는 Office(오래된 판)에서는 설치된 WebView2 런타임을 레지스트리에서 찾아 그 안의 `EmbeddedBrowserWebView.dll` 을 직접 부른다(`RuntimeStart`, 3.7부터). COM 호출은 메서드 표의 칸 번호로 `DispCallFunc` 를 거쳐 하고(참조·등록 불필요), 완료 처리기는 VBA 로 만든 작은 COM 개체(메서드 표 + `AddressOf`)다. 칸 번호는 Microsoft 의 interop 어셈블리에서 읽은 값으로, 공개된 인터페이스에서는 바뀌지 않는다.
- 브라우저 프로필은 `%LOCALAPPDATA%\ppt-html\wv2`(빌드용 숨은 PowerPoint 는 `PPTHTML_WV2_DATA` 로 따로). Office 자신의 WebView2 와 같은 프로필을 쓰면 창 만들기가 `8007139F` 로 실패한다. 같은 이유로 보이지 않는 그림용 창도 쇼 창과 같은 DPI 문맥에서 만든다.
- 페이지마다 WebView 하나, 모두 쇼 창 안의 컨테이너 창(`Static`, 창 글자 `InlineHtmlHost_7C41`)의 자식이다. 페이지의 주소는 `https://ppt-html.example/…` 이고(보안 컨텍스트), 그 주소의 요청(`WebResourceRequested`)에 호스트가 메모리에 든 문서로 답한다(3.7부터). 디스크에는 아무것도 쓰지 않는다. 3.6까지는 `%TEMP%\ppthtml_<프로세스>_m\` 에 파일로 쓰고 `SetVirtualHostNameToFolderMapping` 으로 열었는데, 문서 보안(DRM) 프로그램이 그 파일을 암호화하는 PC 에서는 Edge 가 글자가 아닌 것을 읽어 페이지가 시작되지 않고 정지 그림만 남았다. 메모리로 넘기지 못하면(그 인터페이스가 없는 WebView2) 예전처럼 파일로 열고 기록에 `wv-file n` 을 남긴다. `dev\run-deck.ps1 -Protect` 가 그런 PC 를 흉내 내어 확인한다.
- 창 폭은 확대 비율(`put_ZoomFactor`)로 캔버스 폭에 맞추고, 페이지가 알려 오는 실제 폭(`vp`)으로 한 번 더 고친다.
- 페이지 → 호스트: `chrome.webview.postMessage("명령\n인자")`(`ready`/`vp`/`err`/`tick`/`key..`/`next`/`prev`/`goto..`/`save`). WebView2 의 처리기 안에서는 메시지 루프를 돌릴 수 없으므로 처리기는 줄에 넣기만 하고, `SetTimer` 콜백이 호스트에 넘긴다. 호스트 → 페이지: `PostWebMessageAsString("show"|"hide")` → 페이지의 `pptshow`/`ppthide` 이벤트.
  호스트로 가는 길(`window.chrome.webview`)은 머리 연결 코드(`harness-head-wv.txt`)가 페이지의 스크립트보다 먼저 `window.__ihWv` 에 잡아 두고(바꿀 수 없는 속성), 끝 연결 코드는 그것만 쓴다. 페이지가 최상위에 `var chrome = …` 을 두면 그것이 곧 `window.chrome` 이라, 끝에 가서 찾던 때에는 길이 없어 `ready` 를 못 보냈다(브라우저와 웹 버전에서는 멀쩡하고 쇼에서만 `NOT LIVE`).
- 다음 장의 페이지는 미리 불러 두고, 처음 화면에 나올 때까지 CSS 애니메이션을 멈춰 둔다(연결 코드 `harness-head-wv.txt`). 동시에 10장까지, 넘으면 오래 안 본 장부터 내린다.
- 장을 넘길 때(3.4부터): 새 장의 화면을 먼저 상자 **옆(보이지 않는 자리)** 에 띄워 그리게 하고, 그 페이지가 다 그렸다고 답하면(`warm`, 연결 코드 `harness-tail-wv.txt`가 세 프레임 뒤에 보낸다. 0.4초 안에 답이 없으면 그냥 진행) 앞 장과 자리를 바꾼다. 숨겨 두었던 화면은 첫 그림을 내기까지 2~5프레임이 걸려서, 예전처럼 곧바로 바꾸면 그동안 상자가 비어 **장마다 0.07~0.17초씩 검게 깜빡였다**(2026-11-27 실제 화면을 프레임 단위로 찍어서 확인. 숨은 쇼 시험의 정지 그림으로는 보이지 않는다). `pptshow` 는 자리를 바꾼 순간에 간다.
- 쇼 뒤 그림 갱신: 보이지 않는 창에 그 페이지를 보관값과 함께 다시 불러 `CapturePreview`(PNG)로 찍고 `ReplaceStill`.
- 쇼 시험의 입력은 `CallDevToolsProtocolMethod`(`Input.dispatchMouseEvent` 등)로 넣는다(`InlineHtml_Cdp`). 진단: `InlineHtml_Engine`, 호스트 기록 파일(`PPTHTML_LOG`, 빌드 때는 `%LOCALAPPDATA%\ppt-html\hd\host.log`).
- 엔진 고르기: 프레젠테이션 꼬리표 `HtmlEngine=classic` 이면 기존 엔진. 쇼 시작 전에 매크로를 부르면(PowerPoint 가 코드를 읽는 중) 그 뒤의 모든 `Application.Run` 이 실패하는 것을 봤다. 그래서 시험 도구는 매크로가 아니라 꼬리표로 엔진을 고른다.

**덱 정보** (v2.1). 빌드가 각 페이지의 머리에 `window.__ihDeck = { id, n, total, slides: [{ n, title, thumb }] }` 를 넣는다(`html2ppt.ps1`).
`title` 은 페이지의 `<title>`, `thumb` 은 정지 그림을 줄인 JPEG(data URI, 장이 16개를 넘으면 더 작게, 40개를 넘으면 넣지 않는다)다. 슬라이드 고르기 화면이 이것으로 그려진다.

## 2. 빌드 파이프라인 (html2ppt.ps1)

| 단계 | 하는 일 | 어디서 |
|---|---|---|
| 덱 읽기 | 원본을 읽기 전용으로 열어 작업 사본 저장, 슬라이드 크기·표식 수집 | 숨은 PowerPoint (`lib\deck_stage.ps1`) |
| 최신 엔진용 준비 | 자료 합치기(걸린 파일 + 스크립트가 실행 중에 부르는 파일과 모듈이 `import` 하는 파일: 아래 "실행 중에 부르는 파일"), 글꼴 내장, 연결 코드(`harness-*-wv.txt`)만 넣고 그대로. Edge 로 그려 정지 그림을 얻고 스크립트 오류·스크롤 길이를 잰다 | `lib\modern.ps1`, `HtmlPrep.FinishModern` |
| 기존 엔진용 준비 (대비용) | 자료 합치기(큰 그림은 줄이고 사진은 JPEG로, 누운 사진은 세워서), (필요한 페이지만) 최신 CSS·JavaScript 자동 변환, 글꼴 내장, CSS 변수 치환, 보완 함수·연결 코드 삽입, 규칙 검사(성능 규칙 포함) | `cs\HtmlPrep.cs`(`Slim` 이 그림 담당) + Edge 헤드리스(`lib\edge.ps1`, `assets\tools\*.js`) |
| 렌더 | IE11 엔진으로 불러 그림 저장, 스크립트 오류·배경색·넘침·크게 움직이는 요소 수집. 변환한 페이지는 최신 브라우저 그림과 비교 | `lib\render.ps1` (PowerPoint 불필요), `cs\ImgKit.cs` |
| 덱 정보 | 장마다 제목과 작은 그림을 모아 모든 페이지에 넣음 | `html2ppt.ps1` |
| 배치 | 정지 그림·태그·XML 파트 넣고 `.pptm` 으로 저장 | 숨은 PowerPoint (`lib\deck_apply.ps1`) |
| 코드 삽입 | VBA 프로젝트를 텍스트 원본에서 만들어 패키지에 넣음 + 리본 파트 | `cs\VbaKit.cs`, `Add-VbaToPackage` |
| 마무리 | 정지 그림에 실행 설정 연결, PowerPoint가 직접 다시 저장 | `lib\deck_finalize.ps1` |
| 실측 | 숨은 화면에서 실제 슬라이드 쇼, 페이지별 라이브 확인·캡처, 나타날 때와 시험 동작 중의 초당 프레임(페이지의 `__ihFps` 가 `requestAnimationFrame` 간격을 센다) | `lib\show_test.ps1` |
| 전달 | 결과 복사(PowerShell이 못 쓰는 폴더면 PowerPoint가 사본 저장), 웹 버전·공유 묶음, 웹 버전을 Edge로 열어 확인 | `lib\webdeck.ps1`, `lib\webcheck.ps1` |

### 쇼 시험이 하는 일 (3.4에서 더한 것)

- **저장소를 비우고 시작한다.** 최신 엔진으로 도는 쇼 시험을 시작할 때 빌드용 브라우저 프로필(`%LOCALAPPDATA%\ppt-html\hd\wvdata\EBWebView\Default`. 숨은 PowerPoint 는 `PPTHTML_WV2_DATA` 로 프로필을 따로 쓴다)에서
  Local Storage · Session Storage · IndexedDB · 캐시 · 쿠키 등을 지운다(`show_test.ps1` 의 `Clear-BuildBrowserData`).
  앞 빌드의 쇼 시험에서 페이지가 남긴 값(어둡게/밝게 설정 같은 것)이 다음 빌드의 그림을 바꾼 일이 있었다. 사용자의 실제 프로필(`%LOCALAPPDATA%\ppt-html\wv2`)과 기존 엔진 쪽은 건드리지 않는다.
  브라우저가 아직 그 프로필을 열고 있으면 지우지 않고 `note: what earlier tests stored in the build browser (localStorage and the like) could not be cleared before this test: …` 로 알린다. 끄려면 `PPTHTML_KEEP_STORAGE=1`.
- **늦게 뜬 장은 다시 가서 본다.** 20초 안에 뜨지 않은 장을 바로 `NOT LIVE` 로 적지 않고, 나머지 장을 다 본 뒤 그 장으로 한 번 더 간다(한 번의 시험에 여섯 장까지). 두 번째에 살아 있으면 `LIVE` 로 적고
  `note: slide N was slow to load (N s); live on the second visit` 를 더한다(PC 가 바쁠 때 멀쩡한 페이지가 늦게 뜬 일이 여러 번 있었다).
  두 번째에도 살아 있지 않으면 `note: slide N was visited a second time (N s after the first) and was still not live` 와 함께 `NOT LIVE` 다.
- **엔진이 멈춘 것 같으면 오래 기다리지 않는다.** 살아 있는 페이지를 못 본 방문이 두 번 이어지면 그 뒤의 방문은 20초가 아니라 5초만 기다린다(다시 살아 있는 장을 보면 20초로 돌아온다).
  겪은 일: 브라우저 프로세스가 200개, 남은 메모리가 32GB 중 4GB 이던 PC 에서 둘째 장의 엔진이 9분 뒤에야 떴고, 장마다 20초씩 두 번 기다리느라 7장 덱의 시험이 14분 걸렸다(그동안 다른 빌드는 줄에서 기다렸다).
  세 번 넘게 이어졌으면 보고에 `note: N visits in a row found no live page. …` 가 붙는다: 페이지 탓이 아니라 PC 가 바쁜 것이니 조용해진 뒤 다시 돌리라는 뜻이다. 이유에 이름이 붙은 방문(아래 두 항목)은 여기에 세지 않는다.
- **장을 슬라이드 번호가 아니라 SlideID 로 따라간다.** 시험 동작이 페이지에게 `pptHtml.addShapes(.., "new")` 를 부르게 하면 그 장 바로 뒤에 슬라이드가 생기고 뒤의 장이 모두 한 칸씩 밀린다. 호스트는 장을 표식으로 찾으므로 페이지는 제 슬라이드에서 뜨는데,
  쇼 시험이 처음에 적어 둔 번호로 가면 엉뚱한 슬라이드를 보게 된다(뒤의 장이 전부 `NOT LIVE` 가 되고 PC 가 바쁘다는 말이 붙었다). 그래서 시작할 때 장마다 SlideID 를 적어 두고 갈 때마다 지금 번호를 다시 찾는다(`show_test.ps1` 의 `SlideNow`).
  보고의 슬라이드 번호는 `.pptm` 의 번호 그대로다(시험은 파일을 읽기 전용으로 열어서 돌리므로 저장된 덱은 늘지 않는다). 덱이 늘었으면 보고 끝에 `note: the deck grew by N slide(s) while slide N was tested (…). The pages after it were followed to their new places: …` 가 붙는다.
  장의 슬라이드가 시험 도중에 사라졌으면 `slide-gone`, 쇼가 그 슬라이드로 가지 않았으면 `not-shown` 으로 적고 그렇게 말한다.
- **살아나지 않은 장에게 이유를 묻는다.** 최신 엔진이 페이지를 받았는데(`wv-go N`) `ready` 가 오지 않은(`wv-ready N` 없음, 상태 줄 `pN[loading …]`) 장에는 `InlineHtml_Eval` 로 직접 묻는다: 이 문서가 그 페이지가 맞는가(머리 연결 코드가 만든 `window.pptHtml`. 아직 페이지를 받지 못한 화면은 빈 문서 `about:blank` 로 답한다), 끝 연결 코드가 돌았는가(`data-ih-ready`), 호스트로 가는 길을 쥐고 있는가(`window.__ihWv`), 문서가 어디까지 왔는가(`document.readyState`), 주소가 무엇인가.

  | 이유 | 뜻 | PC 가 바쁜 것으로 세는가 | 두 번째 방문 |
  |---|---|---|---|
  | `not-finished`, 문서는 다 불러짐 | 끝 연결 코드가 돌지 않았다: `document.write()`·`document.open()`, 닫히지 않은 태그 | 아니다 | 없다 |
  | `not-finished`, 아직 부르는 중 | 오지 않는 외부 자료, 느린 PC 의 큰 페이지 | 센다 | 간다 |
  | `elsewhere` | 화면에 그 페이지가 아닌 문서가 있다: 스크립트가 다른 주소로 보냈거나 페이지를 열지 못했다 | 아니다 | 없다 |
  | `no-ready` | 끝까지 돌았는데 `ready` 가 (아직) 닿지 않았다 | 아니다 | 간다 |
  | `no-page` | 화면이 아직 빈 문서다: 멈춘 엔진, 바쁜 PC | 센다 | 간다 |
  | `no-answer` | 답이 없다: 끝나지 않는 스크립트이거나 멈춘 엔진(한 번 더 묻고, 두 장이 이어서 답하지 않으면 그 뒤로는 묻지 않는다) | 센다 | 간다 |

  보고에는 그 장 밑에 `note: slide N: …` 으로, `result.json` 에는 장마다 `notLiveWhy` 로 나온다. 기다려도 낫지 않는 이유는 20초를 다 기다리지 않는다: 8초 동안 조용한 장에게 한 번 물어 그런 답이면 바로 다음 장으로 간다.
  8초 안에 답하지 못한 페이지의 답은 늦게 온다. 호스트는 질문(`modWv2.bas` 의 `WvEval` · `WvCdp` · `WvSnap`)마다 번호를 매기고, 그 번호를 꼬리표로 단 완료 개체를 질문마다 따로 넘겨, 그 번호의 질문이 아직 기다리고 있을 때만 답을 받는다(`AskBegin` · `AskAnswered` · `AskEnd`). 기다리기를 그만둔 질문의 답은 버리므로, 늦은 답이 같은 장이나 **다른 장**의 다음 질문의 답으로 읽히지 않는다. 버린 수는 상태 줄 끝의 `late=N` 이다.
  (전에는 답을 받는 자리가 하나였다. 1번 장이 40초 뒤에 한 답 `0` 이, 그때 2번 장에게 묻고 있던 질문의 답으로 보고에 적혔다. 질문의 글을 JavaScript 로 감싸 표식을 붙이는 방법은 쓰지 않는다: `ExecuteScript` 에 주는 글은 식이 아니라 문장일 수 있고, 페이지의 CSP 가 `eval` 을 막을 수 있으며, 스크립트의 오류는 바로 돌아와야 한다.)
  이 판정들은 `dev\check-show.ps1` 이 작은 덱 다섯(`dev\show-cases`)으로 다시 확인한다.
- **남은 도구 브라우저를 치운다.** 도중에 끊긴 실행(부르는 도구의 제한 시간, 닫힌 터미널)은 도구용 Edge 를 닫지 못한다. 하나가 프로세스 6~8개와 그 메모리를 쥐고 남는다(위의 PC 에서 81개가 남아 있었다).
  `lib\edge.ps1` 의 `Clear-EdgeLeftovers` 가 실행마다 한 번, 첫 도구 브라우저를 띄우기 전에, 프로필 폴더가 이 스킬의 것(`…\ppt-html\work\<실행>\` 아래 세 단계 안의 `edge_xxxxxx`)이고 시작한 지 한 시간이 넘은 Edge 프로세스만 끝낸다.
  사용자의 Edge 에는 그런 폴더가 없으므로 닿지 않는다. 끝낸 것이 있으면 페이지 보고 끝에 `note: N leftover Edge process(es) of earlier runs of this skill were ended …`. 끄려면 `PPTHTML_KEEP_EDGE=1`.
- **숨은 PowerPoint 를 잃으면 한 번 더 한다.** 쇼 시험이 통째로 실패하는 것은 호스트 쪽 사고다(쇼 창이나 프레젠테이션 개체가 사라짐, 시간 초과. 살아나지 않는 페이지는 장마다 따로 적힌다).
  그때는 숨은 PowerPoint 를 끝내고 새로 띄워 쇼 시험을 한 번 더 한다: `note: the hidden PowerPoint was lost during the show test; the test was run once more`. 첫 시도의 오류는 작업 폴더의 `show-test-first-try.txt` 에 남는다.
  두 번째도 실패하면 `WARNING: The slide show test could not be completed: the hidden PowerPoint failed twice in a row. …` 와
  `DONE, but the slide show test could not be completed: the hidden PowerPoint failed twice (an accident on the host side, not a fault of the pages). The .pptm was built; run the same command again to test it.` 로 끝나고 종료 코드는 4 다(`result.json` 의 `showTestHostFailed`).
- **브라우저가 찍은 그림을 함께 남긴다.** 최신 엔진에서는 `slide N:` 줄 다음에 `browser's own picture: …\page_slide_NN.png` 를 낸다(호스트의 `InlineHtml_Snap` 이 그 페이지의 브라우저에게 찍게 한 것).
  창 캡처(`show_slide_NN.png`)는 `backdrop-filter` 를 쓴 층, 열린 `<dialog>`, WebGL 위의 글자를 빠뜨릴 때가 있다. 페이지가 슬라이드를 꽉 채운 장에서는 두 그림을 견준다(`ImgKit.Compare.Differ`):
  그림을 144칸으로 나눠, 창 캡처와 브라우저 그림이 다른 칸의 수에서 브라우저 그림을 연달아 두 번 찍었을 때 다른 칸의 수(그 사이에 페이지가 스스로 움직인 몫)를 뺀 것이 **4 이상**이면
  `note: the window capture misses layers that the browser's own picture has (backdrop-filter, dialog, WebGL). Trust page_slide_NN.png.` 를 더한다. 견준 숫자는 `result.json` 의 `captureCompare` 에 남는다.
  이 판정은 쌓아 둔 그림 632쌍으로 맞췄고, 실제 쇼에서는 유리 메뉴가 있는 장 두 곳에서 이 줄이 나오는 것을 봤다(8장). 이 줄이 없다고 창 캡처가 온전하다는 뜻이 아니므로, 모양은 항상 `page_slide_NN.png` 로 판단한다.
- **끊김을 알린다.** 최신 엔진에서 나타날 때나 시험 동작 중의 값이 55fps 미만이거나 가장 긴 프레임이 100ms 를 넘으면
  `warn: slide N stutters (F fps, longest frame M ms). Measure it with smooth.ps1 (references/smooth.md).` 를 더한다. 프레임을 잰 장이 하나라도 있으면 빌드 끝에 `Smoothness: …` 한 줄이 나온다:
  끊긴 장이 있으면 그 수와 번호, 없으면 없다는 말과 함께 "가만히 둘 때·마우스 이동·스크롤은 이 시험에 들어 있지 않다"고 적는다. 기존 엔진의 시험에는 적용하지 않는다(거기서는 전처럼 30fps 아래일 때의 `WARNING` 뿐이다).
- `result.json` 에 더해진 것: 전체에 `showTestHostFailed` · `stutterSlides`, 장마다 `browserPicture` · `captureMissesLayers` · `captureCompare` · `stutters`(와 `appearWorstMs` · `actionWorstMs`).
- 기존 줄(`slide N: LIVE …`, `eval: 식 => 값`)의 모양과 종료 코드 0/2/3/4/1 은 그대로다. 다른 도구가 그 모양을 읽는다(`smooth.ps1` 도 그렇다).

### 매끄러움 재기 (`smooth.ps1`, 3.4)

빌드의 프레임 수는 "나타날 때"와 "시험 동작 중"의 평균과 가장 긴 프레임뿐이다. `smooth.ps1` 은 그 밖의 상황을 잰다.
- job 의 `pages`(또는 `-Html`)로 **버리는 job 과 `.pptm`** 을 작업 폴더(`work\smooth-…`)에 만들고 `html2ppt.ps1` 을 부른다(엔진은 늘 `modern`, `settleMs` 1200, 웹 버전·공유 묶음 없음). job 의 `out` 과 진짜 `.pptm` 은 건드리지 않는다.
  job 에서 따라가는 것은 `pages` 의 `html` · `area` 와 `slideSize` · `fonts` · `images` 뿐이다. `deck` 이 있어도 그 덱은 열지 않고 새 프레젠테이션에서 잰다.
- 재는 코드는 `assets\perf-probe.txt`(ES5, 줄 주석 없음: 한 줄로 접어 넣는다)이고 `testClicks` 의 `eval` 로 페이지에 넣는다. 페이지 원본은 바뀌지 않는다.
  `__ihPerf.run('idle' | 'sweep' | 'scroll', ms)` 가 `requestAnimationFrame` 간격을 모으고 `__ihPerf.read()` 가 한 줄로 돌려준다.
  `sweep` 은 포인터 자리의 요소에 `pointermove` · `mousemove` · `over` · `out` 을 스크립트로 보내고(CSS `:hover` 는 반응하지 않는다), `scroll` 은 가장 긴 스크롤 상자를 끝까지(6000px 까지만) 내렸다 올린다.
- 빌드 보고의 `slide N:` 줄(나타날 때의 값)과 `eval: __ihPerf.read() => …` 줄을 읽어 장마다 한 줄로 모은다: `ok` · `SLOW 상황` · `DEAD`(쇼에서 살아 있지 않음) · `MISS`(재지 못함).
  기준(57fps, 50ms, 25ms 넘는 프레임 2개)과 출력의 모양은 `smooth.md` 4장. 종료 코드는 0 / 5 / 75 이고, `DEAD` · `MISS` 가 있거나 아무것도 재지 못했으면 `html2ppt.ps1` 의 코드(그것이 0 이면 1)다.
- 쇼가 중간에 끊겨 잰 장이 모자라면, 전부가 `-BudgetSec`(기본 540초) 안에 들어갈 때만 한 번 더 재고 더 온전한 쪽을 보여 준다. `-QueueWaitSec` 는 `html2ppt.ps1` 에 그대로 넘긴다.
  `html2ppt.ps1` 이 낸 그대로의 보고는 작업 폴더의 `build-1.txt`(두 번째는 `build-2.txt`)에 남는다.

### 자동 변환과 Edge

Edge(없으면 Chrome)를 창 없이 띄워 DevTools 프로토콜(이 PC 안의 임시 포트)로 조종한다(`cs\EdgeKit.cs`). 사용자의 Edge 프로필은 쓰지 않는다(작업 폴더에 임시 프로필을 만들고 끝나면 지운다).
그 안에서 도는 도구: `assets\tools\convert.js`(PostCSS·Autoprefixer·acorn 과 이 스킬의 변환 규칙), `babel.min.js`(JavaScript 문법 변환), `fonttool.js`(HarfBuzz 로 글꼴 자르기 + WOFF 포장), `tool.js`(페이지를 캔버스 크기로 띄워 그림과 글꼴 사용 내역을 얻는다).
페이지에 들어가는 것: 변환한 CSS·JS, 엔진이 표현하지 못하는 배치 정보의 표(`window.__ihAdapt`)와 그것을 엔진의 옛 grid·여백으로 옮기는 `assets\adapt-ie11.txt`, 필요할 때 `assets\corejs.min.txt`.
원래의 최신 CSS는 지우지 않고 엔진용 값을 앞에 덧붙이므로(`display: -ms-grid; display: grid;`) 같은 페이지가 웹 버전의 최신 브라우저에서는 원래대로 동작한다. 어댑터는 엔진 안에서만 움직인다.
Edge를 쓸 수 없으면 이 단계들이 통째로 빠지고 보고에 이유가 적힌다(빌드는 계속된다).

도구 페이지는 슬라이드 쇼가 페이지에 주는 것과 같은 주소 `https://ppt-html.example/` 에 산다(`EdgeKit.ServeHost`: 그 호스트로 가는 요청을 DevTools 의 Fetch 로 붙잡아 `/` 는 빈 페이지로, 나머지는 404 로 답한다. 인터넷으로 나가는 것은 없다).
주소 없는 페이지(`about:blank`)에서는 브라우저가 `localStorage` · 쿠키 · IndexedDB 를 거절해서, 그것을 쓰는 멀쩡한 페이지가 검사에서만 `SecurityError` 로 멈췄다. 살펴볼 페이지는 그 안의 프레임(`srcdoc`)에 뜨고, 장마다 띄우기 전에 그 주소의 저장소를 비운다(`ClearStored`). 웹 버전 확인(`lib\webcheck.ps1`)도 같은 주소에서 한다.
그 주소를 쓸 수 없으면(브라우저가 Fetch 를 받지 않을 때) 예전처럼 `about:blank` 에서 한다.

### 실행 중에 부르는 파일 (`HtmlPrep.RuntimeBlock`, `assets\harness-files.txt`, `assets\harness-modules.txt`)

최신 엔진용 문서를 만들 때(`HtmlPrep.Begin(html, 폴더, true)`) 두 가지를 더 넣는다. 기존 엔진용 사본(`Begin(html, 폴더)`)에는 넣지 않는다.

- **파일 표** `window.__ihFiles = { "data/items.json": "data:…", … }`: 페이지의 스크립트(걸린 `.js` 포함)와 `data-…` 속성에서 따옴표로 적힌 글 가운데 페이지 폴더에 실제로 있는 파일의 주소인 것(`RuntimeFiles` → `RuntimeFile`). 확장자가 아는 종류(`FileMime`)여야 한다. 파일이 아니면 주소의 앞부분으로 본다: 마지막 `/` 까지가 페이지 폴더 **아래**의 폴더이면 그 폴더에서 이름이 나머지 글자로 시작하는 파일을 넣는다(`"icons/" + n + ".png"`, `` `tiles/t-${n}.png` ``). 이 길로 들어오는 것은 페이지마다 `FolderMaxFiles` 300개, `FolderMaxBytes` 24MB 까지. 글 파일은 UTF-8 로 바꿔 넣는다.
  표 바로 뒤에 `assets\harness-files.txt`(빌드가 한 줄로 접는다: 블록 주석만, ASCII 만)가 들어가 `fetch`, `XMLHttpRequest.open`, `src` · `href` · `poster` · `data` · `srcset` 의 설정자, `setAttribute`, `innerHTML` · `insertAdjacentHTML`, `style` 의 `url(…)`, `Audio`, `Worker` 를 감싼다. 주소에서 `?…` · `#…` 를 떼고 `./` · `a/../` 를 정리한 것이 표의 열쇠와 같으면(C# 의 `FileKey` 와 그 파일의 `clean` 이 같은 일을 한다) data URI 를 대신 준다. `fetch` 만은 주소를 거치지 않고 파일의 바이트로 만든 응답(`Response`)으로 바로 답한다. 페이지가 도는 곳이 `data:`·`blob:` 를 막으면(PowerPoint for Mac 의 블록) 나머지도 주소 없이 내준다. 막는지는 세 가지로 안다: 문서의 `<meta http-equiv="Content-Security-Policy">` 를 읽고(`refuses`), 시작할 때 `fetch("data:…")` 와 Worker 를 한 번씩 해 보고(`asked`, `wOk`), 스크립트 요소가 거절당하는 `error` 를 페이지보다 먼저 받는다(Mac 블록의 읽을 수 있는 정책은 `data:` 를 허용으로 적고도 막기 때문이다). `XMLHttpRequest` 는 요청이 스스로 답하고, 스크립트가 만든 `<script src>` 는 파일의 글을 받고(`inline`), Worker 는 페이지 안에서 돈다(`standIn`: `with` 로 둘러싼 스크립트, `self`·`postMessage`·`onmessage`·`close`). `el.style.backgroundImage = …` 처럼 끼어들 자리가 없는 것은 `MutationObserver` 가 뒤따라 고친다(표에 그림이 있을 때만 `style` 속성을 본다).
- **import map**: `import … from "./x.js"` · `export … from` · `import("./x.js")` 의 상대 주소가 실제 파일이면 이름(`ih-file/번호/파일이름`)으로 바꾸고, 그 파일의 글(안의 `import` 도 같은 방법으로 바꾼 것)을 data URI 로 import map 에 적는다(`ModuleLinks` → `ModuleName`). 이름으로 잇기 때문에 서로 부르는 파일도 되고 한 파일은 한 번만 들어간다. 페이지에 import map 이 이미 있으면 거기에 더하고(브라우저는 한 장만 받는다), 그 안의 로컬 주소도 파일로 바꾼다.
  import map 에는 확인용 항목 `ih-file/ok` 가 하나 더 들어가고, 같은 표가 `window.__ihMap` 으로 한 번 더 들어간다. 그 뒤에 `window.__ihDyn`·`__ihDyn2`(브라우저의 `import()`)와 `assets\harness-modules.txt` 가 선다. 모듈 스크립트마다 맨 앞에 표시 `/*ih-m번호*/import.meta;` 가 붙고, `import("./x.js")` 는 `__ihImport("ih-file/…")` 로 적힌다. 그 코드는 문서를 다 읽은 뒤 `import("ih-file/ok")` 를 해 본다. 되면 아무것도 하지 않는다(`__ihImport` 는 브라우저의 `import()` 다). 안 되는 곳은 둘이다. PowerPoint 의 블록은 페이지의 스크립트를 모두 보통 스크립트로 다시 만들어 넣는다: 모듈 스크립트는 표시에서 문법 오류로 서고, import map 은 남지 않는다. 읽을 수 있는 정책이 `data:` 스크립트를 막는 곳에서는 모듈 스크립트가 모듈인 채로 파일을 불러오지 못한다. 두 곳 모두에서 `window.__ihMap` 의 글을 함수로 바꾸고(`transform`: `import` 는 기다려 받는 값, `export` 는 읽는 쪽이 보는 개체의 getter), 돌지 못한 모듈 스크립트를 문서 순서대로 그 길로 돌린다. 글은 `eval` 없이, 글을 채운 `<script>` 요소로 돌린다.

둘 다 `<head>` 맨 앞에 들어가고 연결 코드 표식(`<!--ih:head-->`) 밖에 있으므로, 연결 코드를 갈아 끼우는 웹 버전·Mac용 블록·`upgrade_pptm.py` 에서도 그대로 남는다.

VBA 개체 모델 접근은 보통 막혀 있으므로(보안 설정을 바꾸지 않는다) `vbaProject.bin` 을 파일 형식대로 직접 쓴다. 원본만 든 프로젝트이고 Office가 열 때 컴파일한다.

## 3. 숨은 PowerPoint

- 별도의 Windows 데스크톱(`PptHtmlDesk`)에서 PowerPoint를 하나 더 띄운다(`POWERPNT.EXE /B`). 화면에 아무것도 뜨지 않고, 사용자가 열어 둔 PowerPoint와 프로세스가 다르다.
- 그 인스턴스의 문서 창을 통해서만 개체에 접근한다(다른 인스턴스에 붙을 수 없다). 빈 프레젠테이션 하나가 기준점으로 열려 있다.
- 자식 스크립트가 도는 동안 그 인스턴스에 뜨는 대화 상자(VBA 오류 등)는 기록·캡처하고 닫는다(자동화가 멈추지 않게).
- 실행이 끝나면 항상 종료한다. 중단됐을 때는 `scripts\hd.ps1 stop`.
- 작업 폴더: `%LOCALAPPDATA%\ppt-html\work\<종류-시각>` (3일 지나면 자동 삭제). 실행 기록은 그 안의 `run\`.

**줄 세우기 (3.4).** 숨은 PowerPoint 는 PC 에 하나뿐이라, 그것을 쓰는 명령은 차례로 돈다. 예전에는 "한 번에 하나만 돌린다"는 약속뿐이어서, 여러 세션·에이전트가 함께 쓰면 뒤에 온 명령이 앞 명령의 숨은 PowerPoint 를 정리해 그 빌드를 죽인다.
- 잠그는 것: `html2ppt.ps1` · `html2shapes.ps1` · `ppt2html.ps1` · PPT 를 넣은 `get-style.ps1` · `doctor.ps1 -Full` (`smooth.ps1` 은 `html2ppt.ps1` 을 불러서 선다). 시작할 때 이름 있는 뮤텍스 **`ppt-html-hidden-powerpoint`** 를 잡고 끝날 때 놓는다(`lib\common.ps1` 의 `Enter-HdQueue` / `Exit-HdQueue`).
  죽은 명령이 남긴 뮤텍스(`AbandonedMutexException`)는 잡은 것으로 본다. 누가 잡았는지는 `%LOCALAPPDATA%\ppt-html\hd\queue.txt` 에 적어 둔다(알려 주는 용도일 뿐이고, 줄 자체는 뮤텍스다).
  줄을 잡은 명령이 부른 스킬의 다른 명령은 부모를 기다리지 않는다: `doctor.ps1 -Full` 은 자식 빌드에 `PPTHTML_QUEUE_HELD=<자기 PID>` 를 넘긴다.
- 잠그지 않는 것: `check-html.ps1` · `new-deck.ps1` · `new-theme.ps1` · 주소·HTML·그림을 넣은 `get-style.ps1` (PowerPoint 를 쓰지 않는다).
- 기다리는 시간: `-QueueWaitSec N`(초. 주지 않으면 `-1` = 환경 변수 `PPTHTML_QUEUE_WAIT`, 그것도 없으면 240). 기다렸다가 시작하면 보고의 첫 줄에 `note: waited N s for another ppt-html command`.
  그 안에 차례가 오지 않으면 `BUSY: another ppt-html command is using the hidden PowerPoint (waited N s). Nothing was started. Run the same command again.` 한 줄과 **종료 코드 75**.
  줄은 명령의 맨 처음에 잡으므로 `BUSY` 일 때는 작업 폴더도 생기지 않는다.
  상한을 둔 이유: 차례를 기다리던 빌드가 도구 호출의 제한 시간(10분)에 걸려 빌드 도중에 끊길 뻔한 일이 있었다. 기다리는 시간과 빌드 시간을 더한 것이 호출하는 쪽의 제한 시간보다 짧아야 한다(큰 덱은 `-QueueWaitSec` 를 줄인다).
- `hd.ps1 stop` 과 `start` 는 다른 명령이 줄을 잡고 있으면 하지 않고 그렇다고 말한 뒤 종료 코드 75 로 끝난다(`-Force` 를 주면 한다. 줄을 잡고 있던 명령은 실패한다).
  `hd.ps1 status` 는 줄이 비었으면 `queue: free (no ppt-html command is using the hidden PowerPoint)`, 잡혀 있으면 `queue: taken by …` 를 낸다.
- 이 스킬을 바깥에서 한 번 더 줄 세우는 래퍼를 만들 때는 **다른 이름**의 뮤텍스를 쓴다. 같은 이름이면 래퍼 안에서 부른 명령이 래퍼가 놓지 않는 줄을 기다리다 `BUSY` 로 끝나서, 끝내 시작하지 못한다.

## 4. 폴더 구성

```
ppt-html/
  SKILL.md   VERSION
  scripts/
    html2ppt.ps1  html2shapes.ps1  smooth.ps1  ppt2html.ps1  check-html.ps1  new-deck.ps1  get-style.ps1  new-theme.ps1  doctor.ps1  pack.ps1  hd.ps1  star.ps1      ← 실행하는 것 (Windows)
    portable_pptm.py  upgrade_pptm.py  star.py      ← Python 으로 실행하는 것: Mac(과 PowerPoint 없는 기기)의 제작기, 예전 덱을 지금 판의 Windows 용·Mac 용 두 파일로 바꾸는 변환기, Star 물음(star.ps1 과 같은 일)
    native_slides.py  font_pack.py         ← 위 둘과 html2ppt.ps1 이 쓰는 모듈(대화형 콘텐츠 블록 넣기, 글꼴 묶음)
    page_prep.py                           ← portable_pptm.py 가 쓰는 모듈(페이지와 그 파일들을 한 문서로: cs/HtmlPrep 의 최신 엔진용 준비를 옮긴 것)
    lib/     공통 모듈과 단계별 자식 스크립트 (pages·modern 페이지 준비(기존 엔진·최신 엔진), edge 도구, fonts 글꼴, render 렌더, webdeck/webcheck 웹 버전, deck_* PowerPoint 작업, style 테마 계산, deck_style PPT 디자인 읽기)
    cs/      DeskKit(숨은 데스크톱·창)  HtmlPrep(HTML 준비·검사)  VbaKit(VBA 프로젝트 쓰기)  EdgeKit(Edge 조종)  FontKit(글꼴 파일 읽기)  ImgKit(그림 비교·모아 보기)
    vba/     modInline.bas  modWv2.bas  modShapes.bas  frmInline.frm  clsAppEvents.cls  clsDomBridge.cls   ← 덱에 들어가는 코드의 원본 (modWv2 = 최신 엔진, modShapes = 도형 엔진)
  assets/
    kit/                    디자인 키트: theme-*.css 17종(+ themes.json, themes.png), kit.css, kit.js, kit-deck.js(덱 도구), kit-shapes.js(페이지를 도형 설명으로 읽는 것)
    templates/              키트로 만든 예시 페이지 23종 + index.json(템플릿·테마·묶음 목록) + gallery.png(모습)
    page-blank.html         빈 페이지의 출발점(new-deck.ps1 -Blank 가 쓴다)
    specimen.html           테마 미리보기에 쓰는 견본 화면   design-template.md  get-style 이 채우는 design.md 의 틀
    tools/                  Edge 안에서 도는 빌드 도구(변환·글꼴)와 style.js(레퍼런스 페이지에서 디자인 값을 재는 것). 발표 파일에는 들어가지 않는다
    fonts/                  줄인 글꼴 묶음(글꼴이 없는 PC용): Noto Sans/Serif KR, Pretendard, Inter, Roboto, Open Sans, Geist, IBM Plex Sans KR + 사용 조건
    adapt-ie11.txt          변환한 페이지에 들어가는 레이아웃 어댑터
    corejs.min.txt          변환한 스크립트가 쓰는 표준 기능 모음(core-js)
    page-template.html      키트 없이 시작하는 빈 틀
    viewer-template.txt     웹 버전 뷰어
    harness-*.txt           페이지에 넣는 연결 코드(PowerPoint용 / 웹용)
    harness-files.txt       페이지가 실행 중에 부르는 로컬 파일을 내주는 코드(파일 표가 있는 페이지에만 들어간다)
    harness-modules.txt     모듈 스크립트를 모듈로 두지 않는 곳(PowerPoint 의 블록)에서 모듈 파일을 불러 돌리는 코드(모듈 스크립트나 모듈 파일이 있는 페이지에만 들어간다)
    perf-probe.txt          smooth.ps1 이 쇼 시험의 eval 로 페이지에 넣는 재는 코드(프레임 간격, 포인터 돌리기, 스크롤)
    polyfills-ie11.txt      IE11 보완 함수
    strings.json            한글 문구(대체 텍스트, 공유 안내문, 설치 안내)
  dev/                      도구 묶음(assets/tools, assets/fonts)을 다시 만드는 원본과 스크립트. 쓰는 데는 필요 없다
  references/
```

실행에 필요한 것은 Windows에 이미 있는 것뿐이다(PowerShell 5.1, PowerPoint, Edge). Mac용 블록을 함께 넣을 때만 Python 3.9 이상이 더 쓰인다(`lib\common.ps1` 의 `Find-Python` 이 `PPTHTML_PYTHON` 환경 변수 → PATH 의 `py`·`python`·`python3` → uv 가 관리하는 Python 순으로 찾는다. 없으면 Windows 전용으로 만들고 경고한다). C# 원본은 실행할 때 PowerShell이 컴파일한다.
`.ps1`/`.cs`/VBA 원본은 **ASCII만** 쓴다: Windows PowerShell 5.1은 BOM 없는 스크립트를 PC의 옛 코드 페이지로 읽기 때문이다. 한글 문구는 `assets\strings.json`(UTF-8)에 둔다.
`assets\tools` 와 `assets\fonts` 는 공개 라이브러리·글꼴을 묶은 것이다(MIT / SIL OFL, 각 파일 머리와 `LICENSE-fonts.txt` 참고).

## 5. 다른 PC로 스킬 옮기기

- `scripts\pack.ps1 -Out "폴더"` 가 `ppt-html.zip` 과 `ppt-html 설치 방법.txt` 를 만든다. 받는 사람은 압축을 풀어 `%USERPROFILE%\.claude\skills\ppt-html` 로 넣는다(폴더를 통째로 복사해도 같다). 설치할 것이 없다.
- 받은 PC에서 `scripts\doctor.ps1` 로 점검한다. `-Full` 을 붙이면 실제로 한 장을 만들어 숨은 슬라이드 쇼와 웹 버전까지 시험한다.
- 필요한 것: Windows 10/11, PowerPoint 데스크톱(2013 이상 대상), Windows PowerShell 5.1(기본 내장). Edge(기본 내장)가 있으면 자동 변환·글꼴 내장·웹 버전 확인까지 된다.
- 경로에 한글·공백이 있어도 된다. 사용자 이름이 한글이어도 된다.
- PowerShell 실행 정책이 그룹 정책으로 `AllSigned`/`Restricted` 로 강제된 PC, 제한 언어 모드(AppLocker/WDAC)인 PC에서는 스크립트가 돌지 않는다(`doctor.ps1` 이 알려 준다).
- Noto Sans/Serif KR 이 설치되지 않은 PC(Windows 10 등)에서는 스킬의 글꼴 묶음(자주 쓰는 한글 2,350자 + 영문·기호)에서 잘라 넣는다. 묶음에 없는 드문 글자는 그 PC의 다른 글꼴로 보인다.

## 6. 이 스킬이 조심하는 것

- 사용자의 PowerPoint 창·열린 파일을 건드리지 않는다. 원본 덱은 읽기 전용으로만 연다.
- 레지스트리·보안 설정·신뢰 위치를 바꾸지 않는다. 받은 파일의 차단 표식을 대신 풀어 주지 않는다(안내문으로 방법만 알린다).
- 기존 매크로가 있는 덱은 거부한다(덮어쓰지 않는다).
- `pack.ps1` 은 보안 프로그램이 PowerShell의 읽기를 막는 파일을 만나면 그 파일만 빼고 알려 준다(다른 방법으로 읽어 넣지 않는다). 실측한 PC에서는 방금 만든 그림 파일(`gallery.png`, 페이지 그림)이 한동안 그렇게 막혔다가 몇 분 뒤 풀렸다(보안 프로그램이 새 그림을 검사하는 동안으로 보인다). 빠졌다고 나오면 잠시 뒤 다시 실행한다.
- 같은 PC에서 2026-11-20 에는 방금 만든 테마 파일 셋(`theme-material.css`, `theme-carbon-dark.css`, `theme-primer-dark.css`)을 PowerShell만 읽지 못했다(내용이 같은 사본을 다른 폴더에 두면 읽혔다. 파일 내용 때문이 아니다).
  `new-deck.ps1` 은 그런 파일을 빼고 복사한 뒤 알려 주고, 고른 테마가 막힌 것이면 멈춘다(그 파일을 자기 파일 도구로 덱의 `kit\` 에 복사해 두면 계속된다: `ACCESS-DENIED` 때와 같은 방법).
  `dev\make-gallery.ps1` 도 같은 식으로 빼고 알려 주며, `-KitDir` 로 읽을 수 있는 키트 사본을 줄 수 있다.
- 쇼 시험은 덱을 읽기 전용으로 연다. 시험 중에 페이지가 보관한 값(고친 글자, 투표)은 파일에 남지 않는다.
- 일부 PC의 보안 프로그램은 PowerShell이 바탕 화면·문서 폴더의 문서·그림을 읽는 것을 막는다. 덱은 PowerPoint가 직접 열어 사본을 만들고, HTML이 막히면 `ACCESS-DENIED` 로 멈춰 사본 위치를 안내한다(우회하지 않는다).

## 7. 유지보수

- **VBA를 고쳤다면** 아무 페이지로 `html2ppt.ps1` 을 돌려 본다. 컴파일 오류가 있으면 실측 단계에서 PowerPoint 대화 상자가 잡혀 보고에 나오고, `work\...\run\*.vbe*.png` 에 편집기 캡처가 남는다. 원본은 ASCII, 한 줄 1000자 이하. 그리고 `dev\make-vba-asset.ps1` 을 돌려 `assets\vbaProject.bin`(Mac 제작기와 `upgrade_pptm.py` 가 넣는 Windows 실행부)을 다시 만든다. 안 하면 그 둘이 `assets/vbaProject.bin is older than scripts/vba` 로 멈춘다.
- **검사 규칙**은 `cs\HtmlPrep.cs` 의 `JsRules`/`CssRules`/`HtmlRules`. 보완 함수로 덮는 규칙은 `Polyfilled` 배열과 `assets\polyfills-ie11.txt` 를 함께 고친다. 자동 변환이 처리해서 더는 오류가 아닌 규칙은 변환기가 돌려주는 `allow` 목록(`dev\src\convert.js` 의 `convertPage`)에 있다.
- **준비 단계의 흐름**은 `HtmlPrep.Begin`(파일 합치기, 변환이 필요한지 판단) → `ApplyConversion`(Edge가 돌려준 것 반영) → `Finish`(뼈대·연결 코드·검사·보완 코드). `lib\pages.ps1` 이 순서를 잡고, 엔진에서 스크립트가 실패한 페이지는 변환해서 한 번 더 그린다.
- **변환 규칙·글꼴 도구를 고치려면** `dev\` 폴더에서(Node 필요): `npm install` → `node build.js`(→ `assets\tools\*.js`, `corejs.min.txt`) / `node fontpack.js`(→ `assets\fonts`). 쓰는 PC에는 Node가 필요 없다.
- **레이아웃 어댑터**(`assets\adapt-ie11.txt`)는 ES5, 줄 주석(`//`) 없이 쓴다(한 줄로 접어서 넣는다). 표의 열쇠: `cols`/`rows`(트랙), `areas`, `cg`/`rg`(간격), `cs`/`ce`/`rs`/`re`(자리), `ji`/`js`(가로 정렬), `ratio`, `fit`/`fpos`.
- **페이지 연결 코드**는 `assets\harness-*.txt`(한 줄). VBA가 찾는 이름: `#ihCmd`, `#ihShow`, `body[data-ih-ready]`, `html[data-ih-err]`. 장이 나오고 나갈 때는 옛 콜백(`pptHtmlOnShow`·`pptHtmlOnHide`)과 이벤트(`pptshow`·`ppthide`)를 둘 다 보낸다. 이 약속을 고치면 네 하네스(`harness-tail-wv`, `harness-tail-ppt`, `harness-tail-web`, `harness-native`)를 함께 고친다. `window.__ihReplay` 는 쇼 시험이 "나타날 때"의 프레임을 잴 때 부른다.
  키트(`kit.js`)는 네 길(함수, 이벤트, 웹의 메시지, `#ihShow` / `#ihHide` 의 클릭)을 모두 듣고 한 신호를 한 번만 처리한다. 그래서 페이지가 `window.pptHtmlOnShow` 를 키트 앞에서 달았든 뒤에서 바꿨든 키트의 일과 페이지의 처리기가 둘 다 한 번씩 돈다. 연결 코드에서 이 신호를 바꾸면 `kit.js` 의 "slide life cycle" 부분도 같이 본다.
- **무거운 작성법 검사**(`perf-…`): 3.4 의 일곱 규칙은 `cs\HtmlPrep.cs` 의 `PerfScan` 에 있다. 준비한 페이지가 아니라 **쓴 그대로의 원본**을 읽고(그래서 줄 번호가 `source line N`, 걸린 로컬 파일은 `파일이름 line N`),
  주석·문자열을 지운 글에서 찾으며, `kit` 폴더의 파일·300KB 넘는 파일·2000자 넘는 줄은 읽지 않는다. 문구 끝에 ` (references/smooth.md)` 가 붙는다. 끄는 법은 다른 규칙과 같다(`<!-- ppt-html-allow: perf-blend -->`).
  전부터 있던 `perf-transition-all` · `perf-shadow-blur` 는 `CssRules` 에, `perf-large-motion` 은 `lib\pages.ps1` 에 있다. 틀린 경고가 많으면 아무도 읽지 않으므로 확실한 것만 잡는다. 규칙을 더하면 `smooth.md` 5장의 표에도 적는다.
- **파일 합치기를 고쳤다면**(`HtmlPrep.Begin`, `MarkupResources`, `RuntimeBlock`, `assets\harness-files.txt`, `assets\harness-modules.txt`) `python -B dev/test_html_prep.py` 를 돌린다(작은 페이지 28장을 준비해 문서를 본다. PowerPoint 도 브라우저도 쓰지 않는다. `HtmlPrep` 쪽과 두 제작기를 견주는 `Parity` 는 Windows 에서만 돌고, `page_prep.py` 쪽은 어디서나 돈다). Mac 제작기는 같은 일을 `scripts/page_prep.py` 로 하므로 그 파일도 같이 고친다. 한쪽만 고치면 `Parity` 가 어느 페이지에서 무엇이 달라졌는지 알려 준다. 일부러 다르게 둔 것은 `page_prep.py` 맨 위와 `test_known_differences` 에 있다. 브라우저 안의 동작은 `check-html.ps1 -Html 페이지 -Probe "식"` 으로 본다. 두 연결 코드를 고쳤다면 `PPHTML_TEST_BROWSER=1 python -B dev/test_portable_pptm.py` 도 돌린다(두 사본을 그대로, 읽을 수 있는 정책 아래에서, 블록이 넣는 방식으로 불러 같은 값인지 본다). 모듈을 함수로 바꾸는 부분만은 `node dev/test_module_transform.js` 로 몇 초에 본다.
- **웹 뷰어**는 `assets\viewer-template.txt`. `/*__DECK__*/null` 자리에 데이터가 들어간다.
- **키트**를 고치면 `dev\make-gallery.ps1` 을 돌린다(템플릿 전체와 테마 전체를 엔진으로 다시 그려 `assets\templates\gallery.png`, `assets\kit\themes.png` 를 바꾼다. PowerShell만 쓴다). 두 그림을 열어 본다. 키트 CSS에는 `gap`/grid 를 쓰지 않고 키트 JS는 ES5 로 쓴다(변환 없이 돌아야 한다).
  움직임을 고쳤다면 템플릿 전체를 한 덱으로 빌드해 장마다의 `fps while appearing` 을 본다(v2.1 기준 36~53, 가장 긴 프레임 35~75ms).
- **테마**는 `dev\src\themes.js` 가 만든다(`node build.js themes` → `assets\kit\theme-*.css`, `themes.json`). 공개 디자인 값 패키지(Material 색 도구, Fluent·Carbon·Cloudscape·Primer 토큰)에서 뽑는 것과 손으로 적은 것이 한 파일에 있다. 테마를 더하면 `assets\templates\index.json` 의 `themes` 에도 적는다.
- **템플릿**을 더하면 `assets\templates\index.json` 의 `templates`(와 어울리는 `recipes`)에 적는다. `new-deck.ps1` 은 그 목록만 본다.
- **레퍼런스 디자인 읽기**(v2.3): HTML·웹 주소는 Edge 가 열어 `assets\tools\style.js` 로 잰다(넓이로 가중한 배경·글자색, 채도 높은 색, 제목·본문 글꼴과 크기, 모서리, 그림자, 단추·카드의 생김새).
  PPT 는 숨은 PowerPoint 에서 `lib\deck_style.ps1` 이 읽는다(테마 색·글꼴, 장마다의 바탕, 도형 채움을 넓이로, 글자는 처음과 가운데 글자의 서식으로). 그림은 `ImgKit.Compare.Palette` 로 색만.
  잰 값을 테마 변수로 옮기는 규칙은 `lib\style.ps1` 의 `New-ThemeTokens` 한 곳에 있다(강조색은 바탕과 대비 2.0 이상인 채도 높은 색, 카드 색은 바탕과 대비 1.03~1.8 인 채움, 글꼴은 내장할 수 있거나 Windows 기본인 것만 남기고 한글 글꼴을 뒤에 붙인다).
  고르는 규칙을 고쳤다면 `get-style.ps1` 을 HTML 한 장, PPT 하나에 돌려 `ref_*.png` 와 `preview.png` 를 나란히 본다. `lib\style.ps1` 안의 한글 글꼴 이름은 문자 코드로 적혀 있다(원본은 ASCII).
- **쇼 시험으로 보관 기능 시험하기**: `show_test.ps1` 에 `keep = true`(쓰기로 열고 쇼 뒤에 저장)와 `only = [장 번호]` 를 주면, 한 번 고치고 저장한 뒤 다시 열어 읽는 시험을 할 수 있다(사본으로만 한다).
- **다른 환경 흉내**(시험용 환경 변수): `PPTHTML_NO_EDGE=1`(Edge 없는 PC처럼), `PPTHTML_NO_SYSTEM_FONTS=1`(글꼴 묶음만 있는 PC처럼), `PPTHTML_EDGE_DROP=N`(N번째 장을 준비하는 도중 Edge 도구의 연결이 끊긴 것처럼).
  쇼 시험의 회복을 시험할 때(3.4): `PPTHTML_TEST_SLOW=N`(N번 장을 첫 방문에서 살아 있지 않은 것으로 친다 → 끝에 다시 간다. `2,3` 처럼 여러 장도 된다), `PPTHTML_TEST_DEAD=2,3,4`(그 장들을 모든 방문에서 살아 있지 않은 것으로 친다 → 멈춘 엔진의 흉내),
  `PPTHTML_TEST_LOSE=K`(시도 1..K 에서 쇼를 몰래 끝낸다 → 1 이면 한 번 더 해서 통과, 2 면 두 번 실패),
  `PPTHTML_KEEP_STORAGE=1`(빌드용 브라우저 프로필의 저장소를 비우지 않는다), `PPTHTML_EDGE_LEFTOVER_MIN=N`(남은 도구 브라우저를 60분이 아니라 N분 넘은 것부터 치운다. 스킬의 다른 명령이 도는 동안에는 낮추지 않는다).
- **Edge 도구가 도중에 사라질 때**: `lib\edge.ps1` 의 `Test-EdgeTool`(아직 대답하는지) / `Restart-EdgeTool`(한 번의 실행에 두 번까지 다시 띄움). `lib\pages.ps1` 이 장마다 시작할 때와 변환·글꼴 단계가 실패했을 때 확인한다. 글꼴 내장은 Edge 가 사라진 경우 그 장에 아무것도 넣지 않고 넘겨서 다시 하게 한다.

## 8. 실측한 것 / 못 한 것 (2026-11-20, Windows 11, PowerPoint LTSC 2024 64비트, Edge 157, 4K 150%)

실측함(숨은 데스크톱의 실제 슬라이드 쇼): 새 덱·기존 덱·표식 도형·부분 영역 배치, 전체 화면/창 모드, 캔버스 확대(1280×720 정확, 창 모드 1282×721), 클릭 반응, `pptHtml.next/prev/gotoSlide`, `pptHtmlOnShow`, 페이지에 포커스가 있을 때의 ←/→ 전달, 쇼 종료 후 임시 파일 삭제.
키트 템플릿 11종: 쇼에서 전부 라이브, 템플릿마다 한두 번씩 눌러 화면이 바뀌는 것 확인(기간 단추, 지표 칩, 표 정렬·줄 선택, 일정 점, 단계, 우선순위, 슬라이더 클릭, 질문, 스위치).
자동 변환: 최신 문법으로 쓴 시험 페이지 두 장(grid 영역·`auto-fit`·`span`, flex `gap`, CSS 변수와 `[data-theme]` 테마 전환, 중첩, `:is()`, `color-mix()`, `aspect-ratio`, `object-fit`, class·비공개 필드·`async`/`await`·`Map`/`Set`·`?.`·모듈 스크립트) → 엔진 그림이 최신 브라우저 그림과 99.7~99.8% 일치, 쇼에서 클릭 뒤 다시 배치·테마 전환 확인.
글꼴 내장(설치된 글꼴에서 / 글꼴 묶음에서), 웹 버전을 Edge 헤드리스로 열어 모든 라이브 페이지 실행 확인, Edge 없는 경우·글꼴 묶음만 있는 경우의 흉내.

v2.1 (같은 날, 같은 PC): 템플릿 23종 가운데 22종을 한 덱으로 빌드해 쇼에서 전부 라이브·스크립트 오류 없음, 나타날 때 36~53fps(가장 긴 프레임 35~75ms), 시험 동작 중 40~54fps. `end` 템플릿은 예시 덱에서 확인.
장마다 실제로 누르거나 끌어 값이 바뀌는 것 확인(문제/해법 전환, 시장 원, 경쟁 점, 기능 단계, 가격 전환·구성·수량, 팀, 후기, 투자 금액 슬라이더 끌기, 가정 슬라이더 끌기, 투표, 스위치).
덱 도구: 하나씩 보이기(1/3), 길게 눌러 슬라이드 고르기(22장 그림, 바깥 눌러 닫기, 누른 채 12번 그림 위에서 떼어 이동), 확대 켜고 끄기, 고치기(글자 입력, 카드 끌어 옮기기, 글자 크게), 펜 선 그리기.
보관: 사본을 쓰기로 열어 투표·글자 고치기(HTML에 적힌 제목, 스크립트가 만든 방안 이름)·카드 옮기기·스위치를 한 뒤 저장하고, 다시 열어 쇼에서 그대로인 것을 읽음(꼬리표 126~335자). 타이머는 눌러 시작·멈춤 확인.
테마: 17종 모두 엔진으로 그려 봄(`themes.png`). 쇼까지 돌린 것은 `cobalt`, `paper`, `indigo`, `midnight`, `carbon`. 예시 덱 3종(8·9·7장)은 쇼에서 전부 라이브, 38~54fps.
빌드 최적화: 4200×2800 PNG 사진 31.7MB → 3840×2560 JPEG 1.9MB, 누운 JPEG 바로 세움, 작은 도형 PNG 는 그대로, 큰 전환·흐린 그림자·`transition: all` 경고.

v2.2 (같은 날, 같은 PC): 도구 막대가 평소 숨어 있고 고치기를 켜면 보이는 것(계산된 `visibility` 로 확인). 숨은 쇼에서 제목을 고치고 투표를 누른 뒤 쇼를 끝내 저장하고, 파일을 다시 열어 슬라이드를 그림으로 내보내
고친 제목과 표 수가 **쇼 밖의 슬라이드 그림**에 나오는 것. 그 파일을 `ppt2html.ps1` 로 바꾼 웹 버전을 Edge 로 열어 고친 제목이 나오는 것.

v2.3 (같은 날, 같은 PC): 지어낸 레퍼런스 셋으로 `get-style.ps1` 을 돌림. 잡지풍 HTML 한 장(종이색 바탕·명조 제목·초록 강조·각진 모서리), 어두운 남색 PPT 다섯 장(노란 강조·둥근 카드), 그림 한 장(색만).
각각 뽑힌 테마의 미리보기가 레퍼런스 그림과 같은 인상인 것을 눈으로 확인. HTML 에서 뽑은 테마로 빈 페이지 세 장(최신 CSS grid·`gap`, 한 장은 최신 JavaScript)을 자유롭게 써서 빌드: 쇼에서 전부 라이브, 34~40fps, 엔진 그림이 최신 브라우저 그림과 97.5~99.3% 일치.
그 과정에서 찾은 변환 빈틈(`align-content: start` 를 엔진이 모른다) 하나를 고침.
`design.md` 만 받은 길도 끝까지: 지어낸 디자인 문서 → `new-theme.ps1`(미리보기 확인) → `new-deck.ps1 -Theme <파일> -Blank 2` → 자유 페이지 두 장 → 쇼에서 라이브(30~32fps: 같은 시각 다른 덱도 낮게 나온 때였다), 누른 뒤 값이 바뀌는 것을 읽음.
빌드 도중 Edge 도구의 연결이 한 번 끊긴 일이 있었다(변환과 글꼴 내장이 건너뛰어져 "페이지를 고치라"는 엉뚱한 오류로 끝남). 이제 끊기면 Edge 를 다시 띄워 그 장을 한 번 더 한다(`PPTHTML_EDGE_DROP` 으로 흉내 내어 확인).
비교 그림의 기준(최신 브라우저 그림)은 글꼴을 내장한 뒤 다시 찍는다: 이 PC 에 없는 글꼴(Inter 등)을 쓴 장에서 글꼴 차이가 배치 차이로 잡혀 97.9% + 경고였던 것이 99.3% 가 됨.

v3.4 에 들어간 끊김 측정·줄 세우기·쇼 시험의 회복 (2026-11-24 에 같은 PC 에서 만들고 확인). 고친 것의 근거는 전부 이날 이 PC 에서 겪은 일이다: 스킬에 잠금이 없어서 여러 에이전트가 함께 쓰려면 바깥에서 줄을 세워야 했던 것(줄을 서지 않은 명령은 남의 숨은 PowerPoint 를 정리해 그 빌드를 죽인다), 빌드의 평균 프레임(55~60)으로는 통과했는데 사용자가 "전부 끊긴다"고 한 것과 네 상황으로 다시 잰 값(`smooth.md` 8장),
쇼 창·프레젠테이션 개체가 사라져 쇼 시험이 죽은 것, PC 가 바쁠 때 멀쩡한 장이 20초 안에 못 뜬 것, 창 캡처가 `backdrop-filter` 층·`<dialog>`·WebGL 위의 글자를 빠뜨린 것, 시험이 남긴 `localStorage` 값이 다음 빌드의 그림을 바꾼 것, 실제 사이트 주소가 봇 확인·접근 거부·빈 화면을 돌려준 것.
키트(3.4)는 두 엔진의 페이지 검사(`check-html.ps1`, 최신 엔진과 `-Engine classic` 의 문서 모드 11)에서 확인했다: 나타남·떠남 신호를 길마다(함수 + 이벤트, 웹 버전의 메시지, 기존 엔진 연결 코드의 `#ihShow` / `#ihHide` 클릭) 보냈을 때
키트의 일과 페이지의 처리기가 한 번씩만 도는 것(처리기를 `kit.js` 앞에서 단 페이지와 뒤에서 바꾼 페이지 둘 다), `PH.loop` 가 나타나면 돌고 떠난 뒤에는 한 프레임도 그리지 않는 것,
프레임을 일부러 초당 10장으로 늦춘 페이지에서 `ph-lite` 가 최신 엔진은 느린 구간 세 번 뒤에, 기존 엔진은 한 번 뒤에 켜지고, 다음 나타남에 풀리고, `PH.lite(false)` 뒤에는 켜지지 않는 것,
자유 페이지에는 쪽 진행 막대가 기본으로 없고 키트 페이지에는 있는 것, 예시 페이지 여섯 장이 기존 엔진에서 변환 없이 그려지는 것.
웹 버전용·기존 엔진용 연결 코드가 함수를 부른 뒤 이벤트를 내는 것도 페이지 검사에서 확인했다(웹용 연결 코드를 시험 페이지에 그대로 넣고 `show` / `hide` 메시지를 보냄, 기존 엔진용은 검사가 넣는 진짜 연결 코드의 `#ihShow` / `#ihHide` 를 누름: 키트의 일·페이지의 함수·이벤트가 각각 한 번).
빌드와 쇼 시험(3.4): 숨은 쇼를 여섯 번 돌렸다. 평소 빌드, 줄에서 8초 기다린 뒤 시작한 빌드에 흉내 낸 쇼 소실(`PPTHTML_TEST_LOSE`)과 늦은 장(`PPTHTML_TEST_SLOW`)을 겹친 것, 두 번 다 실패하는 경우, `ppt2html.ps1`, PPT 를 넣은 `get-style.ps1`, `doctor.ps1 -Full`.
`BUSY` 와 종료 코드 75 는 다섯 경로에서 확인했고, 막힌 사이트 경고는 실제 사이트 세 곳의 주소로 확인했다.
매끄러움 재기와 페이지 검사(3.4): 일곱 규칙이 다 든 페이지에서 전부 나오고, 닮았지만 해당하지 않는 페이지와 스킬의 예시 페이지 26장에서는 하나도 나오지 않는 것. `smooth.ps1` 의 출력과 종료 코드는 가짜 `html2ppt.ps1` 에 물려서, 재는 코드는 창 없는 Edge 에서 확인했다.
묶은 뒤 숨은 쇼에서 한 확인(같은 날, 같은 PC):
`smooth.ps1` 을 2장짜리 시험 덱에 돌렸다. 일부러 무겁게 만든 장은 `SLOW appear,idle,sweep,scroll`(가만히 둘 때 17.9fps, 스크롤 19.4fps), 가벼운 장은 `ok`(네 상황 모두 60fps, 가장 긴 프레임 17ms), `RESULT: 1 of 2 slide(s) need work`, 종료 코드 5, 85초. `-Slides "2"` 는 그 장만 재고 종료 코드 0, 54초.
키트의 변경을 넣은 2장짜리 덱의 빌드: 두 장 모두 `LIVE`·60fps, 자유 페이지에 쪽 진행 막대 없음, `ph-lite` 꺼짐, 페이지가 달아 둔 `pptHtmlOnShow` 는 신호 한 번에 한 번씩 불림, 장을 떠난 뒤 `PH.loop` 가 그린 프레임 0.
7장짜리 덱(누르기·끌기·휠·값 읽기 시험 포함)의 빌드: 7장 모두 `LIVE`, 웹 버전 7/7, 213초. 유리 메뉴(`backdrop-filter`)가 있는 두 장에서 `note: the window capture misses layers …` 줄이 나왔다(실제 쇼에서 이 줄을 본 것은 이 두 장뿐이다).
3.4.0 으로 묶으며 숨은 쇼에서 더 한 확인(2026-12-03, PowerPoint 16.0.17932, Edge 158): 이벤트만 듣는 장이 최신 엔진, 기존 엔진(`-TestFallback`), 웹 버전(Edge 로 연 뷰어)에서 `pptshow` 를 받는 것. 3장짜리 덱(이벤트만 듣는 장, 일부러 무겁게 쓴 장, `PH.loop` · `PH.dpr` 을 쓴 키트 장)이 두 엔진에서 모두 `LIVE`, 무거운 장에 `perf-canvas-dpr` · `perf-backdrop-filter` 와 `stutters` 경고.
그 빌드가 도는 동안 건 두 번째 명령의 `BUSY`(종료 코드 75), `hd.ps1 status` 의 `queue: taken by …`, `hd.ps1 stop` 의 거절(75). `smooth.ps1 -Slides "2,3"` 은 무거운 장 `SLOW sweep,scroll`, 키트 장 `ok`, 종료 코드 5, 71초. `doctor.ps1 -Full` 통과.
v3.4 에서 실측 못 함: 실제로 느린 PC 에서의 `ph-lite`, 장을 넘길 때 새 장을 옆에서 먼저 그리는 것이 눈에 보이는 검은 화면을 없애는지(숨은 쇼에서는 장이 뜨는 것만 확인했다).
흉내가 아닌 진짜 쇼 소실과 진짜 20초 지연, 창 캡처 판정이 틀리게 나오는 경우의 비율(쌓아 둔 그림 632쌍과 위 7장 덱으로만 봤다), `-Engine classic` 에서의 변경, `hd.ps1 -Force` 와 `hd.ps1 start`, 30장짜리 덱.
사용자의 화면에서 사람이 본 매끄러움, 다른 PC.

실측 못 함: 실제 웹 주소로 `get-style.ps1` 을 돌리는 것(로컬 HTML 파일로만 확인), 남이 만든 크고 복잡한 레퍼런스(수십 장 PPT, 프레임워크로 만든 사이트), 레퍼런스의 CSS 를 그대로 쓰거나 PPT 템플릿을 바탕 덱으로 쓰는 "그대로 가져오기" 흐름, 실제 모니터에서 사람이 누르는 것, 받은 파일의 [콘텐츠 사용] 직후 첫 쇼, `<input>` 입력창과 한글 입력기 조합, Enter 로 글자 고치기 끝내기(숨은 쇼에서는 키가 페이지에 닿지 않았다), 설명 풍선(마우스 올리기), 마우스를 구석으로 가져갔을 때 도구 막대가 나타나는 것(코드로만 넣음. 숨은 쇼에서는 마우스 움직임을 흉내 내지 않았다), PowerPoint를 닫을 때 저장을 묻는 대화 상자(저장 자체는 확인), 사용자가 Esc 로 쇼를 끝냈을 때의 그림 갱신(시험은 프로그램으로 쇼를 끝냈다), 웹 버전 안에서의 고치기·보관(PowerPoint에서 고친 것이 웹 버전에 나오는 것만 확인), 테마 12종의 쇼 실행(그림으로만 확인. 그중 `material`·`carbon-dark`·`primer-dark` 는 위 6장의 사정으로 다른 폴더의 사본으로 그렸다), 발표자 도구 두 화면, 배율이 다른 두 모니터, 32비트 Office, Office 2013~2021/Microsoft 365, Windows 10, 다른 보안 정책의 PC, Edge가 정책으로 막힌 PC.
자동 변환은 위 두 장과 같은 흔한 배치에서 확인한 것이다. 남의 HTML은 저마다 다르므로 비교 그림을 보는 단계를 건너뛰지 않는다.

## 9. 도형 엔진 (3.5)

쓰는 법과 설명(JSON) 형식은 `shapes.md`. 여기는 고칠 때 알아야 할 것이다.

**조각 셋.**
- `assets\kit\kit-shapes.js` — 페이지 읽기(`window.PHShapes`). 살아 있는 페이지를 브라우저가 배치한 그대로 요소의 목록으로 적는다: `plan()`(어떤 페이지 그림이 필요한지), `bare(mode)`(글자를 뺀 화면 / 배경만 / 표시한 요소의 속을 뺀 화면), `walk(options)`(설명), `screens()` · `scroll(i)`(긴 페이지), `bars(false)`(스크롤 막대 숨김), `send()`(쇼 중에 보내기).
  ASCII 만, 새 문법 없이 쓴다(기존 엔진에서 불러도 페이지가 멈추지 않아야 한다).
- `scripts\vba\modShapes.bas` — 엔진. 제 JSON 읽기(객체·목록이 `Collection` 이 된다. 참조 없음), `InlineHtml_Shapes`(매크로 입구), `ShapesDraw`(한 설명을 한 슬라이드에), `DrawBox` · `DrawText` · `DrawPicture` · `PagePiece` · `DrawLine` · `DrawTable`, `InlineHtml_ShapesInfo`(그린 것을 글로).
- `scripts\vba\modInline.bas` 의 "shapes" 부분 — `InlineHtml_PageShapes`(변환기가 부른다: 페이지에서 `walk` 를 돌려 받은 설명을 다른 프레젠테이션에 그린다), `PageAddShapes`(페이지가 보낸 `"shapes"` 메시지), `OverText`(영역 위 도형의 그림).

**`html2shapes.ps1` 의 흐름.** ① `html2ppt.ps1 -NoTest -KeepHidden` 으로 페이지를 버릴 `.pptm` 에 담는다(최신 엔진, Mac 블록 없음). ② 자식 `lib\shapes_run.ps1` 이 숨은 PowerPoint 에서 그 덱의 쇼를 돌린다(덱에 태그 `HtmlOver = "0"`). 장마다: 살아날 때까지 기다림 → 스크롤 막대 숨김 → `plan()` → 필요한 페이지 그림을 `InlineHtml_Snap` 으로 찍음(글자 뺀 것, 배경만, 속을 뺀 것, 그대로) → `InlineHtml_PageShapes` → 결과 슬라이드를 PNG 로. ③ 저장.
`-Spec` 은 브라우저 없이, 실행부만 든 빈 `.pptm` 을 열어 `InlineHtml_Shapes` 를 부른다. 환경 변수 `PPTHTML_SHAPES_DUMP=1` 이면 `shots` 폴더에 읽은 설명(`spec_slide_NN.json`)과 그려진 도형 목록(`info_slide_NN.txt`)이 남는다.

**쇼 중 추가.** 페이지의 `pptHtml.addShapes` 는 `"shapes"` 메시지를 보내고(`assets\harness-tail-wv.txt`), `InlineWvMsg` 가 `PageAddShapes` 를 불러 그린 뒤 결과를 `"shapes:…"` 로 돌려준다(하네스가 `pptshapes` 이벤트로 바꾼다). 페이지가 쓴 설명은 파일 경로를 줄 수 없고(`allowFiles = False`) 요소 800개·쇼당 300번·새 슬라이드 60장까지다. 다른 세 하네스의 `addShapes` 는 `false` 만 돌려준다.

**영역 위의 도형.** `StartView` 가 페이지 문서를 쓸 때 `OverText(n)` 이 그 슬라이드에서 `htmlArea` 보다 위에 있고 영역과 겹치는 도형을 그림 한 장으로 내보내 페이지 파일 폴더에 두고, `window.__ihOver = "파일|left|top|width|height"`(영역 대비 퍼센트)를 문서 머리에 넣는다. 하네스의 `over()` 가 `#ihOver`(`position: fixed`, `pointer-events: none`, `data-noshape`)에 그 그림을 띄운다. `addShapes` 뒤에는 `"over:…"` 메시지로 새 그림을 보낸다.
`ShapeRange.Export`(숨은 멤버, 2 = PNG)는 도형들의 합친 범위를 윤곽선·그림자·광선까지 넣어 내보내고 둘레는 투명하다. 그 범위는 도형의 값만으로는 알 수 없으므로, 어림한 범위를 덮는 **보이지 않는 상자**(채우기·선 없음)를 잠깐 더해 함께 내보낸다: 그림 = 그 상자다. 그림이 상자보다 크게 나오면(어림이 모자람) 상자를 크게 잡아 한 번 더 한다. 화소는 `ScaleWidth ÷ 슬라이드 폭 × 4/3` px/pt. 끝나면 상자를 지우고 `Saved` 를 되돌린다(3094 × 1974 px 에 0.14초).
쇼 뒤에 고친 장의 정지 그림을 다시 찍을 때는 이 그림을 넣지 않는다(도형이 슬라이드에 그대로 있으므로).

**실측해서 엔진에 넣은 것** (PowerPoint 16.0.17932 64비트. 다시 재지 않아도 된다):
- 슬라이드 960 × 540pt = 캔버스 1280 × 720px(0.75pt/px). 숨은 쇼의 `devicePixelRatio` 는 3.
- 그러데이션 각도는 PowerPoint 에서 "오른쪽으로"가 0 이고 도형과 함께 늘어난다 → `Atan2(sin·h, cos·w)`. 두 색만 주면 가운데가 브라우저보다 밝다 → 1/4 · 1/2 · 3/4 에 섞은 색을 넣는다.
- 그림에는 투명도가 없다(`PictureFormat.Transparency` 없음) → 그림으로 채운 사각형. `AddPicture` 는 큰 그림을 슬라이드에 맞춰 줄이는데 자르기 값은 원래 크기 기준이다 → 먼저 `ScaleHeight 1, msoTrue`.
- 글줄: 한 줄의 칸 = 1.2 × 크기, 기준선 = 줄 위 + 크기 × 0.81(Consolas 0.786). 줄 간격을 주면 크기보다 클 때 가운데, 작을 때 아래에 선다.
- 한국어로 표시된 조각 안의 따옴표·줄표는 동아시아 글꼴로 그려진다 → 한글·한자가 없는 조각은 영어로 표시하고, 한국어 조각 안의 문장부호는 따로 나눈다.
- 브라우저의 굵기별 글꼴(Segoe UI Semibold 등)은 PowerPoint 에서 별개의 글꼴 이름이다. 글꼴 "미설치" 판정은 그 글꼴의 영어·한글 이름을 모두 본다.
- WebView2 의 화면 그림은 모니터의 색 프로파일로 바뀐다 → 숨은 PowerPoint 에서는 `--force-color-profile=srgb` 로 띄운다(`modWv2.bas`).
- 실행부는 페이지의 내용 폭을 캔버스 폭에 맞춰 확대율을 고친다. 스크롤 막대가 생기면 창이 1287 × 724 가 된다 → 읽는 동안 막대를 숨긴다.
- PowerPoint 는 **도형의 가장자리를 화소에 맞추고 그림은 부드럽게 줄인다.** 페이지 그림 조각이 이웃 도형을 한 번 더 그리면 반 화소 어긋나 보인다 → 조각은 그 요소의 상자만 자르고, 둥근 모서리와 그림자는 PowerPoint 의 것으로 준다.
- Chrome 의 글머리는 화면 화소로 그린다: 지름 = floor((floor(round(ascent × dpr) × 2/3) + 1) / 2) 화소.
- VBA: `And` 는 양쪽을 다 계산한다(조건은 겹친 `If` 로), 프로시저는 처음 불릴 때 컴파일된다(오류가 그때 난다), 한 줄 1,000자 이하.

**고친 뒤에는** `dev\make-vba-asset.ps1` 로 `assets\vbaProject.bin` 을 다시 만들고(`dev\test_portable_pptm.py` 가 원본과 맞는지 본다), 시험 페이지 몇 장을 `html2shapes.ps1` 로 돌려 `shapes_slide_NN.png` 와 `page_slide_NN.png` 를 견준다. 확인한 범위는 `shapes.md` 9장.
