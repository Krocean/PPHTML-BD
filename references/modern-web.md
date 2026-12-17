# 요즘 웹 그대로 쓰기 (최신 엔진)

v3부터 슬라이드 쇼 안의 페이지는 **Microsoft Edge 의 엔진(WebView2)** 으로 돈다. 그래서 페이지는 "PPT용 HTML"이 아니라 **그냥 웹 페이지**다.
요즘 브라우저에서 되는 것은 쇼 안에서도 된다. 변환도, 옛 엔진 규칙 검사도 거치지 않는다.
여기 적힌 것은 화면에 보이지 않는 실제 슬라이드 쇼에서 확인한 것이다(2026-11-20, Windows 11, PowerPoint LTSC 2024, Edge 157). 확인하지 못한 것은 맨 끝에 적었다.

**기능의 제한은 없지만, 쇼는 4K 로 돈다.** 창은 1280 × 720 CSS px 인데 `devicePixelRatio` 가 3 이라 한 프레임이 830만 화소다(2026-11-24 에 숨은 쇼에서 확인).
"되느냐"와 "매끄러우냐"는 다른 문제다: 여기 적힌 기법은 전부 돌지만, 넓은 면을 프레임마다 다시 칠하게 쓰면 끊긴다.
움직임·캔버스·흐림·스크롤이 있는 장을 쓰기 전에 **`smooth.md`** 를 읽고, 쓴 뒤에는 `smooth.ps1` 로 잰다.

## 목차
1. 엔진이 둘이다
2. 페이지를 쓸 때 아는 것 셋 (창 크기, 파일 하나, 슬라이드 쇼와의 약속)
3. 슬라이드 쇼와 이어지는 것 (`pptHtml`, 이벤트, 키와 휠)
4. 움직임과 소리
5. 한 파일로 들어간다는 것 (라이브러리, 모듈, 자료)
6. 발표 도구를 자유 페이지에 쓰기
7. 대비용 기존 엔진
8. 쇼 시험으로 눌러 보기
9. 써 볼 만한 것들 (예시 덱의 어느 장에 있는지)
10. 남는 제약, 확인한 것과 못 한 것

## 1. 엔진이 둘이다

| | 최신 엔진 (기본) | 기존 엔진 (대비용) |
|---|---|---|
| 무엇 | Edge WebView2 (Chromium) | Internet Explorer 11 브라우저 컨트롤 |
| 페이지 | 쓴 그대로 | 자동 변환한 사본 (안 되는 페이지는 사본이 없다) |
| 움직임 | 가볍게 쓴 장은 실측 초당 60프레임. 쇼가 4K 라 무겁게 쓰면 끊긴다(4장) | 실측 33~54프레임, 큰 것은 움직이지 않게 써야 함 |
| 어디에 있나 | Windows 11 기본, 요즘 Windows 10·Office·Edge 에 포함 | 모든 Windows |
| 언제 쓰이나 | 그 PC 에 WebView2 가 있으면 항상 | WebView2 가 없거나 뜨지 않을 때 스스로 |

발표 파일(`.pptm`) 안에는 장마다 두 벌이 들어간다: 쓴 그대로의 페이지와, 기존 엔진용 사본(만들 수 있을 때만). 쇼가 시작될 때 호스트가 최신 엔진을 먼저 띄워 보고, 안 되면 기존 엔진으로, 그것도 안 되면 정지 그림으로 남는다.
**그러니 페이지는 최신 엔진만 생각하고 쓴다.** 기존 엔진에서도 돌아야 하는 자료(오래된 PC 가 많은 곳에 보낼 때)만 7장을 본다.

## 2. 페이지를 쓸 때 아는 것 셋

**창 크기.** 페이지는 항상 같은 크기의 브라우저 창으로 보인다: 영역의 pt × 4/3 CSS px. 16:9 슬라이드 전체면 **1280 × 720**.
발표 화면이 노트북이든 4K 든 그 크기의 창이 화면에 맞게 확대될 뿐이다(글자·선은 또렷하다). 반응형으로 쓸 필요는 없고, 그 창에서 보기 좋으면 된다.
`vw` `vh` `clamp()` 미디어 쿼리·컨테이너 쿼리는 모두 그 창을 기준으로 동작한다.

**길이는 자유.** 한 화면(720px)에 맞춰도 되고, 더 길게 써서 **슬라이드 안에서 스크롤**하게 해도 된다(휠, 터치, Space, PageDown). 슬라이드의 정지 그림은 맨 위 화면이다.

**파일 하나.** 빌드가 페이지가 쓰는 로컬 파일(CSS, JS, 그림, 글꼴)을 페이지 안으로 넣는다. 서버가 없으므로 페이지 밖의 파일을 실행 중에 읽어 오지는 못한다(5장).

