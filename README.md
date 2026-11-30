# PPHTML-BD — PowerPoint 안에서 움직이는 HTML

**Windows에서 만들든 Mac에서 만들든 `.pptm` 한 파일이 Windows와 Mac에서 같은 화면으로 움직입니다.** 모든 HTML 장에 Windows 실행부(VBA + Edge)와 Mac·Microsoft 365용 대화형 콘텐츠가 함께 들어갑니다. 받는 사람에게는 `.pptm` 하나만 보내세요.

**[워크숍 예제 열기](examples/mac/Workshop-Mac.pptm)** · [Windows·Mac 호환과 지원 범위](references/mac-powerpoint.md)

PowerPoint에서 **슬라이드 쇼 → 처음부터 → 워크숍 시뮬레이터 열기**를 선택하세요. 팀 수, 팀별 발표·질의응답 시간, 휴식 간격을 바꾸면 종료 시각과 시간표가 함께 바뀝니다. 두 운영안을 저장해 비교할 수도 있습니다. Mac에서는 HTML 장을 누른 뒤 **Esc**를 한 번 눌러야 방향키로 다음 장에 넘어갑니다. Mac에서 `.pptm`을 열면 매크로 질문이 한 번 나오는데, 어느 쪽을 눌러도 HTML 장은 움직입니다(모르면 **Disable Macros**).

