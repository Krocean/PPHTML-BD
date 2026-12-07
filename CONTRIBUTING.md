# 함께 만들기

PPHTML-BD 에 관심 가져 주셔서 고맙습니다. 목표는 **누구나 PowerPoint 를 AI 로 쉽게, 예쁘게** 쓰는 것입니다.

## 이렇게 참여할 수 있어요

| 하고 싶은 것 | 방법 |
|---|---|
| 내 PC 에서 돌려 본 결과 알리기 | 이슈 → "PC 실행 결과". `doctor.ps1 -Full` 결과를 붙여 주세요(사용자 이름·경로는 지워 주세요). 가장 큰 도움입니다 |
| 문제 알리기 | 이슈 → "문제 신고". 무엇을 했고, 무엇을 기대했고, 무엇이 나왔는지 |
| 아이디어 | 이슈 → "제안" |
| 코드·문서 고치기 | 저장소를 Fork → 고치고 → Pull Request |

## Pull Request 규칙

- **모든 변경은 Pull Request 로 들어오고, 관리자(@Krocean)가 검토·수락해야 반영됩니다.** `main` 에 바로 올릴 수는 없습니다.
- 한 PR 에는 한 가지 변경만. 무엇을 왜 바꿨는지, **어떻게 확인했는지**(어느 PC, 어떤 명령, 결과)를 적어 주세요.
- 숨은 슬라이드 쇼로 확인할 수 있는 변경이면 `doctor.ps1 -Full` 이나 `html2ppt.ps1` 결과의 `LIVE` 줄을 붙여 주세요.
- PowerPoint 없이 되는 확인(`dev/test_*.py`, Windows 의 `dev\check-static.ps1`)은 PR 을 올리면 GitHub Actions 가 Windows · macOS · Linux 에서 돌립니다. 올리기 전에 직접 돌리는 법은 [dev/README.md](dev/README.md).

## 코드를 고칠 때 꼭 지킬 것

- `.ps1`, `.cs`, `scripts/vba/*` 는 **ASCII 만** 씁니다(Windows PowerShell 5.1 이 BOM 없는 파일을 PC 의 옛 코드 페이지로 읽기 때문). 한글 문구는 `assets/strings.json` 에 둡니다.
- VBA 한 줄은 1000자 이하.
- 발표 파일은 Windows 와 Mac 에서 함께 열립니다. VBA 는 `#If Mac Then`(빈 진입점) / `#Else`(Windows 코드)로 나뉘어 있으니 Windows API 를 쓰는 코드는 Windows 쪽에만 둡니다. `scripts/vba` 를 고치면 Windows 에서 `dev\make-vba-asset.ps1` 을 돌려 `assets/vbaProject.bin`(Mac 제작기가 넣는 Windows 실행부)을 다시 만듭니다. 안 하면 Mac 제작기와 테스트가 멈춥니다.
- 사용자의 PowerPoint 창, 레지스트리, 보안 설정을 건드리는 코드는 받지 않습니다. 모든 PowerPoint 작업은 숨은 별도 인스턴스에서 합니다.
- 보안 프로그램이 막는 것을 우회하는 코드는 받지 않습니다(막히면 건너뛰고 알리는 방식).
- 키트(`assets/kit`)는 기존 엔진(IE11)에서도 변환 없이 돌아야 합니다(ES5, flex, grid·gap 없음).
- 예시 내용은 지어낸 것으로, 실제 회사·기관·사람과 닮지 않게 합니다.
- 확인하지 못한 것은 "확인했다"고 쓰지 않습니다. 문서에 확인 범위를 정직하게 적습니다.

## 폴더 안내

- `SKILL.md` — AI 가 읽는 사용 설명서(스킬 본체)
- `scripts/` — 실행하는 PowerShell 스크립트, `scripts/vba` — 발표 파일에 들어가는 매크로 원본, `scripts/cs` — C# 도우미
- `assets/` — 디자인 키트, 예시 페이지, 연결 코드, 빌드 도구, 글꼴
- `references/` — 자세한 문서, `dev/` — 빌드 도구를 다시 만드는 원본(Node 필요, 쓰는 데는 불필요)

## 행동 원칙

서로 존중합니다. 초보자의 질문을 환영합니다. 사람을 공격하는 말, 차별, 괴롭힘은 받지 않습니다.