출발점: `new-deck.ps1 -Blank N` 이 만드는 빈 페이지(`assets/page-blank.html`). `<html class="ph-free">` 는 키트의 고정 틀을 끄는 표시다. 그 파일의 `<style>` 과 `<body>` 는 통째로 바꿔도 된다. 키트를 아예 쓰지 않는 페이지도 된다(키트 줄을 지운다).

## 3. 슬라이드 쇼와 이어지는 것

빌드가 모든 페이지에 넣어 주는 것(키트와 상관없이 항상 있다):

```js
pptHtml.next(); pptHtml.prev(); pptHtml.gotoSlide(3);   // 슬라이드 넘기기 (다음 단계의 애니메이션도 PowerPoint 가 한다)
window.addEventListener("pptshow", fn);                 // 이 장이 화면에 나올 때마다 (처음 포함)
window.addEventListener("ppthide", fn);                 // 화면에서 나갈 때
pptHtml.saveState(text); pptHtml.loadState();           // 발표 자료 안에 남길 글자(고친 내용, 고른 값). 저장하면 파일에 남는다
pptHtml.addShapes(spec, "here" | "new" | 3);            // 쇼 중에 PowerPoint 도형을 만든다(최신 엔진. 다른 곳에서는 false). 답은 "pptshapes" 이벤트: shapes.md 5장
pptHtml.engine;                                         // "modern" | (기존 엔진과 웹 버전에서는 없음: 어디서 도는지는 host 로 가린다)
pptHtml.host;                                           // "powerpoint" | "web"(웹 버전) | "preview"(빌드 중) | "native"(Mac 공유본: 넘기기는 아무 일도 안 함, mac-powerpoint.md)
pptHtml.deck;                                           // { n, total, slides: [{ n, title, thumb }] }
pptHtml.keepKeys = true;                                // 아래의 키·휠 전달을 끈다(게임, 단축키가 많은 화면)
```
옛 방식(`window.pptHtmlOnShow = function () {}` / `pptHtmlOnHide`)도 그대로 불린다. `pptshow`·`ppthide` 는 최신 엔진, 기존 엔진, 웹 버전, Mac 의 블록 모두에서 온다.

`saveState` 는 **한 장에 글자 하나**다. `PH.deck()` 을 부른 장(빈 페이지의 기본)에서는 발표 도구가 그 자리를 쓴다(고친 글자와 `PH.keep` 의 값을 한 덩어리로 저장한다). 그런 장에서 `saveState` 를 직접 부르면 서로 덮어쓰니, 값은 `PH.keep(이름, 값)` / `PH.kept(이름, 기본값)` 으로 남긴다. `saveState` 를 직접 쓰는 것은 `PH.deck()` 이 없는 장에서만.

**나타남·떠남을 받는 법.** 3.4 부터 세 곳 모두(쇼의 최신 엔진, 쇼의 기존 엔진, 브라우저로 여는 웹 버전 `.html`)에서 같은 순서로 온다:
페이지의 **함수** `window.pptHtmlOnShow()` / `pptHtmlOnHide()` 를 먼저 부르고, 이어서 **이벤트** `pptshow` / `ppthide` 를 낸다.
(3.3 까지는 최신 엔진과 Mac 의 블록만 이벤트를 냈고, 웹 버전과 기존 엔진은 함수만 불렀다. `pptshow` 만 듣는 페이지는 그 두 곳에서 신호를 받지 못했다.
이벤트만 듣는 장으로 숨은 쇼의 두 엔진과 웹 버전에서 확인했다(2026-12-03).)
- 처리기는 **한쪽에만** 단다: `window.addEventListener("pptshow", start)` 나 `window.pptHtmlOnShow = start` 가운데 하나. 양쪽에 달면 한 번의 나타남에 두 번 불린다.
- 키트를 쓰는 페이지는 `PH.onShow(fn)` / `PH.onHide(fn)` / `PH.loop(fn)` 을 쓴다. 신호가 함수로 오든 이벤트로 오든 키트가 한 번만 처리하므로, 한 번의 나타남에 한 번만 불린다.
- 키트와 `window.pptHtmlOnShow` 를 함께 쓸 때: 키트(3.4부터)는 그 함수를 덮어쓰지 않는다. 키트보다 먼저 단 처리기는 키트의 일 뒤에 이어서 불리고, 키트 뒤에 페이지가 그 함수를 바꿔도 키트의 일은 빠지지 않는다(`kit.md` 9장).
  (3.3 까지의 키트는 덮어썼다. 같은 이름으로 처리기를 단 페이지가 웹 버전에서 빈 화면이 된 일이 있다.)
