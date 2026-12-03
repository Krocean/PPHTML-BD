# 끊기지 않게 만들기

움직임·캔버스·흐림·스크롤이 있는 장을 쓰기 전에 읽는다. "끊긴다"는 말을 들었을 때, 빌드 보고에 `stutters` 경고가 나왔을 때도 여기서 시작한다.
요점은 셋이다: **쇼는 4K 로 돈다 · 평균이 아니라 긴 프레임을 본다 · 추측하지 말고 잰다(`smooth.ps1`).**

## 목차
1. 쇼는 4K 로 돈다
2. 통과 기준
3. 무엇이 비싼가, 어떻게 바꾸나
4. 재는 법 (`smooth.ps1`)
5. 미리 알려 주는 경고 (`check-html.ps1`, 빌드 보고)
6. 원인을 모를 때: 하나씩 끄며 잰다
7. 실측 예
8. 확인한 것과 못 한 것

## 1. 쇼는 4K 로 돈다

- 페이지의 창은 1280 × 720 CSS px 이지만, 쇼는 그 창을 화면 크기로 확대해 그린다. 4K 화면(이 스킬을 실측한 숨은 쇼가 그렇다)에서는
  **`devicePixelRatio` 가 3** 이고 한 프레임이 3840 × 2160 = **830만 화소**다. 노트북의 브라우저 창에서 가볍던 효과가 여기서는 3 × 3 = 9배 넓이를 칠한다.
  (FHD 화면이면 계산상 1.5배다. 어떤 화면에서 발표할지 모르면 4K 를 기준으로 쓴다.)
- 기능에는 제한이 없다. 유리 효과도, WebGL 도, 스크롤 연동 애니메이션도 돈다. 다만 **넓은 면을 프레임마다 다시 칠하는 것**은 4K 에서 프레임을 놓친다.
- **평균 프레임 수는 믿을 것이 못 된다.** 평균은 55~60 인데 가끔 50~300ms 로 길어지는 한 프레임이 눈에는 "뚝" 하고 보인다.
  누르는 순간, 장이 나타나는 순간, 스크롤하는 동안, 마우스가 움직이는 동안에 많다. 그래서 가장 긴 프레임과, 길었던 프레임의 수를 본다.
- 60 에서 숫자가 멈추므로 "겨우 60"과 "넉넉한 60"이 구별되지 않는다. 숨은 쇼에서 겨우 60 인 장은 실제 화면(다른 창들과 그래픽 장치를 나눠 쓴다)에서 끊길 수 있다.
  기준을 넘는 것으로 끝내지 말고 3장의 비싼 것은 통과하는 장에서도 걷어낸다.

## 2. 통과 기준

`smooth.ps1`(4장)이 장마다 네 가지 상황을 잰다. **모든 장, 모든 상황**에서:

| 상황 | 무엇을 하는 동안 | 기준 |
|---|---|---|
| `appear` | 장이 나타나는 첫 1.7초 (빌드 보고의 `while appearing` 과 같은 값) | 57fps 이상, 가장 긴 프레임 50ms 이하 |
| `idle` | 가만히 둔 2.5초 | 57fps 이상, 50ms 넘는 프레임 없음, 25ms 넘는 프레임 2개 이하 |
| `sweep` | 포인터가 화면 전체를 돌아다니는 3초 | 위와 같음 |
| `scroll` | 가장 긴 스크롤 상자를 끝까지 내렸다 올리는 3초 | 위와 같음 |

눌러 보는 동작은 빌드 보고의 `fps during the test actions` 로 본다: 57fps 이상, 가장 긴 프레임이 67ms 이하(34ms 면 더 좋다).
빌드는 그보다 느슨한 선에서 경고한다(5장): 55fps 미만이거나 한 프레임이 100ms 를 넘을 때.

## 3. 무엇이 비싼가, 어떻게 바꾸나

모양과 효과의 느낌은 그대로 두고 **구현을 가볍게** 바꾸는 표다. 위에서부터 효과가 크다.
움직임의 기본은 하나다: **작은 요소의 `transform` 과 `opacity` 만 움직인다.**

### 가. 해상도를 낮춰 그린다 (가장 효과가 크다)

