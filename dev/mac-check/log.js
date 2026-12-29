// what a block sees, written onto the page: the first and the last lines of it
const L = [], out = document.getElementById('log'), size = () => visualViewport.width.toFixed(1) + 'x' + visualViewport.height.toFixed(1);
const time = () => new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(14, 23);       // as run.sh writes it
const say = s => { L.push(time() + ' ' + s); out.textContent = (L.length < 26 ? L : [...L.slice(0, 13), '...', ...L.slice(-12)]).join('\n'); };
const where = () => `${document.visibilityState} ${size()} focus ${document.hasFocus()}`, rgb = e => getComputedStyle(e).color.replace(/[^\d,]/g, '');
const styles = () => `body ${rgb(document.body)} probe ${rgb(document.querySelector('.pc'))} root ${document.documentElement.offsetWidth}`;
say('script ' + document.compatMode + ' ' + where() + ' ' + styles());
for (const t of [0, 50, 500, 3000]) setTimeout(() => say('timer ' + t + ' ' + styles()), t);
let frames = 0; (function f() { frames++; document.getElementById('clock').textContent = time(); document.getElementById('bar').style.transform = `translateX(${performance.now() / 4 % 1100}px)`; requestAnimationFrame(f); })();
for (const e of ['pptshow', 'ppthide', 'resize', 'load', 'focus', 'blur']) addEventListener(e, () => say(e + ' frames ' + frames + ' ' + where()));
addEventListener('keydown', k => { const a = scrollY; setTimeout(() => say((k.key === ' ' ? 'Space' : k.key) + (k.defaultPrevented ? ' used' : ' given back') + ' ' + Math.round(a) + ' > ' + Math.round(scrollY)), 600); });
addEventListener('pointerdown', e => say('down ' + Math.round(e.clientX) + ',' + Math.round(e.clientY)));
// which kinds of scrolling move in a block?
const box = document.getElementById('box'), sleep = ms => new Promise(r => setTimeout(r, ms));
if (box) addEventListener('pptshow', async () => {
  const inner = () => box.scrollTop, whole = () => scrollY;
  const watch = async (name, place, act) => { const from = place(), got = []; act(); for (const ms of [40, 60, 100, 200, 400]) { await sleep(ms); got.push(Math.round(place())); } say(`${name}: ${Math.round(from)} > ${got.join(' ')}`); };
  await sleep(700);
  await watch('box, smooth', inner, () => box.scrollBy({ top: 300, behavior: 'smooth' }));
  await watch('box, plain', inner, () => box.scrollBy(0, 100));
  box.style.scrollBehavior = 'smooth'; await watch('box, smooth by its style', inner, () => box.scrollTop = 900); box.style.scrollBehavior = '';
  await watch('box, into view', inner, () => box.lastElementChild.scrollIntoView({ behavior: 'smooth', block: 'end' }));
  await watch('page, smooth', whole, () => scrollBy({ top: 300, behavior: 'smooth' }));
  await watch('page, by its frames', whole, () => { const t0 = performance.now(), from = scrollY; (function f() { const k = Math.min(1, (performance.now() - t0) / 260); scrollTo(0, from + 300 * k); if (k < 1) requestAnimationFrame(f); })(); });
  await watch('page, plain', whole, () => scrollBy(0, 100));
  scrollTo(0, 0);
}, { once: true });