- 처음 화면을 그리는 일은 나타남 신호를 기다리지 말고 불러올 때 바로 한다. 신호에서는 "다시 시작"만 한다(정지 그림이 비지 않게).

**키.** 페이지에 포커스가 있을 때:
- `←` `→` `Esc` 는 슬라이드 쇼로 간다(넘기기, 끝내기).
- `Space` `PageDown` `PageUp` `↑` `↓` `Home` `End` 는 **스크롤할 것이 있으면 페이지가 쓰고**, 없으면 슬라이드 쇼로 간다.
- 입력창·`contenteditable` 안에서는 아무것도 가로채지 않는다(`Esc` 는 입력에서 빠져나온다). 단추 위의 `Space` 는 단추를 누른다.
- 페이지가 `preventDefault()` 한 키는 건드리지 않는다. 그 밖의 글자 키는 전부 페이지 것이다(단축키를 만들어도 된다).
- 브라우저 자신의 단축키(F5, Ctrl+R/P/F, Ctrl+확대, Alt+←)는 꺼 두었다. 오른쪽 단추 메뉴도 없다(직접 `contextmenu` 를 만들 수는 있다).

**휠.** 스크롤할 것이 있으면 스크롤, 없으면 보통의 슬라이드 쇼처럼 다음/이전 슬라이드. 페이지가 휠을 직접 쓰면(`preventDefault()`) 건드리지 않는다.

**웹 버전(`.html`)의 키는 다르다.** 뷰어가 `←` `→` `↑` `↓` `PageUp` `PageDown` `Home` `End` `Space` `Enter` `Esc` 와 `F`(전체 화면) `G`(목록) `N`(메모)을 스크롤할 것이 있든 없든 가져간다(입력창 안에서는 가져가지 않는다). 웹 버전에서도 이 키를 페이지가 써야 하면 `pptHtml.keepKeys = true` 를 둔다.

**입력.** `<input>` `<textarea>` `<select>` `contenteditable`, 끌기(pointer events), `<dialog>`, `popover` 가 그대로 된다.

## 4. 움직임과 소리

- CSS 애니메이션·전환, Web Animations, `requestAnimationFrame`, 캔버스, WebGL 모두 쓸 수 있다. "큰 것은 아예 움직이지 않는다"는 규칙은 **기존 엔진의 것**이다.
- **다만 쇼는 4K 로 돈다**(`devicePixelRatio` 3, 한 프레임 830만 화소). 예전 문서의 "제한 없음, 실측 60프레임"은 예시 덱 몇 장의, 나타날 때와 눌러 보는 동안의 **평균**이었다(가만히 둘 때·마우스가 움직일 때·스크롤할 때는 재지 않았고, 평균은 긴 프레임을 가린다).
  그 말대로 쓴 덱들이 빌드에서는 평균 55~60 으로 통과했는데 사용자는 "전부 끊긴다"고 했다. 다시 재 보니 스크롤 중 37fps 인 장, 50~317ms 짜리 프레임이 있는 장이 여럿이었다.
  비싼 것과 바꾸는 법은 `smooth.md` 3장에 있다. 줄이면:
  - 움직이는 것은 **작은 요소의 `transform` 과 `opacity`** 로. `filter` · `box-shadow` · `width` · `background-position` 을 움직이지 않는다.
  - `backdrop-filter`, 큰 `filter: blur()`, `mix-blend-mode`, 화면만 한 층 여러 장은 4K 에서 비싸다. 거의 불투명한 배경, 처음부터 흐리게 그린 그라디언트로 같은 느낌을 낸다.
  - 마우스를 따라다니는 빛은 그라디언트의 위치를 바꾸지 말고(그 면 전체를 다시 칠한다) 미리 그린 빛 요소를 `transform` 으로 옮긴다.
  - **캔버스·WebGL 은 `devicePixelRatio` 를 그대로 곱하지 않는다.** 2배까지만, 흐릿한 것은 1~1.5배:

    ```js
    var k = Math.min(window.devicePixelRatio || 1, 2);           // 키트를 쓰면 PH.dpr(2)
    canvas.width = Math.round(canvas.clientWidth * k); canvas.height = Math.round(canvas.clientHeight * k);
    ctx.setTransform(k, 0, 0, k, 0, 0);                          // 좌표는 CSS px 그대로
    ```
  - `requestAnimationFrame` 루프는 하나로 모으고 `ppthide` 에서 멈춘다(키트를 쓰면 `PH.loop(fn)`).
