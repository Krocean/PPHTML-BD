# 페이지 쓰기: 그냥 웹 페이지

쇼 안의 페이지는 Windows 에서 Edge 의 엔진(WebView2), Mac 에서 WebKit(Microsoft 365 대화형 콘텐츠)으로 돈다. 요즘 브라우저에서 되는 것은 쇼 안에서도 되고, 변환을 거치지 않는다.
"되느냐"와 "매끄러우냐"는 다르다: 쇼는 4K 로 돌아서 넓은 면을 프레임마다 다시 칠하면 끊긴다. 움직임·캔버스·흐림·스크롤이 있으면 [smooth.md](smooth.md) 도 읽는다.

## 1. 창과 길이

- 페이지는 언제나 같은 크기의 창으로 보인다: 영역의 pt × 4/3 CSS px, 16:9 슬라이드 전체면 **1280 × 720**. 화면이 노트북이든 4K 든 그 창이 확대될 뿐이고 글자와 선은 또렷하다. 반응형으로 쓸 필요가 없다. `vw` `vh` `clamp()` 미디어 쿼리는 그 창을 기준으로 움직인다. 1920 × 1080 처럼 정한 크기의 틀로 쓴 페이지는 그 크기로 배치해서 슬라이드에 맞춘다(`is written for …`).
- **길이는 자유다.** 720px 보다 길면 슬라이드 안에서 스크롤된다(휠, 터치, Space). 슬라이드의 정지 그림은 맨 위 화면이다.
- 출발점은 `pptm.py new` 가 만드는 빈 페이지(`assets/page-blank.html`)다. `<html class="ph-free">` 는 키트의 고정 틀을 끄는 표시다. `<style>` 과 `<body>` 를 통째로 바꿔도 되고, 키트 줄을 지우고 아예 쓰지 않아도 된다.

## 2. 쇼와 이어지는 것

빌드가 모든 페이지에 넣어 주는 것(키트가 없어도 있다):

```js
addEventListener("pptshow", start);      // 이 장이 화면에 나올 때마다
addEventListener("ppthide", stop);       // 화면에서 나갈 때
pptHtml.next(); pptHtml.prev(); pptHtml.gotoSlide(3);
pptHtml.saveState("글자"); pptHtml.loadState();      // 한 장에 글자 하나. Windows 에서는 저장하면 파일에 남는다
pptHtml.addShapes(spec, "here" | "new" | 3);        // 쇼 중에 PowerPoint 도형을 만든다 (Windows 의 쇼에서만, 다른 곳은 false): shapes.md 5장
pptHtml.host;        // "powerpoint"(Windows) | "native"(Mac 의 블록) | "web"(웹 버전) | "preview"(만드는 중)
pptHtml.deck;        // { n, total, slides: [{ n, title, thumb }] }
pptHtml.keepKeys = true;                 // 키와 휠을 전부 페이지가 쓴다 (게임, 단축키가 많은 화면)
```

- **처음 화면은 불러올 때 바로 그리고, `pptshow` 에서는 "다시 시작"만 한다.** 그래야 정지 그림이 비지 않는다.
- 계속 도는 것(`requestAnimationFrame`, 타이머, 캔버스)은 `ppthide` 에서 멈추고 `pptshow` 에서 다시 시작한다. 키트의 `PH.loop(fn)` · `PH.every` 는 스스로 한다.
- 처리기는 한 가지로만 단다: 이벤트, 또는 `window.pptHtmlOnShow = fn` / `pptHtmlOnHide`, 또는 키트의 `PH.onShow` / `PH.onHide`.
- `PH.deck()` 을 부른 페이지(빈 페이지의 기본)에서는 발표 도구가 `saveState` 를 쓴다. 값은 `PH.keep(이름, 값)` / `PH.kept(이름, 기본값)` 으로 남긴다.
- **다음 장은 미리 불러 두고, 페이지의 시계는 그 장이 나올 때 간다.** 그 전에는 애니메이션, 타이머, `requestAnimationFrame`, `performance.now()` 가 첫 순간에 서 있다. 불러올 때 시작하는 GSAP·차트·`IntersectionObserver` 의 등장도 처음부터 보이니 따로 할 일이 없다(하루 시각인 `Date` 는 그대로 간다). 같은 쇼에서 다시 돌아왔을 때도 움직이게 하려면 `pptshow` 에서 한다.
- 화면에서 나가면 재생 중인 `<video>` `<audio>` 는 멈추고, 돌아오면 이어진다. 누르지 않아도 재생이 시작된다(Mac 의 쇼에서는 소리와 영상이 나오지 않는다: 5장).

## 3. 키와 휠

페이지가 쓰지 않는 키는 저절로 슬라이드로 간다. 따로 짤 것이 없다.

