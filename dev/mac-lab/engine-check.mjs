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

// The content block of PowerPoint for Mac has a policy of its own (a meta element in its document, read in the
// lab on 2026-12-08 with 16.115.2): requests, scripts and workers from data: and blob: addresses are refused and
// no text is run with eval. The pages that load files are run a second time under a policy like it.
const POLICY = process.env.BLOCK_POLICY || "default-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'; img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob:";
// The block as a page meets it in the real PowerPoint for Mac (16.115.2): a finished document, every script of
// the page made again as a plain script in its place, a policy in the document that lists data: and blob: for
// scripts and workers, and another one (here: the header of the answer) that refuses them all the same.
const BLOCK_SEEN = "default-src 'self' 'unsafe-inline'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-inline' 'unsafe-eval' blob: data:; worker-src 'self' blob:; style-src 'self' 'unsafe-inline' blob: data:; img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob:";
const BLOCK_HIDDEN = "default-src 'self' 'unsafe-inline'; script-src 'unsafe-inline' 'unsafe-eval'; worker-src 'none'; img-src data: blob:; font-src data:; media-src data: blob:; style-src 'unsafe-inline' data: blob:";
const blockHost = (page) => `<html lang="en"><head><meta http-equiv="Content-Security-Policy" content="${BLOCK_SEEN}"></head><body><script>` +
  'addEventListener("load",function(){setTimeout(function(){var doc=new DOMParser().parseFromString(' + JSON.stringify(page).replace(/</g, '\\u003c') + ',"text/html");' +
  'function add(to,node){var c,k,l;if(node.nodeName==="SCRIPT"){c=document.createElement("script");c.type="text/javascript";c.textContent=node.textContent;to.appendChild(c);return;}' +
  'c=document.importNode(node,false);to.appendChild(c);l=[].slice.call(node.childNodes);for(k=0;k<l.length;k++){add(c,l[k]);}}' +
  '[[doc.head,document.head],[doc.body,document.body]].forEach(function(p){var l=[].slice.call(p[0].childNodes),k;for(k=0;k<l.length;k++){add(p[1],l[k]);}});},0);});</script></body></html>';