- **캔버스**: 그리는 크기를 `CSS 크기 × Math.min(devicePixelRatio, 2)` 로 한다. `× devicePixelRatio` 로 그대로 곱하면 쇼에서 3배가 되어 2배일 때의 2.25배를 칠한다. 4K 에서 2배와 3배는 눈으로 구별하기 어렵다.
  키트를 쓰는 페이지에서는 `PH.dpr(2)` 가 그 값이다. 흐릿한 것(빛 번짐, 구름, 입자, 그라디언트, 별)은 1~1.5배면 된다(`PH.dpr(1.5)`). 가는 선과 글자가 있는 캔버스만 2배.
- **WebGL 전체 화면 셰이더**: 1~1.5배로 그리고 CSS 로 늘린다. 부드러운 색 구름은 그보다 낮아도 된다.
- `resize` 와 `pptshow` 에서 크기를 다시 잴 때도 같은 상한을 쓴다.

```js
var c = document.querySelector("canvas"), g = c.getContext("2d"), k;
function size() { k = Math.min(window.devicePixelRatio || 1, 2); c.width = Math.round(c.clientWidth * k); c.height = Math.round(c.clientHeight * k); }
size(); window.addEventListener("resize", size); window.addEventListener("pptshow", size);
// 그릴 때: g.setTransform(k, 0, 0, k, 0, 0);  → 좌표는 CSS px 그대로 쓴다
```

### 나. 프레임마다 넓은 면을 다시 칠하지 않는다

| 비싼 것 | 이렇게 바꾼다 |
|---|---|
| 마우스를 따라다니는 빛을 `radial-gradient(… at var(--x) var(--y))` 로 그리기: 마우스가 움직일 때마다 그 요소 전체를 다시 칠한다 | 미리 그린 둥근 빛 요소 하나를 `transform: translate3d(x, y, 0)` 로 옮긴다 |
| 움직이는 그라디언트(`background-position` 애니메이션, 흐르는 그라디언트 글자) | 멈추거나, 좁은 면에만 쓰거나, 큰 그라디언트 요소를 `transform` 으로 옮긴다 |
| 조상의 CSS 변수를 프레임마다 바꾸기(자식 수십 개의 스타일을 다시 계산한다) | 움직일 요소에 직접 `transform` 을 준다 |
| `width` `height` `top` `left` `box-shadow` `filter` `clip-path` `border-radius` `background-size` 의 애니메이션 | `transform` · `opacity` 로 같은 모양을 낸다 |
| SVG 의 끝없는 `stroke-dashoffset` · SMIL 애니메이션(SVG 전체를 다시 칠한다) | 한 번만 그리고 멈추거나, 작은 SVG 로 나누거나, `transform` 으로 |
| 글자 굵기 물결(`font-variation-settings`, `font-weight` 애니메이션): 프레임마다 글자를 다시 짠다 | 한 번만(1초 안쪽) 하거나, 두 굵기를 겹쳐 놓고 `opacity` 로 오간다. 빌드가 글꼴을 쓴 굵기마다 따로 잘라 넣으므로 가변 글꼴의 부드러운 굵기 변화는 쇼에서 계단처럼 끊겨 보이기도 한다(`modern-web.md` 10장) |

### 다. 겹쳐 그리는 비용을 줄인다

- **`backdrop-filter`(흐린 유리)** 는 뒤가 바뀔 때마다 다시 흐린다. 4K 에서는 흐림 반경도 3배다. 지우고, 거의 불투명한 배경(`rgba(…, .9)`)이나 미리 흐리게 그린 정지 그라디언트로 같은 느낌을 낸다. 맨 위 메뉴 막대도 마찬가지다.
  (덤: 숨은 쇼의 창 캡처에서 이 층이 빠져 찍히는 일도 없어진다. 5장)
- **`filter: blur()`** 가 걸린 큰 요소, 특히 움직이는 것: 필터 없이 `radial-gradient` 로 처음부터 흐리게 그린다.
- `mix-blend-mode`, 움직이는 요소의 `mask-image`: 지우거나 정지한 요소에만 쓴다.
- **화면만 한 층을 여러 장 겹치지 않는다**(전체 화면 캔버스 여러 개, 3D 로 쌓은 판, 전체 화면 오버레이).
  `will-change` 는 실제로 움직이는 작은 요소에만 둔다(4K 전체 화면 층 하나가 33MB 다: 3840 × 2160 × 4바이트).
