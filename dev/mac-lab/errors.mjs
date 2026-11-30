// node dev/mac-lab/errors.mjs page.html [...] : every page error in WebKit with where it happened (line, column,
// the source line around it), so a WebKit-only failure can be found in the page.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';

const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); } catch { playwright = require(path.join(process.env.PLAYWRIGHT_GLOBAL || '', 'playwright')); }
const browser = await playwright.webkit.launch();
for (const file of process.argv.slice(2)) {
  const html = fs.readFileSync(file, 'utf8');
  const lines = html.split('\n');
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const page = await context.newPage();
  const found = [];
  page.on('pageerror', (e) => found.push(e));
  await context.route('**/*', (r) => r.request().url() === 'https://content-block.test/' ? r.fulfill({ contentType: 'text/html; charset=utf-8', body: Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), Buffer.from(html, 'utf8')]) }) : r.abort());
  await page.goto('https://content-block.test/', { waitUntil: 'load' });
  await page.waitForTimeout(3000);
  console.log(`== ${file}: ${found.length} error(s)`);
  for (const e of found) {
    console.log('  ' + e.message);
    for (const m of String(e.stack || '').matchAll(/content-block\.test\/:(\d+):(\d+)/g)) {
      const ln = +m[1], col = +m[2];
      const src = lines[ln - 1] || '';
      console.log(`    at ${ln}:${col}  ${src.slice(Math.max(0, col - 120), col + 80).trim()}`);
    }
  }
  await context.close();
}
await browser.close();
