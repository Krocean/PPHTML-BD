// what the block sees, written onto the page (the pictures of the screen are read by eye)
const L = [], vv = window.visualViewport, real = () => vv.width.toFixed(2) + 'x' + vv.height.toFixed(2);
const out = document.getElementById('log'), say = s => { L.push((performance.now() / 1000).toFixed(2).padStart(7) + ' ' + s); out.textContent = L.slice(-24).join('\n'); };
const where = () => `${document.visibilityState} ${real()} screen ${screen.width}x${screen.height} avail ${screen.availLeft},${screen.availTop},${screen.availWidth}x${screen.availHeight}`;
say('script ' + document.readyState + ' ' + where()); { const i = document.body.appendChild(document.createElement('i')); i.className = 'pc'; i.style.display = 'none';
  const raw = () => { try { return String(i.computedStyleMap().get('color')); } catch (e) { return 'ERR ' + e; } }, r0 = raw(), g = getComputedStyle(i).color, r1 = raw(); say('colour raw ' + r0 + ' | getComputedStyle ' + g + ' | raw ' + r1 + ' ' + (/native code/.test(String(getComputedStyle)) ? 'NOT wrapped' : 'wrapped')); }
say('dpr ' + devicePixelRatio + ' inner ' + innerWidth + 'x' + innerHeight + ' ' + document.compatMode);
let n = 0, all = 0, t0 = 0, gaps = [], last = 0, times = [];
(function f(t) { all++; n++; if (last) gaps.push(t - last); last = t; const now = performance.now(); if (!t0) t0 = now; if (now - t0 >= 1000) { const g = gaps.splice(0).sort((a, b) => a - b); times.push(Math.round(n * 1000 / (now - t0)) + '/s ' + (g[g.length >> 1] || 0).toFixed(1) + ' max ' + (g[g.length - 1] || 0).toFixed(0)); n = 0; t0 = now; document.getElementById('fps').textContent = 'clock ' + (window.pptHtml && pptHtml.host || '') + ' native ' + slow + '/s, page ' + times.slice(-5).join(' | '); } const x = (now / 4) % 1100; const b = document.getElementById('bar'); if (b) b.style.transform = `translateX(${x}px)`; requestAnimationFrame(f); })(0);
let native = 0, was = 0; (function f() { native++; window['requestAnimationFrame'](f); })(); setInterval(() => { slow = native - was; was = native; }, 1000); let slow = 0;
for (const e of ['pptshow', 'ppthide', 'resize', 'load', 'focus', 'blur']) addEventListener(e, () => say(e + ' frames ' + all + ' ' + where()));
for (const e of ['DOMContentLoaded', 'visibilitychange']) document.addEventListener(e, () => say(e + ' frames ' + all + ' ' + where()));
setTimeout(() => say('fonts ' + [...document.fonts].map(f => f.family + ':' + f.status).join(' ') + ' css ' + document.getAnimations().map(a => a.playState).join()), 1500);
addEventListener('keydown', e => say('key ' + e.key + ' on ' + (document.activeElement && document.activeElement.tagName)));
addEventListener('pointerdown', e => say('down ' + e.clientX + ',' + e.clientY));
