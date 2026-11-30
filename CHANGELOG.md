# 변경 이력

새 판을 낼 때는 `VERSION` 의 숫자를 올리고, 이 파일 맨 위에 `## 새버전 — 날짜` 항목을 더해 main 에 올립니다.
그러면 GitHub Actions(`.github/workflows/release.yml`)가 `v새버전` 릴리스를 만들고, 그 항목을 릴리스 설명으로 씁니다.
같은 판의 릴리스가 이미 있으면 아무것도 하지 않습니다.

무엇이 얼마나 나아졌는지 숫자로 적어 두면 좋습니다. 예: "확인한 PC 1대 → 3대", "예시 페이지 23종 → 30종".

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
