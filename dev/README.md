# dev — 만드는 쪽의 도구

스킬을 **쓰는 데는 필요 없다.** 무엇을 고치면 무엇을 볼지는 [references/how-it-works.md](../references/how-it-works.md) 7장에 있다.

## 시험

```bash
python3 -B dev/test_prep.py      # 페이지 준비: 파일, 모듈, 글꼴, 주소
python3 -B dev/test_show.py      # 쇼 안의 페이지: Windows·Mac·웹의 대역에서 키, 스크롤, 크기, 보관
python3 -B dev/test_deck.py      # 명령과 결과 파일: 한 파일의 짜임, 자리, 작업 파일, 예전 덱, 도형, 웹 버전, pptm.cmd, 매크로
python3 -B dev/test_docs.py      # 문서와 원본이 서로 맞는지
python3 -B dev/test_star.py      # Star 물음
```

모두 합쳐 4분쯤 걸리고, `test_show` 와 `test_deck` 을 함께 돌리면 2분 반이다. PowerPoint 는 필요 없고 Chrome 이나 Edge 를 쓴다. 이름 하나만 돌리기: `python3 -B dev/test_deck.py Decks.test_a_job_file`. 올리면 `.github/workflows/python-tests.yml` 이 Windows · macOS(3.9) · macOS(Intel) · Linux 에서 돌린다.

## 실제 PowerPoint 에서 보기

**Windows** (PowerPoint 가 있는 PC)

```powershell
powershell -ExecutionPolicy Bypass -File dev\show.ps1 덱.pptm
```

덱을 슬라이드 쇼로 열고 Space 로 끝까지 넘기며 장마다 살아 있는지, 키를 누른 뒤 몇 초 만에 떴는지, 스크립트 오류가 있는지 적고 화면을 찍는다. `dev/vba` 를 고쳤으면 꼭 돌린다.

**Mac** (Mac 이 없어도 된다): GitHub 의 Actions → **Mac check** → Run workflow. 저장소 안의 페이지, 폴더, 덱의 경로를 적으면 GitHub 의 Mac 이 PowerPoint 를 받아 쇼를 Space 로 끝까지 넘기고(`dev/mac-check.sh`), 걸음마다 찍은 사진을 `pictures` 로 준다. 예시 페이지 23장에 5분쯤 걸린다.

## 매크로

`dev/vba` 가 원본이고 `assets/vbaProject.bin` 이 덱에 들어가는 것이다. `python3 dev/vba.py` 가 원본에서 다시 만들고 `python3 dev/vba.py check` 가 둘이 같은지 본다.

## 글꼴 도구, 글꼴 묶음, 테마 (Node)

```bash
cd dev && npm install
node build.js            # src/fonttool.js -> assets/tools/fonttool.js (HarfBuzz 로 글꼴 자르기)
node build.js themes     # src/themes.js -> assets/kit/theme-*.css (공개 디자인 값 패키지와 손으로 적은 값)
node fontpack.js         # 글꼴 패키지 -> assets/fonts/*.subset.ttf (한글 2,350자와 영문·기호)
```

테마의 변수 이름은 모두 같아야 한다. 글꼴의 사용 조건은 [LICENSE-fonts.txt](../assets/fonts/LICENSE-fonts.txt).