| 키 | 하는 일 |
|---|---|
| `Space` `PageDown` `↓` | 페이지에 내려갈 곳이 있으면 스크롤, **끝에 닿으면 다음 슬라이드**. 아래에 빈 여백만 남았으면 끝으로 친다 |
| `Shift+Space` `PageUp` `↑` | 올라갈 곳이 있으면 스크롤, 맨 위면 이전 슬라이드 |
| `→` `←` `Enter` `Esc` | 다음, 이전, 다음, 쇼 끝내기 |
| 휠 | 스크롤할 것이 있으면 스크롤, 없으면 이전/다음 슬라이드 (Mac 은 스크롤만) |

- 입력창에 글자를 쓰는 동안에는 아무 키도 가로채지 않는다(`Esc` 로 빠져나온다). 마우스로 누른 단추는 Space·Enter 를 붙잡지 않고, `Tab` 으로 고른 단추만 붙잡는다.
- 페이지가 `preventDefault()` 한 키와 휠, 그 밖의 글자 키는 전부 페이지 것이다.
- **링크**: `<a href="02.html">` 은 그 페이지의 슬라이드로(Mac 은 안내), `#자리` 는 그 자리로 간다. 인터넷 주소는 새 창이 열린다(Mac 은 열리지 않는다). 덱에 없는 파일이면 아무 일도 없고, 스크립트가 스스로 주소를 바꾸면 그 장에 머문다(빌드가 알린다). `location.reload()` 와 자기 자신으로 가는 링크는 그 장을 처음부터 다시 시작하고, `history.back()` 은 이전 슬라이드로 간다(Mac 에서는 둘 다 안내만 나온다: 5장).
- 페이지 안의 `<iframe>` 을 누르면 그 안이 키를 갖는다(Windows·웹). 그 밖을 한 번 누르면 돌아온다.
- 웹 버전의 목록 `G`, 메모 `N`, 전체 화면 `F` 도 `keepKeys` 로 끌 수 있다. 브라우저 자신의 단축키(새로 고침, 찾기, 확대)와 오른쪽 단추 메뉴는 Windows 의 쇼에서 꺼져 있다.

## 4. 파일 하나로 들어간다

발표 파일 안의 페이지 곁에는 폴더도 인터넷도 없다. 빌드가 쓰는 것을 전부 페이지 안에 넣는다.

| 쓰는 것 | 하는 법 |
|---|---|
| CSS·JS·그림·글꼴·소리·동영상 | 평소처럼 상대 경로로. `/assets/app.js` 같은 사이트 뿌리 주소는 페이지 폴더나 그 위에서 찾는다. 글꼴은 쓰인 글자만 잘라 넣고, 큰 그림은 화면에 필요한 만큼 줄인다(페이지가 보는 크기는 그대로다). `srcset` 과 `<picture>` 는 가장 큰 그림 하나만 넣는다 |
| CDN 라이브러리, 웹 글꼴, 인터넷의 그림 | 주소 그대로 적어도 된다. **만들 때 한 번 받아서 넣는다.** 못 받으면 `cannot be had from the internet` 으로 알린다 |
| ES 모듈, `import("./page.js")`, import map, 웹 컴포넌트, React·Vue·Svelte 빌드 결과 | 그대로 된다. 가져오는 파일을 모두 넣고 이어 준다 |
| 실행 중에 부르는 파일: `fetch("data/a.json")`, `img.src = "img/a.png"`, `new Worker("w.js")` | 주소가 **어디든 적혀 있으면** 넣는다: 스크립트의 따옴표 안, 스크립트가 쓰는 마크업과 스타일, `onclick`, `data-*`, 읽어 오는 JSON. 만드는 동안 페이지가 실제로 부른 파일도 넣는다 |
| 만들어 붙이는 주소: `"icons/" + name + ".png"` | 앞부분(폴더, 또는 폴더 + 이름의 앞 글자)이 적혀 있으면 그 폴더에서 맞는 파일을 모두 넣는다(페이지마다 300개, 24MB 까지) |

- 안 되는 것: 폴더 이름조차 계산으로 만들면서 나중에야 부르는 주소와 계산한 주소의 `import()`(파일 이름을 목록으로 적어 두면 된다), Worker 안의 `importScripts`, 모듈 Worker, `import.meta.url` 로 만든 주소, (Mac 에서) 스크립트가 나중에 붙이는 `<script type="module" src>`. 실행 중에 자기 조각을 찾아 읽는 라이브러리는 한 파일로 된 것을 쓴다(mermaid 는 `mermaid.min.js`).
- 실행 중에 서버에 묻는 것(API 호출)은 인터넷이 있는 Windows 와 웹 버전에서만 되고 Mac 에서는 막힌다. 없을 때 보일 값을 페이지에 넣어 둔다.
- 한 장이 쓰는 것을 모두 합쳐 70MB 까지다. 큰 동영상은 짧게 줄인다. Mac 의 쇼는 그림과 데이터 9MB 까지다(소리와 영상은 빼고). 넘으면 그 장은 Mac 에서 그림이고, 빌드가 알린다.
- 서버용 `<meta http-equiv="Content-Security-Policy">` 는 빌드가 뺀다. `<base>`, `<use href="icons.svg#id">`, `srcset`, 늦게 붙는 스타일시트, UTF-8 이 아닌 파일도 알아서 맞춘다.

