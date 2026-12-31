/* same.cjs : are two states of the deck the same picture?   node same.cjs <a/index.html> <b/index.html> "2 5 7" ".6 1.1 5.2 rest" [res 1] [folder: the pictures of moments that are not the same: a | b | the difference, eight times as strong]
 * The moments are seconds after the arrival. For every one: the largest difference of any point (0..255) and the mean one. Only the WebGL picture, without the letters */
const path = require('path'), fs = require('fs'), { spawnSync } = require('child_process'); const pw = (() => { for (const p of ['playwright', '/opt/node22/lib/node_modules/playwright', '/usr/lib/node_modules/playwright', '/usr/local/lib/node_modules/playwright']) try { return require(p); } catch { } })();
(async () => {
  const [, , A, B, pages = '2', moments = 'rest', res = 1, out = ''] = process.argv, b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'] }), list = moments.trim().split(/\s+/), pics = [], T = fs.mkdtempSync(path.join(require('os').tmpdir(), 'same-')); process.on('exit', () => fs.rmSync(T, { recursive: true, force: true }));
  for (const [i, f] of [A, B].entries()) { const p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage(), errs = []; p.setDefaultTimeout(400000); p.on('pageerror', e => errs.push(String(e).slice(0, 300))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); });
    await p.goto('file://' + path.resolve(f) + `?qa=1&res=${res}`); await p.waitForFunction(() => window.__stage); await p.evaluate(() => window.__stage.ready);
    for (const n of pages.trim().split(/\s+/).map(Number)) for (const m of list) { const s = await p.evaluate(async ({ n, m }) => { const S = window.__stage, gl = window.__world.gl; if (m === 'rest') await S.seek({ scene: n }); else { const q = { scene: n, from: n > 1 ? n - 1 : 0, intro: n === 1 }; await S.seek({ ...q, t: .1 }); const L = window.__world.L(S.S); await S.seek({ ...q, t: L + +m }); }
      S.draw(); const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, a = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, a); let t = ''; for (let i = 0; i < a.length; i += 32768) t += String.fromCharCode.apply(null, a.subarray(i, i + 32768)); return { w, h, d: btoa(t) }; }, { n, m }); const o = path.join(T, `${i}-${n}-${m}.raw`); fs.writeFileSync(o, Buffer.from(s.d, 'base64')); if (!i) pics.push([n, m, s.w, s.h]); }
    console.log(f, errs.length ? 'ERRORS ' + [...new Set(errs)].slice(0, 4).join('\n') : 'no errors'); await p.close(); }
  await b.close(); const r = spawnSync('python3', ['-I', '-c', `
import sys, json, numpy as np
from PIL import Image
T, out, L = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); worst = 0
for n, m, w, h in L:
    a, b = (np.fromfile(f'{T}/{i}-{n}-{m}.raw', np.uint8).reshape(h, w, 4)[::-1, :, :3].astype(int) for i in (0, 1)); d = np.abs(a - b); worst = max(worst, d.max())
    print(f'page {n:2d} r {m:>5}: largest {d.max():3d}, mean {d.mean():.4f}, points that differ by more than 1: {(d.max(2) > 1).mean() * 100:.3f}%')
    if out and d.max() > 2: Image.fromarray(np.concatenate([a, b, np.minimum(d * 8, 255)], 1).astype(np.uint8)).save(f'{out}/{n}-{m}.png')
print('largest of all', worst)`, T, out, JSON.stringify(pics)], { encoding: 'utf8' }); console.log(r.stdout + r.stderr);
})().catch(e => { console.error(e); process.exit(1); });
