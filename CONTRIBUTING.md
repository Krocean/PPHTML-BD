# 함께 만들기

PPHTML-BD 에 관심 가져 주셔서 고맙습니다. 목표는 **누구나 PowerPoint 를 AI 로 쉽게, 예쁘게** 쓰는 것입니다.

| 하고 싶은 것 | 방법 |
|---|---|
| 내 컴퓨터에서 돌려 본 결과 알리기 | 이슈 → "실행 결과". 가장 큰 도움입니다 |
| 문제 알리기 · 아이디어 | 이슈 → "문제 신고" · "제안" |
| 코드·문서 고치기 | 저장소를 Fork → 고치고 → Pull Request |

## Pull Request 규칙

- **모든 변경은 Pull Request 로 들어오고, 관리자(@Krocean)가 검토·수락해야 반영됩니다.**
- 한 PR 에는 한 가지 변경만. 무엇을 왜 바꿨는지, **어떻게 확인했는지**(어느 컴퓨터, 어떤 명령, 결과)를 적어 주세요.
- 올리면 GitHub Actions 가 Windows · macOS · Linux 에서 시험을 돌립니다. 직접 돌리는 법은 [dev/README.md](dev/README.md).

## 코드를 고칠 때 꼭 지킬 것

- Python 은 **3.9 와 표준 라이브러리만** 씁니다(macOS 에 들어 있는 Python 으로 그대로 돌아야 합니다).
- 결과는 **파일 하나**입니다. Windows 용과 Mac 용으로 나누지 않습니다.
- `.ps1`, `.cmd`, `dev/vba/*` 는 **ASCII 만** 씁니다(Windows 가 PC 의 옛 코드 페이지로 읽기 때문). VBA 한 줄은 1000자 이하.
- VBA 는 `#If Mac Then`(빈 진입점) / `#Else`(Windows 코드)로 나뉘어 있습니다. Windows API 는 Windows 쪽에만 둡니다. `dev/vba` 를 고치면 Windows 에서 `python dev/vba.py` 로 `assets/vbaProject.bin` 을 다시 만들고 **실제 슬라이드 쇼에서** 확인합니다(`dev/show.ps1`).
- 사용자가 열어 둔 PowerPoint 창, 레지스트리, 보안 설정을 건드리는 코드와, 보안 프로그램이 막는 것을 우회하는 코드는 받지 않습니다.
- 예시 내용은 지어낸 것으로, 실제 회사·기관·사람과 닮지 않게 합니다.
- 확인하지 못한 것은 "확인했다"고 쓰지 않습니다.

폴더 안내와 고칠 때 볼 것은 [references/how-it-works.md](references/how-it-works.md) 6장과 7장에 있습니다.

서로 존중합니다. 초보자의 질문을 환영합니다. 사람을 공격하는 말, 차별, 괴롭힘은 받지 않습니다([CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)).
