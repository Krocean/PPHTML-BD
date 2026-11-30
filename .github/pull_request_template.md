## 무엇을, 왜 바꿨나요


## 어떻게 확인했나요
<!-- 어느 PC(Windows/Office 버전), 어떤 명령, 결과(LIVE 줄, 그림). 확인하지 못한 것도 적어 주세요. -->


## 점검
- [ ] `.ps1` / `.cs` / VBA 는 ASCII 만 썼다
- [ ] `scripts/vba` 를 고쳤다면 Windows 에서 `dev\make-vba-asset.ps1` 로 `assets/vbaProject.bin` 을 다시 만들었다 (Mac 제작기가 넣는 Windows 실행부). Windows 전용 코드는 `#If Mac` 바깥(Windows 쪽)에만 둔다
- [ ] Python 을 고쳤다면 `python -B dev/test_native_slides.py` 와 `python -B dev/test_portable_pptm.py` 가 통과한다 (브라우저 시험까지: `PPHTML_TEST_BROWSER=1`)
- [ ] 사용자 이름·경로·메일 같은 개인 정보가 들어 있지 않다
- [ ] 문서(SKILL.md, references)에 바뀐 동작을 적었다
