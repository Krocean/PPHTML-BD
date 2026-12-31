// Temporary: node win26.cjs <out folder> <file.pptm> : the finished deck the way PowerPoint for Windows shows it: ONE page in one browser view (Edge, as in WebView2), a page turn is another height of its window.
// The graphics go the way of Windows (ANGLE on Direct3D 11; without a graphics card Microsoft's software renderer WARP). Measures the start and every turn, photographs every turn half way and every slide at rest.
const { chromium } = (() => { try { return require('playwright-core'); } catch { return require('playwright'); } })(), fs = require('fs'), path = require('path'), http = require('http'), os = require('os'), { spawnSync } = require('child_process');
const [, , OUT, FILE] = process.argv, STEP = 8, WIN = process.platform === 'win32', PY = WIN ? 'python' : 'python3'; fs.mkdirSync(OUT, { recursive: true });
const ARGS = WIN ? ['--use-angle=' + (process.env.ANGLE || 'd3d11-warp'), '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'];
const EXTRACT = `
import sys, zipfile
from xml.etree import ElementTree as ET
z = zipfile.ZipFile(sys.argv[1]); n = 0
for name in z.namelist():
    if name.startswith('customXml/item') and 'Props' not in name and name.endswith('.xml'):
        r = ET.fromstring(z.read(name))
        if 'inlineHtml' in r.tag:
            for p in r: n += 1; d = {c.tag.split('}')[-1]: c.text or '' for c in p}; open(sys.argv[2], 'w', encoding='utf-8', newline='').write(d.get('html') or d.get('htmlm'))
print(n)`;
const WATCH = () => { if (window === top) return; const T = window.__t = { gaps: [], long: [], born: performance.now() }; let last = 0; const f = t => { if (last) T.gaps.push(Math.round(t - last)); last = t; requestAnimationFrame(f); }; requestAnimationFrame(f); try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (e.duration > 90) T.long.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ entryTypes: ['longtask'] }); } catch { } };
const FAKE = `<script>(function(){var L=[];window.chrome=window.chrome||{};Object.defineProperty(window.chrome,'webview',{value:{postMessage:function(m){parent.postMessage({m:m},'*')},addEventListener:function(t,f){L.push(f)}},configurable:true});window.addEventListener('message',function(e){if(e.source===parent&&e.data&&e.data.__host){L.forEach(function(f){f({data:e.data.__host})})}})})();</script>`;
const HOST = `<!DOCTYPE html><body style="margin:0;background:#f0f;overflow:hidden"><script>
var F,got=[];addEventListener('message',function(e){if(e.data&&e.data.m)got.push([performance.now(),String(e.data.m).split('\\n')[0]])});
function make(q){F=document.createElement('iframe');F.style.cssText='position:absolute;left:0;top:0;width:1280px;height:720px;border:0;visibility:hidden';F.src='/w1.html'+q;document.body.appendChild(F);return performance.now()}
function has(m){return got.some(function(g){return g[1]===m})}
function say(m){F.contentWindow.postMessage({__host:m},'*')}
function slide(n){F.style.height=720+(n-1)*${STEP}+'px'}
</script>`;
const num = l => { const s = [...l].sort((a, b) => a - b), k = u => s[Math.min(s.length - 1, Math.floor(s.length * u))]; return s.length ? `${s.length} pictures, usual ${k(.5)}, 95% ${k(.95)}, longest ${s[s.length - 1]} ms` : '-'; };
(async () => {
  const T = fs.mkdtempSync(path.join(os.tmpdir(), 'win-')), t00 = Date.now(), say = (...a) => { console.log(`[${((Date.now() - t00) / 1000).toFixed(0)}]`, ...a); }; const x = spawnSync(PY, ['-I', '-c', EXTRACT, FILE, path.join(T, 'w1.html')], { encoding: 'utf8', maxBuffer: 1 << 28 }); if (x.status) { console.log(x.stderr); process.exit(1); }
  say('page of', (fs.statSync(path.join(T, 'w1.html')).size / 1e6).toFixed(1), 'MB'); const html = fs.readFileSync(path.join(T, 'w1.html'), 'utf8').replace(/(<head[^>]*>)/i, y => y + FAKE);
  const srv = http.createServer((q, s) => { s.setHeader('content-type', 'text/html; charset=utf-8'); s.setHeader('cache-control', 'no-store'); s.end(/^\/w1/.test(q.url) ? html : HOST); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
  const run = async (which, res, job) => {
    const c = await chromium.launchPersistentContext(path.join(T, 'user'), { headless: true, viewport: { width: 1280, height: 720 }, args: ARGS, ...(WIN ? { channel: 'msedge' } : {}) }), P = c.pages()[0] || await c.newPage(), errs = []; P.setDefaultTimeout(200000);
    P.on('pageerror', e => errs.push('error: ' + String(e).slice(0, 400))); P.on('console', m => { if (m.type() === 'error' || (m.type() === 'warning' && !/GPU stall|ReadPixels/.test(m.text()))) errs.push(m.type() + ': ' + m.text().slice(0, 500)); });
    try {
      await P.addInitScript(WATCH); await P.goto(`http://127.0.0.1:${srv.address().port}/`); const made = await P.evaluate(q => make(q), '?res=' + res); await P.waitForFunction(() => has('ready')); const there = Math.round(await P.evaluate(() => { F.style.visibility = 'visible'; say('show'); return performance.now(); }) - made);
      const W = P.frames().find(f => f.url().includes('/w1.html')); say(which + ': page there after', there, 'ms'); await job(P, W);
    } catch (e) { say(which, 'BROKE', String(e).slice(0, 400)); } finally { say(which, errs.length ? 'CONSOLE ' + [...new Set(errs)].slice(0, 8).join('\n  ') : 'console clean'); await c.close().catch(() => 0); }
  };
  const zero = W => W.evaluate(() => { window.__t.gaps = []; window.__t.long = []; }), read = W => W.evaluate(() => { const i = window.__stage.info(); return { gaps: window.__t.gaps, long: window.__t.long.map(x => x[1]), films: i.films, how: i.how, failed: i.failed, res: i.res }; });
  const line = r => `${num(r.gaps)}; long tasks ${r.long.join(' ') || 'none'}${r.failed ? '; FAILED ' + r.failed : ''}`, rest = (W, n) => W.waitForFunction(n => window.__stage.S.scene === n && window.__stage.S.settled, n, { polling: 60 });
  await run('speed', .5, async (P, W) => {
    say(await W.evaluate(() => { const g = document.createElement('canvas').getContext('webgl2'), e = g && g.getExtension('WEBGL_debug_renderer_info'); return g ? (e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER)) + ', textures to ' + g.getParameter(g.MAX_TEXTURE_SIZE) : 'no WebGL2'; }), '| VideoDecoder', await W.evaluate(async () => { if (!window.VideoDecoder) return 'none'; const o = []; for (const c of ['avc1.640028', 'avc1.64002a', 'avc1.42001f']) try { o.push(c + ' ' + (await VideoDecoder.isConfigSupported({ codec: c, codedWidth: 1600, codedHeight: 900 })).supported); } catch (e) { o.push(c + ' ' + e.name); } return o.join(', '); }));
    await W.waitForFunction(() => window.__stage && window.__stage.S.active, null, { polling: 30 }); say('moving', Math.round(await W.evaluate(() => performance.now())), 'ms after the page began'); await zero(W); await rest(W, 1); let r = await read(W); say('opening:', line(r), 'films', (r.films || []).join(' | '), 'how', r.how); const N = await W.evaluate(() => window.__stage.total);
    for (let n = 2; n <= N; n++) { await P.waitForTimeout(1500); await zero(W); await P.evaluate(n => slide(n), n); await rest(W, n); r = await read(W); say(`turn to ${n}:`, line(r), (r.films || []).join(' | ')); }
    for (const n of [12, 11, 5, 1]) { await zero(W); await P.evaluate(n => slide(n), n); await rest(W, n); r = await read(W); say(`back to ${n}:`, line(r)); }
  });
  await run('pictures', 1, async (P, W) => {
    await W.waitForFunction(() => window.__stage && window.__stage.S.active, null, { polling: 30 }); const shot = k => P.screenshot({ path: path.join(OUT, `${k}.jpg`), type: 'jpeg', quality: 86, clip: { x: 0, y: 0, width: 1280, height: 720 } }), N = await W.evaluate(() => window.__stage.total);
    for (const t of [.8, 2.2, 3.6, 5.]) { await W.waitForFunction(t => window.__stage.S.t >= t || window.__stage.S.settled, t, { polling: 20 }); await shot('01-open-' + t); }
    await rest(W, 1); await P.waitForTimeout(1500); await shot('01');
    for (let n = 2; n <= N; n++) { const k = String(n).padStart(2, '0'); await P.evaluate(n => slide(n), n); await W.waitForFunction(n => window.__stage.S.scene === n && window.__stage.S.t > .8, n, { polling: 20 }); await shot(k + '-way'); await rest(W, n); await P.waitForTimeout(3500); await shot(k); }
    for (const t of [12, 24, 40, 50, 58, 66]) { await W.waitForFunction(t => window.__world.rel(window.__stage.S) >= t, t, { polling: 60 }); await shot('13-' + t); }
  });
  srv.close(); fs.rmSync(T, { recursive: true, force: true, maxRetries: 5 }); say('end');
})();
