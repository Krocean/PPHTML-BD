# 변경 이력

새 판을 낼 때는 `VERSION` 의 숫자를 올리고, 이 파일 맨 위에 `## 새버전 — 날짜` 항목을 더해 main 에 올립니다.
그러면 GitHub Actions(`.github/workflows/release.yml`)가 `v새버전` 릴리스를 만들고, 그 항목을 릴리스 설명으로 씁니다.
같은 판의 릴리스가 이미 있으면 아무것도 하지 않습니다.

무엇이 얼마나 나아졌는지 숫자로 적어 두면 좋습니다. 예: "확인한 PC 1대 → 3대", "예시 페이지 23종 → 30종".

## 3.4.0 — 2026-12-03

**어디서 돌든 같은 `pptshow`·`ppthide`, 그리고 찾기 쉬운 Python.** 두 이벤트가 오는 곳 2곳(최신 엔진, Mac용 블록) → 4곳(기존 엔진, 웹 버전 추가).

- `pptshow`·`ppthide` 이벤트가 기존 엔진(IE11)과 웹 버전(`.html`)에도 옵니다. 지금까지 그 두 곳에는 옛 콜백(`pptHtmlOnShow`·`pptHtmlOnHide`)만 불려서, 문서가 권하는 대로 `addEventListener('pptshow', …)`로 애니메이션을 시작한 페이지가 WebView2 없는 PC와 웹 버전에서는 첫 장면에 멈춰 있었습니다. 옛 콜백은 그대로 불립니다. 이미 만든 `.pptm`은 `upgrade_pptm.py --in-place`로 고치고, 웹 버전(`.html`)은 다시 만듭니다.
- Windows 제작기가 Python을 `PPTHTML_PYTHON` 환경 변수 → PATH의 `py`·`python`·`python3` → uv가 관리하는 Python 순으로 찾습니다. 지금까지는 PATH만 봐서, uv로만 Python을 쓰는 PC에서는 Mac용 블록이 빠진 Windows 전용 파일이 만들어졌습니다. Microsoft Store 설치 안내 파일(가짜 `python.exe`)은 건너뜁니다.
- `doctor.ps1`이 Python이 있는지, 어느 것을 쓸지 알려 줍니다. 없으면 무엇을 하면 되는지 적습니다.
- PowerPoint를 띄우지 못하면 이유를 적고 종료 코드 3으로 멈춥니다. 쇼 시험에서 페이지가 스크립트 오류를 냈으면 마지막 줄이 "오류 없음"이라고 말하지 않습니다.
- Mac용 블록이 든 덱의 공유 묶음 안내문이 "Mac에서는 정지 그림"이라고 적던 것을 고쳤습니다.
- Mac 제작기가 Python 3.9에서도 임시 폴더를 지우지 못한 것 때문에 실패하지 않습니다(3.3.0의 수정은 3.10부터만 들었습니다).
- `SKILL.md`: 맨 앞에서 만드는 기기(Windows / Mac·PowerPoint 없는 기기)를 먼저 가르고, Mac에서도 움직여야 하는 페이지의 규칙, 빌드 보고 읽는 법, 종료 코드별 대처를 실제 동작에 맞췄습니다. `PH.deck()`을 쓰는 장에서는 `saveState` 대신 `PH.keep`을 쓴다는 것도 적었습니다.
- `references/mac-powerpoint.md`: 목차를 넣고 "Mac에서 만들기"를 맨 앞으로 옮겼습니다. 옵션, 출력 줄, 종료 코드 표를 더했습니다. 다른 참고 문서도 실제 동작과 다르던 곳을 고쳤습니다(`area: "marker"`, 한글 `-Name`은 종료 코드 3, 웹 버전의 키, 미리보기 장 수 등).
- `dev/test_docs.py`: 문서가 가리키는 경로·스크립트가 실제로 있는지, `SKILL.md`의 설명 길이(1,024자)와 본문 길이(500줄), 네 하네스가 두 이벤트를 보내는지, PowerShell·VBA 원본이 ASCII인지를 GitHub Actions에서 검사합니다. Python 테스트 3개 파일 → 4개 파일.
- 확인: Windows 11, PowerPoint 16.0.17932, Edge 158에서 이벤트만 듣는 2장짜리 덱을 실제 숨은 쇼로 돌렸습니다. 최신 엔진, 기존 엔진, 웹 버전 모두에서 `pptshow`가 왔고 2/2 LIVE, 종료 코드 0. uv의 Python 3.13만 있는 PC에서 Mac용 블록 2개가 들어갔습니다. Python 테스트 34개 중 29개 통과, 브라우저가 필요한 5개는 이 PC에서 건너뜀(실패 0). Mac 쪽 동작은 이번에 실제 Mac에서 다시 돌려 보지 않았습니다(페이지 하네스 중 Mac용 블록의 것은 바꾸지 않았습니다).

## 3.3.1 — 2026-12-01

