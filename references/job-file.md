# 작업 파일 (job.json)

페이지마다 슬라이드 번호나 자리를 정하거나, 눌러 보는 시험을 적을 때 쓴다. 페이지를 순서대로 올리기만 하면 필요 없다(`pptm.py 폴더`). `pptm.py new` 가 만든 폴더에는 이미 들어 있고, 그 폴더를 주면 이 파일대로 만든다.

```json
{
  "deck": "회사템플릿.pptx",
  "out": "발표.pptm",
  "htmlDir": "pages",
  "pages": [
    "01-cover.html",
    { "html": "chart.html", "slide": 3, "area": { "left": 0, "top": "35%", "width": "100%", "height": "65%" } },
    { "html": "table.html", "slide": 5, "as": "shapes" }
  ],
  "testClicks": [ { "slide": 3, "click": "#next" }, { "slide": 3, "eval": "total.textContent" } ]
}
```

실행: `pptm.py job.json` (경로는 job 파일이 있는 폴더 기준. 명령줄의 `-o`, `--web` 도 함께 쓸 수 있다). 순서만 정할 때는 목록 하나 `["b.html", "a.html"]` 가 작업 파일이다

| 키 | 뜻 |
|---|---|
| `deck` | 바탕이 되는 PPT(`.pptx` `.pptm` `.potx` …). 없으면 새 PPT. 원본은 바뀌지 않는다 |
| `out` | 결과 파일이나 폴더. 없으면 덱 옆에 `덱이름_HTML.pptm`, 새 PPT 는 페이지 폴더의 이름 |
| `htmlDir` | HTML 이 있는 폴더. 없으면 job 파일의 폴더 |
| `slideSize` | 새 PPT 의 크기: `"16:9"`(기본, 960 × 540pt) `"4:3"` `"16:10"` `"A4"` `"1080x1080"`(pt) |
| `pages` | 페이지들. 글자 하나면 파일 이름, 아니면 아래의 묶음 |
| `web` | `true` 면 웹 버전 `.html` 도 만든다 |
| `fonts` | `"off"` 면 글꼴을 넣지 않는다(기본은 쓰인 글자만 잘라 넣는다) |
| `settleMs` | 정지 그림을 찍을 때를 직접 정한다(ms). 없으면 등장이 끝나 페이지가 잠잠해질 때 찍는다(길어도 5초) |
| `testClicks` | 눌러 보는 시험. `--check` 와 `--smooth` 에서 돈다 |

모르는 키는 `not used (any more) in a job file: …` 로 알리고 지나간다(예전 판의 `engine`, `mac`, `share` 같은 것).

## 페이지 하나

| 키 | 뜻 |
|---|---|
| `html` | 파일. 도형 목록 `.json` 도 된다([shapes.md](shapes.md) 7장) |
| `slide` | 슬라이드 번호, 또는 `"new"`(기본: 맨 뒤에 새 슬라이드) |
| `area` | `"full"` 슬라이드 전체 · `"marker"` 표식이 있는 도형 자리 · `{ left, top, width, height }`. 숫자는 pt, `"35%"` 는 슬라이드에 대한 비율. 없으면 표식의 자리, 표식도 없으면 전체 |
| `split` | 한 파일에 여러 장이 든 HTML(→ 로 넘기는 덱, reveal.js, Marp, 한 화면씩 내려가는 페이지)을 장마다 슬라이드로 나눌지: `true` · `false`. 없으면 페이지를 하나만 줄 때 찾아보고 나눈다. 첫 장은 `slide` 에, 나머지는 그 뒤에 새로 들어간다 |
| `as` | `"live"`(기본) 살아 있는 페이지 · `"shapes"` 고칠 수 있는 도형 · `"text"` 그림 위에 글자만 |

- **영역의 pt × 4/3 이 페이지의 창(CSS px)이다.** 16:9 슬라이드의 아래쪽 65% 는 960 × 351pt = 1280 × 468px. 그 크기에 맞춰 페이지를 짠다.
- 슬라이드 한 장에 페이지는 하나다. 같은 번호를 두 번 적으면 멈추고 알린다.
- 표식: 덱의 도형 글자나 대체 텍스트에 `{{html:chart.html}}` 이라고 적으면 그 도형 자리에 들어간다. `pages` 에 적지 않아도 저절로 들어간다.

예: 2번과 4번 슬라이드의 아래쪽 65% 에

```json
{ "deck": "보고.pptx", "pages": [
  { "html": "매출.html", "slide": 2, "area": { "top": "35%", "height": "65%" } },
  { "html": "일정.html", "slide": 4, "area": { "top": "35%", "height": "65%" } } ] }
```

## 눌러 보기 (testClicks)

적힌 순서대로 페이지에서 실제 입력과 같은 신호로 해 본다. 끝난 모습은 `--pictures` 폴더의 `page-NN-used.jpg`, 읽은 값과 스크립트 오류는 보고에 나온다.

| 하려는 것 | 적는 법 |
|---|---|
| 요소를 누르기 | `{ "slide": 2, "click": "#next" }` (CSS 선택자. 화면 밖이면 스크롤해 간다) |
| 자리를 누르기 / 길게 누르기 | `{ "x": 640, "y": 360 }` / `"hold": 700` 을 더한다 |
| 끌기 | `{ "x": 700, "y": 200, "to": [1000, 420] }` |
| 휠 | `{ "x": 640, "y": 360, "wheel": 760 }` (아래로 760px) |
| 글자 넣기 | 입력창을 누른 다음 `{ "text": "김하늘" }` |
| 값 읽기 | `{ "eval": "total.textContent" }` → 보고에 `total.textContent => "1,284"` |
| 기다리기 | 어느 단계에나 `"wait": 900` (ms. 기본 600, `eval` 뒤는 0) |

`slide` 가 없으면 1번이다. 좌표는 보이는 창의 CSS px 이고, `page-NN.jpg` 의 화소는 그 두 배다.
