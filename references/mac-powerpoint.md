# Mac에서 PPTM 한 파일로 발표하기

받는 사람에게는 **[Workshop-Mac.pptm](../examples/mac/Workshop-Mac.pptm)** 하나만 보낸다. 프로젝트 폴더와 HTML 원본은 제작자에게만 필요하다. 이 예제에는 VBA가 들어 있지 않다.

## 예제 열기

1. 파일을 Mac용 Microsoft PowerPoint 데스크톱 앱에서 열고 **슬라이드 쇼 → 처음부터**를 선택한다.
2. 첫 장에서 **6팀 기준안 보기**를 누른다. 3팀, 28분이던 일정이 6팀, 46분으로 바뀐다. **3팀 기준안 보기**를 누르면 돌아온다. 두 장 모두 일반 PowerPoint 슬라이드와 내부 링크만 사용한다. 이 경로는 오프라인으로 발표할 때도 쓸 수 있다. [Microsoft의 Mac용 동작 단추 안내](https://support.microsoft.com/en-us/powerpoint/add-commands-to-your-presentation-with-action-buttons)
3. 최신 Microsoft 365용 PowerPoint에서는 **팀 수 직접 조절**을 누르고 세 번째 장의 슬라이더를 움직인다. 1팀은 16분, 8팀은 58분이다. Mac에서는 청중용 슬라이드 쇼 창에서 조작한다. Microsoft는 대화형 슬라이드 열람에 수신자의 Copilot 라이선스가 필요하지 않다고 안내한다. [Microsoft의 대화형 슬라이드 지원 범위](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint)
4. 첫 장에서 **워크숍 시뮬레이터 열기**를 누르면 네 번째 장으로 바로 간다. **발표 시간 맞추기**는 배정 시간 안에서 가능한 가장 긴 팀당 발표 시간을 계산한다. 기본 6팀 일정에서는 팀당 5분이 6분으로 늘고 총시간은 66분이 된다. 시간표에서 발표나 휴식 구간을 누르면 시작·종료 시각을 볼 수 있다. **A·B안 비교**에서 현재 설정을 저장하고 두 안을 다시 적용할 수 있다. 저장한 안은 그 페이지가 열려 있는 동안 유지된다. [시뮬레이터 HTML 원본](../examples/mac/workshop-studio.html)

HTML 장이 정지 그림이거나 추가 기능을 불러올 수 없다는 메시지가 나오면 **3팀 기준안으로 돌아가기**를 누르거나 방향키로 앞 장에 돌아간다. 앞의 두 기준안은 Microsoft 365 콘텐츠 로더와 독립적으로 쓸 수 있다. Mac에서 발표자 보기로 조작 중이라면 먼저 청중용 창을 확인한다. [Microsoft의 발표 모드 설명](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint)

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
- **Windows용으로 쓴 페이지도 그대로 넣을 수 있다.** 제작기가 모든 HTML 장에 `pptHtml`을 넣어 준다(`host`는 `"native"`). `pptHtml.next()`·`prev()`·`gotoSlide(n)`은 오류 없이 아무 일도 하지 않고, `pptshow`(와 `pptHtmlOnShow`)는 페이지를 다 불러온 뒤 한 번 온다. `saveState`로 남긴 값은 그 페이지가 열려 있는 동안만 유지되고 파일에 저장되지 않는다. 키트의 장 고르기·글자 고치기 도구는 이 경로에서 동작하지 않는다.
- **제작 전에 페이지를 검사한다.** Chrome이나 Edge가 있으면 각 장을 콘텐츠 블록과 같은 조건(옆에 파일도 네트워크도 없음)으로 불러 본다. 스크립트 오류, 불러오지 못한 요소, 실행 중의 `fetch`·`XMLHttpRequest`, 1.8초 안에 끝나지 않는 로딩이 있으면 `ERROR` 줄을 쓰고 아무 파일도 만들지 않는다(종료 코드 2). 검사를 건너뛰려면 `--no-check`.
- **글꼴.** 페이지의 글꼴 목록에 스킬의 글꼴 묶음(`assets/fonts`: Pretendard, Noto Sans KR, Noto Serif KR, IBM Plex Sans KR, Inter, Geist, Roboto, Open Sans)이 있으면 그 파일을 페이지 안에 넣는다. 목록을 앞에서부터 읽어 한글이 있는 글꼴에서 멈춘다(Windows 제작기와 같은 규칙). Windows 제작기처럼 페이지에 쓰인 글자만 남기지는 못하므로 한글 글꼴 하나에 0.5~2.7 MB가 늘고 장마다 따로 들어간다(`Slide N: font pack embedded` 줄에 크기가 나온다). 묶음에 없고 Mac에 기본으로 없는 글꼴은 `note: shown only where installed` 로 알린다. 넣지 않으려면 `--fonts off`. 큰 장이 대화형 콘텐츠에서 열리지 않으면 먼저 이것으로 확인한다.
- **화면 폭을 꽉 채우는 HTML**은 PowerPoint가 문서에 지정하는 `fit-content` 너비를 고려한다. 이 예제는 `html.html-style { width: 100% !important; max-width: none !important; margin-inline: 0 !important; }`와 `html.html-style body { width: 100%; }`를 사용한다. 본문과 시간표는 안쪽에서 반응형으로 배치한다.
- **미리보기**는 로컬 Chrome 또는 Edge가 1280×720 레이아웃을 3배 픽셀 밀도로 그린 3840×2160 PNG다. 별도 그림을 쓰려면 장마다 `--preview 표지.png --preview 계산기.png`처럼 순서대로 16:9 PNG를 준다. 브라우저 렌더링을 사용할 수 없으면 제작기가 본문을 바탕으로 간략한 텍스트 미리보기를 만들고 알린다.

## Windows에서 기존 발표에 추가하기

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\html2ppt.ps1 -Job C:\work\job.json -Portable
```

job에 `"portable": true`를 넣어도 된다. 기존 슬라이드와 지정한 HTML 영역의 위치를 유지하며, 제작 시에만 Python이 추가로 필요하다. 새로 배치한 HTML 영역에는 Windows VBA 호스트를 넣지 않는다. `-Web`과 `-Share`는 별도 웹 버전 또는 공유 묶음이 필요할 때 선택한다. [job 파일 옵션](job-file.md)

## 지원 범위와 검증

PowerPoint 기본 단추와 결과 슬라이드는 공개 문서에 나온 표준 기능이다. HTML 장은 Microsoft 365의 내장 대화형 콘텐츠를 이용한다. Microsoft가 안내하는 작성 도구는 Copilot이며, 이 스킬의 자동 작성기는 공개된 실제 PowerPoint 예제에서 확인한 패키지 형식을 쓴다. 이 경로는 실험적이다. HTML과 미리보기는 파일 안에 있지만 특정 Office 빌드, 조직 설정, 최초 오프라인 실행에서 Microsoft 콘텐츠 로더의 사용 가능 여부는 별개다. [Microsoft 지원 문서](https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint) · [원본 발표의 작성자와 예제](https://flowaltdelete.ca/2026/09/09/powerpoint-interactive-slides-skill-first-look/)

네 장짜리 배포 예제를 Windows PowerPoint 16.0 빌드 20625에서 매크로를 차단한 채 열었다. 슬라이드 쇼의 링크로 네 번째 장에 들어가 **발표 시간 맞추기**를 마우스 입력으로 눌렀다. 소요 시간이 60분에서 66분으로, 종료 시각은 10:30에서 10:36으로, 여유는 10분에서 4분으로 바뀌었고 첫 장으로 돌아갈 수 있었다. PPTM에서 추출한 시뮬레이터를 네트워크가 차단된 Chromium과 WebKit에서도 조작해 자정을 넘기는 일정, A·B 저장과 복원을 검증했다.

Mac에서 확인할 때는 네 번째 장의 **발표 시간 맞추기**를 눌러 **66분 · 10:36 종료 · 4분 여유**가 되는지 본다. 이번 검사에 실제 Mac용 PowerPoint는 포함되지 않았다.
