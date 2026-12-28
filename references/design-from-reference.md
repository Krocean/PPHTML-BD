# 레퍼런스의 디자인으로 만들기

"이 사이트처럼", "이 PPT 스타일로", "우리 회사 템플릿 느낌으로", "이 design.md 대로" 같은 요청일 때 읽는다.

| 사용자가 원하는 것 | 하는 일 |
|---|---|
| 비슷한 느낌 (말이 없으면 이것) | 1~3장: 스타일을 재서 테마로 만들고, 그 약속을 지키며 페이지를 새로 쓴다 |
| 글로 적힌 디자인 규칙(`design.md`)대로 | 4장: 읽고 값으로 옮긴다 |
| 그대로 (**자기 것·자기 회사 것일 때만**) | 5장: 그 CSS 를 그대로 쓰거나 그 PPT 를 바탕 덱으로 삼는다 |

## 1. 재기

```bash
python3 <스킬>/scripts/pptm.py style <레퍼런스> --name brand
```

폴더 `style-brand` 가 생긴다. 이름은 영문·숫자로 한다.

| 레퍼런스 | 읽어 내는 것 |
|---|---|
| 웹 주소, HTML 파일(여러 장이면 나란히 적는다) | 바탕·면·글자·강조색, 글꼴·크기·굵기·자간, 모서리, 그림자·테두리, 단추와 카드의 생김새 |
| PPT (`.pptx` `.pptm` `.potx`) | 테마 색과 글꼴, 실제 슬라이드의 색, 제목과 본문의 글꼴·크기, 둥근 모서리, 그림자 |
| 그림 (`.png` `.jpg`) | 색만. 글꼴·모서리·배치는 그림을 보고 직접 정한다 |

| 폴더에 생기는 것 | |
|---|---|
| `ref_01.png` … | 레퍼런스의 모습 (PPT 는 PowerPoint for Windows 가 있을 때만. 없으면 사용자에게 그림을 받아서 본다) |
| `theme-brand.css` · `preview.png` | 키트의 테마 파일, 그 테마로 부품을 그린 그림 |
| `design.md` | 디자인을 글로 적은 초안. 색·글자·모양은 채워져 있고 1(인상), 5(배치), 7(하지 말 것)은 비어 있다 |
| `style.json` | 잰 값 전부 |

- **`… did not give its real page (이유)`**: 사이트가 진짜 화면 대신 봇 확인, 접근 거부, 빈 화면을 준 것이다. 잰 값은 그 화면의 것이니 쓰지 않는다. 확인 화면을 대신 통과하거나 제한을 돌아가지 않는다. 사용자가 브라우저에서 저장한 그림이나 HTML 을 받아 다시 재거나, 값을 직접 적는다(`--set`). 경고가 없어도 `ref_01.png` 를 꼭 본다.
- 주소에 `&` 가 들어 있으면 `pptm.cmd` 대신 `python scripts\pptm.py style "주소"` 로 부른다(명령창이 `&` 에서 줄을 자른다).
- 레퍼런스의 글꼴을 쓸 수 없으면 가까운 것으로 바꾸고(명조는 Noto Serif KR, 나머지는 Pretendard) 무엇을 바꿨는지 알린다. 사용자에게도 알린다.

## 2. 그림과 맞춰 보고 고친다

`ref_*.png` 와 `preview.png` 를 나란히 연다. 볼 것: 바탕과 카드의 밝기 차이 · 가장 눈에 띄는 한 색이 강조색인가 · 제목 글꼴의 종류와 굵기 · 모서리 · 카드의 경계가 그림자인지 선인지 · 단추가 강조색인지 검정인지. 다르면 그 값만 바꾼다:

```bash
python3 <스킬>/scripts/pptm.py style style-brand --set accent=#1F5F4A radius=2 shadow=border button=ink
```

