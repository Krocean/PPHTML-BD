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

- 📦 **파일 하나**: 같은 `.pptm` 이 Windows 와 Mac 의 PowerPoint 에서 똑같이 움직입니다. 서버도 설치도 필요 없으니 파일만 보내면 됩니다.
- ⚡ **빠르게**: 한 장은 2초, 열 장은 5초쯤에 만들어집니다(느린 PC 는 두세 배). 다음 장을 미리 그려 두어서 스페이스바를 누르면 바로 넘어갑니다.
- ✏️ **편집은 말로**: "3번 장 숫자 바꿔 줘", "이 사이트 느낌으로 바꿔 줘" 하면 AI 가 고칩니다. 발표 중에도 연필로 글자를 바로 고칩니다.
- 🎨 **바로 쓰는 재료**: 예시 페이지 23종, 테마 17종, 순서 묶음 5종(투자 피칭, 분기 보고, 제품 발표, 업무 보고, 회의).
- 🧩 **설치 한 줄**: Claude Code 에서 `/plugin install ppt-html --marketplace Krocean/PPHTML-BD`

쓸모 있었다면 GitHub ⭐ 하나 눌러 주세요. 다른 사람이 이 도구를 찾는 데 도움이 됩니다.

**[▶ 브라우저로 바로 보기](https://krocean.github.io/ppt-html-examples/)** · [예시 덱 18개](https://github.com/Krocean/ppt-html-examples) · [장르별 예제 덱 100개](https://github.com/Krocean/ppt-html-100-decks) · [설치](#설치) · [변경 이력](CHANGELOG.md) · [동작 원리](references/how-it-works.md) · [써 본 결과 나누기](https://github.com/Krocean/PPHTML-BD/discussions)

![평범한 슬라이드에서 슬라이드 쇼를 시작하면 슬라이드가 타 들어가며 로켓이 발사되는 실제 녹화 화면](assets/spacex.gif)

<sub>평범한 슬라이드에서 슬라이드 쇼를 시작하면, 슬라이드가 타 들어가고 그 자리에서 로켓이 발사됩니다. PowerPoint 슬라이드 쇼를 그대로 녹화한 화면입니다. SpaceX 와 아무 관계 없는 비공식 디자인 오마주 예시 덱이며 [ppt-html-examples](https://github.com/Krocean/ppt-html-examples) 에서 받을 수 있습니다.</sub>

> **자매 프로젝트: [XLHTML-BD](https://github.com/Krocean/XLHTML-BD)** — 엑셀 시트 위에서 HTML 페이지가 그대로 움직이고 셀과 양방향으로 이어집니다.
>
> **장르별 예제 덱 100개: [ppt-html-100-decks](https://github.com/Krocean/ppt-html-100-decks)** — 사업계획서, 분기 보고, 포트폴리오, 논문 심사, 수업, 모임 진행까지 발표 장르 100가지를 하나씩 만든 예제입니다. [브라우저에서 둘러보고](https://krocean.github.io/ppt-html-100-decks/) 받아 쓰거나, AI에게 "이 저장소에서 내 발표와 비슷한 덱을 참고해서 만들어 줘"라고 하면 됩니다.

## 다른 방법과 무엇이 다른가요

| | HTML 슬라이드 | 도형으로 만든 PPTX | **ppt-html** |
|---|---|---|---|
| 받는 파일 | `.html` | `.pptx` | `.pptm` 하나 (원하면 웹 버전 `.html` 도) |
| 발표하는 곳 | 브라우저 | PowerPoint | PowerPoint 슬라이드 쇼 (Windows · Mac) |
| 스크롤·입력창·캔버스·WebGL | 됩니다 | PowerPoint 애니메이션·전환까지 | 됩니다 (슬라이드 쇼 안에서) |
| 이미 있는 PPT 덱에 끼워 넣기 | 따로 열어야 합니다 | 됩니다 | 됩니다 (원하는 장, 원하는 자리) |
| PowerPoint 에서 도형으로 직접 고치기 | 안 됩니다 | 됩니다 | HTML 장은 AI 에게 말로, 쇼 중에는 연필로 고칩니다. 같은 페이지를 도형으로 바꾼 `.pptx` 도 만들 수 있습니다 |

회사에서 "PPT 파일로 주세요"라는 말을 듣는데 화면은 웹처럼 움직였으면 할 때 맞습니다.

## 설치

아래 방법 중 하나만 하면 됩니다.

**방법 1. AI 에게 맡기기 (가장 쉬움)** — 쓰는 AI(Claude Code, Codex, Gemini CLI)를 열고 이렇게 말합니다.

```text
https://github.com/Krocean/PPHTML-BD 이 스킬 설치해 줘
```

**방법 2. git** — Claude Code 는 `.claude`, Codex 와 Gemini CLI 는 `.agents` 폴더에 받습니다. 새 판은 그 폴더에서 `git pull` 하면 됩니다.

```powershell
git clone --depth 1 https://github.com/Krocean/PPHTML-BD.git "$HOME/.claude/skills/ppt-html"
```
```powershell
git clone --depth 1 https://github.com/Krocean/PPHTML-BD.git "$HOME/.agents/skills/ppt-html"
```

### 방법 3. Claude Code 플러그인

Claude Code 2.1.275 이상은 한 줄입니다. 새 판은 플러그인 메뉴(`/plugin`)에서 받습니다.

```text
/plugin install ppt-html --marketplace Krocean/PPHTML-BD
```

더 예전 판은 두 줄을 차례로 넣습니다. 방법 2 로 이미 받아 둔 폴더가 있으면 지우세요(같은 스킬이 두 번 보입니다).

```text
/plugin marketplace add Krocean/PPHTML-BD
/plugin install ppt-html@ppt-html
```

**방법 4. skills 명령** (Node.js 22.20 이상) — `npx skills add Krocean/PPHTML-BD -g`

설치한 뒤 AI 를 다시 시작하고 말하면 됩니다.

- "이 내용을 PPT 안에서 눌러 볼 수 있는 화면으로 만들어 줘" (그 아래에 글·숫자·표를 붙여 넣습니다)
- "이 사이트(또는 이 PPT) 디자인으로 내 내용을 슬라이드에 올려 줘"
- "이 HTML 을 PPT 로 만들어 줘", "이 덱 3번 슬라이드 오른쪽에 이 표를 넣어 줘"
- "이 PPT 를 어디서나 열리는 웹 페이지로 바꿔 줘", "이 HTML 을 고칠 수 있는 도형으로 바꿔 줘"

**필요한 것**: 만들 때는 Chrome 이나 Edge, 그리고 Python 3.9 이상(Windows 에 없으면 스스로 받습니다. 15MB, 관리자 권한 없음). PowerPoint 는 볼 때만 있으면 됩니다. 웹 채팅창(claude.ai, ChatGPT)에서는 되지 않습니다.

처음 한 번, AI 가 이 저장소에 Star 를 눌러도 되는지 묻습니다. 거절해도 기능은 똑같고 다시 묻지 않습니다. 허락 없이 누르는 일은 없습니다([star.py](scripts/star.py)).

## 직접 쓰기

명령은 하나입니다. Windows 는 `scripts\pptm.cmd`, Mac·Linux 는 `python3 scripts/pptm.py`. Windows 에서는 HTML 파일을 `pptm.cmd` 위에 끌어다 놓아도 됩니다.

| 하려는 일 | 명령 |
|---|---|
| HTML 을 PPT 로 | `pptm.cmd 첫장.html 둘째장.html -o 발표.pptm` (폴더를 줘도 됩니다) |
| 새 덱 시작 | `pptm.cmd new 내덱 "왜 지금" "해법" "숫자"` → 페이지를 고치고 → `pptm.cmd 내덱` |
| 기존 PPT 에 넣기 | `pptm.cmd 덱.pptx 첫장.html` |
| 보고, 재기 | `pptm.cmd 내덱 --check --pictures 그림` · `pptm.cmd 내덱 --smooth` |
| 디자인 읽어 오기 | `pptm.cmd style https://example.com --name brand` |
| 웹 버전 · 도형으로 | `--web` · `--shapes` 를 더합니다 |
| 예전에 만든 덱을 새 한 파일로 | `pptm.cmd 예전.pptm` |
| 이 컴퓨터에서 되는지 | `pptm.cmd --doctor` |

사용법 전체는 [SKILL.md](SKILL.md), 페이지 쓰는 법은 [modern-web.md](references/modern-web.md), 끊기지 않게 쓰는 법은 [smooth.md](references/smooth.md).

## 무엇이 되나요

[![예시 페이지 23종: 표지, 목차, 큰 숫자, KPI, 가격표, 타임라인, 비교, 투표 등](assets/templates/gallery.png)](assets/templates/gallery.png)

<sub>들어 있는 예시 페이지 23종. 전부 슬라이드 쇼 안에서 눌리고 움직입니다.</sub>

- **쓴 그대로 올라갑니다.** React·Vue 빌드 결과물도 되고, reveal.js·Marp 처럼 한 파일에 여러 장이 든 덱은 장마다 슬라이드로 나뉩니다. 글꼴, 그림, CDN 라이브러리는 만들 때 파일 안에 들어가서 발표장에 인터넷이 없어도 됩니다.
- **스페이스바로 자연스럽게.** 긴 페이지는 스페이스바로 내려가다가 끝에서 다음 장으로 넘어갑니다. 페이지를 누른 뒤에도 됩니다.
- **디자인 따라 하기.** 웹 주소·HTML·PPT·그림에서 색·글꼴·모양을 읽어 테마와 `design.md` 로 만듭니다.
- **발표 중 도구.** 마우스를 오른쪽 아래 구석으로 가져가면 나타납니다: 연필로 글자 고치기, 펜, 확대, 장 고르기. Windows 에서는 고친 것과 투표 결과가 파일에 남습니다.
- **끊김 재기.** `--smooth` 가 4K 에서 장마다 초당 몇 번 그려지는지 재고, 왜 느린지 알려 줍니다.
- **고칠 수 있는 도형으로.** 같은 페이지를 상자·글상자·표로 옮긴 `.pptx` 를 만들거나, 기존 슬라이드의 원하는 자리에 요소만 넣습니다([shapes.md](references/shapes.md)).

[![같은 KPI 페이지에 테마 17종을 입힌 모습](assets/kit/themes.png)](assets/kit/themes.png)

<sub>같은 페이지에 테마 17종을 입힌 모습. "테마를 ink 로 바꿔 줘" 한마디로 바뀝니다.</sub>

## 만든 파일을 열 때

**슬라이드 쇼(F5)** 에서 움직입니다. 편집 화면에서는 그림입니다.

- **Windows**: 처음 열 때 노란 줄의 **[콘텐츠 사용]**. 메일·메신저로 받은 파일은 먼저 파일 속성에서 **[차단 해제]**.
- **Mac** (Microsoft 365): 매크로 질문이 한 번 나오는데 어느 쪽을 눌러도 움직입니다.
- **그 밖의 곳**(휴대폰, 웹, 매크로가 막힌 회사 PC)에서는 같은 자리에 그림이 보입니다. 그런 곳에는 `--web` 으로 만든 `.html` 을 같이 보내세요.

| 상황 | 이렇게 해 보세요 |
|---|---|
| Windows 에서 그림만 보여요 | 슬라이드 쇼인지, [콘텐츠 사용]을 눌렀는지 봅니다. 그래도면 `pptm.cmd --doctor` 의 `NO` 줄을 봅니다 |
| Mac 에서 그림만 보여요 | PowerPoint 를 업데이트합니다. 예전 판으로 만든 파일이면 `pptm.py 그파일.pptm` 을 한 번 돌립니다 |
| "올바르게 설치되지 않아 이 기능을 시작할 수 없습니다" | 예전 판이 만든 파일입니다. `pptm.cmd 그파일.pptm` 을 한 번 돌리면 됩니다 |
| AI 가 스킬을 모르는 것 같아요 | `.claude/skills/ppt-html/SKILL.md`(Codex·Gemini 는 `.agents/…`)가 있는지 보고 AI 를 다시 시작합니다 |
| 그래도 안 돼요 | [이슈](https://github.com/Krocean/PPHTML-BD/issues)에 `--doctor` 결과를 붙여 주세요. 사용자 이름과 경로는 지워 주세요 |

## 어떻게 동작하나요

파일 안에 페이지와, 그것을 돌리는 길 둘이 들어 있습니다. Windows 에서는 작은 매크로가 **Microsoft Edge 의 엔진(WebView2)** 을 슬라이드 쇼 창 안, HTML 자리 위에 정확히 띄웁니다. Mac 에서는 PowerPoint 가 같은 페이지를 Microsoft 365 **대화형 콘텐츠**로 돌립니다. 둘 다 안 되는 곳에는 그림이 있습니다. 자세히: [how-it-works.md](references/how-it-works.md).

**매크로가 들어 있는데 믿어도 되나요?** 원본이 [dev/vba](dev/vba) 에 글자 그대로 있고, 파일에 든 것이 그것과 같은지 `python3 dev/vba.py check` 로 확인할 수 있습니다. 레지스트리, 보안 설정, 신뢰 위치를 바꾸지 않고 차단 표식을 대신 풀지도 않습니다. 켜고 싶지 않으면 안 켜도 됩니다(그림으로 보입니다). 보안 문제를 찾았다면 [SECURITY.md](SECURITY.md) 로 알려 주세요.

## 지금 상태 (정직하게)

- **Mac**: 실제 PowerPoint for Mac 16.115 에서 진짜 키와 마우스 입력으로 확인했습니다(GitHub 의 macOS 15 와 26, Apple 칩과 Intel, 로그인 없음): 넘기기(100장짜리 덱도), 누르기, 끌기, 글자 입력, 스크롤, 글꼴, 초당 60번, 화면 두 개의 발표자 보기, Retina 화면. 소리와 영상, 인터넷 링크는 PowerPoint for Mac 이 막아서 Mac 의 쇼에서는 되지 않습니다.
- **Windows**: 이 판(4.0)의 파일은 실제 PowerPoint for Windows 에서 아직 열어 보지 못했습니다. 안에 든 매크로는 3.x 와 바이트까지 같고, 3.x 의 덱은 Windows 11 의 PowerPoint(16.0.20625)에서 확인했습니다.
- 한글 입력기 조합, 터치, 로그인한 Mac, 가상이 아닌 Mac 에서의 빠르기는 확인하지 못했습니다. 자세한 범위: [mac-powerpoint.md](references/mac-powerpoint.md).

돌려 본 결과(되든 안 되든)를 이슈로 알려 주시는 것이 가장 큰 도움입니다. AI 가 읽기 좋게 줄인 설명은 [llms.txt](llms.txt) 에 있습니다.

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