**Windows에서 Mac용 블록이 쇼를 느리게 하던 문제.** 편집 화면 블록의 Office 웹 구성요소 CPU가 코어 절반가량 → 0(3초 뒤). 숨은 쇼 시험에서 쓴 CPU는 70~82초 → 5초.

- Windows PowerPoint(16.0.20625)는 편집 화면에서도 Mac용 대화형 블록을 실제로 돌립니다. 한 번 그린 블록은 다른 장으로 가도, 실행부가 쇼 동안 숨겨도, 쇼가 끝나도 파일을 닫을 때까지 초당 60번 그립니다. 그 부하로 실행부의 페이지가 쇼에서 20~100초 늦게 떠, 블록이 든 덱의 숨은 쇼 시험이 8장 중 3~4장만 LIVE로 끝나곤 했습니다(블록 없이 만든 덱은 통과).
- 이제 블록은 Windows PowerPoint 안에서 화면보다 작게(편집 화면에) 그려져 있으면 나타난 지 3초 뒤 쉽니다. 페이지에 `ppthide`가 가고, CSS 애니메이션과 영상·소리가 멈춥니다. 마우스나 키가 닿으면 `pptshow`와 함께 다시 돕니다. 화면을 채운 블록(매크로를 막은 쇼)과 Mac·웹의 블록은 그대로입니다.
- PowerPoint의 블록 로더는 `requestAnimationFrame`·`setTimeout`·`setInterval`을 바꿀 수 없게 고정합니다. 그래서 페이지가 직접 돌리는 루프는 `ppthide`에서 멈춰야 합니다(키트와 Windows 실행부의 약속과 같음).
- 이미 만든 덱은 `upgrade_pptm.py --in-place`로 고칩니다.
- 확인: 실제 PowerPoint 16.0.20625의 숨은 쇼 시험에서 삼성 덱 8/8 LIVE 2회(모든 장 3.8초 안), SpaceX 덱 13/13 LIVE(2.1초 안). 원래 덱은 바쁠 때 3/8·4/8(늦은 장 17~68초)였고, 조용할 때는 원래 덱도 8/8이 나옵니다. 차이는 CPU에서 납니다. 매크로를 막은 Windows 쇼에서는 화면을 채운 블록이 계속 돌았습니다(초당 60프레임). Python 테스트 25개(브라우저 시험 포함)가 통과했습니다.

## 3.3.0 — 2026-11-30

**예전 pptm도 양쪽에서, Mac에서도 Windows와 같은 동작.** 공개 예시 덱 18개(133장)를 Windows·Mac 겸용으로 바꿔 다시 올렸습니다.

- `scripts/upgrade_pptm.py`: 3.2 전에 Windows에서 만든 `.pptm`에 Mac용 대화형 장을 넣고, Windows 실행부와 페이지 하네스를 지금 판으로 바꿉니다(`--in-place` 또는 `-o`). 슬라이드·페이지·저장된 값은 그대로 둡니다.
- Mac에서 페이지의 `<html>`·`<body>` 속성이 사라지던 문제를 고쳤습니다. PowerPoint for Mac은 페이지를 자기 문서에 써 넣으면서 `class="ph-free"`·`lang`·`style`을 버립니다. 그래서 자유 페이지에 키트의 흰 배경이 덮였습니다(HYBE 첫 장이 흰 화면). 이제 축소 코드가 이 속성을 되살립니다.
- Mac에서 `DOMContentLoaded`·`load`가 오지 않던 문제를 고쳤습니다. PowerPoint는 문서 로딩이 끝난 뒤 페이지를 넣기 때문에 이 이벤트에서 애니메이션을 시작하는 장이 첫 장면에 멈춰 있었습니다. 이제 두 이벤트를 페이지 스크립트 뒤에 한 번 보냅니다.
- `pptshow`는 장이 실제로 보일 때 옵니다. PowerPoint for Mac은 다음 장을 숨긴 채 미리 불러 둡니다.
- 문서를 스크롤하는 장(`window.scrollTo`, 고정 무대 + 긴 여백)이 Mac에서도 Windows처럼 움직입니다. 예시 덱 8개의 스크롤 장에서 클릭이 엉뚱한 곳에 맞던 문제입니다. 루트에 `overflow: auto`를 준 페이지는 휠로도 스크롤됩니다.
- 모달 `<dialog>`(`showModal()`)가 Mac에서도 1280×720 화면 안의 같은 자리·크기로 뜹니다. `::backdrop`, backdrop 클릭, Esc도 같습니다. 예시 덱 6개의 검색·목차 창이 1.3배 크게 뜨던 문제입니다.
- 페이지 안의 다음·이전 단추나 쓰이지 않은 화살표 키를 누르면 Mac에서는 "Esc를 누른 뒤 →로 넘기세요" 안내가 뜹니다.
- 문서를 스크롤하는 장에서 마우스 휠 한 칸은 Windows처럼 부드럽게 넘어가고, 연달아 굴린 칸은 하나로 이어집니다. 구역에 맞춰 붙는 장이 Windows와 같은 자리에 섭니다.
- Mac에서 `pageX`·`pageY`가 1280×720 기준으로 바뀌지 않던 문제를 고쳤습니다. WebKit은 이 값을 다른 곳(UIEvent)에 둡니다.
- 확인: 실제 PowerPoint for Mac 16.115.1에서 예시 133장을 한 장씩 찍어 Windows 쇼 화면과 비교했습니다. 평균 차이가 44.3에서 20.3으로 줄었고, 첫 장면에 멈추거나 흰 화면이던 장 21개가 정상으로 나옵니다. 스크롤 장의 연도 단추, 검색 창 열기·닫기, 자유 페이지의 배경도 실제 클릭으로 확인했습니다.
- 확인: Windows판과 Mac판을 같은 입력으로 나란히 돌려 화면·클릭·키·휠·스크롤을 비교했습니다. PowerPoint for Mac이 페이지를 넣는 방식(문서 속성이 빠지고 load가 오지 않음)도 재현했습니다. Python 테스트 24개(브라우저 시험 포함)가 통과했습니다.
- 바쁜 Windows PC에서 headless 브라우저가 임시 폴더를 늦게 놓아 제작이 `WinError 32`로 실패하던 문제를 고쳤습니다.