- 쓴 뒤에는 잰다: `smooth.ps1 -Job …` 이 장마다 나타날 때 · 가만히 둘 때 · 마우스가 움직일 때 · 스크롤할 때의 프레임과 가장 긴 프레임을 낸다(`smooth.md` 4장). `check-html.ps1` 은 무거운 작성법을 `warn [perf-…]` 로 미리 알려 준다.
- **가변 글꼴의 굵기를 부드럽게 움직이는 효과**(`font-variation-settings` · `font-weight` 애니메이션)는 쇼에서 계단처럼 끊겨 보인다: 빌드가 글꼴을 페이지가 쓴 굵기마다 따로 잘라 넣기 때문이다(다섯 단계로 끊긴 일이 있다). 프레임마다 글자를 다시 짜는 비싼 효과이기도 하다. 두 굵기를 겹쳐 놓고 `opacity` 로 오간다.
- 다음 장의 페이지는 **미리 불러 둔다**(넘기는 순간 바로 보이게). 그래서 처음 들어올 때의 CSS 애니메이션이 화면에 나오기 전에 끝나 버리지 않도록, 페이지는 **처음 화면에 나올 때까지 CSS 애니메이션을 멈추고 있다가** 나오는 순간 시작한다. 따로 할 일은 없다.
- 그 장으로 **다시 돌아왔을 때** 또 움직이게 하려면 `pptshow` 에서 직접 한다(숫자 다시 세기, 클래스 뗐다 붙이기, 스크롤 맨 위로).
- 화면 밖의 페이지는 그리지 않는다(`requestAnimationFrame` 이 쉰다). 타이머는 느리게 돈다. 화면에서 나가면 재생 중인 `<video>` `<audio>` 는 멈추고 돌아오면 이어진다.
- 소리와 동영상이 누르지 않아도 재생을 시작할 수 있도록 엔진을 띄운다(발표에서는 그것이 자연스럽다). 재생 자체는 아직 확인하지 못했다.

## 5. 한 파일로 들어간다는 것

| 쓰려는 것 | 방법 |
|---|---|
| 내 CSS / JS 파일, 그림, 글꼴, 소리, 동영상 | 상대 경로로 걸면 빌드가 페이지 안으로 넣는다. 글꼴은 쓰인 글자만 잘라 넣는다. 사이트 뿌리에서 적은 주소(`/assets/app.js`, 번들러의 기본)는 페이지 폴더나 그 위 폴더에서 찾는다 |
| 라이브러리 (GSAP, D3, Three.js, Chart.js …) | 그 파일을 덱 폴더에 두고 `<script src="lib/…">` 로. 인터넷 주소(CDN)로 걸면 되기는 하지만 발표장에 인터넷이 없으면 안 열린다(보고에 `warn needs internet`) |
| ES 모듈 | 된다. 다른 파일을 `import` 하는 모듈(`import … from "./util.js"`, `export … from`, `import("./page.js")`)도 그 파일들을 페이지 안에 넣고 import map 으로 잇는다(아래 "실행 중에 부르는 파일"). 패키지 이름으로 부르는 것(`import "three"`)은 페이지에 import map 을 적는다(로컬 파일을 가리키면 그것도 넣는다) |
| React / Vue / Svelte 로 만든 화면 | 빌드 결과(`dist/index.html` 과 `/assets/…`)를 그대로 넣는다. 조각을 `import("./chunk.js")` 로 불러오는 것(코드 스플리팅)도 주소가 따옴표로 적혀 있으면 된다 |
| 자료 (JSON, CSV) | `fetch("data/items.json")` · `XMLHttpRequest` 로 읽어도 된다(아래). 페이지 안에 적어도 된다(`<script type="application/json">` 이나 변수: 기존 엔진까지 통하는 것은 이쪽뿐이다) |
| 큰 동영상 | 페이지에 넣으면 발표 파일이 그만큼 커진다. 짧게 줄이거나 인터넷 주소로 건다 |

### 실행 중에 부르는 파일

브라우저에서는 페이지 옆에 폴더가 있지만 발표 파일 안의 페이지에는 자기 자신뿐이다. 그래서 빌드가 페이지의 스크립트(걸린 `.js` 파일 포함)에서 **따옴표로 적힌 주소**를 읽어, 페이지 폴더에 실제로 있는 파일이면 페이지 안에 넣어 둔다(보고에 `note: N file(s) that the page loads while it runs were put inside the page: …`). 페이지가 그 주소를 부르면 `assets\harness-files.txt` 가 넣어 둔 파일을 내준다.

