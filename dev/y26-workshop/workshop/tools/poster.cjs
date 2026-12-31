/* poster.cjs : is the first picture of the living page the picture that lies on slide 1?  node poster.cjs [index.html|.build/one.html ...]
 * The page starts in the ordinary way; its loop is held after the first picture it has drawn. The clock stands still until then, or this slow computer would choose a coarser picture. */
const path = require('path'), fs = require('fs'), { spawnSync } = require('child_process'); const pw = (() => { for (const p of ['playwright', '/opt/node22/lib/node_modules/playwright', '/usr/lib/node_modules/playwright', '/usr/local/lib/node_modules/playwright']) try { return require(p); } catch { } })();
const DECK = path.resolve(__dirname, '../deck'), files = process.argv.slice(2);
(async () => {
  const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const f of files.length ? files : ['index.html', '.build/one.html']) {
    const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage(); p.setDefaultTimeout(200000); p.on('pageerror', e => console.log('error', String(e.stack || e).slice(0, 600)));
    await p.addInitScript(() => { const R = window.requestAnimationFrame.bind(window), N = performance.now.bind(performance); let t = 0; const on = () => window.__stage && window.__stage.S.active; performance.now = () => on() ? N() : t += .02; window.requestAnimationFrame = g => R(x => { if (on()) { if (!window.__held) window.__held = { t: window.__stage.S.t, time: window.__stage.S.time, res: window.__stage.S.res }; return; } g(x); }); });
    await p.goto('file://' + path.join(DECK, f)); await p.waitForFunction(() => window.__held, null, { polling: 200 }); await p.waitForTimeout(1500); const out = path.join(__dirname, 'cache', 'first.png'); await p.screenshot({ path: out }); console.log(f, JSON.stringify(await p.evaluate(() => window.__held)));
    const r = spawnSync('python3', ['-c', `import sys, numpy as np\nfrom PIL import Image\na, b = [np.asarray(Image.open(f).convert('RGB')).astype(int) for f in sys.argv[1:3]]\nprint(a.shape, b.shape)\nd = abs(a - b).max(-1); ys, xs = np.nonzero(d); print('greatest difference', d.max(), 'points that differ', (d > 0).sum(), 'box', (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else '')\nImage.fromarray(np.uint8(np.minimum(d * 20, 255))).save(sys.argv[3])`, out, path.join(DECK, '.build/posters/0.png'), path.join(__dirname, 'cache', 'first-diff.png')], { encoding: 'utf8' }); console.log(r.stdout, r.stderr.slice(-400)); await p.close();
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
