// p12-strokes.mjs : 12장 손글씨의 획마다 시작과 끝(초, r 기준). node p12-strokes.mjs [나갈 파일.json]
import { writeFileSync } from 'fs';
const { strokes, PEN } = await import('../deck/src/pages/p12.js'), { all, long } = strokes(), T = x => +(PEN[0] + Math.min(1, x / long) * PEN[1]).toFixed(3);
const list = all.map(w => ({ from: T(w[0][2] ?? 0), to: T(w[w.length - 1][2]), way: +w.reduce((s, p, i) => i ? s + Math.hypot(p[0] - w[i - 1][0], p[1] - w[i - 1][1]) : 0, 0).toFixed(1) })), out = process.argv[2];
if (out) writeFileSync(out, JSON.stringify({ start: PEN[0], seconds: PEN[1], strokes: list })); console.log(`${list.length} strokes, ${list[0].from} ~ ${list[list.length - 1].to} s; the longest rest ${Math.max(...list.map((s, i) => i ? s.from - list[i - 1].to : 0)).toFixed(2)} s`);
