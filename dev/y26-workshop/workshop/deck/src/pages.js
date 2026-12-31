/* pages.js : where things stand on the pages: circle, lantern, the few words, the pool of light with the shadow plays (play: box: middle and size, how: lantern.js). Everything in px of the 1280x720 picture; what the words say is in words.js. README.md tells what the fields mean.
 * circle and flame are CIRCLE and FLAME of scenes/pNN/pNN.py (tools/places.py compares them). */
import { WORDS } from './words.js';
import { PEN } from './pages/p12.js';
const page = (n, o) => ({ n, ink: 'light', ...o, tag: WORDS[n].tag ? { x: 1236, y: 664, align: 'right', ...o.tag, text: WORDS[n].tag } : null, say: o.say && { ...o.say, lines: o.say.own ? null : WORDS[n].say, who: WORDS[n].who } });
/** the words of January: 'cocoa' on a bright picture, 'light' on a dark one. This is the only place */
const JANUARY = 'cocoa';
export const PAGES = [
  page(1, { circle: [527, 383, 167], flame: [325, 529, 4], ring: false, vignette: .34 }),
  page(2, { circle: [905, 372, 268], ring: { from: -.1 }, flame: [50, 567, 4], play: { box: [350, 149, 344, 229], how: 'noon' }, ink: JANUARY, quiet: [50, 288, 400, 392], vignette: .16, tag: { y: 687 }, say: { x: 56, y: 317, size: 54 } }),
  page(3, { circle: [640, 352, 292], flame: [659, 568, 4], play: { box: [173, 384, 298, 260], quad: [[24, 212], [322, 352], [322, 545], [24, 540]] }, inside: true, quiet: [946, 262, 1262, 526], stills: ['p03-ink'], say: { own: true } }),
  page(4, { circle: [850, 296, 262], flame: [318, 561, 3.2], once: { seven: 36 }, late: { seven: .15 }, play: { box: [366, 222, 400, 267], how: 'hang' }, quiet: [40, 410, 560, 550], tail: 4.4, say: { x: 56, y: 427, size: 42, gap: 53, at: [.6, 3] } }),
  page(5, { circle: [430, 350, 316], flame: [935, 662, 4], play: { box: [990, 252, 416, 278], how: 'hang' }, quiet: [690, 440, 1190, 560], stills: ['p05-f'], tail: 4.6, say: { own: true } }),
  page(6, { circle: [860, 330, 270], turns: 1, ring: { a: 0 }, flame: [610, 640, 4], play: { box: [364, 224, 404, 270], how: 'hang' }, quiet: [40, 420, 400, 560], tag: { y: 692 }, tail: 3.9, say: { own: true } }),
  page(7, { circle: [396, 392, 272], flame: [698, 674, 4], play: { box: [972, 271, 450, 300], how: 'hang' }, quiet: [690, 450, 1250, 606], tail: 3.8, say: { own: true } }),
  page(8, { circle: [640, 318, 218], flame: [974, 612, 4], play: { box: [206, 306, 200, 300], how: 'hang' }, inside: true, quiet: [900, 380, 1250, 545], say: { x: 1238, y: 420, size: 50, gap: 58, align: 'right' } }),
  page(9, { circle: [806, 262, 150], ring: { from: -.1 }, sparks: false, flame: [353, 560, 4], play: { box: [828, 648, 868, 126] }, ink: 'bright', stills: ['p09-f'], quiet: [40, 270, 420, 400], say: { x: 60, y: 330, size: 62 } }),
  page(10, { circle: [836, 362, 258], ring: { from: -.1 }, flame: [836, 362, 5], play: { box: [215, 345, 340, 510] }, quiet: [40, 620, 480, 704], say: { x: 56, y: 658, size: 50, whoAt: [330, 662] } }),
  page(11, { circle: [468, 322, 232], shade: .36, shadeAt: [[735, 428, 1420, 494]], flame: [700, 612, 4], play: { box: [975, 246, 396, 264], how: 'noon' }, ink: 'bright', quiet: [730, 414, 1244, 514], vignette: .2, say: { x: 742, y: 431, size: 54 } }),
  page(12, { circle: [850, 396, 200], flame: [573, 528, 4], play: { box: [268, 418, 444, 296], from: 2.6, how: 'stand', cast: [1.2, 1.1] }, ink: 'dark', quiet: [40, 450, 540, 690], vignette: .16, grain: .018, tail: 5, sounds: [{ id: 's12-pencil', at: PEN[0] }], say: { own: true } }),
  // page 13 runs by itself (pages/p13.js). self: it shows its films itself; flame: the star that is left; flameOut: from where the flame leaves again
  page(13, { circle: [640, 290, 86], flame: [640, 360, 1.6], flameOut: [640, 290, 6], ring: false, self: true, tail: 70.4, bed: 67.9, clock: 96,
    trail: { from: 1.25, took: 0.625, way: new Float32Array([126, 810, 0, 0, 224, 731, 0, 0, 320, 665, 0, 0, 400, 615, 0, 0, 453, 586, 0, 0, 485, 568, 0, 0, 509, 553, 0, 0, 537, 537, 0, 0, 571, 520, 0, 0, 609, 501, 0, 0, 653, 480, 0, 0, 720, 447, 0, 0, 825, 397, 0, 0, 979, 329, 0, 0, 1160, 257, 0, 0, 1347, 194, 0, 0]) },   // the way of the guest (scenes/santa/path.json)
    // the lamb comes out of the sun in the water and stays at the shore
    play: { box: [300, 330, 480, 320], from: 2, once: true, of: { lamb: { box: [296, 640, 240, 160], how: 'bare', z: .98, once: false } } }, sounds: [{ id: 's13-all', at: 0, long: true }],
    stills: ['p13-dark', 'p13-year', ...Array.from({ length: 12 }, (_, i) => 'm' + String(i + 1).padStart(2, '0'))] })
];
