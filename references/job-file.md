# job 파일 (html2ppt.ps1 -Job)

슬라이드 번호·영역을 직접 지정하거나 옵션이 여러 개일 때 쓰는 JSON 파일(UTF-8). Write 도구로 만들고 `-Job "경로\job.json"` 으로 넘긴다.
상대 경로는 **job 파일이 있는 폴더** 기준이다. 한글 경로는 그대로 쓰되 `\` 는 `\\` 로 쓴다(또는 `/`).

## 목차

- 형식: 전체 항목과 `pages` 의 항목
- 클릭 시험 (`testClicks`): 쇼 시험에서 누르고, 넣고, 값을 읽기
- 매끄러움 재기 (`smooth.ps1`) 와 원인 찾기
- 줄 서기와 기다리는 시간 (`-QueueWaitSec`, 종료 코드 75)
- 규칙
- 예

## 형식

```json
{
  "deck": "발표.pptx",
  "out": "발표_HTML.pptm",
  "htmlDir": "pages",
  "pages": [
    { "html": "intro.html",   "slide": 1 },
    { "html": "chart.html",   "slide": 3, "area": { "left": 0, "top": 189, "width": 960, "height": 351 } },
    { "html": "map.html",     "slide": 5, "area": { "left": "50%", "top": "20%", "width": "50%", "height": "80%" } },
    { "html": "closing.html", "slide": "new" }
  ],
  "settleMs": 1500,
  "web": true,
  "share": false,
  "testClicks": [ { "slide": 3, "x": 640, "y": 100 } ]
}
```

| 항목 | 뜻 |
|---|---|
| `deck` | 올릴 대상 PPT. 없으면 새 PPT를 만든다(이때 모든 페이지는 새 슬라이드다. `pages[].slide` 에 번호를 주면 그 슬라이드가 없어서 종료 코드 3 으로 멈추니 생략하거나 `"new"` 로 둔다). |
| `mac` | 기본값 `true`: Windows 용 `<이름>.pptm` 옆에 Mac 용 `<이름>_Mac.pptm` 을 함께 만든다(각 페이지를 같은 HTML 영역에 Microsoft 365 대화형 콘텐츠로 담은 파일. 제작 PC에 Python 3.9 이상 필요, 없으면 경고만 하고 Windows 용만 만든다). `false`면 만들지 않는다. 명령에서는 `-NoMac`. 결과는 `result.json`의 `mac.file`(경로)과 `mac.blocks`(장 수). [Mac에서 열기](mac-powerpoint.md) |
| `oneFile` | `true`이면 3.6까지처럼 두 가지를 `<이름>.pptm` 한 파일에 담는다. 대화형 콘텐츠가 없는 Windows PowerPoint에서는 페이지 위에 추가 기능 오류가 나온다. 명령에서는 `-OneFile`. `out`의 이름이 `_Mac`으로 끝나면 자동으로 켜진다. |
| `portable` | `true`이면 Windows 제작기가 HTML을 Microsoft 365 대화형 콘텐츠로만 담은(VBA 없는) PPTM을 만든다. 명령에서는 `-Portable`이다. 이 경로의 쇼 실측 여부는 `result.json`의 `portable.slideShowVerified`에 표시된다. [사용 범위](mac-powerpoint.md) |
| `out` | 결과 `.pptm`. 없으면 `덱이름_HTML.pptm`(덱 옆) 또는 첫 HTML 옆. |
| `htmlDir` | `pages[].html` 과 `{{html:...}}` 표식의 상대 경로 기준 폴더. 없으면 job 파일 폴더. |
| `slideSize` | 새 PPT의 크기: `"16:9"`(기본), `"4:3"`, `"1200x675"`(pt). |
| `pages[].html` | HTML 파일. |
| `pages[].slide` | 슬라이드 번호(1부터). `"new"` 또는 생략이면 맨 뒤에 빈 슬라이드를 추가해 꽉 채운다. |
| `pages[].area` | 생략: 그 슬라이드에 `{{html:...}}` 표식 도형(또는 이전 빌드의 HTML 영역)이 있으면 그 자리, 없으면 슬라이드 전체. `"full"`: 무조건 전체. `"marker"`: 표식 도형의 자리에만(표식이 없으면 종료 코드 3). 객체: `left/top/width/height` 를 pt 숫자 또는 `"35%"`(슬라이드 대비)로. |
| `settleMs` | 정지 그림을 찍기 전 대기(ms). 시작 애니메이션이 길면 늘린다. |
| `pictureScale` | 정지 그림을 캔버스의 몇 배로 그릴지(1~4, 기본 2). 4K 화면에서 매크로 없이 볼 때도 또렷해야 하면 3. 파일은 커진다. |
| `shotWidth` | 쇼 실측 그림의 폭(기본 1600 으로 줄임). 원본 해상도로 선명도를 확인하려면 `8000`. |
| `web` / `share` | 웹 버전 `.html` / 공유 폴더+zip 도 만든다(명령의 `-Web` / `-Share` 와 같다). 웹 버전은 만든 뒤 Edge로 열어 확인한다(`web_slide_NN.png`). |
| `engine` | 쇼에서 페이지를 돌릴 엔진. `"auto"`(기본: 최신 엔진용으로 쓴 그대로 넣고, 되는 장은 기존 엔진용 사본도 넣는다) · `"modern"`(최신 엔진용만, 빌드가 빠르다) · `"classic"`(기존 엔진용만, v2 방식). 명령의 `-Engine` 과 같다. `references/modern-web.md` 7장. |
| `testFallback` | `true` 면 쇼 시험을 기존 엔진으로 한 번 더 돌린다(`engine` 이 `auto` 일 때). 명령의 `-TestFallback`. 그림은 `shots_classic\` 에 따로 남는다. |
| `convert` | 기존 엔진용 사본을 만들 때의 변환: `"auto"`(기본: 최신 문법을 쓰는 페이지만 자동 변환) · `"always"` · `"never"`. 명령의 `-Convert` 와 같다. |
| `fonts` | `"auto"`(기본: 페이지가 쓰는 글꼴을 페이지 안에 넣는다) · `"off"`. 명령의 `-Fonts` 와 같다. |
| `images` | `"auto"`(기본: 300KB 넘는 그림을 캔버스의 3배까지 줄이고, PNG로 저장된 사진은 JPEG로, 누운 사진은 바로 세운다) · `"keep"`. 명령의 `-Images` 와 같다. |
| `testClicks` | 쇼 실측 때 해당 슬라이드의 HTML을 실제로 눌러 본다(누르기, 길게 누르기, 끌기, 글자 넣기, 값 읽기). 아래 "클릭 시험" 참고. |

## 클릭 시험 (`testClicks`)

불러올 때는 멀쩡하지만 누르면 오류가 나는 페이지를 잡는 방법이다. 쇼 시험은 장마다 **얼마나 부드러운지도 잰다**:
`60 fps while appearing (longest frame 17 ms)` 는 그 장이 나타나는 1.7초 동안의 초당 프레임과 가장 길었던 한 프레임,
`... fps during the test actions` 는 아래 동작을 하는 동안의 값이다(이 PC 실측: 가볍게 쓴 장은 최신 엔진 60, 기존 엔진 33~54).
최신 엔진에서 둘 가운데 하나가 **55fps 미만**이거나 가장 긴 프레임이 **100ms 를 넘으면** 그 장에 `warn: slide N stutters (F fps, longest frame M ms). Measure it with smooth.ps1 (references/smooth.md).` 가 붙고,
최신 엔진으로 쇼 시험을 한 빌드의 끝에는 `Smoothness: …` 한 줄이 나온다(끊긴 장의 수와 번호, 없으면 없다고). 30fps 아래면 전처럼 `WARNING` 도 붙는다.
빌드는 이 두 상황만 잰다. 가만히 둘 때·마우스가 움직일 때·스크롤할 때는 같은 job 파일로 `smooth.ps1` 이 잰다(아래 "매끄러움 재기").

최신 엔진에서는 동작을 브라우저의 입력 통로(개발자 프로토콜)로 넣는다. 진짜 입력과 같아서 포인터가 지나간 곳의 hover, 입력창의 글자, 키가 그대로 페이지에 닿는다.
기존 엔진에서는 그 창에 Windows 메시지를 보내는 방식이라 닿지 않는 키가 있고 휠은 쓸 수 없다.

| 동작 | 쓰는 법 |
|---|---|
| 누르기 | `{ "slide": 3, "x": 640, "y": 100 }` |
| 길게 누르기 | `{ "slide": 3, "x": 1174, "y": 38, "hold": 800 }` (ms 동안 누르고 있다가 뗀다) |
| 끌기 | `{ "slide": 3, "x": 205, "y": 321, "to": [380, 321] }` (`hold` 를 함께 주면 그만큼 누르고 있다가 끈다) |
| 글자 넣기 | `{ "slide": 3, "text": "ABC" }` (앞의 누르기로 글자 넣을 곳을 정한 뒤. 입력창과 `contenteditable` 모두) |
| 휠 | `{ "slide": 2, "x": 640, "y": 360, "wheel": 760 }` (그 자리에서 760px 만큼 아래로. 음수는 위로. 최신 엔진만: 기존 엔진의 쇼 시험에서는 이 항목이 그 자리 누르기로 바뀐다) |
| 키 | `{ "slide": 3, "key": 13 }` (가상 키 코드. 기존 엔진의 숨은 쇼에서는 페이지에 닿지 않는 키가 있다) |
| 값 읽기 | `{ "slide": 3, "eval": "document.getElementById('n').textContent" }` (그 페이지 안에서 계산한 값이 보고에 `eval: 식 => 값` 으로 나온다) |

- 어느 동작에나 `"wait": ms` 를 붙여 그 뒤에 쉬는 시간을 바꾼다(기본 900).
- `eval` 은 누를 자리를 찾는 데도 쓴다: `"var r = document.querySelector('.ph-chip').getBoundingClientRect(); Math.round(r.left + r.width / 2) + ',' + Math.round(r.top + r.height / 2)"`.
  키트의 도구를 직접 부를 수도 있다(`"PH.edit.on(); 'on'"`). 시험 중에 페이지가 보관한 것(고친 글자, 투표)은 **파일에 저장되지 않는다**(시험은 읽기 전용으로 연다).
- 좌표는 **그 페이지의 창 안 CSS px**(보이는 화면의 왼쪽 위가 0,0)이다. 슬라이드 좌표가 아니다. 스크롤한 페이지에서도 지금 보이는 화면 기준이다.
- 좌표는 정지 그림 `page_NN.png` 에서 읽는다. 그 그림은 캔버스의 2배 크기이므로 **그림 좌표 ÷ 2**. (CSS에 적은 left/top 값으로 계산해도 된다.)
  Read 도구가 그림을 줄여서 보여 줄 때는 줄어든 비율도 곱한다(예: 2560 폭 그림이 2000 폭으로 보이면 보이는 좌표 × 1.28 ÷ 2).
- 같은 슬라이드에 여러 항목을 주면 적힌 순서대로 하고(상태가 쌓인다), 마지막 동작 뒤에 한 번 찍는다.
- 결과는 `show_slide_NN.png` (동작 **뒤**의 쇼 화면)이고 보고에 `picture taken after N test action(s)` 로 표시된다. 누르기 **전** 모습은 `page_NN.png` 이니 둘을 비교한다.
  다른 장으로 넘어가는 동작(목차 카드, 슬라이드 고르기)을 하면 그 그림에는 넘어간 장이 찍힌다.
- 최신 엔진에서는 같은 순간을 브라우저가 스스로 찍은 그림도 남는다: 보고의 `browser's own picture: …\page_slide_NN.png`.
  `show_slide_NN.png` 는 창 캡처라서 `backdrop-filter` 를 쓴 층, 열린 `<dialog>`, WebGL 위의 글자가 빠져 찍힐 때가 있다. **모양은 항상 `page_slide_NN.png` 로 판단한다.**
  빌드가 두 그림을 견주어 크게 다르면 `note: the window capture misses layers that the browser's own picture has (backdrop-filter, dialog, WebGL). Trust page_slide_NN.png.` 를 내지만, 이 줄이 없다고 창 캡처가 온전하다는 뜻은 아니다.
