#!/usr/bin/env node
/* deck.mjs : build, photograph, check and pack one deck.
 *
 *   node deck.mjs new   <deck dir>                 empty deck with the current stage.js
 *   node deck.mjs build <deck dir>                 fonts + bundle -> index.html (web), .build/one.html (Windows) and .build/b1..bN.html (Mac)
 *   node deck.mjs shot  <deck dir> "<moments>" out.jpg [--cols 3] [--w 1280] [--cell 640] [--res 1]
 *        moments, separated by ";" :  intro@0,0.4,1,2,3   settled: 3   transition: 2>3@0,0.3,0.6  or in percent 2>3@0%,25%,50%
 *        user state: 4{"k":1}      pointer: 4{"px":0.5,"py":-0.3}     one moment only and no --cols: a full-size picture
 *        --each: every moment as a full-size picture of its own; out-%.jpg gets the number (or the name: 13b=13) in place of %
 *   node deck.mjs touch <deck dir> "<actions>" out.jpg [--cols 3]      the living page, touched by a real mouse; prints S.user after every picture
 *        pages separated by "|":  "3: drag 250,440 400,440; click #keys button:nth-child(3); shot; click 900,300 | 5: move 640,300; wait 800"
 *        actions: move x,y   drag x,y x,y [x,y ...]   click x,y or a css selector   key ArrowUp   wait ms   shot   (coordinates in the 1280x720 picture)
 *   node deck.mjs film  <deck dir>                 .build/film/: opening.jpg, scenes.jpg, t1-2.jpg ... (all page turns)
 *   node deck.mjs check <deck dir>                 seams, errors, text (size, overflow, overlap, contrast), cost per frame
 *   node deck.mjs hosted <deck dir>                .build/hosted/: the web version for a place on the net, in files of less than 10 MB: index.html (the program) and m1.txt, m2.txt ... (pictures, films, sounds). A ring of light closes while they come
 *   node deck.mjs pack  <deck dir>                 previews, ONE <file>.pptm for Windows and Mac, then plays the packed file in two simulated slide shows
 *   node deck.mjs notes <deck dir>                 what the speaker's notes will say (src/notes.md and the addresses of SOURCES.md)
 *   node deck.mjs clip  <deck dir> out.mp4 [--what intro|all] [--fps 24] [--w 960]
 *   node deck.mjs movie <deck dir> out.mp4 [--fps 30] [--w 1280] [--from 0 --to 20] [--mb 60]     the whole show with its sound as one film (seconds of the film)
 *        --at 0.3,1.2,14.5 out.jpg: only these moments, side by side. What has been photographed stays in .build/movie as long as the deck is the same: a film may be made in pieces, and a run
 *        that was stopped goes on where it was. The deck is put aside at the start; --keep: go on with that one, although the deck has changed since
 */
import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import os from 'node:os';
import crypto from 'node:crypto'; import zlib from 'node:zlib'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { createRequire } from 'node:module'; import { execFileSync, spawnSync } from 'node:child_process'; import { demux } from './kit/mp4.js';
const HERE = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(import.meta.url), PY = [path.join(HERE, '../bl/bin/python')].find(f => fs.existsSync(f)) || 'python3';
const SKILL = '/home/user/PPHTML-BD';
const [cmd, dirArg, ...rest] = process.argv.slice(2);
const opt = (n, d) => { const i = rest.indexOf('--' + n); return i < 0 ? d : rest[i + 1]; };
const args = rest.filter((a, i) => !a.startsWith('--') && !(rest[i - 1] || '').startsWith('--'));
let soft = false; const die = m => { if (soft) throw new Error(m); console.error(m); process.exit(1); };
if (!cmd || !dirArg) die(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('*/')[0]);
const DIR = path.resolve(dirArg), SRC = path.join(DIR, 'src'), OUT = path.join(DIR, '.build');
const cfg = () => JSON.parse(fs.readFileSync(path.join(DIR, 'deck.json'), 'utf8'));
const STEP = 8; // the area of slide n is (n - 1) * STEP pixels (of 1280) taller than the slide: so the one page of the Windows show reads which slide is on
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

/* ---------- one of N browser slots at a time, so that many decks can be made side by side ---------- */
const SLOTS = path.join(HERE, 'slots'), NSLOT = +(process.env.WOW_SLOTS || 1), held = new Set(); let nth = 0;
const QUEUE = path.join(HERE, 'queue'), alive = pid => fs.existsSync('/proc/' + pid);
/** seconds a job is likely to take: short ones may pass long ones, but nobody waits for ever (the place in the line is the time of arrival plus three times this) */
const weight = () => { const a = String(args[0] || ''); return cmd === 'shot' ? 5 + 1.2 * (a.replace(/\{[^}]*\}/g, '').match(/[;,]/g) || []).length : cmd === 'touch' ? 10 + 6 * a.split('|').length : cmd === 'film' ? (opt('only') ? 15 : 60) : ({ check: 70, pack: 110, clip: 150, movie: 40 }[cmd] || 10); };
async function takeSlot() {
  fs.mkdirSync(SLOTS, { recursive: true }); fs.mkdirSync(QUEUE, { recursive: true });
  const me = `${String(Math.round(Date.now() + weight() * 3000)).padStart(14, '0')}-${process.pid}-${++nth}`, ticket = path.join(QUEUE, me); fs.writeFileSync(ticket, ''); held.add(ticket);
  for (let k = 0; ; k++) {
    const line = fs.readdirSync(QUEUE).sort().filter(f => { if (alive(f.split('-')[1])) return true; try { fs.unlinkSync(path.join(QUEUE, f)); } catch { } return false; }), rank = line.indexOf(me); let free = 0;
    for (let i = 0; i < NSLOT; i++) {
      const f = path.join(SLOTS, 's' + i); let t = null; try { t = fs.readFileSync(f, 'utf8'); } catch { }
      if (t !== null) { if (+t && !alive(+t)) { try { fs.unlinkSync(f); } catch { } } else continue; }
      if (rank < ++free) try { fs.writeFileSync(f, String(process.pid), { flag: 'wx' }); held.add(f); freeSlot(ticket); return f; } catch { }
    }
    if (k === 0) console.error(`(waiting for a free browser slot, ${rank} before me)`);
    await new Promise(r => setTimeout(r, 300 + Math.random() * 300));
  }
}
const freeSlot = f => { if (held.delete(f)) try { fs.unlinkSync(f); } catch { } }, freeAll = () => [...held].forEach(freeSlot);
process.on('exit', freeAll); for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { freeAll(); process.exit(130); });

/** The part of the letter size that lies above the base line, the way Chromium reckons "top", "middle" and "bottom" of a line of canvas text: from the typographic numbers in the font (table OS/2 of a woff2 file). stage.js needs it in WebKit, which reckons otherwise. */
function above(base64) {
  const b = Buffer.from(base64, 'base64'); if (b.toString('latin1', 0, 4) !== 'wOF2') return null;
  let p = 48, at = 0, os2 = -1; const num = () => { let r = 0, c; do { c = b[p++]; r = r * 128 + (c & 127); } while (c & 128); return r; };
  for (let i = b.readUInt16BE(12); i > 0; i--) { const f = b[p++], k = f & 63; if (k === 63) p += 4; let n = num(); if (k === 10 || k === 11 ? f >> 6 !== 3 : f >> 6 !== 0) n = num(); if (k === 6) os2 = at; at += n; }
  const d = os2 < 0 ? null : zlib.brotliDecompressSync(b.subarray(p, p + b.readUInt32BE(20))), up = d ? d.readInt16BE(os2 + 68) : 0, down = d ? -d.readInt16BE(os2 + 70) : 0;
  return up > 0 && down >= 0 ? +(up / (up + down)).toFixed(4) : null;
}

/* ---------- the material: <deck>/media ----------
 * pNN.webp plate, pNN-s.webp the same small, pNN-z.webp its depth, tNN.mp4 the film into page NN, lNN.mp4 a loop in place of the plate, cNN-name.mp4 a loop for a part of the picture, xNN-name.mp4 other films of the page,
 * eNN.mp4 its scenes of light and eNN-s.webp one picture of them (for the page after it on a Mac), bNN.mp3 the sound of the page, wNN.mp3 the sound of the way into it, sNN-name.mp3 other sounds, mNN.webp the small pictures on the lantern of the last page; a name without a number (santa.mp4, s-crunch.mp3) belongs to every page
 * (on a Mac: to the pages whose pages/pNN.js names it)
 * media/mac/ and media/win/: the same thing under the same name once more, for the pages of a Mac and for the one page of PowerPoint on Windows. A film stands there in HEVC (Mac) or AV1 (Windows): sharper at the same size. What is
 * not there is taken from media/. WOW_FILMS=plain: every page gets the films of media/; WOW_FILMS=win: the web page gets those of media/win/ (to look at them). WOW_ONE=bare: the page for Windows carries no material at all (a file that is only for a test on a Mac) */