- 넓게 번지는 `box-shadow` 를 움직이지 않는다. 그림자는 가짜 요소에 그려 두고 `opacity` 만 바꾼다.

### 라. 스크립트

- 움직임 루프는 `requestAnimationFrame` **하나**로 모으고, **`ppthide` 에서 멈추고 `pptshow` 에서 다시 시작**한다. 스크롤해서 화면 밖에 있는 캔버스는 그리지 않는다.
  키트를 쓰는 페이지에서는 `PH.loop(function (t, dt) { … })` 가 그렇게 한다(`kit.md` 9장).
- `pointermove` 처리기는 좌표만 적어 두고, 화면에 반영하는 것은 프레임마다 한 번만 한다. 처리기 안에서 `getBoundingClientRect` 를 매번 부르지 않는다(값을 보관한다).
- 캔버스: 프레임마다 `shadowBlur`, 새 그라디언트, 수천 개의 `arc` 를 쓰지 않는다. 점 하나를 미리 그려 두고 `drawImage` 로 찍는다. 입자 수를 줄인다. `ctx.filter` 는 쓰지 않는다.
- **누르는 순간** 수백 개의 노드를 만들거나 큰 레이아웃을 일으키지 않는다. 미리 만들어 두고 클래스만 바꾼다. 무거운 준비는 장이 나타난 뒤 한가할 때(`requestIdleCallback`) 해 둔다.
- 숫자 굴리기·타이핑은 글자 폭이 바뀌어 주변을 밀지 않게 한다(`font-variant-numeric: tabular-nums`, 폭 고정).

### 마. 나타날 때

- 첫 0.3초에 일이 몰리지 않게 한다. 등장은 `opacity` · `transform` 만으로 하고, 흐림에서 또렷해지는 등장(`filter: blur` → 0)은 쓰지 않는다.
- 수십 개를 하나씩 따로 등장시키지 않는다(묶음으로). 캔버스와 무거운 초기화는 첫 프레임 뒤로 미룬다.
- `pptshow` 때마다 등장을 다시 틀 때도 같은 기준이다.

### 바. 스크롤하는 장

- 스크롤 연동 애니메이션(`animation-timeline`)은 `transform` · `opacity` 만 움직인다. 붙어 있는(`sticky`) 무대 안의 큰 요소에 필터를 걸지 않는다.
- 스크롤 처리기는 `{ passive: true }` 로 달고 프레임마다 한 번만 반영한다. 긴 페이지의 화면 밖 구역에는 `content-visibility: auto` 를 쓴다.

### 사. 동시에 움직이는 것의 수

- 끝없이 반복하는 CSS 애니메이션은 화면에 보이는 것만 돌린다. 가려졌거나 다른 탭에 있는 것은 `animation-play-state: paused`.
- 마우스를 올렸을 때(`:hover`)의 무거운 전환(그림자 번짐, 필터)은 재는 도구가 건드리지 못한다(4장). 직접 찾아 `transform` · `opacity` 로 바꾼다.