- 동작 뒤 스크립트 오류가 나면 그 슬라이드 줄에 `script errors:` 로 나온다.

## 매끄러움 재기 (`smooth.ps1`) 와 원인 찾기

같은 job 파일을 `smooth.ps1` 에 주면 장마다 네 상황(나타날 때 · 가만히 둔 2.5초 · 포인터가 화면을 돌아다니는 3초 · 스크롤 3초)의 프레임을 잰다:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<스킬>\scripts\smooth.ps1" -Job "C:\작업\내덱\job.json" -Slides "2,5" -Out "C:\작업\내덱\smooth-after.txt"
```

- job 의 `pages` 를 읽어 **버리는 `.pptm`** 을 작업 폴더에 만든다. `out` 에 적힌 진짜 `.pptm`, 웹 버전, 공유 묶음은 만들지도 건드리지도 않는다.
  job 에서 가져오는 것은 `pages`(`html` 과 `area`), `htmlDir`, `slideSize`, `fonts`, `images` 뿐이다. `engine` 은 늘 `modern`, `testClicks` 는 재는 동작으로 바뀐다.
  `deck` 이 있는 job 은 그 덱을 열지 않고 새 프레젠테이션에서 잰다(`slide N` = `pages` 의 N번째. 덱의 `{{html:…}}` 표식으로만 올리는 페이지는 `pages` 에 없으면 재지 않는다).
- `-Slides` 는 잴 장(생략하면 전부), `-Out` 은 결과를 쓸 파일. job 없이 `-Html "a.html|b.html"` 로도 잰다. 그 밖에 `-QueueWaitSec N`(아래 "줄 서기"), `-BudgetSec N`(기본 540: 쇼가 끊겨 다시 잴 때 이 시간 안에 들어갈 때만).
- 종료 코드: `0` 전부 매끄러움 · `5` 쟀고, 손볼 장이 있음 · `75` 줄이 차서 시작하지 못함 · 그 밖은 `html2ppt.ps1` 과 같다(살아 있지 않은 장 `DEAD` 나 재지 못한 장 `MISS` 가 있을 때도 이쪽: 보통 4). 결과 읽는 법과 기준: `smooth.md` 4장.

`SLOW` 가 나왔는데 원인을 모르면, 그 장 하나만 넣은 job 파일을 따로 만들어 `eval` 로 **요소를 하나씩 끄며** 프레임을 잰다(진짜 빌드 `html2ppt.ps1` 로 돌린다):

```json
{
  "out": "diag.pptm", "htmlDir": "pages", "web": false, "share": false, "engine": "modern",
  "pages": [ { "html": "05-blank.html" } ],
  "testClicks": [
    { "slide": 1, "eval": "(window.__m = function () { var n = 0, t0 = performance.now(); window.__r = '...'; requestAnimationFrame(function f(t) { n++; if (t - t0 < 1500) { requestAnimationFrame(f); } else { window.__r = Math.round(n * 1000 / (t - t0)); } }); return 'go'; }, window.__q = function (s, v) { [].forEach.call(document.querySelectorAll(s), function (e) { e.style.display = v; }); }, __m())", "wait": 2200 },
    { "slide": 1, "eval": "'A base: ' + __r", "wait": 100 },
    { "slide": 1, "eval": "(__q('#halo', 'none'), __m())", "wait": 2200 },
    { "slide": 1, "eval": "'B halo off: ' + __r + (__q('#halo', ''), '')", "wait": 100 }
  ]
}
```

`__m()` 은 1.5초 동안 프레임을 세어 `__r` 에 적고, `__q(선택자, 값)` 은 그 요소들의 `display` 를 바꾼다. 보고의 `eval: … => A base: …` / `B halo off: …` 를 견주어, 끄면 숫자가 올라가는 것이 원인이다(`smooth.md` 6장). 끝나면 그 job 과 `diag.pptm` 을 지운다.

## 줄 서기와 기다리는 시간

숨은 PowerPoint 를 쓰는 명령(`html2ppt` · `smooth` · `ppt2html` · `doctor -Full` · PPT 를 넣은 `get-style`)은 한 번에 하나만 돈다. 다른 명령이 돌고 있으면 스킬이 기다렸다가 시작한다.

| | |
|---|---|
| `-QueueWaitSec N` | 차례를 기다릴 시간(초). 주지 않으면(`-1`) 환경 변수 `PPTHTML_QUEUE_WAIT`, 그것도 없으면 240. `0` 은 기다리지 않는다 |
| 기다렸다가 시작함 | 보고의 첫 줄 `note: waited N s for another ppt-html command` |
| 그 안에 차례가 오지 않음 | `BUSY: another ppt-html command is using the hidden PowerPoint (waited N s). Nothing was started. Run the same command again.` 한 줄과 **종료 코드 75**. 줄은 명령의 맨 처음에 잡으므로 작업 폴더도 생기지 않는다. 같은 명령을 다시 돌린다 |

도구 호출의 제한 시간은 기다리는 시간과 빌드 시간을 더한 것보다 길게 준다(여럿이 쓰는 PC 에서는 600000). 제한 시간이 10분인데 빌드가 긴 큰 덱은 `-QueueWaitSec` 를 줄인다.
job 파일에는 이 값을 적는 자리가 없다(명령의 매개변수와 환경 변수뿐이다). 누가 줄을 잡고 있는지는 `hd.ps1 status` 가 알려 준다.

## 규칙

- `pages` 에 없는 슬라이드라도 `{{html:파일}}` 표식이 있으면 자동으로 포함된다(파일은 `htmlDir` 기준).
- 슬라이드 한 장에 페이지 하나. 같은 슬라이드를 두 번 지정하면 오류.
- 웹 버전의 이름은 `.pptm` 과 같은 이름의 `.html` 이다. 같은 이름의 페이지 원본이 그 자리에 있으면 덮어쓰지 않고 `이름_web.html` 로 쓴다.
- 영역을 주면 그 자리의 표식 도형/이전 정지 그림은 새 정지 그림으로 바뀐다(겹침 순서 유지).
- 영역의 pt 는 PowerPoint의 위치·크기 값과 같다(16:9 기본 슬라이드는 960×540pt). **캔버스(px) = 영역(pt) × 4/3.**

## 예

기존 덱의 2·4번 슬라이드 아래쪽 65%에 올리고 공유 묶음까지:

```json
{
  "deck": "C:\\작업\\분기보고.pptx",
  "pages": [
    { "html": "C:\\작업\\html\\kpi.html",   "slide": 2, "area": { "left": 0, "top": "35%", "width": "100%", "height": "65%" } },
    { "html": "C:\\작업\\html\\trend.html", "slide": 4, "area": { "left": 0, "top": "35%", "width": "100%", "height": "65%" } }
  ],
  "share": true
}
```

이미 이 스킬로 만든 `.pptm` 의 페이지를 고쳐 다시 올릴 때: `deck` 에 그 `.pptm` 을 주고 `pages` 에 바꿀 슬라이드와 새 HTML을 준다.
영역을 생략하면 이전 자리를 그대로 쓴다. **`pages` 에 넣지 않은 이전 HTML 슬라이드는 정지 그림만 남는다**(보고에 경고가 나온다) — 계속 쓰려면 전부 다시 적는다.
