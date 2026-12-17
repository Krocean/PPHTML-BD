# PPHTML-BD

**한국어** · [English](README-EN.md) · [简体中文](README-ZH.md) · [日本語](README-JA.md)

<h2>PPT 를 HTML 로 바꿔 봐도 영 밤티나서,<br>그냥 HTML 을 PPT 에 쑤셔 넣었습니다.</h2>

<h3>편집은 엄청 쉽게.</h3>

[![release](https://img.shields.io/github/v/release/Krocean/PPHTML-BD?label=release)](https://github.com/Krocean/PPHTML-BD/releases)
[![GitHub stars](https://img.shields.io/github/stars/Krocean/PPHTML-BD?style=flat)](https://github.com/Krocean/PPHTML-BD/stargazers)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757)](#방법-3-claude-code-플러그인)

![PowerPoint 편집 화면에서 슬라이드 쇼를 시작하면 슬라이드마다 웹 페이지가 그 자리에서 움직이는 실제 녹화 화면](assets/demo.gif)

<sub>실제 PowerPoint 슬라이드 쇼를 녹화한 화면입니다. 화면 속 덱은 각 회사와 아무 관계 없는 비공식 디자인 오마주 예시이며, 18개 전부는 [ppt-html-examples](https://github.com/Krocean/ppt-html-examples) 에 있습니다.</sub>

PowerPoint 슬라이드 쇼 안에서 요즘 웹 페이지가 그대로 움직입니다. 스크롤, 애니메이션, 유리 효과, 3D, 캔버스, 입력창까지 브라우저에서 되는 것은 슬라이드 위에서도 됩니다.
AI(Claude Code·Codex·Gemini CLI)에게 "이 내용을 눌러 볼 수 있는 발표 자료로 만들어 줘"라고 말하면 `.pptm` 이 나옵니다.

- ✏️ **편집은 말로**: "3번 장 숫자 바꿔 줘", "이 사이트 느낌으로 바꿔 줘" 하면 AI 가 고칩니다. 발표 중에도 연필로 글자를 바로 고칩니다.
- 🎨 **바로 쓰는 재료**: 예시 페이지 23종, 테마 17종, 순서 묶음 5종(투자 피칭, 분기 보고, 제품 발표, 업무 보고, 회의).
- 📦 **파일만 보내면 끝**: 서버·애드인 없이 `.pptm` 만 보내면 됩니다. 매크로가 막힌 곳을 위해 웹 버전 `.html` 도 같이 나옵니다.
- 🧩 **설치 한 줄**: Claude Code 에서 `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

쓸모 있었다면 GitHub ⭐ 하나 눌러 주세요. 다른 사람이 이 도구를 찾는 데 도움이 됩니다.

**[▶ 브라우저로 바로 보기](https://krocean.github.io/ppt-html-examples/)** · [English](README-EN.md) · [예시 덱 18개](https://github.com/Krocean/ppt-html-examples) · [장르별 예제 덱 100개](https://github.com/Krocean/ppt-html-100-decks) · [설치](#설치) · [변경 이력](CHANGELOG.md) · [동작 원리](references/how-it-works.md) · [써 본 결과 나누기](https://github.com/Krocean/PPHTML-BD/discussions)

> **Windows에서 만들든 Mac에서 만들든 Windows용 `발표.pptm` 과 Mac용 `발표_Mac.pptm` 이 함께 나오고, 두 파일은 같은 화면으로 움직입니다.** Windows용은 매크로 + Edge로, Mac용은 Microsoft 365 대화형 콘텐츠로 HTML 장을 돌립니다. 3.6까지는 둘을 한 파일에 담았는데, 대화형 콘텐츠가 없는 Windows PowerPoint가 그것을 설치되지 않은 추가 기능으로 보고 화면 위에 오류를 띄워서 3.7부터 나눴습니다. Mac에서 `_Mac.pptm`을 열면 매크로 질문이 한 번 나오는데, 어느 쪽을 눌러도 HTML 장은 움직입니다(모르면 **Disable Macros**). HTML 장을 누른 뒤에는 **Esc**를 한 번 누르고 방향키로 넘깁니다. 웹 버전 `.html`은 휴대폰에서도 열립니다. **[Mac용 워크숍 예제](examples/mac/Workshop-Mac.pptm)** · [Windows·Mac 호환과 검증](references/mac-powerpoint.md)

![평범한 슬라이드에서 슬라이드 쇼를 시작하면 슬라이드가 타 들어가며 로켓이 발사되는 실제 녹화 화면](assets/spacex.gif)

<sub>평범한 슬라이드에서 슬라이드 쇼를 시작하면, 슬라이드가 타 들어가고 그 자리에서 로켓이 발사됩니다. PowerPoint 슬라이드 쇼를 그대로 녹화한 화면입니다. SpaceX 와 아무 관계 없는 비공식 디자인 오마주 예시 덱이며 [ppt-html-examples](https://github.com/Krocean/ppt-html-examples) 에서 받을 수 있습니다.</sub>

> **자매 프로젝트: [XLHTML-BD](https://github.com/Krocean/XLHTML-BD)** — 엑셀 시트 위에서 HTML 페이지가 그대로 움직이고 셀과 양방향으로 이어집니다.
>
> **장르별 예제 덱 100개: [ppt-html-100-decks](https://github.com/Krocean/ppt-html-100-decks)** — 사업계획서, 분기 보고, 포트폴리오, 논문 심사, 수업, 모임 진행까지 발표 장르 100가지를 하나씩 만든 예제입니다. [브라우저에서 둘러보고](https://krocean.github.io/ppt-html-100-decks/) 받아 쓰거나, AI에게 "이 저장소에서 내 발표와 비슷한 덱을 참고해서 만들어 줘"라고 하면 됩니다.

## 다른 방법과 무엇이 다른가요

AI 로 발표 자료를 만드는 길은 크게 둘입니다. 브라우저에서 여는 HTML 슬라이드를 만들거나, 도형으로 된 PPTX 를 만들거나. ppt-html 은 그 사이에 있습니다. 파일은 PowerPoint 인데 화면은 웹 페이지입니다.

| | HTML 슬라이드 | 도형으로 만든 PPTX | **ppt-html** |
|---|---|---|---|
| 받는 파일 | `.html` | `.pptx` | `.pptm` 하나 (+ 웹 버전 `.html`) |
| 발표하는 곳 | 브라우저 | PowerPoint | PowerPoint 슬라이드 쇼 |
| 스크롤·입력창·캔버스·WebGL | 됩니다 | PowerPoint 애니메이션·전환까지 | 됩니다 (슬라이드 쇼 안에서) |
| 이미 있는 PPT 덱에 끼워 넣기 | 따로 열어야 합니다 | 됩니다 | 됩니다 (원하는 장, 원하는 자리) |
| PowerPoint 에서 도형으로 직접 고치기 | 안 됩니다 | 됩니다 | HTML 장은 안 됩니다 (AI 에게 말로, 쇼 중에는 연필로). 대신 같은 페이지를 도형으로 바꾼 `.pptx` 를 따로 만들 수 있습니다 |

회사에서 "PPT 파일로 주세요"라는 말을 듣는데 화면은 웹처럼 움직였으면 할 때 맞습니다. 도형을 하나하나 손으로 고쳐야 하는 덱이라면 도형으로 만드는 쪽이 낫습니다.

## 기능

### 1. 내 내용으로 눌러 보는 PPT 만들기
- 글·숫자·표를 웹 페이지로 만들어, 슬라이드 쇼 안에서 그 자리에서 움직이는 `.pptm` 을 만듭니다(`new-deck.ps1` → `html2ppt.ps1`).
- 브라우저에서 되는 것은 거의 다 됩니다: 스크롤, 애니메이션, 유리 효과, 3D, 캔버스·WebGL, 입력창, 화면 전환, 외부 라이브러리.
- 서버·팝업·별도 창 없이 파일 하나. 글꼴도 파일 안에 넣어서 받는 PC 에 글꼴이 없어도 모양이 같습니다.
- 출발점으로 쓸 예시 페이지 23종(표지, KPI, 가격표, 타임라인, 투표 등)과 순서 묶음 5종(투자 피칭, 분기 보고, 제품 발표, 업무 보고, 회의)이 들어 있습니다.

[![예시 페이지 23종: 표지, 목차, 큰 숫자, KPI, 가격표, 타임라인, 비교, 투표 등](assets/templates/gallery.png)](assets/templates/gallery.png)

<sub>들어 있는 예시 페이지 23종. 누르면 크게 보입니다. 전부 슬라이드 쇼 안에서 눌리고 움직입니다.</sub>

### 2. 디자인 따라 하기
- 웹 주소·HTML·PPT·그림을 주면 색·글꼴·모양을 읽어 테마와 `design.md` 로 만듭니다(`get-style.ps1`).
- `design.md` 같은 디자인 규칙 문서대로 만들거나, 값 몇 개로 테마를 새로 만듭니다(`new-theme.ps1`).
- 바로 쓸 수 있는 테마 17종(cobalt, paper, ink, midnight, seoul 등).

[![같은 KPI 페이지에 테마 17종을 입힌 모습](assets/kit/themes.png)](assets/kit/themes.png)

<sub>같은 페이지에 테마 17종을 입힌 모습. "테마를 ink 로 바꿔 줘" 한마디로 바뀝니다.</sub>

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

### 8. HTML 을 고칠 수 있는 PowerPoint 도형으로 (3.5)
- 같은 HTML 페이지를 상자·글상자·그림·선·표로 다시 그린 `.pptx` 를 만듭니다(`html2shapes.ps1`). 매크로가 없고, PowerPoint 에서 글자를 고치고 도형을 옮길 수 있습니다. PowerPoint 에 도형이 없는 효과(유리 효과, 캔버스 등)는 브라우저 그림에서 그 자리만 잘라 넣습니다.
- 이미 있는 덱의 원하는 슬라이드, 원하는 자리에 요소만 넣을 수 있습니다("3번 슬라이드 오른쪽에 카드 세 개"). 원본은 바뀌지 않습니다.
- 쇼 도중에 페이지가 스스로 PowerPoint 도형을 만듭니다(`pptHtml.addShapes`): 투표 결과나 고른 안이 슬라이드로 남습니다.
- 살아 있는 HTML 장 위에 올려 둔 PowerPoint 도형(로고, 쪽 번호, 메모)이 쇼에서도 보입니다.
- 자세한 것: [references/shapes.md](references/shapes.md).

## 어떻게 동작하나요

- 슬라이드 쇼가 시작되면 파일 안의 작은 매크로가 **Microsoft Edge 의 엔진(WebView2)** 을 슬라이드 쇼 창 안, HTML 자리 위에 정확히 띄웁니다. 페이지는 파일 안에 들어 있습니다.
- WebView2 가 없는 PC 에서는 Internet Explorer 11 엔진과 자동 변환한 사본으로 내려가고, 그것도 안 되면 같은 자리의 정지 그림이 보입니다. 파일이 깨지지 않습니다.
- Mac용 파일(`발표_Mac.pptm`)에는 같은 HTML 자리에 페이지를 Microsoft 365 **대화형 콘텐츠**로 담습니다. PowerPoint for Mac과 매크로가 막힌 최신 Microsoft 365 Windows PowerPoint는 이것을 매크로 없이 돌립니다. Windows용 파일(`발표.pptm`)에는 추가 기능이 하나도 들어 있지 않아서 어느 Windows PowerPoint에서나 오류 없이 열립니다.
- Microsoft 365에서 HTML을 재생할 수 없는 수신자에게도 선택지를 주려면 기본 슬라이드 이동 단추와 결과 장을 함께 만드세요. 브라우저용 단일 HTML도 따로 만들 수 있습니다.

자세한 원리는 [references/how-it-works.md](references/how-it-works.md).

### 매크로가 들어 있는데 믿어도 되나요

- 매크로 원본은 [scripts/vba](scripts/vba) 에 글자 그대로 있습니다. 모든 덱에 같은 코드가 들어가고, 하는 일은 [동작 원리](references/how-it-works.md)에 적어 두었습니다.
- 레지스트리·보안 설정·신뢰 위치를 바꾸지 않습니다. 받은 파일의 차단 표식을 대신 풀지도 않습니다.
- 매크로를 켜고 싶지 않으면 안 켜도 됩니다. 슬라이드는 정지 그림으로 보이고, 같이 나오는 웹 버전 `.html` 은 브라우저에서 움직입니다. 최신 Microsoft 365 PowerPoint 라면 `_Mac.pptm` 이 매크로 없이 대화형 콘텐츠로 돕니다.
- 보안 문제를 찾았다면 [SECURITY.md](SECURITY.md) 의 방법으로 알려 주세요.

## 필요한 것

- **Mac에서 제작**하려면 Python 3.9 이상이 필요합니다. Python 패키지를 설치할 필요는 없습니다. Chrome 또는 Edge가 있으면 미리보기 그림을 자동으로 만들고, 만들기 전에 페이지를 불러 스크립트 오류를 검사합니다(없으면 검사를 건너뛰고 알려 줍니다). PNG를 직접 지정할 수도 있습니다. Windows용 파일도 함께 나옵니다.
- **Windows에서 제작**하려면 Windows 10 / 11과 PowerPoint 데스크톱 앱(Microsoft 365 또는 Office 2013 이상)이 필요합니다. Mac용 파일까지 만들려면 **Python 3.9 이상**도 설치해 두세요(PATH의 `py`·`python`, uv가 관리하는 Python, 또는 `PPTHTML_PYTHON` 환경 변수로 지정한 python.exe를 씁니다). 없으면 경고가 나오고 Windows용만 나옵니다. `doctor.ps1`이 Python이 있는지 알려 줍니다.
- AI에 제작을 맡기려면 아래 에이전트 중 하나를 사용합니다. 두 제작 경로 모두 터미널에서 직접 실행할 수 있습니다.

| AI | 쓰는 프로그램 |
|---|---|
| Claude | Claude Code (Claude 데스크톱 앱의 Code 탭, 또는 터미널의 `claude`) |
| GPT | OpenAI Codex (Codex 앱, 또는 터미널의 `codex`) |
| Gemini | Gemini CLI (터미널의 `gemini`) |

기존 Windows VBA 제작기는 로컬 PowerPoint와 Windows에 들어 있는 Edge를 사용합니다.

## 설치

아래 방법 중 하나만 하면 됩니다. Mac은 [Mac에서 만들기](#mac에서-만들기)를 보세요.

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

### 방법 3. Claude Code 플러그인

Claude Code 에 이 한 줄을 입력합니다(Claude Code 2.1.275 이상). 새 판은 플러그인 메뉴(`/plugin`)에서 받습니다.

```text
/plugin install ppt-html --marketplace Krocean/PPHTML-BD
```

더 예전 판이면 두 줄을 차례로 입력합니다.

```text
/plugin marketplace add Krocean/PPHTML-BD
/plugin install ppt-html@ppt-html
```

방법 2 로 `.claude\skills\ppt-html` 에 이미 받아 두었다면 그 폴더는 지우세요. 둘 다 있으면 같은 스킬이 두 번 보입니다.

### 방법 4. skills 명령 (Node.js 22.20 이상)

[skills](https://skills.sh) 명령으로 받습니다. 어느 AI(Claude Code, Codex, Gemini CLI)에 넣을지 물어봅니다.

```powershell
npx skills add Krocean/PPHTML-BD -g
```

### Mac에서 만들기

Mac에서 **보기만 할 때**는 위의 PPTM 예제를 바로 열면 됩니다. **만들 때**는 Python 3.9 이상(macOS에 들어 있는 `/usr/bin/python3`도 됩니다)으로, 이 저장소 폴더의 터미널에서 다음을 실행합니다. AI 스킬로 쓰려면 Codex·Gemini는 `~/.agents/skills/ppt-html`, Claude Code는 `~/.claude/skills/ppt-html`에 저장소를 둡니다. 명령 한 번에 Windows용과 Mac용(`_Mac.pptm`) 두 파일이 나옵니다.

```sh
python3 scripts/portable_pptm.py -o 발표.pptm 첫장.html 둘째장.html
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
- "이 HTML 을 PowerPoint 에서 고칠 수 있는 도형으로 바꿔 줘", "이 덱 3번 슬라이드 오른쪽에 이 표를 넣어 줘"

AI 없이 직접 쓸 수도 있습니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\doctor.ps1 -Full
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\new-deck.ps1 -To C:\work\mydeck -Blank 3 -Name "내 발표"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\html2ppt.ps1 -Job C:\work\mydeck\job.json
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\smooth.ps1 -Job C:\work\mydeck\job.json
```

사용법 전체는 [SKILL.md](SKILL.md), 페이지 쓰는 법은 [references/modern-web.md](references/modern-web.md), 끊기지 않게 쓰는 법은 [references/smooth.md](references/smooth.md).

### 처음 쓸 때 Star 를 한 번 여쭤봅니다

처음 무언가를 만들어 달라고 하면 AI가 시작하기 전에 이 저장소에 Star(★)를 눌러도 되는지 **한 번** 묻습니다. Windows 에서 만들든 Mac 에서 만들든, PPT 만들기 · HTML 올리기 · 변환 어느 것이든 같습니다.

- "예"라고 하면: [GitHub CLI](https://cli.github.com/)(`gh`)로 로그인돼 있으면 그 계정으로 바로 누르고, 아니면 저장소 페이지를 브라우저로 열어 드립니다(직접 누릅니다).
- "아니요"라고 하면: 그냥 넘어가고 다시 묻지 않습니다. **기능은 똑같습니다.**
- 대답은 이 기기에만 날짜와 함께 남습니다(어디로도 보내지 않습니다). Windows 는 `%LOCALAPPDATA%\ppt-html\star.json`, Mac 은 `~/Library/Application Support/ppt-html/star.json` 입니다. 지우면 다시 묻습니다.
- 허락 없이 누르는 일은 없습니다. 하는 일은 [scripts/star.ps1](scripts/star.ps1)(Windows)과 [scripts/star.py](scripts/star.py)(Mac 등)에서 그대로 볼 수 있습니다.

## 만든 파일을 열 때

- **Mac**에서는 `발표_Mac.pptm` 을 슬라이드 쇼로 엽니다. HTML 장은 매크로를 허용하지 않아도 움직입니다. 청중에게 보이는 슬라이드 쇼 화면에서 조작합니다.
- **Windows**에서는 `발표.pptm` 을 열고, 처음 열 때 노란 줄의 **[콘텐츠 사용]** 을 누르면 모든 기능(페이지 안의 장 넘기기, 파일에 남는 저장, 장 고르기)이 움직입니다. **슬라이드 쇼(F5)** 에서만 움직이고 편집 화면에서는 정지 그림입니다.
- Windows에서 메일로 받은 파일에는 매크로 차단이 적용될 수 있습니다.

## 자주 막히는 곳

| 상황 | 이렇게 해 보세요 |
|---|---|
| Mac에서 만들거나 Mac 사용자에게 보내고 싶어요 | Mac에서는 `python3 scripts/portable_pptm.py -o 발표.pptm 첫장.html 둘째장.html`로 만듭니다. Windows에서는 평소처럼 만들면 됩니다(Python 3.9 이상이 있으면 Mac용 파일도 함께 나옵니다). 어느 쪽에서 만들든 Mac 사용자에게는 `발표_Mac.pptm`을 보냅니다. [Windows·Mac 안내](references/mac-powerpoint.md) |
| 웹 채팅창(claude.ai, ChatGPT, Gemini)에서 안 돼요 | Claude Code, Codex, Gemini CLI 에서만 동작합니다. 위 "필요한 것"을 봐 주세요. |
| AI 가 스킬을 모르는 것 같아요 | `SKILL.md` 가 이 위치에 있는지 봅니다. Claude Code 는 `%USERPROFILE%\.claude\skills\ppt-html\SKILL.md`, Codex·Gemini CLI 는 `%USERPROFILE%\.agents\skills\ppt-html\SKILL.md`(Mac 은 `~/.claude/skills/ppt-html/SKILL.md`, `~/.agents/skills/ppt-html/SKILL.md`). 그다음 그 AI 를 다시 시작합니다. |
| pptm이 Mac에서 그림으로만 보여요 | Windows용 파일을 연 것입니다. 이름 끝이 `_Mac`인 파일을 여세요. 그 파일이 없으면 `python3 scripts/upgrade_pptm.py --in-place 발표.pptm`(Windows: `py -3 scripts\upgrade_pptm.py --in-place 발표.pptm`)을 돌리면 `발표_Mac.pptm`이 옆에 생깁니다. [안내](references/mac-powerpoint.md#예전에-만든-pptm-바꾸기) |
| Mac 공유본의 HTML 장이 그림으로만 보여요 | Microsoft 365용 PowerPoint의 청중용 슬라이드 쇼 화면에서 확인하세요. 예제에서는 왼쪽 방향키로 돌아가 기본 단추로 두 기준안을 비교할 수 있습니다. |
| Windows에서 HTML 자리에 "올바르게 설치되지 않아 이 기능을 시작할 수 없습니다" 같은 오류가 나와요 | 3.6까지 만든 파일이거나 Mac용 파일(`_Mac.pptm`)입니다. 파일에 든 Mac용 대화형 콘텐츠를 그 Windows PowerPoint가 설치되지 않은 추가 기능으로 본 것입니다. `_Mac`이 붙지 않은 파일을 여세요. 예전 파일은 `py -3 scripts\upgrade_pptm.py --in-place 발표.pptm`을 한 번 돌리면 오류 없는 Windows용 파일이 되고, Mac용은 `발표_Mac.pptm`으로 따로 나옵니다. [안내](references/mac-powerpoint.md#예전에-만든-pptm-바꾸기) |
| Windows에서 HTML이 안 움직여요 | 슬라이드 쇼인지, 파일의 매크로가 허용됐는지 확인하세요. 문서 보안(DRM) 프로그램이 있는 회사 PC에서 3.6까지 만든 파일이 정지 그림으로만 보였다면, 예전 실행부가 페이지를 임시 파일로 썼기 때문일 수 있습니다. 3.7부터는 페이지를 파일로 쓰지 않습니다(위의 `upgrade_pptm.py`로 바꾸면 됩니다). 조직이 매크로를 막는 PC에서는 웹 버전을 쓰세요. 최신 Microsoft 365 PowerPoint라면 `_Mac.pptm`도 됩니다. |
| 그래도 안 돼요 | [이슈](https://github.com/Krocean/PPHTML-BD/issues) → "PC 실행 결과"에 점검 결과를 붙여 주세요. AI 에게 "ppt-html 스킬로 전체 점검해 줘"라고 하면 나옵니다. 사용자 이름·경로는 지워 주세요. |

## 자주 묻는 질문

**AI(Claude, GPT, Gemini)에게 PPT 를 만들게 할 수 있나요?**
네. 이 저장소를 스킬로 설치한 뒤([설치](#설치)) Claude Code·Codex·Gemini CLI 에 무슨 발표인지 말하면 됩니다. AI 가 슬라이드를 웹 페이지로 쓰고, `.pptm` 하나로 만들고, 숨은 PowerPoint 에서 실제 슬라이드 쇼를 돌려 모든 장을 확인한 뒤 그림과 함께 알려 줍니다.

**PowerPoint 슬라이드에 움직이는 웹 페이지(HTML)를 넣으려면?**
`html2ppt.ps1` 이 완성된 HTML 을 한 장에 한 페이지씩, 또는 이미 있는 덱의 한 슬라이드 한 자리에 넣습니다. 슬라이드 쇼 중에는 그 자리에서 Microsoft Edge 의 엔진으로 페이지가 그대로 돕니다.

**HTML 을 PowerPoint 에서 고칠 수 있게 바꿀 수 있나요?**
네, 3.5 부터입니다. `html2shapes.ps1` 이 페이지를 상자·글상자·그림·선·표로 다시 그려 매크로 없는 `.pptx` 로 만듭니다.

**PPT 를 웹 페이지로 바꿀 수 있나요?**
네. `ppt2html.ps1` 이 `.pptx` 를 어디서나 열리는 `.html` 하나로 바꿉니다.

**받는 사람은 무엇을 설치해야 하나요?**
아무것도 없습니다. Windows 에서는 `발표.pptm` 을 열고 [콘텐츠 사용]을 누르면 되고, Mac 에서는 `발표_Mac.pptm` 을 열면 매크로 없이 움직입니다. 그 밖의 곳에서는 함께 만들어지는 웹 버전 `.html` 을 브라우저로 엽니다.

**Mac 에서도 되나요?**
네. Windows용 `발표.pptm` 과 Mac용 `발표_Mac.pptm` 이 함께 나오고, 어느 쪽에서든 둘 다 만들 수 있습니다.

**엑셀에서도 되나요?**
자매 프로젝트 [XLHTML-BD](https://github.com/Krocean/XLHTML-BD) 가 엑셀 시트 위에서 HTML 을 그대로 돌리고 셀과 양방향으로 잇습니다.

AI 가 읽기 좋게 줄인 설명은 [llms.txt](llms.txt) 에 있습니다.

## 지금 상태 (정직하게)

- 개발한 PC 한 대(Windows 11, PowerPoint LTSC 2024 64비트, Edge 157)의 숨은 슬라이드 쇼에서 확인했습니다. 다른 PC·다른 Office 버전은 아직 확인하지 못했습니다. `doctor.ps1 -Full` 이 그 PC 에서 직접 시험합니다.
- Mac은 GitHub의 macOS 러너에 설치한 PowerPoint for Mac 16.115.1(Microsoft 365 로그인 없음)에서 실제 마우스·키 입력으로 확인했습니다([실험 기록](references/mac-powerpoint.md#실제-mac에서-확인한-것-2026-11-30)). 실행 중에 파일을 부르는 페이지(`fetch`, 모듈, Worker)는 16.115.2 에서 Windows 에서 만든 덱과 Mac 에서 만든 덱이 Windows 쇼와 같은 값을 내는 것을 확인했습니다(2026-12-08). 로그인한 Mac, Retina 화면, 발표자 보기는 아직입니다.
- 실제 모니터에서 사람이 눌러 보는 것, 한글 입력기 조합, 터치, 소리·동영상 재생은 아직 확인 못 했습니다.
- 매끄러움의 숫자(초당 프레임, 가장 긴 프레임)는 전부 이 PC 의 숨은 슬라이드 쇼(4K, `devicePixelRatio` 3)에서 페이지가 스스로 센 것입니다. 실제 화면에서 사람 눈에 매끄러운지는 재지 못합니다. 빌드에서 평균 55~60 으로 통과한 덱을 본 사용자가 "전부 끊긴다"고 한 것이 `smooth.ps1` 을 만든 이유입니다.
- 도형으로 바꾸기(3.5)는 같은 PC 에서 시험 페이지 네 종류와 쇼 중 추가, HTML 위의 PowerPoint 도형을 숨은 쇼로 확인했습니다. PowerPoint 가 그린 결과와 브라우저 그림의 차이는 255 단계 중 평균 0.9~2.9 였습니다. 옮긴 것이지 같은 것은 아닙니다(글자 폭, 그림자). 확인 범위는 [references/shapes.md](references/shapes.md) 9장.
- 확인 범위와 한계는 [SKILL.md](SKILL.md) 의 "한계" 와 [references/how-it-works.md](references/how-it-works.md) 끝에 자세히 적어 두었습니다.

다른 PC 에서 돌려 본 결과(되든 안 되든)를 이슈로 알려 주시는 것이 가장 큰 도움입니다.

## 함께 만들기

누구나 코드를 보고, 고쳐서 제안(Pull Request)할 수 있습니다. 제안은 관리자가 확인하고 수락해야 반영됩니다.
[CONTRIBUTING.md](CONTRIBUTING.md) 를 먼저 읽어 주세요. 서로 지킬 것은 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) 에 있습니다.

이 스킬로 만든 덱이 있으면 [Discussions](https://github.com/Krocean/PPHTML-BD/discussions) 에 자랑해 주세요. 허락해 주시면 예시 모음에 싣겠습니다.

## 소개된 곳

- [awesome-codex-ppt-skills](https://github.com/zhuyansen/awesome-codex-ppt-skills): PPT 스킬 모음 목록
- [agents.nix](https://github.com/sudosubin/agents.nix): Nix 용 에이전트 스킬 꾸러미

## 라이선스

[MIT](LICENSE). 함께 들어 있는 글꼴과 빌드 도구는 각자의 공개 라이선스를 따릅니다: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

## Star History

<a href="https://star-history.com/#Krocean/PPHTML-BD&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Krocean/PPHTML-BD&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=Krocean/PPHTML-BD&type=Date" />
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=Krocean/PPHTML-BD&type=Date" />
  </picture>
</a>

---

**English**: [README-EN.md](README-EN.md) · **简体中文**: [README-ZH.md](README-ZH.md) · **日本語**: [README-JA.md](README-JA.md)