const two = n => String(n).padStart(2, '0'), FORMS = { mac: ['HEVC', 'H264'], win: ['AV1', 'H264'], '': ['H264'] };
function media(N) {
  const dir = path.join(DIR, 'media'), known = path.join(OUT, 'media.json'), all = []; let old = {}; try { old = JSON.parse(fs.readFileSync(known, 'utf8')); } catch { } const now = {};
  const here = d => fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).filter(e => e.isFile() && e.name[0] !== '.').map(e => e.name).sort() : [], light = { mac: {}, win: {} }, plain = process.env.WOW_FILMS === 'plain';
  for (const [f, to] of Object.keys(FORMS).flatMap(d => here(path.join(dir, d)).map(f => [f, d]))) {
    const name = 'media/' + (to && to + '/') + f, g = f.match(/^(?:([ptlcxebwsm])(\d\d)(-[\w-]+)?|([a-z][\w-]*))\.(webp|mp4|mp3)$/); if (!g) { console.log(name + ': not a name I know'); continue; } if (plain && to && g[5] === 'mp4') continue; const file = path.join(dir, to, f), st = fs.statSync(file), key = (to && to + '/') + f + ' ' + st.size + ' ' + Math.round(st.mtimeMs); if (g[2] && +g[2] > N) continue;
    let info = old[key]; if (!info || g[5] === 'mp4' && !info.codec) { info = {}; if (g[5] === 'mp4') { const r = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=width,height,r_frame_rate,nb_read_packets,codec_name,profile,pix_fmt,has_b_frames', '-of', 'json', file], { encoding: 'utf8' }), v = r.status ? null : JSON.parse(r.stdout).streams[0]; if (!v || !FORMS[to].includes(v.codec_name.toUpperCase()) || v.pix_fmt !== 'yuv420p' || v.has_b_frames) { console.log(`${name}: LEFT OUT. It needs ${FORMS[to].join(' or ')}, yuv420p, no B pictures (tools/media.py makes it so)`); continue; } const [a, b] = v.r_frame_rate.split('/').map(Number); info = { n: +v.nb_read_packets, fps: +(a / b).toFixed(4), w: v.width, h: v.height, codec: demux(new Uint8Array(fs.readFileSync(file))).codec }; } } now[key] = info;
    const id = f.replace(/\.\w+$/, ''); if (to) { light[to][id] = { f: file, size: st.size, info }; continue; } const own = {};
    for (const d in light) { const x = light[d][id], long = i => i.n / i.fps; if (!x) continue; x.used = 1; if (info.fps && Math.abs(long(x.info) - long(info)) > .02) console.log(`media/${d}/${f}: LEFT OUT. It is ${long(x.info).toFixed(2)} s long and media/${f} ${long(info).toFixed(2)} s: one of the two is old`); else own[d] = x; }
    all.push({ id, ...own, f: file, size: st.size, kind: g[1] || '', n: g[1] === 'm' ? N : g[2] ? +g[2] : 0, tag: g[3] || '', info });
  }
  for (const d in light) for (const k in light[d]) if (!light[d][k].used) console.log(`media/${d}/${path.basename(light[d][k].f)}: LEFT OUT. There is nothing of this name in media/`);
  fs.writeFileSync(known, JSON.stringify(now)); const names = (k, m) => { const f = path.join(SRC, 'pages', `p${two(k)}.js`); return fs.existsSync(f) && fs.readFileSync(f, 'utf8').includes(m.id); }, rank = { t: 0, p: 1, l: 2, c: 3, e: 4, x: 5, m: 6, w: 7, b: 8, s: 9 }, by = Object.fromEntries(all.map(m => [m.id, m])); all.sort((a, b) => (a.n || 99) - (b.n || 99) || rank[a.kind] - rank[b.kind]);
  return { all, secs: k => by[k] ? by[k].info.n / by[k].info.fps : 0, /** the form for Windows */ win: l => l.map(m => m.win ? { ...m, ...m.win } : m), /** what the page of slide k on a Mac needs: everything of its own, and of the slide before the (small) plate */ of: (k, plain) => [...(k > 1 ? [by[`p${two(k - 1)}-s`] || by['p' + two(k - 1)], by[`p${two(k - 1)}-z`], by[`e${two(k - 1)}-s`], by[`p${two(k - 1)}-ink`], by[`p${two(k - 1)}-f`]] : []), ...all.filter(m => m.n === k && !(m.tag === '-s' && (m.kind === 'e' || m.kind === 'p' && k < 2))), ...all.filter(m => !m.n && names(k, m))].filter(Boolean).map(m => m.mac && !(plain && m.info.fps) ? { ...m, ...m.mac } : m) };
}

/** So many letters a page of PowerPoint for Mac may have: 5 x 1024 x 1024 (measured on 16.115.3: 5.23 million were shown, 5.26 million stayed white; bytes do not count). LIMIT: as many as we allow. SHIM: what the packer adds */
const WHITE = 5242880, LIMIT = 4.9e6, SHIM = 25000, over = [];
/** fifteen bits in every letter instead of six: U+3400..A3FF and U+AC00..BBFF, whole letters that no program takes apart or puts together. kit/film.js reads them */
export function dense(b) {
  const n = b.length, o = new Uint16Array(2 + Math.ceil(n * 8 / 15)), put = v => v < 0x7000 ? v + 0x3400 : v + 0x3C00; o[0] = put(n >> 15); o[1] = put(n & 32767); let i = 2, have = 0, bits = 0;
  for (const x of b) { have = have << 8 | x; bits += 8; if (bits >= 15) { bits -= 15; o[i++] = put(have >> bits & 32767); have &= (1 << bits) - 1; } } if (bits) o[i++] = put(have << 15 - bits & 32767);
  return Buffer.from(o.buffer).toString('utf16le');
}

/** which pieces of a page have to lie closer: as few bytes as possible that take `much` letters away. (Letters of fifteen bits are three bytes each, and the zip of the file cannot press them as well as base64: they take a sixth more room in it) */
export function closer(l, much) {
  const c = l.map(m => ({ id: m.id, s: m.size, g: Math.ceil(m.size / 3) * 4 - 2 - Math.ceil(m.size * 8 / 15) })).sort((a, b) => b.s - a.s), few = c.slice(0, 16); let best = 0, least = Infinity;
  for (let x = 1; x < 1 << few.length; x++) { let s = 0, g = 0; for (let i = 0; i < few.length; i++) if (x >> i & 1) { s += few[i].s; g += few[i].g; } if (g >= much && s < least) { least = s; best = x; } }
  return new Set((best ? few.filter((_, i) => best >> i & 1) : c).map(e => e.id));
}

/* ---------- build ---------- */
/** tests in the real program: WOW_LOG=1 writes what happens onto every page of a Mac (kit/log.js), WOW_TRY=file.json { "5": { ... } } gives a page switches: pad (its size in MB), gl (other attributes of the canvas), plain (its films are those of media/), and those of log.js */
const TRY = process.env.WOW_TRY ? JSON.parse(fs.readFileSync(process.env.WOW_TRY, 'utf8')) : {}, padding = mb => crypto.randomBytes(Math.round(mb * 1048576 * .75)).toString('base64');
async function build(quiet, net) {
  const c = cfg(), esbuild = (await import('esbuild')).default;
  const n = c.pages.length; if (n < 2 || n > 16) die('deck.json "pages": 2 to 16 pages');
  const f = spawnSync('python3', [path.join(HERE, 'fonts.py'), 'css', DIR], { encoding: 'utf8' });
  if (f.status) die(f.stdout + f.stderr); if (!quiet) console.log(f.stdout.trim());
  const r = await esbuild.build({
    entryPoints: [path.join(SRC, 'main.js')], bundle: true, write: false, minify: true, format: 'iife', target: ['chrome112', 'safari16.4'], legalComments: 'none', logLevel: 'warning',
    nodePaths: [path.join(HERE, 'node_modules')], charset: 'utf8', define: { 'process.env.NODE_ENV': '"production"' },
    loader: { '.glsl': 'text', '.vert': 'text', '.frag': 'text', '.wgsl': 'text', '.txt': 'text', '.svg': 'text', '.png': 'dataurl', '.jpg': 'dataurl', '.webp': 'dataurl', '.avif': 'dataurl', '.bin': 'binary', '.hdr': 'binary', '.exr': 'binary', '.woff2': 'dataurl', '.mp3': 'dataurl', '.wav': 'dataurl' },
    alias: { kit: path.join(HERE, 'kit') }
  });
  const js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');
  const read = p => fs.existsSync(path.join(SRC, p)) ? fs.readFileSync(path.join(SRC, p), 'utf8') : '';
  const css = read('_fonts.css') + '\n' + read('style.css');
  /** the fonts of the deck as plain data. PowerPoint for Mac shows its pages under a policy that refuses a font behind an address, also one inside the page: there boot.js makes the fonts out of their bytes */
  const faces = [...read('_fonts.css').matchAll(/@font-face\s*\{([^}]*)\}/g)].map(m => { const g = k => ((m[1].match(new RegExp('(?:^|;)\\s*' + k + '\\s*:\\s*([^;]+)')) || [])[1] || '').trim(), u = g('unicode-range'), t = g('font-stretch');
    return { f: g('font-family').replace(/^["']|["']$/g, ''), d: (m[1].match(/base64,([A-Za-z0-9+/=]+)/) || die('a font without its data in _fonts.css'))[1], o: { weight: g('font-weight') || '400', style: g('font-style') || 'normal', display: 'block', ...(t ? { stretch: t } : {}), ...(u ? { unicodeRange: u } : {}) } }; });
  if (faces.length !== (read('_fonts.css').match(/@font-face/g) || []).length) die('_fonts.css: a rule could not be read');
  const lines = Object.fromEntries(faces.map(x => [x.f, above(x.d)]).filter(x => x[1]));
  const body = (read('index.html').match(/<body[^>]*>([\s\S]*)<\/body>/i) || [0, read('index.html')])[1].replace(/<script[^>]*src=[^>]*><\/script>/gi, '');
  const boot = (await esbuild.transform(fs.readFileSync(path.join(HERE, 'kit', 'boot.js'), 'utf8'), { minify: true, target: ['chrome112', 'safari16.4'], charset: 'utf8' })).code.trim();
  fs.mkdirSync(OUT, { recursive: true }); const M = media(n);   // (a page whose picture is a loop rests at the first picture of it: that is the plate. world.js: lapsOf)
  const hash = crypto.createHash('sha1').update(js + css + body).digest('hex').slice(0, 16);
  const safe = x => JSON.stringify(x).replace(/</g, '\\u003c').replace(/\u2028|\u2029/g, ' '), bg = c.background || '#000', b64 = f => fs.readFileSync(f).toString('base64');
  /** the stills of the slides, as they are known so far, 0 = the first moment of the opening. d: which folder of sizes */
  const stills = l => { const o = {}; for (const [k, d] of l) { const f = path.join(OUT, d, `${k}.jpg`); if (k >= 0 && k <= n && fs.existsSync(f)) o[k] = 'data:image/jpeg;base64,' + b64(f); } return o; };
  /** the sleeping elements: pictures, films and sounds as text that nobody reads before it is needed. PowerPoint for Mac makes every script of a page again, as a plain one without its name and its type: there nothing may sleep in a script */
  const asleep = (l, mac, close) => l.map(m => mac ? `<i id="m-${m.id}" hidden style="display:none!important">${close && close.has(m.id) ? dense(fs.readFileSync(m.f)) : b64(m.f)}</i>` : `<script type="text/plain" id="m-${m.id}">${b64(m.f)}</script>`).join('\n'), list = l => `Object.assign(window.__media=window.__media||{},${safe(Object.fromEntries(l.map(m => [m.id, m.info])))})`;
  /** a telephone makes its page as wide as the widest thing in it, and shows it small: the stage (1280 px, before it is scaled) must not count. So the body cuts off what hangs over it */
  const PHONE = '<meta name="viewport" content="width=device-width,initial-scale=1,minimum-scale=1,maximum-scale=1,viewport-fit=cover"><style>body{position:fixed;left:0;top:0;width:100%}</style>';
  /** mode: web (index.html), one (Windows: one page for the whole show), block (Mac: the page of slide k). The first slide and the program come first, what the later slides need comes behind */
  const page = (mode, k = 0, close = false, beside = null) => {
    const block = mode === 'block', w = { mode, page: k, total: n, step: STEP, bg, ...(block && k > 1 ? { wait: Math.max(400, Math.round((k === 2 ? 4 : (M.secs('t' + two(k - 1)) || .9) + 3.3) * 1000)) } : {}) };
    const S = stills(block ? [[k - 1, k > 1 ? 'mid' : 'posters'], [k, 'mid']] : [[0, 'posters'], [1, 'small']]), rest = block ? {} : stills(Array.from({ length: n - 1 }, (_, i) => [i + 2, 'small'])), all = block ? TRY[k] && TRY[k].blank ? [] : M.of(k, TRY[k] && TRY[k].plain) : mode === 'one' && process.env.WOW_ONE === 'bare' ? [] : (mode === 'one' || process.env.WOW_FILMS === 'win' ? M.win : l => l)(M.all.filter(m => !(m.tag === '-s' && (m.kind === 'e' || m.kind === 'p' && M.all.some(x => x.id === 'p' + two(m.n)))))), now = block ? all : all.filter(m => m.n === 1), later = block ? [] : all.filter(m => m.n !== 1), app = `window.__app=function(){${js}\n}`;
    if (block && TRY[k] && TRY[k].tiny) return `<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:0;height:100%;background:#203040;color:#fff;font:20px sans-serif">${k}<!-- __wow --></body></html>`;   // (only in tests: kit/log.js)
    // the version for the net: the ember and its ring first, so that they are on the screen before anything else has come
    if (beside) return `<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><title>${esc(c.title)}</title>${PHONE}<meta name="theme-color" content="${bg}"><meta name="description" content="${esc(c.summary || c.title)}">
<style>html,body{margin:0;height:100%;overflow:hidden;overscroll-behavior:none;touch-action:none;background:${bg};-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}img,canvas,svg{-webkit-user-drag:none}#stage{position:absolute;left:0;top:0;width:1280px;height:720px;overflow:hidden;word-break:keep-all;touch-action:none}
${beside.look}</style></head><body>${beside.first}
<script>window.__bundles=${safe(beside.list)}</script><script>${beside.js}</script>
<style>${css}</style>${body}
<script>window.__wow=${safe(w)};window.__stills=Object.assign(window.__stills||{},${safe(S)});window.__lines=${safe(lines)};${list(all)};addEventListener('dragstart',e=>e.preventDefault())</script><script>${boot}</script><script>__boot.start()</script>
<script>${app}</script><script>__boot.whole=1;__boot.came&&__boot.came()</script></body></html>
`;
    return `<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><title>${esc(k ? c.pages[k - 1].title : c.title)}</title>${mode === 'web' ? PHONE : '<meta name="viewport" content="width=device-width,initial-scale=1">'}<meta name="description" content="${esc(c.summary || c.title)}">
<style>html,body{margin:0;height:100%;overflow:hidden;background:${bg};-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}img,canvas,svg{-webkit-user-drag:none}#stage{position:absolute;left:0;top:0;width:1280px;height:720px;overflow:hidden;word-break:keep-all;touch-action:none}</style>
<style>${block ? read('style.css') + '\n#world{width:100%;height:100%}' : css}</style></head><body>${process.env.WOW_LOG && k ? `<b id="__t" style="position:fixed;left:4px;top:4px;z-index:200001;font:12px Menlo,monospace;color:#0f0;background:#000;padding:2px 5px">P${k} html is there, no script has run</b>` : ''}${block && k > 1 && fs.existsSync(path.join(OUT, 'tiny', `${k - 1}.jpg`)) ? `<img id="__seed" alt="" decoding="sync" src="data:image/jpeg;base64,${b64(path.join(OUT, 'tiny', `${k - 1}.jpg`))}" style="position:fixed;left:0;top:0;width:100vw;height:56.25vw;z-index:99998;will-change:transform">` : ''}${body}
<script>window.__wow=${safe(w)};window.__stills=${safe(S)};window.__lines=${safe(lines)};${list(all)};${block ? `window.__fonts=${safe(faces)};` : ''}addEventListener('dragstart',e=>e.preventDefault())</script><script>${boot}</script>${process.env.WOW_LOG && k ? `<script>window.__try=${safe(TRY[k] || {})};window.__size="__SIZE__";${fs.readFileSync(path.join(HERE, 'kit', 'log.js'), 'utf8').replace(/<\/script/gi, '<\\/script')}</script>` : ''}<script>__boot.start()</script>
${asleep(now, block, close)}${block && TRY[k] && TRY[k].pad ? `<i id="__pad" hidden style="display:none!important">${padding(TRY[k].pad)}</i>` : ''}
${block ? `<i id="__z" hidden style="display:none!important">${zlib.gzipSync(app, { level: 9 }).toString('base64')}</i>` : `<script>${app}</script>`}<script>__boot.whole=1;__boot.came&&__boot.came()</script>
${later.length || Object.keys(rest).length ? `<script>Object.assign(window.__stills,${safe(rest)})</script>\n${asleep(later)}\n<script>window.__whole=1</script>` : ''}</body></html>
`; };
  for (const x of fs.readdirSync(OUT)) if (/^[pb]\d+\.html$/.test(x)) fs.unlinkSync(path.join(OUT, x));
  fs.writeFileSync(path.join(DIR, 'index.html'), page('web')); fs.writeFileSync(path.join(OUT, 'one.html'), page('one'));
  const letters = h => JSON.stringify(h).length + SHIM, sizes = [];
  for (let k = 1; k <= n; k++) { let h = page('block', k), z = letters(h), close = z > LIMIT; if (close) z = letters(h = page('block', k, closer(M.of(k, TRY[k] && TRY[k].plain), z - LIMIT))); if (z > LIMIT) { over.push(k); console.log(`PAGE ${k} IS TOO LARGE FOR A MAC: ${(z / 1e6).toFixed(2)}M letters, ${(LIMIT / 1e6).toFixed(2)}M at the most. It would be white there. media/mac/ takes lighter ones of the same name`); } sizes.push((z / 1e6).toFixed(1) + (close ? '*' : '')); fs.writeFileSync(path.join(OUT, `b${k}.html`), h.replace('"__SIZE__"', (h.length / 1048576).toFixed(2))); }
  const mb = f => (fs.statSync(f).size / 1048576).toFixed(2) + ' MB';
  if (!quiet) console.log(`built: ${n} pages, script ${(js.length / 1024).toFixed(0)} KB, web page ${mb(path.join(DIR, 'index.html'))}, Windows page ${mb(path.join(OUT, 'one.html'))}, Mac pages ${sizes.join(' ')} million letters (* some of its pieces with fifteen bits in each); material ${(M.all.reduce((a, m) => a + m.size, 0) / 1048576).toFixed(1)} MB in ${M.all.length} files${[['mac', 'a Mac'], ['win', 'Windows']].map(([d, s]) => { const l = M.all.filter(m => m[d] && m.info.fps); return l.length ? `; films only for ${s}: ${l.length}, ${(l.reduce((a, m) => a + m[d].size, 0) / 1048576).toFixed(1)} MB` : ''; }).join('')}`);
  if (net) await beside_(page, M.all.filter(m => !(m.tag === '-s' && (m.kind === 'e' || m.kind === 'p' && M.all.some(x => x.id === 'p' + two(m.n))))), n);
  const ext = [...(js + css + body).matchAll(/(?:src|href)=["']https?:[^"']{0,80}|url\(["']?https?:[^)]{0,80}|(?:fetch|import)\(["'`]https?:[^)]{0,80}/g)].map(m => m[0]);
  if (ext.length) console.log('EXTERNAL ADDRESSES (not allowed):', ext.slice(0, 5)); return hash;
}

/** The version for the net. No file of it may be too large, so the material goes into bundles of text beside the page (what they look like: kit/host.js). BUNDLE: how many bytes of it go into one */
const BUNDLE = 4.2e6;
async function beside_(page, all, n) {
  const H = path.join(OUT, 'hosted'), esbuild = (await import('esbuild')).default, f = path.join(OUT, 'wait.mjs'), list = []; let bytes = [], l = [], had = 0; fs.mkdirSync(H, { recursive: true });
  await esbuild.build({ entryPoints: [path.join(SRC, 'wait.js')], bundle: true, format: 'esm', outfile: f, logLevel: 'error', charset: 'utf8' }); const { LOOK, FIRST } = await import(pathToFileURL(f).href + '?' + Date.now());
  const close = () => { if (!had) return; const t = Buffer.concat(bytes).toString('base64'), h = crypto.createHash('sha1').update(t).digest('hex').slice(0, 8), name = `m${list.length + 1}.txt`; fs.writeFileSync(path.join(H, name), h + '\n' + t); list.push({ f: name, h, n: t.length + 9, l }); bytes = []; l = []; had = 0; };
  const put = (id, b) => { for (let o = 0; o < b.length;) { const k = Math.min(b.length - o, BUNDLE - had); bytes.push(b.subarray(o, o + k)); l.push(k === b.length ? [id, k] : [id, k, o, b.length]); o += k; if ((had += k) >= BUNDLE) close(); } };
  for (const m of all) put(m.id, fs.readFileSync(m.f)); for (let k = 2; k <= n; k++) { const s = path.join(OUT, 'small', k + '.jpg'); if (fs.existsSync(s)) put('still-' + k, fs.readFileSync(s)); } close();
  const js = (await esbuild.transform(fs.readFileSync(path.join(HERE, 'kit', 'host.js'), 'utf8'), { minify: true, target: ['chrome112', 'safari16.4'], charset: 'utf8' })).code.trim(); fs.writeFileSync(path.join(H, 'index.html'), page('web', 0, false, { list, look: LOOK, first: FIRST, js }));
  for (const x of fs.readdirSync(H)) if (/^m\d+\.txt$/.test(x) && !list.some(b => b.f === x)) fs.unlinkSync(path.join(H, x));   // (of an older version)
  const size = ['index.html', ...list.map(b => b.f)].map(x => [x, fs.statSync(path.join(H, x)).size]), sum = size.reduce((a, x) => a + x[1], 0), mb = x => (x / 1048576).toFixed(2); console.log(`for the net: ${H}\n  ${size.map(x => x[0] + ' ' + mb(x[1])).join(', ')}; together ${mb(sum)} MB`);
  if (size[0][1] > 8e6 || size.some(x => x[1] > 10e6) || sum > 64 * 1048576) die('TOO LARGE: index.html up to 8 MB, a bundle up to 10 MB, together 64 MB');
}

/* ---------- browser ---------- */
const pw = () => { for (const p of ['playwright', '/opt/node22/lib/node_modules/playwright', '/usr/lib/node_modules/playwright', '/usr/local/lib/node_modules/playwright']) try { return require(p); } catch { } const g = execFileSync('npm', ['root', '-g'], { encoding: 'utf8' }).trim(); return require(path.join(g, 'playwright')); };
const FLAGS = [];   // (more flags for the browser of this run)
async function browser(w = 1280, h = 720, dpr = 1) {
  const slot = await takeSlot(), T0 = Date.now();
  const srv = await pw().chromium.launchServer({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--autoplay-policy=no-user-gesture-required', '--max-active-webgl-contexts=64', ...FLAGS] });
  const b = await pw().chromium.connect(srv.wsEndpoint()); b.__srv = srv;
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dpr });
  const page = await ctx.newPage(); page.setDefaultTimeout(240000);
  const errs = [], fatal = []; page.on('pageerror', e => { fatal.push(Date.now()); errs.push('error: ' + String(e.stack || e).slice(0, 500)); }); page.on('console', m => { if (m.type() === 'error' || (m.type() === 'warning' && /webgl|shader|THREE/i.test(m.text()))) errs.push(m.type() + ': ' + m.text().slice(0, 500)); });
  return { b, srv, ctx, page, errs, fatal, async close() { try { const { all } = gpuCpu(srv.process().pid); fs.appendFileSync(path.join(HERE, 'jobs.log'), JSON.stringify({ at: new Date().toISOString().slice(0, 19), deck: path.basename(DIR), cmd, cpu: +all.toFixed(1), wall: +((Date.now() - T0) / 1000).toFixed(1), what: String(args[0] || '').slice(0, 160) }) + '\n'); } catch { } await b.close(); await srv.close(); freeSlot(slot); } };
}
/** the start of the page: an error in it leaves `ready` waiting for ever, so stop then instead of holding a browser slot */
async function started(B) {
  await B.page.waitForFunction(() => window.__stage, null, { timeout: 120000 }).catch(() => die('the page made no stage: ' + B.errs.join('\n')));
  let ok = false, bad = null; const R = B.page.evaluate(() => window.__stage.ready).then(() => { ok = true; }, e => { bad = e; }), t0 = Date.now();
  while (!ok) { await Promise.race([R, new Promise(r => setTimeout(r, 1000))]); if (ok) break; const n = Date.now(); if (bad || (B.fatal.length && n - B.fatal[0] > 8000) || n - t0 > 240000) { const e = [bad, ...B.errs.filter(x => !/GPU stall/.test(x)).slice(0, 4)].filter(Boolean).map(String); await B.close().catch(() => 0); die('the page did not start:\n' + (e.join('\n') || 'no answer for 240 s')); } }
}
async function openWeb(B, res = 1, page = '') {
  if (!page) { const t = f => fs.statSync(f).mtimeMs, src = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? src(path.join(d, e.name)) : e.name === '_fonts.css' ? [] : [path.join(d, e.name)]), out = path.join(DIR, 'index.html');
    if (!fs.existsSync(out) || Math.max(t(path.join(DIR, 'deck.json')), ...src(SRC).map(t)) > t(out)) { console.error('(the source is newer than index.html: building first)'); await build(true); } }
  await B.page.goto('file://' + (page || path.join(DIR, 'index.html')) + `?qa=1&res=${res}${opt('q', '') ? '&' + opt('q') : ''}`);   // (--q ink=1: the letters as on a Mac)
  await started(B);
  const inf = await B.page.evaluate(() => ({ ...window.__stage.info(), total: window.__stage.total, introDur: window.__stage.introDur }));
  if (inf.failed) die('init failed: ' + inf.failed); return inf;
}
const seek = (B, q) => B.page.evaluate(q => window.__stage.seek(q), q);
const durs = B => B.page.evaluate(() => { const s = window.__stage, o = {}; for (let i = 1; i <= s.total; i++) for (let j = 1; j <= s.total; j++) if (i !== j) o[i + '>' + j] = s.durOf(i, j); return o; });

function moments(spec, inf, D) {
  const out = [];
  for (let part of spec.split(';').map(s => s.trim()).filter(Boolean)) {
    let name = ''; part = part.replace(/^(\w+)=/, (_, a) => (name = a, ''));
    let extra = {}; const j = part.match(/\{.*\}/); if (j) { extra = JSON.parse(j[0]); part = part.replace(j[0], ''); }
    const { px, py, time, ...user } = extra; const base = { px, py, time, user: Object.keys(user).length ? user : undefined };
    const [head, ts] = part.split('@'); let q, dur;
    if (head === 'intro') { q = { scene: 1, intro: true }; dur = inf.introDur; }
    else if (head.includes('>')) { const [a, b] = head.split('>').map(Number); q = { scene: b, from: a }; dur = D[a + '>' + b]; if (!dur) die('no such page turn: ' + head); }
    else { out.push({ label: name || 'page ' + head, ...base, scene: +head }); continue; }
    for (const t of (ts || '0%,20%,40%,60%,80%,100%').split(',')) { const v = t.trim().endsWith('%') ? parseFloat(t) / 100 * dur : parseFloat(t); out.push({ label: name || `${head}  ${v.toFixed(2)}s / ${+dur.toFixed(2)}s`, ...base, ...q, t: v }); }
  }
  return out;
}
const SHEET = `
import sys, json
from PIL import Image, ImageDraw, ImageFont
spec = json.load(sys.stdin); cell = spec['cell']; cols = spec['cols']; fr = spec['frames']
ims = [Image.open(f['f']).convert('RGB') for f in fr]; h = round(cell * ims[0].height / ims[0].width); rows = -(-len(ims) // cols); lab = 20 if spec['labels'] else 0
s = Image.new('RGB', (cols * cell + (cols - 1) * 6, rows * (h + lab) + (rows - 1) * 6), (24, 24, 24)); d = ImageDraw.Draw(s)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
except Exception: font = ImageFont.load_default()
for i, im in enumerate(ims):
    x = (i % cols) * (cell + 6); y = (i // cols) * (h + lab + 6)
    s.paste(im.resize((cell, h), Image.LANCZOS), (x, y + lab))
    if lab: d.text((x + 4, y + 3), fr[i]['label'], fill=(235, 235, 235), font=font)
s.save(spec['out'], quality=88)
`;
function sheet(frames, out, cols, cell, labels = true) { fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true }); const r = spawnSync('python3', ['-c', SHEET], { input: JSON.stringify({ frames, out, cols, cell, labels }), encoding: 'utf8' }); if (r.status) die(r.stderr); console.log('wrote', out); }
const tmpdir = () => { const d = fs.mkdtempSync(path.join(os.tmpdir(), 'wow-')); process.on('exit', () => fs.rmSync(d, { recursive: true, force: true, maxRetries: 3 })); return d; }; // (also when a run is broken off)
async function photograph(B, list, dir, tag = 'f') {
  const fr = [];
  for (let i = 0; i < list.length; i++) { const { label, ...q } = list[i]; const inf = await seek(B, q); if (inf.failed) die('draw failed at ' + label + ': ' + inf.failed); const f = path.join(dir, `${tag}${i}.png`); await B.page.screenshot({ path: f }); fr.push({ f, label }); }
  return fr;
}

/* ---------- commands ---------- */
async function shot() {
  const spec = args[0] || die('which moments?'), out = args[1] || die('which file?');
  const many = /;|@[^;{]*,|>[^;@{]*$/.test(spec), cellW = +opt('cell', 640), small = many && cellW <= 800; // a sheet of small pictures needs fewer pixels
  const each = rest.includes('--each'), w = +opt('w', small && !each ? 960 : 1280), B = await browser(w, Math.round(w * 9 / 16)), T = tmpdir();
  try {
    const inf = await openWeb(B, +opt('res', small && !each ? .56 : 1)), list = moments(spec, inf, await durs(B)), fr = await photograph(B, list, T);
    if (each) for (const f of fr) sheet([f], out.replace('%', f.label.replace(/^page (\d+)$/, (_, n) => two(n))), 1, w, false); else if (list.length === 1 && !opt('cols')) sheet(fr, out, 1, w, false); else sheet(fr, out, +opt('cols', Math.min(3, list.length)), +opt('cell', 640));
    { const e = [...new Set(B.errs)].filter(x => !/GPU stall|ReadPixels/.test(x)); if (e.length) console.log('CONSOLE:\n' + e.slice(0, 8).join('\n')); }
    { const o = await B.page.evaluate(() => window.__text && window.__text.check ? window.__text.check() : []); console.log(o.length ? 'IN EACH OTHER\'S WAY:\n  ' + o.join('\n  ') : 'nothing stands in the way of anything else'); }   // words, month, clock, lantern, scenes
  } finally { await B.close(); fs.rmSync(T, { recursive: true, force: true }); }
}
/* the page under a real mouse. Its loop runs, but only for as many pictures as a touch needs: requestAnimationFrame and Date.now go through a gate */
const GATE = () => {
  const R = window.requestAnimationFrame.bind(window), C = window.cancelAnimationFrame.bind(window), D = Date.now.bind(Date), q = new Map(); let id = 1e9, on = false, vt = 0, v0 = 0, d0 = 0;
  window.requestAnimationFrame = f => { if (!on) return R(f); q.set(++id, f); return id; }; window.cancelAnimationFrame = k => { if (!q.delete(k)) C(k); };
  window.__gate = { off() { on = false; q.clear(); Date.now = D; }, on() { on = true; vt = v0 = performance.now(); d0 = D(); Date.now = () => d0 + (vt - v0); }, async step(n) { for (; n > 0; n--) { vt += 50; const c = [...q.values()]; q.clear(); for (const f of c) f(vt); await new Promise(r => R(r)); } } };
};
async function touch() {
  const spec = args[0] || die('which actions?'), out = args[1] || die('which file?'), B = await browser(1280, 720), T = tmpdir(), P = B.page, fr = [];
  const xy = a => { const v = String(a).split(',').map(Number); if (v.length !== 2 || v.some(isNaN)) die('not a place: ' + a); return v; }, step = n => P.evaluate(n => window.__gate.step(n), n);
  try {
    await P.addInitScript(GATE); await openWeb(B, +opt('res', .5)); const user0 = await P.evaluate(() => JSON.stringify(window.__stage.S.user));
    for (const part of spec.split('|').map(s => s.trim()).filter(Boolean)) {
      const m = part.match(/^(\d+)\s*:\s*([\s\S]*)$/) || die('a part starts with its page number: ' + part), n = +m[1]; let k = 0;
      await P.mouse.move(640, 360); await P.evaluate(async ([n, u]) => { const s = window.__stage; window.__gate.off(); for (const k of Object.keys(s.S.user)) delete s.S.user[k]; await s.seek({ scene: n, user: JSON.parse(u) }); window.__gate.on(); s.resume(); await window.__gate.step(2); }, [n, user0]);
      const shoot = async label => { const f = path.join(T, `h${fr.length}.png`); await P.screenshot({ path: f }); fr.push({ f, label }); const i = await P.evaluate(() => ({ ...window.__stage.info(), user: JSON.stringify(window.__stage.S.user) })); console.log(`${label}   ${i.failed ? 'FAILED ' + i.failed : ''}  S.user ${String(i.user).slice(0, 400)}`); };
      const acts = m[2].split(';').map(s => s.trim()).filter(Boolean); if (!acts.length || acts[acts.length - 1] !== 'shot') acts.push('shot');
      for (const act of acts) {
        const [w, ...r] = act.split(/\s+/), rest = act.slice(w.length).trim();
        if (w === 'shot') { await step(4); await shoot(`page ${n}, ${++k}`); }
        else if (w === 'wait') await step(Math.min(80, Math.ceil(+rest / 50)));
        else if (w === 'move') { await P.mouse.move(...xy(r[0]), { steps: 3 }); await step(8); }
        else if (w === 'key') { await P.keyboard.press(rest); await step(8); }
        else if (w === 'down') { await P.mouse.move(...xy(r[0])); await step(1); await P.mouse.down(); await step(2); }   // press and hold: down x,y; wait 3000; shot; up
        else if (w === 'up') { await P.mouse.up(); await step(8); }
        else if (w === 'click') { if (/^[\d.]+,[\d.]+$/.test(rest)) await P.mouse.click(...xy(rest)); else await P.click(rest, { timeout: 20000 }); await step(8); }
        else if (w === 'drag') { const pts = r.map(xy); await P.mouse.move(...pts[0]); await step(1); await P.mouse.down(); await step(1); for (let i = 1; i < pts.length; i++) for (let j = 1; j <= 4; j++) { await P.mouse.move(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * j / 4, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * j / 4); await step(1); } await P.mouse.up(); await step(8); }
        else die('unknown action: ' + act);
      }
    }
    sheet(fr, out, +opt('cols', Math.min(3, fr.length)), +opt('cell', 640));
    { const e = [...new Set(B.errs)].filter(x => !/GPU stall|ReadPixels/.test(x)); console.log(e.length ? 'CONSOLE:\n' + e.slice(0, 8).join('\n') : 'console clean'); }
  } finally { await B.close(); fs.rmSync(T, { recursive: true, force: true }); }
}
async function film() {
  const B = await browser(960, 540), T = tmpdir(), F = path.join(OUT, 'film'); if (!opt('only')) fs.rmSync(F, { recursive: true, force: true });
  try {
    const inf = await openWeb(B, +opt('res', .52)), D = await durs(B), only = opt('only');
    const I = inf.introDur, at = [0, .06, .13, .2, .28, .36, .45, .55, .66, .78, .9, 1].map(u => (u * I).toFixed(2)).join(',');
    if (!only || only === 'opening') sheet(await photograph(B, moments('intro@' + at, inf, D), T, 'i'), path.join(F, 'opening.jpg'), 3, 640);
    if (!only || only === 'scenes') sheet(await photograph(B, moments(Array.from({ length: inf.total }, (_, i) => i + 1).join(';'), inf, D), T, 's'), path.join(F, 'scenes.jpg'), 3, 640);
    for (let a = 1; a < inf.total; a++) { const k = `t${a}-${a + 1}`; if (only && only !== k) continue; sheet(await photograph(B, moments(`${a}>${a + 1}@0%,10%,22%,35%,48%,61%,74%,87%,100%`, inf, D), T, k), path.join(F, k + '.jpg'), 3, 560); }
    { const e = [...new Set(B.errs)].filter(x => !/GPU stall|ReadPixels/.test(x)); if (e.length) console.log('CONSOLE:\n' + e.slice(0, 8).join('\n')); }
  } finally { await B.close(); fs.rmSync(T, { recursive: true, force: true }); }
}
const DIFF = `
import sys, json
from PIL import Image, ImageChops, ImageFilter
import numpy as np
out, soft = [], float(sys.argv[1])
for a, b in json.load(sys.stdin):
    x = Image.open(a).convert('RGB').filter(ImageFilter.GaussianBlur(1.2)); y = Image.open(b).convert('RGB').filter(ImageFilter.GaussianBlur(1.2))
    if soft:
        # what is brighter or darker than everything within one pixel of it in the other picture
        def off(p, q): lo, hi, p = (np.asarray(v, np.int16) for v in (q.filter(ImageFilter.MinFilter(3)), q.filter(ImageFilter.MaxFilter(3)), p)); return np.maximum(np.maximum(lo - p, p - hi), 0).max(axis=2)
        d = np.maximum(off(x, y), off(y, x))
    else: d = np.asarray(ImageChops.difference(x, y)).max(axis=2)
    h, w = d.shape; k = w // 32; m = (d > 22)[:h // k * k, :w // k * k].reshape(h // k, k, -1, k).mean(axis=(1, 3))
    i = np.unravel_index(m.argmax(), m.shape); out.append([float((d > 14).mean() * 100), float(m.max() * 100), int((i[1] + .5) * k * 1280 / w), int((i[0] + .5) * k * 1280 / w)])
print(json.dumps(out))
`;
/** soft: the pictures were made in different sizes, the edges of their letters may differ */
const diff = (pairs, soft = 0) => JSON.parse(spawnSync('python3', ['-c', DIFF, String(soft)], { input: JSON.stringify(pairs), encoding: 'utf8', maxBuffer: 1e8 }).stdout);
/** text on the page: size, overflow, overlap; plus what is behind it for the contrast */
const TEXTS = () => {
  const root = document.getElementById('stage'), out = [], sc = window.__stage.S.scale || 1;
  const vis = el => { let o = 1; for (let e = el; e && e !== document.documentElement; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden') return 0; o *= +c.opacity; } return o; };
  const seen = new Set(), walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const n = walk.currentNode; if (!n.nodeValue.trim()) continue; let el = n.parentElement; if (!el || /^(SCRIPT|STYLE|OPTION)$/.test(el.tagName)) continue;
    while (el.parentElement && el.parentElement !== root && /^inline/.test(getComputedStyle(el).display)) el = el.parentElement;
    if (seen.has(el)) continue; seen.add(el);
    const o = vis(el); if (o < .35 || el.closest('[data-decor]')) continue;
    const r = document.createRange(); r.selectNodeContents(el); const rs = [...r.getClientRects()].filter(q => q.width > 1 && q.height > 1); if (!rs.length) continue;
    const cs = getComputedStyle(n.parentElement), b = { l: Math.min(...rs.map(q => q.left)), t: Math.min(...rs.map(q => q.top)), r: Math.max(...rs.map(q => q.right)), b: Math.max(...rs.map(q => q.bottom)) };
    out.push({ text: el.textContent.trim().replace(/\s+/g, ' ').slice(0, 60), len: el.textContent.trim().length, size: parseFloat(cs.fontSize), weight: +cs.fontWeight || 400, color: cs.webkitTextFillColor || cs.color, font: cs.fontFamily, opacity: o, box: b, keep: cs.wordBreak, clip: /(hidden|clip)/.test(getComputedStyle(el).overflow) && (el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 3), vertical: cs.writingMode !== 'horizontal-tb' });
  }
  return out;
};
const CONTRAST = `
import sys, json, re
from PIL import Image
import numpy as np
d = json.load(sys.stdin); im = np.asarray(Image.open(d['img']).convert('RGB')).astype(float) / 255
lin = np.where(im <= .03928, im / 12.92, ((im + .055) / 1.055) ** 2.4); L = lin @ np.array([.2126, .7152, .0722]); out = []
for t in d['texts']:
    m = re.findall(r'[\\d.]+', t['color']); c = [float(v) / 255 for v in m[:3]] if len(m) >= 3 else [1, 1, 1]; a = (float(m[3]) if len(m) > 3 else 1) * t['opacity']
    b = t['box']; y0, y1, x0, x1 = [int(max(0, v)) for v in (b['t'], b['b'], b['l'], b['r'])]; reg = L[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)]
    if reg.size == 0: out.append(0); continue
    lc = sum(k * (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), c))
    bg = np.concatenate([np.percentile(reg, [15, 50, 85])]); r = []
    for q in bg:
        f = lc * a + q * (1 - a); r.append((max(f, q) + .05) / (min(f, q) + .05))
    out.append(round(float(np.sort(r)[0] * .5 + np.sort(r)[1] * .5), 2))
print(json.dumps(out))
`;
function gpuCpu(root) { // cpu seconds of the browser's gpu process and of all its other children
  const kids = {}, st = {}; for (const p of fs.readdirSync('/proc')) if (/^\d+$/.test(p)) try { const s = fs.readFileSync(`/proc/${p}/stat`, 'utf8'), f = s.slice(s.lastIndexOf(')') + 2).split(' '); (kids[f[1]] = kids[f[1]] || []).push(p); st[p] = (+f[11] + +f[12]) / 100; } catch { }
  let gpu = 0, all = 0; const go = p => { try { const c = fs.readFileSync(`/proc/${p}/cmdline`, 'utf8'); all += st[p] || 0; if (c.includes('--type=gpu-process')) gpu += st[p] || 0; } catch { } (kids[p] || []).forEach(go); }; go(String(root)); return { gpu, all };
}
/* node deck.mjs cost <deck> ["intro@50%;8>9@50%;9"]: the work of one picture at 1920x1080 in cpu seconds of the software renderer, told as on a quiet computer: a known picture is drawn
   before and after every one of them and gives the scale. Without a list: every page, the middle of the opening and of every page turn */
const KNOWN = async n => { const c = window.__known = window.__known || (() => { const c = document.createElement('canvas'); c.width = c.height = 900; c.style.cssText = 'position:fixed;left:0;top:0;width:900px;height:900px;z-index:99999;display:none'; document.body.appendChild(c); const g = c.getContext('webgl2'), p = g.createProgram();
  for (const [t, s] of [[g.VERTEX_SHADER, '#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.;gl_Position=vec4(p,0,1);}'], [g.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;uniform float t;out vec4 o;void main(){vec3 q=vec3(gl_FragCoord.xy*.01,t);for(int i=0;i<40;i++){q=abs(q)/dot(q,q)-.7;q.xy+=sin(q.zx*1.3+t);}o=vec4(fract(q),1);}']]) { const x = g.createShader(t); g.shaderSource(x, s); g.compileShader(x); g.attachShader(p, x); }
  g.linkProgram(p); g.useProgram(p); c.g = g; c.t = g.getUniformLocation(p, 't'); return c; })(), f = () => new Promise(r => requestAnimationFrame(r)); c.style.display = 'block'; for (let i = 0; i < n; i++) { c.g.uniform1f(c.t, i * .1); c.g.drawArrays(c.g.TRIANGLES, 0, 3); await f(); } const x = new Uint8Array(4); c.g.readPixels(0, 0, 1, 1, c.g.RGBA, c.g.UNSIGNED_BYTE, x); c.style.display = 'none'; await f(); };
async function cost() {
  const B = await browser(1920, 1080), pid = B.srv.process().pid, QUIET = +(process.env.WOW_QUIET || .11), out = [];
  try {
    const inf = await openWeb(B, 1), D = await durs(B), N = inf.total, spec = args[0] || ['intro@50%', ...Array.from({ length: N }, (_, i) => i + 1), ...Array.from({ length: N - 1 }, (_, i) => `${i + 1}>${i + 2}@50%`)].join(';'), list = moments(spec, inf, D);
    const known = async () => { const a = gpuCpu(pid); await B.page.evaluate(KNOWN, 3); return (gpuCpu(pid).gpu - a.gpu) / 3; }; await known(); let before = await known();
    for (const { label, ...q } of list) {
      await seek(B, q); await B.page.evaluate(async () => { const s = window.__stage, f = () => new Promise(r => requestAnimationFrame(r)); s.S.time += 1 / 60; s.draw(); await f(); await f(); }); const a = gpuCpu(pid);
      await B.page.evaluate(async () => { const s = window.__stage, f = () => new Promise(r => requestAnimationFrame(r)); for (let i = 0; i < 3; i++) { s.S.time += 1 / 60; s.draw(); await f(); } const g = document.querySelector('canvas'); await f(); }); await B.page.screenshot({ type: 'jpeg', quality: 20, clip: { x: 0, y: 0, width: 32, height: 32 } });
      const raw = (gpuCpu(pid).gpu - a.gpu) / 3, after = await known(), k = QUIET / ((before + after) / 2); before = after; out.push([label.trim(), raw * k, raw, k]);
    }
    out.sort((a, b) => b[1] - a[1]); console.log(`${path.basename(DIR)}: cpu seconds per picture at 1080p, as on a quiet computer (aim < 1.0): ` + out.map(([l, v]) => `${l.replace(/ \d.*s \/.*/, '')} ${v.toFixed(2)}`).join(', ')); console.log(`  (scale ${Math.min(...out.map(x => x[3])).toFixed(2)} to ${Math.max(...out.map(x => x[3])).toFixed(2)})`);
  } finally { await B.close(); }
}
async function check() {
  const B = await browser(1280, 720), T = tmpdir(); let bad = 0; const say = (ok, m) => { console.log((ok ? '  ok   ' : '  FAIL ') + m); if (!ok) bad++; }; const warn = m => console.log('  look ' + m);
  try {
    const RES = .6, UP = 2.25 / (RES * RES), pid = B.srv.process().pid;
    const inf = await openWeb(B, RES), D = await durs(B), N = inf.total, c = cfg();
    console.log(`${c.slug || path.basename(DIR)}: ${N} pages, opening ${inf.introDur}s`);
    if (c.pages.length !== N) say(false, `deck.json has ${c.pages.length} pages, the stage ${N}`);
    await B.page.addStyleTag({ content: '.__nt, .__nt *{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}' });
    const drawMs = n => B.page.evaluate(async n => { const s = window.__stage, f = () => new Promise(r => requestAnimationFrame(r)); let best = 1e9; for (let i = 0; i < n; i++) { await f(); const t = performance.now(); s.S.dt = 1 / 60; s.S.time += 1 / 60; s.draw(); best = Math.min(best, performance.now() - t); } await f(); return best; }, n);
    const cost = [], priced = async (k, q, label, i) => { const a = gpuCpu(pid), [f] = await photograph(B, [{ label: '', ...q }], T, 'c' + i + '_'), b = gpuCpu(pid); if (k) cost.push({ k, q, est: (b.gpu - a.gpu) / 2 * UP }); return f; };
    const script = async e => { let ms = await drawMs(1); if (ms > 6) ms = Math.min(ms, await drawMs(3)); e.js = ms; };
    // seams, and the text of each page while it is on the screen
    const list = [], pairs = []; const add = (label, q) => { list.push({ label, q }); return list.length - 1; };
    for (let a = 1; a <= N; a++) { const s = add('s' + a, { scene: a, time: 100 }); if (a > 1) { const at = n => list.findIndex(x => x.label === 's' + n), p = add('', { scene: a, from: a - 1, t: 0, time: 100 }); pairs.push([`${a - 1}>${a} starts from page ${a - 1}`, at(a - 1), p]); const e = add('', { scene: a, from: a - 1, t: D[`${a - 1}>${a}`], time: 100 - D[`${a - 1}>${a}`] }); pairs.push([`${a - 1}>${a} ends as page ${a}`, s, e]); const bk = add('', { scene: a - 1, from: a, t: 0, time: 100 }); pairs.push([`${a}>${a - 1} (back) starts from page ${a}`, s, bk]); const be = add('', { scene: a - 1, from: a, t: D[`${a}>${a - 1}`], time: 100 - D[`${a}>${a - 1}`] }); pairs.push([`${a}>${a - 1} (back) ends as page ${a - 1}`, at(a - 1), be]); } }
    const ie = add('', { scene: 1, intro: true, t: inf.introDur, time: 100 - inf.introDur }); pairs.push(['opening ends as page 1', 0, ie]);
    const fr = [], small = {}, kept = {}; let tiny = 0; const later = [];
    for (let i = 0; i < list.length; i++) {
      const { label, q } = list[i], a = label ? +label.slice(1) : 0; fr.push(await priced(a ? 'page ' + a : '', q, label, i)); if (!a) continue;
      const tx = await B.page.evaluate(TEXTS); await B.page.evaluate(() => document.getElementById('stage').classList.add('__nt')); const img = path.join(T, 'bg.png'); await B.page.screenshot({ path: img }); await B.page.evaluate(() => document.getElementById('stage').classList.remove('__nt'));
      await script(cost[cost.length - 1]);
      { const f = path.join(T, `ksize${a}.png`); await B.page.evaluate(async r => { const s = window.__stage; s.sharp(.1); await new Promise(f => requestAnimationFrame(f)); s.sharp(r); await new Promise(f => requestAnimationFrame(() => requestAnimationFrame(f))); }, RES); await B.page.screenshot({ path: f }); (kept.size = kept.size || []).push([a, f]); }
      const cr = JSON.parse(spawnSync('python3', ['-c', CONTRAST], { input: JSON.stringify({ img, texts: tx }), encoding: 'utf8' }).stdout || '[]'), F = (...x) => later.push(() => say(false, ...x)), L = (...x) => later.push(() => warn(...x));
      tx.forEach((t, i) => {
        const b = t.box, q = `page ${a} "${t.text.slice(0, 34)}"`;
        if (b.l < -1 || b.t < -1 || b.r > 1281 || b.b > 721) F(`${q}: runs out of the picture (${[b.l, b.t, b.r, b.b].map(Math.round)}). Mark pure decoration with data-decor`);
        if (t.clip) F(`${q}: cut off by its box`);
        if (t.size < 15) (small[a] = small[a] || []).push(`${+t.size.toFixed(1)}px "${t.text.slice(0, 24)}"`); else if (t.size < 17) tiny++;
        const big = t.size >= 30 || (t.size >= 24 && t.weight >= 600), need = big ? 2.6 : 4; if (cr[i] && cr[i] < need) F(`${q}: contrast ${cr[i]} (needs ${need})`);
        if (/[가-힣]/.test(t.text) && t.keep !== 'keep-all' && t.len > 14) L(`${q}: word-break is not keep-all`);
        for (let k = i + 1; k < tx.length; k++) { const o = tx[k].box, w = Math.min(b.r, o.r) - Math.max(b.l, o.l), h = Math.min(b.b, o.b) - Math.max(b.t, o.t); if (w > 6 && h > 6 && w * h > .12 * Math.min((b.r - b.l) * (b.b - b.t), (o.r - o.l) * (o.b - o.t))) L(`${q} lies over "${tx[k].text.slice(0, 26)}"`); }
      });
      if (!tx.length) L(`page ${a}: no readable text in the page (text drawn in a canvas needs an aria-label)`);
    }
    const dd = diff(pairs.map(p => [fr[p[1]].f, fr[p[2]].f]));
    const jump = d => d[0] > 1.2 || d[1] > 14; const laps = n => fs.existsSync(path.join(DIR, 'media', `l${two(n)}.mp4`)); pairs.forEach((p, i) => { const d = dd[i], k = +(p[0].match(/page (\d+)$/) || [])[1]; if (jump(d)) (laps(k) ? warn : (...x) => say(false, ...x))(`seam: ${p[0]}: ${d[0].toFixed(1)}% of the picture jumps, most of it near x ${d[2]}, y ${d[3]}${laps(k) ? ' (a loop runs on that page: it stands at another picture there)' : ''}`); }); if (!dd.some(jump)) say(true, `${pairs.length} seams (page turns forward and back, opening): no jump`);
    for (const [what, l] of Object.entries(kept)) { const d = diff(l.map(([a, f]) => [fr[list.findIndex(x => x.label === 's' + a)].f, f])), b = l.filter((_, i) => jump(d[i])); if (b.length) say(false, `another picture after ${what === 'size' ? 'the targets were made small and large again' : 'other pages were drawn behind it'}: page ${b.map(x => `${x[0]} (${d[l.indexOf(x)][0].toFixed(1)}%, near x ${d[l.indexOf(x)][2]}, y ${d[l.indexOf(x)][3]})`).join(', ')}`); else say(true, `${l.length} pages: the same picture after ${what === 'size' ? 'the targets were made small and large again' : 'all other pages were drawn behind them'}`); }
    later.forEach(f => f()); for (const k in small) say(false, `page ${k}: ${small[k].length} text(s) too small to read from a seat (notes and sources 15px or more, hints 17px or more, body 20px or more; pure decoration: data-decor): ${small[k].slice(0, 5).join(', ')}`);
    if (tiny > 12) warn(`${tiny} texts smaller than 17px`);
    // cost: cpu time of the software renderer per picture at 1920x1080 (a laptop GPU is roughly 25 times faster). First an estimate for every page and page turn, then the dearest ones for real
    let k = 0; for (const [n, q] of [['opening', { scene: 1, intro: true, t: inf.introDur * .5 }], ...Array.from({ length: N - 1 }, (_, i) => [`${i + 1}>${i + 2}`, { scene: i + 2, from: i + 1, t: D[`${i + 1}>${i + 2}`] * .5 }])]) { await priced(n, q, '', 'm' + k++); await script(cost[cost.length - 1]); }
    cost.sort((x, y) => y.est - x.est); let up = 1, measured = 0; const guess = x => x.gpu ?? x.est * up; // "up": how much of the estimate turned out to be true so far
    if (cost[0].est > .8) { // the same states drawn larger: what grows with the pixels is told apart from what does not, and carried on to 1080p
      await B.page.goto('file://' + path.join(DIR, 'index.html') + '?qa=1&res=1'); await started(B);
      while (measured < 5) {
        const x = cost.filter(x => x.gpu === undefined && (measured < 2 ? x.est > .8 : x.est * up > .9)).sort((x, y) => y.est - x.est)[0]; if (!x) break;
        await seek(B, x.q); const a = gpuCpu(pid); await B.page.evaluate(async () => { const s = window.__stage; const f = () => new Promise(r => requestAnimationFrame(r)); for (let i = 0; i < 3; i++) { s.S.time += 1 / 60; s.draw(); await f(); } await f(); }); await B.page.screenshot({ type: 'jpeg', quality: 20 }); const b = gpuCpu(pid), t1 = (b.gpu - a.gpu) / 3.6, t0 = x.est / UP;
        x.gpu = 1.15 * (t1 + Math.max(0, t1 - t0) * 1.25 / (1 - RES * RES)) + .04; /* 1.15: compared with pictures really drawn at 1080p */ measured++; up = Math.max(...cost.filter(x => x.gpu !== undefined).map(x => x.gpu / x.est)) * 1.05;
      }
    }
    const worst = [...cost].sort((x, y) => guess(y) - guess(x)), wj = [...cost].sort((x, y) => y.js - x.js), top = Math.max(0, ...cost.map(x => x.gpu ?? 0));
    console.log('  cost (software renderer, cpu seconds per 1080p picture; aim < 1.0, limit 1.8; ~ is an estimate): ' + worst.slice(0, 5).map(x => `${x.k} ${x.gpu === undefined ? '~' : ''}${guess(x).toFixed(2)}`).join(', ')); console.log('  script time per picture (aim < 6 ms, limit 12): ' + wj.slice(0, 4).map(x => `${x.k} ${x.js.toFixed(1)}`).join(', '));
    say(top <= 1.8, `drawing cost ${top ? top.toFixed(2) : 'below 0.8'}`); say(wj[0].js <= 12, `script time ${wj[0].js.toFixed(1)} ms`);
    const e = [...new Set(B.errs)].filter(x => !/GPU stall|ReadPixels/.test(x)); say(!e.length, 'console ' + (e.length ? '\n' + e.slice(0, 6).join('\n') : 'clean'));
  } finally { await B.close(); fs.rmSync(T, { recursive: true, force: true }); }
  console.log(bad ? `RESULT: ${bad} problem(s)` : 'RESULT: pass'); process.exitCode = bad ? 1 : 0;
}

/* the stills: posters 1600x900 (on the slides), mid (in the Mac pages), small (in the Windows page and in the web version: under a jump, and for a computer without
   WebGL). Still 0 is the first moment of the opening, all dark: it lies on slide 1, so that the show begins in the dark while the program still opens its browser (in the editing view the finished page 1 lies above it, and cover.jpg is the small picture of the file). first: what PowerPoint for Mac shows until the page of slide k is there: the slide before it, and below it the
   strip by which the area is taller */
const STILLS = `
import sys, json
from PIL import Image
d = json.load(sys.stdin); prev = None
for k, f in enumerate(d['png']):
    im = Image.open(f).convert('RGB')
    if not k and max(e[1] for e in im.getextrema()) < 10: im = Image.new('RGB', im.size)
    if not k: im.save(f"{d['posters']}/0.jpg", quality=94, subsampling=0, optimize=True); prev = im.resize((1600, 900), Image.LANCZOS); continue
    if k == 1: im.resize((960, 540), Image.LANCZOS).save(f"{d['posters']}/cover.jpg", quality=86, optimize=True)
    im = im.resize((1600, 900), Image.LANCZOS); im.save(f"{d['posters']}/{k}.jpg", quality=82, optimize=True); im.save(f"{d['mid']}/{k}.jpg", quality=74, optimize=True); im.resize((1280, 720), Image.LANCZOS).save(f"{d['small']}/{k}.jpg", quality=72, optimize=True); im.resize((640, 360), Image.LANCZOS).save(f"{d['tiny']}/{k}.jpg", quality=52, optimize=True)
    if k:
        h = round((k - 1) * d['step'] * 1600 / 1280); s = Image.new('RGB', (1600, 900 + h), tuple(d['strip'])); s.paste(prev, (0, 0)); s.save(f"{d['first']}/{k}.jpg", quality=78, optimize=True)
    prev = im
`;
/** what the speaker reads: src/notes.md ("# 3" and then the lines of page 3), and below it the addresses that stand in the table of this page in SOURCES.md, each one once */
function notes(N) {
  const read = f => fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : '', part = (t, head) => { const m = new RegExp(`^${head}\\n([\\s\\S]*?)(?=^#|$(?![\\s\\S]))`, 'm').exec(t); return m ? m[1].trim() : ''; }, own = read(path.join(SRC, 'notes.md')), from = read(path.join(DIR, 'SOURCES.md'));
  return Array.from({ length: N }, (_, i) => { const seen = new Set(), l = []; for (const [, name, url] of part(from, `## ${i + 1}장[^\\n]*`).matchAll(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g)) if (!seen.has(url)) { seen.add(url); l.push(`${name}  ${url}`); } return [part(own, `# ${i + 1}`), l.length ? '\n출처\n' + l.join('\n') : ''].filter(Boolean).join('\n'); });
}
async function pack(only) {
  await known(); const c = cfg(), N = c.pages.length, dir = n => { const d = path.join(OUT, n); fs.mkdirSync(d, { recursive: true }); return d; }, T = tmpdir();
  const B = await browser(1600, 900), png = [];
  try { await openWeb(B, 1.5); const I = await B.page.evaluate(() => window.__stage.introDur); for (let k = 0; k <= N; k++) { await B.page.setViewportSize(k ? { width: 1600, height: 900 } : { width: 1920, height: 1080 }); const inf = await seek(B, k ? { scene: k } : { scene: 1, intro: true, t: 0, time: 100 - I }); if (inf.failed) die(inf.failed); png.push(path.join(T, k + '.png')); await B.page.screenshot({ path: png[k] }); } } finally { await B.close(); }
  { const r = spawnSync('python3', ['-c', STILLS], { input: JSON.stringify({ png, posters: dir('posters'), mid: dir('mid'), small: dir('small'), tiny: dir('tiny'), first: dir('first'), step: STEP, strip: [0, 0, 0] }), encoding: 'utf8' }); if (r.status) die(r.stderr); }
  fs.rmSync(T, { recursive: true, force: true }); fs.copyFileSync(path.join(OUT, 'posters', '1.jpg'), path.join(DIR, 'cover.jpg')); if (only) return console.log('the stills are new'); const file = await wrap(); await show(file, N); await showMac(file, N);
}
/** the file, with the stills that are there */
async function wrap() {
  await build(false); const c = cfg(), N = c.pages.length; if (over.length) die(`not packed: page ${over.join(', ')} would be white on a Mac`);
  const said = notes(N), name = c.file || path.basename(DIR), file = path.join(DIR, name + '.pptm'), job = path.join(OUT, 'job.json');
  fs.writeFileSync(job, JSON.stringify({ out: file, title: c.title, one: path.join(OUT, 'one.html'), background: c.background || '#000000', cover: path.join(OUT, 'posters', 'cover.jpg'), step: STEP * .75, slides: c.pages.map((p, i) => ({ title: p.title, summary: p.summary || p.alt || '', block: path.join(OUT, `b${i + 1}.html`), still: path.join(OUT, 'posters', `${i + 1}.jpg`), first: i ? path.join(OUT, 'first', `${i + 1}.jpg`) : path.join(OUT, 'posters', '0.jpg'), ground: !i, notes: said[i] })) }));
  const r = spawnSync('python3', [path.join(HERE, 'pack_one.py'), job], { encoding: 'utf8', env: { ...process.env, PPHTML: SKILL } }); if (r.status) die(r.stdout + r.stderr); console.log(r.stdout.trim());
  for (const f of [name + '_Mac.pptm']) if (fs.existsSync(path.join(DIR, f))) fs.unlinkSync(path.join(DIR, f)); return file; // the second file of the way this was done before
}

/* ---------- the packed file, played the way PowerPoint plays it ----------
 * Windows: ONE page in one browser view; a page turn is nothing but another height of its window. Mac: a view for every slide, the next one loaded while it is hidden.
 * Counted is what a page turn still has to do for the first time: shader programs linked, large textures and buffers handed over. Every one of these is a stutter on a real computer. */
const WATCH = () => { const C = window.__count = { link: 0, tex: 0, buf: 0, gaps: [], what: [], still: false, busy: [] }, P = window.WebGL2RenderingContext && WebGL2RenderingContext.prototype; if (!P) return;
  // a page that asks for anything between its call and its first picture may never get a picture on a Mac (kit/boot.js)
  for (const n of ['compileShader', 'linkProgram', 'getProgramParameter', 'getUniformLocation', 'texImage2D', 'texStorage2D', 'texSubImage2D', 'bufferData', 'drawArrays', 'drawArraysInstanced', 'getError', 'getSyncParameter', 'readPixels', 'finish']) { const f = P[n]; P[n] = function (...a) { if (C.still && C.busy.length < 30) C.busy.push(n); return f.apply(this, a); }; }
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') requestAnimationFrame(() => { C.still = false; }); });
  const size = a => { for (const x of a) { if (window.VideoFrame && x instanceof VideoFrame || x instanceof HTMLVideoElement) return 0; if (x && x.byteLength) return x.byteLength; if (x && x.width && x.height) return x.width * x.height * 4; } return typeof a[3] === 'number' && typeof a[4] === 'number' ? a[3] * a[4] * 4 : 0; };
  for (const [n, k, big] of [['linkProgram', 'link', 0], ['texImage2D', 'tex', 3e5], ['texStorage2D', 'tex', 3e5], ['texSubImage2D', 'tex', 3e5], ['bufferData', 'buf', 2e5]]) { const f = P[n]; P[n] = function (...a) { if (!big || size(a) > big) { C[k]++; if (C.what.length < 40) C.what.push(n + (big ? ' ' + Math.round(size(a) / 1e3) + 'k' : '')); } return f.apply(this, a); }; }
  let last = 0; const f = t => { if (last) C.gaps.push(t - last); last = t; requestAnimationFrame(f); }; requestAnimationFrame(f); C.zero = () => { C.link = C.tex = C.buf = 0; C.gaps = []; C.what = []; }; };
const EXTRACT = `
import sys, zipfile, re
from xml.etree import ElementTree as ET
z = zipfile.ZipFile(sys.argv[1]); n = m = 0
for name in z.namelist():
    if name.startswith('customXml/item') and 'Props' not in name and name.endswith('.xml'):
        r = ET.fromstring(z.read(name))
        if 'inlineHtml' in r.tag:
            for p in r: n += 1; d = {c.tag.split('}')[-1]: c.text or '' for c in p}; open(f'{sys.argv[2]}/w{n}.html', 'w', encoding='utf-8').write(d.get('htmlm') or d.get('html'))
def page(x):
    for e in x.iter():
        for v in [e.text or ''] + list(e.attrib.values()):
            if v.startswith('"') and '__wow' in v: import json; return json.loads(v) if len(v) <= ${WHITE} else '<!DOCTYPE html><html><body style="background:#fff"><!-- __wow: too large for PowerPoint for Mac --></body></html>'
            if '<html' in v and '__wow' in v: return v
for name in sorted(z.namelist()):
    g = re.fullmatch(r'ppt/webextensions/webextension(\\d+)\\.xml', name)
    if g: h = page(ET.fromstring(z.read(name))); assert h, name; m += 1; open(f'{sys.argv[2]}/m{g[1]}.html', 'w', encoding='utf-8').write(h)
print(n, m, all(b'HtmlPage' not in z.read(t) or b'val="1"' in z.read(t) for t in z.namelist() if t.startswith('ppt/tags/')))`;
async function show(file, N) {
  const T = tmpdir(), r = spawnSync('python3', ['-I', '-c', EXTRACT, file, T], { encoding: 'utf8' }); if (r.status) die(r.stderr); const [pages, blocks] = r.stdout.trim().split(' ').map(Number); if (pages !== 1 || blocks !== N) die(`the file holds ${pages} Windows page(s) and ${blocks} Mac pages, expected 1 and ${N}`);
  const FAKE = `<script>(function(){var L=[];window.chrome=window.chrome||{};Object.defineProperty(window.chrome,'webview',{value:{postMessage:function(m){parent.postMessage({m:m},'*')},addEventListener:function(t,f){L.push(f)}},configurable:true});window.addEventListener('message',function(e){if(e.source===parent&&e.data&&e.data.__host){L.forEach(function(f){f({data:e.data.__host})})}})})();</script>`;
  const HOST = `<!DOCTYPE html><body style="margin:0;background:#f0f;overflow:hidden"><script>
var F,got=[];addEventListener('message',function(e){if(e.data&&e.data.m)got.push([performance.now(),String(e.data.m).split('\\n')[0]])});
function make(){F=document.createElement('iframe');F.style.cssText='position:absolute;left:0;top:0;width:1280px;height:720px;border:0;visibility:hidden';F.src='/w1.html?res=.45';document.body.appendChild(F)}
function has(m){return got.some(function(g){return g[1]===m})}
function say(m){F.contentWindow.postMessage({__host:m},'*')}
function slide(n){F.style.height=720+(n-1)*${STEP}+'px'}
</script>`;
  const srv = http.createServer((q, s) => { s.setHeader('content-type', 'text/html; charset=utf-8'); s.setHeader('cache-control', 'no-store'); const m = q.url.match(/^\/([wm]\d+)\.html/); if (!m) return s.end(HOST); const h = fs.readFileSync(path.join(T, m[1] + '.html'), 'utf8'); s.end(m[1][0] === 'w' ? h.replace(/(<head[^>]*>)/i, x => x + FAKE) : h); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
  const B = await browser(1280, 720), P = B.page; let bad = 0; const fail = (...m) => { bad++; console.log('  FAIL', ...m); }, url = `http://127.0.0.1:${srv.address().port}/`, num = l => { const s = [...l].sort((a, b) => a - b); return s.length ? `${s[s.length >> 1].toFixed(0)}/${s[s.length - 1].toFixed(0)}` : '-'; };
  try {
    await P.addInitScript(WATCH); await P.goto(url); await P.evaluate(() => make()); const t0 = Date.now(); await P.waitForFunction(() => has('ready'), null, { timeout: 120000 }); await P.evaluate(() => { F.style.visibility = 'visible'; say('show'); });
    const W = P.frames().find(f => f.url().includes('/w1.html')), inf = () => W.evaluate(() => window.__stage ? window.__stage.info() : { ready: false });
    await W.waitForFunction(() => window.__stage && window.__stage.info().ready && window.__stage.info().active, null, { timeout: 240000 }); let i = await inf(); const ahead = ((Date.now() - t0) / 1000).toFixed(1);
    if (!(i.intro && i.scene === 1) || i.failed) fail('the opening does not start', JSON.stringify(i)); if (i.extra) console.log(`  look ${i.extra} shader program(s) were not known ahead`);
    await W.evaluate(() => window.__stage.hurry(4)); if (i.left) await W.evaluate(() => { const s = window.__stage; while (s.jobs.length) s.warmBehind([s.jobs[0]]); }); // this machine has no graphics card: a real one is through with it before the opening
    const turn = async (n, from) => { await W.evaluate(() => { window.__stage.S.touch(); window.__count.zero(); }); if (n) await P.evaluate(n => slide(n), n); await W.waitForFunction(([n, f]) => { const s = window.__stage.S; return s.scene === (n || 1) && (!n || s.from === f); }, [n, from], { timeout: 20000 }).catch(() => fail(`slide ${from} -> ${n}: the page did not notice`)); await W.waitForFunction(() => window.__stage.S.settled, null, { timeout: 120000 }); const c = await W.evaluate(() => { const c = window.__count; return { link: c.link, tex: c.tex, buf: c.buf, gaps: c.gaps, what: c.what }; }); return c; };
    const rows = [['opening', await turn(0, 0)]]; for (let n = 2; n <= N; n++) rows.push([`${n - 1}>${n}`, await turn(n, n - 1)]); rows.push([`${N}>${N - 1}`, await turn(N - 1, N)]);
    { const at = async n => { await P.evaluate(n => slide(n), n); await W.waitForFunction(n => window.__stage.S.scene === n && window.__stage.S.settled, n, { timeout: 120000 }).catch(() => fail('jump to slide ' + n)); }; await at(1); await at(Math.min(N, 5)); }
    i = await inf(); if (i.failed) fail('the page gave up:', i.failed); const work = rows.filter(([, c]) => c.link || c.tex || c.buf);
    console.log(`  Windows: one page for ${N} slides; ready ${ahead} s after the start (software renderer); pictures in ms, usual/longest: ${rows.map(([k, c]) => k + ' ' + num(c.gaps)).join(', ')}`);
    if (work.length) console.log('  look work left for the moment of movement: ' + work.map(([k, c]) => `${k}: ${c.link} programs, ${c.tex} textures, ${c.buf} buffers (${[...new Set(c.what)].slice(0, 5).join(', ')})`).join('; ')); else console.log('  ok   nothing is compiled, uploaded or allocated while a page turns');
    // "from the current slide": the host makes a new page, and the first height it has is that of slide k
    { const k = Math.min(N, 5); await P.evaluate(k => { F.remove(); got.length = 0; make(); slide(k); }, k); await P.waitForFunction(() => has('ready'), null, { timeout: 120000 }); await P.evaluate(() => { F.style.visibility = 'visible'; say('show'); }); const X = P.frames().filter(f => f.url().includes('/w1.html') && !f.isDetached()).pop(); await X.waitForFunction(k => { const s = window.__stage, c = document.getElementById('__cover'); return s && s.S.active && s.S.scene === k && window.__boot.covered() < 0 && c.style.display === 'none'; }, k, { timeout: 120000 }).catch(() => fail(`a show that begins with slide ${k} does not come up`)); }
    const e = [...new Set(B.errs)].filter(x => !/GPU stall|ReadPixels|Content Security/.test(x)); if (e.length) fail('errors in the packed page:\n' + e.slice(0, 5).join('\n'));
  } finally { await B.close(); srv.close(); fs.rmSync(T, { recursive: true, force: true }); }
  console.log(bad ? `SLIDE SHOW: ${bad} problem(s)` : `SLIDE SHOW: one file, one living page, every slide grows out of the one before (${N} slides, forward, back and jumps)`); if (bad) process.exitCode = 1;
}
/* PowerPoint for Mac: every slide is a browser view of its own. The first one is made in the editing view, the others hidden, one slide ahead. What happens to them, and in which
   order, was written down in the real program: the size comes before the page is shown, the start of the show is nothing but another size, the timers of a hidden page go off once a second. */
/** a page of a Mac as PowerPoint for Mac shows it (measured in 16.115: references/mac-powerpoint.md): the document is finished before the page arrives, every script of the page is made again as a plain one, without its type, its
 * name and its other attributes, and what stands on <html> and <body> is lost. A page that keeps anything in a script finds it there no more */
const FAKE_MAC = `<script>(function(){var edit=/&edit/.test(location.search),st=edit?'visible':'hidden',q=[],inT=0,R=requestAnimationFrame.bind(window),S=setTimeout.bind(window),g=function(o,k,f){Object.defineProperty(o,k,{configurable:true,get:f})};
g(Document.prototype,'visibilityState',function(){return st});g(Document.prototype,'hidden',function(){return st==='hidden'});g(Screen.prototype,'width',function(){return 960});g(Screen.prototype,'height',function(){return 540});g(Screen.prototype,'availWidth',function(){return 960});g(Screen.prototype,'availHeight',function(){return edit?515:540});g(Screen.prototype,'availTop',function(){return edit?25:0});g(Screen.prototype,'availLeft',function(){return 0});
window.requestAnimationFrame=function(f){if(st==='hidden'){q.push(f);return 0}return R(f)};window.setTimeout=function(f,ms){var a=[].slice.call(arguments,2),d=st==='hidden'&&inT?Math.max(1000,ms||0):ms;return S(function(){inT++;try{typeof f==='function'?f.apply(null,a):eval(f)}finally{inT--}},d)};
(function(){var v;Object.defineProperty(window,'__stage',{configurable:true,get:function(){return v},set:function(x){v=x;try{window.__user=JSON.stringify(x.S.user)}catch(e){}}})})(); /* the state every deck starts with, as in the stills */
window.__vis=function(v){st=v;document.dispatchEvent(new Event('visibilitychange'));if(v==='visible')q.splice(0).forEach(function(f){R(f)})}})();</script>`;
/* what PowerPoint for Mac lets its pages do: no font, script, worker or data from any address, pictures only from inside the page */
const POLICY = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval'; style-src 'unsafe-inline'; img-src data: blob:; media-src data: blob:; font-src 'none'; connect-src 'none'; worker-src 'none'">`;
/** the test browser knows no HEVC. So that the films of a Mac page are seen here, they are put back into H.264 (from: the folder media/) before the page is shown */
const plainly = (html, from) => { const l = [...html.matchAll(/"([\w-]+)":\{[^{}]*"codec":"hvc1[^{}]*\}/g)].map(m => m[1]); return l.length ? html.replace(/(<i id="m-([\w-]+)"[^>]*>)[^<]*/g, (x, head, id) => l.includes(id) ? head + fs.readFileSync(path.join(from, id + '.mp4')).toString('base64') : x).replace(/"codec":"hvc1[^"]*"/g, '"codec":"avc1.640028"') : html; };
const inMac = html => `<html><head>${POLICY}${FAKE_MAC}</head><body><script>addEventListener('load',function(){setTimeout(function(){var doc=new DOMParser().parseFromString(${JSON.stringify(html).replace(/</g, '\\u003c')},'text/html');
function add(to,node){var c,k,l;if(node.nodeName==='SCRIPT'){c=document.createElement('script');c.type='text/javascript';c.textContent=node.textContent;to.appendChild(c);return}c=document.importNode(node,false);to.appendChild(c);l=[].slice.call(node.childNodes);for(k=0;k<l.length;k++)add(c,l[k])}
[[doc.head,document.head],[doc.body,document.body]].forEach(function(p){[].slice.call(p[0].childNodes).forEach(function(n){add(p[1],n)})})},0)})</script></body></html>`;
/** a page of the deck as that Mac would have it. --hevc 1: with its films in HEVC. They cannot be played here, so it has to do without them, as on a Mac that refuses them */
const onMac = html => inMac(opt('hevc', '') ? html : plainly(html, path.join(DIR, 'media')));
async function showMac(file, N) {
  const T = tmpdir(), r = spawnSync('python3', ['-I', '-c', EXTRACT, file, T], { encoding: 'utf8' }); if (r.status) die(r.stderr);
  const HOST = `<!DOCTYPE html><body style="margin:0;background:#0b0;overflow:hidden"><script>var F={};
function make(k,edit){var f=document.createElement('iframe');f.style.cssText='position:absolute;left:0;top:0;border:0;visibility:hidden;width:0;height:0';f.src='/m'+k+'.html?res=.3'+(edit?'&edit':'');document.body.appendChild(f);F[k]=f;if(edit)size(k,960);if(edit)f.style.visibility='visible'}
function size(k,w){F[k].style.width=w+'px';F[k].style.height=(540+(k-1)*${STEP * .75})*w/960+'px'}
function vis(k,v){F[k].style.visibility=v?'visible':'hidden';F[k].contentWindow.__vis(v?'visible':'hidden')}</script>`;
  const srv = http.createServer((q, s) => { s.setHeader('content-type', 'text/html; charset=utf-8'); s.setHeader('cache-control', 'no-store'); const m = q.url.match(/^\/(m\d+)\.html/); if (!m) return s.end(HOST); s.end(onMac(fs.readFileSync(path.join(T, m[1] + '.html'), 'utf8'))); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
  const B = await browser(964, 660), P = B.page, SHOW = 962; let bad = 0; const fail = (...m) => { bad++; console.log('  FAIL Mac:', ...m); }, rows = [], secs = [], work = [], pics = []; const wait = ms => new Promise(r => setTimeout(r, ms));
  const fr = k => P.frames().find(f => f.url().includes(`/m${k}.html`)), st = k => fr(k).evaluate(() => { const b = window.__boot, s = window.__stage; return { state: b.state(), covered: b.covered(), started: !!b.started, ready: !!b.isReady, gaveUp: b.gaveUp, ...(s ? s.info() : {}) }; }), born = async k => { for (let i = 0; i < 400 && !(fr(k) && await fr(k).evaluate(() => !!(window.__boot && window.__boot.state)).catch(() => 0)); i++) await wait(25); }, until = (k, f, ms, what) => fr(k).waitForFunction(f, null, { timeout: ms, polling: 20 }).then(() => true, () => { fail(`slide ${k}: ${what}`); return false; });
  const grab = async (k, name, o = 1) => { const f = path.join(T, name + '.png'); await P.screenshot({ path: f, clip: { x: o, y: o, width: 960, height: 540 } }); return f; };
  try {
    await P.addInitScript(WATCH); await P.goto(`http://127.0.0.1:${srv.address().port}/`);
    await P.evaluate(() => make(1, true)); await born(1); await wait(300); let s = await st(1); if (s.state !== 'edit' || s.covered !== 1 || s.active) fail('in the editing view the finished slide should rest', JSON.stringify(s));
    pics.push(['slide 1 in the editing view', await grab(1, 'e1', 0), 1]); await until(1, () => window.__boot.isReady, 240000, 'not ready in the editing view'); s = await st(1); if (s.active || s.covered !== 1) fail('the page moves in the editing view', JSON.stringify(s));
    if (s.others) { const t = Date.now(); await until(1, () => window.__stage.info().others[3] !== undefined, 180000, 'the programs of the other pages are not finished'); s = await st(1); const [made, dots, open, err] = s.others; console.log(`  Mac: in the editing view slide 1 made ${made} programs of the other pages ahead (${dots} dots), ${((Date.now() - t) / 1000).toFixed(1)} s with a software renderer`); if (open || err) fail(`programs of the other pages: ${open} left, error ${err}`); if (s.active || s.covered !== 1) fail('the page moves in the editing view', JSON.stringify(s)); }
    const enter = async (k, how) => { // the show arrives at slide k
      const busy = await fr(k).evaluate(() => { const b = window.__count.busy; window.__count.busy = []; return [...new Set(b)].join(', '); }); if (busy) fail(`slide ${k} works in the moment in which it is called: ${busy}`);
      await fr(k).evaluate(() => { window.__count.zero(); const s = window.__stage; if (s && s.S.user && !window.__user) window.__user = JSON.stringify(s.S.user); }); const t = Date.now(); await how(); const ok = await until(k, () => window.__stage.S.active, 5000, 'does not start to move'); if (!ok) return; const ms = Date.now() - t, a = await st(k); if (k > 1 && !(a.from === k - 1 && a.scene === k)) fail(`slide ${k} does not come from slide ${k - 1}`, JSON.stringify(a)); if (k === 1 && !a.intro) fail('the opening does not play', JSON.stringify(a)); await fr(k).evaluate(() => window.__stage.hurry(4));
      await until(k, () => window.__boot.covered() < 0, 3000, 'the still picture stays'); { const b = await fr(k).evaluate(() => [...new Set(window.__count.busy)].join(', ')); if (b) fail(`slide ${k} works between its call and its first picture: ${b}`); } await until(k, () => window.__stage.S.settled, 240000, 'the page turn does not end'); const c = await fr(k).evaluate(() => { const c = window.__count; return { link: c.link, tex: c.tex, buf: c.buf, gaps: c.gaps.slice(2), what: c.what }; }); rows.push([k, c]); if (c.link || c.tex || c.buf) work.push(`${k}: ${c.link} programs, ${c.tex} textures, ${c.buf} buffers (${[...new Set(c.what)].slice(0, 5).join(', ')})`);
      await fr(k).evaluate(k => { const s = window.__stage; s.sharp(1.5); if (window.__user) { for (const x in s.S.user) delete s.S.user[x]; Object.assign(s.S.user, JSON.parse(window.__user)); } /* what comes by itself some seconds after the arrival is not in the still */ return s.seek({ scene: k }); }, k); await wait(60); pics.push([`slide ${k}`, await grab(k, 'p' + k + '_' + rows.length), k]); await fr(k).evaluate(() => { window.__stage.sharp(.3); window.__stage.resume(); }); return ms;
    };
    const ahead = async k => { await P.evaluate(k => make(k), k); await born(k); if (!await until(k, () => window.__boot && window.__boot.isReady, 240000, 'does not get ready while it is hidden')) return; const i = await st(k); secs.push(await fr(k).evaluate(() => (performance.now() - window.__boot.started) / 1000)); if (i.failed || i.gaveUp) fail(`slide ${k} gave up:`, i.failed); if (k % 4) await until(k, () => window.__stage.stat.ahead, 180000, 'does not draw its turn ahead'); /* (every fourth is called at once, in the middle of that) */ };
    await enter(1, () => P.evaluate(w => size(1, w), SHOW));
    for (let k = 2; k <= N; k++) { await ahead(k); await P.evaluate(([k, w]) => size(k, w), [k, SHOW * 1]); await fr(k).waitForFunction(() => window.__boot.due, null, { timeout: 3000, polling: 5 }).catch(() => 0); await wait(40); await fr(k).evaluate(() => { window.__count.still = true; }); /* (a busy computer tells the page late that it has got a size) */ await wait(140); s = await st(k); if (s.covered !== k - 1) fail(`slide ${k} waits with picture ${s.covered}, not ${k - 1}`); await enter(k, () => P.evaluate(k => { vis(k, 1); vis(k - 1, 0); }, k)); }
    // back to the editing view, and a second show from the start
    await P.evaluate(([N]) => { vis(N, 0); size(N, 963); }, [N]); await wait(150); await P.evaluate(([N]) => { size(N, 965); vis(N, 1); }, [N]); await wait(250); s = await st(N); if (s.state !== 'edit' || s.covered !== N || s.active) fail('back in the editing view the last slide should rest', JSON.stringify(s));
    await P.evaluate(N => { vis(N, 0); }, N); await enter(1, () => P.evaluate(() => vis(1, 1)));
    // the second time: every page comes up out of its sleep. The still of the page before stands there, the letters are made for the size of the picture, and it moves soon
    const again = []; for (let k = 2; k <= N; k++) { await until(k, () => window.__stage.info().asleep, 6000, 'does not go to sleep'); s = await st(k); const kept = (s.plates || []).join(' '); if (s.covered !== k - 1) fail(`slide ${k} sleeps with picture ${s.covered}, not ${k - 1}`); await P.evaluate(([k, w]) => { size(k, w); const f = F[k].contentWindow; f.__t0 = f.performance.now(); vis(k, 1); vis(k - 1, 0); }, [k, SHOW]); if (!await until(k, () => { const s = window.__stage; if (s.S.active && !window.__on) window.__on = Math.round(performance.now() - window.__t0); return s.S.active && window.__boot.covered() < 0; }, 8000, 'does not come up a second time')) continue;
      const i = await fr(k).evaluate(() => { const s = window.__stage, w = window.__world, c = document.getElementById('world'), x = w && w.ink && w.ink.info(), r = c.getBoundingClientRect(); return { ms: window.__on, from: s.S.from, t: s.S.t, letters: x && x.scale, canvas: c.width / 1280, box: [r.left, r.top, r.width, r.height].map(v => +v.toFixed(2)).join() }; }); if (i.from !== k - 1) fail(`slide ${k}, the second time, does not come from slide ${k - 1}`, JSON.stringify(i)); if (i.letters && Math.abs(i.letters - i.canvas) > .001) fail(`slide ${k}, the second time: letters made for ${i.letters}, the picture is ${i.canvas}`); if (i.box !== '1,1,960,540') fail(`slide ${k} lies at ${i.box}, not at 1,1,960,540`); again.push([k, kept, i.ms]); await fr(k).evaluate(() => window.__stage.hurry(4)); await wait(500); }
    console.log(`  Mac: the second time, from the call to the first movement (ms), and what was kept on the card: ${again.map(([k, p, ms]) => k + ': ' + ms + ' ' + (p || '-')).join(', ')}`);
    // a slide that nobody saw coming (a jump): its page starts while it is on the screen
    { const k = Math.min(N, 5); await P.evaluate(([k, w]) => { F[k].remove(); make(k); size(k, w); }, [k, SHOW]); await wait(100); await born(k); await P.evaluate(([k, N]) => { vis(N, 0); vis(k, 1); }, [k, N]); await until(k, () => window.__stage && window.__stage.S.active && window.__boot.covered() < 0, 240000, 'does not come to life after a jump'); s = await st(k); if (s.scene !== k || s.failed) fail('after a jump', JSON.stringify(s)); }
    const d = diff(pics.map(([, f, k]) => [f, still(k, T)]), 1); pics.forEach(([n, f, k], i) => { if (d[i][1] > 45 || d[i][0] > 6) { const o = path.join(OUT, 'diff'); fs.mkdirSync(o, { recursive: true }); fs.copyFileSync(f, path.join(o, `${k}-show.png`)); fs.copyFileSync(still(k, T), path.join(o, `${k}-still.png`)); fail(`${n} is not the picture of the web version: ${d[i][0].toFixed(1)}%, most of it near x ${d[i][2]}, y ${d[i][3]} (.build/diff/${k}-show.png)`); } });
    const num = l => { const s = [...l].sort((a, b) => a - b); return s.length ? `${s[s.length >> 1].toFixed(0)}/${s[s.length - 1].toFixed(0)}` : '-'; };
    console.log(`  Mac: ${N} pages, each ready ${Math.min(...secs).toFixed(1)} to ${Math.max(...secs).toFixed(1)} s after its start, hidden (software renderer); pictures in ms, usual/longest: ${rows.map(([k, c]) => k + ' ' + num(c.gaps)).join(', ')}`);
    if (work.length) console.log('  look Mac: work left for the moment of movement: ' + work.join('; ')); else console.log('  ok   Mac: nothing is compiled, uploaded or allocated while a page turns');
    const e = [...new Set(B.errs)].filter(x => !/GPU stall|ReadPixels/.test(x)); if (e.length) fail('errors in the pages:\n' + e.slice(0, 5).join('\n'));
  } finally { await B.close(); srv.close(); fs.rmSync(T, { recursive: true, force: true }); }
  console.log(bad ? `MAC SHOW: ${bad} problem(s)` : `MAC SHOW: every slide takes over from the one before, in the editing view the pages rest (${N} slides, a second show, a jump)`); if (bad) process.exitCode = 1;
}
/** maclook file.pptm 3,5 out.jpg --at .5,2.5,6 : pages of a packed file the way PowerPoint for Mac shows them, photographed so many seconds after they have come up. --rest 3: they lie hidden that long before; --now 1: they are on the screen from their birth on, as slide 1 is when the show begins */
async function maclook() {
  const file = args[0], T = tmpdir(), r = spawnSync('python3', ['-I', '-c', EXTRACT, file, T], { encoding: 'utf8' }); if (r.status) die(r.stderr); const at = opt('at', '.5,2.5,6').split(',').map(Number), pics = [], W = +opt('w', 1024);
  const srv = http.createServer((q, s) => { s.setHeader('content-type', 'text/html; charset=utf-8'); const m = q.url.match(/^\/(m\d+)\.html/); s.end(m ? onMac(fs.readFileSync(path.join(T, m[1] + '.html'), 'utf8')) : ''); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
  const B = await browser(W, Math.ceil(W * 9 / 16) + 40);
  try { for (const k of String(args[1]).split(',').map(Number)) {
    await B.page.goto(`http://127.0.0.1:${srv.address().port}/m${k}.html?res=${opt('res', '.5')}`); const t0 = Date.now(); if (opt('now', '')) { await B.page.waitForFunction(() => window.__boot && window.__boot.state, null, { polling: 5 }); await B.page.evaluate(() => window.__vis('visible')); await B.page.waitForFunction(() => window.__stage && window.__stage.S.active, null, { polling: 5 }); console.log(`  page ${k}, seen from its birth on: moves ${Date.now() - t0} ms after the start (ready ${await B.page.evaluate(() => Math.round(window.__stage.stat.ready))})`); } await B.page.waitForFunction(() => window.__boot && window.__boot.isReady, null, { timeout: +opt('ready', 120000), polling: 100 }).catch(() => console.log(`  page ${k} did not get ready`)); console.log(`  page ${k} ready after ${((Date.now() - t0) / 1000).toFixed(1)} s`);
    if (+opt('rest', 0)) { await new Promise(r => setTimeout(r, opt('rest', 0) * 1000)); console.log('  still hidden: ' + await B.page.evaluate(() => { const s = window.__stage, x = s.info ? s.info() : {}; return JSON.stringify({ steps: s.stat && s.stat.steps, ahead: s.stat && s.stat.ahead, others: x.others, made: window.__world && window.__world.made }); })); }
    await B.page.evaluate(() => window.__vis('visible')); const t1 = Date.now(); for (const s of at) { await new Promise(r => setTimeout(r, Math.max(0, s * 1000 - (Date.now() - t1)))); const f = path.join(T, `${k}-${s}.png`); await B.page.screenshot({ path: f }); pics.push({ f, label: `${k}  ${s} s (${((Date.now() - t1) / 1000).toFixed(1)})` }); }
  } console.log([...new Set(B.errs)].slice(0, 8).join('\n')); return sheet(pics, args[2], +opt('cols', at.length), +opt('cell', W)); } finally { await B.close(); srv.close(); }
}
/** the still of slide k in the size of the simulated Mac show */
const still = (k, T) => { const f = path.join(T, `still${k}.png`); if (!fs.existsSync(f)) { const r = spawnSync('python3', ['-c', `import sys\nfrom PIL import Image\nImage.open(sys.argv[1]).convert('RGB').resize((960, 540), Image.LANCZOS).save(sys.argv[2])`, path.join(OUT, 'posters', k + '.jpg'), f], { encoding: 'utf8' }); if (r.status) die(r.stderr); } return f; };
/** lost web|one|mac [1,2,..] out.jpg : the graphics card is taken away from a page, in the ways in which that may happen: at rest, in the middle of a turn, twice in a row, while the page gets ready, while nobody sees it; by itself
 * (WEBGL_lose_context, with and without giving it back) and for the whole browser (its graphics process is ended). The page has to come back by itself and to look as it did before */
async function lost() {
  FLAGS.push('--disable-gpu-process-crash-limit', '--disable-domain-blocking-for-3d-apis'); const [how, list, out] = args, N = cfg().pages.length, pages = (list || Array.from({ length: N }, (_, i) => i + 1).join()).split(',').map(Number), T = tmpdir(), pics = [], pairs = []; let bad = 0; const fail = (...m) => { bad++; console.log('  FAIL', ...m); }, wait = ms => new Promise(r => setTimeout(r, ms));
  const file = m => how === 'mac' ? onMac(fs.readFileSync(path.join(OUT, `b${m}.html`), 'utf8')) : fs.readFileSync(how === 'one' ? path.join(OUT, 'one.html') : path.join(DIR, 'index.html'), 'utf8'), srv = http.createServer((q, s) => { s.setHeader('content-type', 'text/html; charset=utf-8'); const m = q.url.match(/^\/m(\d+)\.html/); s.end(m ? file(+m[1]) : ''); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
  const W = how === 'mac' ? 1024 : 960, H = W * 9 / 16, B = await browser(W, how === 'mac' ? H + 40 : H), P = B.page, port = srv.address().port, bro = await B.b.newBrowserCDPSession(), size = n => P.setViewportSize({ width: W, height: H + (n - 1) * STEP });
  const info = () => P.evaluate(() => { const s = window.__stage, b = window.__boot; return { ...s.info(), covered: b.covered(), state: b.state ? b.state() : '', isReady: b.isReady, steps: s.stat.steps_, settled: s.S.settled, r: window.__world ? +window.__world.rel(s.S).toFixed(1) : 0 }; });
  /** take it away. kind: 'lose' | 'lend' (it is given back a little later) | 'kill' (the process that draws for the whole browser) */
  const take = async kind => { if (kind === 'kill') await bro.send('Browser.crashGpuProcess').catch(e => console.log('  ' + e)); else await P.evaluate(back => { const x = window.__world.gl.getExtension('WEBGL_lose_context'); x.loseContext(); if (back) setTimeout(() => x.restoreContext(), 80); }, kind === 'lend'); };
  const there = (n, what, ms = 60000) => P.waitForFunction(n => { const s = window.__stage, i = s.info(); return (i.back || []).length >= n && !s.down(); }, n, { timeout: ms, polling: 30 }).then(() => true, async () => { fail(what + ': does not come back', JSON.stringify(await info())); return false; });
  const seen = (what, ms = 60000) => P.waitForFunction(() => window.__stage.S.active && window.__boot.covered() < 0, null, { timeout: ms, polling: 30 }).then(() => true, async () => { fail(what + ': no living picture', JSON.stringify(await info())); return false; });
  const grab = async (name, clip = { x: 0, y: 0, width: W, height: H }) => { const f = path.join(T, name + '.png'); await P.screenshot({ path: f, clip }); return f; }, still = async (n, name) => { await P.evaluate(n => window.__stage.seek({ scene: n }), n); await wait(80); const f = await grab(name); await P.evaluate(() => window.__stage.resume()); return f; };
  const counts = () => P.evaluate(() => (window.__stage.info().back || []).length), rest = n => P.waitForFunction(n => window.__stage.S.scene === n && window.__stage.S.settled, n, { timeout: 120000, polling: 60 }), ms = [];
  const slow = i => { const l = i.back[i.back.length - 1]; if (l > 4000) console.log('    slow: ' + (i.steps || []).join(', ')); return l; };
  /** at rest: before and after have to be the same picture */
  const quiet = async (n, kind) => { const a = await still(n, `${n}-${kind}-a`), k = await counts(); await wait(150); await take(kind); await wait(30); const c = await info(); if (c.covered !== n && !(c.back || []).length) fail(`page ${n} (${kind}): the still does not stand there`, JSON.stringify(c)); if (!await there(k + 1, `page ${n} at rest (${kind})`) || !await seen(`page ${n} at rest (${kind})`)) return; const i = await info(); ms.push([n, kind, slow(i)]); if (i.scene !== n || !i.settled) fail(`page ${n} (${kind}): stands somewhere else`, JSON.stringify(i)); await wait(400); if (out) pics.push({ f: await grab(`${n}-${kind}-l`), label: `${n} ${kind}: alive again, r ${i.r}` }); pairs.push([`page ${n} ${kind}`, a, await still(n, `${n}-${kind}-b`)]); };
  const turnTo = n => how === 'one' ? size(n) : P.evaluate(n => window.__stage.go(n), n);
  try {
    if (how === 'mac') for (const n of pages) {
      const url = `http://127.0.0.1:${port}/m${n}.html?res=.5`, vis = v => P.evaluate(v => window.__vis(v ? 'visible' : 'hidden'), v), ready = () => P.waitForFunction(() => window.__boot && window.__boot.isReady && window.__stage && !window.__stage.down(), null, { timeout: 120000, polling: 40 }), kind = n % 3 === 0 ? 'kill' : n % 3 === 1 ? 'lose' : 'lend';
      // while it gets ready, unseen; and once more when it is ready; then it is called
      await P.goto(url); await P.waitForFunction(() => window.__world && window.__stage && window.__world.T.names.filter(window.__world.T.has).length > 4, null, { timeout: 120000, polling: 10 }); await take(kind); await there(1, `page ${n} while it gets ready (${kind})`); await ready(); let i = await info(); if (n > 1 && i.covered !== n - 1 && i.state !== 'show') fail(`page ${n} waits with picture ${i.covered}`, JSON.stringify(i));
      await take('lose'); await there(2, `page ${n}, unseen`); await ready(); await vis(true); if (!await seen(`page ${n} called`)) continue; i = await info(); if (n > 1 && (i.from !== n - 1 || i.scene !== n)) fail(`page ${n} does not come out of page ${n - 1}`, JSON.stringify(i));
      // in the middle of its turn
      let k = await counts(); await P.waitForFunction(() => window.__stage.S.t > .8, null, { polling: 20 }); await take(kind); if (await there(k + 1, `page ${n} in its turn (${kind})`) && await seen(`page ${n} in its turn (${kind})`)) { i = await info(); ms.push([n, 'turn ' + kind, slow(i)]); if (!i.settled && n !== 13) fail(`page ${n} goes on in the middle of its turn`, JSON.stringify(i)); }
      await quiet(n, kind);
      // unseen after it has been seen: it waits until it is called, and comes out of the page before again
      if (n > 1) { await vis(false); await wait(200); k = await counts(); await take(kind); await wait(1500); if (await counts() > k) fail(`page ${n} works although nobody wants to see it`); await vis(true); if (await there(k + 1, `page ${n}, called again (${kind})`) && await seen(`page ${n}, called again (${kind})`)) { i = await info(); ms.push([n, 'called again', slow(i)]); } if (out) { await wait(300); pics.push({ f: await grab(`${n}-again`), label: `${n} called again, r ${(await info()).r}` }); } }
      console.log(`  page ${n}: ${ms.filter(x => x[0] === n).map(x => x[1] + ' ' + x[2] + ' ms').join(', ')}`);
    } else {
      if (how === 'one') await size(pages[0]); await P.goto(how === 'one' ? `http://127.0.0.1:${port}/m0.html?res=.5` : `file://${path.join(DIR, 'index.html')}?res=.5#${pages[0]}`); await P.waitForFunction(() => window.__world && window.__stage, null, { timeout: 120000, polling: 10 }); await take('lose'); await there(1, 'while it gets ready'); await seen('while it gets ready'); { const i = await info(); if (i.scene !== pages[0] || pages[0] === 1 && !i.intro) fail('does not begin where it should', JSON.stringify(i)); }
      for (const [q, n] of pages.entries()) { const kind = ['lose', 'lend', 'kill'][q % 3]; await rest(n); await quiet(n, kind); if (q % 4 === 1) { const k = await counts(); await take('lose'); await wait(700); await P.evaluate(() => { const g = window.__world.gl; if (!g.isContextLost()) g.getExtension('WEBGL_lose_context').loseContext(); }); await wait(300); await P.waitForFunction(() => !window.__stage.down() && window.__boot.covered() < 0, null, { timeout: 60000, polling: 40 }).catch(() => fail(`page ${n}: lost twice in a row`)); void k; }
        const m = pages[q + 1]; if (!m) break; const k = await counts(); await turnTo(m); await P.waitForFunction(m => window.__stage.S.scene === m && window.__stage.S.t > .7, m, { polling: 20 }); const w = ['kill', 'lose', 'lend'][q % 3]; await take(w); if (await there(k + 1, `${n}>${m} (${w})`) && await seen(`${n}>${m} (${w})`)) { const i = await info(); ms.push([m, `turn ${w}`, slow(i)]); if (i.scene !== m) fail(`${n}>${m}: stands somewhere else`, JSON.stringify(i)); }
        if (q % 5 === 2 && pages[q + 2]) { const z = await counts(); await take('lose'); await wait(10); await turnTo(n); await wait(120); { const i = await info(); if (i.scene !== n || i.covered >= 0 && i.covered !== n) fail(`a key while there is no card: ${JSON.stringify(i)}`); } await there(z + 1, 'after a key'); await seen('after a key'); await turnTo(m); await rest(m); }
        console.log(`  ${n} > ${m}: ${ms.filter(x => x[0] === n || x[0] === m && /turn/.test(x[1])).map(x => x[1] + ' ' + x[2] + ' ms').join(', ')}`); }
    }
    const d = pairs.length ? diff(pairs.map(p => [p[1], p[2]])) : []; pairs.forEach(([k], i) => { if (d[i][0] > .6) fail(`${k}: not the picture that was there before (${JSON.stringify(d[i])})`); }); console.log('  before and after, % of the points that differ: ' + pairs.map(([k], i) => k.replace('page ', '') + ' ' + d[i][0].toFixed(2)).join(', '));
    const e = [...new Set(B.errs)].filter(x => !/GPU stall|ReadPixels|CONTEXT_LOST|context lost|restoration not allowed/i.test(x)); if (e.length) fail('errors:\n' + e.slice(0, 8).join('\n')); if (out && pics.length) sheet(pics, out, +opt('cols', 4), +opt('cell', 480));
  } finally { await B.close(); srv.close(); fs.rmSync(T, { recursive: true, force: true }); }
  console.log(bad ? `THE CARD TAKEN AWAY: ${bad} problem(s)` : `THE CARD TAKEN AWAY (${how}): every page came back, usual ${ms.map(x => x[2]).sort((a, b) => a - b)[ms.length >> 1]} ms, longest ${Math.max(...ms.map(x => x[2]))} ms`); if (bad) process.exitCode = 1;
}
async function clip() {
  const out = args[0] || die('which file?'), fps = +opt('fps', 24), w = +opt('w', 960), what = opt('what', 'intro'), B = await browser(w, Math.round(w * 9 / 16)), T = tmpdir();
  try {
    const inf = await openWeb(B, +opt('res', 1)), D = await durs(B); let n = 0, time = 100; const hold = +opt('hold', 1);
    const run = async (q, dur) => { for (let t = 0; t < dur; t += 1 / fps) { await seek(B, { ...q, t, time }); await B.page.screenshot({ path: path.join(T, `v${String(n++).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92 }); } time += dur; };
    if (what === 'intro' || what === 'all') await run({ scene: 1, intro: true }, inf.introDur + hold);
    if (what === 'all') for (let a = 1; a < inf.total; a++) await run({ scene: a + 1, from: a }, D[`${a}>${a + 1}`] + hold); else for (const m of what.matchAll(/(\d+)-(\d+)/g)) await run({ scene: +m[2], from: +m[1] }, D[`${m[1]}>${m[2]}`] + hold); // --what 7-8,8-9: only these page turns
    const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(T, 'v%05d.jpg'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', opt('crf', '23'), '-preset', 'slow', '-movflags', '+faststart', out], { encoding: 'utf8' }); if (r.status) die(r.stderr); console.log(`wrote ${out}: ${n} pictures, ${(fs.statSync(out).size / 1048576).toFixed(1)} MB`);
  } finally { await B.close(); fs.rmSync(T, { recursive: true, force: true }); }
}
/* ---------- the whole show as one film ----------
 * Nothing is recorded while it runs. The clock of the page is set on by one picture (stage.js: pass), the page waits until the films in it have come to exactly this picture and draws, a photograph is taken.
 * The sound is made by the page's own sound.js, which goes through the same times: what it plays is laid into an OfflineAudioContext. */
/** when a page is called, when it has arrived and when it is left, in seconds of the film. A page stays until all its scenes have been seen once; its circle is touched once */
const PLAN = lead => {
  const s = window.__stage, W = window.__world, N = s.total, out = []; let t = lead;
  for (let n = 1; n <= N; n++) { const way = n === 1 ? s.introDur - W.tail(1) : s.durOf(n - 1, n) - W.tail(n), stay = n === 1 ? Math.max(5, W.tail(1)) : n === N ? W.tail(n) + 2 : W.stay(n), k = W.tapOf(n); out.push({ n, go: t, at: t + way, end: t + way + stay, tap: k && { ...k, t: t + way + stay * .55 } }); t += way + stay; } return out;
};
/** window.__movie: goes to second t of the film, past everything that happens on the way */
const DRIVE = ([plan, lead]) => {
  const s = window.__stage, S = s.S, ease = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); }, finger = document.createElement('div'); finger.style.cssText = 'position:absolute;left:0;top:0;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;border:2px solid rgba(255,255,255,.95);background:rgba(255,255,255,.2);box-shadow:0 0 16px rgba(0,0,0,.45);opacity:0;z-index:99;box-sizing:border-box';
  document.getElementById('stage').appendChild(finger); document.getElementById('foot').style.visibility = 'hidden';
  const on = async (t, n, M) => { if (M.t < lead) { const d = Math.min(t, lead) - M.t; S.time += d; M.t += d; } await s.pass(Math.max(0, t - M.t), n, false); M.t = t; };
  const M = window.__movie = { t: 0, async begin() { M.t = 0; await s.seek({ scene: 1, intro: true, t: 0, time: 100 - s.introDur }); },
    async to(t, look, heard) {
      for (const p of plan) { if (p.n > 1 && p.go > M.t && p.go <= t) { await on(p.go, 0, M); await on(p.go, p.n, M); } if (p.tap && p.tap.t > M.t && p.tap.t <= t) { await on(p.tap.t, 0, M); S.user.taps = [[...p.tap.at, S.time, p.n]]; if (heard) heard(p.tap.sound); } }
      await on(t, 0, M); const k = ease((t - lead) / 4); S.px = k * .5 * Math.sin(t * .42); S.py = k * .4 * Math.sin(t * .31); S.x = S.y = -999; finger.style.opacity = 0;
      for (const { tap: q } of plan) if (q && Math.abs(t - q.t) < .75) { const u = t - q.t; [S.x, S.y] = q.at; finger.style.opacity = ease((u + .75) / .4) * (1 - ease((u - .12) / .5)); finger.style.transform = `translate(${q.at[0]}px,${q.at[1]}px) scale(${u < 0 ? 1.5 - .5 * ease((u + .75) / .6) - .2 * ease((u + .1) / .1) : .8 + 1.1 * ease(u / .55)})`; }
      if (look) await s.pass(0);
    } };
  return M.begin();
};
/** put in place of AudioContext before the page is read: its clock is that of the film */
const MIX = () => { const X = window.__mix = { t: 0, secs: 1, off: null }; window.AudioContext = window.webkitAudioContext = function () { const o = X.off = new OfflineAudioContext(2, Math.ceil(X.secs * 48000), 48000); return { get currentTime() { return X.t; }, state: 'running', destination: o.destination, createGain: () => o.createGain(), createBufferSource: () => o.createBufferSource(), decodeAudioData: b => o.decodeAudioData(b), resume: async () => 0, suspend: async () => 0 }; }; };
const LISTEN = async ([lead, secs]) => {
  const N = window.__sound, S = window.__stage.S, M = window.__movie, L = Object.create(S, { still: { value: false }, active: { value: true } }), X = window.__mix, now = performance.now; X.secs = secs; await N.ready(1); performance.now = () => 1e6 + X.t * 1000;
  try { for (let t = 0; t < secs; t += 1 / 60) { const n = S.scene; await M.to(t, false, k => { X.t = M.t; N.hit(k); }); X.t = t; if (S.scene !== n) await N.ready(S.scene); if (t >= lead) N.update(L); } } finally { performance.now = now; } X.buf = X.off ? await X.off.startRendering() : null; return X.buf ? X.buf.length : 0;
};
const HEARD = ([a, n]) => { const b = window.__mix.buf, l = b.getChannelData(0), r = b.getChannelData(1), m = Math.min(n, b.length - a), o = new Int16Array(m * 2), v = x => Math.round(Math.max(-1, Math.min(1, x)) * 32767); for (let i = 0; i < m; i++) { o[i * 2] = v(l[a + i]); o[i * 2 + 1] = v(r[a + i]); } const u = new Uint8Array(o.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
async function movie() {
  const out = path.resolve(args[0] || die('which file?')), fps = +opt('fps', 30), w = +opt('w', 1280), h = Math.round(w * 9 / 32) * 2, F = path.join(OUT, 'movie'), LEAD = .6, note = path.join(F, 'of.json'), wav = path.join(F, 'sound.wav'); soft = true; fs.mkdirSync(F, { recursive: true });
  // the deck as it is now is put aside: what changes while the film is being made comes into the next film (--keep: go on with the one that was put aside)
  const page = path.join(F, 'deck.html'); if (!rest.includes('--keep') || !fs.existsSync(page)) { await build(true); fs.copyFileSync(path.join(DIR, 'index.html'), page); }
  const id = JSON.stringify({ deck: crypto.createHash('sha256').update(fs.readFileSync(page)).digest('hex').slice(0, 16), fps, w }); let S0 = {}, plan = null, falls = 0; try { S0 = JSON.parse(fs.readFileSync(note, 'utf8')); } catch { }
  /** a browser for a while; if it falls (this machine may be short of memory) the work goes on in a new one */
  const leg = async (before, work) => { for (;;) { let B = null; try { B = await browser(w, h); if (before) await B.page.addInitScript(before); await openWeb(B, w / 1280, page); plan = await B.page.evaluate(PLAN, LEAD); await B.page.evaluate(DRIVE, [plan, LEAD]); return await work(B); } catch (e) { if (++falls > 20 || /SyntaxError|ReferenceError|TypeError|draw failed|init failed/.test(e)) throw e; console.log('the browser fell, once more: ' + String(e.message || e).split('\n')[0].slice(0, 120)); } finally { if (B) await B.close().catch(() => 0); } } };
  const sound = async () => leg(MIX, async B => {
    const secs = plan[plan.length - 1].end, len = await B.page.evaluate(LISTEN, [LEAD, secs]), pcm = []; for (let a = 0; a < len; a += 480000) pcm.push(Buffer.from(await B.page.evaluate(HEARD, [a, 480000]), 'base64')); const d = Buffer.concat(pcm), H = Buffer.alloc(44);
    H.write('RIFF', 0); H.writeUInt32LE(36 + d.length, 4); H.write('WAVEfmt ', 8); H.writeUInt32LE(16, 16); H.writeUInt16LE(1, 20); H.writeUInt16LE(2, 22); H.writeUInt32LE(48000, 24); H.writeUInt32LE(192000, 28); H.writeUInt16LE(4, 32); H.writeUInt16LE(16, 34); H.write('data', 36); H.writeUInt32LE(d.length, 40); fs.writeFileSync(wav, Buffer.concat([H, d])); return plan;
  });
  const t00 = Date.now(); if (S0.id !== id || !fs.existsSync(wav)) { S0 = { id, since: Date.now(), plan: await sound() }; fs.writeFileSync(note, JSON.stringify(S0)); } plan = S0.plan; // the same deck, the same size: what is there is still good
  const secs = plan[plan.length - 1].end, from = +opt('from', 0), to = Math.min(secs, +opt('to', secs)), i0 = Math.round(from * fps), i1 = Math.round(to * fps), name = i => path.join(F, String(i).padStart(5, '0') + '.jpg'), have = i => { try { return fs.statSync(name(i)).mtimeMs >= S0.since; } catch { return false; } };
  const some = opt('at'), want = some ? some.split(',').map(t => Math.round(+t * fps)) : Array.from({ length: i1 - i0 }, (_, k) => i0 + k);
  console.log(`the film: ${secs.toFixed(1)} s; pages at ${plan.map(p => p.n + ' ' + p.go.toFixed(1)).join(', ')}`); let made = 0; const t1 = Date.now(), took = [0, 0];
  for (let i; (i = want.findIndex(k => !have(k))) >= 0;) await leg(() => { delete window.AudioContext; delete window.webkitAudioContext; }, async B => {
    const c = await B.ctx.newCDPSession(B.page); // not too long: others wait for the browser too
    for (let q = i, n = 0; q < want.length && n < 300; q++) { const k = want[q]; if (have(k)) continue; const a0 = Date.now(); await B.page.evaluate(t => window.__movie.to(t, true), k / fps); const a1 = Date.now(); const bad = await B.page.evaluate(() => window.__stage.info().failed); if (bad) throw new Error('draw failed: ' + bad); const { data } = await c.send('Page.captureScreenshot', { format: 'jpeg', quality: 95 }); fs.writeFileSync(name(k) + '.part', Buffer.from(data, 'base64')); fs.renameSync(name(k) + '.part', name(k)); n++; made++; took[0] += a1 - a0; took[1] += Date.now() - a1; }
    console.log(`  ${want.filter(have).length} of ${want.length} pictures, ${((Date.now() - t1) / 1000 / Math.max(1, made)).toFixed(2)} s each (drawn ${(took[0] / 1000 / Math.max(1, made)).toFixed(2)}, photographed ${(took[1] / 1000 / Math.max(1, made)).toFixed(2)})`);
  });
  if (some) return sheet(want.map(k => ({ f: name(k), label: (k / fps).toFixed(2) + ' s' })), out, +opt('cols', 4), +opt('cell', 480));
  for (let crf = +opt('crf', 22), mb; ; crf += Math.max(1, Math.ceil(4 * Math.log2(mb / +opt('mb', 60))))) {
    const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-start_number', String(i0), '-i', path.join(F, '%05d.jpg'), '-ss', String(from), '-i', wav, '-frames:v', String(i1 - i0), '-t', String((i1 - i0) / fps), '-vf', 'scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', String(crf), '-g', String(fps * 2), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], { encoding: 'utf8' });
    if (r.status) die(r.stderr); mb = fs.statSync(out).size / 1048576; console.log(`wrote ${out}: ${((i1 - i0) / fps).toFixed(1)} s, ${w}x${h}, ${mb.toFixed(1)} MB (crf ${crf}); ${made} new pictures in ${((Date.now() - t00) / 1000).toFixed(0)} s`); if (mb <= +opt('mb', 60) || crf > 34) break;
  }
}
function create() {
  if (fs.existsSync(path.join(DIR, 'deck.json'))) die('there is a deck already'); fs.mkdirSync(SRC, { recursive: true });
  fs.copyFileSync(path.join(HERE, 'kit', 'stage.js'), path.join(SRC, 'stage.js'));
  for (const f of ['deck.json', 'src/index.html', 'src/style.css', 'src/main.js']) fs.copyFileSync(path.join(HERE, 'kit', 'blank', f), path.join(DIR, f)); console.log('new deck in', DIR);
}
const known = () => build(true);
const C = { new: create, build: () => build(false), hosted: () => build(false, true), wrap, maclook, lost, stills: () => pack(true), shot, touch, film, check, cost, pack: () => pack(false), clip, movie, notes: () => notes(cfg().pages.length).forEach((t, i) => console.log(`---------- ${i + 1}\n${t}\n`)), show: () => { const c = cfg(), a = [path.join(DIR, (c.file || path.basename(DIR)) + '.pptm'), c.pages.length]; return opt('only') === 'mac' ? showMac(...a) : opt('only') === 'windows' ? show(...a) : show(...a).then(() => showMac(...a)); } };
if (!C[cmd]) die('unknown command ' + cmd); await C[cmd]();