| 페이지가 쓰는 것 | 되는 조건 |
|---|---|
| `fetch("data/items.json")`, `XMLHttpRequest`, `new Audio("snd/a.wav")`, `new Worker("worker.js")` | 주소가 그대로 적혀 있다 |
| `img.src = "img/a.png"`, `setAttribute("src", …)`, `innerHTML = '<img src="img/a.png">'`, `el.style.backgroundImage = "url(img/a.png)"` | 위와 같다 |
| `"icons/" + name + ".png"`, `` `tiles/t-${n}.png` `` 처럼 만들어 붙이는 주소 | 앞부분(폴더, 또는 폴더 + 이름의 앞 글자)이 적혀 있고 그 폴더가 페이지 폴더 **아래**에 있다. 그 폴더에서 앞 글자가 맞는 파일을 모두 넣는다(이렇게 들어오는 것은 페이지마다 300개·24MB 까지. 넘으면 `note: … were NOT put inside the page` 로 알린다) |
| `<img data-src="img/a.png">` 같은 늦게 불러오기 | `data-…` 속성에 적힌 주소도 읽는다 |
| 모듈이 `import` 하는 파일 | 상대 주소(`./` `../` `/`)로 적혀 있다. 서로 `import` 하는 두 파일도 된다 |

안 되는 것: 주소 전체를 계산으로 만드는 것(폴더 이름조차 적혀 있지 않은 것. 파일 이름들을 스크립트에 목록으로 적어 두면 된다), Worker 안의 `importScripts("…")` 와 모듈 Worker 의 `import`, `import.meta.url` 로 만든 주소, 넣지 않는 종류의 파일(보고에 `not put inside the page (a file type the build does not embed)`).
기존 엔진(IE11)용 사본에는 이 표가 들어가지 않는다(`fetch` 와 모듈이 그 엔진에 없다). Mac 에서 직접 만드는 `portable_pptm.py` 도 같은 표와 import map 을 넣는다(`scripts/page_prep.py` 가 이 준비를 Python 으로 옮긴 것이다).

**PowerPoint for Mac 에서도 같은 값이 나온다**(실제 PowerPoint for Mac 16.115.2 에서 확인). Mac 의 블록은 페이지의 스크립트를 모두 보통 스크립트로 다시 만들어 넣고(모듈 스크립트가 모듈이 아니게 된다) `data:`·`blob:` 주소의 요청·스크립트·Worker 를 막는다(실측). 그래서 그곳에서는 연결 코드가 파일을 주소 없이 내주고 모듈을 직접 불러 돌린다(`how-it-works.md`). 페이지를 쓸 때 알아 둘 차이는 다섯 가지다. ① 이름으로 가져온 값은 가져온 때의 값이다. 나중에 바뀌는 값은 `import * as m` 으로 가져와 `m.값` 으로 읽거나 함수로 내보낸다. ② Worker 의 일은 Mac 에서 페이지의 스레드에서 돈다. 긴 계산은 잘게 나눈다. ③ 모듈 Worker 는 Mac 블록에서 되지 않는다. ④ 인터넷 주소의 모듈(`import … from "https://…"`)은 Mac 블록에서 되지 않는다. 파일로 내려받아 페이지 폴더에 두고 상대 주소로 가져온다. ⑤ Mac 블록에서는 모듈 스크립트 하나마다 `error` 이벤트가 한 번 난다(빌드가 넣은 표시가 보통 스크립트가 된 모듈 스크립트를 세운 것이다). `window.onerror` 로 화면에 오류를 띄우는 페이지는 `Script error.` 한 줄은 넘기게 쓴다.

### 그 밖에 빌드가 맞춰 주는 것

- `<script defer src>` 는 문서 끝에서, 적힌 순서대로 돈다(페이지 안에 넣은 스크립트에는 `defer` 가 통하지 않으므로 빌드가 `</body>` 앞으로 옮긴다. 보고에 `note: N deferred script(s) …`).
- 늦게 붙이는 스타일시트(`<link rel="preload" as="style" onload="this.rel='stylesheet'">`, `media="print" onload="this.media='all'"`)는 보통 스타일시트로 넣는다. `rel="alternate stylesheet"` 와 `disabled` 는 그 성질을 지킨 채 넣는다.
- `<base href="폴더/">` 는 그 폴더에서 파일을 찾고, `<base href="https://…">` 는 상대 주소를 그 사이트의 주소로 본다(`warn needs internet`).
- 서버용 `<meta http-equiv="Content-Security-Policy">` 는 뺀다(안에 넣은 파일을 막기 때문이다. 보고에 note).
- `<use href="icons.svg#id">` 의 SVG 파일은 페이지 안에 넣고 `#id` 로 잇는다. 로컬 페이지를 가리키는 `<iframe src="inner.html">` 은 그 페이지를 준비해 `srcdoc` 으로 넣는다(한 단계까지). `srcset` 만 있는 `<img>` 는 가장 큰 그림을 `src` 로 받는다.
- 페이지가 UTF-8 이 아니면(EUC-KR 등) 걸린 `.js` · `.css` 도 그 인코딩으로 읽는다. `<script charset>` 과 CSS 의 `@charset` 도 따른다.

