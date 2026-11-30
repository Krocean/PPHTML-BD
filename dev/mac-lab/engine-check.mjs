// Run the HTML of each content block the way a PowerPoint content block does
// (no files and no network beside the page) in WebKit, the engine PowerPoint
// for Mac uses for web content, and in Chromium for comparison. Each page runs at
// 1280x720 and at 967x742, the viewport PowerPoint for Mac 16.115 gave a full-slide
// block shown 1024x576 (mac-lab run 6).
//
//   node dev/mac-lab/engine-check.mjs <folder with slide-N.html> <out folder> [webkit] [chromium]
//
// Exit code 1 when a page throws, requests anything, does not fit, or a scenario reads the wrong numbers.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';

const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); } catch { playwright = require(path.join(process.env.PLAYWRIGHT_GLOBAL || '', 'playwright')); }

const [folder, out, ...names] = process.argv.slice(2);
const engines = names.length ? names : ['webkit', 'chromium'];
const viewports = [{ width: 1280, height: 720 }, { width: 967, height: 742 }];
fs.mkdirSync(out, { recursive: true });
const pages = fs.readdirSync(folder).filter((f) => /^slide-\d+\.html$/.test(f)).sort();

// What the example decks should show after the documented interactions. t is the page's own frame.
const scenarios = [
  {
    name: 'workshop simulator: fit the budget',
    applies: (html) => html.includes('id=&quot;fitBudget&quot;') || html.includes('id="fitBudget"'),
    run: async (t) => {
      await t.click('#fitBudget');
      await t.waitForTimeout(400);
      return { total: (await t.textContent('#total')).trim(), end: (await t.textContent('#endTime')).trim(), slack: (await t.textContent('#slack')).trim() };
    },
    expect: (r) => r.total.includes('66') && r.end.includes('10:36') && r.slack.includes('4'),
  },
  {
    name: 'calculator: 8 teams',
    applies: (html) => /id=(&quot;|")teamCount/.test(html),
    run: async (t) => {
      await t.$eval('#teams', (el) => { el.value = '8'; el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); });
      await t.waitForTimeout(300);
      return { total: (await t.textContent('#total')).trim(), teams: (await t.textContent('#teamCount')).trim() };
    },
    expect: (r) => r.total === '58' && r.teams === '8',
  },
  {
    // WebKit once drew this ring as an ellipse (aspect-ratio + padding in a border-box).
    name: 'calculator: the dial is round',
    applies: (html) => /class=(&quot;|")dial/.test(html),
    run: async (t) => t.$eval('.dial', (el) => { const r = el.getBoundingClientRect(); return { width: Math.round(r.width), height: Math.round(r.height) }; }),
    expect: (r) => Math.abs(r.width - r.height) <= 1,
  },
];

let failed = false;
const report = [];
for (const name of engines) {
  const browser = await playwright[name].launch();
  for (const viewport of viewports) {
    for (const file of pages) {
      const html = fs.readFileSync(path.join(folder, file), 'utf8');
      const context = await browser.newContext({ viewport, deviceScaleFactor: 1, locale: 'ko-KR' });
      const page = await context.newPage();
      const problems = [];
      page.on('pageerror', (e) => problems.push('error: ' + e.message));
      page.on('console', (m) => { if (m.type() === 'error') problems.push('console: ' + m.text()); });
      // The page itself is served from a stand-in origin; everything else is refused.
      await context.route('**/*', (route) => {
        const url = route.request().url();
        if (url === 'https://content-block.test/') return route.fulfill({ contentType: 'text/html; charset=utf-8', body: html });
        if (url.startsWith('data:') || url.startsWith('blob:')) return route.continue();
        problems.push('request: ' + url.slice(0, 160));
        return route.abort();
      });
      await page.goto('https://content-block.test/', { waitUntil: 'load' });
      await page.waitForTimeout(900);
      const stageHandle = await page.$('#stage');
      const t = stageHandle ? await stageHandle.contentFrame() : page.mainFrame();
      const stage = stageHandle ? await page.$eval('#stage', (el) => { const r = el.getBoundingClientRect(); return { left: Math.round(r.left), top: Math.round(r.top), width: Math.round(r.width), height: Math.round(r.height) }; }) : null;
      const env = await t.evaluate(() => ({
        host: window.pptHtml && window.pptHtml.host,
        viewport: [innerWidth, innerHeight],
        fonts: document.fonts ? [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family) : [],
      }));
      // The stage fills the width and keeps the canvas aspect (16:9 here), from the top.
      const fits = !stage || (Math.abs(stage.width - viewport.width) <= 1 && Math.abs(stage.height - Math.round(viewport.width * 9 / 16)) <= 1);
      const row = { engine: name, viewport, file, problems, stage, fits, ...env, scenarios: [] };
      for (const s of scenarios.filter((x) => x.applies(html))) {
        try {
          const result = await s.run(t);
          const ok = s.expect(result);
          row.scenarios.push({ name: s.name, ok, result });
          if (!ok) failed = true;
        } catch (e) {
          row.scenarios.push({ name: s.name, ok: false, error: e.message });
          failed = true;
        }
      }
      await page.screenshot({ path: path.join(out, `${name}-${viewport.width}-${file.replace('.html', '')}.png`) });
      if (problems.length || row.host !== 'native' || !fits) failed = true;
      report.push(row);
      console.log(`${name} ${viewport.width}x${viewport.height} ${file}: host=${row.host} inner=${env.viewport} stage=${JSON.stringify(stage)} fits=${fits} problems=${problems.length} fonts=${[...new Set(env.fonts)].join('|')}` +
        row.scenarios.map((s) => `\n  ${s.ok ? 'PASS' : 'FAIL'} ${s.name} ${JSON.stringify(s.result || s.error)}`).join('') +
        problems.map((p) => '\n  ' + p).join(''));
      await context.close();
    }
  }
  await browser.close();
}
fs.writeFileSync(path.join(out, 'engine-report.json'), JSON.stringify(report, null, 2));
process.exit(failed ? 1 : 0);
