/* For the build only (pages.py, Page.split): the slides of a file that holds a whole deck. They are its screens in a row, or what a key
   turns, looked at behind each press (step.js). A page that keeps most of its words is no deck. big: also say
   which large pictures each slide shows, so that it holds no others. */
async big => {
  const { parts, press, pass } = window.__ihGo, { own } = window.__ihStep, body = document.body, root = document.documentElement, range = document.createRange(), look = getComputedStyle, sizes = {}, restless = new WeakSet();
  const shown = e => e.checkVisibility({ opacityProperty: true, visibilityProperty: true }), line = s => s.replace(/\s+/g, " ").trim();
  const inside = (from, to, end) => Math.max(0, Math.min(to, end) - Math.max(from, 0)), size = b => inside(b.left, b.right, innerWidth) * inside(b.top, b.bottom, innerHeight);
  // the words and pictures in the window, with their places; what moves by itself is left out
  const seen = () => {
    const all = [], w = document.createTreeWalker(body, 5);
    for (let n; n = w.nextNode();) {
      const words = n.nodeType === 3, e = words ? n.parentElement : n, what = words ? line(n.data) : /^(img|svg|canvas|video)$/i.test(n.nodeName) && !n.querySelector("foreignObject") && n.nodeName + (n.currentSrc || "").slice(-40);
      if (!what || restless.has(e)) continue;
      range.selectNode(n);
      const b = range.getBoundingClientRect(), s = size(b);
      if (s > 4 && shown(e)) all.push([e, [what, b.x >> 3, b.y >> 3].join(), s, what, words]);
    }
    return all;
  };
  const sum = l => l.reduce((n, [, , s]) => n + s, 0), lost = (a, b, by = 1) => { const there = new Set(b.map(x => x[by])); return a.filter(x => !there.has(x[by])); };
  const main = l => l.some(x => x[4]) ? l.filter(x => x[4]) : l, other = (a, b) => (sum(lost(a, b)) + sum(lost(b, a))) / (sum(main(a)) || 1);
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
  const still = l => l.filter(([e]) => !restless.has(e)), calm = async () => {
    for (let n = 2, was = seen(); ; n--) {
      await pass();
      const now = seen(), moved = [...lost(was, now), ...lost(now, was)];
      if (!n) for (const [e] of moved) restless.add(e);
      if (!n || !moved.length) return still(now);
      was = now;
    }
  };
  for (const key of window.Reveal ? [" "] : ["ArrowRight", " ", "ArrowDown", "PageDown"]) {
    const first = await calm(), slides = [await slide()];
    let was = first, last = first, idle = 0, loop = false;
    // a press may change no word, only a colour: the third one in a row is the end
    while (idle < (slides.length > 1 ? 3 : 1) && slides.length < 200) {
      press(key);
      const now = await calm(), d = other(still(was), now);
      if (loop = d > 0 && slides.length > 1 && !other(still(first), now)) break;
      idle = d ? 0 : idle + 1;
      if (d) last = now;
      slides.push(await slide());
      was = now;
    }
    if (idle) slides.length -= idle;
    if (slides.length === 1) continue;
    const m = main(first);
    if (slides.length < (loop ? 3 : 2) || sum(m) - sum(lost(m, last, 3)) > .35 * sum(m)) return null;
    // does a click beside everything turn it too? (2: on its left third back)
    const click = async x => { const [clientX, clientY] = [x * innerWidth, innerHeight / 2], e = document.elementFromPoint(clientX, clientY); if (!e || e.closest(own)) return []; e.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true, composed: true, clientX, clientY })); return calm(); };
    const end = await calm();
    press({ ArrowDown: "ArrowUp", PageDown: "PageUp" }[key] || "ArrowLeft");
    const before = await calm(), on = other(before, end) && !other(end, await click(.7));
    return { key, slides, sizes, click: on ? !other(before, await click(.2)) + 1 : 0 };
  }
  return null;
}