### 주소와 저장소

페이지는 `https://ppt-html.example/…` 이라는 자기만의 주소로 열린다(이 PC 안에서만 통하는 이름). 그래서 보안 컨텍스트가 필요한 기능도 쓸 수 있고, 같은 덱의 페이지들은 `localStorage` 를 함께 쓴다.
단 `localStorage` 는 **그 PC 에만** 남는다. 파일과 함께 가야 하는 값은 `pptHtml.saveState` 로 남긴다.
주소가 덱마다 같으므로 같은 PC 의 **다른 덱과도** 저장소를 함께 쓴다(열쇠 이름에 덱의 이름을 넣는다). 그리고 쇼가 끝나도 남는다: 지난 쇼에서 바꾼 설정(어둡게/밝게 같은 것)으로 다음 쇼가 시작된다.
페이지 검사(`check-html.ps1`, 빌드의 준비 단계)도 페이지를 같은 주소에서 띄우고, 장마다 저장소를 비운 뒤 시작한다. 그래서 `localStorage` · 쿠키 · IndexedDB 를 쓰는 페이지가 쇼에서와 같이 돈다.
빌드의 쇼 시험은 시작할 때 빌드용 프로필의 저장소를 비우므로(`how-it-works.md` 3장) 앞 빌드의 값이 다음 빌드의 그림을 바꾸지 않는다. 발표하는 PC 의 프로필은 비우지 않는다.

## 6. 발표 도구를 자유 페이지에 쓰기

`kit.js` + `kit-deck.js` 를 걸고 `PH.deck()` 을 부르면(빈 페이지는 이미 그렇게 되어 있다) 어떤 페이지에서도 발표 도구가 된다:
오른쪽 아래 구석에서 나오는 도구 막대(평소엔 숨김), 쪽 번호를 길게 눌러 장 고르기, 연필(글자 고치기·옮기기·크기), 펜. 고친 내용은 쇼가 끝날 때 슬라이드 그림에도 반영된다.
- 빈 페이지는 `PH.deck({ progress: false })` 로 시작한다. 화면 아래의 쪽 진행 막대는 자유롭게 짠 웹 페이지에서 슬라이드 틀처럼 보이기 때문이다(자유 페이지에서는 옵션을 주지 않아도 그리지 않는다. 그리려면 `{ progress: true }`).
- 고칠 수 있는 것은 글자가 직접 든 요소다. 스크립트가 다시 그리는 글자는 다시 그릴 때 원래대로 돌아가므로, 고쳐도 되는 글자는 HTML 에 적는다.
- 스크롤하는 페이지에서도 도구는 화면에 붙어 있다(`ph-free`).
- 도구가 필요 없으면 세 줄(스크립트 둘, `PH.deck()`)을 지운다. 키트의 부품(`ph-card`, `PH.bars` …)은 쓰고 싶을 때만 쓴다(`kit.md`).

## 7. 대비용 기존 엔진

`html2ppt.ps1 -Engine` (job 파일 `"engine"`):

| 값 | 하는 일 |
|---|---|
| `auto` (기본) | 최신 엔진용으로 만들고, 같은 페이지를 기존 엔진용으로도 자동 변환해 본다. 되면 사본이 들어가고(`fallback ready`), 안 되면 그 장은 대비 없이 간다(`no fallback`). **빌드를 막지 않는다** |
| `modern` | 최신 엔진용만. 빌드가 빠르다. WebView2 가 없는 PC 에서는 정지 그림 |
| `classic` | 기존 엔진용만(v2 방식). 변환·검사가 빌드를 막을 수 있다 |

- 유리 효과, `:has()`, 스크롤 연동 애니메이션, View Transitions, `<dialog>` 같은 것을 쓴 페이지는 기존 엔진용 사본이 만들어지지 않는다. 그것이 정상이다.
- 기존 엔진에서도 꼭 살아 있어야 하는 장이면: 그 장을 flex·간단한 grid·ES5 수준으로 쓰거나 키트 부품으로 쓴다(`kit.md`, `ie11-rules.md`). 빌드 보고의 `fallback ready … NN% like the modern one` 과 비교 그림을 본다.
- `-TestFallback` 을 붙이면 쇼 시험을 기존 엔진으로 한 번 더 돌린다.
- 파일의 프레젠테이션 꼬리표 `HtmlEngine = classic` 은 그 파일의 쇼를 기존 엔진으로 돌리게 한다(문제 추적용).

## 8. 쇼 시험으로 눌러 보기