## 5. Mac 에서 다른 것

같은 페이지가 그대로 돌지만 다음은 다르다. 더 자세한 것은 [mac-powerpoint.md](mac-powerpoint.md).

- `<iframe>` 이 있으면 PowerPoint for Mac 이 그 장을 그림으로 바꾼다. 쓰지 않는다.
- 페이지가 슬라이드를 넘기지 못한다: `pptHtml.next()` 는 "스페이스바나 → 키로 넘기세요" 안내를 띄운다. 넘기는 단추 하나에 발표를 맡기지 않는다.
- Worker 의 일은 페이지의 스레드에서 돈다. 긴 계산은 잘게 나눈다.
- **소리와 영상은 재생되지 않는다.** PowerPoint for Mac 이 막는다(빌드가 `has sound or video` 로 알린다). `<video>` 에는 `poster` 로 그림을 주고, 말할 것을 소리에만 두지 않는다.
- 클립보드에 복사하기, 새 창 열기, 파일 내려받기는 되지 않는다. 인터넷 링크를 누르면 주소가 화면 아래에 알림으로 보일 뿐이다.
- `alert()` 는 화면 아래의 알림으로 나오고, `confirm()` 은 묻지 않고 "예", `prompt()` 는 빈 답이다. 물을 것이 있으면 `<dialog>` 로 묻는다.
- "다시 시작" 단추가 `location.reload()` 면 안 된다는 안내만 나온다(빌드가 `loads itself again` 으로 알린다). 앞 장에 다녀와도 페이지는 떠날 때 그대로다. 상태를 처음으로 돌리는 함수를 페이지 안에 두면 두 곳에서 똑같이 된다.
- 대소문자만 다른 두 클래스 이름(`.Card` 와 `.card`)은 같은 것으로 본다.
- 페이지를 그리는 것은 그 Mac 의 WebKit 이다. macOS 15 의 것은 `animation-timeline`, `anchor-name`, `text-wrap: pretty`, `field-sizing`, `interpolate-size`, `corner-shape`, `sibling-index()`, `commandfor` 를 모른다. 없어도 읽히게 쓰고 `@supports` 로 얹는다.
- SVG 의 한 부분에 건 CSS `filter`(`circle { filter: drop-shadow(…) }`)와 캔버스의 `ctx.filter` 는 그려지지 않는다(Safari 도 같다). `<svg>` 전체에 걸거나, 그 부분에는 `<filter>` 를 만들어 `filter="url(#이름)"` 으로 건다.

## 6. 주소와 저장소

- 페이지는 `https://ppt-html.example/` 이라는, 그 PC 안에서만 통하는 주소로 열린다(Windows). 보안 컨텍스트가 필요한 기능도 쓸 수 있다.
- 주소는 여는 곳마다 다르다. 경로로 화면을 나누는 앱(React Router 의 `BrowserRouter`)은 `#` 방식(`HashRouter`)으로 짓고, `location.href` 를 바탕으로 주소를 계산하지 않는다.
- `localStorage` 는 **그 PC 에만**, 쇼가 끝난 뒤에도, 다른 덱과 함께 남는다. 이름에 덱 이름을 넣는다. 파일과 함께 가야 하는 값은 `PH.keep` 이나 `saveState` 로 남긴다.
- 동시에 살아 있는 페이지는 10장까지다(Windows). 더 긴 덱에서는 오래 안 본 장부터 내려가고 돌아오면 다시 불러온다. 보관한 값은 그대로다.

## 7. 알아 두면 좋은 것

- 발표 도구의 연필로 고칠 수 있는 것은 글자가 직접 든 요소다. 고쳐도 되는 글자는 스크립트가 아니라 HTML 에 적는다.
- 빈 페이지는 `PH.deck({ progress: false })` 로 시작한다. 화면 아래의 쪽 진행 막대가 슬라이드 틀처럼 보이기 때문이다.
- 쇼에서 돌려 본 기법: 캔버스 배경과 마우스 시차, `@property` 로 움직이는 그라디언트, 3D 기울임, `animation-timeline: scroll()`/`view()`, `position: sticky`, `document.startViewTransition()`, SVG 선 그리기, `:has()` 스위치, 컨테이너 쿼리, 진짜 입력 양식, `<dialog>`, WebGL. 벤토 격자, 드래그로 순서 바꾸기, 명령 팔레트, 탭, 숫자 굴리기도 평소처럼 쓰면 된다.
- 눌러 보는 시험은 `job.json` 의 `testClicks`([job-file.md](job-file.md)), 디자인을 가져오는 법은 [design-from-reference.md](design-from-reference.md), 문장과 순서는 [storytelling.md](storytelling.md).
- 확인하지 못한 것: 한글 입력기의 조합 중 상태, 카메라·마이크처럼 권한이 필요한 기능, 발표자 보기(화면 두 개)에서의 누르기.
