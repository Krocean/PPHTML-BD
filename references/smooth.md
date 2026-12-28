# 끊기지 않게 만들기

움직임·캔버스·흐림·스크롤이 있는 장을 쓰기 전에, 그리고 "끊긴다"는 말을 들었을 때 읽는다. 요점은 셋이다: **쇼는 4K 로 돈다 · 평균이 아니라 긴 프레임을 본다 · 추측하지 말고 잰다.**

## 1. 쇼는 4K 로 돈다

- 창은 1280 × 720 CSS px 이지만 쇼는 그것을 화면 크기로 확대해 그린다. 4K 화면에서는 **`devicePixelRatio` 가 3**, 한 프레임이 3840 × 2160 = **830만 화소**다. 노트북 창에서 가볍던 효과가 9배 넓이를 칠한다. 어떤 화면에서 발표할지 모르면 4K 를 기준으로 쓴다.
- 기능에는 제한이 없다. 유리 효과도 WebGL 도 돈다. 다만 **넓은 면을 프레임마다 다시 칠하는 것**은 프레임을 놓친다.
- 평균은 믿을 것이 못 된다. 평균 60 인데 가끔 50~300ms 로 길어지는 한 프레임이 눈에는 "뚝"으로 보인다. 나타나는 순간, 누르는 순간, 스크롤과 마우스 이동 중에 많다.

## 2. 재기

```sh
pptm.py 내덱 --smooth                  # 장마다 7초쯤. 한 장만 재려면 그 HTML 파일을 준다
```

장마다 네 상황을 4K 배율로 잰다: 나타날 때(1.7초), 가만히(1초), 마우스가 돌아다닐 때(2초), 스크롤할 때(2초).

```
  slide 2 02-blank.html: smooth, 60 pictures/s
  slide 3 03-blank.html: SLOW at rest 45/s, longest wait 83 ms; scrolling 38/s, longest wait 117 ms
```

**기준**: 모든 상황에서 57/s 이상, 가장 긴 프레임 50ms 이하, 25ms 를 넘는 프레임 2개 이하. `SLOW` 가 하나라도 있으면 종료 코드 1.

- `(the kit had to switch the motion off)` 는 키트가 너무 느려서 움직임을 스스로 껐다는 뜻이다(`ph-lite`). 멈춰 선 페이지의 숫자이니 매끄럽다는 근거가 못 된다. 나타나는 첫 1초를 가볍게 한다.
- **컴퓨터가 한가할 때 잰 값만 믿는다.** 다른 빌드가 돌 때 잰 숫자는 흔들린다. 그래픽 장치가 없는 곳(서버, 컨테이너)에서는 실제보다 나쁘게 나온다.
- 재지 못하는 것: CSS `:hover` 의 전환, 눌렀을 때의 움직임, 사람 눈에 보이는 실제 화면. 겨우 60 인 장은 실제 화면에서 끊길 수 있으니 통과한 장에서도 3장의 비싼 것은 걷어낸다.
- **원인을 모를 때는 하나씩 끄며 잰다.** 의심 가는 요소를 `display: none` 으로 끈 사본을 만들어 나란히 잰다(`pptm.py a.html a-빛끔.html a-유리끔.html --smooth`). 끄면 숫자가 올라가는 것이 원인이다.

## 3. 무엇이 비싼가, 어떻게 바꾸나

느낌은 그대로 두고 구현을 가볍게 바꾼다. 기본은 하나다: **작은 요소의 `transform` 과 `opacity` 만 움직인다.**

| 비싼 것 | 이렇게 바꾼다 |
|---|---|
| `devicePixelRatio` 를 그대로 곱한 캔버스 (3배) | `Math.min(devicePixelRatio, 2)` 배, 빛·구름·입자처럼 흐릿한 것과 WebGL 전체 화면은 1~1.5배. 키트의 `PH.dpr(2)` |
| `backdrop-filter: blur()` (뒤가 바뀔 때마다 다시 흐린다) | 거의 불투명한 배경 `rgba(…, .9)`, 또는 처음부터 흐리게 그린 정지 그라디언트 |
| 큰 요소의 `filter: blur()`, 흐림에서 또렷해지는 등장 | `radial-gradient` 로 처음부터 흐리게 그린다. 등장은 `opacity` 로 |
| 마우스를 따라가는 빛 `radial-gradient(… at var(--x) var(--y))` | 미리 그린 둥근 빛 요소 하나를 `translate3d(x, y, 0)` 로 옮긴다 |
| `width` `height` `top` `left` `box-shadow` `filter` `clip-path` `background-position` 의 애니메이션 | `transform` · `opacity` 로 같은 모양을 낸다. 그림자는 따로 그려 두고 `opacity` 만 바꾼다 |
| `mix-blend-mode`, 움직이는 요소의 `mask-image` | 정지한 요소에만 쓰거나 섞인 색을 직접 적는다 |
| 화면만 한 층 여러 장 (전체 화면 캔버스 여러 개, 3D 로 쌓은 판) | 한 장으로 모으거나 좁은 띠로 나눈다. 4K 한 층이 33MB 다 |
| 끝없는 SVG `stroke-dashoffset`·SMIL, 흐르는 그라디언트 글자 | 한 번만 그리고 멈추거나 작은 SVG 로 나눈다 |
| 글자 굵기 물결 (`font-weight`, `font-variation-settings`) | 두 굵기를 겹쳐 놓고 `opacity` 로 오간다 |
| 조상의 CSS 변수를 프레임마다 바꾸기 | 움직일 요소에 직접 `transform` 을 준다 |
| `will-change` 를 여기저기 | 실제로 움직이는 작은 요소 몇 개에만 |

