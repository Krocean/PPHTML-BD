# 보안 · Security

## 무엇이 들어 있나요 · What ships in a deck

이 스킬이 만드는 `.pptm` 에는 VBA 매크로가 들어 있습니다. 원본은 [scripts/vba](scripts/vba) 에 글자 그대로 있고, 모든 덱에 같은 코드가 들어갑니다. 하는 일은 [references/how-it-works.md](references/how-it-works.md) 에 적혀 있습니다.

Decks built by this skill are `.pptm` files that contain a VBA macro. Its source is in [scripts/vba](scripts/vba) as plain text and is identical in every deck. What it does is documented in [references/how-it-works.md](references/how-it-works.md) (Korean).

- 레지스트리·보안 설정·신뢰 위치를 바꾸지 않습니다. · It does not change the registry, security settings or trusted locations.
- 받은 파일의 차단 표식을 대신 풀지 않습니다. · It does not remove the block mark from received files.
- 매크로 없이도 볼 수 있습니다(Microsoft 365 대화형 콘텐츠, 웹 버전 `.html`). · Decks can be viewed without the macro (Microsoft 365 interactive content, or the web version `.html`).

## 문제를 찾았다면 · Reporting a vulnerability

공개 이슈에 올리지 말고 GitHub 의 비공개 신고를 써 주세요.
**[Security → Report a vulnerability](https://github.com/Krocean/PPHTML-BD/security/advisories/new)**

Please do not open a public issue. Use GitHub's private reporting:
**[Security → Report a vulnerability](https://github.com/Krocean/PPHTML-BD/security/advisories/new)**

무엇을 했을 때 무슨 일이 일어나는지, 어느 버전([VERSION](VERSION))인지 적어 주시면 됩니다. 혼자 관리하는 저장소라 답이 며칠 걸릴 수 있습니다.

Tell us what you did, what happened, and which version ([VERSION](VERSION)). This is a one-person project, so a reply may take a few days.

## 지원하는 판 · Supported versions

가장 최근 릴리스만 고칩니다. · Only the latest release receives fixes.
