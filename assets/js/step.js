/* One slide of a file that holds a whole deck (pages.py has found them). The page goes there before anybody sees it. S.part: to this one
   of its screens, which stand one below or beside the other; the others are not seen. S.at: so many times it gets S.key, which turns its
   slides, the last time when the slide comes: it turns as its author has made it. Behind each a time of the page goes by at once
   (time.js), and what moved is over: a deck may wait for that before it takes the next key. */
const ihStep = (S, time) => {
  const { document, MessageChannel, KeyboardEvent, TransitionEvent, AnimationEvent } = window, { getItem } = Storage.prototype;
  let on = false;
  S.own = "a,button,input,select,textarea,label,summary,[role=button],[onclick]";          // what a click is for (keys.js)
  Storage.prototype.getItem = function (k) { return on ? getItem.call(this, k) : null; };          // where the deck was left counts nothing here
  // the change itself, without the pictures of its way
  if (document.startViewTransition) document.startViewTransition = how => { const done = Promise.resolve((how?.update ?? how)?.()); return { finished: done, ready: done, updateCallbackDone: done, skipTransition() {} }; };
  const tick = () => new Promise(r => { const { port1, port2 } = new MessageChannel(); port1.onmessage = r; port2.postMessage(0); });
  const press = (key = S.key) => {
    const keyCode = { " ": 32, PageUp: 33, PageDown: 34, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40 }[key], how = { key, code: keyCode === 32 ? "Space" : key, keyCode, which: keyCode, bubbles: true, cancelable: true, composed: true };
    for (const type of ["keydown", "keyup"]) (document.activeElement || document.body).dispatchEvent(new KeyboardEvent(type, how));
  };
  const pass = async () => {
    for (let n = 2; n--;) {
      await tick();
      time.jump(1200);
      for (const a of document.getAnimations()) {
        const { target, pseudoElement } = a.effect, { endTime, activeDuration } = a.effect.getComputedTiming(), { transitionProperty: propertyName, animationName } = a;
        if (!target || !(endTime < 1e7) || a.timeline !== document.timeline) continue;
        a.finish();
        const about = { bubbles: true, elapsedTime: activeDuration / 1000, pseudoElement: pseudoElement || "" };          // the browser would say so with the next picture
        if (propertyName) target.dispatchEvent(new TransitionEvent("transitionend", { ...about, propertyName })); else if (animationName) target.dispatchEvent(new AnimationEvent("animationend", { ...about, animationName }));
      }
    }
    await tick();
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
    for (let e = part; e = e.parentElement;) if (e === document.body || e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2) { set(e, "overflow", "hidden"); set(e, "scroll-snap-type", "none"); }
    part.scrollIntoView({ behavior: "instant", block: "center", inline: "center" });
  };
  // what belongs to another of the screens is on another slide now: the show goes there
  const turn = e => {
    const n = on && all ? all.findIndex(x => x.contains(e)) : -1, { pptHtml } = window;
    return n >= 0 && n !== S.part && (pptHtml.gotoSlide(pptHtml.deck.n + n - S.part), true);
  }, { scrollIntoView } = Element.prototype;
  Element.prototype.scrollIntoView = function (how) { if (!turn(this)) scrollIntoView.call(this, how); };
  return window.__ihGo = {
    press, pass, parts, turn,
    async walk() { if (!S.at) return roll(); await pass(); for (let n = 1; S.key && n < S.at; n++) { press(); await pass(); } },
    begin() { if (on) return; on = true; delete document.startViewTransition; if (S.at) press(); else roll(); }
  };
};