## 4. 재는 법 (`smooth.ps1`)

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<스킬>\scripts\smooth.ps1" -Job "C:\작업\내덱\job.json"                      # 덱 전체 (3분쯤)
powershell -NoProfile -ExecutionPolicy Bypass -File "<스킬>\scripts\smooth.ps1" -Job "C:\작업\내덱\job.json" -Slides "2,5"        # 고친 장만 (두 장에 1분쯤)
powershell -NoProfile -ExecutionPolicy Bypass -File "<스킬>\scripts\smooth.ps1" -Html "C:\작업\a.html|C:\작업\b.html"            # job 없이 HTML 파일로
```

| 매개변수 | 뜻 |
|---|---|
| `-Job "…\job.json"` | 덱의 job 파일. `pages` 에 적힌 페이지를 잰다 |
| `-Html "a.html\|b.html"` | job 없이 HTML 파일로(파일마다 슬라이드 한 장 전체) |
| `-Slides "2,5"` | 그 장만. 비우면 전부 |
| `-Out "결과.txt"` | 같은 내용을 파일에도 쓴다(고치기 전과 뒤를 비교할 때) |
| `-QueueWaitSec N` | 차례를 기다릴 시간(초). `html2ppt.ps1` 에 그대로 넘긴다. 주지 않으면 그쪽의 기본(환경 변수 `PPTHTML_QUEUE_WAIT`, 없으면 240) |
| `-BudgetSec N` | 기본 540. 쇼가 끊겨 다시 재야 할 때, 전부가 이 시간 안에 들어갈 때만 두 번째 측정을 시작한다(도구 호출이 보통 600초에 끊기므로) |

- 하는 일: 버리는 `.pptm` 을 작업 폴더에 만들어 숨은 슬라이드 쇼에서 장마다 네 상황(2장)을 잰다. **job 의 `out` 과 진짜 `.pptm` 은 건드리지 않는다.** 페이지 원본도 고치지 않는다(재는 코드 `assets\perf-probe.txt` 는 `testClicks` 의 `eval` 로 넣는다).
  **항상 최신 엔진으로** 잰다. job 에서는 `pages`(와 페이지의 `area`), `slideSize`, `fonts`, `images` 만 가져오고, job 의 `testClicks` 는 쓰지 않는다.
- 숨은 PowerPoint 를 쓰므로 빌드와 같은 줄에 선다. 도구 호출의 제한 시간은 **600000** 으로 주고, 차례가 오지 않아 `BUSY: …`(종료 코드 75)로 끝나면 같은 명령을 그대로 다시 돌린다.

출력은 이런 모양이다:

```
SMOOTH <덱 이름>  build exit code 0, 192 s
target on every line: 57 fps or more, no frame over 50 ms (max), at most 2 frames over 25 ms (s25)
  slide 3: SLOW idle  appear 60fps max17 | idle 56.3fps max83 s25:4 s42:2 n139 | sweep 59.3fps max33 s25:2 s42:0 n177 | scroll 60.0fps max17 s25:0 s42:0 n178 noscroll
  slide 4: ok     appear 60fps max17 | idle … | sweep … | scroll 60.0fps max17 s25:0 s42:0 n178 range3888