## 3.2.0 — 2026-11-30

**Windows와 Mac에서 같은 `.pptm`.** 지원 운영체제 1개(Windows) → 2개(Windows, Mac).

- 어느 쪽에서 만들든 모든 HTML 장에 Windows 실행부(매크로 + Edge)와 같은 페이지의 Microsoft 365 대화형 콘텐츠가 함께 들어갑니다. PowerPoint for Mac은 대화형 콘텐츠를 돌리고(매크로는 Mac에서 아무 일도 하지 않음), Windows는 실행부가 쇼 동안 그것을 숨기고 페이지를 띄웁니다.
- Mac에서 만들기: `python3 scripts/portable_pptm.py -o 발표.pptm 첫장.html 둘째장.html`(Python 3.9 이상, 패키지 설치 없음). 만들기 전에 Chrome·Edge로 장마다 스크립트 오류·실행 중 파일 요청·iframe을 검사하고, 스킬 글꼴 묶음을 넣습니다.
- Windows에서 만들 때 Python 3.9 이상이 있으면 Mac용이 자동으로 들어갑니다(`-NoMac`으로 끔). VBA 없는 파일은 `-Portable`.
- Mac에서도 페이지는 1280×720 창 안에 있는 것처럼 그려지고 읽힙니다: 축소, `vw`·`vh`, `@media`·`matchMedia`, 마우스 좌표, `getBoundingClientRect`, `innerWidth`. 그래서 키트의 도구 막대·펜과 끌기·그리기 코드가 Mac에서도 맞습니다.
- 실제 PowerPoint for Mac 16.115.1(GitHub macOS 러너, 로그인 없음)에서 17회 실험: Windows 제작본과 Mac 제작본 모두 계산기 8팀 58분, 시뮬레이터 66분 · 10:36 · 4분 여유. 매크로를 모두 끄거나 모두 허용해도 같고, 슬라이더 뒤 Esc + 방향키로 다음 장. 실험은 `dev/mac-lab`(브랜치 `mac-lab`).
- Windows PowerPoint 16.0.20625: Mac 제작본이 숨은 슬라이드 쇼 시험에서 Windows 실행부로 두 장 모두 LIVE. Windows에서 고쳐 저장해도 Mac용 부분이 남습니다.
- 한계: Mac의 HTML 장 안에서는 페이지가 장을 넘길 수 없고(`pptHtml.next()`는 아무 일도 하지 않음), `saveState`는 페이지가 열려 있는 동안만 남습니다. iframe은 Mac에서 쓸 수 없습니다. Mac에서 `.pptm`을 열면 매크로 질문이 한 번 나옵니다(어느 쪽이든 동작).
- Python 테스트 CI: macOS 시스템 Python 3.9, macOS·Ubuntu·Windows Python 3.13.

## 3.0.0 — 2026-11-21

첫 공개판입니다.

- 내 내용(글·숫자·표)으로 슬라이드 쇼 안에서 그 자리에서 움직이는 `.pptm` 만들기. 예시 페이지 23종, 순서 묶음 5종.
- 웹 주소·HTML·PPT·그림에서 색·글꼴·모양을 읽어 테마와 `design.md` 만들기. 테마 17종.
- 이미 있는 HTML(React·Vue 빌드 포함)을 슬라이드에 올리기. 원본 PPT 는 바꾸지 않음.
- `.pptx` 를 어디서나 열리는 `.html` 한 파일로 바꾸기.
- 발표 중 도구: 장 건너뛰기, 글자 고치기, 펜, 눌러서 확대.
- 만든 뒤 보이지 않는 PowerPoint 에서 슬라이드 쇼를 돌려 장마다 자동 확인.
- Claude Code, OpenAI Codex, Gemini CLI 에서 설치. Claude Code 는 플러그인으로도 설치(`/plugin marketplace add Krocean/PPHTML-BD`).
