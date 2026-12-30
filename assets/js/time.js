/* The time of a page begins when its slide comes. The page is loaded before that and its scripts run at once; but their timers, their
   pictures and their clock stand still until then, as its CSS animations do: nothing is over before anybody has seen it, what belongs
   together keeps its order, and the page looks as on the still picture of its slide, however long it has waited. What it may need to
   get ready goes on, timers of up to 10 ms and the first picture, and so does the time of day. (One slide of a file that holds a whole
   deck, step.js, goes there before anybody sees it: there the time goes by in jumps, each as far as next says.)
   ask: called when the page wants a picture (requestAnimationFrame); serve gives it. */
const ihTime = ask => {
  const { setTimeout, setInterval, clearTimeout, cancelAnimationFrame, performance } = window, clock = performance.now.bind(performance);
  const line = new Map(), begun = new Map(), still = new Map(), hold = (x, go, stop = go) => { if (x && !still.has(x)) { still.set(x, go); stop(x); } };
  const hidden = Object.getOwnPropertyDescriptor(Document.prototype, "hidden").get.bind(document);
  let list = new Map(), served = list, id = 1e6, waits = true, told = false, blank = false, now = clock(), lost = 0, at = 0, seen = 0, ago = 2400 * (window.__ihStep?.at || 0);
  const later = (start, how) => { line.set(++id, Object.assign(start, how)); return id; }, then = f => waits ? later(f) : f(), attempt = (f, ...a) => { try { return f(...a); } catch (e) { reportError(e); } };
  const timer = (start, most) => (f, ms, ...a) => {
    const due = at + Math.max(0, +ms || 0);
    if (!waits) return start(f, ms, ...a);
    if (due > (ago ? -1 : most) || typeof f !== "function") return later(() => start(f, ms, ...a), { due: now + due, ms: +ms || 0, every: start === setInterval, go: () => f(...a) });
    return start(() => { at = due; attempt(f, ...a); queueMicrotask(() => { at = 0; }); }, ms);
  };
  // the timers that count where time goes by in jumps, the first one first: a longer one turns the deck by itself or drives a clock
  const brief = () => [...line].filter(([, t]) => t.ms <= (t.every ? 900 : 2000)).sort((a, b) => a[1].due - b[1].due);
  const frames = t => { t = seen = Math.max(seen, t); served = list; list = new Map(); served.forEach(f => attempt(f, t)); };          // never back: Lottie would stop
  // The clock moves with every look: a script may wait for it. The Web Animations and the events tell their times by the same one.
  // Nobody sees the page yet; it hears that it is seen: Highcharts and others would leave out what moves.
  performance.now = () => waits ? now += .01 : clock() - lost;
  // Date.now() is the time of day; who has taken this function out of Date (GSAP) counts with it how long something lasts.
  // Where a time is to go by at once, the time of day stands before that one: a deck may take a key only some time after the last.
  const { Date } = window, today = Date.now, born = today() - clock(), day = () => today() - ago;
  Date.now = function () { "use strict"; return this === Date || this === window.Date ? day() : Math.floor(born + performance.now()); };
  if (ago) window.Date = new Proxy(Date, { construct: (T, a, by) => Reflect.construct(T, a.length ? a : [day()], by) });
  for (const [{ prototype: P }, name] of [[AnimationTimeline, "currentTime"], [Animation, "startTime"], [Event, "timeStamp"], [Document, "hidden"], [Document, "visibilityState"]]) try {
    const p = Object.getOwnPropertyDescriptor(P, name), by = (v, n) => typeof v === "number" ? v + n * (waits ? clock() - now : lost) : !waits ? v : v === true ? false : v === "hidden" ? "visible" : v;
    Object.defineProperty(P, name, { ...p, get() { return by(p.get.call(this), -1); }, ...p.set && { set(v) { p.set.call(this, by(v, 1)); } } });
  } catch {}
  // So it is to hear that somebody sees it or does no longer when that is news: what it starts then runs already.
  document.addEventListener("visibilitychange", e => { if (waits || hidden() === told) e.stopImmediatePropagation(); else told = !told; });
  // What goes by a time of its own stands: a drawing, the charts of ECharts, Chart.js and Highcharts, jQuery and Anime, which take the time of day.
  // Before the next show (block-shim.js) the charts and drawings go back to their beginning.
  const stand = () => {
    if (window.__ihStep?.at) return;            // what the slides before this one show is over
    const { echarts, Chart, Highcharts, jQuery, AnimeJS = [] } = window;
    try {
      for (const e of document.querySelectorAll("[_echarts_instance_]")) {
        const c = echarts?.getInstanceByDom(e), o = !waits && c?.getOption();
        if (o && !o.timeline?.length) { c.clear(); c.setOption(o); }
        hold(c?.getZr().animation, a => a.resume(), a => a.pause());
      }
      for (const c of Object.values(Chart?.instances || {})) if (c.options.animation?.duration > 0) hold(c, c => c.update(), c => { c.stop(); c.reset(); c.draw(); });
      for (const { anim } of jQuery?.timers || []) hold(anim, a => { a.startTime = Date.now(); });
      if (waits) hold(Highcharts?.Fx?.prototype, () => {}, F => { const { step } = F; let from; F.step = function (end) { this.startTime = Math.max(this.startTime, waits ? Date.now() : from ||= Date.now()); return step.call(this, end); }; });
      for (const s of document.querySelectorAll("svg:has(animate,animateMotion,animateTransform,set)")) hold(s, s => s.unpauseAnimations(), s => { s.pauseAnimations(); s.setCurrentTime(0); });
      if (waits) for (const { engine } of AnimeJS) if (engine && !still.has(engine)) engine.pause().resume();
    } catch {}
  };
  // All that moves, also in the open roots of elements.
  const roots = n => [n, ...[...n.querySelectorAll("*")].flatMap(e => e.shadowRoot && e !== document.body ? roots(e.shadowRoot) : [])], moving = () => roots(document).flatMap(r => r.getAnimations());
  // What the scripts of a page that is still being read set going for less than half a second is no entrance: a button gets the colour of
  // the chosen one, a slider goes to its value. That is over at once.
  const settle = () => { if (ago) window.__ihGo.settle(); else for (const a of moving()) if (a.transitionProperty && a.effect.getComputedTiming().endTime < 500) a.finish(); };
  // What a script has set in motion stands at its beginning. A new zoom of PowerPoint for Mac puts others in the place of some.
  const keep = () => { if (waits) for (const a of moving()) if (a.playState === "running" && a.timeline === document.timeline) hold(a, a => a.playState === "idle" || a.play(), a => { a.pause(); if (a.transitionProperty) a.currentTime = 0; }); };
  // Everything has loaded: the first picture. A page may want it later: it gets it then.
  const ready = () => {
    if (!waits) return;
    stand();
    blank = !list.size;
    frames(now += 16);
    for (const { engine } of window.AnimeJS || []) hold(engine, e => e.resume(), e => e.pause());
    keep();
  };
  return {
    stand, settle, ready, keep, hidden, roots, moving, setTimeout: timer(setTimeout, 10), setInterval: timer(setInterval, -1), clear: n => { if (!line.delete(n = +n)) clearTimeout(begun.get(n) ?? n); },
    request: f => {
      list.set(++id, f);
      if (list.size === 1) ask();
      if (blank) { blank = false; setTimeout(ready); }
      return id;
    },
    cancel: n => { if (!list.delete(n) && !served.delete(n)) cancelAnimationFrame(n); },
    then,
    Observer: new Proxy(IntersectionObserver, { construct: (T, [f, how], by) => Reflect.construct(T, [(...a) => then(() => f.apply(a[1], a)), how], by) }),
    clock, next: picture => Math.min(list.size ? picture : 1e9, (brief()[0]?.[1].due ?? 1e9) - now),
    jump(by) {
      blank = false;
      now += by;
      ago = Math.max(0, ago - by);
      for (const [n, t] of brief()) if (t.due <= now && line.has(n)) { if (t.every) t.due = now + Math.max(4, t.ms); else line.delete(n); attempt(t.go); }
      frames(now);
    },
    wants: () => !waits && list.size > 0,
    serve: t => { if (!waits) frames(t - lost); },
    begin() {
      if (waits) lost = clock() - now;
      waits = false;
      for (const [x, go] of still) { still.delete(x); attempt(go, x); }
      for (const [n, start] of line) { line.delete(n); begun.set(n, attempt(start)); }
      ask();
    }
  };
};
