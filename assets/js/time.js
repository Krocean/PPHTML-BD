/* The time of a page begins when its slide comes. The page is loaded before that and its scripts run at once; but their timers, their
   pictures and their clock stand still until then, as its CSS animations do: nothing is over before anybody has seen it, what belongs
   together keeps its order, and the page looks as on the still picture of its slide, however long it has waited. What it may need to
   get ready goes on, timers of up to 10 ms and the first picture, and so does the time of day. (One slide of a file that holds a whole
   deck, step.js, goes there before anybody sees it: jump lets a time of the page go by at once.)
   ask: called when the page wants a picture (requestAnimationFrame); serve gives it. */
const ihTime = ask => {
  const { setTimeout, setInterval, clearTimeout, cancelAnimationFrame, performance } = window, clock = performance.now.bind(performance);
  const line = new Map(), begun = new Map(), still = new Map(), hold = (x, go, stop = go) => { if (x && !still.has(x)) { still.set(x, go); stop(x); } };
  const hidden = Object.getOwnPropertyDescriptor(Document.prototype, "hidden").get.bind(document);
  let list = new Map(), served = list, id = 1e6, waits = true, blank = false, now = clock(), lost = 0, at = 0, seen = 0, ago = 2400 * (window.__ihStep?.at || 0);
  const later = (start, how) => { line.set(++id, Object.assign(start, how)); return id; }, attempt = (f, ...a) => { try { return f(...a); } catch (e) { reportError(e); } };
  const timer = (start, most) => (f, ms, ...a) => {
    const due = at + Math.max(0, +ms || 0);
    if (!waits) return start(f, ms, ...a);
    if (due > (ago ? -1 : most) || typeof f !== "function") return later(() => start(f, ms, ...a), { due: now + due, ms: +ms || 0, every: start === setInterval, go: () => f(...a) });
    return start(() => { at = due; attempt(f, ...a); queueMicrotask(() => { at = 0; }); }, ms);
  };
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
  // What goes by a time of its own stands: a drawing, the charts of ECharts, Chart.js and Highcharts, jQuery and Anime, which take the time of day.
  const stand = () => {
    if (window.__ihStep?.at) return;            // what the slides before this one show is over
    const { echarts, Chart, Highcharts, jQuery, AnimeJS = [] } = window;
    try {
      for (const e of document.querySelectorAll("[_echarts_instance_]")) hold(echarts?.getInstanceByDom(e)?.getZr().animation, a => a.resume(), a => a.pause());
      for (const c of Object.values(Chart?.instances || {})) if (c.options.animation?.duration > 0) hold(c, c => c.update(), c => { c.stop(); c.reset(); c.draw(); });
      for (const { anim } of jQuery?.timers || []) hold(anim, a => { a.startTime = Date.now(); });
      hold(Highcharts?.Fx?.prototype, () => {}, F => { const { step } = F; let from; F.step = function (end) { this.startTime = Math.max(this.startTime, waits ? Date.now() : from ||= Date.now()); return step.call(this, end); }; });
      for (const s of document.querySelectorAll("svg:has(animate,animateMotion,animateTransform,set)")) hold(s, s => s.unpauseAnimations(), s => { s.pauseAnimations(); s.setCurrentTime(0); });
      for (const { engine } of AnimeJS) if (engine && !still.has(engine)) engine.pause().resume();
    } catch {}
  };
  // What the scripts of a page that is still being read set going for less than half a second is no entrance: a button gets the colour of
  // the chosen one, a slider goes to its value. That is over at once.
  const settle = () => { for (const a of document.getAnimations()) if (a.transitionProperty && a.effect.getComputedTiming().endTime < 500) a.finish(); };
  // Everything has loaded: the first picture, and what a script has set in motion stands at its beginning. A page may want its first picture later: it gets it then.
  const ready = () => {
    if (!waits) return;
    stand();
    blank = !list.size;
    frames(now += 16);
    for (const { engine } of window.AnimeJS || []) hold(engine, e => e.resume(), e => e.pause());
    for (const a of document.getAnimations()) if (a.playState === "running" && a.timeline === document.timeline) hold(a, a => a.play(), a => { a.pause(); if (a.transitionProperty) a.currentTime = 0; });
  };
  return {
    stand, settle, ready, hidden, setTimeout: timer(setTimeout, 10), setInterval: timer(setInterval, -1), clear: n => { if (!line.delete(n)) clearTimeout(begun.get(n) ?? n); },
    request: f => {
      list.set(++id, f);
      if (list.size === 1) ask();
      if (blank) { blank = false; setTimeout(ready); }
      return id;
    },
    cancel: n => { if (!list.delete(n) && !served.delete(n)) cancelAnimationFrame(n); },
    then: f => waits ? later(f) : f(),
    jump(ms) {
      const end = now + ms, slow = clock() + 20;          // pictures without an end are left out then
      const drawn = () => document.getAnimations();        // the look so far: a transition begins only from one that has been
      while (now < end) {
        const by = clock() < slow ? Math.min(end - now, 16) : end - now;
        now += by;
        ago = Math.max(0, ago - by);
        // a longer one turns the deck by itself or drives a clock
        for (const [n, t] of [...line].filter(([, t]) => t.due <= now && t.ms <= (t.every ? 900 : 2000)).sort((a, b) => a[1].due - b[1].due)) if (line.has(n)) { if (t.every) t.due = now + t.ms; else line.delete(n); drawn(); attempt(t.go); }
        drawn();
        frames(now);
      }
    },
    wants: () => !waits && list.size > 0,
    serve: t => { if (!waits) frames(t - lost); },
    begin() {
      if (!waits) return;
      waits = false;
      lost = clock() - now;
      for (const [x, go] of still) attempt(go, x);
      for (const [n, start] of line) { line.delete(n); begun.set(n, attempt(start)); }
      ask();
    }
  };
};
