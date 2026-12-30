/* One slide of a file that holds a whole deck (pages.py has found them). The page goes there before anybody sees it. S.part: to this one
   of its screens, which stand one below or beside the other; the others are not seen. S.at: so many times it gets S.key, which turns its
   slides, the last time when the slide comes: it turns as its author has made it. Behind each a time of the page goes by at once: a deck
   may take the next key only when what moved is over. */
const ihStep = (S, time) => {
  const { document, MessageChannel, KeyboardEvent, TransitionEvent, AnimationEvent } = window, { getItem } = Storage.prototype;
  let on = 0;
  S.own = "a,button,input,select,textarea,label,summary,[role=button],[onclick]";          // what a click is for (keys.js)
  Storage.prototype.getItem = function (k) { return on ? getItem.call(this, k) : null; };          // where the deck was left counts nothing here
  // the change itself, without the pictures of its way
  if (document.startViewTransition) document.startViewTransition = how => { const done = Promise.resolve((how?.update ?? how)?.()); return { finished: done, ready: done, updateCallbackDone: done, skipTransition() {} }; };
  const { port1, port2 } = new MessageChannel(), tick = () => new Promise(r => { port1.onmessage = r; port2.postMessage(0); });
  const press = (key = S.key) => {
    const keyCode = { " ": 32, PageUp: 33, PageDown: 34, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40 }[key], how = { key, code: keyCode === 32 ? "Space" : key, keyCode, which: keyCode, bubbles: true, cancelable: true, composed: true };
    for (const type of ["keydown", "keyup"]) (document.activeElement || document.body).dispatchEvent(new KeyboardEvent(type, how));
  };
  // The end of a movement is told here: the browser would do that with its next picture, and nobody sees the page yet. What it says of it later is not heard.
  const finish = a => {
    if (a.playState === "idle") return;
    const { target, pseudoElement } = a.effect, { activeDuration, endTime } = a.effect.getComputedTiming(), { transitionProperty: propertyName, animationName } = a, about = { bubbles: true, elapsedTime: activeDuration / 1000, pseudoElement: pseudoElement || "" };
    a.finish();
    if (a.currentTime) a.currentTime = endTime;          // it was 1e-13 before that at times, and played once more it did not begin anew
    if (propertyName) target.dispatchEvent(new TransitionEvent("transitionend", { ...about, propertyName })); else if (animationName) target.dispatchEvent(new AnimationEvent("animationend", { ...about, animationName }));
    a.dispatchEvent(new AnimationPlaybackEvent("finish", { currentTime: a.currentTime }));
  };
  if (S.at) {
    const late = e => { if (e.isTrusted && !(e.timeStamp > on && on)) e.stopImmediatePropagation(); }, { prototype: A } = Animation, { addEventListener: listen } = A, { onfinish } = Object.getOwnPropertyDescriptors(A);
    for (const type of ["transitionend", "animationend"]) addEventListener(type, late, true);
    Object.defineProperty(A, "onfinish", { ...onfinish, set(f) { listen.call(this, "finish", late); onfinish.set.call(this, f); } });
    A.addEventListener = function (...a) { listen.call(this, "finish", late); listen.apply(this, a); };
  }
  // When which movement is over, in the time of the page. Until then it stands: it must not end by itself before that is told.
  // To ask for them is also to look: a transition begins only from a look that has been.
  const ends = new Map(), mind = () => {
    for (const a of document.getAnimations()) {
      const { endTime } = a.effect?.getComputedTiming() || {};
      if (ends.has(a) || a.playState !== "running" || !(endTime < 1e7) || a.timeline !== document.timeline) continue;
      ends.set(a, performance.now() + Math.max(0, endTime - (a.currentTime || 0)));
      a.pause();
    }
  };
  // Timers, pictures and the ends of movements come in their order, and behind each what it has set going (React and an address with
  // another # answer some messages later). After a while not every picture comes any more, at last not every timer: a page may draw
  // without an end.
  const pass = async () => {
    const from = time.clock(), till = performance.now() + 2400;
    for (let idle = 0, now; await tick(), (now = performance.now()) < till;) {
      mind();
      const took = time.clock() - from, next = Math.min(time.next(took < 20 ? 16 : 400), ...[...ends.values()].map(t => t - now)), more = next > 16 && idle < 4;
      idle = more ? idle + 1 : 0;
      time.jump(Math.min(till - now, took > 100 ? 400 : more ? 16 : Math.max(1, next)));
      for (const [a, t] of ends) if (Math.min(t, till) <= performance.now()) { ends.delete(a); finish(a); }
    }
  };
  // place, width and height; what a drawing holds has no other
  const box = e => { const { x, y, width, height } = e.getBoundingClientRect(); return e.offsetWidth === undefined ? [x, y, width, height] : [e.offsetLeft, e.offsetTop, e.offsetWidth, e.offsetHeight]; };
  // the first row of boxes, one below or beside the other, of one width; most have the proportion of the slide, some may be higher
  const parts = () => {
    const near = (a, b) => Math.abs(a / b - 1) < .03, high = (w, h) => h / w * innerWidth / innerHeight;
    for (const e of [document.body, ...document.body.querySelectorAll("*")]) {
      const all = [...e.children].map(x => [x, ...box(x)]).filter(([x, , , w, h]) => w > .45 * innerWidth && high(w, h) > .97 && !/^(img|video|canvas)$/i.test(x.nodeName));
      if (all.length > 1 && all.filter(([, , , w, h]) => near(high(w, h), 1)).length >= all.length / 2 && all.every(([, x, y, w], i) => {
        const [, left, top, wide, tall] = all[i && i - 1];
        return !i || near(w, wide) && (y - top > .97 * tall || x - left > .97 * wide);
      })) return all.map(([x]) => x);
    }
    return [];
  };
  let all;
  const roll = () => {
    all ??= parts();
    const part = all[S.part], set = (e, k, v) => e.style.setProperty(k, v, "important"), higher = part && box(part)[3] > 1.03 * innerHeight;
    if (!part) return;
    for (const e of all) if (e !== part) set(e, ...higher ? ["display", "none"] : ["visibility", "hidden"]);
    if (higher) return;         // it scrolls as every page that is higher than its slide
    S.still = true;             // the others do not (block-stage.js)
    for (let e = part; e = e.parentElement;) if (e === document.body || e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2) { set(e, "overflow", "hidden"); set(e, "scroll-snap-type", "none"); }
    // to its own place, wherever a movement has it now
    const a = animate.call(part, [{ offset: 0, transform: "none", translate: "none", rotate: "none", scale: "none" }], 1);
    a.pause();
    scrollIntoView.call(part, { behavior: "instant", block: "center", inline: "center" });
    a.cancel();
  };
  // what belongs to another of the screens is on another slide now: the show goes there
  const turn = e => {
    const n = on && all ? all.findIndex(x => x.contains(e)) : -1, { pptHtml } = window;
    return n >= 0 && n !== S.part && (pptHtml.gotoSlide(pptHtml.deck.n + n - S.part), true);
  }, { scrollIntoView, animate } = Element.prototype;
  Element.prototype.scrollIntoView = function (how) { if (!turn(this)) scrollIntoView.call(this, how); };
  return window.__ihGo = {
    press, pass, parts, turn,
    stay() { if (S.still) roll(); },          // a new zoom of PowerPoint for Mac moves every line by a little
    settle() { mind(); tick().then(mind); },          // the scripts of the page have run, then what waited for that
    async walk(ready, seen) {
      await tick();
      if (S.at) mind();
      await ready;
      if (!S.at) return roll();
      await pass();
      for (let n = 1; S.key && n < S.at; n++) { press(); await pass(); }
      if (seen?.()) { press(); await pass(); this.begin(() => {}); }            // somebody waits for it already: what brings it in goes by too
    },
    begin(go = press) { if (!S.at) roll(); if (on) return; on = performance.now(); delete document.startViewTransition; if (S.at) go(); }
  };
};
