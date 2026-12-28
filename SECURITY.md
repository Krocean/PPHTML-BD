# 보안 · Security

## 무엇이 들어 있나요 · What ships in a deck

이 스킬이 만드는 `.pptm` 에는 VBA 매크로가 들어 있습니다. 원본은 [dev/vba](dev/vba) 에 글자 그대로 있고, 모든 덱에 같은 코드가 들어갑니다(`python3 dev/vba.py check` 가 둘이 같은지 봅니다). 하는 일은 [references/how-it-works.md](references/how-it-works.md) 에 적혀 있습니다.

Decks built by this skill are `.pptm` files that contain a VBA macro. Its source is in [dev/vba](dev/vba) as plain text and is identical in every deck (`python3 dev/vba.py check` compares the two). What it does is documented in [references/how-it-works.md](references/how-it-works.md) (Korean).

- 레지스트리·보안 설정·신뢰 위치를 바꾸지 않습니다. · It does not change the registry, security settings or trusted locations.
- 받은 파일의 차단 표식을 대신 풀지 않습니다. · It does not remove the block mark from received files.
- 매크로를 켜지 않아도 됩니다(그 자리에 그림이 보이고, Mac 과 새 Microsoft 365 에서는 대화형 콘텐츠로 움직입니다). · You need not enable the macro (pictures are shown instead; on a Mac and in new Microsoft 365 the pages run as interactive content).

## 문제를 찾았다면 · Reporting a vulnerability

공개 이슈에 올리지 말고 GitHub 의 비공개 신고를 써 주세요.
**[Security → Report a vulnerability](https://github.com/Krocean/PPHTML-BD/security/advisories/new)**

Please do not open a public issue. Use GitHub's private reporting:
**[Security → Report a vulnerability](https://github.com/Krocean/PPHTML-BD/security/advisories/new)**

무엇을 했을 때 무슨 일이 일어나는지, 어느 버전([VERSION](VERSION))인지 적어 주시면 됩니다. 혼자 관리하는 저장소라 답이 며칠 걸릴 수 있습니다.

Tell us what you did, what happened, and which version ([VERSION](VERSION)). This is a one-person project, so a reply may take a few days.

## 지원하는 판 · Supported versions

가장 최근 릴리스만 고칩니다. · Only the latest release receives fixes.