값의 이름: `bg` `surface` `ink` `accent` `good` `bad` `warn`(#RRGGBB) · `colors`(차트) · `display` `body`(글꼴, `"Inter, Pretendard"`) · `displayWeight` `strongWeight` · `tracking`(em) · `radius` · `buttonRadius`(px 또는 `pill`) · `shadow`(`soft` `lift` `border` `none`) · `button`(`accent` `ink`) · `labelCase`(`none` `uppercase`)

그리고 `design.md` 의 빈 곳(인상, 배치, 하지 말 것)을 채운다. 이 셋이 "색만 같은 다른 디자인"과 "같은 디자인"을 가른다.

## 3. 그 디자인으로 쓰기

```bash
python3 <스킬>/scripts/pptm.py new 덱폴더 "문제" "해법" "숫자" "요청" --style style-brand
```

`design/` 에 `design.md` 와 그림이, `kit/` 에 테마가 들어간다. 예시 페이지를 섞는데 레퍼런스에 사이트 머리(메뉴)가 없으면 `--no-nav`.

- 색·글꼴·모서리·그림자는 테마 변수로 쓴다(`var(--ph-accent)`, 목록은 [kit.md](kit.md) 2장). 값을 직접 적으면 디자인을 바꿀 때 그 장만 남는다.
- 장을 쓸 때마다 레퍼런스 그림을 다시 보고 `design.md` 를 지킨다: 제목의 크기와 자리, 여백, 카드의 생김새, 강조색을 쓰는 곳.
- 레퍼런스가 쓰는 **기법**(큰 사진 위의 글, 스크롤에 따라 나타나는 요소, 화면 전환)도 가져온다. 값만 맞추고 움직임을 빼면 다른 디자인이 된다. 무게는 따라 하지 않는다: 쇼는 4K 로 돌므로 유리·큰 흐림은 가볍게 낸다([smooth.md](smooth.md)).
- 레퍼런스의 생김새와 다른 키트 부품은 쓰지 말고 직접 만든다.
- 다 쓰면 `pptm.py 덱폴더 --pictures 그림폴더` 의 그림을 레퍼런스 옆에 놓고, 같은 집안으로 보이는지 확인한다.

## 4. design.md 를 받았을 때

형식은 저마다 다르므로 뜻으로 옮긴다. 문서에 없는 값은 지어내지 말고 계산된 값을 쓴다. 문서와 부딪치면 문서가 이긴다.

| 문서에 적힌 것 | `--set` 의 이름 |
|---|---|
| background, surface, canvas · text, on-surface, foreground | `bg` `surface` · `ink` |
| primary, brand, accent · secondary, tertiary, 차트 색 | `accent` · `colors` |
| 제목(headline, display) · 본문(body)의 글꼴, 굵기, 자간 | `display` `displayWeight` `tracking` · `body` `strongWeight` |
| radius, rounded · elevation, shadow, border · primary button | `radius` `buttonRadius` · `shadow` · `button` |
| 크기 단계(type scale), 간격, 격자, 하지 말 것, 말투 | 테마가 아니라 페이지의 CSS 와 글에서 지킨다 (1280 × 720 에 맞는 비율로) |

`pptm.py style --set bg=… ink=… accent=… --name brand` 로 테마를 만들고 `preview.png` 를 본 뒤, 받은 문서를 `style-brand/design.md` 로 덮어 두고 3장으로 간다.

## 5. 그대로 가져오기 (자기 것만)

- **HTML 의 CSS 그대로**: 스타일시트를 덱 폴더에 복사해 `<link>` 로 걸고 같은 클래스 구조로 쓴다. 원래 화면이 1280 × 720 보다 크게 짜여 있으면 여백과 글자를 줄인다.
- **PPT 의 틀 그대로**: 그 PPT 를 `job.json` 의 `deck` 으로 두고 `slide` 와 `area` 로 본문 자리에만 HTML 을 넣는다([job-file.md](job-file.md)). 제목·로고·바닥글은 PowerPoint 것이 남는다. 페이지의 바탕은 슬라이드와 같게 한다.

## 6. 가져오지 않는 것

로고, 사진, 아이콘, 문구, 남의 사이트의 스타일시트 파일. 스타일(색·글자·모양·배치의 방식)만 따른다. 사용자의 회사가 아니면 회사 이름과 상표를 넣지 않고, 그 회사의 공식 자료처럼 보이게 하지 않는다.
값을 고르는 규칙은 어림이다. 배경의 그라데이션·사진·무늬, 움직임, 배치는 자동으로 옮기지 못하니 페이지의 CSS 로 쓴다.