RESULT: 1 of 7 slide(s) need work
```

| 읽는 법 | 뜻 |
|---|---|
| `ok` / `SLOW idle,scroll` | 그 장이 기준을 넘었다 / 적힌 상황에서 기준에 못 미쳤다 |
| `60.0fps` | 그 상황 동안의 초당 프레임 |
| `max83` | 가장 긴 프레임(ms). 50 을 넘으면 눈에 보이는 끊김이다 |
| `s25:4` `s42:2` | 25ms / 42ms 를 넘은 프레임의 수(60fps 에서 한 프레임은 16.7ms 다) |
| `n139` | 센 프레임의 수 |
| `range3888` / `noscroll` | 스크롤할 수 있는 거리(px. 6000px 까지만 움직인다) / 스크롤할 것이 없는 장(그 3초는 가만히 둔 것과 다름없다) |
| 끝의 `cut` | 재는 시간이 끝났는데도 페이지가 프레임을 그리지 못하고 있었다(그 기다림을 한 프레임으로 센다). 느린 것으로 친다 |
| `lite` (장은 `SLOW motion-off`) | 키트가 그 장의 움직임을 꺼 버린 상태였다(`<html>` 에 `ph-lite`: 나타날 때 느렸다는 뜻). 숫자는 **멈춰 선 페이지**의 것이라 매끄럽다는 근거가 못 된다. 나타나는 첫 1초를 가볍게 하고 다시 잰다. 3.4 전에 만든 덱의 `kit\` 사본은 한 번만 느려도 끄고, 3.4 의 키트는 세 번 이어질 때만 끈다 |

"나타날 때"(appear)는 쇼 시험이 장의 등장을 한 번 더 틀어서 잰다: 호스트가 하는 대로 `pptHtmlOnShow()` 를 부르고 `pptshow` 이벤트를 보낸다(3.4 부터. 그 전에는 함수만 불러서, 이벤트로 등장을 트는 페이지는 선 채로 재졌다).
| `DEAD` | 그 장이 쇼에서 살아 있지 않았다(`the page was not live in the slide show …`. 빌드 출력이 이유를 말한다). 손볼 장으로 센다 |
| `MISS` | 재지 못했다(`not measured (the slide show test did not get to this slide)`, 또는 세 상황의 값이 다 나오지 않았다). 다시 돌린다 |

출력 끝에는 `note:` 줄들이 붙는다. 늘 나오는 것 둘과 작업 폴더:

```
note: measured in the hidden slide show of this PC: devicePixelRatio …, window … CSS px.
details: <작업 폴더>  (build-1.txt is what html2ppt.ps1 reported)
note: a whole deck takes about 3 minutes, two slides about 1. The numbers move by a few fps when this PC is busy with other work: measure a doubtful slide once more (-Slides) before changing the page.
```

- 쇼가 중간에 끊겨 잰 장이 모자라면 시간이 남을 때(`-BudgetSec`) 스스로 한 번 더 재고, 더 온전한 쪽을 보여 준다(`note: the first run measured N of M slide(s) …`).
- `note: slide N reported script errors during the measurement (…)` 는 `sweep` 이 스크립트로 만든 포인터 이벤트를 페이지가 예상하지 못해 낸 오류일 수 있다. 진짜 빌드에서 같은 오류가 없으면 측정 때문이다.

종료 코드: `0` 전부 매끄러움 · `5` 쟀고, 손볼(`SLOW`) 장이 있음 · `75` 줄이 차서 시작하지 못함 · 그 밖은 `html2ppt.ps1` 의 코드(2 페이지를 고쳐야 함, 3, 4, 1).
`DEAD` 나 `MISS` 가 있으면 5 가 아니라 `html2ppt.ps1` 의 코드로 끝난다(보통 4. 그 코드가 0 이었으면 1).
기존 PPT 에 올리는 job(`deck` 이 있는 것)도 잴 수 있다. 그 덱은 열지 않고 페이지들을 **새 프레젠테이션**의 슬라이드에 올려서 잰다(job 에 `slideSize` 가 없으면 16:9, 페이지에 `area` 가 없으면 슬라이드 전체).
`slide N` 은 `pages` 의 N번째 항목이고, 덱의 `{{html:…}}` 표식으로만 올리는 페이지는 `pages` 에 적혀 있지 않으면 재지 않는다.

알아 둘 것:
- **PC 가 한가할 때 잰 값만 믿는다.** 다른 빌드나 다른 프로그램이 같은 시간에 돌면 숫자가 흔들린다(여러 덱을 번갈아 재던 날에는 ±3fps 쯤이었다). 이상하면 그 장만 한 번 더 잰다.
- `sweep` 은 `pointermove` · `mousemove` · `over` · `out` 을 그 자리의 요소에 스크립트로 보내는 것이다. CSS 의 `:hover` 는 켜지지 않는다. `:hover` 의 전환은 직접 본다.
- 눌러 보는 동작(`testClicks`)의 매끄러움은 이 명령이 아니라 진짜 빌드의 `fps during the test actions` 에 나온다.
- 순서: 3장의 목록으로 비싼 것을 먼저 걷어낸다 → `check-html.ps1` 그림으로 모양이 그대로인지 본다 → `smooth.ps1` → `SLOW` 인 장을 고친다(원인을 모르면 6장) → 그 장만 다시 잰다 → 진짜 빌드.
  횟수를 아낀다: 고칠 것을 모아서 한 번에 고치고 잰다.

## 5. 미리 알려 주는 경고

**페이지 검사** (`check-html.ps1`, 그리고 빌드의 페이지 준비 단계). 페이지 원본에서 무거운 작성법을 찾아 알린다. PowerPoint 없이 몇 초면 나온다. **재는 것이 아니라 원본에서 찾는 것이다.**

```
    note: heavy in the slide show: N finding(s) in the page source that cost frames there (a page fills the screen: devicePixelRatio is 3 on a 4K display). They are hints, not measurements: smooth.ps1 measures.
    warn  [perf-backdrop-filter] source line N: backdrop-filter: blur() blurs what lies behind the element again whenever that changes (scrolling, anything that moves under it), and at 4K the blur is 3 times as wide: use a nearly opaque background instead (rgba(..., .9)), or a still gradient that is drawn blurred. (references/smooth.md)
          > <그 줄의 원본>