**스크립트**
- `requestAnimationFrame` 루프는 **하나**로 모으고 `ppthide` 에서 멈춘다(키트의 `PH.loop`). 스크롤해서 안 보이는 캔버스는 그리지 않는다.
- `pointermove` 는 좌표만 적어 두고 화면은 프레임마다 한 번만 고친다. 처리기 안에서 `getBoundingClientRect` 를 매번 부르지 않는다.
- 캔버스에서 `shadowBlur`, `ctx.filter`, 프레임마다 새 그라디언트, 수천 개의 `arc` 를 쓰지 않는다. 점 하나를 미리 그려 `drawImage` 로 찍는다.
- 누르는 순간 수백 개의 노드를 만들지 않는다. 미리 만들어 두고 클래스만 바꾼다.
- 첫 0.3초에 일이 몰리지 않게 한다. 무거운 준비는 첫 프레임 뒤로 미룬다. 등장은 하나씩이 아니라 묶음으로.
- 스크롤 처리기는 `{ passive: true }`. 스크롤 연동 애니메이션은 `transform`·`opacity` 만. 긴 페이지의 구역에는 `content-visibility: auto`.
- 숫자 굴리기는 폭이 변해 주변을 밀지 않게(`font-variant-numeric: tabular-nums`).

```js
const c = document.querySelector("canvas"), g = c.getContext("2d");
let k, on = 0;
const size = () => { k = Math.min(devicePixelRatio, 2); c.width = c.clientWidth * k; c.height = c.clientHeight * k; g.setTransform(k, 0, 0, k, 0, 0); };  // 좌표는 CSS px 그대로
const draw = t => { /* 그리기 */ if (on) on = requestAnimationFrame(draw); };
size(); draw(0);                                    // 처음 화면은 바로
addEventListener("resize", size);
addEventListener("pptshow", () => { size(); if (!on) on = requestAnimationFrame(draw); });
addEventListener("ppthide", () => { cancelAnimationFrame(on); on = 0; });
```

## 4. 미리 알려 주는 경고

`--check` 와 빌드는 페이지 원본에서 무거운 작성법을 찾아 `[perf-…]` 로 알린다. **재는 것이 아니라 글자를 찾는 것이다**: 경고가 없다고 매끄러운 것은 아니고, 좁은 면이면 경고가 있어도 괜찮을 수 있다.

`perf-backdrop-filter` · `perf-blend` · `perf-filter-anim` · `perf-font-weight-anim` · `perf-gradient-follow` · `perf-many-will-change` (고치는 법은 3장의 표)

재서 괜찮다고 확인한 것은 그 페이지에 한 줄로 끈다: `<!-- ppt-html-allow: perf-blend -->` (여러 개는 띄어서).

## 5. 실제로 있었던 일

- 기기 그림의 **두께**를 기기 크기의 판 20장을 겹쳐 그렸더니 30~48/s 였다. 외곽선을 따라 세운 얇은 띠 40개로 바꾸자 60/s 가 됐다. 눈에 보이는 모양은 같다. 원인은 요소를 하나씩 끄며 재서 찾았다.
- 평균 55~60 으로 통과한 덱을 본 사용자가 "전부 끊긴다"고 했다. 네 상황으로 다시 재 보니 스크롤 중 37/s 인 장, 50~317ms 짜리 프레임이 있는 장이 여럿이었다. 그래서 이 명령이 생겼다.
- PowerPoint 안에서 확인한 것: Windows 의 숨은 쇼(4K)에서 가볍게 쓴 장은 60/s, 실제 PowerPoint for Mac 에서도 60/s 였다. 사람이 자기 화면에서 본 매끄러움은 재지 못한다.
