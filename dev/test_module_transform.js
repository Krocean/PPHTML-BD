// assets/js/modules.js run with Node.js alone: the modules of each case are loaded the way PowerPoint for Mac has them loaded, by a page
// whose browser does not take the import map. dev/test_prep.py runs this when node is there.
//   node dev/test_module_transform.js
'use strict';
const fs = require('fs'), path = require('path');
const text = fs.readFileSync(path.join(__dirname, '../assets/js/modules.js'), 'utf8');

function page(files) {
  const window = { Map, Set }, documentElement = { append: (s) => new Function('window', s.textContent)(window) };
  const document = { readyState: 'complete', baseURI: 'https://page.test/deck/', querySelectorAll: () => [], createElement: () => ({ remove() {} }), documentElement };
  window.__ihMap = Object.fromEntries(Object.entries(files).map(([name, code]) => [name, `data:${/json$/.test(name) ? 'application/json' : 'text/javascript'};charset=utf-8;base64,${Buffer.from(code).toString('base64')}`]));
  new Function('window', 'document', 'MutationObserver', text)(window, document, class { observe() {} });
  return window;
}
const run = (files, entry) => page(files).__ihImport(entry);

const cases = [];
function check(name, files, expect) { cases.push({ name, files, expect }); }

check('named exports of every kind', {
  'a.js': [
    'export const one = 1, two = 2;',
    'export let three = 3',
    'export var four = 4;',
    'export function five() { return 5; }',
    'export async function six() { return 6; }',
    'export function* seven() { yield 7; }',
    'export class Eight { get v() { return 8; } }',
    'const nine = 9, ten = 10;',
    'export { nine, ten as TEN };',
  ].join('\n'),
}, async (ns) => {
  const got = [ns.one, ns.two, ns.three, ns.four, ns.five(), await ns.six(), ns.seven().next().value, new ns.Eight().v, ns.nine, ns.TEN];
  return got.join(',') === '1,2,3,4,5,6,7,8,9,10' && Object.keys(ns).length === 10;
});

check('default exports', {
  'a.js': 'import b from "b.js"; import c from "c.js"; import d from "d.js"; import e from "e.js"; import f from "f.js";\nexport default [b(), new c().n, d, e(), f.k].join("/");',
  'b.js': 'export default function named() { return "b" + (typeof named); }',
  'c.js': 'class Base { get n() { return "c"; } }\nexport default class extends Base {}',
  'd.js': 'const v = "d";\nexport { v as default };',
  'e.js': 'export default () => "e";',
  'f.js': 'export default { k: "f" };',
}, (ns) => ns.default === 'bfunction/c/d/e/f');

check('every form of import', {
  'a.js': [
    'import def, { x, y as why } from "b.js";',
    'import * as all from "b.js";',
    'import def2, * as all2 from "b.js";',
    'import "c.js";',
    'import{x as mini}from"b.js";import*as m2 from"b.js";',
    'export const out = [def, x, why, all.x, all.default, def2, all2.y, globalThis.__sideC, mini, m2.y].join(",");',
  ].join('\n'),
  'b.js': 'export const x = "x", y = "y"; export default "def";',
  'c.js': 'globalThis.__sideC = "side";',
}, (ns) => ns.out === 'def,x,y,x,def,def,y,side,x,y');

check('exports that come from another module', {
  'a.js': 'export { x, y as z } from "b.js";\nexport * from "c.js";\nexport * as ns from "c.js";\nexport { default } from "b.js";\nexport { default as cDef } from "c.js";',
  'b.js': 'export const x = 1, y = 2; export default "bd";',
  'c.js': 'export const p = 3; export function q() { return 4; } export default "cd";',
}, (ns) => [ns.x, ns.z, ns.p, ns.q(), ns.ns.p, ns.default, ns.cDef].join(',') === '1,2,3,4,3,bd,cd' && !('y' in ns));

