# Mac에서 PPTM 한 파일로 발표하기

받는 사람에게는 **[Workshop-Mac.pptm](../examples/mac/Workshop-Mac.pptm)** 하나만 보낸다. 프로젝트 폴더와 HTML 원본은 제작자에게만 필요하다. 이 예제에는 VBA가 들어 있지 않다.

## 예제 열기

1. 파일을 Mac용 Microsoft PowerPoint 데스크톱 앱에서 열고 **슬라이드 쇼 → 처음부터**를 선택한다.
2. 첫 장에서 **6팀 기준안 보기**를 누른다. 3팀, 28분이던 일정이 6팀, 46분으로 바뀐다. **3팀 기준안 보기**를 누르면 돌아온다. 두 장 모두 일반 PowerPoint 슬라이드와 내부 링크만 사용한다. 이 경로는 오프라인으로 발표할 때도 쓸 수 있다. [Microsoft의 Mac용 동작 단추 안내](https://support.microsoft.com/en-us/powerpoint/add-commands-to-your-presentation-with-action-buttons)
3. **팀 수 직접 조절**을 누르고 세 번째 장의 슬라이더를 움직인다. 1팀은 16분, 8팀은 58분이다. PowerPoint for Mac 16.115에서는 Microsoft 365에 로그인하지 않은 읽기 전용 모드에서도 동작했다(아래 "실제 Mac에서 확인한 것"). Mac에서는 청중용 슬라이드 쇼 창에서 조작한다. Microsoft는 대화형 슬라이드 열람에 수신자의 Copilot 라이선스가 필요하지 않다고 안내한다. [Microsoft의 대화형 슬라이드 지원 범위](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint)
4. 첫 장에서 **워크숍 시뮬레이터 열기**를 누르면 네 번째 장으로 바로 간다. **발표 시간 맞추기**는 배정 시간 안에서 가능한 가장 긴 팀당 발표 시간을 계산한다. 기본 6팀 일정에서는 팀당 5분이 6분으로 늘고 총시간은 66분이 된다. 시간표에서 발표나 휴식 구간을 누르면 시작·종료 시각을 볼 수 있다. **A·B안 비교**에서 현재 설정을 저장하고 두 안을 다시 적용할 수 있다. 저장한 안은 그 페이지가 열려 있는 동안 유지된다. [시뮬레이터 HTML 원본](../examples/mac/workshop-studio.html)

HTML 장이 정지 그림이거나 추가 기능을 불러올 수 없다는 메시지가 나오면 **3팀 기준안으로 돌아가기**를 누르거나 방향키로 앞 장에 돌아간다. 앞의 두 기준안은 Microsoft 365 콘텐츠 로더와 독립적으로 쓸 수 있다. Mac에서 발표자 보기로 조작 중이라면 먼저 청중용 창을 확인한다. [Microsoft의 발표 모드 설명](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint)

**HTML 장을 누른 뒤에는 키보드가 그 페이지로 간다.** 슬라이더를 누른 뒤의 방향키는 슬라이더를 움직이고, 단추를 누른 뒤의 방향키도 슬라이드를 넘기지 않았다(실측). **Esc를 한 번 눌러 PowerPoint로 돌아간 뒤** 방향키나 리모컨으로 넘긴다. 아래 단추 줄(PowerPoint 기본 단추)은 언제나 동작한다. 발표자에게 이것을 알려 준다.

## Mac에서 만들기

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

- **버전을 모르는 여러 사람에게 공유할 때**는 선택 결과를 각각 한 장에 작성한다. 해당 장을 모두 `--static-slide N`으로 지정하고 `--links`로 연결하면 전체 덱을 PowerPoint 기본 기능만으로 발표할 수 있다. 각 단추는 `{"slide": 1, "to": 2, "label": "6팀 기준안 보기"}`처럼 쓰고, 이 항목들을 배열로 저장한다. 장 번호는 1부터 시작한다. [예제 단추 정의](../examples/mac/links.json)
- **계산기·입력 양식처럼 페이지 내부 값이 바뀌는 장**은 기본값인 HTML 장으로 만든다. 글꼴, 이미지, CSS, 일반 JavaScript를 파일에 담을 수 있다. 서버 API, 외부 CDN, 실행 중 모듈을 내려받는 앱은 사전에 데이터를 포함하고 번들을 만들어야 한다. 슬라이드 이동에는 PowerPoint 기본 단추나 방향키를 사용한다.
- **Windows용으로 쓴 페이지도 그대로 넣을 수 있다.** 제작기가 모든 HTML 장에 `pptHtml`을 넣어 준다(`host`는 `"native"`). `pptHtml.next()`·`prev()`·`gotoSlide(n)`은 오류 없이 아무 일도 하지 않고, `pptshow`(와 `pptHtmlOnShow`)는 페이지가 들어온 뒤 한 번 온다(PowerPoint는 문서의 `load`가 끝난 뒤에 페이지를 넣는다). `saveState`로 남긴 값은 localStorage에 남지만 파일에는 저장되지 않는다. 키트의 도구 막대(오른쪽 아래 구석)는 연필·펜만 보인다. 장 고르기는 이 경로에 없고, 고친 내용은 슬라이드 그림이나 파일에 남지 않는다.
- **페이지는 1280×720 그대로 그려지고 슬라이드에 맞춰 축소된다.** Windows 호스트처럼 쓴 그대로의 1280×720 화면을 HTML 영역의 너비에 맞춘다. 이를 위해 제작기가 문서 루트를 1280×720으로 고정하고 `transform: scale()`을 걸며(인라인 `!important`), 스타일 시트와 `style` 속성의 `vw`·`vh`·`vmin`·`vmax`(`svh`·`dvh` 등 포함)를 1280×720 기준 px로 바꾸고, `innerWidth`·`innerHeight`는 1280·720을 돌려준다. **페이지는 Windows에서처럼 1280×720 창 안에 있다고 읽는다.** `@media`의 너비·높이·비율·방향 조건(`<style>`, `media` 속성, `matchMedia`)은 1280×720 기준으로 답한다. 그래서 큰 외부 화면에서도 `min-width: 1450px` 같은 넓은 화면용 배치로 바뀌지 않는다. 마우스 좌표(`clientX` 등), `getBoundingClientRect`, `elementFromPoint`, SVG의 `getScreenCTM`도 1280×720 기준 px다. 그래서 끌기·그리기·구석 감지 코드가 축소된 화면에서도 맞는다. 자바스크립트가 문자열로 넣는 `vw`와 실행 중에 만드는 스타일 시트의 `@media`는 실제 블록 크기를 본다. 끄려면 `--no-fit`.
- **iframe을 쓰지 않는다.** PowerPoint for Mac은 페이지가 iframe을 만들면 그 장 전체를 "Simulated crash due to iframe addition." 한 줄로 바꾼다(실측). 지도·동영상 퍼가기·다른 페이지 끼워 넣기는 이 경로에서 쓸 수 없다.
- **PowerPoint가 넣는 스타일은 끈다.** PowerPoint는 문서에 `.html-style`(html을 `width: min-content; height: fit-content; overflow: hidden`), `.no-body-styles`(body를 `display: block; width/height: fit-content`), `:root { color-scheme: light dark }`를 넣는다(실측). 그대로 두면 body 그리드·플렉스 배치가 무너지고 Mac이 다크 모드일 때 기본 색이 바뀐다. 제작기의 축소 코드가 이 스타일 시트를 꺼서 페이지가 쓴 그대로 그려진다. 예전에 쓰던 `html.html-style { width: 100% !important }` 같은 보정은 필요 없다.
- **문서는 호환(quirks) 모드로 돈다.** 페이지에 `<!doctype html>`이 있어도 PowerPoint가 넣는 문서는 `BackCompat`이었다(실측). 표의 글꼴 상속, 인라인 그림의 줄 높이처럼 호환 모드에서 달라지는 세부가 있으니, 표가 많은 장은 미리보기와 비교한다.
- **제작 전에 페이지를 검사한다.** Chrome이나 Edge가 있으면 각 장을 콘텐츠 블록과 같은 조건(옆에 파일도 네트워크도 없음)으로 불러 본다. 스크립트 오류, 불러오지 못한 요소, 실행 중의 `fetch`·`XMLHttpRequest`, 1.8초 안에 끝나지 않는 로딩이 있으면 `ERROR` 줄을 쓰고 아무 파일도 만들지 않는다(종료 코드 2). 검사를 건너뛰려면 `--no-check`.
- **글꼴.** 페이지의 글꼴 목록에 스킬의 글꼴 묶음(`assets/fonts`: Pretendard, Noto Sans KR, Noto Serif KR, IBM Plex Sans KR, Inter, Geist, Roboto, Open Sans)이 있으면 그 파일을 페이지 안에 넣는다. 목록을 앞에서부터 읽어 한글이 있는 글꼴에서 멈춘다(Windows 제작기와 같은 규칙). Windows 제작기처럼 페이지에 쓰인 글자만 남기지는 못하므로 한글 글꼴 하나에 0.5~2.7 MB가 늘고 장마다 따로 들어간다(`Slide N: font pack embedded` 줄에 크기가 나온다). 묶음에 없고 Mac에 기본으로 없는 글꼴은 `note: shown only where installed` 로 알린다. 넣지 않으려면 `--fonts off`. 큰 장이 대화형 콘텐츠에서 열리지 않으면 먼저 이것으로 확인한다.
- **미리보기**는 로컬 Chrome 또는 Edge가 1280×720 레이아웃을 3배 픽셀 밀도로 그린 3840×2160 PNG다. 별도 그림을 쓰려면 장마다 `--preview 표지.png --preview 계산기.png`처럼 순서대로 16:9 PNG를 준다. 브라우저 렌더링을 사용할 수 없으면 제작기가 본문을 바탕으로 간략한 텍스트 미리보기를 만들고 알린다.

## Windows에서 기존 발표에 추가하기

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\html2ppt.ps1 -Job C:\work\job.json -Portable
```

job에 `"portable": true`를 넣어도 된다. 기존 슬라이드와 지정한 HTML 영역의 위치를 유지하며, 제작 시에만 Python이 추가로 필요하다. 새로 배치한 HTML 영역에는 Windows VBA 호스트를 넣지 않는다. `-Web`과 `-Share`는 별도 웹 버전 또는 공유 묶음이 필요할 때 선택한다. [job 파일 옵션](job-file.md)

## 지원 범위와 검증

PowerPoint 기본 단추와 결과 슬라이드는 공개 문서에 나온 표준 기능이다. HTML 장은 Microsoft 365의 내장 대화형 콘텐츠를 이용한다. Microsoft가 안내하는 작성 도구는 Copilot이며, 이 스킬의 자동 작성기는 공개된 실제 PowerPoint 예제에서 확인한 패키지 형식을 쓴다. 이 경로는 실험적이다. HTML과 미리보기는 파일 안에 있지만 특정 Office 빌드, 조직 설정, 최초 오프라인 실행에서 Microsoft 콘텐츠 로더의 사용 가능 여부는 별개다. [Microsoft 지원 문서](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint) · [원본 발표의 작성자와 예제](https://flowaltdelete.ca/2026/09/09/powerpoint-interactive-slides-skill-first-look/)

### 실제 Mac에서 확인한 것 (2026-11-30)

GitHub의 macOS 러너(macOS 26.7, Apple Silicon, 1024×768 화면)에 PowerPoint for Mac 16.115.1을 설치하고 **Microsoft 365에 로그인하지 않은 채** 확인했다. 첫 실행의 구매 안내에서 **Skip to read-only mode → Continue to read-only mode**, 개인정보 안내에서 **No, don't send optional data**를 고르면 읽기 전용 모드로 열린다. 같은 실험은 `dev/mac-lab`(브랜치 `mac-lab`에 push하면 돈다)에 있다.

- 덱이 복구 메시지 없이 열리고, `.ppsm`으로 바꾼 사본은 바로 슬라이드 쇼로 열린다.
- 기본 단추: 첫 장의 **6팀 기준안 보기**가 둘째 장(46분)으로, 셋째 장의 **워크숍 시뮬레이터 열기**가 넷째 장으로 넘어갔다.
- HTML 장은 로그인 없이도 살아서 돌았다. 엔진은 WebKit 605.1.15, 주소는 `osf://fa000000210.resources.office.net`, localStorage는 쓸 수 있고 쿠키는 쓸 수 없다.
- 실제 마우스 입력으로: 계산기 슬라이더를 끝으로 → **8팀 · 58분**, 시뮬레이터의 **발표 시간 맞추기** → **66분 · 10:36 종료 · 4분 여유**, **A·B안 비교** 탭 전환, 단추 누르기와 글자 입력.
- 1280×720으로 쓴 장이 956×538로 보이는 HTML 영역에 잘림 없이 들어갔다(축소 0.7555). 스킬의 빈 페이지 템플릿(키트, body 그리드)도 쓴 대로 가운데에 그려졌다.
- 확인하지 못한 것: Microsoft 365에 로그인한 Mac, Retina 화면, 발표자 보기, 실제 사람의 트랙패드·리모컨, 오프라인 첫 실행. 키트의 발표 도구 막대는 나타나지 않았다.

이전 기록: 이 예제의 이전 빌드(무대 축소 이전)를 Windows PowerPoint 16.0 빌드 20625에서 매크로를 차단한 채 열어 **발표 시간 맞추기**로 60분 → 66분을 확인했다. 지금 빌드는 Windows PowerPoint에서 다시 확인하지 않았다. PPTM에서 꺼낸 HTML은 네트워크를 막은 Chromium과 WebKit에서 1280×720과 실측 창 크기(967×742)로 자동 검사한다(`dev/mac-lab/engine-check.mjs`).

Mac에서 직접 확인할 때는 넷째 장의 **발표 시간 맞추기**를 눌러 **66분 · 10:36 종료 · 4분 여유**가 되는지 보고, 결과를 저장소의 "Mac 실행 결과" 이슈로 알려 주면 좋다.