const underPolicy = (html) => /id=(&quot;|")(filesOut|wideOut)/.test(html) || html.includes('module probe: waiting');
const WIDE = { json: '200:3:application/json;charset=utf-8', buffer: '31', sync: '200:3', events: 'loadstart,2,3,progress,4,load,loadend',
  aborted: 'quiet:0:0', script: 'classic', request: 'true:200:31:true', bytes: '31', worker: '11,12:true',
  modules: '5,2,7,9,Shape,true,conf,late,fn,true', plain: 'ran' };

// What the example decks should show after the documented interactions. t is the page's own frame.
const scenarios = [
  {
    // What the module probe says in this engine, outside PowerPoint (to read next to the real one).
    name: 'module probe',
    applies: (html) => html.includes('module probe: waiting'),
    run: async (t) => { await t.waitForTimeout(2500); return { text: await t.evaluate(() => document.documentElement.getAttribute('data-probe')) }; },
    expect: (r) => /I map: ok; E: ok/.test(r.text || ''),
  },
  {
    // The wide page (dev/policy-page): what it says has to be the same in every place it runs.
    name: 'wide page: requests in several kinds, a script made by a script, a worker, modules',
    applies: (html) => /id=(&quot;|")wideOut/.test(html),
    run: async (t) => {
      const read = () => t.evaluate(() => Object.fromEntries([...document.documentElement.attributes].filter((a) => a.name.startsWith('data-t-')).map((a) => [a.name.slice(7), a.value])));
      for (let i = 0; i < 40; i++) {
        if (Object.keys(await read()).length === 11) break;
        await t.waitForTimeout(250);
      }
      return read();
    },
    expect: (r) => JSON.stringify(Object.entries(r).sort()) === JSON.stringify(Object.entries(WIDE).sort()),
  },
  {
    // A page that loads its own files while it runs: the builder put them inside the page.
    name: 'files of a page: fetch, XMLHttpRequest, modules, worker, picture, import()',
    applies: (html) => /id=(&quot;|")filesOut/.test(html),
    run: async (t) => {
      for (let i = 0; i < 40; i++) {
        if (await t.evaluate(() => document.documentElement.getAttribute('data-files')) === 'ok') break;
        await t.waitForTimeout(250);
      }
      return { state: await t.evaluate(() => document.documentElement.getAttribute('data-files')), text: (await t.textContent('#filesOut')).replace(/\s+/g, ' ').trim() };
    },
    expect: (r) => r.state === 'ok',
  },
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
  {
    // Real pointer input on the scaled stage: the page has to see its 1280x720 canvas coordinates
    // (the kit tool bar opens in the bottom-right corner, the pen draws under the pointer).
    name: 'kit: tool bar in the corner, pen under the pointer',
    applies: (html) => html.includes('ph-dock'),
    run: async (t, page) => {
      const fit = await t.evaluate(() => window.__pphtmlFit);
      const s = fit[2], x0 = (fit[0] - 1280 * s) / 2;
      const real = (x, y) => [x0 + x * s, y * s];
      await page.mouse.move(...real(1200, 650));
      await page.mouse.move(...real(1272, 712), { steps: 4 });
      await t.waitForTimeout(400);
      const open = await t.evaluate(() => document.querySelector('.ph-dock').classList.contains('is-open'));
      const pen = await t.evaluate(() => { const b = [...document.querySelectorAll('.ph-dock span')].find((e) => /펜/.test(e.title)); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
      await page.mouse.click(...real(...pen));
      await t.waitForTimeout(200);
      await page.mouse.move(...real(300, 200));
      await page.mouse.down();
      await page.mouse.move(...real(600, 400), { steps: 10 });
      await page.mouse.up();
      const ends = await t.evaluate(() => { const p = document.querySelector('.ph-pen polyline'); if (!p) return null; const v = p.getAttribute('points').trim().split(/\s+/); return [v[0], v[v.length - 1]].map((q) => q.split(',').map(Number).map(Math.round)); });
      const hit = await t.evaluate(() => { const h = document.querySelector('h1'), r = h.getBoundingClientRect(); return document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2).includes(h); });
      return { open, ends, hit, scale: s };
    },
    expect: (r) => r.open && r.hit && r.ends && Math.abs(r.ends[0][0] - 300) <= 3 && Math.abs(r.ends[0][1] - 200) <= 3 && Math.abs(r.ends[1][0] - 600) <= 3 && Math.abs(r.ends[1][1] - 400) <= 3,
  },
];

let failed = false;
const report = [];
for (const name of engines) {
  const browser = await playwright[name].launch();
  for (const viewport of viewports) {
    for (const [file, policy] of pages.flatMap((f) => (underPolicy(fs.readFileSync(path.join(folder, f), 'utf8')) ? [[f, false], [f, 'policy'], [f, 'block']] : [[f, false]]))) {
      const src = fs.readFileSync(path.join(folder, file), 'utf8');
      const html = policy === 'block' ? blockHost(src) : (policy ? `<meta http-equiv="Content-Security-Policy" content="${POLICY}">` : '') + src;
      const context = await browser.newContext({ viewport, deviceScaleFactor: 1, locale: 'ko-KR' });
      const page = await context.newPage();
      const problems = [];
      // in the block a module script is stopped on purpose (the mark at its start), and the import map is no script
      page.on('pageerror', (e) => { if (policy !== 'block') problems.push('error: ' + e.message); });
      // under the policy the browser reports every request it refuses: those are what the run is about
      page.on('console', (m) => { if (m.type() === 'error' && !(policy && /Content Security Policy|Content-Security-Policy|Refused to|violates/i.test(m.text()))) problems.push('console: ' + m.text()); });
      // The page itself is served from a stand-in origin; everything else is refused.
      await context.route('**/*', (route) => {
        const url = route.request().url();
        if (url === 'https://content-block.test/') return route.fulfill({ contentType: 'text/html; charset=utf-8', headers: policy === 'block' ? { 'Content-Security-Policy': BLOCK_HIDDEN } : {}, body: Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), Buffer.from(html, 'utf8')]) });
        if (url.startsWith('data:') || url.startsWith('blob:')) return route.continue();
        problems.push('request: ' + url.slice(0, 160));
        return route.abort();
      });
      await page.goto('https://content-block.test/', { waitUntil: 'load' });
      await page.waitForTimeout(900);
      // The fit stage holds the root element at 1280x720 and scales it (no iframe: PowerPoint rejects them).
      // The page sees canvas coordinates, so the real stage comes from the scale the fit script reports.
      const t = page.mainFrame();
      const stage = await page.evaluate(() => { const f = window.__pphtmlFit || [0, 0, 0]; return { left: Math.round((f[0] - 1280 * f[2]) / 2), top: 0, width: Math.round(1280 * f[2]), height: Math.round(720 * f[2]), canvas: [Math.round(document.documentElement.getBoundingClientRect().width), document.documentElement.clientWidth, innerWidth] }; });
      const env = await t.evaluate(() => ({
        host: window.pptHtml && window.pptHtml.host,
        viewport: [innerWidth, innerHeight],
        fonts: document.fonts ? [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family) : [],
      }));
      // The stage fills the width and keeps the canvas aspect (16:9 here), from the top.
      const fits = Math.abs(stage.width - viewport.width) <= 1 && Math.abs(stage.height - Math.round(viewport.width * 9 / 16)) <= 1;
      const row = { engine: name, viewport, file, policy, problems, stage, fits, ...env, scenarios: [] };
      for (const s of scenarios.filter((x) => x.applies(src))) {
        try {
          const result = await s.run(t, page);
          const ok = s.expect(result);
          row.scenarios.push({ name: s.name, ok, result });
          if (!ok) failed = true;
        } catch (e) {
          row.scenarios.push({ name: s.name, ok: false, error: e.message });
          failed = true;
        }
      }
      await page.screenshot({ path: path.join(out, `${name}-${viewport.width}-${file.replace('.html', '')}${policy ? '-' + policy : ''}.png`) });
      // put in the way the block does it, the page is only asked what it says: the stage is the real block's business
      if (policy !== 'block' && (problems.length || row.host !== 'native' || !fits)) failed = true;
      report.push(row);
      console.log(`${name} ${viewport.width}x${viewport.height} ${file}${policy === 'block' ? ' PUT IN AS THE BLOCK DOES IT' : policy ? ' UNDER THE POLICY OF THE BLOCK' : ''}: host=${row.host} inner=${env.viewport} stage=${JSON.stringify(stage)} fits=${fits} problems=${problems.length} fonts=${[...new Set(env.fonts)].join('|')}` +
        row.scenarios.map((s) => `\n  ${s.ok ? 'PASS' : 'FAIL'} ${s.name} ${JSON.stringify(s.result || s.error)}`).join('') +
        problems.map((p) => '\n  ' + p).join(''));
      await context.close();
    }
  }
  await browser.close();
}
fs.writeFileSync(path.join(out, 'engine-report.json'), JSON.stringify(report, null, 2));
process.exit(failed ? 1 : 0);