check('declarations over several lines, without semicolons, with patterns', {
  'a.js': [
    'export const { a, b: { c }, d = 4, ...rest } = { a: 1, b: { c: 3 }, e: 5 }',
    'export const [f, , g = 7] = [6]',
    'export const h = [1, 2]',
    '  .map((v) => v * 2)',
    '  .join("-"), i = `x${ { k: "}" }.k }y`',
    'export let j = 1 +',
    '  2',
    'const hidden = 99',
    'export const fn = (p = { q: 1 }) => {',
    '  const inner = p.q',
    '  return inner',
    '}',
    'export var k = hidden',
  ].join('\n'),
}, (ns) => [ns.a, ns.c, ns.d, ns.rest.e, ns.f, ns.g, ns.h, ns.i, ns.j, ns.fn(), ns.k].join(',') === '1,3,4,5,6,7,2-4,x}y,3,1,99'
  && !('hidden' in ns) && !('inner' in ns) && !('b' in ns));

check('the words import and export where they are not statements', {
  'a.js': [
    'const s = "export const fake = 1; import x from \'nowhere\'";',
    "const t = 'export default 0';",
    'const u = `export { s } ${ "import" } ${ `nested ${ 1 + 1 } export` }`;',
    '// export const comment = 1',
    '/* import y from "nowhere" */',
    'const re = /export\\s+"[^"]*"\\/{/g, half = 8 / 2 / 2;',
    'const o = { import: 1, export: 2 };',
    'const sum = o.import + o.export;',
    'let n = 4; n++ / 2; const div = n / 5 /1;',
    'if (n) /x/.test("x");',
    'function inner() { return { export: 5 }.export; }',
    'export const out = [s.length, t, u, re.test("export  \\"a\\"/{"), half, sum, div, inner()].join("|");',
  ].join('\n'),
}, (ns) => ns.out === '46|export default 0|export { s } import nested 2 export|true|2|3|1|5' && Object.keys(ns).join() === 'out');

check('import.meta, await at the top, a module that is imported twice', {
  'a.js': 'import { n } from "b.js"; import { m } from "c.js";\nconst late = await new Promise((r) => setTimeout(() => r("late"), 5));\nexport const out = [n, m, late, import.meta.url, `${ import.meta.url.length > 5 }`].join(",");',
  'b.js': 'import { count } from "shared.js"; export const n = count();',
  'c.js': 'import { count } from "shared.js"; export const m = count();',
  'shared.js': 'let c = 0; export function count() { return ++c; }',
}, (ns) => ns.out === '1,2,late,https://page.test/deck/a.js,true');

check('a value that changes later is seen through the namespace', {
  'a.js': 'import * as b from "b.js"; b.bump(); b.bump(); export const out = b.value;',
  'b.js': 'export let value = 0; export function bump() { value++; }',
}, (ns) => ns.out === 2);

check('minified text', {
  'a.js': 'import{a as e,b as t}from"b.js";import r from"b.js";const n=e+t,o=()=>r(n);export{o as run,n as sum};export default class{static v=o()}',
  'b.js': 'const a=1,b=2;export{a,b};export default function(e){return e*10}',
}, (ns) => ns.run() === 30 && ns.sum === 3 && ns.default.v === 30);

check('comments inside import and export statements', {
  'a.js': [
    'import {',
    '  x, // the x',
    '  y, /* the y */',
    '} from "b.js";',
    'import d /* the default */ from "b.js";',
    'const one = 1, two = 2, o = { p: 3, q: 4 };',
    'export {',
    '  one, // first',
    '  two as zwei, /* second */',
    '};',
    'export const {',
    '  p, // third',
    '  q,',
    '} = o;',
    'export /* note */ const r = x + y + d;',
    'export /*@__NO_SIDE_EFFECTS__*/ function s() { return 6; }',
  ].join('\n'),
  'b.js': 'export const x = 10, y = 20;\nexport default 30;',
}, (ns) => [ns.one, ns.zwei, ns.p, ns.q, ns.r, ns.s()].join(',') === '1,2,3,4,60,6' && Object.keys(ns).length === 6);

check('two files that import each other, with const and class', {
  'a.js': 'import { render, Box } from "ui.js";\nexport const state = { n: 1 };\nexport class Base { kind() { return "base"; } }\nexport function tick() { state.n++; return render() + new Box().kind(); }',
  'ui.js': 'import { state, Base } from "a.js";\nexport function render() { return "n" + state.n; }\nexport class Box { kind() { return new Base().kind(); } }',
}, (ns) => ns.tick() === 'n2base');

