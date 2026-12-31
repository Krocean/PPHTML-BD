// A page of a Mac that comes up while it is still on its way in: its large picture has not been read yet. The very small one has to stand there, not the dark; and nothing of it may be left once the large one or the living picture is there.
//   node mac-seed.cjs <folder with bK.html> <folder for the pictures> 7 [more pages]
const fs = require('fs'), path = require('path'), http = require('http'); const { chromium } = require('/opt/node22/lib/node_modules/playwright'); const [dir, to, ...list] = process.argv.slice(2); fs.mkdirSync(to, { recursive: true });
const src = fs.readFileSync(path.join(__dirname, 'deck.mjs'), 'utf8'), pick = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); return src.slice(i, j); }; const inMac = eval('(()=>{' + pick('const FAKE_MAC', 'async function showMac') + ';return html=>inMac(plainly(html,path.join(dir,"../media")))})()');
(async () => {
  const srv = http.createServer((q, s) => { const m = q.url.match(/^\/m(\d+)\.html/); s.setHeader('content-type', 'text/html; charset=utf-8'); s.end(m ? inMac(fs.readFileSync(path.join(dir, `b${m[1]}.html`), 'utf8')) : '<!DOCTYPE html><body style="margin:0;background:#0b0;overflow:hidden">'); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-domain-blocking-for-3d-apis'] }), errs = []; let bad = 0;
  for (const K of list.map(Number)) for (const slow of [true, false]) {
    const p = await b.newPage({ viewport: { width: 964, height: 700 } }); p.on('pageerror', e => errs.push(String(e).slice(0, 300)));
    if (slow) await p.addInitScript(() => { let v = {}; Object.defineProperty(window, '__stills', { get: () => ({}), set: x => { v = x; }, configurable: true }); });
    await p.goto(`http://127.0.0.1:${srv.address().port}/`);
    await p.evaluate(K => { const e = window.E = document.createElement('iframe'); e.style.cssText = `position:absolute;left:0;top:0;border:0;width:962px;height:${542 + 6 * (K - 1)}px`; e.src = `/m${K}.html?res=.4`; document.body.appendChild(e); window.vis = v => { E.contentWindow.__vis(v ? 'visible' : 'hidden'); }; }, K);
    let g = null; while (!(g = p.frames().find(f => f.url().includes('/m')))) await p.waitForTimeout(10); await g.waitForFunction(() => window.__boot && window.__boot.now !== undefined && document.getElementById('__cover'), null, { timeout: 60000, polling: 10 });
    await p.evaluate(() => vis(1)); await p.waitForTimeout(60); const f1 = path.join(to, `${K}-${slow ? 'slow' : 'fast'}-1.png`); await p.screenshot({ path: f1, clip: { x: 0, y: 0, width: 962, height: 541 } });
    const s = () => g.evaluate(() => { const c = document.getElementById('__cover'), d = document.getElementById('__seed'); return { box: getComputedStyle(c).display, kids: c.children.length, seed: !!d && d.complete && d.naturalWidth, inside: !!d && d.parentNode === c, state: __boot.state && __boot.state(), now: __boot.now, ready: !!__boot.isReady }; }); const a = await s();
    await g.waitForFunction(() => window.__boot.isReady, null, { timeout: 90000, polling: 40 }); await p.waitForTimeout(5200); const z = await s(); await p.screenshot({ path: path.join(to, `${K}-${slow ? 'slow' : 'fast'}-2.png`), clip: { x: 0, y: 0, width: 962, height: 541 } });
    console.log(`page ${K} ${slow ? 'without its large picture' : 'as it is'}:`, JSON.stringify(a), '->', JSON.stringify(z)); if (!a.seed || !a.inside) { bad++; console.log('  FAIL: no small picture'); } if (z.box !== 'none' && z.now >= 0 && !slow) { bad++; console.log('  FAIL: the picture is still there'); } await p.close();
  }
  if (errs.length) { bad++; console.log('errors', errs.slice(0, 4).join('\n')); } console.log(bad ? `SEED: ${bad} problem(s)` : 'SEED: a page that comes too early is not dark'); await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
