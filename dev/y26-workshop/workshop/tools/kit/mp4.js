/* mp4.js : the pictures of an MP4 as the pieces that a decoder takes. kit/film.js cuts the films of a page with it, deck.mjs asks it by which name a film goes.
 *
 *   demux(b)   { codec, keys, pics }   b: the bytes of the file (they are changed). codec: the name for VideoDecoder and canPlayType; keys[i]: picture i needs no other one; pics[i]: its bytes
 *
 * H.264 (avc1) and HEVC (hvc1, hev1): start codes instead of lengths, written over them, and the parameter sets out of avcC or hvcC in front of every key picture. The decoder gets no description then: the way that was tried in PowerPoint
 * for Mac. AV1 (av01) and VP9 (vp09): the pieces as they are; each of them is one picture to be shown, however many hidden ones lie in it. No film may have B pictures: the pieces go in in the order in which they are shown. */
const START = [0, 0, 0, 1], two = x => String(x).padStart(2, '0'), hex = x => x.toString(16).toUpperCase();
export function demux(b) {
  const v = new DataView(b.buffer, b.byteOffset, b.byteLength), u = o => v.getUint32(o), box = {};
  const walk = (o, end) => { while (o + 8 <= end) { const n = u(o) || end - o, k = String.fromCharCode(...b.subarray(o + 4, o + 8)); if (n < 8) break; box[k] = box[k] || o + 8; if (/moov|trak|mdia|minf|stbl/.test(k)) walk(o + 8, o + n); else if (k === 'stsd') walk(o + 16, o + n); else if (/^(avc1|hvc1|hev1|av01|vp09)$/.test(k)) walk(o + 86, o + n); o += n; } }; walk(0, b.length);
  const { avcC, hvcC, av1C, vpcC, stsz, stco, stsc, stss } = box, c = avcC || hvcC || av1C || vpcC, cut = avcC || hvcC; if (!c || !stsz || !stco) throw new Error('not a film I know');
  const head = []; let p = c, codec = ''; const set = keep => { const n = v.getUint16(p); if (keep) head.push(...START, ...b.subarray(p + 2, p + 2 + n)); p += 2 + n; };
  if (avcC) { codec = 'avc1.' + [1, 2, 3].map(i => b[c + i].toString(16).padStart(2, '0')).join(''); p = c + 6; for (let i = b[c + 5] & 31; i > 0; i--) set(1); for (let i = b[p++]; i > 0; i--) set(1); }
  else if (hvcC) {
    let f = u(c + 2), r = 0; for (let i = 0; i < 32; i++) { r = r * 2 + (f & 1); f >>>= 1; } const t = [...b.subarray(c + 6, c + 12)]; while (t.length && !t[t.length - 1]) t.pop();
    codec = 'hvc1.' + ['', 'A', 'B', 'C'][b[c + 1] >> 6] + (b[c + 1] & 31) + '.' + hex(r) + '.' + (b[c + 1] & 32 ? 'H' : 'L') + b[c + 12] + t.map(x => '.' + hex(x)).join('');
    p = c + 23; for (let a = b[c + 22]; a > 0; a--) { const keep = (b[p] & 63) < 35; let n = v.getUint16(p + 1); p += 3; while (n-- > 0) set(keep); }   // (only VPS, SPS and PPS)
  } else if (av1C) { codec = `av01.${b[c + 1] >> 5}.${two(b[c + 1] & 31)}${b[c + 2] & 128 ? 'H' : 'M'}.${b[c + 2] & 64 ? b[c + 2] & 32 ? 12 : 10 : '08'}`; head.push(...b.subarray(c + 4, c - 8 + u(c - 8))); }
  else codec = `vp09.${two(b[c + 4])}.${two(b[c + 5])}.${two(b[c + 6] >> 4)}`;
  const n = u(stsz + 8), same = u(stsz + 4), pics = [], ne = u(stsc + 4); let e = 0;
  for (let q = 0; q < u(stco + 4) && pics.length < n; q++) { while (e + 1 < ne && u(stsc + 8 + (e + 1) * 12) <= q + 1) e++; let o = u(stco + 8 + q * 4); for (let k = u(stsc + 12 + e * 12); k > 0 && pics.length < n; k--) { const z = same || u(stsz + 12 + pics.length * 4); if (cut) for (let i = o; i < o + z;) { const l = u(i); b.set(START, i); i += 4 + l; } pics.push(b.subarray(o, o + z)); o += z; } }
  /** what the first picture data of a piece is: 1 a key picture, 0 one that needs others, -1 something else */
  const sort = avcC ? x => (x & 31) === 5 ? 1 : (x & 31) === 1 ? 0 : -1 : x => { const t = x >> 1 & 63; return t > 23 ? -1 : t > 15 ? 1 : 0; };
  const keys = cut ? pics.map(p => { for (let i = 0; i + 4 < p.length;) { const t = sort(p[i + 4]); if (t >= 0) return t > 0; do i++; while (i + 4 < p.length && (p[i] || p[i + 1] || p[i + 2] || p[i + 3] !== 1)); } return false; }) : pics.map(() => !stss);
  if (!cut && stss) for (let i = 0; i < u(stss + 4); i++) keys[u(stss + 8 + i * 4) - 1] = true; keys[0] = true;
  if (head.length) pics.forEach((p, i) => { if (keys[i] && (cut || (p[0] >> 3 & 15) !== 1)) { const q = pics[i] = new Uint8Array(head.length + p.length); q.set(head); q.set(p, head.length); } });   // (AV1: only where the sequence header is missing)
  return { keys, codec, pics };
}