check('a regular expression after the bracket of for and if, a property named like a keyword', {
  'a.js': [
    'let n = 0;',
    'for (const e of ["(a", "b"]) /^[(]/.test(e) && n++;',
    'if (n) /["\'`]/.test("x") || n++;',
    'const box = { else: 8, in: 4 }, e = 2;',
    'const half = { v: box.else/e, w: [1] };',
    'export const count = n, v = half.v;',
    'export let a = box.in',
    'const g = 1, h = 2',
  ].join('\n'),
}, (ns) => ns.count === 2 && ns.v === 4 && ns.a === 4 && Object.keys(ns).join() === 'count,v,a');

check('a default function or class without a name stays a declaration', {
  'a.js': 'import f from "b.js"; import C from "c.js";\nexport default [f(), new C().k, typeof f, typeof C].join("/");',
  'b.js': 'export default function () { return 1 }\n(function () { globalThis.__ihSeenB = true; })()',
  'c.js': 'export default class { get k() { return 2; } }\n[1].map(function (v) { return v; });',
}, (ns) => ns.default === '1/2/function/function');

check('a text in quotes that goes on over a line end of two characters', {
  'a.js': 'const t = "<ul>\\\r\n  <li>(one</li>\\\r\n</ul>";\r\nexport const n = t.length;',
}, (ns) => ns.n > 10);

check('a name that changes later is seen by who imported it', {
  'a.js': 'import { value, bump, late as l } from "b.js"; import { again } from "c.js"; bump(); bump(); const first = value; bump(); export const out = [first, value, again, l].join(); export const now = () => value;',
  'b.js': 'export let value = 0; let late; export { late }; export function bump() { value++; late = "l" + value; }',
  'c.js': 'export { value as again } from "b.js";',
}, (ns) => ns.out === '2,3,3,l3' && ns.now() === 3);

check('two files that import each other use a value of the other while they load', {
  'a.js': 'import { b } from "b.js"; export function early() { return "e"; } export const a = "a" + b;',
  'b.js': 'import { early, a } from "a.js"; export const b = early(); export const later = () => a;',
}, (ns) => ns.a === 'ae');

check('no semicolons after braces, a number that ends with a dot, two stars of the same name', {
  'a.js': 'export const o = { x: 1 }\nexport const f = () => { return 1 }\nexport let g = 1./2, h = 1./4\nexport * from "b.js"\nexport function* gen() { yield 1 }\nfoo\nvar foo, bar',
  'b.js': 'export const g = "no", z = "z"',
}, (ns) => ns.o.x === 1 && ns.f() === 1 && ns.g === .5 && ns.h === .25 && ns.z === 'z' && Object.keys(ns).sort().join() === 'f,g,gen,h,o,z');

check('a file of data', { 'a.js': 'import d from "d.json" with { type: "json" }; export const k = d.k;', 'd.json': '{"k":"한글"}' }, (ns) => ns.k === '한글');

check('what a module uses is listed', { 'a.js': 'export const x = 1;' }, () => {
  const t = page({}).__ihModule('import a from "ih-file/0/a.js";\nimport("ih-file/1/b.js");\nexport * from "ih-file/2/c.js";\nconst s = "import z from \\"ih-file/9/z.js\\"";');
  return t.uses.join() === 'ih-file/0/a.js,ih-file/2/c.js' && t.body.includes('import("ih-file/1/b.js")');
});

(async () => {
  let failed = 0;
  for (const c of cases) {
    let ok = false, why = '';
    try { ok = await c.expect(await run(c.files, 'a.js')); } catch (e) { why = String(e && e.stack || e).split('\n').slice(0, 3).join(' | '); }
    if (!ok) {
      failed++;
      console.log('FAIL ' + c.name + (why ? ': ' + why : ''));
      try { const ns = await run(c.files, 'a.js'); console.log('  got: ' + JSON.stringify(Object.fromEntries(Object.keys(ns).map((k) => [k, typeof ns[k] === 'function' ? 'fn' : ns[k]])))); } catch (e) {}
    }
  }
  console.log(cases.length + ' module cases, ' + failed + ' failed');
  process.exit(failed ? 1 : 0);
})();