job 파일의 `testClicks` 에 적으면 숨은 슬라이드 쇼에서 실제로 해 본다. 좌표는 페이지의 CSS px(1280 × 720 창 기준).
최신 엔진에서는 브라우저의 입력 통로로 넣으므로 진짜 입력과 같다(hover, 포인터 이동, 입력창의 글자).

```json
{ "slide": 2, "x": 640, "y": 360, "wheel": 760 }          // 휠을 760px 만큼 아래로
{ "slide": 4, "x": 1030, "y": 408 }, { "slide": 4, "text": "김하늘" }   // 입력창을 누르고 글자 넣기
{ "slide": 3, "x": 612, "y": 536, "wait": 900 }           // 누르고 0.9초 기다림(전환이 끝나도록)
{ "slide": 1, "x": 700, "y": 200, "to": [1000, 420] }     // 끌기
{ "slide": 4, "eval": "document.getElementById('done').open" }   // 값 읽기(보고에 나온다)
```
요소의 자리를 모르면 먼저 `eval` 로 `getBoundingClientRect()` 를 읽어 보고 좌표를 정한다. 보고에는 장마다 초당 프레임과 가장 긴 프레임이 나온다.

- 보고의 프레임 수는 "나타날 때"와 "시험 동작을 하는 동안"만 잰 것이다. 최신 엔진에서 55fps 미만이거나 한 프레임이 100ms 를 넘으면 `warn: slide N stutters …` 가 붙고, 빌드 끝에 `Smoothness: …` 한 줄이 나온다. 그 밖의 상황은 `smooth.ps1` 로 잰다(`smooth.md`).
- 그림은 둘이다: 창 캡처 `show_slide_NN.png` 와, 같은 순간을 브라우저가 스스로 찍은 `page_slide_NN.png`(최신 엔진. 보고의 `browser's own picture: …`).
  창 캡처는 `backdrop-filter` 를 쓴 층, 열린 `<dialog>`, WebGL 위의 글자를 빠뜨리고 찍을 때가 있다. **모양은 항상 `page_slide_NN.png` 로 판단한다.**
  빌드가 두 그림을 견주어 `note: the window capture misses layers …` 로 알려 주기도 하지만, 그 줄이 없다고 창 캡처가 온전하다는 뜻은 아니다.
- `eval` 은 원인을 찾는 데도 쓴다: 요소를 하나씩 끄며 프레임을 재는 법이 `smooth.md` 6장에 있다.

## 9. 써 볼 만한 것들

