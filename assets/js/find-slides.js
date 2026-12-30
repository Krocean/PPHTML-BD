/* For the build only (pages.py, Page.split): the slides of a file that holds a whole deck. They are its screens in a row, or what a key
   turns, looked at behind each press (step.js). A page that keeps most of its words is no deck. big: also say
   which large pictures each slide shows, so that it holds no others. */
async big => {
  const { parts, press, pass } = window.__ihGo, { own } = window.__ihStep, body = document.body, root = document.documentElement, range = document.createRange(), look = getComputedStyle, sizes = {}, restless = new WeakSet();
  const shown = e => e.checkVisibility({ opacityProperty: true, visibilityProperty: true }), line = s => s.replace(/\s+/g, " ").trim();
  const inside = (from, to, end) => Math.max(0, Math.min(to, end) - Math.max(from, 0)), size = b => inside(b.left, b.right, innerWidth) * inside(b.top, b.bottom, innerHeight);
  // what is in the window: of each element its place, its colours and its words (looks); all words and pictures with their places (words)
  const seen = () => {
    const looks = new Map(), words = [], w = document.createTreeWalker(body, 5, n => n.nodeType === 3 || n.checkVisibility({ opacityProperty: true }) || look(n).display === "contents" ? 1 : 2);
    for (let n = body; n; n = w.nextNode()) {
      const text = n.nodeType === 3, e = text ? n.parentElement : n, s = look(e), what = text ? line(n.data) : /^(img|svg|canvas|video)$/i.test(n.nodeName) && !n.querySelector("foreignObject") ? n.nodeName + (n.currentSrc || "").slice(-40) : "";
      if (text) range.selectNode(n);
      const b = (text ? range : n).getBoundingClientRect(), at = [what, b.x >> 3, b.y >> 3, b.width >> 3, b.height >> 3].join();
      if (s.visibility !== "visible" || size(b) < 4) continue;
      if (what) words.push([e, at, size(b), what, text]);
      looks.set(e, (looks.get(e) || "") + at + (text ? "" : [s.color, s.opacity, s.backgroundColor, s.backgroundImage.length, s.borderColor, s.boxShadow, s.filter, s.fill, s.stroke, s.strokeDashoffset, s.clipPath, s.textDecorationLine]));
    }
    return { looks, words };
  };
  // the elements of one look that the other has not; what moves by itself counts nowhere
  const moved = (a, b) => [[a, b], [b, a]].flatMap(([x, y]) => { const there = new Set(y.looks.values()); return [...x.looks].filter(([e, v]) => !restless.has(e) && !there.has(v)).map(([e]) => e); });
  const sum = l => l.reduce((n, [, , s]) => n + s, 0), still = ({ words }) => words.filter(([e]) => !restless.has(e)), lost = (a, b, by) => { const there = new Set(still(b).map(x => x[by])); return still(a).filter(x => !there.has(x[by])); };
  const slide = async (at = body) => {
    const every = [...at.querySelectorAll("*")], here = at !== body ? every : every.filter(e => shown(e) && size(e.getBoundingClientRect()) > 4), pics = new Set();
    const top = here.find(e => /^H[1-3]$/.test(e.nodeName)) || here.filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())).sort((a, b) => parseFloat(look(b).fontSize) - parseFloat(look(a).fontSize))[0];
    for (const e of big ? [root, body, at, ...here, ...at === body ? [] : body.querySelectorAll("*")].filter((e, i, all) => i < 3 + here.length || !all[2].parentElement.contains(e)) : []) for (const p of ["", "::before", "::after"]) {
      const s = look(e, p), of = p ? [] : [e.currentSrc, e.poster, e.getAttribute("href"), e.getAttribute("xlink:href")];
      for (const [pic] of [s.backgroundImage, s.maskImage, s.borderImageSource, s.content, ...of].join(" ").matchAll(/data:image\/[^"')\s]{20000,}/g)) {
        const key = pic.length + pic.slice(-40), i = new Image();
        pics.add(key);
        i.src = pic;
        sizes[key] ||= await i.decode().then(() => [i.naturalWidth, i.naturalHeight], () => [1, 1]);
      }
    }
    return { title: line(top?.innerText || "").slice(0, 120), pics: [...pics] };
  };
  // Screens in a row are slides where the page scrolls through them, and no word stands anywhere else but in what stays in the window.
  const all = parts(), scrolls = x => {
    const top = x === root, tall = x.scrollHeight > 1.5 * x.clientHeight, o = look(top && look(x).overflowY === "visible" ? body : x), flow = tall ? o.overflowY : o.overflowX;
    return (tall || x.scrollWidth > 1.5 * x.clientWidth) && (top ? !/hidden|clip/.test(flow) : /auto|scroll/.test(flow));
  };
  const above = function* (e) { for (; e; e = e.parentElement) yield e; }, words = document.createTreeWalker(body, 4);
  if (all.length && [...above(all[0])].some(scrolls)) {
    let alone = true;
    for (let n; n = words.nextNode();) {
      const e = n.parentElement, b = e.getBoundingClientRect();
      if (n.data.trim() && e.checkVisibility() && b.width * b.height > 4 && b.right > 0 && b.bottom > 0 && ![...above(e)].some(x => all.includes(x) || /fixed|sticky/.test(look(x).position))) alone = false;
    }
    const slides = [];
    for (const e of alone ? all : []) slides.push(await slide(e));
    if (alone) return { slides, sizes };
  }
  // what one sees once everything has arrived; what moves on after that moves by itself
  const calm = async () => {
    for (let n = 2, was = seen(); ; n--) {
      await pass();
      const now = seen(), more = moved(was, now);
      if (!n) more.forEach(e => restless.add(e));
      if (!n || !more.length) return now;
      was = now;
    }
  };
  for (const key of window.Reveal ? [" "] : ["ArrowRight", " ", "ArrowDown", "PageDown"]) {
    const first = await calm(), slides = [await slide()];
    let second, was = first, last = first, idle = 0, loop = false;
    // most of the words are still there: a page with something to press, or a game that a key has begun
    const stays = look => {
      const text = still(look).some(x => x[4]), main = l => sum(l.filter(x => x[4] === text)), all = main(still(look));
      return all && all - main(lost(look, last, 3)) > .35 * all;
    };
    // a press may change what is not found here, a drawing on a canvas: the third one in a row is the end
    while (idle < (slides.length > 1 ? 3 : 1) && slides.length < 200) {
      press(key);
      const now = await calm(), other = moved(was, now).length > 0;
      if (loop = other && slides.length > 1 && !lost(first, now, 1).length && !lost(now, first, 1).length) break;
      idle = other ? 0 : idle + 1;
      if (other) { second ||= now; last = now; }
      if (slides.length % 12 === 11 && (stays(first) || stays(second))) return null;
      slides.push(await slide());
      was = now;
    }
    if (idle) slides.length -= idle;
    if (slides.length === 1) continue;
    if (slides.length < (loop ? 3 : 2) || stays(first) || slides.length > 2 && stays(second)) return null;
    // does a click beside everything turn it too? (2: on its left third back)
    const click = async x => { const [clientX, clientY] = [x * innerWidth, innerHeight / 2], e = document.elementFromPoint(clientX, clientY); if (!e || e.closest(own)) return; e.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true, composed: true, clientX, clientY })); return calm(); };
    const end = await calm();
    press({ ArrowDown: "ArrowUp", PageDown: "PageUp" }[key] || "ArrowLeft");
    const before = await calm(), same = (a, b) => !!b && !moved(a, b).length;
    if (slides.length === 2 && !window.Reveal && !same(first, before)) return null;       // begun, with no way back
    const on = !same(before, end) && same(end, await click(.7));
    return { key, slides, sizes, click: on ? same(before, await click(.2)) + 1 : 0 };
  }
  return null;
}
