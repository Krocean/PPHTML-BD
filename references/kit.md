# 디자인 키트 (assets/kit, assets/templates)

테마, 부품, 차트, 발표 도구의 묶음이다. **틀이 아니라 도구 상자다.** 페이지는 그냥 웹 페이지이고([modern-web.md](modern-web.md)) 내용에 맞게 자유롭게 짠다. 여기서는 필요한 것만 꺼내 쓴다. 맞는 부품이 없으면 그 장의 `<style>` 과 스크립트로 직접 만든다. 어떤 CSS·JavaScript 와도 섞어 쓴다.

## 목차

1. [페이지의 뼈대](#1-페이지의-뼈대)
2. [테마](#2-테마)
3. [보기 좋게](#3-보기-좋게)
4. [배치와 글자](#4-배치와-글자)
5. [부품](#5-부품)
6. [스크립트 없이 되는 동작](#6-스크립트-없이-되는-동작)
7. [발표 도구](#7-발표-도구-kit-deckjs)
8. [PH 함수](#8-ph-함수)
9. [예시 페이지 23종](#9-예시-페이지-23종)

## 1. 페이지의 뼈대

`pptm.py new` 가 만드는 폴더에는 `kit/`(키트 사본), `pages/`, `job.json` 이 있다. 페이지는 두 가지다.

- **자유 페이지** `<html class="ph-free">`: 빈 페이지가 이렇다. 크기, 스크롤, 바탕을 페이지가 정한다. 테마 변수와 발표 도구, 골라 쓴 부품만 남는다.
- **키트 페이지** (클래스 없음): 예시 페이지가 이렇다. 1280 × 720 에 꽉 찬 고정 화면이고 아래 뼈대를 쓴다.

```html
<title>핵심 지표</title>                                    <!-- 장 고르기 화면에 나오는 이름 -->
<link rel="stylesheet" href="../kit/theme-cobalt.css">    <!-- 테마는 하나만, kit.css 보다 먼저 -->
<link rel="stylesheet" href="../kit/kit.css">
<body>
<div class="ph-page"> 본문 </div>
<script src="../kit/kit.js"></script>                        <!-- 본문 뒤, 내 스크립트 앞 -->
<script src="../kit/kit-deck.js"></script>                   <!-- 발표 도구(7장). 빼도 된다 -->
<script>
PH.nav({ brand: "발표 이름", links: [["표지", 1], ["지표", 2]], page: 2 }); PH.ring(); PH.deck();
const DATA = { … };                                          // 숫자는 맨 위 한 곳에
PH.onShow(() => { /* 화면 채우기 */ });
</script>
```

## 2. 테마

한 파일이 색, 글꼴, 모서리, 그림자를 모두 정한다. 페이지의 `theme-*.css` 한 줄을 바꾸면 전혀 다른 화면이 된다. 모습은 `assets/kit/themes.png`.

| 테마 | 바탕 | 무엇을 따랐나 | 글꼴 |
|---|---|---|---|
| `cobalt` | 밝음 | 기본. 흰 바탕 + 파랑 | Noto Sans KR |
| `paper` · `ink` · `forest` | 종이색 · 어두움 · 연한 초록 | 읽는 글, 큰 화면 발표 | 제목 Noto Serif KR |
| `snow` | 순백 | 검정 + 주황 한 색 | Noto Sans KR |
| `seoul` | 밝음 | 한국 소비자 앱의 느낌 | Pretendard |
| `indigo` · `midnight` | 밝음 · 어두움 | 핀테크 화면, 어두운 제품 화면의 느낌 | Inter + Pretendard |
| `cupertino` · `geist` | 밝음 | 제품 소개, 개발 도구 화면의 느낌 | Pretendard · Geist |
| `material` · `fluent` · `carbon` · `cloudscape` · `primer` | 밝음 (`carbon-dark` `primer-dark` 어두움) | 각 회사가 공개한 디자인 토큰 | Roboto, Segoe UI, IBM Plex Sans KR, Open Sans + 한글 글꼴 |

어느 것도 그 회사의 공식 자료가 아니다. 회사 로고나 이름을 넣어 공식 자료처럼 보이게 쓰지 않는다. 내 디자인으로 테마 만들기는 [design-from-reference.md](design-from-reference.md).

변수는 `var(--ph-accent)` 처럼 가져다 쓰고, 색과 모서리를 페이지에 직접 적지 않는다(그래야 테마를 바꿔도 깨지지 않는다).
색 `--ph-bg` `bg2` `surface` `ink` `ink2` `ink3` `line` `accent` `accent-ink`(강조색 위의 글자) `accent-soft` `accent-deep` `good` `bad` `warn`(각각 `-soft`) `c1`~`c6`(차트) `hover` `press` · 글자 `--ph-display`(제목 글꼴) `display-weight` `display-tracking` `body` `strong-weight` · 모양 `--ph-radius` `radius-s` `radius-btn` `shadow` `shadow-pop`

## 3. 보기 좋게

**슬라이드처럼 만들지 말고 잘 만든 웹 제품 화면처럼 만든다.**

- 한 장에 말하려는 것 하나. 제목은 그 장의 결론을 문장으로 쓰고([storytelling.md](storytelling.md)), 강조할 낱말만 `<em>`.
- 여백을 아끼지 않는다: 카드 안쪽 22px 이상, 요소 사이 16~28px. 글자는 13px 아래로 내려가지 않는다.
- 누를 수 있는 것은 눌러 보고 싶게: 마우스를 올리면 반응하고, 누르면 화면의 다른 부분이 바뀐다.
- 숫자는 큰 글자로, 단위는 작게. 증감은 `ph-good` / `ph-bad` 색으로.
- 장식용 흐림과 그림자 남발, 여러 색 섞기, 테두리 두른 상자의 나열은 슬라이드처럼 보이게 한다.
- 움직임은 작은 요소의 `opacity` 와 `transform` 으로. 끊김을 재고 고치는 법은 [smooth.md](smooth.md).

## 4. 배치와 글자

| 클래스 | 뜻 |
|---|---|
| `ph-page` · `ph-page ph-plain` | 본문 틀(머리 아래 96px 부터, 좌우 64px. 쓸 높이 576px) · 머리가 없는 장 |
| `ph-row` (`ph-g12` `ph-g28` `ph-g40`, `ph-mid` `ph-end`) | 같은 폭으로 가로로. 간격, 세로 맞춤. 자식의 폭: `ph-w25` `ph-w33` `ph-w40` `ph-w50` `ph-w60` `ph-auto` |
| `ph-stack` (`ph-s8` `ph-s24` `ph-s32`) | 세로로 쌓기 |
| `ph-colflex` + `ph-fill` | 세로 틀과, 남은 높이를 다 차지하는 자식 |
| `ph-mt8/16/24/32/48` `ph-right` `ph-center` | 위 여백, 정렬 |
| `ph-label` `ph-mega` 92 `ph-display` 58 `ph-h1` 40 `ph-h2` 27 `ph-h3` 18 `ph-lead` 19 `ph-small` 13.5px | 글자 크기. 제목 안의 `<em>` 은 강조색 |
| `ph-muted` `ph-faint` `ph-num` `ph-good` `ph-bad` `ph-warn` `ph-accent` | 옅은 글자, 제목 글꼴의 숫자, 색 |

차트 자리는 크기가 정해진 상자여야 한다(카드 안에 `position: absolute` 로 잡은 `<div>` 가 흔한 방법이다).

## 5. 부품

| 부품 | 마크업 |
|---|---|
| 카드 | `<div class="ph-card">` + `ph-flat`(선) `ph-tint`(옅은 바탕) `ph-hot`(누를 수 있음) `is-on`(선택됨) |
| 단추 · 칩 | `<span class="ph-btn">글자<i>→</i></span>`, `ph-btn ph-ghost` · `<span class="ph-chip is-on">` |
| 묶음 단추 | `<div class="ph-seg"><span class="is-on">1분기</span><span>2분기</span></div>` |
| 탭 | `ph-seg` 나 `ph-chips` 안의 단추에 `data-tab="p1"`, 내용 `<div class="ph-panel is-on" id="p1">` 들은 서로 형제로. 누른 단추와 그 내용에 `is-on` 이 붙는다 |
| 배지 | `<span class="ph-badge ph-good">정상</span>` (`ph-bad` `ph-warn` `ph-plain`) |
| 숫자 카드 | `<div class="ph-card ph-kpi"><div class="ph-kpi-label">…</div><div class="ph-kpi-value"><span data-count="1284"></span><small>명</small></div><div class="ph-kpi-delta ph-good">+12%</div></div>` |
| 진행 막대 | `<div class="ph-meter"><i data-w="72"></i></div>` |
| 단계 | `<div class="ph-step"><span class="ph-step-n">1</span><div class="ph-step-t">제목</div><div class="ph-step-d">설명</div></div>` + `PH.steps` |
| 질문 | `<div class="ph-acc"><div class="ph-acc-q">질문</div><div class="ph-acc-a"><div>답</div></div></div>` (부모에 `data-single`: 하나만 열림) |
| 스위치 | `<span class="ph-switch"><i></i></span>` (누르면 `is-on`, `ph-change` 이벤트) |
| 구분선 · 띠 | `<hr class="ph-rule">` · `<div class="ph-band">` |

## 6. 스크립트 없이 되는 동작

| 마크업 | 동작 |
|---|---|
| `data-goto="3"` · `data-next` · `data-prev` | 3번 장으로 · 다음 · 이전 (Mac 의 쇼에서는 키로 넘기라는 안내가 뜬다) |
| `data-count="1284"` (`data-digits="1"`) · `ph-meter > i[data-w]` | 장이 나타날 때 0부터 올라간다 · 채워진다 |
| `ph-rise`, `ph-d1`~`ph-d6` | 장이 나타날 때 차례로 올라온다(작은 것만. 큰 카드에 붙이면 움직이지 않는다) |
| `ph-frag` | 숨어 있다가 "다음"마다 하나씩 나온다. 다 나오면 다음 장으로. Mac 의 쇼에서는 0.5초마다 저절로 나온다(키를 PowerPoint 가 갖는다). 정지 그림에는 모두 있다 |
| `data-zoom` | 누르면 화면 가운데로 크게, 다시 누르면 제자리 |
| `data-tip="설명"` | 마우스를 올리면 설명이 뜬다 |

## 7. 발표 도구 (kit-deck.js)

`PH.deck()` 을 부른 페이지에서는 마우스를 **오른쪽 아래 구석**으로 가져가면 작은 막대(이전 · 쪽 번호 · 다음 · 연필 · 펜)가 나온다. 평소에는 보이지 않고 슬라이드 그림에도 찍히지 않는다. 일부러 그렇게 했으니 늘 보이게 바꾸지 않는다.

`PH.deck({ dock, edit, pen, progress: false, autoNext: 12 })`: 끄고 싶은 것을 `false` 로. `progress` 는 화면 맨 아래의 가는 진행선(자유 페이지에서는 기본으로 없다), `autoNext` 는 12초 뒤 다음 장.

| 도구 | 쓰는 법 |
|---|---|
| 장 고르기 | "다음"·"이전"이나 쪽 번호를 0.45초 넘게 누르면 모든 장의 그림이 뜬다. 골라 누른다 |
| 고치기 | 연필. 글자를 누르고 입력, 끌어서 옮기기, 가− / 가+, 원래대로 |
| 펜 | 화면에 그린다. 장을 떠나면 지워진다 |
| 타이머 | `PH.timer(el, 300)`: 누르면 시작/멈춤, 0:00 에 빨갛게 |
| 보관 | `PH.keep("이름", 값)` · `PH.kept("이름", 기본값)`: 투표 수, 켠 스위치 같은 값 |

- **어디에 남나**: PowerPoint for Windows 에서는 파일에 남는다(닫을 때 저장해야 한다). 쇼가 끝나면 슬라이드 그림도 고친 모습으로 바뀌고, `pptm.py 덱.pptm --web` 의 웹 버전에도 따라간다. 웹 버전에서 고친 것은 그 브라우저에만, Mac 의 쇼에서 고친 것은 그 쇼 동안만 남는다.
- **무엇을 고칠 수 있나**: 화면에 보이는 글자(스크립트가 만든 것도). 머리 메뉴, 차트, 표와 `ph-noedit` 를 붙인 곳은 빠진다. 스크립트가 그 자리를 다시 쓰면(탭 전환 등) 고친 것이 덮인다.
- 원본 HTML 은 바뀌지 않는다. 계속 쓸 문구는 원본에서 고치고 다시 만든다.
- 함수로도: `PH.picker.open()` · `PH.edit.on()` `off()` `reset()` · `PH.pen.on()` `off()` `clear()` · `PH.zoom.on(el)` `off()`

## 8. PH 함수

**머리와 포인터**: `PH.nav({ brand, links: [[이름, 장번호], …], page, next: true })` 사이트 머리 · `PH.ring()` 포인터를 따라다니는 고리(청중이 어디를 누르는지 본다)

**차트**: 첫 인자는 크기가 정해진 빈 요소다. `onPick` 은 누른 것의 `(번호, 그 항목)` 을 받는다(막대는 이름표, 표는 `(그 행)`). 장이 나타날 때 그려지고, 마우스를 올리면 값이 뜬다. 돌려받은 것의 `update({ … })` 로 내용을 바꾼다. 색은 테마의 `c1`~`c6` 순서, 따로 정하려면 계열에 `color: "c3"`.
- `PH.bars(el, { labels, values, unit, max, digits }, onPick)`, 여러 계열은 `series: [{ name, values }, …]`
- `PH.lines(el, { labels, series, unit, digits, area: true })` · `PH.donut(el, { items: [{ label, value }, …], unit, center }, onPick)` · `PH.spark(el, [3, 5, 4], "c2")`

**표**: `PH.table(el, { cols: [{ key, label, num: true, digits, unit, bar: true, badge: { "값": "ph-good" } }, …], rows, sort, desc }, onPick)`. 돌려주는 것: `update(rows)`, `pick(row)`

**조작**: `PH.slider(el, { min, max, step, value }, onChange)` → `set(v)` `get()` · `PH.steps(box, onChange(i, el), 자동전환ms)` · `PH.timeline(el, [{ when, what }, …], onPick, 시작번호)` · `PH.selectTab("패널id")`

**나타남과 시간**
- `PH.onShow(fn)` / `PH.onHide(fn)`: 장이 나타날 때마다 / 떠날 때. 크기를 재서 그리는 것은 여기와 `PH.onResize(fn)` 에서 한다(미리 불러올 때 잰 크기는 다를 수 있다).
- `PH.wait(ms, fn)` · `PH.every(ms, fn)` · `PH.stop(id)`: 장을 떠나면 저절로 멈추는 타이머. `setTimeout` 대신 쓴다.
- `PH.animate(ms, t => { … }, done)`(t 는 0에서 1까지) · `PH.countUp(el, 값, 소수자리, ms)` · `PH.type(el, "글", done)`
- `PH.loop((t, dt) => { … })`: 캔버스·WebGL 용 루프. **장이 화면에 있을 때만 돈다.** 돌려받은 함수를 부르면 끝난다. `PH.dpr(2)`: 캔버스를 그릴 배율(쇼는 4K 라 3배로 그리면 2배보다 2.25배를 더 칠한다. 흐릿한 것은 `PH.dpr(1)`).
- `PH.still()`: 움직임 없이 마지막 모습을 그려야 할 때 참(미리 불러오는 중, 느린 PC).
- 느린 PC 에서는 프레임이 22 아래로 0.7초씩 세 번 이어지면 그 장의 움직임을 끈다(`html.ph-lite`). 다음에 나타날 때 되살려 다시 잰다. 쓰지 않으려면 `PH.lite(false)`.

**작은 도구**: `PH.$` `PH.$$` · `PH.make(tag, class, text, parent)` · `PH.svg(tag, attrs, parent)` · `PH.on(el, type, fn)` · `PH.fmt(1234.5, 1)` → `"1,234.5"` · `PH.color("c1")` · `PH.goto(n)` `PH.next()` `PH.prev()`

**도형으로 남기기**: `kit-shapes.js` 를 부른 페이지에서 `PH.toShapes()` → [shapes.md](shapes.md) 5장

## 9. 예시 페이지 23종

"이런 화면이 된다"는 견본이다. 내용이 딱 맞을 때 가져와 고치거나 부품 쓰는 법을 베낀다. 모습은 `assets/templates/gallery.png`, 가져오기는 `pptm.py new 폴더 cover kpi "직접 쓸 장"`. 내용은 모두 지어낸 것이다.

| 이름 | 무엇 | 바꿀 곳 |
|---|---|---|
| `cover` · `agenda` | 표지 · 목차 | 문구, `data-count` 와 `PH.spark` 값 · 카드의 `data-goto` |
| `statement` · `bignumber` | 한 문장 · 큰 숫자 | 문장과 `ph-frag` 숫자 셋 · `FACTS` |
| `problem` · `market` | 문제와 해법 · 시장 | `VIEWS` · `TIERS`(바깥 원부터) |
| `matrix` · `features` | 경쟁 · 기능 | `AXES`, `ITEMS`(x, y 0~100) · 단계 문구, `FEATURES` |
| `pricing` · `compare` | 가격 · 방안 비교 | `PLANS` · `CRITERIA`, `OPTIONS` |
| `kpi` · `trend` | 지표 · 추이 | `DATA` · `LABELS`, `METRICS` |
| `table` | 표 | `ROWS`, 열(`cols`), `FILTERS` |
| `timeline` · `process` | 일정 · 절차 | `STEPS`, `NOW` · 단계 문구, `DETAIL` |
| `whatif` · `ask` | 가정 바꿔 보기 · 투자 요청 | `NOW`, `START`, `calc()` · `START`, `BURN`, `USE`, `GOALS` |
| `team` · `quote` | 팀 · 후기 | `TEAM` · `QUOTES` |
| `poll` · `closing` | 현장 투표 · 정할 일 | `OPTIONS` · `TODOS` (누른 값이 파일에 남는다) |
| `faq` · `end` | 질문 · 끝 | HTML 문구 · 문장, 카드 셋, `PH.timer` 초 |

추천 구성: `pptm.py new 폴더 review`(보고) `pitch`(투자 유치) `keynote`(제품 발표) `report`(업무 보고) `workshop`(회의). 순서의 이유는 [storytelling.md](storytelling.md). 장을 더하거나 빼면 모든 페이지의 `PH.nav` 의 `links` 와 `page` 를 같이 고친다.

**슬라이드의 한 부분에 쓸 때**: 머리(`PH.nav`)와 페이지 제목을 빼고 `ph-page ph-plain` 에 `style="padding: 20px 28px"`. 차트 하나와 숫자 두세 개가 알맞다. 바탕은 슬라이드와 맞춘다(흰 슬라이드면 `snow` 나 `cobalt`). `job.json` 의 `area` 를 적은 뒤 `pptm.py job.json --check` 로 그 크기에서 본다.