```

줄 번호는 **쓴 그대로의 원본**의 것이다(`source line N`. 여러 곳이면 쉼표로 이어 여덟 줄까지). 페이지가 건 로컬 CSS·JS 파일에서 찾은 것은 `파일이름 line N` 으로 나온다.

| 경고 | 무엇을 찾았나 | 바꾸는 법 |
|---|---|---|
| `perf-canvas-dpr` | 캔버스를 그리는 스크립트(`getContext(`, WebGL 렌더러)가 크기나 배율을 `devicePixelRatio` 로 정하면서 상한이 없다 | `Math.min(devicePixelRatio \|\| 1, 2)` (`PH.dpr(2)`). 빛·입자·부드러운 그라디언트는 1~1.5 |
| `perf-backdrop-filter` | `backdrop-filter` 에 `blur()` (CSS, 또는 스크립트의 `style.backdropFilter = "blur(…)"`) | 거의 불투명한 배경(`rgba(…, .9)`), 흐리게 그려 둔 정지 그라디언트 |
| `perf-filter-anim` | `blur()` 가 든 `filter` 를 `@keyframes` 로 움직이거나, 그 요소의 `filter` 에 `transition` 을 걸었다 | `opacity` · `transform` 을 움직인다(한 번 흐려 둔 사본을 나타나게), 부드러운 모양은 `radial-gradient` 로 |
| `perf-gradient-follow` | `radial-gradient` / `conic-gradient` 의 위치(`at …`)가 CSS 변수이고, 포인터 이동(`pointermove` / `mousemove`)을 듣는 스크립트가 그 변수를 쓴다 | 빛을 따로 한 번 그려 두고 `transform: translate3d(x, y, 0)` 로 옮긴다 |
| `perf-blend` | `mix-blend-mode` (`normal` 이 아닌 값) | 정지한 바탕 위의 정지한 요소에만, 아니면 섞인 색을 직접 적는다 |
| `perf-font-weight-anim` | `@keyframes` 안의 `font-weight` / `font-variation-settings` | 두 굵기를 겹쳐 `opacity` 로 오가거나, 한 번만 짧게 |
| `perf-many-will-change` | `will-change` 를 준 곳이 8군데를 넘는다(CSS 와 스크립트의 `.willChange =` 를 합쳐) | 실제로 움직이는 작은 요소 몇 개에만 |
| `perf-transition-all` · `perf-shadow-blur` · `perf-large-motion` | (전부터 있던 것. 기존 엔진용으로 준비하고 그릴 때의 검사다) `transition: all`, 흐림이 큰 그림자, 큰 요소의 움직임 | 움직일 속성만 적는다, 그림자를 줄인다, 작은 것만 움직인다 |

- 읽지 않는 것: `kit` 폴더의 파일(키트), 300KB 가 넘는 파일(라이브러리), 2000자가 넘는 줄(줄인 코드·자료). 주석 안의 글자는 세지 않는다.
- 끄는 법: 그 페이지에 주석 한 줄. `<!-- ppt-html-allow: perf-blend -->` (여러 개는 띄어서 적는다). 좁은 면이라 괜찮다고 **재서 확인한** 규칙만 끈다.
- 여러 장이 함께 쓰는 파일(공통 CSS·JS)의 경고는 한 번의 빌드에서 **처음 나온 장에 한 번만** 나온다. 뒤의 장에는 `note: N finding(s) in files shared with earlier pages are not repeated (see above): 파일이름, …` 한 줄이 대신 나온다. 그 파일을 고치면 모든 장이 함께 고쳐진다. 페이지 자신의 원본(`source line N`)의 경고는 장마다 나온다.
- 경고가 하나라도 있으면 `check-html.ps1` 이 끝에 `The [perf-...] lines name what may stutter in the slide show; they are hints from the page source, not measurements. …` 를 덧붙인다.

확실한 것만 잡는 검사다. 경고가 없다고 매끄럽다는 뜻은 아니고(스크립트가 프레임마다 그리는 것, 겹친 층의 수는 원본만 봐서는 모른다), 경고가 있어도 좁은 면이면 괜찮을 수 있다. 판정은 재서 한다.

**빌드 보고** (`html2ppt.ps1` 의 쇼 시험, 최신 엔진). 나타날 때나 눌러 보는 동안 **55fps 미만**이거나 가장 긴 프레임이 **100ms 를 넘으면** 그 장에 한 줄이 붙고, 프레임을 잰 장이 있으면 빌드 끝에 `Smoothness:` 한 줄이 나온다:

```
      warn: slide N stutters (F fps, longest frame M ms). Measure it with smooth.ps1 (references/smooth.md).
Smoothness: K of N slide(s) stutter in this test (slide A, B): under 55 fps or a frame over 100 ms. Measure with smooth.ps1 (references/smooth.md).
Smoothness: none of the N slide(s) stuttered while appearing or during the test actions. Idle time, a moving pointer and scrolling are not part of this test: smooth.ps1 measures them (references/smooth.md).
```

(둘째와 셋째는 둘 중 하나가 나온다.) 이 시험은 "나타날 때"와 "눌러 보는 동안"만 본 것이다. 가만히 둘 때, 마우스가 움직일 때, 스크롤할 때는 `smooth.ps1` 이 잰다. 경고가 없어도 움직임이 많은 덱은 한 번 잰다.

**모양은 브라우저가 찍은 그림으로 판단한다.** 숨은 쇼의 창 캡처(`show_slide_NN.png`)는 `backdrop-filter` 를 쓴 층, 열린 `<dialog>`, WebGL 위의 글자를 **빠뜨리고 찍을 때가 있다.**
같은 순간을 브라우저가 스스로 찍은 `page_slide_NN.png` 는 온전했다. 최신 엔진의 빌드 보고가 장마다 그 경로를 적는다(`browser's own picture: …`). 창 캡처에서 무언가 빠져 보인다고 페이지를 고치지 않는다. **항상 `page_slide_NN.png` 를 본다.**
빌드는 두 그림을 견주어 크게 다르면 `note: the window capture misses layers that the browser's own picture has (backdrop-filter, dialog, WebGL). Trust page_slide_NN.png.` 를 내지만, 이 줄이 없다고 창 캡처가 온전하다는 뜻은 아니다(8장).

## 6. 원인을 모를 때: 하나씩 끄며 잰다

추측으로 고치지 않는다. 느린 장 **하나만** 넣은 job 파일을 덱 폴더에 따로 만들고, `testClicks` 의 `eval` 로 요소를 하나씩 끄며 프레임을 잰다. 한 장이면 빌드가 70초쯤이다.

```json
{
  "out": "diag.pptm", "htmlDir": "pages", "web": false, "share": false, "engine": "modern",
  "pages": [ { "html": "05-blank.html" } ],
  "testClicks": [
    { "slide": 1, "eval": "(window.__m = function () { var n = 0, t0 = performance.now(); window.__r = '...'; requestAnimationFrame(function f(t) { n++; if (t - t0 < 1500) { requestAnimationFrame(f); } else { window.__r = Math.round(n * 1000 / (t - t0)); } }); return 'go'; }, window.__q = function (s, v) { [].forEach.call(document.querySelectorAll(s), function (e) { e.style.display = v; }); }, __m())", "wait": 2200 },
    { "slide": 1, "eval": "'A base: ' + __r", "wait": 100 },
    { "slide": 1, "eval": "(__q('#halo', 'none'), __m())", "wait": 2200 },
    { "slide": 1, "eval": "'B halo off: ' + __r + (__q('#halo', ''), '')", "wait": 100 },
    { "slide": 1, "eval": "(__q('.glass', 'none'), __m())", "wait": 2200 },
    { "slide": 1, "eval": "'C glass off: ' + __r + (__q('.glass', ''), '')", "wait": 100 }
  ]
}
```

- 첫 줄이 도구 둘을 페이지에 심는다: `__m()` 은 1.5초 동안 프레임을 세어 `__r` 에 초당 프레임을 적고, `__q(선택자, 값)` 은 그 요소들의 `display` 를 바꾼다. 그 뒤로는 "끄고 잰다 → 값을 읽고 다시 켠다"를 요소마다 되풀이한다.
- 빌드 보고에 `eval: 식 => 값` 으로 나온다(값은 `A base: …`, `B halo off: …` 처럼 이름표와 초당 프레임). **끄면 숫자가 올라가는 것이 원인이다.**
- 끄는 방법은 바꿔도 된다: 애니메이션만 멈추기(`e.style.animation = 'none'`), 클래스 떼기, 캔버스 루프 멈추기. 마우스가 움직일 때만 느린 장이면 `eval` 대신 끌기(`"to"`)나 누르기 동작을 사이에 넣는다.
- 끝나면 그 job 파일과 `diag.pptm` 을 지운다.

## 7. 실측 예

기기 그림이 있는 표지에서, 기기의 **두께**를 기기 크기의 판 20장을 겹쳐 그렸더니 초당 30~48프레임이었다.
외곽선을 따라 세운 **얇은 띠 40개**로 바꾸자 60프레임이 됐다. 눈에 보이는 모양은 같다.
화면만 한 층 20장을 프레임마다 4K 로 겹쳐 그리던 것이 좁은 띠들로 바뀐 것이다(3장 다). 원인은 추측이 아니라 요소를 하나씩 끄며 재서 찾았다(6장).

## 8. 확인한 것과 못 한 것

확인한 것(2026-11-24, 이 PC 한 대: Windows 11, PowerPoint LTSC 2024 64비트, 4K 화면, **숨은 슬라이드 쇼**, 최신 엔진):
- 숨은 쇼의 창이 1280 × 720 이고 `devicePixelRatio` 가 3 이라는 것.
- 빌드 보고의 평균(나타날 때, 눌러 보는 동안)이 55~60 으로 통과한 덱들을 네 상황으로 다시 쟀더니 스크롤 중 37fps 인 장, 가만히 둘 때·마우스가 움직일 때 50~317ms 짜리 프레임이 있는 장이 여럿 나왔다는 것.
- 7장의 예, 그리고 3장의 바꾸는 법으로 고친 덱들에서 `SLOW` 인 장이 줄어든 것(여러 항목을 함께 고친 뒤 잰 것이다. 항목 하나하나의 효과를 따로 잰 것은 7장의 예뿐이다).
- 키트의 `PH.dpr` · `PH.loop` 가 두 엔진의 **페이지 검사**(`check-html.ps1`)와 숨은 쇼(최신 엔진, 2장짜리 덱)에서 동작하는 것: 나타남 신호를 보내면 루프가 돌고, 떠남 신호 뒤에는 한 프레임도 그리지 않는다.
- 페이지 검사의 일곱 규칙(5장): 일곱 가지가 다 든 페이지에서 전부 나오고, 닮았지만 해당하지 않는 페이지와 스킬의 예시 페이지들에서는 하나도 나오지 않는 것.
- `smooth.ps1` 의 출력과 종료 코드(가짜 빌드 출력을 물려서), 재는 코드 `perf-probe.txt`(창 없는 Edge 에서).
- 숨은 쇼에서 `smooth.ps1` 을 2장짜리 시험 덱에 돌린 것: 일부러 무겁게 만든 장(화면 전체 캔버스를 프레임마다 다시 그림)은 `SLOW appear,idle,sweep,scroll`(가만히 둘 때 17.9fps, 스크롤 19.4fps), 가벼운 장은 `ok`(네 상황 모두 60fps, 가장 긴 프레임 17ms), `RESULT: 1 of 2 slide(s) need work`, 종료 코드 5, 85초. `-Slides "2"` 는 그 장만 재고 종료 코드 0, 54초.
- 창 캡처가 층을 빠뜨렸다는 `note: the window capture misses layers …` 줄이 실제 쇼에서 나오는 것: 7장짜리 덱의 빌드에서 유리 메뉴(`backdrop-filter`)가 있는 두 장에 나왔다.

확인 못 한 것:
- 창 캡처 판정이 얼마나 자주 틀리는지. 판정(144칸으로 나눠, 창 캡처와 다른 칸 수에서 브라우저 그림 두 장 사이에 다른 칸 수를 뺀 것이 4 이상)은 쌓아 둔 그림 632쌍으로 맞췄고 실제 쇼에서는 위의 두 장에서만 봤다. 얇은 차이는 놓친다. 그래서 모양은 이 줄과 상관없이 `page_slide_NN.png` 로 판단한다.
- **사용자의 화면에서 사람이 본 매끄러움.** 여기의 숫자는 전부 숨은 쇼에서 페이지가 스스로 센 프레임이다. "끊긴다"는 말은 사용자가 실제 화면에서 본 것이고, 고친 뒤의 모습을 실제 화면에서 다시 확인하지는 못했다.
- 다른 PC, 다른 그래픽 장치, 4K 가 아닌 화면(FHD 의 1.5배는 계산이다), 발표자 도구 두 화면.
- CSS `:hover` 가 일으키는 끊김(재는 도구가 켜지 못한다), 소리·동영상이 도는 장.
- 기존 엔진(IE11)에는 이 문서의 기준이 맞지 않는다. 그 엔진의 규칙과 실측은 `kit.md` 4장, `ie11-rules.md` 에 있다.