실제 PowerPoint for Mac 16.115(Microsoft 365 로그인 없이 읽기 전용 모드)와 Windows PowerPoint 16.0.20625에서 확인했습니다. Windows에서 만든 파일이 Mac에서, Mac에서 만든 파일이 Windows에서 HTML 장째로 움직입니다. 로그인한 Mac과 Retina 화면은 아직 확인하지 못했습니다. [검증 내용](references/mac-powerpoint.md#실제-mac에서-확인한-것-2026-11-30)

**PowerPoint 슬라이드 위에서, 요즘 웹 페이지가 그대로 돌아가게 만드는 오픈소스입니다.**
스크롤, 애니메이션, 유리 효과, 3D, 캔버스, 입력 양식, 화면 전환 — 브라우저에서 되는 것이 슬라이드 쇼 안에서도 됩니다.
AI(Claude, GPT, Gemini)에게 "이 내용을 눌러 볼 수 있는 발표 자료로 만들어 줘"라고 말하면, 예쁘고 살아 있는 `.pptm` 이 나옵니다.

> 누구나 PowerPoint 를 AI 로 쉽게, 예쁘게 쓸 수 있도록. 함께 키워 가는 프로젝트입니다.

## 기능

### 1. 내 내용으로 눌러 보는 PPT 만들기
- 글·숫자·표를 웹 페이지로 만들어, 슬라이드 쇼 안에서 그 자리에서 움직이는 `.pptm` 을 만듭니다(`new-deck.ps1` → `html2ppt.ps1`).
- 브라우저에서 되는 것은 거의 다 됩니다: 스크롤, 애니메이션, 유리 효과, 3D, 캔버스·WebGL, 입력창, 화면 전환, 외부 라이브러리.
- 서버·팝업·별도 창 없이 파일 하나. 글꼴도 파일 안에 넣어서 받는 PC 에 글꼴이 없어도 모양이 같습니다.
- 출발점으로 쓸 예시 페이지 23종(표지, KPI, 가격표, 타임라인, 투표 등)과 순서 묶음 5종(투자 피칭, 분기 보고, 제품 발표, 업무 보고, 회의)이 들어 있습니다. 모습은 [assets/templates/gallery.png](assets/templates/gallery.png).

### 2. 디자인 따라 하기
- 웹 주소·HTML·PPT·그림을 주면 색·글꼴·모양을 읽어 테마와 `design.md` 로 만듭니다(`get-style.ps1`).
- `design.md` 같은 디자인 규칙 문서대로 만들거나, 값 몇 개로 테마를 새로 만듭니다(`new-theme.ps1`).
- 바로 쓸 수 있는 테마 17종(cobalt, paper, ink, midnight, seoul 등). 모습은 [assets/kit/themes.png](assets/kit/themes.png).

### 3. 이미 있는 HTML 올리기
- 완성된 HTML 을 슬라이드 한 장씩 쓴 그대로 올립니다. React·Vue 빌드 결과물도 됩니다.
- 기존 PPT 의 맨 뒤나 정해진 자리("3번 슬라이드 아래쪽 절반" 등)에 넣을 수 있습니다. 원본 PPT 는 바뀌지 않습니다.

### 4. PPT 를 웹 페이지로 바꾸기
- `.pptx` 를 어디서나 열리는 `.html` 한 파일로 바꿉니다(`ppt2html.ps1`).
- ←/→·클릭·스와이프로 넘기기, 목록(G), 발표자 메모(N), 전체 화면(F), 인쇄.

### 5. 발표 중 도구
- 도구 막대는 화면 오른쪽 아래 구석에 마우스를 가져가면 나타납니다.
- 쪽 번호를 길게 누르면 모든 장의 작은 그림이 떠서 원하는 장으로 건너뜁니다.
- 연필로 글자를 고치고 옮깁니다. 쇼가 끝나면 슬라이드 그림에도 반영됩니다.
- 펜으로 그리기, 눌러서 확대하기. 투표처럼 고른 값은 파일 안에 남습니다.

### 6. 자동 확인
- 만든 뒤 화면에 보이지 않는 PowerPoint 에서 진짜 슬라이드 쇼를 돌려, 장마다 오류 없이 움직이는지 확인하고 그림과 문제 목록을 보여 줍니다.
- 페이지 하나만 몇 초 만에 확인하는 기능도 있습니다(`check-html.ps1`, PowerPoint 불필요).

### 7. 공유와 점검
- `.pptm` + 웹 버전 + "먼저 읽어주세요" 안내를 공유 폴더와 zip 으로 묶습니다.
- 이 PC 에서 쓸 수 있는지 점검합니다(`doctor.ps1`). 스킬을 zip 으로 묶어 다른 사람에게 줄 수 있습니다(`pack.ps1`).

## 어떻게 동작하나요

- 슬라이드 쇼가 시작되면 파일 안의 작은 매크로가 **Microsoft Edge 의 엔진(WebView2)** 을 슬라이드 쇼 창 안, HTML 자리 위에 정확히 띄웁니다. 페이지는 파일 안에 들어 있습니다.
- WebView2 가 없는 PC 에서는 Internet Explorer 11 엔진과 자동 변환한 사본으로 내려가고, 그것도 안 되면 같은 자리의 정지 그림이 보입니다. 파일이 깨지지 않습니다.
- 같은 HTML 자리에 페이지를 Microsoft 365 **대화형 콘텐츠**로도 담습니다. PowerPoint for Mac과 매크로가 막힌 최신 Windows PowerPoint는 이것을 매크로 없이 돌립니다. Windows에서 매크로가 돌면 쇼 동안 이것을 숨겨 페이지가 한 번만 돕니다. Mac에서는 매크로가 아무 일도 하지 않습니다.
- Microsoft 365에서 HTML을 재생할 수 없는 수신자에게도 선택지를 주려면 기본 슬라이드 이동 단추와 결과 장을 함께 만드세요. 브라우저용 단일 HTML도 따로 만들 수 있습니다.

자세한 원리는 [references/how-it-works.md](references/how-it-works.md).

## 필요한 것

- **Mac에서 제작**하려면 Python 3.9 이상이 필요합니다. Python 패키지를 설치할 필요는 없습니다. 예제처럼 PNG 미리보기를 자동 생성하려면 Chrome 또는 Edge를 사용합니다. PNG를 직접 지정할 수도 있습니다. Windows 실행부도 자동으로 들어갑니다.
- **Windows에서 제작**하려면 Windows 10 / 11과 PowerPoint 데스크톱 앱(Microsoft 365 또는 Office 2013 이상)이 필요합니다. 같은 파일을 Mac에서도 움직이게 하려면 **Python 3.9 이상**도 설치해 두세요. 없으면 경고가 나오고 Mac에서는 그림으로 보입니다.
- AI에 제작을 맡기려면 아래 에이전트 중 하나를 사용합니다. 두 제작 경로 모두 터미널에서 직접 실행할 수 있습니다.

| AI | 쓰는 프로그램 |
|---|---|
| Claude | Claude Code (Claude 데스크톱 앱의 Code 탭, 또는 터미널의 `claude`) |
| GPT | OpenAI Codex (Codex 앱, 또는 터미널의 `codex`) |
| Gemini | Gemini CLI (터미널의 `gemini`) |

기존 Windows VBA 제작기는 로컬 PowerPoint와 Windows에 들어 있는 Edge를 사용합니다.

## 설치

Mac에서 **보기만 할 때**는 위의 PPTM 예제를 바로 열면 됩니다. **Mac에서 제작할 때**는 이 저장소를 내려받은 뒤 그 폴더의 터미널에서 다음 명령을 실행하세요. AI 스킬로 설치한다면 Codex·Gemini는 `~/.agents/skills/ppt-html`, Claude Code는 `~/.claude/skills/ppt-html`에 저장소를 둡니다.

```sh
python3 scripts/portable_pptm.py -o 발표.pptm 첫장.html 둘째장.html
```

### Windows 설치

두 방법 중 하나만 하면 됩니다.

### 방법 1. AI 에게 맡기기 (가장 쉬움)

쓰는 AI(Claude Code, Codex, Gemini CLI)를 열고 이렇게 말합니다.

```text
https://github.com/Krocean/PPHTML-BD 이 스킬 설치해 줘
```

### 방법 2. 명령 한 줄

쓰는 AI 에 맞는 줄을 PowerShell 에 붙여 넣습니다(git 이 있어야 합니다). 여러 AI 를 쓰면 해당하는 줄을 모두 실행합니다.

Claude Code:

```powershell
git clone https://github.com/Krocean/PPHTML-BD.git "$env:USERPROFILE\.claude\skills\ppt-html"
```

Codex(GPT) · Gemini CLI (둘 다 이 폴더를 읽습니다):

```powershell
git clone https://github.com/Krocean/PPHTML-BD.git "$env:USERPROFILE\.agents\skills\ppt-html"
```

### 설치 확인

쓰는 AI 를 다시 시작하고 이렇게 말합니다.

```text
ppt-html 스킬로 이 PC 에서 쓸 수 있는지 점검해 줘
```

OK / NOTE / PROBLEM 목록이 나옵니다. PROBLEM 이 있으면 그 내용을 [이슈](https://github.com/Krocean/PPHTML-BD/issues)로 알려 주세요.

### 써 보기

- "이 내용을 PPT 안에서 눌러 볼 수 있는 화면으로 만들어 줘" 라고 말하고, 그 아래에 내용(글·숫자·표)을 붙여 넣습니다.
- "이 사이트(또는 이 PPT) 디자인으로 내 내용을 슬라이드에 올려 줘"
- "이 PPT 를 어디서나 열리는 웹 페이지로 바꿔 줘"

AI 없이 직접 쓸 수도 있습니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\doctor.ps1 -Full
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\new-deck.ps1 -To C:\work\mydeck -Blank 3 -Name "내 발표"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\html2ppt.ps1 -Job C:\work\mydeck\job.json
```

사용법 전체는 [SKILL.md](SKILL.md), 페이지 쓰는 법은 [references/modern-web.md](references/modern-web.md).

### 처음 쓸 때 Star 를 한 번 여쭤봅니다

Windows 제작 경로를 처음 쓸 때 AI가 이 저장소에 Star(★)를 눌러도 되는지 **한 번** 묻습니다.

- "예"라고 하면: [GitHub CLI](https://cli.github.com/)(`gh`)로 로그인돼 있으면 그 계정으로 바로 누르고, 아니면 저장소 페이지를 브라우저로 열어 드립니다(직접 누릅니다).
- "아니요"라고 하면: 그냥 넘어가고 다시 묻지 않습니다. **기능은 똑같습니다.**
- 대답은 이 PC 의 `%LOCALAPPDATA%\ppt-html\star.json` 에 날짜와 함께만 남습니다(어디로도 보내지 않습니다). 지우면 다시 묻습니다.
- 허락 없이 누르는 일은 없습니다. 하는 일은 [scripts/star.ps1](scripts/star.ps1) 에서 그대로 볼 수 있습니다.

## 만든 파일을 열 때

- **Mac**에서는 슬라이드 쇼로 엽니다. HTML 장은 매크로를 허용하지 않아도 움직입니다. 청중에게 보이는 슬라이드 쇼 화면에서 조작합니다.
- **Windows**에서는 처음 열 때 노란 줄의 **[콘텐츠 사용]** 을 누르면 모든 기능(페이지 안의 장 넘기기, 파일에 남는 저장, 장 고르기)이 움직입니다. 매크로가 막혀 있어도 대화형 콘텐츠를 지원하는 Microsoft 365 PowerPoint에서는 HTML 장이 움직입니다. **슬라이드 쇼(F5)** 에서만 움직이고 편집 화면에서는 정지 그림입니다.
- Windows에서 메일로 받은 파일에는 매크로 차단이 적용될 수 있습니다.

## 자주 막히는 곳

| 상황 | 이렇게 해 보세요 |
|---|---|
| Mac에서 만들거나 Mac 사용자에게 보내고 싶어요 | Mac에서는 `python3 scripts/portable_pptm.py -o 발표.pptm 첫장.html 둘째장.html`로 만듭니다. Windows에서는 평소처럼 만들면 됩니다(Python 3.9 이상이 있으면 Mac용이 자동으로 함께 들어갑니다). [Windows·Mac 안내](references/mac-powerpoint.md) |
| 웹 채팅창(claude.ai, ChatGPT, Gemini)에서 안 돼요 | Claude Code, Codex, Gemini CLI 에서만 동작합니다. 위 "필요한 것"을 봐 주세요. |
| AI 가 스킬을 모르는 것 같아요 | `SKILL.md` 가 이 위치에 있는지 봅니다. Claude Code 는 `%USERPROFILE%\.claude\skills\ppt-html\SKILL.md`, Codex·Gemini CLI 는 `%USERPROFILE%\.agents\skills\ppt-html\SKILL.md`. 그다음 그 AI 를 다시 시작합니다. |
| Mac 공유본의 HTML 장이 그림으로만 보여요 | Microsoft 365용 PowerPoint의 청중용 슬라이드 쇼 화면에서 확인하세요. 예제에서는 왼쪽 방향키로 돌아가 기본 단추로 두 기준안을 비교할 수 있습니다. |
| Windows에서 HTML이 안 움직여요 | 슬라이드 쇼인지, 파일의 매크로가 허용됐는지 확인하세요. 조직이 매크로를 막는 PC에서는 대화형 콘텐츠를 지원하는 Microsoft 365 PowerPoint라면 그대로 움직이고(제작 PC에 Python이 있었을 때), 아니면 웹 버전을 쓰세요. |
| 그래도 안 돼요 | [이슈](https://github.com/Krocean/PPHTML-BD/issues) → "PC 실행 결과"에 점검 결과를 붙여 주세요. AI 에게 "ppt-html 스킬로 전체 점검해 줘"라고 하면 나옵니다. 사용자 이름·경로는 지워 주세요. |

## 지금 상태 (정직하게)

- 개발한 PC 한 대(Windows 11, PowerPoint LTSC 2024 64비트, Edge 157)의 숨은 슬라이드 쇼에서 확인했습니다. 다른 PC·다른 Office 버전은 아직 확인하지 못했습니다. `doctor.ps1 -Full` 이 그 PC 에서 직접 시험합니다.
- 실제 모니터에서 사람이 눌러 보는 것, 한글 입력기 조합, 터치, 소리·동영상 재생은 아직 확인 못 했습니다.
- 확인 범위와 한계는 [SKILL.md](SKILL.md) 의 "한계" 와 [references/how-it-works.md](references/how-it-works.md) 끝에 자세히 적어 두었습니다.

다른 PC 에서 돌려 본 결과(되든 안 되든)를 이슈로 알려 주시는 것이 가장 큰 도움입니다.

## 함께 만들기

누구나 코드를 보고, 고쳐서 제안(Pull Request)할 수 있습니다. 제안은 관리자가 확인하고 수락해야 반영됩니다.
[CONTRIBUTING.md](CONTRIBUTING.md) 를 먼저 읽어 주세요.

## 라이선스

[MIT](LICENSE). 함께 들어 있는 글꼴과 빌드 도구는 각자의 공개 라이선스를 따릅니다: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

---

## English (short)

**One .pptm for Windows and Mac.** Whether a deck is built on Windows or on a Mac, every HTML slide carries both the Windows host (a VBA project that hosts Edge WebView2 in the slide show) and the same page as a Microsoft 365 interactive content block. PowerPoint for Mac runs the block (the VBA stays idle there); PowerPoint for Windows runs the host and hides the block during the show. Verified on PowerPoint for Mac 16.115.1 (not signed in) and PowerPoint for Windows 16.0.20625. Building on macOS takes Python 3.9+; building on Windows needs Python 3.9+ for the Mac copy. The content-block packaging is experimental. [Workshop example](examples/mac/Workshop-Mac.pptm) · [Compatibility and verification](references/mac-powerpoint.md)

### Features

1. **Interactive decks from your content** — turns your text, numbers and tables into web pages that run in place during the slide show (`new-deck.ps1` → `html2ppt.ps1`). Scrolling, animation, glass effects, 3D, canvas/WebGL, forms, View Transitions and libraries all work. Fonts are embedded. 23 example pages (cover, KPI, pricing, timeline, poll …) and 5 ready-made sequences (pitch, quarterly review, keynote, report, workshop) to start from.
2. **Design from a reference** — reads colours, fonts and shapes from a web address, HTML, PPT or picture into a theme and a `design.md` (`get-style.ps1`), follows a design rules document, or builds a theme from a few values (`new-theme.ps1`). 17 themes included.
3. **Existing HTML onto slides** — places finished HTML (React/Vue builds included) as is, one page per slide, at the end of an existing deck or in a given area of a given slide. The original deck is never changed.
4. **PPT to a web page** — converts a `.pptx` into one `.html` file that opens anywhere (`ppt2html.ps1`): arrow keys, click or swipe, overview (G), speaker notes (N), full screen (F), print.
5. **Presenter tools** — a toolbar that appears in the bottom-right corner: long-press the page number to jump to any slide, edit text during the show (carried into the slide picture afterwards), pen, click to zoom. Values such as poll results are kept in the file.
6. **Automatic checking** — after building, runs a real slide show in a hidden PowerPoint instance, confirms each slide is live without script errors, and reports pictures and problems. `check-html.ps1` checks a single page in seconds without PowerPoint.
7. **Sharing and diagnostics** — packs the `.pptm`, the web version and a read-me into a share folder and zip; `doctor.ps1` checks whether a PC can run it; `pack.ps1` zips the skill for someone else.

On first use, the assistant asks once whether it may star this repository (`scripts/star.ps1`). It stars only after a clear yes, and everything works the same if you say no.

It is an Agent Skill (`SKILL.md`) for Claude Code (install to `%USERPROFILE%\.claude\skills\ppt-html`), OpenAI Codex and Gemini CLI (both read `%USERPROFILE%\.agents\skills\ppt-html`); web chat apps cannot run it. The PowerShell scripts also work on their own. Docs are in Korean for now; translations are welcome. MIT licensed.
