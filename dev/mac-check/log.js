// what a block sees, written onto the page; a click on "copy" puts all of it on the clipboard (run.sh reads it with pbpaste)
const L = [], real = () => visualViewport.width.toFixed(1) + 'x' + visualViewport.height.toFixed(1), out = document.getElementById('log');
const say = s => { L.push((performance.now() / 1000).toFixed(3).padStart(8) + ' ' + s); out.textContent = L.slice(-26).join('\n'); };
const where = () => `${document.visibilityState} ${real()} focus ${document.hasFocus()}`;
const probe = n => { const i = document.body.appendChild(document.createElement('i')); i.className = 'pc'; if (n) i.style.display = 'none'; return i; };
const none = probe(1), shown = probe(0), rgb = e => getComputedStyle(e).color.replace(/[^\d,]/g, ''), rules = s => { try { return s.cssRules.length; } catch (e) { return '?'; } };
const styles = () => `var ${getComputedStyle(document.documentElement).getPropertyValue('--pc').trim() || '-'} body ${rgb(document.body)} none ${rgb(none)} shown ${rgb(shown)} root ${document.documentElement.offsetWidth}x${document.documentElement.offsetHeight}`
  + ` sheets ${[...document.styleSheets].map(s => (s.disabled ? 'x' : '') + rules(s)).join('/')} elements ${[...document.querySelectorAll('style,link')].map(s => s.nodeName[0] + '-' + s.parentNode.nodeName[0] + (s.sheet ? rules(s.sheet) : '!')).join(' ')}`;
let was = ''; const seen = w => { const s = styles(); say(w + ' ' + (s === was ? '=' : s)); was = s; };
const list = n => [...n.childNodes].map(c => c.nodeName + (c.id ? '#' + c.id : '') + (c.attributes ? [...c.attributes].filter(a => !/^(id|style|class)$/.test(a.name)).map(a => `[${a.name}=${a.value.slice(0, 40)}]`).join('') : '') + '(' + (c.textContent || '').length + ')').join(' ');
say('script ' + document.readyState + ' ' + document.compatMode + ' ' + where());
seen('script'); say('head ' + list(document.head)); say('body ' + list(document.body));
if (window.OPS) { const ops = { layout: () => document.body.offsetHeight, rules: () => [...document.styleSheets].map(rules), attribute: () => document.documentElement.setAttribute('data-x', 1), 'new style': () => document.head.appendChild(document.createElement('style')),
  toggle: () => { for (const s of document.styleSheets) { const d = s.disabled; s.disabled = !d; s.disabled = d; } }, 'inline display': () => { const s = document.documentElement.style, d = s.display; s.display = 'none'; document.body.offsetHeight; s.display = d; }, clone: () => document.querySelectorAll('style').forEach(s => s.replaceWith(s.cloneNode(true))) };
  for (const k in ops) { try { ops[k](); } catch (e) { say(k + ' ' + e); } seen('after ' + k); } }
Promise.resolve().then(() => seen('micro'));
for (const t of [0, 4, 10, 20, 40, 70, 100, 150, 200, 300, 500, 800, 1200, 2000, 3000]) setTimeout(() => seen('timer ' + t), t);
new MutationObserver(l => { for (const m of l) for (const [k, a] of [['added', m.addedNodes], ['removed', m.removedNodes]]) for (const n of a) if (/^(STYLE|LINK|SCRIPT|IFRAME|META)$/.test(n.nodeName)) say(k + ' ' + n.nodeName + ' in ' + m.target.nodeName + ' ' + (n.textContent || '').length); }).observe(document, { childList: true, subtree: true });
let frames = 0; (function f() { frames++; const b = document.getElementById('bar'); if (b) b.style.transform = `translateX(${performance.now() / 4 % 1100}px)`; requestAnimationFrame(f); })();
for (const e of ['pptshow', 'ppthide', 'resize', 'load', 'focus', 'blur']) addEventListener(e, () => { say(e + ' frames ' + frames + ' ' + where()); if (e === 'resize' || e === 'pptshow') seen(e); });
for (const e of ['DOMContentLoaded', 'visibilitychange']) document.addEventListener(e, () => { say(e + ' ' + document.readyState + ' frames ' + frames + ' ' + where()); seen(e); });
for (const e of ['keydown', 'keyup']) addEventListener(e, k => say(e + ' ' + (k.key === ' ' ? 'Space' : k.key) + ' on ' + (document.activeElement && document.activeElement.tagName)));
addEventListener('pointerdown', e => say('down ' + Math.round(e.clientX) + ',' + Math.round(e.clientY)));
const tab = () => document.body.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', code: 'Tab', keyCode: 9, which: 9, bubbles: true, cancelable: true }));
const acts = { none() {}, 'win.blur'() { window.blur(); }, parent() { parent.focus(); }, top() { top.focus(); }, tab() { tab(); tab(); }, field() { const i = document.body.appendChild(document.createElement('input')); i.focus(); i.blur(); i.remove(); },
  all() { document.activeElement && document.activeElement.blur(); window.blur(); parent.focus(); top.focus(); },
  copy() { const t = document.body.appendChild(document.createElement('textarea')); t.value = L.join('\n'); t.select(); say('copy ' + document.execCommand('copy')); t.remove(); } };
document.querySelectorAll('.z').forEach(b => b.addEventListener('pointerup', () => { say('zone ' + b.textContent); try { acts[b.textContent](); } catch (e) { say('ERR ' + e); } say('then focus ' + document.hasFocus()); }));
