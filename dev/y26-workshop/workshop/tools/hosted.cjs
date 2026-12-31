/* hosted.cjs : the version for the net (deck.mjs hosted), as a telephone and a computer would see it: from a server, over a slow line, with a finger or a mouse.
 *   node hosted.cjs <deck dir> <w>x<h> out.jpg [--touch] [--dpr 2] [--res .6] [--kb 6000] [--cell 300] [--cols 6] [--do load,start,turns,tilt,reload | trouble | still]
 *   load     what is on the screen while it comes           start    a touch: the opening begins, the sound is on
 *   turns    a touch: page 2, to the left: page 3, to the right: page 2 again       reload   the page is loaded anew where it is
 *   tilt     the telephone is turned on its side in the middle of a page turn, and back again
 *   trouble  a bundle breaks off, one is refused for a while, one is of an older version: it goes on by itself; one is refused for good: it asks for a hand, and goes on then
 *   still    a telephone without WebGL: the finished pictures of the pages, and a finger turns them */
const http = require('http'), fs = require('fs'), path = require('path'), { chromium } = require('/opt/node22/lib/node_modules/playwright');
const A = process.argv.slice(2), opt = (n, d) => { const i = A.indexOf('--' + n); return i < 0 ? d : A[i + 1]; }, [dir, size, out] = A, [W, H] = size.split('x').map(Number), touch = A.includes('--touch'), ROOT = path.resolve(dir, '.build/hosted'), what = opt('do', 'load,start,turns,reload'), dpr = +opt('dpr', touch ? 2 : 1), res = opt('res', '.6');
let kb = +opt('kb', 6000), bad = 0, asked = [], refuse = new Map(); const wait = ms => new Promise(r => setTimeout(r, ms)), fail = (...m) => { bad++; console.log('  FAIL', ...m); };
/** the line: so many KB a second for everything together */
let due = 0; const room = async n => { const t = Date.now(); due = Math.max(due, t) + n / (kb * 1.024); if (due > t + 5) await wait(due - t); };
const srv = http.createServer(async (q, s) => {
  const name = path.basename(q.url.split('?')[0]) || 'index.html', f = path.join(ROOT, name); asked.push(name + (/no-cache/.test(q.headers['cache-control'] || '') ? ' (fresh)' : '')); if (!fs.existsSync(f)) { s.statusCode = 404; return s.end(); }
  const r = refuse.get(name); if (r && r.n > 0) { r.n--; if (r.how === '500') { s.statusCode = 500; return s.end(); } } else if (r) refuse.delete(name); let b = fs.readFileSync(f); if (r && r.n >= 0 && r.how === 'old' && refuse.has(name)) b = Buffer.concat([Buffer.from('0badc0de\n'), b.subarray(9)]);
  s.setHeader('content-type', name.endsWith('.html') ? 'text/html; charset=utf-8' : 'text/plain; charset=utf-8'); s.setHeader('cache-control', 'no-store'); const cut = r && r.how === 'cut' && refuse.has(name) ? b.length * .6 : b.length;
  for (let o = 0; o < cut; o += 32768) { await room(32768); if (s.destroyed) return; s.write(b.subarray(o, Math.min(cut, o + 32768))); } if (cut < b.length) s.destroy(); else s.end();
});
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const URL_ = `http://127.0.0.1:${srv.address().port}/index.html?wait&res=${res}`, T = fs.mkdtempSync(path.join(path.dirname(path.resolve(out)), 'h-')), pics = [];
  const B = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=document-user-activation-required'] }), X = await B.newContext({ viewport: { width: W, height: H }, hasTouch: touch, isMobile: touch, deviceScaleFactor: dpr }), P = await X.newPage(), C = await X.newCDPSession(P); P.setDefaultTimeout(120000);
  const errs = []; P.on('pageerror', e => errs.push(String(e.stack || e).slice(0, 300))); P.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 200)); });
  const st = () => P.evaluate(() => { const s = window.__stage, S = s && s.S, b = document.getElementById('wait'), v = b && b.querySelector('p'); return { scene: S && S.scene, from: S && S.from, t: S && +S.t.toFixed(2), active: !!(S && S.active), settled: !!(S && S.settled), part: window.__host ? +window.__host.part().toFixed(3) : -1, box: b ? b.className || '-' : 'gone', words: v ? v.textContent + ' ' + getComputedStyle(v).opacity.slice(0, 4) : '', sound: window.__sound ? window.__sound.state() : '', scale: S && +S.scale.toFixed(3), res: S && +S.res.toFixed(2), full: !!document.fullscreenElement }; });
  const snap = async label => { const f = path.join(T, pics.length + '.png'); await P.screenshot({ path: f }); pics.push([f, label]); console.log('  ' + label.padEnd(26), JSON.stringify(await st())); };
  const until = (f, a, ms = 90000) => P.waitForFunction(f, a, { polling: 25, timeout: ms }), at = (n, t) => until(([n, t]) => window.__stage && window.__stage.S.scene === n && window.__stage.S.t >= t, [n, t]), rest = n => until(n => window.__stage.S.scene === n && window.__stage.S.settled, n), full = () => until(() => { const b = document.getElementById('wait'); return b && b.className === 'full'; });
  const swipe = async (x0, x1, y) => { await C.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: x0, y }] }); for (let i = 1; i <= 5; i++) { await C.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x0 + (x1 - x0) * i / 5, y: y + i }] }); await wait(16); } await C.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); };
  const turnIt = async v => { await P.evaluate(() => document.fullscreenElement && document.exitFullscreen()).catch(() => 0); await wait(250); await P.setViewportSize(v); };   // (a window that fills the screen cannot be given another size)
  const poke = (x = W * .5, y = H * .5) => touch ? P.touchscreen.tap(x, y) : P.mouse.click(x, y), on = () => touch ? swipe(W * .8, W * .3, H * .5) : P.keyboard.press('ArrowRight'), back = () => touch ? swipe(W * .3, W * .8, H * .5) : P.keyboard.press('ArrowLeft'), t0 = Date.now();
  try {
    if (what.includes('still')) {
      await P.addInitScript(() => { const f = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (k, ...a) { return /webgl/.test(k) ? null : f.call(this, k, ...a); }; }); kb = 1e6; await P.goto(URL_); await full(); await wait(1700); await snap('waits'); await poke(); await wait(1200); await snap('page 1'); await poke(); await wait(1200); await snap('page 2'); await on(); await wait(1200); await snap('page 3');
      { const s = await st(); if (s.scene !== 3 || s.box !== 'gone') fail('the pictures cannot be turned', JSON.stringify(s)); } errs.length = 0;
    } else if (what.includes('trouble')) {
      kb = 1e6; const L = fs.readdirSync(ROOT).filter(f => /^m\d+\.txt$/.test(f)).length; refuse.set('m1.txt', { how: 'cut', n: 1 }); refuse.set('m2.txt', { how: '500', n: 2 }); refuse.set('m3.txt', { how: 'old', n: 1 }); if (L > 3) refuse.set('m4.txt', { how: '500', n: 5 });
      await P.goto(URL_); await until(() => { const b = document.getElementById('wait'); return b && /다시/.test(b.textContent) && !b.className; }); await wait(1600); await snap('it asks for a hand'); if ((await st()).active) fail('it has begun without its material'); await poke(); await wait(150); await snap('asked again'); await full(); await wait(1700); await snap('all of it'); await poke(); await at(1, 2); await snap('the show'); console.log('  asked for: ' + asked.join(', '));
    } else {
      await P.goto(URL_, { waitUntil: 'commit' });
      if (what.includes('load')) { for (const u of [.12, .5, .85]) { await until(u => window.__host && window.__host.part() >= u, u); await wait(260); await snap(`${Math.round(u * 100)} % (${((Date.now() - t0) / 1000).toFixed(1)} s)`); } await poke(); await wait(200); if ((await st()).active) fail('a hand has begun the show before everything was there'); }
      await full(); console.log(`  everything there after ${((Date.now() - t0) / 1000).toFixed(1)} s`); await wait(1900); await snap('waits'); { const s = await st(); if (s.active || !/눌러서 시작/.test(s.words)) fail('does not wait for a hand'); }
      if (what.includes('start')) { await poke(); await wait(500); { const s = await st(); if (!s.active || s.scene !== 1 || !/running/.test(s.sound)) fail('does not begin', JSON.stringify(s)); } await at(1, 2.5); await snap('the opening'); await rest(1); await wait(600); await snap('page 1'); }
      if (what.includes('turns')) {
        await poke(W * .52, H * .48); await at(2, .8); await snap('a touch: 1 > 2'); await rest(2); await wait(500); await snap('page 2'); await on(); await at(3, .8); await snap('to the left: 2 > 3'); await rest(3); await wait(500); await snap('page 3'); await back(); await at(2, .3); await snap('to the right: 3 > 2'); await rest(2); await wait(400); await snap('page 2 again'); if ((await st()).scene !== 2) fail('not on page 2');
        await wait(1200); await poke(W * .5, H * .5); await wait(600); { const s = await st(); console.log(`  a touch in the middle of page 2: page ${s.scene}`); if (touch && s.scene !== 3) fail('a finger does not go on from page 2'); await rest(s.scene); }
      }
      if (what.includes('tilt')) {
        const size = () => P.evaluate(() => { const c = document.getElementById('world').getBoundingClientRect(); return [c.left, c.top, c.width, c.height].map(Math.round); }), fit = async (w, h) => { const [x, y, a, b] = await size(), k = Math.min(w / 16, h / 9), ok = Math.abs(a - k * 16) < 2 && Math.abs(b - k * 9) < 2 && Math.abs(x - (w - a) / 2) < 2 && Math.abs(y - (h - b) / 2) < 2; if (!ok) fail(`turned to ${w}x${h} the picture stands at ${[x, y, a, b]}`); };
        await fit(W, H); const n = (await st()).scene; await on(); await at(n + 1, .3); await turnIt({ width: H, height: W }); await wait(700); await fit(H, W); await snap('turned on its side'); await rest(n + 1); await turnIt({ width: W, height: H }); await wait(700); await fit(W, H); await snap('and back');
      }
      if (what.includes('reload')) { const n = (await st()).scene; await P.reload({ waitUntil: 'commit' }); await until(() => window.__host && window.__host.part() >= .3); await snap('loaded anew'); await full(); await wait(1500); await snap('waits again'); await poke(); await wait(900); await snap('goes on'); const s = await st(); if (s.scene !== n || !s.active) fail(`does not go on at page ${n}`, JSON.stringify(s)); }
    }
  } catch (e) { fail(String(e).slice(0, 400), JSON.stringify(await st().catch(() => 0))); await snap('here it stopped').catch(() => 0); }
  { const own = errs.filter(e => !(what.includes('trouble') && /status of 500|ERR_/.test(e))); errs.length = 0; errs.push(...own); }   // (what the test itself has broken)
  if (errs.length) fail('errors:\n' + [...new Set(errs)].slice(0, 6).join('\n')); await B.close(); srv.close();
  const { spawnSync } = require('child_process'), cell = +opt('cell', 300), cols = +opt('cols', 6);
  const r = spawnSync('python3', ['-I', '-c', `
import sys, json
from PIL import Image, ImageDraw
P, out, cell, cols = json.loads(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
I = [(Image.open(f).convert('RGB'), l) for f, l in P]; h = round(cell * I[0][0].size[1] / I[0][0].size[0]); o = Image.new('RGB', ((cell + 6) * min(cols, len(I)), (h + 20) * -(-len(I) // cols)), (40, 40, 46)); d = ImageDraw.Draw(o)
for i, (m, l) in enumerate(I): x, y = i % cols * (cell + 6), i // cols * (h + 20); m.thumbnail((cell, h), Image.LANCZOS); o.paste(m, (x, y + 18)); d.text((x + 3, y + 3), l, fill=(255, 255, 255))
o.save(out, quality=90); print('wrote', out, o.size)`, JSON.stringify(pics), out, String(cell), String(cols)], { encoding: 'utf8' }); console.log((r.stdout + r.stderr).trim()); for (const [f] of pics) fs.unlinkSync(f); fs.rmdirSync(T);
  console.log(bad ? `FOR THE NET: ${bad} problem(s)` : `FOR THE NET: ${W}x${H}${touch ? ', a finger' : ''}: fine`); process.exit(bad ? 1 : 0);
})();
