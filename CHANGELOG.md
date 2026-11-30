# 변경 이력

새 판을 낼 때는 `VERSION` 의 숫자를 올리고, 이 파일 맨 위에 `## 새버전 — 날짜` 항목을 더해 main 에 올립니다.
그러면 GitHub Actions(`.github/workflows/release.yml`)가 `v새버전` 릴리스를 만들고, 그 항목을 릴리스 설명으로 씁니다.
같은 판의 릴리스가 이미 있으면 아무것도 하지 않습니다.

무엇이 얼마나 나아졌는지 숫자로 적어 두면 좋습니다. 예: "확인한 PC 1대 → 3대", "예시 페이지 23종 → 30종".

## 3.0.0 — 2026-11-21

첫 공개판입니다.

- 내 내용(글·숫자·표)으로 슬라이드 쇼 안에서 그 자리에서 움직이는 `.pptm` 만들기. 예시 페이지 23종, 순서 묶음 5종.
- 웹 주소·HTML·PPT·그림에서 색·글꼴·모양을 읽어 테마와 `design.md` 만들기. 테마 17종.
- 이미 있는 HTML(React·Vue 빌드 포함)을 슬라이드에 올리기. 원본 PPT 는 바꾸지 않음.
- `.pptx` 를 어디서나 열리는 `.html` 한 파일로 바꾸기.
- 발표 중 도구: 장 건너뛰기, 글자 고치기, 펜, 눌러서 확대.
- 만든 뒤 보이지 않는 PowerPoint 에서 슬라이드 쇼를 돌려 장마다 자동 확인.
- Claude Code, OpenAI Codex, Gemini CLI 에서 설치. Claude Code 는 플러그인으로도 설치(`/plugin marketplace add Krocean/PPHTML-BD`).