예시 덱 "별마루 천문대"(지어낸 내용)에서 실제로 돌려 본 것이다. 그 덱은 스킬 폴더에 들어 있지 않으니(공개 예시 덱 모음: https://github.com/Krocean/ppt-html-examples) 아래 표는 기법의 목록으로 읽는다:

| 기법 | 어디에 | 한 줄 |
|---|---|---|
| 캔버스 별하늘 + 마우스 시차 | 1장 | `requestAnimationFrame`, 화면에서 나가면 쉰다(`ppthide`) |
| 움직이는 오로라 | 1장 | `@property` 로 각도를 움직이는 `conic-gradient` + `filter: blur` + `mix-blend-mode` |
| 유리 카드, 3D 기울임, 자석 단추 | 1장 | `backdrop-filter`, `perspective` + `rotateX/Y`, `translate` |
| 슬라이드 안에서 스크롤하는 이야기 | 2장 | `animation-timeline: scroll()` / `view()`, `position: sticky`, `scroll-snap`, `IntersectionObserver` |
| 화면 전환 | 3장 | `document.startViewTransition()`: 고리가 다음 별로 미끄러져 간다(`view-transition-name`) |
| SVG 지도 + 선이 그려지는 효과 | 3장 | `stroke-dashoffset` 전환, `:has(#lines:checked)` 스위치 |
| 컨테이너 쿼리 | 3장 | 카드 폭에 따라 숫자 칸 수가 바뀐다 |
| 진짜 입력 양식 | 4장 | 라디오 카드 `:has(:checked)`, `<input>` 글자 입력, `<output>`, `popover` + 앵커 위치, `<dialog>` + `::backdrop` 흐림 |
| 보관 | 4장 | 고른 날짜·인원·이름이 `pptHtml.saveState` 로 파일에 남는다 |

그 밖에 요즘 화면에서 흔한 것: 벤토 격자, 큰 글자와 `text-wrap: balance`, 가변 글꼴, `oklch` 와 `color-mix()`, 중첩 CSS, 커서 따라다니는 빛, 숫자 굴리기, 드래그로 순서 바꾸기, 명령 팔레트, 탭과 아코디언, 마키, WebGL 셰이더 배경. 전부 돈다.
**"돈다"와 "매끄럽다"는 다르다.** 위 표의 `backdrop-filter`, `filter: blur` + `mix-blend-mode`, 전체 화면 캔버스, 그리고 커서 따라다니는 빛과 WebGL 배경은 4K 쇼에서 비싼 쪽이다.
이 표는 "이런 것이 된다"는 목록이지 "이렇게 쓰라"는 견본이 아니다. 같은 모양을 가볍게 내는 법은 `smooth.md` 3장에 있고, 쓴 뒤에는 `smooth.ps1` 로 잰다.
디자인을 어디서 가져올지는 `design-from-reference.md`, 문장과 순서는 `storytelling.md`.

## 10. 남는 제약, 확인한 것과 못 한 것

남는 제약(엔진이 아니라 "PowerPoint 안"이라서 생기는 것):
- 슬라이드 한 장에 페이지 하나, 창 크기는 고정(확대만 된다). 페이지가 새 창을 열거나 파일을 내려받게 하지는 않는다.
- 이 문서가 말하는 두 엔진은 Windows 용 PowerPoint 데스크톱 + 매크로 허용에서 돈다. Mac 과 매크로가 막힌 최신 Windows PowerPoint 에서는 같은 페이지가 Microsoft 365 대화형 콘텐츠 블록으로 돈다(함께 나오는 `_Mac.pptm`. 빌드할 때 Python 이 있어야 한다. 차이는 `mac-powerpoint.md`). Windows 용 파일을 그런 곳에서 열거나 웹·모바일 PowerPoint 로 열면 정지 그림이고, 그런 곳에는 웹 버전(`.html`)을 준다(웹 버전도 쓴 그대로의 페이지를 쓴다).
- WebView2 가 없는 PC 에서는 대비용 사본이 있는 장만 살아 있다.
- 동시에 살아 있는 페이지는 10장까지다(장마다 브라우저 프로세스). 그보다 긴 덱에서는 오래 안 본 장부터 내려가고, 돌아오면 다시 불러온다(보관한 값은 그대로, 그 밖의 화면 상태는 처음으로).
- 발표자 도구(두 화면)에서는 청중 화면에만 페이지가 뜬다. 슬라이드 전환 효과 중에는 페이지가 바로 나타난다.
- 쇼는 화면의 해상도로 그린다(4K 면 `devicePixelRatio` 3). 넓은 면을 프레임마다 다시 칠하는 페이지는 끊긴다(4장, `smooth.md`).
- 글꼴은 쓴 굵기마다 따로 들어간다. 가변 글꼴의 굵기를 부드럽게 움직이는 효과는 계단처럼 끊겨 보인다(4장).
- `localStorage` 같은 브라우저 저장소는 그 PC 에, 쇼가 끝난 뒤에도, 다른 덱과 함께 남는다(5장).

확인한 것(숨은 슬라이드 쇼, 이 PC): 최신 엔진으로 예시 덱 네 장(9장의 표에 적은 기법 전부)과 키트로 쓴 장 셋이 살아 있고, **나타날 때와 시험 동작 중의 평균이** 초당 60프레임(가장 긴 프레임 17~50ms).
2026-11-24 에 덱 여러 개를 네 상황(나타날 때 · 가만히 둘 때 · 마우스가 움직일 때 · 스크롤할 때)으로 다시 잰 결과와 고친 뒤의 값은 `smooth.md` 8장에 있다. 어느 것도 사용자의 화면에서 사람이 본 것은 아니다. 휠 스크롤, 누르기, 끌기, 입력창 글자 입력, `<dialog>`, View Transitions, 스크롤 연동 애니메이션, 유리 효과.
발표 도구(구석에서 나오는 막대, 글자 고치기, 저장 뒤 다시 열어도 유지, 쇼 뒤 슬라이드 그림 갱신). 처음 장이 살아나기까지 쇼 시작 뒤 0.7초쯤, 다음 장은 미리 불러 둠. 기존 엔진으로 강제했을 때의 대비 동작.

확인 못 한 것: 실제 모니터에서 사람이 누르는 것(시험 입력은 브라우저의 입력 통로로 넣었다), 한글 입력기 조합(완성된 글자를 넣는 것만 확인), 터치, 소리·동영상 재생, WebGL, 카메라·마이크 같은 권한이 필요한 기능, 인터넷 주소의 자원, 10장이 넘는 덱의 내려갔다 올라오기, 발표자 도구 두 화면, 배율이 다른 두 모니터, WebView2 가 없는 PC·다른 Office 버전·보안 정책이 다른 PC(그런 곳에서는 대비 동작으로 내려가도록 만들었지만 그 PC 에서 돌려 보지는 못했다).
